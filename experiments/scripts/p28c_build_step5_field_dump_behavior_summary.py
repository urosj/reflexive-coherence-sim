#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
RUN_DIR = ROOT / "outputs" / "p28c" / "step5-field-dump-behavior-regression-v1"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step5_field_dump_behavior_regression_v1.json"
MARKDOWN_PATH = RUN_DIR / "p28c_step5_field_dump_behavior_regression.md"
STEP1_PATH = ROOT / "experiments" / "configs" / "p28c_step1_v22_freeze_record_v1.json"
CONTRACT_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_telemetry_contract_v1.json"
STEP4_AUDIT_PATH = ROOT / "experiments" / "configs" / "p28c_step4_tensor_payload_audit_readiness_v1.json"


DEFAULT_OFF_COMMAND = (
    "unset RC_READBACK_OPERATOR_TENSOR_DUMP; "
    "RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=8 "
    "RC_READBACK_FIELD_INTERVAL=2 RC_READBACK_TELEMETRY_BASE_DIR=outputs/p28c/step5-field-dump-behavior-regression-v1/default-off-telemetry "
    "./venv/bin/python simulations/active/simulation-v22-cuda.py --headless --headless-steps 4 "
    "--nx 64 --ny 64 --seed 2802 --storage-mode memory --snapshot-interval 100 --closure-mode soft "
    "--nonlocal-mode off --domain-mode fixed --operator-diagnostics --operator-diagnostics-interval 1"
)

DEFAULT_ON_COMMAND = (
    "RC_READBACK_OPERATOR_TENSOR_DUMP=1 "
    "RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=8 "
    "RC_READBACK_FIELD_INTERVAL=2 RC_READBACK_TELEMETRY_BASE_DIR=outputs/p28c/step5-field-dump-behavior-regression-v1/default-on-telemetry "
    "./venv/bin/python simulations/active/simulation-v22-cuda.py --headless --headless-steps 4 "
    "--nx 64 --ny 64 --seed 2802 --storage-mode memory --snapshot-interval 100 --closure-mode soft "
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


def _field_inventory(npz_path: Path) -> tuple[list[str], dict[str, list[int]], dict[str, list[int]]]:
    with np.load(npz_path) as npz:
        keys = sorted(key for key in npz.files if not key.endswith("__steps"))
        shapes = {key: list(npz[key].shape) for key in keys}
        steps = {
            key.removesuffix("__steps"): npz[key].astype(np.int64).tolist()
            for key in sorted(npz.files)
            if key.endswith("__steps")
        }
    return keys, shapes, steps


def _run_payload(label: str, command: str, expected_tensor_keys: list[str]) -> dict:
    jsonl = _find_one(label, ".jsonl")
    fields = _find_one(label, ".fields.npz")
    log = RUN_DIR / ("default_off_smoke.log" if label == "default-off-telemetry" else "default_on_smoke.log")
    header = _header(jsonl)
    keys, shapes, steps = _field_inventory(fields)
    tensor_keys = sorted(key for key in keys if key in set(expected_tensor_keys))
    existing_keys = sorted(key for key in keys if key not in set(expected_tensor_keys))
    return {
        "command": command,
        "log_ref": _rel(log),
        "log_sha256": _sha256(log),
        "telemetry_jsonl_ref": _rel(jsonl),
        "telemetry_jsonl_sha256": _sha256(jsonl),
        "field_dump_ref": _rel(fields),
        "field_dump_sha256": _sha256(fields),
        "operator_tensor_dump_enabled": bool(header.get("operator_tensor_dump_enabled")),
        "field_downsample": 8,
        "field_interval": 2,
        "field_key_count": len(keys),
        "field_keys": keys,
        "existing_field_keys": existing_keys,
        "operator_tensor_field_keys": tensor_keys,
        "field_shapes": shapes,
        "field_steps": steps,
    }


def _all_spatial_shapes_are(shapes: dict[str, list[int]], expected: tuple[int, int]) -> bool:
    return all(tuple(shape[-2:]) == expected for shape in shapes.values())


def _stage_steps_match(steps: dict[str, list[int]], keys: list[str], expected: list[int]) -> bool:
    return all(steps.get(key) == expected for key in keys)


def _stage_unique_steps_match(steps: dict[str, list[int]], keys: list[str], expected: list[int]) -> bool:
    return all(sorted(set(steps.get(key, []))) == expected for key in keys)


def build_summary() -> dict:
    step1 = _load_json(STEP1_PATH)
    contract = _load_json(CONTRACT_PATH)
    step4_audit = _load_json(STEP4_AUDIT_PATH)
    baseline_keys = step1["field_key_inventory"]["field_keys"]
    expected_tensor_keys = sorted(
        contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"]
        + contract["field_sets"]["preferred_component_fields"]
    )
    off = _run_payload("default-off-telemetry", DEFAULT_OFF_COMMAND, expected_tensor_keys)
    on = _run_payload("default-on-telemetry", DEFAULT_ON_COMMAND, expected_tensor_keys)
    k_tensor_keys = [key for key in expected_tensor_keys if key.startswith("post_K_raw__")]
    g_tensor_keys = [key for key in expected_tensor_keys if key.startswith("post_g_postblend__")]
    expected_stage_steps = [2, 4]
    step5_checks = {
        "step4_audit_was_passed": step4_audit["verdict"]["status"] == "step4_read_only_tensor_payloads_step5_allowed",
        "default_off_existing_keys_match_step1_freeze": off["field_keys"] == baseline_keys,
        "default_off_emits_no_operator_tensor_fields": off["operator_tensor_field_keys"] == [],
        "default_on_existing_keys_match_step1_plus_tensor_keys": on["existing_field_keys"] == baseline_keys,
        "default_on_tensor_keys_are_expected_only": on["operator_tensor_field_keys"] == expected_tensor_keys,
        "downsample_8_applied_to_default_off_spatial_shape": _all_spatial_shapes_are(off["field_shapes"], (8, 8)),
        "downsample_8_applied_to_default_on_spatial_shape": _all_spatial_shapes_are(on["field_shapes"], (8, 8)),
        "interval_2_applied_to_default_off_existing_stages": _stage_unique_steps_match(
            off["field_steps"], off["field_keys"], expected_stage_steps
        ),
        "interval_2_applied_to_default_on_existing_stages": _stage_unique_steps_match(
            on["field_steps"], on["existing_field_keys"], expected_stage_steps
        ),
        "interval_2_applied_to_default_on_tensor_stages": _stage_steps_match(
            on["field_steps"], on["operator_tensor_field_keys"], expected_stage_steps
        ),
        "stage_key_naming_preserved": all("__" in key for key in on["field_keys"]),
    }
    step5_pass = all(step5_checks.values())
    return {
        "schema_id": "p28c_step5_field_dump_behavior_regression_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "step_id": "step_5",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Verify Step 4 tensor telemetry preserves existing field-dump behavior, cadence, and downsample controls.",
        "source_refs": {
            "step1_freeze": "experiments/configs/p28c_step1_v22_freeze_record_v1.json",
            "step4_audit": "experiments/configs/p28c_step4_tensor_payload_audit_readiness_v1.json",
            "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
        },
        "runtime_code_hash_after_step5": _sha256(ROOT / "simulations" / "active" / "simulation-v22-cuda.py"),
        "default_off_run": off,
        "default_on_run": on,
        "expected_tensor_keys": expected_tensor_keys,
        "expected_interval_steps": expected_stage_steps,
        "expected_downsampled_spatial_shape": [8, 8],
        "step5_checks": step5_checks,
        "verdict": {
            "status": "field_dump_behavior_preserved" if step5_pass else "field_dump_behavior_regression_failed",
            "step5_pass": step5_pass,
            "summary": (
                "Existing field-dump behavior is preserved: default-off keys match Step 1, and default-on tensor "
                "fields obey the same interval/downsample controls."
                if step5_pass
                else "Field-dump behavior regression detected; inspect Step 5 checks before proceeding."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 6 - Add Contract Tests",
            "guard": "Lock Step 4/5 behavior in tests before default-on tensor telemetry smoke.",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 5 - Field-Dump Behavior Regression",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Checks",
        "",
    ]
    for key, value in summary["step5_checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Next Step", "", summary["next_step"]["recommended_step"], ""])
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
