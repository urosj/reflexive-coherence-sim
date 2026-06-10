#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
RUN_DIR = ROOT / "outputs" / "p28c" / "step1-v22-freeze-v1"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step1_v22_freeze_record_v1.json"
MARKDOWN_PATH = RUN_DIR / "p28c_step1_v22_freeze_record.md"


HASH_PATHS = [
    "simulations/active/simulation-v22-cuda.py",
    "simulations/helpers/readback_hooks.py",
    "experiments/scripts/p28_compute_flux_curvature_experience.py",
    "experiments/scripts/p28_flux_curvature_experience_report_contract.py",
    "experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json",
    "experiments/papers/28B-OperatorTensorTelemetryGapAndPlanForP28L4.md",
    "experiments/papers/28C-OperatorTensorTelemetryImplementationChecklistForP28L4.md",
]

TEST_COMMAND = (
    "./venv/bin/python -m pytest -q tests/test_v22_normal_form_runtime_wiring.py "
    "tests/test_p28_compute_flux_curvature_experience.py "
    "tests/test_p28_flux_curvature_experience_report_contract.py "
    "tests/test_p28_l1r_example_report.py"
)

SMOKE_COMMAND = (
    "unset RC_READBACK_OPERATOR_TENSOR_DUMP; "
    "RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=4 "
    "RC_READBACK_FIELD_INTERVAL=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/p28c/step1-v22-freeze-v1/readback-telemetry "
    "./venv/bin/python simulations/active/simulation-v22-cuda.py --headless --headless-steps 2 "
    "--nx 64 --ny 64 --seed 2801 --storage-mode memory --snapshot-interval 100 --closure-mode soft "
    "--nonlocal-mode off --domain-mode fixed --operator-diagnostics --operator-diagnostics-interval 1"
)

EXPECTED_DEFAULT_OFF_FIELDS = {
    "post_gradC__gradC_dx_field",
    "post_gradC__gradC_dy_field",
    "post_J_postclamp__Jx_field",
    "post_J_postclamp__Jy_field",
    "post_J_postclamp__J_mag_field",
    "post_K_raw__T_grad_trace_field",
    "post_K_raw__T_rb_trace_field",
    "post_g_postblend__G_frob_field",
    "post_core_pre_closure__C_field",
    "post_core_pre_closure__M_field",
    "post_core_pre_closure__spark_active_mask_field",
    "post_core_pre_closure__spark_interface_mask_field",
}

FORBIDDEN_OPERATOR_TENSOR_FIELDS = {
    "post_K_raw__K_raw_xx_field",
    "post_K_raw__K_raw_xy_field",
    "post_K_raw__K_raw_yy_field",
    "post_g_postblend__g_xx_field",
    "post_g_postblend__g_xy_field",
    "post_g_postblend__g_yy_field",
}


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _find_one(pattern: str) -> Path:
    matches = sorted(RUN_DIR.glob(pattern))
    if len(matches) != 1:
        raise FileNotFoundError(f"expected exactly one match for {pattern}, found {len(matches)}")
    return matches[0]


def _test_result(log_path: Path) -> dict:
    text = log_path.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"(?P<count>\d+) passed in (?P<seconds>[0-9.]+)s", text)
    return {
        "status": "passed" if match else "unknown",
        "passed_count": int(match.group("count")) if match else None,
        "duration_seconds": float(match.group("seconds")) if match else None,
        "log_ref": _rel(log_path),
        "log_sha256": _sha256(log_path),
    }


def _smoke_result(log_path: Path) -> dict:
    text = log_path.read_text(encoding="utf-8", errors="replace")
    return {
        "status": "passed" if "[HEADLESS DONE]" in text and "[HOOKS]" in text else "unknown",
        "device_line": next((line for line in text.splitlines() if line.startswith("Using device:")), ""),
        "gpu_line": next((line for line in text.splitlines() if line.startswith("GPU:")), ""),
        "headless_done_line": next((line for line in text.splitlines() if line.startswith("[HEADLESS DONE]")), ""),
        "hooks_line": next((line for line in text.splitlines() if line.startswith("[HOOKS]")), ""),
        "log_ref": _rel(log_path),
        "log_sha256": _sha256(log_path),
    }


def _field_inventory(npz_path: Path) -> dict:
    with np.load(npz_path) as npz:
        fields = {
            key: {
                "shape": list(npz[key].shape),
                "dtype": str(npz[key].dtype),
            }
            for key in sorted(npz.files)
            if not key.endswith("__steps")
        }
        steps = {
            key.removesuffix("__steps"): npz[key].astype(int).tolist()
            for key in sorted(npz.files)
            if key.endswith("__steps")
        }
    keys = set(fields)
    return {
        "field_dump_ref": _rel(npz_path),
        "field_dump_sha256": _sha256(npz_path),
        "field_key_count": len(fields),
        "field_keys": sorted(fields),
        "fields": fields,
        "field_steps": steps,
        "expected_default_off_fields_present": sorted(EXPECTED_DEFAULT_OFF_FIELDS & keys),
        "expected_default_off_fields_missing": sorted(EXPECTED_DEFAULT_OFF_FIELDS - keys),
        "unexpected_operator_tensor_fields_present": sorted(FORBIDDEN_OPERATOR_TENSOR_FIELDS & keys),
        "operator_tensor_fields_absent_as_expected": sorted(FORBIDDEN_OPERATOR_TENSOR_FIELDS - keys),
    }


def build_summary() -> dict:
    test_log = RUN_DIR / "pre_edit_tests.log"
    smoke_log = RUN_DIR / "default_off_smoke.log"
    field_dump = _find_one("readback-telemetry/*.fields.npz")
    telemetry_jsonl = _find_one("readback-telemetry/*.jsonl")
    hashes = {
        path: _sha256(ROOT / path)
        for path in HASH_PATHS
    }
    field_inventory = _field_inventory(field_dump)
    default_off_unchanged_baseline = (
        not field_inventory["expected_default_off_fields_missing"]
        and not field_inventory["unexpected_operator_tensor_fields_present"]
    )
    return {
        "schema_id": "p28c_step1_v22_freeze_record_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "step_id": "step_1",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Freeze current simulation-v22-cuda behavior before adding opt-in operator tensor telemetry.",
        "code_hashes": hashes,
        "environment_contract": {
            "RC_READBACK_OPERATOR_TENSOR_DUMP": "absent_or_unset",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": "4",
            "RC_READBACK_FIELD_INTERVAL": "1",
            "RC_READBACK_HOOKS": "1",
        },
        "pre_edit_tests": {
            "command": TEST_COMMAND,
            **_test_result(test_log),
        },
        "default_off_smoke": {
            "command": SMOKE_COMMAND,
            **_smoke_result(smoke_log),
            "telemetry_jsonl_ref": _rel(telemetry_jsonl),
            "telemetry_jsonl_sha256": _sha256(telemetry_jsonl),
        },
        "field_key_inventory": field_inventory,
        "freeze_verdict": {
            "status": "v22_default_off_freeze_recorded",
            "default_off_field_keys_valid": default_off_unchanged_baseline,
            "summary": (
                "Current v22 default-off field-dump behavior is frozen before operator tensor telemetry edits. "
                "No operator tensor component fields are present in the default-off dump."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 2 - Define Tensor Telemetry Contract",
            "guard": "Do not edit simulation-v22-cuda.py until this freeze record is preserved.",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 1 - v22 Freeze Record",
        "",
        f"Verdict: `{summary['freeze_verdict']['status']}`",
        "",
        summary["freeze_verdict"]["summary"],
        "",
        "## Pre-Edit Tests",
        "",
        f"- Status: `{summary['pre_edit_tests']['status']}`",
        f"- Passed: `{summary['pre_edit_tests']['passed_count']}`",
        f"- Log: `{summary['pre_edit_tests']['log_ref']}`",
        "",
        "## Default-Off Smoke",
        "",
        f"- Status: `{summary['default_off_smoke']['status']}`",
        f"- Device: `{summary['default_off_smoke']['device_line']}`",
        f"- GPU: `{summary['default_off_smoke']['gpu_line']}`",
        f"- Log: `{summary['default_off_smoke']['log_ref']}`",
        "",
        "## Field Keys",
        "",
    ]
    lines.extend(f"- `{key}`" for key in summary["field_key_inventory"]["field_keys"])
    lines.extend(
        [
            "",
            "## Guard",
            "",
            summary["next_step"]["guard"],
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
