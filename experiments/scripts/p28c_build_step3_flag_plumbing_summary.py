#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
RUN_DIR = ROOT / "outputs" / "p28c" / "step3-default-off-flag-plumbing-v1"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step3_default_off_flag_plumbing_summary_v1.json"
MARKDOWN_PATH = RUN_DIR / "p28c_step3_default_off_flag_plumbing_summary.md"
STEP1_PATH = ROOT / "experiments" / "configs" / "p28c_step1_v22_freeze_record_v1.json"
CONTRACT_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_telemetry_contract_v1.json"


DEFAULT_OFF_COMMAND = (
    "unset RC_READBACK_OPERATOR_TENSOR_DUMP; "
    "RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=4 "
    "RC_READBACK_FIELD_INTERVAL=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/p28c/step3-default-off-flag-plumbing-v1/default-off-telemetry "
    "./venv/bin/python simulations/active/simulation-v22-cuda.py --headless --headless-steps 2 "
    "--nx 64 --ny 64 --seed 2801 --storage-mode memory --snapshot-interval 100 --closure-mode soft "
    "--nonlocal-mode off --domain-mode fixed --operator-diagnostics --operator-diagnostics-interval 1"
)

DEFAULT_ON_COMMAND = (
    "RC_READBACK_OPERATOR_TENSOR_DUMP=1 "
    "RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=4 "
    "RC_READBACK_FIELD_INTERVAL=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/p28c/step3-default-off-flag-plumbing-v1/default-on-telemetry "
    "./venv/bin/python simulations/active/simulation-v22-cuda.py --headless --headless-steps 2 "
    "--nx 64 --ny 64 --seed 2801 --storage-mode memory --snapshot-interval 100 --closure-mode soft "
    "--nonlocal-mode off --domain-mode fixed --operator-diagnostics --operator-diagnostics-interval 1"
)

TENSOR_FIELD_TOKENS = [
    "K_raw_xx_field",
    "K_raw_xy_field",
    "K_raw_yy_field",
    "g_xx_field",
    "g_xy_field",
    "g_yy_field",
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


def _find_one(directory: str, suffix: str) -> Path:
    matches = sorted((RUN_DIR / directory).glob(f"*{suffix}"))
    if not matches:
        raise FileNotFoundError(f"expected at least one {suffix} in {directory}, found 0")
    return max(matches, key=lambda path: path.stat().st_mtime)


def _header(jsonl_path: Path) -> dict:
    return json.loads(jsonl_path.read_text(encoding="utf-8").splitlines()[0])


def _field_keys(npz_path: Path) -> list[str]:
    with np.load(npz_path) as npz:
        return sorted(key for key in npz.files if not key.endswith("__steps"))


def _run_payload(label: str, command: str) -> dict:
    jsonl = _find_one(label, ".jsonl")
    fields = _find_one(label, ".fields.npz")
    log = RUN_DIR / ("default_off_smoke.log" if label == "default-off-telemetry" else "default_on_smoke.log")
    header = _header(jsonl)
    keys = _field_keys(fields)
    tensor_keys = [key for key in keys if any(token in key for token in TENSOR_FIELD_TOKENS)]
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
        "field_key_count": len(keys),
        "field_keys": keys,
        "tensor_field_keys": tensor_keys,
    }


def build_summary() -> dict:
    step1 = _load_json(STEP1_PATH)
    contract = _load_json(CONTRACT_PATH)
    baseline_keys = step1["field_key_inventory"]["field_keys"]
    off = _run_payload("default-off-telemetry", DEFAULT_OFF_COMMAND)
    on = _run_payload("default-on-telemetry", DEFAULT_ON_COMMAND)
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
    field_keys_unchanged = off["field_keys"] == baseline_keys and on["field_keys"] == baseline_keys
    no_tensor_payloads = off["tensor_field_keys"] == [] and on["tensor_field_keys"] == []
    return {
        "schema_id": "p28c_step3_default_off_flag_plumbing_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "step_id": "step_3",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Verify default-off operator tensor flag plumbing and telemetry metadata without tensor payloads.",
        "source_refs": {
            "step1_freeze": "experiments/configs/p28c_step1_v22_freeze_record_v1.json",
            "step2_contract": "experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json",
            "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
        },
        "runtime_code_hash_after_step3": _sha256(ROOT / "simulations/active/simulation-v22-cuda.py"),
        "default_off_run": off,
        "default_on_run": on,
        "comparisons": {
            "metadata_records_flag_state": metadata_ok,
            "default_off_field_keys_match_step1_freeze": off["field_keys"] == baseline_keys,
            "default_on_field_keys_match_step1_freeze": on["field_keys"] == baseline_keys,
            "field_keys_unchanged_from_step1": field_keys_unchanged,
            "no_tensor_payloads_emitted": no_tensor_payloads,
        },
        "verdict": {
            "status": "default_off_flag_plumbing_complete_metadata_only",
            "step3_pass": metadata_ok and field_keys_unchanged and no_tensor_payloads,
            "summary": (
                "The opt-in tensor telemetry flag is plumbed into metadata. Default-off and default-on Step-3 "
                "smokes preserve the Step-1 field keys and emit no tensor payloads."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 4 - Add Read-Only Tensor Hook Payloads",
            "guard": "Tensor fields may now be added only under RC_READBACK_OPERATOR_TENSOR_DUMP=1.",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 3 - Default-Off Flag Plumbing",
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
