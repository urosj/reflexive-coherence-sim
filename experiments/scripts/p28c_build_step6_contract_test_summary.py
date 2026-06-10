#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step6_contract_test_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28c" / "step6-contract-test-summary-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28c_step6_contract_test_summary.md"
STEP3_PATH = ROOT / "experiments" / "configs" / "p28c_step3_default_off_flag_plumbing_summary_v1.json"
STEP4_PATH = ROOT / "experiments" / "configs" / "p28c_step4_read_only_tensor_payload_summary_v1.json"
STEP4_AUDIT_PATH = ROOT / "experiments" / "configs" / "p28c_step4_tensor_payload_audit_readiness_v1.json"
STEP5_PATH = ROOT / "experiments" / "configs" / "p28c_step5_field_dump_behavior_regression_v1.json"
STEP3_DEFAULT_OFF_LOG = ROOT / "outputs" / "p28c" / "step3-default-off-flag-plumbing-v1" / "default_off_smoke.log"
STEP4_DEFAULT_OFF_LOG = ROOT / "outputs" / "p28c" / "step4-read-only-tensor-payloads-v1" / "default_off_smoke.log"


SCALAR_LINE_PREFIXES = [
    "[HEADLESS DONE]",
    "[HOOKS]",
    "[EVENT]",
    "[NONLOCAL]",
    "[OPERATOR]",
]


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _scalar_lines(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    out: dict[str, str] = {}
    for prefix in SCALAR_LINE_PREFIXES:
        matched = [line for line in lines if line.startswith(prefix)]
        out[prefix] = matched[-1] if matched else ""
    return out


def _extract_test_names(path: Path) -> list[str]:
    src = path.read_text(encoding="utf-8")
    return re.findall(r"^def (test_p28c_[a-zA-Z0-9_]+)\(", src, flags=re.M)


def build_summary() -> dict:
    step3 = _load_json(STEP3_PATH)
    step4 = _load_json(STEP4_PATH)
    step4_audit = _load_json(STEP4_AUDIT_PATH)
    step5 = _load_json(STEP5_PATH)
    test_file = ROOT / "tests" / "test_p28_l1r_example_report.py"
    scalar_before = _scalar_lines(STEP3_DEFAULT_OFF_LOG)
    scalar_after = _scalar_lines(STEP4_DEFAULT_OFF_LOG)
    p28c_tests = _extract_test_names(test_file)
    required_test_names = [
        "test_p28c_step3_plumbs_flag_as_metadata_only_without_tensor_payloads",
        "test_p28c_step4_emits_read_only_tensor_payloads_only_under_flag",
        "test_p28c_step4_audit_allows_step5_after_no_payload_leakage",
        "test_p28c_step5_preserves_existing_field_dump_behavior",
    ]
    checks = {
        "default_off_fixture_test_present": required_test_names[0] in p28c_tests,
        "default_on_fixture_test_present": required_test_names[1] in p28c_tests,
        "metadata_contract_test_present": required_test_names[0] in p28c_tests and required_test_names[1] in p28c_tests,
        "step4_audit_fixture_test_present": required_test_names[2] in p28c_tests,
        "step5_dump_behavior_test_present": required_test_names[3] in p28c_tests,
        "default_off_no_tensor_fields_locked": (
            step3["default_off_run"]["tensor_field_keys"] == []
            and step4["default_off_run"]["operator_tensor_field_keys"] == []
            and step5["default_off_run"]["operator_tensor_field_keys"] == []
        ),
        "default_on_required_fields_locked": step4["comparisons"]["default_on_required_tensor_fields_present"],
        "default_on_preferred_fields_locked": step4["comparisons"]["default_on_preferred_tensor_fields_present"],
        "metadata_flag_and_contract_locked": step4["comparisons"]["metadata_records_flag_state_and_contract"],
        "no_semantic_change_scalar_default_off_smoke": scalar_before == scalar_after,
        "read_only_no_payload_leakage_audit_locked": step4_audit["verdict"]["status"]
        == "step4_read_only_tensor_payloads_step5_allowed",
        "field_dump_controls_locked": step5["verdict"]["status"] == "field_dump_behavior_preserved",
    }
    all_pass = all(checks.values())
    return {
        "schema_id": "p28c_step6_contract_test_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "step_id": "step_6",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Confirm P28C Step 6 contract tests lock default-off absence, default-on presence, metadata, dump controls, and default-off scalar behavior.",
        "source_refs": {
            "test_file": "tests/test_p28_l1r_example_report.py",
            "step3_summary": "experiments/configs/p28c_step3_default_off_flag_plumbing_summary_v1.json",
            "step4_summary": "experiments/configs/p28c_step4_read_only_tensor_payload_summary_v1.json",
            "step4_audit": "experiments/configs/p28c_step4_tensor_payload_audit_readiness_v1.json",
            "step5_summary": "experiments/configs/p28c_step5_field_dump_behavior_regression_v1.json",
        },
        "p28c_contract_tests": p28c_tests,
        "required_test_names": required_test_names,
        "default_off_scalar_before_step4": scalar_before,
        "default_off_scalar_after_step4": scalar_after,
        "checks": checks,
        "verdict": {
            "status": "contract_tests_locked" if all_pass else "contract_tests_incomplete",
            "step6_pass": all_pass,
            "summary": (
                "Step 6 contract tests lock default-off absence, default-on tensor presence, metadata, field-dump controls, and default-off scalar behavior."
                if all_pass
                else "Step 6 contract tests are incomplete; inspect failed checks before proceeding."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 7 - Run Default-Off Regression",
            "guard": "Run focused suite and default-off smoke after contract tests are locked.",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 6 - Contract Test Summary",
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
