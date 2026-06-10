#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
STEP1_PATH = ROOT / "experiments" / "configs" / "p28c_step1_v22_freeze_record_v1.json"
CONTRACT_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_telemetry_contract_v1.json"
STEP2_PATH = ROOT / "experiments" / "configs" / "p28c_step2_tensor_telemetry_contract_summary_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_steps1_2_audit_readiness_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28c" / "steps1-2-audit-readiness-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28c_steps1_2_audit_readiness.md"


RUNTIME_HASH_KEYS = [
    "simulations/active/simulation-v22-cuda.py",
    "simulations/helpers/readback_hooks.py",
    "experiments/scripts/p28_compute_flux_curvature_experience.py",
    "experiments/scripts/p28_flux_curvature_experience_report_contract.py",
    "experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json",
]

DOC_HASH_KEYS = [
    "experiments/papers/28B-OperatorTensorTelemetryGapAndPlanForP28L4.md",
    "experiments/papers/28C-OperatorTensorTelemetryImplementationChecklistForP28L4.md",
]

REQUIRED_CONTRACT_FIELDS = [
    "post_K_raw__K_raw_xx_field",
    "post_K_raw__K_raw_xy_field",
    "post_K_raw__K_raw_yy_field",
]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _hash_status(recorded: dict, keys: list[str]) -> dict:
    rows = {}
    for key in keys:
        current = _sha256(ROOT / key)
        rows[key] = {
            "recorded": recorded.get(key),
            "current": current,
            "matches": recorded.get(key) == current,
        }
    return rows


def build_summary() -> dict:
    step1 = _load(STEP1_PATH)
    contract = _load(CONTRACT_PATH)
    step2 = _load(STEP2_PATH)
    recorded_hashes = step1.get("code_hashes") or {}
    runtime_hash_status = _hash_status(recorded_hashes, RUNTIME_HASH_KEYS)
    doc_hash_status = _hash_status(recorded_hashes, DOC_HASH_KEYS)
    runtime_hashes_match = all(row["matches"] for row in runtime_hash_status.values())
    required = contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"]
    field_inventory = step1["field_key_inventory"]
    audit_checks = {
        "step1_has_code_hashes": all(key in recorded_hashes for key in RUNTIME_HASH_KEYS),
        "step1_runtime_hashes_still_match": runtime_hashes_match,
        "step1_records_exact_test_command": bool(step1["pre_edit_tests"].get("command")),
        "step1_records_exact_smoke_command": bool(step1["default_off_smoke"].get("command")),
        "step1_default_off_environment_explicit": (
            step1["environment_contract"].get("RC_READBACK_OPERATOR_TENSOR_DUMP") == "absent_or_unset"
            and step1["environment_contract"].get("RC_READBACK_FIELD_DUMP") == "1"
        ),
        "step1_field_inventory_machine_readable": (
            isinstance(field_inventory.get("fields"), dict)
            and isinstance(field_inventory.get("field_keys"), list)
            and field_inventory.get("field_key_count") == len(field_inventory.get("fields", {}))
        ),
        "step1_no_tensor_keys_leaked": field_inventory.get("unexpected_operator_tensor_fields_present") == [],
        "step1_smoke_metadata_present": bool(step1["default_off_smoke"].get("device_line"))
        and bool(step1["default_off_smoke"].get("headless_done_line"))
        and bool(step1["default_off_smoke"].get("hooks_line")),
        "step2_contract_stable_path": step2.get("contract_ref") == "experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json",
        "step2_contract_has_schema_version": bool(contract.get("schema_id")) and bool(contract.get("schema_version")),
        "step2_required_fields_exact": required == REQUIRED_CONTRACT_FIELDS,
        "step2_preferred_optional_separated": (
            "preferred_component_fields" in contract["field_sets"]
            and "optional_future_fields" in contract["field_sets"]
            and set(contract["field_sets"]["preferred_component_fields"]).isdisjoint(
                contract["field_sets"]["optional_future_fields"]
            )
        ),
        "step2_trace_only_blocks_l4": contract["l4_availability_rules"].get("trace_only")
        == "L4_unavailable_trace_only_operator_context",
        "step2_missing_required_unavailable_not_failed": contract["l4_availability_rules"].get("default_off")
        == "L4_unavailable_no_tensor_fields_expected",
        "step2_provenance_metadata_complete": all(
            key in contract["required_metadata"]
            for key in [
                "coefficient_names",
                "policy_ids",
                "readback_null_mode",
                "field_downsample",
                "field_interval",
                "runtime_script_hash",
                "tensor_coordinate_convention",
                "tensor_stage_semantics",
            ]
        ),
        "step2_coordinate_convention_explicit": contract["tensor_coordinate_convention"]
        == {
            "basis": "grid_xy",
            "component_order": ["xx", "xy", "yy"],
            "symmetry_assumed": True,
            "units_or_scaling": "runtime_native",
            "downsample_policy": "same_as_field_dump",
            "vector_alignment_basis": "same_grid_xy_as_Jx_Jy_and_gradC_dx_gradC_dy",
        },
        "step2_stage_semantics_explicit": all(
            stage in contract["tensor_stage_semantics"]
            for stage in ["post_K_raw", "post_K_regularized", "post_g_postblend"]
        ),
    }
    all_required_pass = all(audit_checks.values())
    return {
        "schema_id": "p28c_steps1_2_audit_readiness_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Audit 28C Steps 1-2 before any runtime telemetry edit.",
        "source_refs": {
            "step1_freeze": "experiments/configs/p28c_step1_v22_freeze_record_v1.json",
            "step2_contract": "experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json",
            "step2_summary": "experiments/configs/p28c_step2_tensor_telemetry_contract_summary_v1.json",
        },
        "audit_checks": audit_checks,
        "runtime_hash_status": runtime_hash_status,
        "doc_hash_status": doc_hash_status,
        "doc_hash_note": (
            "28B/28C documentation hashes may differ from the Step-1 freeze because checklist/status text was "
            "updated after the freeze. Runtime/readback/analyzer hashes are the Step-3 gate."
        ),
        "gate_answers": {
            "future_reviewer_can_compare_pre_post_default_off_field_dumps": (
                audit_checks["step1_field_inventory_machine_readable"]
                and audit_checks["step1_records_exact_smoke_command"]
                and audit_checks["step1_no_tensor_keys_leaked"]
            ),
            "future_l4_analyzer_knows_required_optional_trace_invalidity": (
                audit_checks["step2_required_fields_exact"]
                and audit_checks["step2_preferred_optional_separated"]
                and audit_checks["step2_trace_only_blocks_l4"]
                and audit_checks["step2_coordinate_convention_explicit"]
                and audit_checks["step2_stage_semantics_explicit"]
            ),
        },
        "verdict": {
            "status": "steps1_2_audit_complete_step3_allowed" if all_required_pass else "steps1_2_audit_blocked",
            "all_required_checks_pass": all_required_pass,
            "summary": (
                "Steps 1-2 are audit-complete for runtime telemetry implementation. Step 3 may proceed with "
                "default-off flag plumbing only."
                if all_required_pass
                else "Steps 1-2 are missing audit requirements; Step 3 must not proceed."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 3 - Add Default-Off Flag Plumbing",
            "allowed_scope": "flag plumbing and metadata only; no tensor payloads yet",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Steps 1-2 Audit Readiness",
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
    lines.extend(["", "## Failed Checks", ""])
    failed = [key for key, value in summary["audit_checks"].items() if not value]
    if failed:
        lines.extend(f"- `{key}`" for key in failed)
    else:
        lines.append("- none")
    lines.extend(["", "## Doc Hash Note", "", summary["doc_hash_note"], ""])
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
