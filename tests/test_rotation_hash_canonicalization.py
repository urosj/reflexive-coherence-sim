from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
TIERB_PATH = ROOT / "experiments" / "scripts" / "run_readback_tierB.py"


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_rotation_hash_canonicalization_tolerates_tiny_float_jitter() -> None:
    mod = _load_module(TIERB_PATH, "tierb_hash_canon_mod")
    payload_a = {
        "rotation_mode": "warmup_vortex",
        "resolved": {
            "dt": 0.004025494872520298,
            "cap_speed_used": 6.277641256651123,
            "seed_center": [1.1229208707809448, 1.1514387130737305],
        },
    }
    payload_b = {
        "rotation_mode": "warmup_vortex",
        "resolved": {
            "dt": 0.004025494872520299,  # tiny representational jitter
            "cap_speed_used": 6.277641256651124,
            "seed_center": [1.1229208707809449, 1.1514387130737306],
        },
    }
    assert mod._hash_jsonish(payload_a) == mod._hash_jsonish(payload_b)


def test_rotation_hash_canonicalization_detects_meaningful_float_change() -> None:
    mod = _load_module(TIERB_PATH, "tierb_hash_canon_mod_delta")
    payload_a = {"resolved": {"cap_speed_used": 6.277641256651123}}
    payload_b = {"resolved": {"cap_speed_used": 6.277741256651123}}  # meaningful delta
    assert mod._hash_jsonish(payload_a) != mod._hash_jsonish(payload_b)


def test_rotation_hash_canonicalization_normalizes_signed_zero() -> None:
    mod = _load_module(TIERB_PATH, "tierb_hash_canon_mod_zero")
    payload_pos = {"resolved": {"x": 0.0}}
    payload_neg = {"resolved": {"x": -0.0}}
    assert mod._hash_jsonish(payload_pos) == mod._hash_jsonish(payload_neg)


def test_rotation_config_hash_uses_config_bundle_not_runtime_sidecar_stats(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    mod = _load_module(TIERB_PATH, "tierb_hash_canon_mod_bundle")

    metadata_row = {
        "record_type": "hook_stream_metadata",
        "rotation_mode": "reflexive_gradC",
        "rotation_source": "reflexive_state",
        "psi_builder_source": "gradC",
        "warmup_steps": 0,
        "memory_gamma": None,
        "rot_params_resolved": {
            "rotation_mode": "reflexive_gradC",
            "rot_omega": 0.5,
            "rot_sigma_world": 0.05,
            "rot_cap_speed_mode": "auto",
        },
    }
    summary_row = {
        "stage": "run_summary",
        "dt_policy": "adaptive",
        "rot_outside_domain_l1_max": 0.0,
    }
    rows = [metadata_row, summary_row]

    sidecar_a = {
        "resolved": {
            "dt_policy": "adaptive",
            "cap_speed_used_min": 0.10,
            "cap_speed_used_median": 0.12,
            "cap_speed_used_max": 0.17,
        }
    }
    sidecar_b = {
        "resolved": {
            "dt_policy": "adaptive",
            "cap_speed_used_min": 0.09,
            "cap_speed_used_median": 0.11,
            "cap_speed_used_max": 0.20,
        }
    }

    state = {"payload": sidecar_a}

    def _fake_sidecar(**_kwargs):
        return tmp_path / "rotation_config.json", state["payload"]

    monkeypatch.setattr(mod, "_ensure_rotation_sidecar", _fake_sidecar)

    packet_a = mod._build_rotation_branch_packet(
        branch_name="baseline",
        branch_dir=tmp_path,
        rows=rows,
        dx_default=0.1,
    )
    state["payload"] = sidecar_b
    packet_b = mod._build_rotation_branch_packet(
        branch_name="rb",
        branch_dir=tmp_path,
        rows=rows,
        dx_default=0.1,
    )

    assert packet_a["rotation_config_hash"] == packet_b["rotation_config_hash"]
