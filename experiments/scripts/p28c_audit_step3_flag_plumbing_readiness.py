#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RUNTIME_PATH = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
STEP3_PATH = ROOT / "experiments" / "configs" / "p28c_step3_default_off_flag_plumbing_summary_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step3_flag_plumbing_audit_readiness_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28c" / "step3-flag-plumbing-audit-readiness-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28c_step3_flag_plumbing_audit_readiness.md"


EXPECTED_DEFAULT_EXPR = 'OPERATOR_TENSOR_DUMP_ENABLED = os.environ.get(OPERATOR_TENSOR_DUMP_ENV, "0").strip() == "1"'
FORBIDDEN_BRANCH_PATTERNS = [
    "if OPERATOR_TENSOR_DUMP_ENABLED",
    "elif OPERATOR_TENSOR_DUMP_ENABLED",
    "while OPERATOR_TENSOR_DUMP_ENABLED",
]
CONTROL_REGION_STARTS = [
    "def update_metric_from_K",
    "def step_core",
    "def step_events",
    "def step_domain",
]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _extract_function_signature(src: str, name: str) -> str:
    match = re.search(rf"^def {name}\((.*?)\)\s*(?:->[^:]+)?:", src, flags=re.M | re.S)
    return match.group(0).replace("\n", " ") if match else ""


def _line_numbers(src: str, needle: str) -> list[int]:
    return [idx for idx, line in enumerate(src.splitlines(), start=1) if needle in line]


def build_summary() -> dict:
    src = RUNTIME_PATH.read_text(encoding="utf-8")
    step3 = _load(STEP3_PATH)
    occurrences = {
        token: _line_numbers(src, token)
        for token in [
            "OPERATOR_TENSOR_DUMP_ENABLED",
            "operator_tensor_dump_enabled",
            "operator_tensor_telemetry_contract_id",
            "operator_tensor_telemetry_contract_version",
            "operator_tensor_runtime_script_hash",
            "operator_tensor_coordinate_convention",
            "operator_tensor_stage_semantics",
        ]
    }
    signatures = {
        "update_metric_from_K": _extract_function_signature(src, "update_metric_from_K"),
        "step_core": _extract_function_signature(src, "step_core"),
    }
    forbidden_branches_found = [
        {"pattern": pattern, "lines": _line_numbers(src, pattern)}
        for pattern in FORBIDDEN_BRANCH_PATTERNS
        if _line_numbers(src, pattern)
    ]
    control_mentions = {}
    for start in CONTROL_REGION_STARTS:
        start_idx = src.find(start)
        if start_idx < 0:
            continue
        next_def = src.find("\ndef ", start_idx + 1)
        region = src[start_idx:] if next_def < 0 else src[start_idx:next_def]
        control_mentions[start] = "OPERATOR_TENSOR_DUMP_ENABLED" in region
    default_off = step3["default_off_run"]
    default_on = step3["default_on_run"]
    audit_checks = {
        "default_expression_exact_false_only": EXPECTED_DEFAULT_EXPR in src,
        "truthy_variants_not_enabled_by_parser": EXPECTED_DEFAULT_EXPR in src and "== \"1\"" in EXPECTED_DEFAULT_EXPR,
        "no_solver_branch_depends_on_flag": not forbidden_branches_found,
        "no_control_function_mentions_flag": not any(control_mentions.values()),
        "return_signatures_recorded": bool(signatures["update_metric_from_K"]) and bool(signatures["step_core"]),
        "metadata_records_false_true": (
            default_off["operator_tensor_dump_enabled"] is False
            and default_on["operator_tensor_dump_enabled"] is True
        ),
        "metadata_records_contract_version": (
            default_off["operator_tensor_telemetry_contract_version"] == "1.0.0"
            and default_on["operator_tensor_telemetry_contract_version"] == "1.0.0"
        ),
        "metadata_records_runtime_hash": (
            default_off["operator_tensor_runtime_script_hash"] == default_off["sim_script_hash"]
            and default_on["operator_tensor_runtime_script_hash"] == default_on["sim_script_hash"]
        ),
        "default_off_field_keys_match_step1": step3["comparisons"]["default_off_field_keys_match_step1_freeze"],
        "default_on_field_keys_match_step1": step3["comparisons"]["default_on_field_keys_match_step1_freeze"],
        "no_tensor_payloads_emitted": step3["comparisons"]["no_tensor_payloads_emitted"],
    }
    all_pass = all(audit_checks.values())
    return {
        "schema_id": "p28c_step3_flag_plumbing_audit_readiness_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Audit Step 3 as pure flag plumbing before adding tensor payloads in Step 4.",
        "source_refs": {
            "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
            "step3_summary": "experiments/configs/p28c_step3_default_off_flag_plumbing_summary_v1.json",
        },
        "audit_checks": audit_checks,
        "occurrences": occurrences,
        "forbidden_branches_found": forbidden_branches_found,
        "control_function_flag_mentions": control_mentions,
        "function_signatures": signatures,
        "gate_answers": {
            "flag_is_exact_opt_in_one_only": audit_checks["default_expression_exact_false_only"],
            "flag_is_metadata_only_so_far": (
                audit_checks["no_solver_branch_depends_on_flag"]
                and audit_checks["no_control_function_mentions_flag"]
                and audit_checks["no_tensor_payloads_emitted"]
            ),
            "default_off_inventory_matches_step1_exactly": audit_checks["default_off_field_keys_match_step1"],
            "default_on_is_harmless_before_payloads": (
                audit_checks["metadata_records_false_true"]
                and audit_checks["default_on_field_keys_match_step1"]
                and audit_checks["no_tensor_payloads_emitted"]
            ),
        },
        "verdict": {
            "status": "step3_pure_flag_plumbing_step4_allowed" if all_pass else "step3_audit_blocked",
            "all_required_checks_pass": all_pass,
            "summary": (
                "Step 3 is pure flag plumbing. Step 4 may add read-only tensor hook payloads under the explicit flag."
                if all_pass
                else "Step 3 is not pure enough for Step 4; fix audit failures before adding payloads."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 4 - Add Read-Only Tensor Hook Payloads",
            "allowed_scope": "tensor hook payloads only under RC_READBACK_OPERATOR_TENSOR_DUMP=1",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 3 Flag Plumbing Audit",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Gate Answers",
        "",
    ]
    for key, value in summary["gate_answers"].items():
        lines.append(f"- `{key}`: `{value}`")
    failed = [key for key, value in summary["audit_checks"].items() if not value]
    lines.extend(["", "## Failed Checks", ""])
    lines.extend([f"- `{key}`" for key in failed] or ["- none"])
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
