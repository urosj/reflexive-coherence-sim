#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "outputs/p30/step7-p29-pressure-ecology-audit-v1"
SUMMARY_JSON = OUT_DIR / "p30_step7_p29_pressure_ecology_audit.json"
SUMMARY_MD = OUT_DIR / "p30_step7_p29_pressure_ecology_audit.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step7_p29_pressure_ecology_audit_v1.json"

STEP21 = ROOT / "outputs/p29/step21-evolved-pocket-g5-g6-synthesis-v1/p29_step21_evolved_pocket_g5_g6_synthesis_summary_v1.json"
STEP23 = ROOT / "outputs/p29/step23-pocket-size-selection-bias-v1/seed2703/p29_step23_pocket_size_selection_bias_summary_v1.json"
STEP24 = ROOT / "outputs/p29/step24-fingerprint-continuation-v1/seed2703/p29_step24_fingerprint_continuation_summary_v1.md"
STEP25 = ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/p29_step25_fingerprint_cross_seed_replication_summary_v1.md"
STEP29 = ROOT / "outputs/p29/step29-local-null-audit-v1/p29_step29_local_null_audit_summary_v1.json"
STEP31 = ROOT / "outputs/p29/step31-structured-candidate-rerun-v1/p29_step31_structured_candidate_rerun_summary_v1.json"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _safe_min(values: list[Any]) -> float | None:
    finite = [float(v) for v in values if isinstance(v, (int, float)) and np.isfinite(float(v))]
    return float(min(finite)) if finite else None


def _safe_mean(values: list[Any]) -> float | None:
    finite = [float(v) for v in values if isinstance(v, (int, float)) and np.isfinite(float(v))]
    return float(np.mean(finite)) if finite else None


def _step21_summary(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "verdict": data.get("verdict"),
        "aggregate": data.get("aggregate", {}),
        "region_summaries": data.get("region_summaries", []),
        "interpretation": data.get("interpretation"),
    }


def _step23_summary(data: dict[str, Any]) -> dict[str, Any]:
    rows = data.get("rows", [])
    active_fail_count = 0
    same_area_emit_count = 0
    for row in rows:
        label = str(row.get("label", ""))
        regions = row.get("regions", [])
        if "active" in label:
            active_fail_count += sum(1 for region in regions if region.get("G4_status") != "emitted")
        if any(token in label for token in ("random_same_area", "lowC_same_area")):
            same_area_emit_count += sum(1 for region in regions if region.get("G4_status") == "emitted")
    return {
        "verdict": data.get("verdict"),
        "aggregate": data.get("aggregate", {}),
        "active_null_pocket_failed_G4_count": active_fail_count,
        "same_area_control_G4_emitted_count": same_area_emit_count,
        "interpretation": data.get("interpretation"),
    }


def _step29_summary(data: dict[str, Any]) -> dict[str, Any]:
    rows = data.get("rows", [])
    shifted_minus_ratios = []
    for row in rows:
        context = row.get("delayed_C_context", {})
        shifted_minus_ratios.append(context.get("shifted_mean_over_target_mean"))
    return {
        "verdict": data.get("verdict"),
        "aggregate": data.get("aggregate", {}),
        "target_minus_shifted_min": _safe_min(
            [row.get("step28_metrics", {}).get("target_minus_shifted_C_response_delta") for row in rows]
        ),
        "target_minus_shifted_mean": _safe_mean(
            [row.get("step28_metrics", {}).get("target_minus_shifted_C_response_delta") for row in rows]
        ),
        "shifted_mean_over_target_mean_mean": _safe_mean(shifted_minus_ratios),
        "confounded_count": data.get("aggregate", {}).get("confounded_count"),
        "valid_margin_insufficient_count": data.get("aggregate", {}).get("valid_margin_insufficient_count"),
        "reason": (
            "shifted/local nulls were valid blockers; they were not obvious same-pocket, high-C-pocket, "
            "or higher-C-context artifacts"
        ),
    }


def _step31_summary(data: dict[str, Any]) -> dict[str, Any]:
    rows = data.get("rows", [])
    return {
        "verdict": data.get("verdict"),
        "aggregate": data.get("aggregate", {}),
        "target_minus_active_min": data.get("aggregate", {}).get("target_minus_active_min"),
        "target_minus_shifted_min": data.get("aggregate", {}).get("target_minus_shifted_min"),
        "target_minus_active_mean": _safe_mean(
            [row.get("target_minus_max_active_null_C_response_delta") for row in rows]
        ),
        "target_minus_shifted_mean": _safe_mean(
            [row.get("target_minus_max_shifted_C_response_delta") for row in rows]
        ),
        "local_null_blocked_all_rows": all(row.get("G3_gate_status") == "failed_margin" for row in rows),
        "active_null_positive_all_rows": all(
            row.get("G4_gate_status") == "active_null_margin_pass_G3_failed" for row in rows
        ),
    }


def build_summary() -> dict[str, Any]:
    step21 = _step21_summary(_load_json(STEP21))
    step23 = _step23_summary(_load_json(STEP23))
    step29 = _step29_summary(_load_json(STEP29))
    step31 = _step31_summary(_load_json(STEP31))
    source_refs = [_rel(path) for path in (STEP21, STEP23, STEP24, STEP25, STEP29, STEP31) if path.exists()]

    return {
        "schema_name": "P30Step7P29PressureEcologyAudit",
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": "p29_pressure_branch_support_ecology_audit_active_positive_local_null_blocked",
        "source_refs": source_refs,
        "evolved_pocket_branch": step21,
        "same_area_and_active_pocket_control": step23,
        "local_null_audit": step29,
        "structured_candidate_rerun": step31,
        "ecology_interpretation": {
            "authored_target_vs_evolved_pocket": (
                "Evolved high-C pockets are behaviorally useful localizations, but Step 23 blocks unique "
                "evolved-pocket superiority because same-area authored controls can also emit G4."
            ),
            "target_vs_active_null": (
                "The pressure scaffold can beat active nulls, so the signal is not just ordinary active-region response."
            ),
            "target_vs_shifted_local_null": (
                "The delayed/tracked branch remains local-null blocked. Step 29 found shifted nulls valid rather than "
                "confounded by same-pocket/high-C overlap, and Step 31 replicated active-positive/local-null-blocked behavior."
            ),
            "support_regime_conclusion": (
                "The current pressure branch is best treated as authored-scaffold-internal susceptibility with unresolved "
                "local support-regime specificity, not as retained authored-mask survivability or candidate learning closure."
            ),
        },
        "p30_step7_decision": {
            "D4_null_comparability_status": "partially_diagnostic_from_p29_summaries",
            "D5_survivability_status": "unavailable",
            "local_null_blocker_status": "valid_blocker_for_delayed_pressure_branch",
            "future_requirement": (
                "Future P29-style tests need explicit target/local-null support-regime comparability before G3/G4 promotion."
            ),
        },
        "claim_boundary": {
            "no_learning_claim": True,
            "no_aftereffect_promotion_from_p30": True,
            "no_survivability_claim": True,
            "no_unique_evolved_pocket_superiority": True,
            "no_global_landscape_quality_claim": True,
        },
    }


def _fmt(value: Any, digits: int = 4) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.{digits}f}"
    return "null"


def write_markdown(summary: dict[str, Any]) -> None:
    step21 = summary["evolved_pocket_branch"]
    step23 = summary["same_area_and_active_pocket_control"]
    step29 = summary["local_null_audit"]
    step31 = summary["structured_candidate_rerun"]
    lines = [
        "# P30 Step 7 - P29 Pressure-Branch Ecology Audit",
        "",
        f"Date: {summary['generated_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Source Evidence",
        "",
    ]
    for ref in summary["source_refs"]:
        lines.append(f"- `{ref}`")

    lines.extend(
        [
            "",
            "## Evolved Pocket Branch",
            "",
            "```text",
            f"verdict: {step21['verdict']}",
            f"rows: {step21['aggregate'].get('row_count')}",
            f"seeds: {step21['aggregate'].get('seed_count')}",
            f"G5_computed: {step21['aggregate'].get('G5_computed_count')}",
            f"G6_computed: {step21['aggregate'].get('G6_computed_count')}",
            "```",
            "",
            "Step 21 supports an evolved-pocket branch, but Step 23 blocks a unique evolved-pocket-superiority claim.",
            "",
            "## Same-Area / Active-Pocket Control",
            "",
            "```text",
            f"verdict: {step23['verdict']}",
            f"same_area_G4_emitted_count: {step23['same_area_control_G4_emitted_count']}",
            f"active_null_pocket_failed_G4_count: {step23['active_null_pocket_failed_G4_count']}",
            "```",
            "",
            "## Shifted/Local Null Audit",
            "",
            "```text",
            f"verdict: {step29['verdict']}",
            f"rows: {step29['aggregate'].get('row_count')}",
            f"confounded_count: {step29['confounded_count']}",
            f"valid_margin_insufficient_count: {step29['valid_margin_insufficient_count']}",
            f"target_minus_shifted_min: {_fmt(step29['target_minus_shifted_min'])}",
            f"target_minus_shifted_mean: {_fmt(step29['target_minus_shifted_mean'])}",
            f"shifted_mean_over_target_mean_mean: {_fmt(step29['shifted_mean_over_target_mean_mean'])}",
            "```",
            "",
            "Step 29 indicates the shifted/local-null conflict is a valid blocker, not a simple null-construction artifact.",
            "",
            "## Structured Candidate Rerun",
            "",
            "```text",
            f"verdict: {step31['verdict']}",
            f"rows: {step31['aggregate'].get('row_count')}",
            f"active_null_margin_pass_count: {step31['aggregate'].get('active_null_margin_pass_count')}",
            f"target_minus_active_min: {_fmt(step31['target_minus_active_min'])}",
            f"target_minus_shifted_min: {_fmt(step31['target_minus_shifted_min'])}",
            f"target_minus_active_mean: {_fmt(step31['target_minus_active_mean'])}",
            f"target_minus_shifted_mean: {_fmt(step31['target_minus_shifted_mean'])}",
            "```",
            "",
            "## P30 Interpretation",
            "",
            "```text",
            "The pressure branch is active-null-positive but local-null blocked in the delayed/tracked rerun.",
            "Evolved pockets and fingerprint-compatible authored-scaffold subregions remain useful positive localizations.",
            "However, support-regime specificity is not resolved well enough to treat the branch as retained scaffold survivability.",
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "No P30 learning or aftereffect promotion is emitted.",
            "No D5 survivability claim is emitted.",
            "No unique evolved-pocket superiority claim is emitted.",
            "Future P29-style tests need explicit target/local-null support-regime comparability before G3/G4 promotion.",
            "```",
        ]
    )
    SUMMARY_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = build_summary()
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(summary)
    print(SUMMARY_MD)
    print(SUMMARY_JSON)
    print(SUMMARY_CONFIG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
