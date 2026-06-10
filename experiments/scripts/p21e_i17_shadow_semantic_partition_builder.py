#!/usr/bin/env python3
"""Build E-017 report-only shadow semantic partition from E-015/E-016 artifacts."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p21e_i17_shadow_semantic_partition_policy_v1"
MANIFEST_SCHEMA_ID = "p21e_output_manifest_v1"

SHADOW_LABELS = [
    "routeb_legible_split_support",
    "interface_replacement_split_adjacent",
    "blocked_split_adjacent",
]

REQUIRED_PRIMARY_BUNDLE = [
    "spark_neck_width_px_mean",
    "spark_component_count_mean",
    "spark_pinch_score_mean",
]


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


def _is_zero(v: Any, *, eps: float = 1e-12) -> bool:
    return abs(float(v or 0.0)) <= eps


def _is_one(v: Any, *, eps: float = 1e-12) -> bool:
    return abs(float(v or 0.0) - 1.0) <= eps


def _load_sources(*, e015_root: Path, e016_root: Path) -> tuple[list[dict[str, Any]], dict[str, str], list[str]]:
    packet = _read_json(e015_root / "reports" / "p21e_i11_e015_packet_feature_table_v1.json")
    rows = list(packet.get("rows") or [])
    if len(rows) != 8:
        raise ValueError(f"Expected 8 packet rows under {e015_root}; observed={len(rows)}")

    directional = _read_json(e016_root / "reports" / "p21e_i16_directional_consistency_matrix_v1.json")
    direction_rows = list(directional.get("rows") or [])
    direction_by_feature: dict[str, str] = {}
    for row in direction_rows:
        feat = str(row.get("feature"))
        direction = str(row.get("qualitative_direction"))
        if feat:
            direction_by_feature[feat] = direction

    bundle = _read_json(e016_root / "reports" / "p21e_i16_minimal_explanatory_bundle_v1.json")
    primary_bundle = [str(x) for x in list(bundle.get("recommended_primary_bundle") or [])]

    for feature in REQUIRED_PRIMARY_BUNDLE:
        if feature not in primary_bundle:
            raise ValueError(
                "E-016 minimal bundle missing required feature for E-017 partition: "
                f"{feature}; observed primary bundle={primary_bundle}"
            )
        if feature not in direction_by_feature:
            raise ValueError(f"Missing E-016 directional row for required feature: {feature}")

    return rows, direction_by_feature, primary_bundle


def _label_rows(
    *,
    rows: list[dict[str, Any]],
    direction_by_feature: dict[str, str],
    primary_bundle: list[str],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, float]]]:
    stable_rows_by_cell: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        if (
            bool(r.get("routeb_window_dip_present_any"))
            and _is_zero(r.get("split_block_routeb_missing_fraction"))
            and _is_zero(r.get("split_block_window_stability_missing_fraction"))
        ):
            stable_rows_by_cell[str(r.get("cell_id"))].append(r)

    if not stable_rows_by_cell:
        raise ValueError("No stable anchor rows found for shadow partition baseline means")

    stable_means_by_cell: dict[str, dict[str, float]] = {}
    for cell_id, stable_anchor_rows in stable_rows_by_cell.items():
        stable_means_by_cell[cell_id] = {}
        for feature in primary_bundle:
            stable_means_by_cell[cell_id][feature] = float(
                mean(float(r.get(feature) or 0.0) for r in stable_anchor_rows)
            )

    out_rows: list[dict[str, Any]] = []
    for r in rows:
        combo_id = str(r.get("combo_id"))
        cell_id = str(r.get("cell_id"))
        regime = str(r.get("regime"))

        routeb_present = bool(r.get("routeb_window_dip_present_any"))
        routeb_missing = float(r.get("split_block_routeb_missing_fraction") or 0.0)
        window_missing = float(r.get("split_block_window_stability_missing_fraction") or 0.0)

        is_routeb_legible = routeb_present and _is_zero(routeb_missing) and _is_zero(window_missing)
        is_gate_blocked = (not routeb_present) and _is_one(routeb_missing) and _is_one(window_missing)

        feature_alignment: dict[str, Any] = {}
        aligned_count = 0
        for feature in primary_bundle:
            value = float(r.get(feature) or 0.0)
            if cell_id not in stable_means_by_cell:
                raise ValueError(f"Missing stable anchor means for cell_id={cell_id}")
            anchor = float(stable_means_by_cell[cell_id][feature])
            direction = str(direction_by_feature[feature])
            if direction == "unstable_lower":
                aligned = value < anchor
            elif direction == "unstable_higher":
                aligned = value > anchor
            else:
                aligned = _is_zero(value - anchor)
            feature_alignment[feature] = {
                "value": value,
                "stable_anchor_mean": anchor,
                "expected_direction": direction,
                "directionally_aligned": bool(aligned),
            }
            aligned_count += int(bool(aligned))

        strict_bundle_match = aligned_count == len(primary_bundle)
        if is_routeb_legible:
            label = "routeb_legible_split_support"
            rationale = "routeb dip present with zero missing-gate fractions"
        elif is_gate_blocked and strict_bundle_match:
            label = "interface_replacement_split_adjacent"
            rationale = "fully blocked legacy gate with full minimal-bundle directional alignment"
        else:
            label = "blocked_split_adjacent"
            rationale = "blocked or non-legible packet not meeting strict interface-replacement alignment"

        out_rows.append(
            {
                "combo_id": combo_id,
                "cell_id": cell_id,
                "regime": regime,
                "routeb_window_dip_present_any": routeb_present,
                "split_block_routeb_missing_fraction": routeb_missing,
                "split_block_window_stability_missing_fraction": window_missing,
                "shadow_label": label,
                "shadow_label_rationale": rationale,
                "gate_routeb_legible": bool(is_routeb_legible),
                "gate_fully_blocked": bool(is_gate_blocked),
                "bundle_aligned_feature_count": aligned_count,
                "bundle_feature_count": len(primary_bundle),
                "bundle_strict_alignment": bool(strict_bundle_match),
                "bundle_alignment": feature_alignment,
                "packet_summary_path": str(r.get("packet_summary_path")),
            }
        )

    out_rows.sort(key=lambda x: (str(x["combo_id"]), str(x["cell_id"])))
    return out_rows, stable_means_by_cell


def _build_policy_artifact(
    *,
    primary_bundle: list[str],
    direction_by_feature: dict[str, str],
    stable_means_by_cell: dict[str, dict[str, float]],
) -> dict[str, Any]:
    return {
        "schema_id": "p21e_i17_shadow_semantic_partition_policy_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "shadow_non_gating": True,
        },
        "shadow_labels": SHADOW_LABELS,
        "precedence_order": [
            "routeb_legible_split_support",
            "interface_replacement_split_adjacent",
            "blocked_split_adjacent",
        ],
        "label_definitions": {
            "routeb_legible_split_support": {
                "definition": "Route-B dip present and both missing-gate fractions are zero.",
                "predicate": {
                    "routeb_window_dip_present_any": True,
                    "split_block_routeb_missing_fraction": 0.0,
                    "split_block_window_stability_missing_fraction": 0.0,
                },
            },
            "interface_replacement_split_adjacent": {
                "definition": (
                    "Route-B dip absent with both missing-gate fractions saturated (1.0), plus strict directional "
                    "alignment to the E-016 minimal bundle relative to stable-anchor means."
                ),
                "required_primary_bundle_features": primary_bundle,
                "expected_directions_from_e016": {f: direction_by_feature[f] for f in primary_bundle},
                "stable_anchor_means_by_cell": stable_means_by_cell,
                "alignment_rule": "all primary features must satisfy expected direction",
            },
            "blocked_split_adjacent": {
                "definition": (
                    "Packet is blocked or non-legible under legacy gates but does not satisfy strict interface-replacement "
                    "directional alignment."
                ),
                "guard": "fail-closed fallback shadow label",
            },
        },
        "fail_closed_notes": [
            "Shadow labels are interpretive overlays only and do not mutate operational adjudication policies.",
            "Any packet failing strict interface-replacement criteria is retained as blocked_split_adjacent.",
            "Formal split certification remains unavailable.",
        ],
    }


def _build_summary(*, rows: list[dict[str, Any]], policy: dict[str, Any]) -> dict[str, Any]:
    label_counts = Counter(str(r["shadow_label"]) for r in rows)
    regime_label_counts: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        regime_label_counts[str(row["regime"])].update([str(row["shadow_label"])])

    stable_rows = [r for r in rows if str(r.get("regime")) == "stable"]
    unstable_rows = [r for r in rows if str(r.get("regime")) == "unstable"]

    stable_preserved = all(str(r["shadow_label"]) == "routeb_legible_split_support" for r in stable_rows)
    unstable_isolated = all(
        str(r["shadow_label"]) in {"interface_replacement_split_adjacent", "blocked_split_adjacent"}
        for r in unstable_rows
    )
    boundary_blur_detected = any(
        (str(r.get("regime")) == "stable" and str(r.get("shadow_label")) != "routeb_legible_split_support")
        or (str(r.get("regime")) == "unstable" and str(r.get("shadow_label")) == "routeb_legible_split_support")
        for r in rows
    )

    verdict = "shadow_partition_defined" if not boundary_blur_detected else "shadow_partition_mixed"
    return {
        "schema_id": "p21e_i17_shadow_partition_summary_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "row_count": len(rows),
        "label_counts": dict(label_counts),
        "regime_label_counts": {k: dict(v) for k, v in regime_label_counts.items()},
        "checks": {
            "stable_candidate_regime_preserved": bool(stable_preserved),
            "unstable_regime_isolated_from_routeb_legible": bool(unstable_isolated),
            "boundary_blur_detected": bool(boundary_blur_detected),
            "shadow_non_gating_confirmed": bool((policy.get("scope") or {}).get("shadow_non_gating")),
            "verdict": verdict,
        },
        "interpretation_note": (
            "Shadow partition is report-only and fail-closed: stable anchors remain routeb_legible_split_support, "
            "while blocked low-softness anchors are separated into interface_replacement_split_adjacent or "
            "blocked_split_adjacent without changing operational gate semantics."
        ),
    }


def _build_md(*, summary: dict[str, Any], policy: dict[str, Any]) -> str:
    checks = dict(summary.get("checks") or {})
    lines = [
        "# E-017 Shadow Semantic Partition (Report-only)",
        "",
        f"- policy_id: `{POLICY_ID}`",
        f"- verdict: `{checks.get('verdict')}`",
        "- scope: explore-only, non-gating shadow semantics",
        "",
        "## Shadow Labels",
    ]
    for label in list(policy.get("shadow_labels") or []):
        definition = ((policy.get("label_definitions") or {}).get(label) or {}).get("definition")
        lines.append(f"- `{label}`: {definition}")

    lines.extend(
        [
            "",
            "## Checks",
            f"- stable_candidate_regime_preserved: `{checks.get('stable_candidate_regime_preserved')}`",
            f"- unstable_regime_isolated_from_routeb_legible: `{checks.get('unstable_regime_isolated_from_routeb_legible')}`",
            f"- boundary_blur_detected: `{checks.get('boundary_blur_detected')}`",
            f"- shadow_non_gating_confirmed: `{checks.get('shadow_non_gating_confirmed')}`",
            "",
            "## Label Counts",
            f"- {summary.get('label_counts')}",
            "",
            "## Guard",
            "- This partition is interpretive only and does not replace operational adjudication.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--e015-root",
        default="outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e015-interpretation-audit",
        help="Legacy-gate packet feature source root.",
    )
    ap.add_argument(
        "--e016-root",
        default="outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1",
        help="E-016 minimal-bundle source root.",
    )
    ap.add_argument("--out-root", required=True, help="E-017 output root.")
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    e015_root = (repo_root / args.e015_root).resolve()
    e016_root = (repo_root / args.e016_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")

    rows, direction_by_feature, primary_bundle = _load_sources(e015_root=e015_root, e016_root=e016_root)
    labeled_rows, stable_means_by_cell = _label_rows(
        rows=rows,
        direction_by_feature=direction_by_feature,
        primary_bundle=primary_bundle,
    )

    policy = _build_policy_artifact(
        primary_bundle=primary_bundle,
        direction_by_feature=direction_by_feature,
        stable_means_by_cell=stable_means_by_cell,
    )
    summary = _build_summary(rows=labeled_rows, policy=policy)

    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    policy_json = reports / "p21e_i17_shadow_semantic_partition_policy_v1.json"
    table_json = reports / "p21e_i17_shadow_label_table_v1.json"
    table_csv = reports / "p21e_i17_shadow_label_table_v1.csv"
    summary_json = reports / "p21e_i17_shadow_partition_summary_v1.json"
    summary_md = reports / "p21e_i17_shadow_partition_summary_v1.md"

    table_payload = {
        "schema_id": "p21e_i17_shadow_label_table_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "row_count": len(labeled_rows),
        "rows": labeled_rows,
    }

    _write_json(policy_json, policy)
    _write_json(table_json, table_payload)
    _write_csv(
        table_csv,
        [
            {
                "combo_id": r["combo_id"],
                "cell_id": r["cell_id"],
                "regime": r["regime"],
                "shadow_label": r["shadow_label"],
                "gate_routeb_legible": r["gate_routeb_legible"],
                "gate_fully_blocked": r["gate_fully_blocked"],
                "bundle_aligned_feature_count": r["bundle_aligned_feature_count"],
                "bundle_feature_count": r["bundle_feature_count"],
                "bundle_strict_alignment": r["bundle_strict_alignment"],
                "shadow_label_rationale": r["shadow_label_rationale"],
            }
            for r in labeled_rows
        ],
    )
    _write_json(summary_json, summary)
    _write_text(summary_md, _build_md(summary=summary, policy=policy) + "\n")

    artifacts = [policy_json, table_json, table_csv, summary_json, summary_md]
    manifest = {
        "schema_id": MANIFEST_SCHEMA_ID,
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "scope": {"lane": "explore_only", "non_promotion": True, "shadow_non_gating": True},
        "source_roots": {
            "e015_root": _rel(e015_root, repo_root),
            "e016_root": _rel(e016_root, repo_root),
        },
        "output_root": _rel(out_root, repo_root),
        "artifacts": [_rel(p, repo_root) for p in artifacts],
        "artifact_hashes": {_rel(p, repo_root): _sha256(p) for p in artifacts},
        "checks": {
            "packet_rows_expected": 8,
            "packet_rows_observed": len(labeled_rows),
            "stable_candidate_regime_preserved": bool(summary["checks"]["stable_candidate_regime_preserved"]),
            "unstable_regime_isolated_from_routeb_legible": bool(
                summary["checks"]["unstable_regime_isolated_from_routeb_legible"]
            ),
            "boundary_blur_detected": bool(summary["checks"]["boundary_blur_detected"]),
            "shadow_non_gating_confirmed": bool(summary["checks"]["shadow_non_gating_confirmed"]),
            "verdict": str(summary["checks"]["verdict"]),
        },
    }
    _write_json(out_root / "p21e_root_manifest_v1.json", manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "row_count": len(labeled_rows),
                "verdict": summary["checks"]["verdict"],
                "label_counts": summary["label_counts"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
