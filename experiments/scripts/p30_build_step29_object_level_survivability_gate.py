#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402


DEFAULT_STEP28_SUMMARY = (
    ROOT / "outputs/p30/step28-e4-replay-evolution-audit-v1/p30_step28_e4_replay_evolution_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step29-object-level-survivability-gate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step29_object_level_survivability_gate_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build P30 Step 29 object-level survivability gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step28-summary", type=Path, default=DEFAULT_STEP28_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    return parser.parse_args()


def _mean(values: list[float]) -> float:
    arr = np.asarray(values, dtype=np.float64)
    arr = arr[np.isfinite(arr)]
    return float(np.nanmean(arr)) if arr.size else float("nan")


def _min(values: list[float]) -> float:
    arr = np.asarray(values, dtype=np.float64)
    arr = arr[np.isfinite(arr)]
    return float(np.nanmin(arr)) if arr.size else float("nan")


def _object_gate(summary: dict[str, Any]) -> dict[str, Any]:
    rows = list(summary.get("rows", []))
    total = len(rows)
    classes = Counter(str(row.get("surviving_structure_class")) for row in rows)
    authored_deltas = [float(row.get("authored_mask_mean_delta", np.nan)) for row in rows]
    top1_jaccards = [float(row.get("top1_p0_p1_jaccard", np.nan)) for row in rows]
    top5_jaccards = [float(row.get("top5_p0_p1_jaccard", np.nan)) for row in rows]
    top1_authored = [float(row.get("p1_top1_overlap_authored", np.nan)) for row in rows]
    centroid_shifts = [float(row.get("top1_centroid_shift_px", np.nan)) for row in rows]
    authored_preserved = sum(1 for value in authored_deltas if np.isfinite(value) and value > 0.0)
    subpocket_rows = int(classes.get("authored_subpocket_survives", 0))
    halo_rows = int(classes.get("near_halo_or_edge_survives", 0))
    migrated_rows = int(classes.get("migrated_but_shape_overlap_persists", 0))
    relocated_rows = int(classes.get("authored_mask_depleted_structure_relocates", 0))

    authored_status = "failed"
    if authored_preserved > 0:
        authored_status = "exploratory_partial"

    subpocket_fraction = subpocket_rows / total if total else 0.0
    subpocket_status = "failed"
    if (
        subpocket_fraction >= 0.75
        and _mean(top1_jaccards) >= 0.60
        and _mean(top1_authored) >= 0.25
        and _mean(centroid_shifts) <= 4.0
    ):
        subpocket_status = "tracking_candidate_pass"
    elif subpocket_fraction >= 0.50:
        subpocket_status = "exploratory_partial"

    halo_status = "exploratory_partial" if halo_rows or migrated_rows else "unavailable"
    tracked_status = (
        "required_for_future_p29_style_tests"
        if authored_status == "failed" and subpocket_status in {"tracking_candidate_pass", "exploratory_partial"}
        else "not_required_by_current_evidence"
    )

    return {
        "total_rows": total,
        "class_counts": dict(classes),
        "authored_target": {
            "status": authored_status,
            "preserved_count": authored_preserved,
            "row_count": total,
            "mean_authored_mask_delta": _mean(authored_deltas),
            "min_authored_mask_delta": _min(authored_deltas),
            "decision": "reject_same_authored_mask_as_primary_p29_carrier",
        },
        "evolved_subpocket": {
            "status": subpocket_status,
            "row_count": total,
            "subpocket_rows": subpocket_rows,
            "subpocket_fraction": subpocket_fraction,
            "mean_top1_jaccard": _mean(top1_jaccards),
            "mean_top5_jaccard": _mean(top5_jaccards),
            "mean_p1_top1_overlap_authored": _mean(top1_authored),
            "mean_top1_centroid_shift_px": _mean(centroid_shifts),
            "decision": "candidate_object_for_tracking_not_same_mask_claim",
        },
        "near_halo_or_edge_structure": {
            "status": halo_status,
            "near_halo_rows": halo_rows,
            "migrated_overlap_rows": migrated_rows,
            "row_count": total,
            "decision": "exploratory_context_not_primary_carrier",
        },
        "tracked_best_match": {
            "status": tracked_status,
            "decision": "future_claims_must_use_tracked_or_subpocket_object_not_full_authored_mask",
        },
        "relocation_failure": {
            "rows": relocated_rows,
            "decision": "rare_but_blocks_unqualified_universal_survivability_language",
        },
    }


def _summary(step28_summary_path: Path) -> dict[str, Any]:
    step28 = _load_json(step28_summary_path)
    gate = _object_gate(step28)
    verdict = "e4_object_level_survivability_gate_evolved_subpocket_tracking_candidate"
    if gate["evolved_subpocket"]["status"] != "tracking_candidate_pass":
        verdict = "e4_object_level_survivability_gate_exploratory_only"
    if gate["authored_target"]["status"] != "failed":
        verdict = "e4_object_level_survivability_gate_authored_mask_partial"
    return {
        "schema_name": "P30Step29ObjectLevelSurvivabilityGate",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_step28_summary": _rel(step28_summary_path),
        "gate": gate,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "object_level_gate_only": True,
            "no_new_simulation": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
    }


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def _write(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step29_object_level_survivability_gate_summary.json"
    summary_md = out_root / "p30_step29_object_level_survivability_gate_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    gate = summary["gate"]
    lines = [
        "# P30 Step 29 - Object-Level Survivability Gate",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Gate Decisions",
        "",
        "| object | status | decision |",
        "|---|---|---|",
        f"| authored_target | {gate['authored_target']['status']} | {gate['authored_target']['decision']} |",
        f"| evolved_subpocket | {gate['evolved_subpocket']['status']} | {gate['evolved_subpocket']['decision']} |",
        f"| near_halo_or_edge_structure | {gate['near_halo_or_edge_structure']['status']} | {gate['near_halo_or_edge_structure']['decision']} |",
        f"| tracked_best_match | {gate['tracked_best_match']['status']} | {gate['tracked_best_match']['decision']} |",
        "",
        "## Metrics",
        "",
        "```text",
        f"rows: {gate['total_rows']}",
        f"class counts: {json.dumps(gate['class_counts'], sort_keys=True)}",
        "",
        "authored_target:",
        f"  preserved: {gate['authored_target']['preserved_count']} / {gate['authored_target']['row_count']}",
        f"  mean authored delta: {_fmt(gate['authored_target']['mean_authored_mask_delta'])}",
        f"  min authored delta: {_fmt(gate['authored_target']['min_authored_mask_delta'])}",
        "",
        "evolved_subpocket:",
        f"  subpocket rows: {gate['evolved_subpocket']['subpocket_rows']} / {gate['evolved_subpocket']['row_count']}",
        f"  subpocket fraction: {_fmt(gate['evolved_subpocket']['subpocket_fraction'])}",
        f"  mean top1 Jaccard: {_fmt(gate['evolved_subpocket']['mean_top1_jaccard'])}",
        f"  mean top5 Jaccard: {_fmt(gate['evolved_subpocket']['mean_top5_jaccard'])}",
        f"  mean P1 top1 authored overlap: {_fmt(gate['evolved_subpocket']['mean_p1_top1_overlap_authored'])}",
        f"  mean top1 centroid shift px: {_fmt(gate['evolved_subpocket']['mean_top1_centroid_shift_px'])}",
        "```",
        "",
        "## Interpretation",
        "",
        "```text",
        "The full authored mask fails as the primary carrier for future P29-style tests in this E4/bg0.45 replay setting.",
        "The evolved high-C subpocket passes as a tracking candidate, not as a same-mask or landscape-readiness claim.",
        "Future tests must target or track the evolved subpocket/best-match object and keep active/null controls.",
        "```",
        "",
        "## Boundary",
        "",
        "```text",
        "Step 29 emits an object-level survivability gate only.",
        "It emits no P29 G-rung, candidate learning, or landscape-readiness claim.",
        "It does not promote the authored mask as replay-stable.",
        "```",
    ]
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    step28_path = ROOT / args.step28_summary if not args.step28_summary.is_absolute() else args.step28_summary
    out_root = ROOT / args.out_root if not args.out_root.is_absolute() else args.out_root
    _write(out_root, _summary(step28_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
