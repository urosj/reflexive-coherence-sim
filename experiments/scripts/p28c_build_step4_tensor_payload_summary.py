#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
RUN_DIR = ROOT / "outputs" / "p28c" / "step4-read-only-tensor-payloads-v1"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step4_read_only_tensor_payload_summary_v1.json"
MARKDOWN_PATH = RUN_DIR / "p28c_step4_read_only_tensor_payload_summary.md"
STEP1_PATH = ROOT / "experiments" / "configs" / "p28c_step1_v22_freeze_record_v1.json"
CONTRACT_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_telemetry_contract_v1.json"


DEFAULT_OFF_COMMAND = (
    "unset RC_READBACK_OPERATOR_TENSOR_DUMP; "
    "RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=4 "
    "RC_READBACK_FIELD_INTERVAL=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/p28c/step4-read-only-tensor-payloads-v1/default-off-telemetry-r2 "
    "./venv/bin/python simulations/active/simulation-v22-cuda.py --headless --headless-steps 2 "
    "--nx 64 --ny 64 --seed 2801 --storage-mode memory --snapshot-interval 100 --closure-mode soft "
    "--nonlocal-mode off --domain-mode fixed --operator-diagnostics --operator-diagnostics-interval 1"
)

DEFAULT_ON_COMMAND = (
    "RC_READBACK_OPERATOR_TENSOR_DUMP=1 "
    "RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=4 "
    "RC_READBACK_FIELD_INTERVAL=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/p28c/step4-read-only-tensor-payloads-v1/default-on-telemetry-r2 "
    "./venv/bin/python simulations/active/simulation-v22-cuda.py --headless --headless-steps 2 "
    "--nx 64 --ny 64 --seed 2801 --storage-mode memory --snapshot-interval 100 --closure-mode soft "
    "--nonlocal-mode off --domain-mode fixed --operator-diagnostics --operator-diagnostics-interval 1"
)

FIELD_DUMP_OFF_COMMAND = (
    "RC_READBACK_OPERATOR_TENSOR_DUMP=1 "
    "RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=0 "
    "RC_READBACK_TELEMETRY_BASE_DIR=outputs/p28c/step4-read-only-tensor-payloads-v1/tensor-on-field-dump-off-r1 "
    "./venv/bin/python simulations/active/simulation-v22-cuda.py --headless --headless-steps 2 "
    "--nx 64 --ny 64 --seed 2801 --storage-mode memory --snapshot-interval 100 --closure-mode soft "
    "--nonlocal-mode off --domain-mode fixed --operator-diagnostics --operator-diagnostics-interval 1"
)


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


def _find_one(directory: str, suffix: str) -> Path:
    matches = sorted((RUN_DIR / directory).glob(f"*{suffix}"))
    if not matches:
        raise FileNotFoundError(f"expected at least one {suffix} in {directory}, found 0")
    return max(matches, key=lambda path: path.stat().st_mtime)


def _header(jsonl_path: Path) -> dict:
    return json.loads(jsonl_path.read_text(encoding="utf-8").splitlines()[0])


def _field_shapes(npz_path: Path) -> dict[str, list[int]]:
    with np.load(npz_path) as npz:
        return {
            key: list(npz[key].shape)
            for key in sorted(npz.files)
            if not key.endswith("__steps")
        }


def _field_steps(npz_path: Path) -> dict[str, list[int]]:
    with np.load(npz_path) as npz:
        return {
            key.removesuffix("__steps"): npz[key].astype(np.int64).tolist()
            for key in sorted(npz.files)
            if key.endswith("__steps")
        }


def _field_stats(npz_path: Path, keys: list[str]) -> dict[str, dict[str, float | bool]]:
    out: dict[str, dict[str, float | bool]] = {}
    with np.load(npz_path) as npz:
        for key in keys:
            if key not in npz:
                continue
            arr = np.asarray(npz[key])
            finite = np.isfinite(arr)
            finite_values = arr[finite]
            out[key] = {
                "nonfinite_count": int(arr.size - int(finite.sum())),
                "finite_fraction": float(finite.mean()) if arr.size else 0.0,
                "nonzero_fraction": float((np.abs(arr) > 0.0).mean()) if arr.size else 0.0,
                "all_zero": bool(np.allclose(arr, 0.0)),
                "min": float(np.min(finite_values)) if finite_values.size else None,
                "max": float(np.max(finite_values)) if finite_values.size else None,
                "mean": float(np.mean(finite_values)) if finite_values.size else None,
                "abs_max": float(np.nanmax(np.abs(arr))) if arr.size else 0.0,
            }
    return out


def _run_payload(label: str, command: str, contract: dict) -> dict:
    jsonl = _find_one(label, ".jsonl")
    fields = _find_one(label, ".fields.npz")
    log = RUN_DIR / ("default_off_smoke.log" if label == "default-off-telemetry" else "default_on_smoke.log")
    header = _header(jsonl)
    shapes = _field_shapes(fields)
    steps = _field_steps(fields)
    field_keys = sorted(shapes)
    required = contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"]
    preferred = contract["field_sets"]["preferred_component_fields"]
    operator_tensor_field_keys = sorted(
        key for key in field_keys if key in set(required) | set(preferred)
    )
    return {
        "command": command,
        "log_ref": _rel(log),
        "log_sha256": _sha256(log),
        "telemetry_jsonl_ref": _rel(jsonl),
        "telemetry_jsonl_sha256": _sha256(jsonl),
        "field_dump_ref": _rel(fields),
        "field_dump_sha256": _sha256(fields),
        "operator_tensor_dump_enabled": bool(header.get("operator_tensor_dump_enabled")),
        "operator_tensor_telemetry_contract_id": header.get("operator_tensor_telemetry_contract_id"),
        "operator_tensor_telemetry_contract_version": header.get("operator_tensor_telemetry_contract_version"),
        "operator_tensor_dump_step": header.get("operator_tensor_dump_step"),
        "operator_tensor_runtime_script_hash": header.get("operator_tensor_runtime_script_hash"),
        "sim_script_hash": header.get("sim_script_hash"),
        "operator_tensor_coordinate_convention": header.get("operator_tensor_coordinate_convention"),
        "operator_tensor_stage_semantics": header.get("operator_tensor_stage_semantics"),
        "operator_tensor_required_fields_emitted": header.get("operator_tensor_required_fields_emitted"),
        "operator_tensor_preferred_fields_emitted": header.get("operator_tensor_preferred_fields_emitted"),
        "operator_tensor_missing_preferred_tensor_fields": header.get("operator_tensor_missing_preferred_tensor_fields"),
        "operator_tensor_l4_availability_hint": header.get("operator_tensor_l4_availability_hint"),
        "field_key_count": len(field_keys),
        "field_keys": field_keys,
        "field_shapes": shapes,
        "field_steps": steps,
        "operator_tensor_field_keys": operator_tensor_field_keys,
        "required_tensor_fields_present": sorted(key for key in required if key in field_keys),
        "preferred_tensor_fields_present": sorted(key for key in preferred if key in field_keys),
        "missing_preferred_tensor_fields": sorted(key for key in preferred if key not in field_keys),
        "operator_tensor_field_stats": _field_stats(fields, operator_tensor_field_keys),
    }


def _field_dump_off_payload(contract: dict) -> dict:
    directory = RUN_DIR / "tensor-on-field-dump-off-r1"
    jsonl = _find_one("tensor-on-field-dump-off-r1", ".jsonl")
    header = _header(jsonl)
    npz_matches = sorted(directory.glob("*.fields.npz"))
    return {
        "command": FIELD_DUMP_OFF_COMMAND,
        "log_ref": _rel(RUN_DIR / "tensor_on_field_dump_off_smoke.log"),
        "telemetry_jsonl_ref": _rel(jsonl),
        "operator_tensor_dump_enabled": bool(header.get("operator_tensor_dump_enabled")),
        "operator_tensor_required_fields_emitted": header.get("operator_tensor_required_fields_emitted"),
        "operator_tensor_preferred_fields_emitted": header.get("operator_tensor_preferred_fields_emitted"),
        "operator_tensor_missing_preferred_tensor_fields": header.get("operator_tensor_missing_preferred_tensor_fields"),
        "field_dump_npz_count": len(npz_matches),
        "field_dump_refs": [_rel(path) for path in npz_matches],
        "required_tensor_field_count_from_contract": len(contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"]),
    }


def build_summary() -> dict:
    step1 = _load_json(STEP1_PATH)
    contract = _load_json(CONTRACT_PATH)
    baseline_keys = step1["field_key_inventory"]["field_keys"]
    required = contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"]
    preferred = contract["field_sets"]["preferred_component_fields"]
    expected_on_tensor_keys = sorted(required + preferred)
    off = _run_payload("default-off-telemetry-r2", DEFAULT_OFF_COMMAND, contract)
    on = _run_payload("default-on-telemetry-r2", DEFAULT_ON_COMMAND, contract)
    field_dump_off = _field_dump_off_payload(contract)
    metadata_ok = (
        off["operator_tensor_dump_enabled"] is False
        and on["operator_tensor_dump_enabled"] is True
        and off["operator_tensor_telemetry_contract_id"] == contract["schema_id"]
        and on["operator_tensor_telemetry_contract_id"] == contract["schema_id"]
        and off["operator_tensor_telemetry_contract_version"] == contract["schema_version"]
        and on["operator_tensor_telemetry_contract_version"] == contract["schema_version"]
        and off["operator_tensor_runtime_script_hash"] == off["sim_script_hash"]
        and on["operator_tensor_runtime_script_hash"] == on["sim_script_hash"]
        and off["operator_tensor_coordinate_convention"] == contract["tensor_coordinate_convention"]
        and on["operator_tensor_coordinate_convention"] == contract["tensor_coordinate_convention"]
    )
    default_off_clean = off["field_keys"] == baseline_keys and off["operator_tensor_field_keys"] == []
    default_on_required = sorted(on["required_tensor_fields_present"]) == sorted(required)
    default_on_preferred = sorted(on["preferred_tensor_fields_present"]) == sorted(preferred)
    default_on_existing_keys_preserved = all(key in on["field_keys"] for key in baseline_keys)
    shape_refs = {
        key: on["field_shapes"].get(key)
        for key in [
            "post_gradC__gradC_dx_field",
            "post_J_postclamp__Jx_field",
            *required,
            "post_g_postblend__g_xx_field",
        ]
    }
    spatial_shape_compatible = len({tuple(shape[-2:]) for shape in shape_refs.values() if shape is not None}) == 1
    k_stage_keys = [key for key in expected_on_tensor_keys if key.startswith("post_K_raw__")]
    g_stage_keys = [key for key in expected_on_tensor_keys if key.startswith("post_g_postblend__")]
    k_steps_match = all(on["field_steps"].get(key) == on["field_steps"].get("post_K_raw__T_grad_trace_field") for key in k_stage_keys)
    g_steps_match = all(on["field_steps"].get(key) == on["field_steps"].get("post_g_postblend__G_frob_field") for key in g_stage_keys)
    finite_values_dominate = all(
        stats["finite_fraction"] >= 0.999
        for stats in on["operator_tensor_field_stats"].values()
    )
    no_unexpected_all_zero = all(
        not stats["all_zero"]
        for stats in on["operator_tensor_field_stats"].values()
    )
    metadata_field_lists_ok = (
        off["operator_tensor_required_fields_emitted"] == []
        and off["operator_tensor_preferred_fields_emitted"] == []
        and on["operator_tensor_required_fields_emitted"] == required
        and on["operator_tensor_preferred_fields_emitted"] == preferred
        and on["operator_tensor_missing_preferred_tensor_fields"] == []
        and on["operator_tensor_l4_availability_hint"] == "tensor_payloads_present_l4_analyzer_not_yet_enabled"
    )
    field_dump_off_clean = (
        field_dump_off["operator_tensor_dump_enabled"] is True
        and field_dump_off["field_dump_npz_count"] == 0
    )
    step4_pass = (
        metadata_ok
        and default_off_clean
        and default_on_required
        and default_on_preferred
        and default_on_existing_keys_preserved
        and spatial_shape_compatible
        and k_steps_match
        and g_steps_match
        and finite_values_dominate
        and no_unexpected_all_zero
        and metadata_field_lists_ok
        and field_dump_off_clean
    )
    return {
        "schema_id": "p28c_step4_read_only_tensor_payload_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "step_id": "step_4",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Verify read-only operator tensor payloads are emitted only under the explicit P28C opt-in flag.",
        "source_refs": {
            "step1_freeze": "experiments/configs/p28c_step1_v22_freeze_record_v1.json",
            "step2_contract": "experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json",
            "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
        },
        "runtime_code_hash_after_step4": _sha256(ROOT / "simulations" / "active" / "simulation-v22-cuda.py"),
        "default_off_run": off,
        "default_on_run": on,
        "tensor_on_field_dump_off_run": field_dump_off,
        "expected_on_tensor_keys": expected_on_tensor_keys,
        "shape_compatibility_refs": shape_refs,
        "comparisons": {
            "metadata_records_flag_state_and_contract": metadata_ok,
            "default_off_field_keys_match_step1_freeze": off["field_keys"] == baseline_keys,
            "default_off_emits_no_operator_tensor_fields": off["operator_tensor_field_keys"] == [],
            "default_on_required_tensor_fields_present": default_on_required,
            "default_on_preferred_tensor_fields_present": default_on_preferred,
            "default_on_missing_preferred_tensor_fields_empty": on["missing_preferred_tensor_fields"] == [],
            "default_on_existing_field_keys_preserved": default_on_existing_keys_preserved,
            "default_on_tensor_spatial_shapes_match_existing_field_dump_shape": spatial_shape_compatible,
            "default_on_post_K_raw_tensor_steps_match_stage": k_steps_match,
            "default_on_post_g_postblend_tensor_steps_match_stage": g_steps_match,
            "default_on_tensor_values_finite_dominate": finite_values_dominate,
            "default_on_tensor_values_not_all_zero": no_unexpected_all_zero,
            "default_on_tensor_metadata_field_lists_match_payload": metadata_field_lists_ok,
            "operator_tensor_flag_does_not_create_field_dump_when_field_dump_disabled": field_dump_off_clean,
        },
        "verdict": {
            "status": "read_only_tensor_payloads_flag_gated" if step4_pass else "step4_tensor_payload_gate_failed",
            "step4_pass": step4_pass,
            "summary": (
                "Required and preferred operator tensor fields are emitted only when "
                "RC_READBACK_OPERATOR_TENSOR_DUMP=1; default-off field keys remain identical to Step 1."
                if step4_pass
                else "Step 4 tensor payload gate failed; inspect comparison fields before proceeding."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 5 - Preserve Existing Field-Dump Behavior",
            "guard": "Run default-off regression checks after tensor payload implementation.",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 4 - Read-Only Tensor Payloads",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Comparisons",
        "",
    ]
    for key, value in summary["comparisons"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(
        [
            "",
            "## Tensor Keys",
            "",
            f"- default-off operator tensor keys: `{len(summary['default_off_run']['operator_tensor_field_keys'])}`",
            f"- default-on operator tensor keys: `{len(summary['default_on_run']['operator_tensor_field_keys'])}`",
            "",
            "## Next Step",
            "",
            summary["next_step"]["recommended_step"],
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    summary = build_summary()
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
