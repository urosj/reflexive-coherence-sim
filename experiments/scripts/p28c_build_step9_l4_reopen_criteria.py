#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_l4_reopen_criteria_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28c" / "step9-l4-reopen-criteria-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28c_l4_reopen_criteria.md"
CONTRACT_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_telemetry_contract_v1.json"
STEP7_PATH = ROOT / "experiments" / "configs" / "p28c_default_off_regression_v1.json"
STEP8_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_dump_smoke_v1.json"
P28_EXAMPLE_PATH = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_l1r_example_v1.json"


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def build_summary() -> dict:
    contract = _load_json(CONTRACT_PATH)
    step7 = _load_json(STEP7_PATH)
    step8 = _load_json(STEP8_PATH)
    p28_example = _load_json(P28_EXAMPLE_PATH)
    smoke = step8["default_on_smoke"]
    criteria = {
        "valid_tensor_telemetry_field_dump_exists": Path(ROOT / smoke["field_dump_ref"]).exists(),
        "required_tensor_fields_present": step8["checks"]["required_tensor_fields_present"],
        "runtime_provenance_metadata_complete": all(
            [
                step8["checks"]["contract_id_matches"],
                step8["checks"]["contract_version_matches"],
                step8["checks"]["coordinate_convention_matches_contract"],
                step8["checks"]["stage_semantics_present"],
                "tensor_form" in contract["tensor_coordinate_convention"],
                contract["tensor_coordinate_convention"]["tensor_form"] == "[[xx, xy], [xy, yy]]",
            ]
        ),
        "default_off_regression_passed": step7["verdict"]["status"] == "default_off_regression_passed",
        "report_contract_keeps_l4_unavailable_until_analyzer_support": (
            p28_example["metric_layers"]["L4_induced_geometry"]["status"] == "unavailable"
            and "L4" in p28_example["analysis_provenance"]["unavailable_layers"]
            and smoke["operator_tensor_l4_availability_hint"] == "tensor_payloads_present_l4_analyzer_not_yet_enabled"
        ),
    }
    ready = all(criteria.values())
    return {
        "schema_id": "p28c_l4_reopen_criteria_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "step_id": "step_9",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Define criteria for returning from 28C infrastructure to 28A/P28 L4 analyzer work.",
        "source_refs": {
            "operator_tensor_contract": _rel(CONTRACT_PATH),
            "step7_default_off_regression": _rel(STEP7_PATH),
            "step8_default_on_tensor_smoke": _rel(STEP8_PATH),
            "p28_report_example": _rel(P28_EXAMPLE_PATH),
            "handoff": "experiments/papers/28-Handoff.md",
        },
        "criteria": criteria,
        "reopen_decision": {
            "status": "p28_l4_reopen_ready_for_analyzer_prototype" if ready else "p28_l4_reopen_not_ready",
            "ready_for_28a_l4_analyzer_work": ready,
            "allowed_next_work": (
                "Build a P28 L4 analyzer prototype from tensor telemetry, keeping L4 report status unavailable until analyzer validation passes."
                if ready
                else "Do not reopen 28A for L4; resolve failed criteria first."
            ),
            "not_allowed": [
                "emit_L4_metric_without_analyzer_validation",
                "treat_tensor_telemetry_as_experience_claim",
                "treat_post_K_raw_as_equivalent_to_post_g_postblend",
                "derive_L4_from_trace_only_fields",
            ],
        },
        "step37_options": [
            "build_l4_analyzer_prototype_from_step8_tensor_dump",
            "close_l4_as_blocked_if_operator_alignment_validation_fails",
            "defer_l4_and_return_to_l2_or_l3_higher_cadence_notes",
        ],
        "verdict": {
            "status": "l4_reopen_criteria_defined",
            "step9_pass": ready,
            "summary": (
                "L4 reopen criteria are defined and currently satisfied for analyzer-prototype work. L4 remains unavailable in reports until analyzer validation passes."
                if ready
                else "L4 reopen criteria are defined but not yet satisfied."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 10 - Documentation Closure",
            "guard": "Close 28C as infrastructure-ready, not as L4 metric/report promotion.",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 9 - L4 Reopen Criteria",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Criteria",
        "",
    ]
    for key, value in summary["criteria"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Reopen Decision", "", f"`{summary['reopen_decision']['status']}`", ""])
    return "\n".join(lines)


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
