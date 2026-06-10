#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RUNTIME_PATH = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
CONTRACT_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_telemetry_contract_v1.json"
STEP3_AUDIT_PATH = ROOT / "experiments" / "configs" / "p28c_step3_flag_plumbing_audit_readiness_v1.json"
STEP4_PATH = ROOT / "experiments" / "configs" / "p28c_step4_read_only_tensor_payload_summary_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step4_tensor_payload_audit_readiness_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28c" / "step4-tensor-payload-audit-readiness-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28c_step4_tensor_payload_audit_readiness.md"


EXPECTED_TENSOR_KEYS = [
    "post_K_raw__K_raw_xx_field",
    "post_K_raw__K_raw_xy_field",
    "post_K_raw__K_raw_yy_field",
    "post_K_raw__grad_term_xx_field",
    "post_K_raw__grad_term_xy_field",
    "post_K_raw__grad_term_yy_field",
    "post_K_raw__rb_term_xx_field",
    "post_K_raw__rb_term_xy_field",
    "post_K_raw__rb_term_yy_field",
    "post_K_raw__id_term_xx_field",
    "post_K_raw__id_term_xy_field",
    "post_K_raw__id_term_yy_field",
    "post_g_postblend__g_xx_field",
    "post_g_postblend__g_xy_field",
    "post_g_postblend__g_yy_field",
]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _extract_function_signature(src: str, name: str) -> str:
    match = re.search(rf"^def {name}\((.*?)\)\s*(?:->[^:]+)?:", src, flags=re.M | re.S)
    return match.group(0).replace("\n", " ") if match else ""


def _extract_function_region(src: str, name: str) -> str:
    match = re.search(rf"^def {name}\(.*?^def ", src, flags=re.M | re.S)
    if match:
        region = match.group(0)
        return region[: region.rfind("\ndef ")]
    match = re.search(rf"^def {name}\(.*", src, flags=re.M | re.S)
    return match.group(0) if match else ""


def build_summary() -> dict:
    src = RUNTIME_PATH.read_text(encoding="utf-8")
    contract = _load(CONTRACT_PATH)
    step3 = _load(STEP3_AUDIT_PATH)
    step4 = _load(STEP4_PATH)
    required = contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"]
    preferred = contract["field_sets"]["preferred_component_fields"]
    expected = sorted(required + preferred)
    off_keys = sorted(step4["default_off_run"]["operator_tensor_field_keys"])
    on_keys = sorted(step4["default_on_run"]["operator_tensor_field_keys"])
    update_region = _extract_function_region(src, "update_metric_from_K")
    step_core_region = _extract_function_region(src, "step_core")
    signatures = {
        "update_metric_from_K": _extract_function_signature(src, "update_metric_from_K"),
        "step_core": _extract_function_signature(src, "step_core"),
    }
    previous_signatures = step3["function_signatures"]
    k_stage_expected = [key for key in expected if key.startswith("post_K_raw__")]
    g_stage_expected = [key for key in expected if key.startswith("post_g_postblend__")]
    stats = step4["default_on_run"]["operator_tensor_field_stats"]
    audit_checks = {
        "default_off_no_expected_tensor_keys": off_keys == [],
        "default_off_field_inventory_matches_freeze": step4["comparisons"]["default_off_field_keys_match_step1_freeze"],
        "default_on_required_fields_present": sorted(step4["default_on_run"]["required_tensor_fields_present"]) == sorted(required),
        "default_on_preferred_fields_present": sorted(step4["default_on_run"]["preferred_tensor_fields_present"]) == sorted(preferred),
        "default_on_no_missing_preferred_fields": step4["default_on_run"]["missing_preferred_tensor_fields"] == [],
        "default_on_only_expected_tensor_fields": on_keys == expected,
        "stage_key_names_are_canonical": all("__" in key and not key.startswith("post_K_raw__post_") for key in on_keys),
        "k_fields_attached_to_post_K_raw": all(key in on_keys for key in k_stage_expected),
        "g_fields_attached_to_post_g_postblend": all(key in on_keys for key in g_stage_expected),
        "xy_components_shape_match_xx_yy": (
            step4["default_on_run"]["field_shapes"]["post_K_raw__K_raw_xy_field"]
            == step4["default_on_run"]["field_shapes"]["post_K_raw__K_raw_xx_field"]
            == step4["default_on_run"]["field_shapes"]["post_K_raw__K_raw_yy_field"]
            and step4["default_on_run"]["field_shapes"]["post_g_postblend__g_xy_field"]
            == step4["default_on_run"]["field_shapes"]["post_g_postblend__g_xx_field"]
            == step4["default_on_run"]["field_shapes"]["post_g_postblend__g_yy_field"]
        ),
        "tensor_spatial_shapes_match_existing_downsampled_grid": step4["comparisons"][
            "default_on_tensor_spatial_shapes_match_existing_field_dump_shape"
        ],
        "tensor_step_ids_match_stage_refs": (
            step4["comparisons"]["default_on_post_K_raw_tensor_steps_match_stage"]
            and step4["comparisons"]["default_on_post_g_postblend_tensor_steps_match_stage"]
        ),
        "finite_values_dominate": all(row["finite_fraction"] >= 0.999 for row in stats.values()),
        "no_unexpected_all_zero_tensor_fields": all(not row["all_zero"] for row in stats.values()),
        "metadata_field_lists_match_payload": step4["comparisons"]["default_on_tensor_metadata_field_lists_match_payload"],
        "field_dump_controls_not_bypassed": step4["comparisons"][
            "operator_tensor_flag_does_not_create_field_dump_when_field_dump_disabled"
        ],
        "operator_helper_is_gate_only": (
            "def _operator_tensor_payload(**fields):" in src
            and "if not OPERATOR_TENSOR_DUMP_ENABLED:" in src
            and "return fields" in src
        ),
        "payloads_use_existing_in_scope_values": all(
            token in update_region
            for token in [
                "K_raw_xx_field=K_raw_xx",
                "K_raw_xy_field=K_raw_xy",
                "K_raw_yy_field=K_raw_yy",
                "grad_term_xx_field=grad_term_xx",
                "rb_term_xx_field=rb_term_xx",
                "id_term_xx_field=id_term_xx",
                "g_xx_field=g_xx",
                "g_xy_field=g_xy",
                "g_yy_field=g_yy",
            ]
        ),
        "no_dump_specific_recompute_path": "recompute_for_dump" not in src and "K_raw_with_dump_fields" not in src,
        "step_core_does_not_reference_operator_tensor_flag": "OPERATOR_TENSOR_DUMP_ENABLED" not in step_core_region,
        "return_signatures_unchanged_from_step3": signatures == previous_signatures,
    }
    all_pass = all(audit_checks.values())
    return {
        "schema_id": "p28c_step4_tensor_payload_audit_readiness_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Audit Step 4 read-only tensor payloads before Step 5 default-off regression.",
        "source_refs": {
            "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
            "step4_summary": "experiments/configs/p28c_step4_read_only_tensor_payload_summary_v1.json",
        },
        "expected_tensor_keys": EXPECTED_TENSOR_KEYS,
        "default_off_operator_tensor_keys": off_keys,
        "default_on_operator_tensor_keys": on_keys,
        "audit_checks": audit_checks,
        "function_signatures": signatures,
        "gate_answers": {
            "default_off_field_keys_match_freeze_exactly": audit_checks["default_off_field_inventory_matches_freeze"],
            "default_on_adds_only_expected_tensor_fields": audit_checks["default_on_only_expected_tensor_fields"],
            "payloads_are_read_only_existing_values": (
                audit_checks["operator_helper_is_gate_only"]
                and audit_checks["payloads_use_existing_in_scope_values"]
                and audit_checks["no_dump_specific_recompute_path"]
            ),
            "existing_dump_controls_are_preserved": audit_checks["field_dump_controls_not_bypassed"],
        },
        "verdict": {
            "status": "step4_read_only_tensor_payloads_step5_allowed" if all_pass else "step4_audit_blocked",
            "all_required_checks_pass": all_pass,
            "summary": (
                "Step 4 emits read-only tensor payloads only under the explicit flag and preserves default-off behavior."
                if all_pass
                else "Step 4 audit failed; fix tensor payload leakage, shape, metadata, or read-only issues before Step 5."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 5 - Preserve Existing Field-Dump Behavior",
            "allowed_scope": "default-off/default-on regression only; no new tensor payload surfaces",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 4 Tensor Payload Audit",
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
