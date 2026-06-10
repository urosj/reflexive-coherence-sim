#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
RUN_DIR = ROOT / "outputs" / "p28c" / "step8-default-on-tensor-telemetry-smoke-v1"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_dump_smoke_v1.json"
MARKDOWN_PATH = RUN_DIR / "p28c_operator_tensor_dump_smoke.md"
CONTRACT_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_telemetry_contract_v1.json"
STEP7_PATH = ROOT / "experiments" / "configs" / "p28c_default_off_regression_v1.json"


DEFAULT_ON_COMMAND = (
    "RC_READBACK_OPERATOR_TENSOR_DUMP=1 "
    "RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=4 "
    "RC_READBACK_FIELD_INTERVAL=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/p28c/step8-default-on-tensor-telemetry-smoke-v1/default-on-telemetry "
    "./venv/bin/python simulations/active/simulation-v22-cuda.py --headless --headless-steps 4 "
    "--nx 64 --ny 64 --seed 2803 --storage-mode memory --snapshot-interval 100 --closure-mode soft "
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


def _field_inventory(npz_path: Path) -> tuple[list[str], dict[str, list[int]], dict[str, list[int]], dict[str, dict[str, float | bool]]]:
    with np.load(npz_path) as npz:
        keys = sorted(key for key in npz.files if not key.endswith("__steps"))
        shapes = {key: list(npz[key].shape) for key in keys}
        steps = {
            key.removesuffix("__steps"): npz[key].astype(np.int64).tolist()
            for key in sorted(npz.files)
            if key.endswith("__steps")
        }
        stats = {}
        for key in keys:
            arr = np.asarray(npz[key])
            finite = np.isfinite(arr)
            finite_values = arr[finite]
            stats[key] = {
                "nonfinite_count": int(arr.size - int(finite.sum())),
                "finite_fraction": float(finite.mean()) if arr.size else 0.0,
                "nonzero_fraction": float((np.abs(arr) > 0.0).mean()) if arr.size else 0.0,
                "all_zero": bool(np.allclose(arr, 0.0)),
                "min": float(np.min(finite_values)) if finite_values.size else None,
                "max": float(np.max(finite_values)) if finite_values.size else None,
                "mean": float(np.mean(finite_values)) if finite_values.size else None,
                "abs_max": float(np.nanmax(np.abs(arr))) if arr.size else 0.0,
            }
    return keys, shapes, steps, stats


def build_summary() -> dict:
    contract = _load_json(CONTRACT_PATH)
    step7 = _load_json(STEP7_PATH)
    required = contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"]
    preferred = contract["field_sets"]["preferred_component_fields"]
    expected_tensor_keys = sorted(required + preferred)
    jsonl = _find_one("default-on-telemetry", ".jsonl")
    fields = _find_one("default-on-telemetry", ".fields.npz")
    header = _header(jsonl)
    keys, shapes, steps, stats = _field_inventory(fields)
    tensor_keys = sorted(key for key in keys if key in set(expected_tensor_keys))
    tensor_stats = {key: stats[key] for key in tensor_keys}
    existing_reference_keys = [
        "post_gradC__gradC_dx_field",
        "post_J_postclamp__Jx_field",
        "post_core_pre_closure__C_field",
    ]
    spatial_shapes = {
        key: shapes[key][-2:]
        for key in [*existing_reference_keys, *required, "post_g_postblend__g_xx_field"]
        if key in shapes
    }
    expected_steps = [1, 2, 3, 4]
    k_tensor_keys = [key for key in tensor_keys if key.startswith("post_K_raw__")]
    g_tensor_keys = [key for key in tensor_keys if key.startswith("post_g_postblend__")]
    checks = {
        "step7_default_off_regression_passed": step7["verdict"]["status"] == "default_off_regression_passed",
        "operator_tensor_flag_enabled": header.get("operator_tensor_dump_enabled") is True,
        "contract_id_matches": header.get("operator_tensor_telemetry_contract_id") == contract["schema_id"],
        "contract_version_matches": header.get("operator_tensor_telemetry_contract_version") == contract["schema_version"],
        "coordinate_convention_matches_contract": header.get("operator_tensor_coordinate_convention")
        == contract["tensor_coordinate_convention"],
        "stage_semantics_present": bool(header.get("operator_tensor_stage_semantics")),
        "required_tensor_fields_present": sorted(key for key in required if key in keys) == sorted(required),
        "preferred_tensor_fields_present": sorted(key for key in preferred if key in keys) == sorted(preferred),
        "no_missing_preferred_tensor_fields": header.get("operator_tensor_missing_preferred_tensor_fields") == [],
        "only_expected_tensor_keys_added": tensor_keys == expected_tensor_keys,
        "tensor_spatial_shapes_match_reference_fields": len({tuple(shape) for shape in spatial_shapes.values()}) == 1,
        "k_tensor_steps_match_interval": all(steps.get(key) == expected_steps for key in k_tensor_keys),
        "g_tensor_steps_match_interval": all(steps.get(key) == expected_steps for key in g_tensor_keys),
        "tensor_values_finite_dominate": all(row["finite_fraction"] >= 0.999 for row in tensor_stats.values()),
        "tensor_nonfinite_counts_are_zero": all(row["nonfinite_count"] == 0 for row in tensor_stats.values()),
        "tensor_values_not_all_zero": all(not row["all_zero"] for row in tensor_stats.values()),
        "l4_availability_hint_is_provenance_only": header.get("operator_tensor_l4_availability_hint")
        == "tensor_payloads_present_l4_analyzer_not_yet_enabled",
    }
    step8_pass = all(checks.values())
    return {
        "schema_id": "p28c_operator_tensor_dump_smoke_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "step_id": "step_8",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Validate default-on operator tensor telemetry smoke for P28 L4 provenance.",
        "source_refs": {
            "operator_tensor_contract": "experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json",
            "step7_default_off_regression": "experiments/configs/p28c_default_off_regression_v1.json",
            "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
        },
        "runtime_code_hash_after_step8": _sha256(ROOT / "simulations" / "active" / "simulation-v22-cuda.py"),
        "default_on_smoke": {
            "command": DEFAULT_ON_COMMAND,
            "log_ref": _rel(RUN_DIR / "default_on_tensor_smoke.log"),
            "log_sha256": _sha256(RUN_DIR / "default_on_tensor_smoke.log"),
            "telemetry_jsonl_ref": _rel(jsonl),
            "telemetry_jsonl_sha256": _sha256(jsonl),
            "field_dump_ref": _rel(fields),
            "field_dump_sha256": _sha256(fields),
            "operator_tensor_dump_enabled": bool(header.get("operator_tensor_dump_enabled")),
            "operator_tensor_l4_availability_hint": header.get("operator_tensor_l4_availability_hint"),
            "field_key_count": len(keys),
            "tensor_field_count": len(tensor_keys),
            "tensor_field_keys": tensor_keys,
            "required_tensor_fields_present": sorted(key for key in required if key in keys),
            "preferred_tensor_fields_present": sorted(key for key in preferred if key in keys),
            "spatial_shape_refs": spatial_shapes,
            "tensor_step_refs": {key: steps[key] for key in tensor_keys},
            "tensor_field_stats": tensor_stats,
        },
        "checks": checks,
        "verdict": {
            "status": "operator_tensor_telemetry_present_for_l4_provenance" if step8_pass else "operator_tensor_smoke_failed",
            "step8_pass": step8_pass,
            "summary": (
                "Default-on tensor telemetry is present, shape-compatible, finite-dominant, and provenance-complete for later L4 analyzer work."
                if step8_pass
                else "Default-on tensor telemetry smoke failed; inspect required fields, metadata, shape, or value checks."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 9 - Define P28 L4 Reopen Criteria",
            "guard": "Telemetry is provenance-ready; L4 analyzer remains disabled until reopen criteria are recorded.",
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28C Step 8 - Default-On Tensor Telemetry Smoke",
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
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
