#!/usr/bin/env python3
"""Build E-016 I16 reason-code transition and topology directionality audit."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p21e_i16_reasoncode_directionality_policy_v1"
MANIFEST_SCHEMA_ID = "p21e_output_manifest_v1"

FEATURES = [
    "spark_component_count_mean",
    "spark_neck_width_px_mean",
    "spark_pinch_score_mean",
    "spark_largest_component_fraction_mean",
]


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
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


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def _first_true_step(rows: list[dict[str, Any]], key: str) -> int | None:
    for row in rows:
        if _to_bool(row.get(key)):
            step_raw = row.get("step")
            if isinstance(step_raw, int):
                return int(step_raw)
            if isinstance(step_raw, float):
                return int(step_raw)
    return None


def _mean_or_none(values: list[float]) -> float | None:
    if not values:
        return None
    return float(mean(values))


def _load_e015_tables(*, repo_root: Path, e015_root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    packet_rows = list(
        (_read_json(e015_root / "reports" / "p21e_i11_e015_packet_feature_table_v1.json").get("rows") or [])
    )
    stepwise_rows = list((_read_json(e015_root / "reports" / "p21e_i11_e015_stepwise_context_v1.json").get("packet_rows") or []))
    effects_rows = list((_read_json(e015_root / "reports" / "p21e_i11_e015_topology_effects_by_cell_v1.json").get("rows") or []))
    if len(packet_rows) != 8 or len(stepwise_rows) != 8:
        raise ValueError(
            f"Expected 8 packet rows and 8 stepwise rows under {e015_root}; got packet={len(packet_rows)} stepwise={len(stepwise_rows)}"
        )
    if not effects_rows:
        raise ValueError(f"Missing effects rows under {e015_root}")
    return packet_rows, stepwise_rows, effects_rows


def _build_transition_rows(
    *,
    repo_root: Path,
    stepwise_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for packet in stepwise_rows:
        witness_path = (repo_root / str(packet.get("witness_rows_path"))).resolve()
        witness_payload = _read_json(witness_path)
        witness_rows = list(witness_payload.get("rows") or [])
        if not witness_rows:
            raise ValueError(f"Missing witness rows in: {witness_path}")
        reasons = dict(packet.get("reason_code_counts") or {})
        row = {
            "combo_id": str(packet.get("combo_id")),
            "cell_id": str(packet.get("cell_id")),
            "regime": str(packet.get("regime")),
            "row_count": int(packet.get("row_count") or len(witness_rows)),
            "reason_count_front_instability_only": int(reasons.get("front_instability_only") or 0),
            "reason_count_routeb_missing": int(reasons.get("routeb_missing") or 0),
            "reason_count_window_stability_missing": int(reasons.get("window_stability_missing") or 0),
            "first_step_routeb_window_dip_present": _first_true_step(witness_rows, "routeb_window_dip_present"),
            "first_step_front_instability_only": _first_true_step(witness_rows, "split_block_front_instability_only"),
            "first_step_routeb_missing": _first_true_step(witness_rows, "split_block_routeb_missing"),
            "first_step_window_stability_missing": _first_true_step(witness_rows, "split_block_window_stability_missing"),
            "witness_rows_path": str(packet.get("witness_rows_path")),
        }
        rows.append(row)
    rows.sort(key=lambda r: (str(r["combo_id"]), str(r["cell_id"])))
    return rows


def _build_reasoncode_behavior(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_regime: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_regime[str(row["regime"])].append(row)

    regime_summaries: dict[str, dict[str, Any]] = {}
    for regime in ("stable", "unstable"):
        part = by_regime.get(regime, [])
        n = len(part)
        if n == 0:
            raise ValueError(f"Missing rows for regime={regime}")
        front_counts = [int(r["reason_count_front_instability_only"]) for r in part]
        routeb_counts = [int(r["reason_count_routeb_missing"]) for r in part]
        window_counts = [int(r["reason_count_window_stability_missing"]) for r in part]
        dip_steps = [float(r["first_step_routeb_window_dip_present"]) for r in part if r["first_step_routeb_window_dip_present"] is not None]
        front_steps = [float(r["first_step_front_instability_only"]) for r in part if r["first_step_front_instability_only"] is not None]
        routeb_steps = [float(r["first_step_routeb_missing"]) for r in part if r["first_step_routeb_missing"] is not None]
        window_steps = [
            float(r["first_step_window_stability_missing"])
            for r in part
            if r["first_step_window_stability_missing"] is not None
        ]
        regime_summaries[regime] = {
            "packet_count": n,
            "reason_count_totals": {
                "front_instability_only": int(sum(front_counts)),
                "routeb_missing": int(sum(routeb_counts)),
                "window_stability_missing": int(sum(window_counts)),
            },
            "first_step_means": {
                "routeb_window_dip_present": _mean_or_none(dip_steps),
                "front_instability_only": _mean_or_none(front_steps),
                "routeb_missing": _mean_or_none(routeb_steps),
                "window_stability_missing": _mean_or_none(window_steps),
            },
            "first_step_presence_fraction": {
                "routeb_window_dip_present": float(len(dip_steps) / n),
                "front_instability_only": float(len(front_steps) / n),
                "routeb_missing": float(len(routeb_steps) / n),
                "window_stability_missing": float(len(window_steps) / n),
            },
        }

    stable = regime_summaries["stable"]["first_step_presence_fraction"]
    unstable = regime_summaries["unstable"]["first_step_presence_fraction"]
    reason_code_transition_consistent = bool(
        stable["routeb_window_dip_present"] == 1.0
        and stable["routeb_missing"] == 0.0
        and stable["window_stability_missing"] == 0.0
        and unstable["routeb_window_dip_present"] == 0.0
        and unstable["routeb_missing"] == 1.0
        and unstable["window_stability_missing"] == 1.0
    )

    return {
        "schema_id": "p21e_i16_reasoncode_transition_behavior_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "row_count": len(rows),
        "rows": rows,
        "regime_summaries": regime_summaries,
        "reason_code_transition_consistent": reason_code_transition_consistent,
    }


def _build_directional_matrix(effects_rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_feature: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in effects_rows:
        feature = str(row.get("feature"))
        cell = str(row.get("cell_id"))
        if feature not in FEATURES:
            continue
        by_feature[feature][cell] = row

    matrix_rows: list[dict[str, Any]] = []
    for feature in FEATURES:
        cells = by_feature.get(feature, {})
        if "cell1" not in cells or "cell4" not in cells:
            raise ValueError(f"Missing effect rows for feature={feature}")
        c1 = cells["cell1"]
        c4 = cells["cell4"]
        d1 = float(c1.get("delta_unstable_minus_stable") or 0.0)
        d4 = float(c4.get("delta_unstable_minus_stable") or 0.0)
        s1 = 0 if d1 == 0 else (1 if d1 > 0 else -1)
        s4 = 0 if d4 == 0 else (1 if d4 > 0 else -1)
        sign_consistent = bool(s1 == s4)
        row = {
            "feature": feature,
            "cell1_delta_unstable_minus_stable": d1,
            "cell4_delta_unstable_minus_stable": d4,
            "cell1_relative_delta_vs_stable": float(c1.get("relative_delta_vs_stable") or 0.0),
            "cell4_relative_delta_vs_stable": float(c4.get("relative_delta_vs_stable") or 0.0),
            "cell1_abs_delta": float(c1.get("abs_delta") or abs(d1)),
            "cell4_abs_delta": float(c4.get("abs_delta") or abs(d4)),
            "delta_sign_consistent_across_cells": sign_consistent,
            "qualitative_direction": "unstable_higher" if d1 > 0 else ("unstable_lower" if d1 < 0 else "flat"),
        }
        matrix_rows.append(row)

    directional_consistency_supported = all(bool(r["delta_sign_consistent_across_cells"]) for r in matrix_rows)
    return {
        "schema_id": "p21e_i16_directional_consistency_matrix_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "feature_count": len(matrix_rows),
        "rows": matrix_rows,
        "directional_consistency_supported": directional_consistency_supported,
    }


def _build_minimal_bundle(directional: dict[str, Any]) -> dict[str, Any]:
    bundle_rows: list[dict[str, Any]] = []
    for row in list(directional.get("rows") or []):
        mean_abs_delta = float((float(row["cell1_abs_delta"]) + float(row["cell4_abs_delta"])) / 2.0)
        mean_abs_rel = float(
            (abs(float(row["cell1_relative_delta_vs_stable"])) + abs(float(row["cell4_relative_delta_vs_stable"]))) / 2.0
        )
        sign_consistent = bool(row["delta_sign_consistent_across_cells"])
        if sign_consistent and mean_abs_delta >= 0.01 and mean_abs_rel >= 0.05:
            tier = "core"
        elif sign_consistent and mean_abs_delta >= 0.005 and mean_abs_rel >= 0.02:
            tier = "contextual"
        else:
            tier = "control_or_weak"
        out = dict(row)
        out["mean_abs_delta_across_cells"] = mean_abs_delta
        out["mean_abs_relative_delta_across_cells"] = mean_abs_rel
        out["bundle_tier"] = tier
        bundle_rows.append(out)

    bundle_rows.sort(key=lambda r: (str(r["bundle_tier"]), -float(r["mean_abs_relative_delta_across_cells"])))
    recommended_primary = [str(r["feature"]) for r in bundle_rows if str(r["bundle_tier"]) in {"core", "contextual"}]
    recommended_control = [str(r["feature"]) for r in bundle_rows if str(r["bundle_tier"]) == "control_or_weak"]
    return {
        "schema_id": "p21e_i16_minimal_explanatory_bundle_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "rows": bundle_rows,
        "recommended_primary_bundle": recommended_primary,
        "recommended_control_features": recommended_control,
    }


def _build_interpretation_report(*, behavior: dict[str, Any], directional: dict[str, Any], bundle: dict[str, Any]) -> dict[str, Any]:
    transition_ok = bool(behavior.get("reason_code_transition_consistent"))
    directional_ok = bool(directional.get("directional_consistency_supported"))
    core_count = sum(1 for r in (bundle.get("rows") or []) if str(r.get("bundle_tier")) == "core")
    if transition_ok and directional_ok and core_count >= 2:
        verdict = "directional_consistency_supported"
    else:
        verdict = "mixed_or_insufficient"
    return {
        "schema_id": "p21e_i16_directionality_interpretation_report_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "reason_code_transition_consistent": transition_ok,
        "directional_consistency_supported": directional_ok,
        "core_feature_count": core_count,
        "verdict": verdict,
        "verdict_interpretation": (
            "Topology features exhibit directionally consistent regime shifts aligned with reason-code transitions."
            if verdict == "directional_consistency_supported"
            else "Directional linkage is mixed; additional follow-up is required."
        ),
    }


def _build_md(
    *,
    behavior: dict[str, Any],
    directional: dict[str, Any],
    bundle: dict[str, Any],
    report: dict[str, Any],
) -> str:
    lines = [
        "# E-016 Reason-Code and Topology Directionality Audit",
        "",
        f"- policy_id: `{POLICY_ID}`",
        f"- verdict: `{report.get('verdict')}`",
        f"- reason_code_transition_consistent: `{report.get('reason_code_transition_consistent')}`",
        f"- directional_consistency_supported: `{report.get('directional_consistency_supported')}`",
        "",
        "## Regime Transition Summary",
        f"- stable first-step presence: `{((behavior.get('regime_summaries') or {}).get('stable') or {}).get('first_step_presence_fraction')}`",
        f"- unstable first-step presence: `{((behavior.get('regime_summaries') or {}).get('unstable') or {}).get('first_step_presence_fraction')}`",
        "",
        "## Directional Matrix",
    ]
    for row in list(directional.get("rows") or []):
        lines.append(
            f"- {row.get('feature')}: direction=`{row.get('qualitative_direction')}`, "
            f"sign_consistent=`{row.get('delta_sign_consistent_across_cells')}`, "
            f"cell1_delta=`{row.get('cell1_delta_unstable_minus_stable')}`, "
            f"cell4_delta=`{row.get('cell4_delta_unstable_minus_stable')}`"
        )
    lines.extend(
        [
            "",
            "## Minimal Bundle",
            f"- primary_bundle: `{bundle.get('recommended_primary_bundle')}`",
            f"- control_features: `{bundle.get('recommended_control_features')}`",
            "",
            "## Scope Guard",
            "- interpretation-only; no split-policy mutation and no claim-lane promotion.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--e014-root",
        default="outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1",
        help="Authoritative E-014 Phase-B root.",
    )
    ap.add_argument(
        "--e015-root",
        default="outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2",
        help="Authoritative E-015 interpretation root.",
    )
    ap.add_argument("--out-root", required=True, help="E-016 output root.")
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    e014_root = (repo_root / args.e014_root).resolve()
    e015_root = (repo_root / args.e015_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    packet_rows, stepwise_rows, effects_rows = _load_e015_tables(repo_root=repo_root, e015_root=e015_root)
    _ = packet_rows  # explicit load check; transition analysis is based on stepwise witness linkage.

    transition_rows = _build_transition_rows(repo_root=repo_root, stepwise_rows=stepwise_rows)
    behavior = _build_reasoncode_behavior(transition_rows)
    directional = _build_directional_matrix(effects_rows)
    bundle = _build_minimal_bundle(directional)
    report = _build_interpretation_report(behavior=behavior, directional=directional, bundle=bundle)

    behavior_json = reports / "p21e_i16_reasoncode_transition_behavior_v1.json"
    behavior_csv = reports / "p21e_i16_reasoncode_transition_behavior_v1.csv"
    directional_json = reports / "p21e_i16_directional_consistency_matrix_v1.json"
    directional_csv = reports / "p21e_i16_directional_consistency_matrix_v1.csv"
    bundle_json = reports / "p21e_i16_minimal_explanatory_bundle_v1.json"
    report_json = reports / "p21e_i16_directionality_interpretation_report_v1.json"
    report_md = reports / "p21e_i16_directionality_interpretation_report_v1.md"

    _write_json(behavior_json, behavior)
    _write_csv(behavior_csv, transition_rows)
    _write_json(directional_json, directional)
    _write_csv(directional_csv, list(directional.get("rows") or []))
    _write_json(bundle_json, bundle)
    _write_json(report_json, report)
    _write_text(report_md, _build_md(behavior=behavior, directional=directional, bundle=bundle, report=report) + "\n")

    artifacts = [
        behavior_json,
        behavior_csv,
        directional_json,
        directional_csv,
        bundle_json,
        report_json,
        report_md,
    ]
    manifest = {
        "schema_id": MANIFEST_SCHEMA_ID,
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "scope": {"lane": "explore_only", "non_promotion": True},
        "source_roots": {
            "e014_root": _rel(e014_root, repo_root),
            "e015_root": _rel(e015_root, repo_root),
        },
        "output_root": _rel(out_root, repo_root),
        "artifacts": [_rel(p, repo_root) for p in artifacts],
        "artifact_hashes": {_rel(p, repo_root): _sha256(p) for p in artifacts},
        "checks": {
            "packet_rows_expected": 8,
            "packet_rows_observed": len(transition_rows),
            "reason_code_transition_consistent": bool(behavior.get("reason_code_transition_consistent")),
            "directional_consistency_supported": bool(directional.get("directional_consistency_supported")),
            "verdict": str(report.get("verdict")),
        },
    }
    _write_json(out_root / "p21e_root_manifest_v1.json", manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "row_count": len(transition_rows),
                "verdict": report.get("verdict"),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
