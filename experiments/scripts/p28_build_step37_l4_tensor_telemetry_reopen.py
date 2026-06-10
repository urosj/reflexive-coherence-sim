#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step37_l4_tensor_telemetry_reopen_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step37-l4-tensor-telemetry-reopen-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step37_l4_tensor_telemetry_reopen_summary.md"

STEP36_PATH = ROOT / "experiments" / "configs" / "p28_step36_l4_operator_provenance_inventory_v1.json"
P28C_CLOSURE_PATH = ROOT / "experiments" / "configs" / "p28c_closure_summary_v1.json"
P28C_SMOKE_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_dump_smoke_v1.json"
P28C_REOPEN_PATH = ROOT / "experiments" / "configs" / "p28c_l4_reopen_criteria_v1.json"


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def build_summary() -> dict:
    step36 = _load_json(STEP36_PATH)
    p28c_closure = _load_json(P28C_CLOSURE_PATH)
    p28c_smoke = _load_json(P28C_SMOKE_PATH)
    p28c_reopen = _load_json(P28C_REOPEN_PATH)

    smoke = p28c_smoke["default_on_smoke"]
    required = smoke["required_tensor_fields_present"]
    preferred = smoke["preferred_tensor_fields_present"]
    checks = {
        "step36_blocked_old_artifacts": step36["verdict"]["status"]
        == "L4_blocked_current_artifacts_operator_tensor_provenance_missing",
        "p28c_operator_tensor_telemetry_ready": p28c_closure["verdict"]["status"]
        == "operator_tensor_telemetry_ready_for_L4_analysis",
        "p28c_l4_reopen_criteria_satisfied": p28c_reopen["reopen_decision"][
            "ready_for_28a_l4_analyzer_work"
        ]
        is True,
        "required_raw_K_tensor_fields_present": required
        == [
            "post_K_raw__K_raw_xx_field",
            "post_K_raw__K_raw_xy_field",
            "post_K_raw__K_raw_yy_field",
        ],
        "preferred_tensor_fields_present": len(preferred) == 12,
        "tensor_form_declared": p28c_closure["validated_tensor_telemetry"]["tensor_form"]
        == "[[xx, xy], [xy, yy]]",
        "default_off_regression_preserved": p28c_closure["checks"]["default_off_regression_passed"] is True,
        "report_l4_still_unavailable_until_analyzer_validation": "L4 report emission remains unavailable until analyzer validation passes"
        in p28c_closure["closure_status"]["claim_boundary"],
    }
    step37_pass = all(checks.values())
    return {
        "schema_id": "p28_step37_l4_tensor_telemetry_reopen_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_37",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Redo the Step-36 L4 provenance decision after Paper 28C opt-in tensor telemetry evidence.",
        "source_refs": {
            "step36_l4_operator_provenance_inventory": _rel(STEP36_PATH),
            "p28c_operator_tensor_smoke": _rel(P28C_SMOKE_PATH),
            "p28c_l4_reopen_criteria": _rel(P28C_REOPEN_PATH),
            "p28c_closure_summary": _rel(P28C_CLOSURE_PATH),
        },
        "checks": checks,
        "step36_result_preserved": {
            "status": step36["verdict"]["status"],
            "interpretation": "Step 36 remains correct for pre-28C/current historical artifacts that store only scalar operator traces.",
        },
        "new_28c_evidence": {
            "status": p28c_closure["verdict"]["status"],
            "operator_tensor_dump_enabled_in_smoke": smoke["operator_tensor_dump_enabled"],
            "required_raw_K_fields": required,
            "preferred_tensor_fields": preferred,
            "tensor_field_count": smoke["tensor_field_count"],
            "tensor_form": p28c_closure["validated_tensor_telemetry"]["tensor_form"],
            "basis": p28c_closure["validated_tensor_telemetry"]["basis"],
            "stage_boundary": p28c_closure["validated_tensor_telemetry"]["stage_boundary"],
        },
        "updated_l4_decision": {
            "historical_artifacts_status": "L4_unavailable_trace_only_operator_context",
            "new_tensor_telemetry_status": "L4_analyzer_prototype_provenance_ready",
            "report_layer_status": "L4_unavailable_until_analyzer_validation",
            "allowed_next_work": [
                "build_non_promoting_l4_analyzer_prototype_from_p28c_step8_tensor_dump",
                "compute candidate J^T K J or related operator-alignment diagnostics with declared tensor stage",
                "compare post_K_raw and post_g_postblend only as distinct stages, never as equivalent tensors",
                "add report-layer fields only after analyzer validation and contract update",
            ],
            "not_allowed": [
                "emit_L4_report_metric_from_telemetry_presence_alone",
                "treat_28C_tensor_payloads_as_experience_evidence",
                "retrofit_L4_to_pre_28C_trace_only_artifacts",
                "collapse_post_K_raw_and_post_g_postblend_stage_semantics",
            ],
        },
        "verdict": {
            "status": "L4_reopened_for_non_promoting_analyzer_prototype"
            if step37_pass
            else "L4_reopen_blocked_with_reason",
            "step37_pass": step37_pass,
            "summary": (
                "28C tensor telemetry supersedes the Step-36 missing-provenance blocker for new opt-in telemetry dumps, "
                "so P28 may proceed to a non-promoting L4 analyzer prototype. L4 remains unavailable in reports until analyzer validation passes."
                if step37_pass
                else "Step 37 failed one or more provenance checks; L4 remains blocked."
            ),
        },
        "next_step_decision": {
            "recommended_step": "Step 38 - Non-Promoting L4 Analyzer Prototype",
            "guard": "Use only 28C tensor telemetry; keep L4 report emission unavailable until analyzer validation and report-contract update.",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28 Step 37 - L4 Tensor Telemetry Reopen",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Checks",
        "",
    ]
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Updated L4 Decision", ""])
    for key, value in summary["updated_l4_decision"].items():
        if isinstance(value, list):
            lines.append(f"- `{key}`:")
            lines.extend(f"  - {item}" for item in value)
        else:
            lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def main() -> None:
    summary = build_summary()
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
