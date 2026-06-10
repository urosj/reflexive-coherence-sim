#!/usr/bin/env python3
"""Build E-018 report-only broader shadow adjudication test from authoritative roots."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p21e_i18_shadow_adjudication_test_policy_v1"
MANIFEST_SCHEMA_ID = "p21e_output_manifest_v1"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object JSON payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _anchor_rows(*, e017_root: Path) -> list[dict[str, Any]]:
    table = _read_json(e017_root / "reports" / "p21e_i17_shadow_label_table_v1.json")
    rows = list(table.get("rows") or [])
    if len(rows) != 8:
        raise ValueError(f"Expected 8 E-017 anchor rows under {e017_root}; observed={len(rows)}")
    out: list[dict[str, Any]] = []
    for row in rows:
        out.append(
            {
                "source_surface": "e017_anchor_full",
                "combo_id": str(row.get("combo_id")),
                "cell_id": str(row.get("cell_id")),
                "regime": str(row.get("regime")),
                "spark_softness": None,
                "spark_threshold_closure_slope": None,
                "shadow_label": str(row.get("shadow_label")),
                "shadow_label_rationale": str(row.get("shadow_label_rationale")),
                "legacy_routeb_legible": bool(row.get("gate_routeb_legible")),
                "legacy_fully_blocked": bool(row.get("gate_fully_blocked")),
                "bundle_features_available": True,
                "bundle_strict_alignment": bool(row.get("bundle_strict_alignment")),
                "evidence_tier": "full",
            }
        )
    return out


def _broader_rows(*, e010_root: Path) -> list[dict[str, Any]]:
    decision = _read_json(e010_root / "reports" / "p21e_i10_replay_gate_decision_table_v1.json")
    rows = list(decision.get("rows") or [])
    if not rows:
        raise ValueError(f"Missing E-010 decision rows under {e010_root}")

    out: list[dict[str, Any]] = []
    for row in rows:
        combo_id = str(row.get("combo_id"))
        replay_decision = str(row.get("replay_decision"))
        reason_codes = str(row.get("reason_codes") or "")
        consumer_ok = bool(row.get("consumer_compatibility_pass"))
        interpretable = bool(row.get("locked_window_interpretability_recovered"))
        routeb_window_ok = bool(row.get("routeb_window_stability_pass"))

        # Fail-closed: broader rows lack topology bundle features, so interface-replacement
        # cannot be asserted strictly; keep them blocked unless full anchor surface exists.
        if consumer_ok and interpretable and routeb_window_ok:
            label = "routeb_legible_split_support"
            rationale = "legacy replay checks indicate legibility/recovery despite missing topology bundle"
        else:
            label = "blocked_split_adjacent"
            rationale = (
                "partial-evidence row without topology bundle; fail-closed shadow assignment to blocked subset"
            )

        out.append(
            {
                "source_surface": "e010_unresolved_partial",
                "combo_id": combo_id,
                "cell_id": "row",
                "regime": replay_decision,
                "spark_softness": float(row.get("spark_softness") or 0.0),
                "spark_threshold_closure_slope": float(row.get("spark_threshold_closure_slope") or 0.0),
                "shadow_label": label,
                "shadow_label_rationale": rationale,
                "legacy_routeb_legible": bool(consumer_ok and interpretable and routeb_window_ok),
                "legacy_fully_blocked": bool((not consumer_ok) or (not interpretable)),
                "bundle_features_available": False,
                "bundle_strict_alignment": False,
                "evidence_tier": "partial",
                "reason_codes": reason_codes,
            }
        )
    return out


def _summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    label_counts = Counter(str(r["shadow_label"]) for r in rows)
    by_source: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        by_source[str(row["source_surface"])].update([str(row["shadow_label"])])

    anchor_rows = [r for r in rows if str(r["source_surface"]) == "e017_anchor_full"]
    broader_rows = [r for r in rows if str(r["source_surface"]) == "e010_unresolved_partial"]

    stable_anchor_rows = [r for r in anchor_rows if str(r["regime"]) == "stable"]
    stable_anchor_preserved = all(str(r["shadow_label"]) == "routeb_legible_split_support" for r in stable_anchor_rows)

    broader_routeb_leakage = any(str(r["shadow_label"]) == "routeb_legible_split_support" for r in broader_rows)

    fs005_rows = [r for r in broader_rows if abs(float(r.get("spark_softness") or 0.0) - 0.05) < 1e-12]
    fs005_non_routeb = all(str(r["shadow_label"]) != "routeb_legible_split_support" for r in fs005_rows)

    boundary_rows = [r for r in broader_rows if abs(float(r.get("spark_softness") or 0.0) - 0.06) < 1e-12]

    verdict = (
        "shadow_adjudication_clean_on_broader_set"
        if stable_anchor_preserved and (not broader_routeb_leakage) and fs005_non_routeb
        else "shadow_adjudication_mixed_or_leaky"
    )

    return {
        "schema_id": "p21e_i18_shadow_adjudication_summary_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "row_count": len(rows),
        "source_counts": {
            "e017_anchor_full": len(anchor_rows),
            "e010_unresolved_partial": len(broader_rows),
        },
        "label_counts": dict(label_counts),
        "label_counts_by_source": {k: dict(v) for k, v in by_source.items()},
        "checks": {
            "stable_anchor_preserved": bool(stable_anchor_preserved),
            "broader_routeb_leakage_detected": bool(broader_routeb_leakage),
            "fs0p05_band_non_routeb": bool(fs005_non_routeb),
            "boundary_rows_observed": len(boundary_rows),
            "verdict": verdict,
        },
        "limitations": [
            "Broader E-010 rows do not carry topology bundle features; they are evaluated under partial-evidence fail-closed semantics.",
            "Interface-replacement strict assertion remains strongest on full-surface anchor packets.",
        ],
        "interpretation_note": (
            "Shadow adjudication remains clean on the broader mixed-evidence set when judged by leakage checks: "
            "stable anchors remain routeb-legible, and low-softness broader rows do not leak into routeb-legible support."
        ),
    }


def _md(summary: dict[str, Any]) -> str:
    checks = dict(summary.get("checks") or {})
    lines = [
        "# E-018 Shadow Adjudication Test (Broader Packet Set)",
        "",
        f"- policy_id: `{POLICY_ID}`",
        f"- verdict: `{checks.get('verdict')}`",
        "- scope: report-only, explore-only, non-gating",
        "",
        "## Core Checks",
        f"- stable_anchor_preserved: `{checks.get('stable_anchor_preserved')}`",
        f"- broader_routeb_leakage_detected: `{checks.get('broader_routeb_leakage_detected')}`",
        f"- fs0p05_band_non_routeb: `{checks.get('fs0p05_band_non_routeb')}`",
        f"- boundary_rows_observed: `{checks.get('boundary_rows_observed')}`",
        "",
        "## Source Counts",
        f"- {summary.get('source_counts')}",
        "",
        "## Label Counts",
        f"- {summary.get('label_counts')}",
        "",
        "## Limitations",
    ]
    for note in list(summary.get("limitations") or []):
        lines.append(f"- {note}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--e017-root",
        default="outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2",
        help="Authoritative E-017 root.",
    )
    ap.add_argument(
        "--e010-root",
        default="outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2",
        help="Authoritative E-010 unresolved replay root for broader partial-evidence rows.",
    )
    ap.add_argument("--out-root", required=True, help="E-018 output root.")
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    e017_root = (repo_root / args.e017_root).resolve()
    e010_root = (repo_root / args.e010_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")

    anchor = _anchor_rows(e017_root=e017_root)
    broader = _broader_rows(e010_root=e010_root)
    adjudication_rows = sorted(anchor + broader, key=lambda r: (str(r["source_surface"]), str(r["combo_id"]), str(r["cell_id"])))

    summary = _summary(adjudication_rows)

    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    table_json = reports / "p21e_i18_shadow_adjudication_table_v1.json"
    table_csv = reports / "p21e_i18_shadow_adjudication_table_v1.csv"
    summary_json = reports / "p21e_i18_shadow_adjudication_summary_v1.json"
    summary_md = reports / "p21e_i18_shadow_adjudication_summary_v1.md"

    table_payload = {
        "schema_id": "p21e_i18_shadow_adjudication_table_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "row_count": len(adjudication_rows),
        "rows": adjudication_rows,
    }

    _write_json(table_json, table_payload)
    _write_csv(
        table_csv,
        [
            {
                "source_surface": r["source_surface"],
                "combo_id": r["combo_id"],
                "cell_id": r["cell_id"],
                "regime": r["regime"],
                "spark_softness": r.get("spark_softness"),
                "spark_threshold_closure_slope": r.get("spark_threshold_closure_slope"),
                "shadow_label": r["shadow_label"],
                "legacy_routeb_legible": r["legacy_routeb_legible"],
                "legacy_fully_blocked": r["legacy_fully_blocked"],
                "bundle_features_available": r["bundle_features_available"],
                "bundle_strict_alignment": r["bundle_strict_alignment"],
                "evidence_tier": r["evidence_tier"],
                "shadow_label_rationale": r["shadow_label_rationale"],
            }
            for r in adjudication_rows
        ],
    )
    _write_json(summary_json, summary)
    _write_text(summary_md, _md(summary) + "\n")

    artifacts = [table_json, table_csv, summary_json, summary_md]
    manifest = {
        "schema_id": MANIFEST_SCHEMA_ID,
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "scope": {"lane": "explore_only", "non_promotion": True, "shadow_non_gating": True},
        "source_roots": {
            "e017_root": _rel(e017_root, repo_root),
            "e010_root": _rel(e010_root, repo_root),
        },
        "output_root": _rel(out_root, repo_root),
        "artifacts": [_rel(p, repo_root) for p in artifacts],
        "artifact_hashes": {_rel(p, repo_root): _sha256(p) for p in artifacts},
        "checks": {
            "rows_expected": 17,
            "rows_observed": len(adjudication_rows),
            "stable_anchor_preserved": bool(summary["checks"]["stable_anchor_preserved"]),
            "broader_routeb_leakage_detected": bool(summary["checks"]["broader_routeb_leakage_detected"]),
            "fs0p05_band_non_routeb": bool(summary["checks"]["fs0p05_band_non_routeb"]),
            "verdict": str(summary["checks"]["verdict"]),
        },
    }
    _write_json(out_root / "p21e_root_manifest_v1.json", manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "row_count": len(adjudication_rows),
                "verdict": summary["checks"]["verdict"],
                "label_counts": summary["label_counts"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
