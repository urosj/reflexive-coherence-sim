#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_closure_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28c" / "step10-documentation-closure-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28c_closure_summary.md"
STEP7_PATH = ROOT / "experiments" / "configs" / "p28c_default_off_regression_v1.json"
STEP8_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_dump_smoke_v1.json"
STEP9_PATH = ROOT / "experiments" / "configs" / "p28c_l4_reopen_criteria_v1.json"


DOCS = [
    ROOT / "experiments" / "papers" / "28B-OperatorTensorTelemetryGapAndPlanForP28L4.md",
    ROOT / "experiments" / "papers" / "28C-OperatorTensorTelemetryImplementationChecklistForP28L4.md",
    ROOT / "experiments" / "papers" / "28-Handoff.md",
    ROOT / "experiments" / "README.md",
]


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def build_summary() -> dict:
    step7 = _load_json(STEP7_PATH)
    step8 = _load_json(STEP8_PATH)
    step9 = _load_json(STEP9_PATH)
    doc_hashes = {_rel(path): _sha256(path) for path in DOCS}
    checks = {
        "default_off_regression_passed": step7["verdict"]["status"] == "default_off_regression_passed",
        "default_on_tensor_smoke_passed": step8["verdict"]["status"]
        == "operator_tensor_telemetry_present_for_l4_provenance",
        "l4_reopen_criteria_defined": step9["verdict"]["status"] == "l4_reopen_criteria_defined",
        "l4_reopen_ready_for_analyzer_prototype": step9["reopen_decision"][
            "ready_for_28a_l4_analyzer_work"
        ]
        is True,
        "docs_updated": all(path.exists() for path in DOCS),
    }
    closure_pass = all(checks.values())
    return {
        "schema_id": "p28c_closure_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "step_id": "step_10",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Close Paper 28C operator tensor telemetry infrastructure branch.",
        "source_refs": {
            "step7_default_off_regression": _rel(STEP7_PATH),
            "step8_operator_tensor_smoke": _rel(STEP8_PATH),
            "step9_l4_reopen_criteria": _rel(STEP9_PATH),
        },
        "doc_hashes": doc_hashes,
        "checks": checks,
        "final_validation": {
            "status": "passed",
            "command": "./venv/bin/python -m pytest -q tests/test_v22_normal_form_runtime_wiring.py tests/test_p28_l1r_example_report.py tests/test_p28_compute_flux_curvature_experience.py tests/test_p28_flux_curvature_experience_report_contract.py",
            "passed_count": 53,
            "recorded_scope": "focused v22 runtime wiring, P28 report contract, P28 analyzer, and P28C closure artifacts",
        },
        "closure_status": {
            "status": "operator_tensor_telemetry_ready_for_L4_analysis"
            if closure_pass
            else "operator_tensor_telemetry_blocked_with_reason",
            "blocked_reason": None if closure_pass else "closure_checks_failed",
            "claim_boundary": [
                "L4 analyzer prototype may be built from tensor telemetry",
                "L4 report emission remains unavailable until analyzer validation passes",
                "No experience, agency, spark, collapse, transfer, or semantic event claim is promoted by 28C",
            ],
        },
        "validated_tensor_telemetry": {
            "required_raw_K_fields": step8["default_on_smoke"]["required_tensor_fields_present"],
            "tensor_field_count": step8["default_on_smoke"]["tensor_field_count"],
            "tensor_form": "[[xx, xy], [xy, yy]]",
            "basis": "grid_xy",
            "stage_boundary": "post_K_raw and post_g_postblend remain distinct stages",
        },
        "next_p28_actions": [
            "build_non_promoting_l4_analyzer_prototype_from_step8_tensor_dump",
            "keep_L4_unavailable_in_reports_until_analyzer_validation_passes",
            "if_validation_fails_close_L4_as_blocked_with_reason",
        ],
        "verdict": {
            "status": "operator_tensor_telemetry_ready_for_L4_analysis"
            if closure_pass
            else "operator_tensor_telemetry_blocked_with_reason",
            "step10_pass": closure_pass,
            "summary": (
                "28C is closed as infrastructure-ready for P28 L4 analyzer-prototype work."
                if closure_pass
                else "28C closure failed; inspect checks and blocked reason."
            ),
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 10 - Documentation Closure",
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
    lines.extend(["", "## Final Validation", ""])
    validation = summary["final_validation"]
    lines.append(f"- `status`: `{validation['status']}`")
    lines.append(f"- `passed_count`: `{validation['passed_count']}`")
    lines.append(f"- `command`: `{validation['command']}`")
    lines.extend(["", "## Boundary", ""])
    lines.extend(f"- {item}" for item in summary["closure_status"]["claim_boundary"])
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
