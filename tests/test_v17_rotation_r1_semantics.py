from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-v17-cuda.py"
SIM_PYTHON = ROOT / "venv" / "bin" / "python"
TIERB_PATH = ROOT / "experiments" / "scripts" / "run_readback_tierB.py"
HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)


def _run_v17_raw(
    mode: str,
    *,
    steps: int,
    extra_args: list[str] | None = None,
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    if not SIM_PATH.exists():
        raise AssertionError("simulation-v17-cuda.py is missing")
    args = extra_args or []
    python_bin = str(SIM_PYTHON) if SIM_PYTHON.exists() else sys.executable
    cmd = [
        python_bin,
        str(SIM_PATH),
        "--headless",
        "--no-vispy",
        "--headless-steps",
        str(steps),
        "--nx",
        "24",
        "--ny",
        "24",
        "--dx",
        "0.1",
        "--seed",
        "1",
        "--snapshot-interval",
        "100",
        "--storage-mode",
        "memory",
        "--closure-mode",
        "off",
        "--nonlocal-mode",
        "off",
        "--domain-mode",
        "fixed",
        "--rotation-mode",
        mode,
        *args,
    ]
    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_FIELD_DUMP"] = "0"
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        cmd,
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )


def _run_v17_help(*, extra_env: dict[str, str] | None = None) -> str:
    python_bin = str(SIM_PYTHON) if SIM_PYTHON.exists() else sys.executable
    env = dict(os.environ)
    if extra_env:
        env.update(extra_env)
    proc = subprocess.run(
        [python_bin, str(SIM_PATH), "--help"],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(f"--help run failed ({proc.returncode}). Output:\n{proc.stdout}")
    return proc.stdout


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _run_v17_and_load_rotation_records(mode: str, *, steps: int, extra_args: list[str] | None = None) -> dict[str, object]:
    proc = _run_v17_raw(mode, steps=steps, extra_args=extra_args)
    if proc.returncode != 0:
        raise AssertionError(f"v17 run failed ({proc.returncode}). Output:\n{proc.stdout}")
    match = list(HOOK_STREAM_RE.finditer(proc.stdout))
    if not match:
        raise AssertionError(f"No hook_stream path in output:\n{proc.stdout}")
    telemetry_path = Path(match[-1].group("path").strip())
    if not telemetry_path.is_absolute():
        telemetry_path = (ROOT / telemetry_path).resolve()
    if not telemetry_path.exists():
        raise AssertionError(f"Missing telemetry file: {telemetry_path}")

    by_step_stage: dict[int, dict[int, dict[str, float | bool | int]]] = {}
    run_summary: dict[str, object] | None = None
    metadata: dict[str, object] | None = None
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("record_type") == "hook_stream_metadata":
                metadata = row
                continue
            stage = row.get("stage")
            if stage == "post_J_postclamp":
                step = int(row.get("step"))
                rk_stage = int(row.get("rk_stage", 0) or 0)
                by_step_stage.setdefault(step, {})[rk_stage] = {
                    "J_rot_rms": float(row.get("J_rot_rms", 0.0) or 0.0),
                    "J_rc_rms": float(row.get("J_rc_rms", 0.0) or 0.0),
                    "J_rot_over_rc": float(row.get("J_rot_over_rc", 0.0) or 0.0),
                    "rot_gate_on": bool(row.get("rot_gate_on", False)),
                    "rk_stage": rk_stage,
                    "rot_cfl_max": float(row.get("rot_cfl_max", 0.0) or 0.0),
                    "rot_scale_min": float(row.get("rot_scale_min", 0.0) or 0.0),
                    "rot_div_rms": float(row.get("rot_div_rms", 0.0) or 0.0),
                    "rot_div_q90": float(row.get("rot_div_q90", 0.0) or 0.0),
                    "rot_outside_domain_l1": float(row.get("rot_outside_domain_l1", 0.0) or 0.0),
                }
            elif stage == "run_summary":
                run_summary = row
    if not by_step_stage:
        raise AssertionError("No post_J_postclamp rows were captured.")
    if run_summary is None:
        raise AssertionError("No run_summary row was captured.")
    if metadata is None:
        raise AssertionError("No hook_stream_metadata row was captured.")

    by_step: dict[int, dict[str, float | bool | int]] = {}
    for step, per_stage in by_step_stage.items():
        selected_stage = max(per_stage.keys())
        by_step[step] = per_stage[selected_stage]
    return {
        "by_step": by_step,
        "run_summary": run_summary,
        "metadata": metadata,
    }


def _assert_param_close(actual: object, expected: object) -> None:
    if isinstance(expected, float):
        assert isinstance(actual, (float, int))
        assert abs(float(actual) - expected) <= 1e-12
        return
    assert actual == expected


@pytest.mark.parametrize(
    "preset_name, mode, extra_args, expected_params, expected_semantics",
    [
        (
            "seed_only",
            "seed_only",
            [
                "--rot-seed-kind", "ring",
                "--rot-seed-center", "auto_com",
                "--rot-seed-strength", "1.0",
                "--rot-seed-radius", "0.32",
                "--rot-seed-width", "0.03",
            ],
            {
                "rotation_mode": "seed_only",
                "rot_seed_kind": "ring",
                "rot_seed_center_mode": "auto_com",
                "rot_seed_strength": 1.0,
                "rot_seed_radius": 0.32,
                "rot_seed_width": 0.03,
            },
            {"gate_ever_on": False, "enabled_steps_exact": 0},
        ),
        (
            "warmup_vortex",
            "warmup_vortex",
            [
                "--rot-warmup-steps", "200",
                "--rot-warmup-ramp", "20",
                "--rot-warmup-decay", "20",
                "--rot-cap-speed", "auto",
                "--rot-omega", "0.5",
                "--rot-sigma", "0.05",
            ],
            {
                "rotation_mode": "warmup_vortex",
                "rot_warmup_steps": 200,
                "rot_warmup_ramp": 20,
                "rot_warmup_decay": 20,
                "rot_cap_speed_mode": "auto",
                "omega": 0.5,
                "rot_sigma_world": 0.05,
            },
            {"gate_ever_on": True, "enabled_steps_min_warmup": True},
        ),
        (
            "reflexive_gradC",
            "reflexive_gradC",
            [
                "--rot-cap-speed", "auto",
                "--rot-omega", "0.5",
                "--rot-sigma", "0.05",
            ],
            {
                "rotation_mode": "reflexive_gradC",
                "rot_cap_speed_mode": "auto",
                "omega": 0.5,
                "rot_sigma_world": 0.05,
            },
            {"gate_ever_on": True, "enabled_steps_positive": True},
        ),
        (
            "reflexive_J2_memory",
            "reflexive_J2_memory",
            [
                "--rot-cap-speed", "auto",
                "--rot-omega", "0.5",
                "--rot-sigma", "0.05",
                "--rot-memory-gamma", "0.05",
            ],
            {
                "rotation_mode": "reflexive_J2_memory",
                "rot_cap_speed_mode": "auto",
                "omega": 0.5,
                "rot_sigma_world": 0.05,
                "rot_memory_gamma": 0.05,
            },
            {"gate_ever_on": True, "enabled_steps_positive": True},
        ),
    ],
)
def test_v17_canonical_presets_runtime_contract_and_hash_stability(
    preset_name: str,
    mode: str,
    extra_args: list[str],
    expected_params: dict[str, object],
    expected_semantics: dict[str, object],
) -> None:
    steps = 8
    tierb_mod = _load_module(TIERB_PATH, f"tierb_hash_mod_{preset_name}")
    records_a = _run_v17_and_load_rotation_records(mode, steps=steps, extra_args=extra_args)
    records_b = _run_v17_and_load_rotation_records(mode, steps=steps, extra_args=extra_args)
    metadata_a = records_a["metadata"]
    run_summary_a = records_a["run_summary"]
    metadata_b = records_b["metadata"]
    run_summary_b = records_b["run_summary"]
    assert isinstance(metadata_a, dict)
    assert isinstance(run_summary_a, dict)
    assert isinstance(metadata_b, dict)
    assert isinstance(run_summary_b, dict)

    rot_params_a = metadata_a.get("rot_params_resolved")
    assert isinstance(rot_params_a, dict), f"{preset_name}: missing rot_params_resolved"
    for key, expected in expected_params.items():
        assert key in rot_params_a, f"{preset_name}: missing rot_params_resolved[{key}]"
        _assert_param_close(rot_params_a.get(key), expected)

    sidecar_path = run_summary_a.get("rotation_config_json")
    assert isinstance(sidecar_path, str) and sidecar_path.strip(), f"{preset_name}: missing sidecar path"
    assert Path(sidecar_path).exists(), f"{preset_name}: sidecar path does not exist: {sidecar_path}"

    gate_ever_on = bool(run_summary_a.get("rot_gate_ever_on"))
    enabled_steps = int(run_summary_a.get("rot_enabled_steps", 0))
    steps_total = int(run_summary_a.get("steps_total", 0))
    assert steps_total == steps

    if expected_semantics.get("enabled_steps_exact") is not None:
        assert enabled_steps == int(expected_semantics["enabled_steps_exact"])
    if expected_semantics.get("enabled_steps_min_warmup"):
        warmup_steps = int(rot_params_a.get("rot_warmup_steps", 0))
        assert enabled_steps == min(warmup_steps, steps_total)
        assert bool(run_summary_a.get("rot_gate_off_after_warmup_ok")) is True
    if expected_semantics.get("enabled_steps_positive"):
        assert enabled_steps > 0
    assert gate_ever_on is bool(expected_semantics["gate_ever_on"])

    bundle_a = {
        "rotation_mode": metadata_a.get("rotation_mode"),
        "rotation_source": metadata_a.get("rotation_source"),
        "psi_builder_source": metadata_a.get("psi_builder_source"),
        "warmup_steps": metadata_a.get("warmup_steps"),
        "memory_gamma": metadata_a.get("memory_gamma"),
        "dt_policy": run_summary_a.get("dt_policy"),
        "rot_params_resolved": metadata_a.get("rot_params_resolved"),
    }
    bundle_b = {
        "rotation_mode": metadata_b.get("rotation_mode"),
        "rotation_source": metadata_b.get("rotation_source"),
        "psi_builder_source": metadata_b.get("psi_builder_source"),
        "warmup_steps": metadata_b.get("warmup_steps"),
        "memory_gamma": metadata_b.get("memory_gamma"),
        "dt_policy": run_summary_b.get("dt_policy"),
        "rot_params_resolved": metadata_b.get("rot_params_resolved"),
    }
    hash_a = tierb_mod._hash_jsonish(bundle_a)
    hash_b = tierb_mod._hash_jsonish(bundle_b)
    assert hash_a == hash_b, f"{preset_name}: rotation hash bundle drifted across repeated identical runs"


def test_v17_seed_only_has_no_runtime_rotation_flux() -> None:
    records = _run_v17_and_load_rotation_records(
        "seed_only",
        steps=4,
        extra_args=["--rot-seed-kind", "ring", "--rot-seed-strength", "0.5"],
    )
    by_step = records["by_step"]
    run_summary = records["run_summary"]
    metadata = records["metadata"]
    assert isinstance(by_step, dict)
    assert isinstance(run_summary, dict)
    assert isinstance(metadata, dict)
    assert sorted(by_step.keys()) == [1, 2, 3, 4]
    for rec in by_step.values():
        assert rec["rot_gate_on"] is False
        assert abs(float(rec["J_rot_rms"])) <= 1e-12
        assert int(rec["rk_stage"]) >= 1
    assert int(run_summary["rot_enabled_steps"]) == 0
    assert float(run_summary["rot_enabled_fraction"]) == 0.0
    assert bool(run_summary["rot_gate_ever_on"]) is False
    assert bool(run_summary["rot_gate_off_after_warmup_ok"]) is True
    assert str(metadata.get("rotation_model_class")) == "seed_or_schedule"


def test_v17_warmup_vortex_shuts_off_after_warmup_window() -> None:
    records = _run_v17_and_load_rotation_records(
        "warmup_vortex",
        steps=5,
        extra_args=[
            "--rot-warmup-steps",
            "2",
            "--rot-warmup-ramp",
            "0",
            "--rot-warmup-decay",
            "0",
            "--rot-seed-kind",
            "ring",
            "--rot-seed-strength",
            "0.5",
        ],
    )
    by_step = records["by_step"]
    run_summary = records["run_summary"]
    assert isinstance(by_step, dict)
    assert isinstance(run_summary, dict)
    assert sorted(by_step.keys()) == [1, 2, 3, 4, 5]
    assert by_step[1]["rot_gate_on"] is True
    assert by_step[2]["rot_gate_on"] is True
    assert by_step[3]["rot_gate_on"] is False
    assert by_step[4]["rot_gate_on"] is False
    assert by_step[5]["rot_gate_on"] is False

    assert float(by_step[1]["J_rot_rms"]) > 0.0
    assert float(by_step[2]["J_rot_rms"]) > 0.0
    assert abs(float(by_step[3]["J_rot_rms"])) <= 1e-12
    assert abs(float(by_step[4]["J_rot_rms"])) <= 1e-12
    assert abs(float(by_step[5]["J_rot_rms"])) <= 1e-12
    assert int(run_summary["steps_total"]) == 5
    assert int(run_summary["rot_enabled_steps"]) == 2
    assert abs(float(run_summary["rot_enabled_fraction"]) - 0.4) <= 1e-9
    assert bool(run_summary["rot_gate_ever_on"]) is True
    assert bool(run_summary["rot_gate_off_after_warmup_ok"]) is True
    assert bool(run_summary["warmup_audit_pass"]) is True


def test_v17_off_mode_reports_zero_enabled_steps() -> None:
    records = _run_v17_and_load_rotation_records("off", steps=3)
    run_summary = records["run_summary"]
    assert isinstance(run_summary, dict)
    assert int(run_summary["steps_total"]) == 3
    assert int(run_summary["rot_enabled_steps"]) == 0
    assert float(run_summary["rot_enabled_fraction"]) == 0.0
    assert bool(run_summary["rot_gate_ever_on"]) is False
    assert bool(run_summary["rot_gate_off_after_warmup_ok"]) is True


def test_v17_reflexive_gradc_emits_safety_witnesses() -> None:
    records = _run_v17_and_load_rotation_records(
        "reflexive_gradC",
        steps=4,
        extra_args=["--rot-cap-speed", "auto", "--rot-omega", "0.5", "--rot-sigma", "0.05"],
    )
    by_step = records["by_step"]
    run_summary = records["run_summary"]
    metadata = records["metadata"]
    assert isinstance(by_step, dict)
    assert isinstance(run_summary, dict)
    assert isinstance(metadata, dict)
    assert int(run_summary["rot_enabled_steps"]) == 4
    assert bool(run_summary["rot_gate_ever_on"]) is True
    assert str(run_summary["rot_cfl_status"]) in {"ok", "warn", "fail"}
    assert float(run_summary["rot_cfl_max"]) <= 0.25 + 1e-6
    assert abs(float(run_summary.get("rot_outside_domain_l1_max", 0.0) or 0.0)) <= 1e-12
    assert str(metadata.get("rotation_model_class")) == "reflexive_constitutive"
    assert str(metadata.get("psi_builder_source")) == "gradC"
    for rec in by_step.values():
        assert rec["rot_gate_on"] is True
        assert rec["rot_cfl_max"] <= 0.25 + 1e-6
        assert rec["rot_scale_min"] <= 1.0 + 1e-9
        assert rec["rot_div_rms"] >= 0.0
        assert rec["rot_div_q90"] >= 0.0
        assert abs(float(rec["rot_outside_domain_l1"])) <= 1e-12


def test_v17_divergence_witness_stays_near_zero_for_uncapped_perp_grad() -> None:
    records = _run_v17_and_load_rotation_records(
        "reflexive_gradC",
        steps=5,
        extra_args=["--rot-cap-speed", "auto", "--rot-omega", "0.5", "--rot-sigma", "0.05"],
    )
    run_summary = records["run_summary"]
    assert isinstance(run_summary, dict)
    rot_div_rms_med = float(run_summary.get("rot_div_rms_med", 1.0))
    rot_div_q90_med = float(run_summary.get("rot_div_q90_med", 1.0))
    assert rot_div_rms_med <= 1e-4
    assert rot_div_q90_med <= 1e-4


def test_v17_rotation_off_parity_ignores_rotation_tuning_flags() -> None:
    baseline = _run_v17_and_load_rotation_records("off", steps=4)
    tuned = _run_v17_and_load_rotation_records(
        "off",
        steps=4,
        extra_args=[
            "--rot-omega",
            "0.9",
            "--rot-sigma",
            "0.2",
            "--rot-cap-speed",
            "1.0",
            "--rot-warmup-steps",
            "12",
            "--rot-memory-gamma",
            "0.9",
        ],
    )
    base_steps = baseline["by_step"]
    tuned_steps = tuned["by_step"]
    assert sorted(base_steps.keys()) == sorted(tuned_steps.keys()) == [1, 2, 3, 4]
    for step in sorted(base_steps.keys()):
        a = base_steps[step]
        b = tuned_steps[step]
        assert a["rot_gate_on"] is False and b["rot_gate_on"] is False
        assert abs(float(a["J_rot_rms"])) <= 1e-12
        assert abs(float(b["J_rot_rms"])) <= 1e-12
        assert abs(float(a["J_rc_rms"]) - float(b["J_rc_rms"])) <= 1e-10
        assert abs(float(a["J_rot_over_rc"]) - float(b["J_rot_over_rc"])) <= 1e-12


def test_v17_reflexive_j2_uses_rc_provenance() -> None:
    records = _run_v17_and_load_rotation_records(
        "reflexive_J2",
        steps=3,
        extra_args=["--rot-cap-speed", "auto", "--rot-omega", "0.4", "--rot-sigma", "0.05"],
    )
    run_summary = records["run_summary"]
    metadata = records["metadata"]
    assert isinstance(run_summary, dict)
    assert isinstance(metadata, dict)
    assert str(metadata.get("psi_builder_source")) == "J_RC"
    assert str(metadata.get("rotation_source")) == "reflexive_state"
    assert bool(run_summary["rot_gate_ever_on"]) is True


def test_v17_reflexive_j2_forced_total_source_fails_fast() -> None:
    proc = _run_v17_raw(
        "reflexive_J2",
        steps=3,
        extra_args=[
            "--rot-cap-speed",
            "auto",
            "--rot-test-force-j2-source",
            "total",
        ],
        extra_env={"PAPER16_TEST_MODE": "1"},
    )
    assert proc.returncode != 0, "Run unexpectedly succeeded; provenance guard did not trigger."
    out = proc.stdout
    assert "Reflexive J2 provenance violation" in out
    assert "total flux" in out


def test_v17_vortex_json_hash_stable_across_paths(tmp_path: Path) -> None:
    payload = {
        "vortices": [
            {
                "kind": "ring",
                "center": "auto_com",
                "strength": 1.0,
                "radius": 0.32,
                "width": 0.03,
            }
        ]
    }
    path_a = tmp_path / "vortex-a.json"
    path_b = tmp_path / "nested" / "vortex-b.json"
    path_b.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(payload, sort_keys=True)
    path_a.write_text(body, encoding="utf-8")
    path_b.write_text(body, encoding="utf-8")
    expected_hash = hashlib.sha256(path_a.read_bytes()).hexdigest()

    rec_a = _run_v17_and_load_rotation_records(
        "warmup_vortex",
        steps=3,
        extra_args=["--rot-vortex-json", str(path_a), "--rot-warmup-steps", "3"],
    )
    rec_b = _run_v17_and_load_rotation_records(
        "warmup_vortex",
        steps=3,
        extra_args=["--rot-vortex-json", str(path_b), "--rot-warmup-steps", "3"],
    )
    meta_a = rec_a["metadata"]
    meta_b = rec_b["metadata"]
    run_a = rec_a["run_summary"]
    run_b = rec_b["run_summary"]
    assert isinstance(meta_a, dict)
    assert isinstance(meta_b, dict)
    assert isinstance(run_a, dict)
    assert isinstance(run_b, dict)

    params_a = meta_a.get("rot_params_resolved")
    params_b = meta_b.get("rot_params_resolved")
    assert isinstance(params_a, dict)
    assert isinstance(params_b, dict)
    assert str(params_a.get("rot_vortex_json_hash")) == expected_hash
    assert str(params_b.get("rot_vortex_json_hash")) == expected_hash
    assert str(run_a.get("rot_vortex_json_hash")) == expected_hash
    assert str(run_b.get("rot_vortex_json_hash")) == expected_hash


def test_v17_rot_vortex_json_missing_file_fails_fast() -> None:
    missing = ROOT / "outputs" / "__missing_rot_vortex_spec__.json"
    proc = _run_v17_raw(
        "warmup_vortex",
        steps=2,
        extra_args=["--rot-vortex-json", str(missing), "--rot-warmup-steps", "2"],
    )
    assert proc.returncode != 0
    assert "--rot-vortex-json file not found" in proc.stdout


def test_v17_test_fault_flag_visibility_is_gated_by_test_mode() -> None:
    normal_help = _run_v17_help()
    assert "--rot-test-force-j2-source" not in normal_help

    test_help = _run_v17_help(extra_env={"PAPER16_TEST_MODE": "1"})
    assert "--rot-test-force-j2-source" in test_help
