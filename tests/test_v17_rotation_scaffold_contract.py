from __future__ import annotations

import ast
import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-v17-cuda.py"
BASELINE_SCRIPT_PATH = ROOT / "experiments" / "scripts" / "run_v17_iter1_baselines.sh"
MATRIX_SCRIPT_PATH = ROOT / "experiments" / "scripts" / "run_readback_matrix.py"


def _parse_args_fn_or_skip() -> ast.FunctionDef:
    if not SIM_PATH.exists():
        pytest.skip("simulation-v17-cuda.py not present yet")
    tree = ast.parse(SIM_PATH.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "_parse_args":
            return node
    raise AssertionError("Expected _parse_args() in simulation-v17-cuda.py")


def _add_argument_calls(parse_fn: ast.FunctionDef) -> dict[str, ast.Call]:
    out: dict[str, ast.Call] = {}
    for node in ast.walk(parse_fn):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Attribute) or node.func.attr != "add_argument":
            continue
        if not node.args:
            continue
        first = node.args[0]
        if not isinstance(first, ast.Constant) or not isinstance(first.value, str):
            continue
        flag = first.value
        if flag.startswith("--"):
            out[flag] = node
    return out


def _kw_constant(call: ast.Call, key: str):
    for kw in call.keywords:
        if kw.arg != key:
            continue
        val = kw.value
        if isinstance(val, ast.Constant):
            return val.value
        if isinstance(val, (ast.List, ast.Tuple)):
            out = []
            for elt in val.elts:
                if isinstance(elt, ast.Constant):
                    out.append(elt.value)
            return out
    return None


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_v17_lane_and_iteration1_baseline_script_exist() -> None:
    assert SIM_PATH.exists(), "Missing simulation-v17-cuda.py"
    assert BASELINE_SCRIPT_PATH.exists(), "Missing run_v17_iter1_baselines.sh"


def test_v17_rotation_cli_surface_contract() -> None:
    parse_fn = _parse_args_fn_or_skip()
    calls = _add_argument_calls(parse_fn)

    required_flags = {
        "--rotation-mode",
        "--rot-omega",
        "--rot-sigma",
        "--rot-cap-speed",
        "--rot-core-radius",
        "--rot-warmup-steps",
        "--rot-warmup-ramp",
        "--rot-warmup-decay",
        "--rot-memory-gamma",
        "--rot-seed-kind",
        "--rot-seed-center",
        "--rot-seed-strength",
        "--rot-seed-radius",
        "--rot-seed-width",
        "--rot-vortex-json",
    }
    missing = sorted(required_flags - set(calls.keys()))
    assert not missing, f"Missing v17 rotation CLI flags: {missing}"

    rot_mode_choices = set(_kw_constant(calls["--rotation-mode"], "choices") or [])
    assert rot_mode_choices == {
        "off",
        "seed_only",
        "warmup_vortex",
        "reflexive_gradC",
        "reflexive_J2",
        "reflexive_J2_memory",
    }
    assert _kw_constant(calls["--rotation-mode"], "default") == "off"
    assert _kw_constant(calls["--rot-cap-speed"], "default") == "auto"


def test_v17_rotation_metadata_fields_are_wired() -> None:
    text = SIM_PATH.read_text(encoding="utf-8")
    for key in (
        '"rotation_mode": rotation_mode',
        '"rotation_source": rotation_source',
        '"psi_builder_source": psi_builder_source',
        '"warmup_steps": warmup_steps',
        '"memory_gamma": memory_gamma',
        "'rotation_mode': rotation_mode",
        "'rotation_source': rotation_source",
        "'psi_builder_source': psi_builder_source",
        "'warmup_steps': warmup_steps",
        "'memory_gamma': memory_gamma",
    ):
        assert key in text


def test_v17_iteration1_baseline_freeze_script_enforces_rotation_off() -> None:
    text = BASELINE_SCRIPT_PATH.read_text(encoding="utf-8")
    assert 'ROTATION_MODE="${ROTATION_MODE:-off}"' in text
    assert 'ROT_CORE_RADIUS="${ROT_CORE_RADIUS:-0.0}"' in text
    assert "baseline freeze requires ROTATION_MODE=off" in text
    assert '--rotation-mode "${ROTATION_MODE}"' in text
    assert '--rot-core-radius "${ROT_CORE_RADIUS}"' in text
    assert '"rot_core_radius": ${ROT_CORE_RADIUS}' in text
    assert "envelope_lock.json" in text


def test_readback_matrix_profile_args_include_v17_rotation_off() -> None:
    mod = _load_module(MATRIX_SCRIPT_PATH, "readback_matrix_v17_mod")
    args = mod._profile_extra_args("simulations/active/simulation-v17-cuda.py")
    assert "--rotation-mode off" in args
