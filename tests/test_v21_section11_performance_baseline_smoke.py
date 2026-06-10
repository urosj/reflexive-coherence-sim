from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section11_performance_baseline_smoke as perf  # noqa: E402


def _write_run_log(path: Path, *, wall_seconds: float, device: str = "cuda", steps: int = 220, interval: int = 3) -> Path:
    knobs = {
        "applied_knobs": {
            "closure_mode": "soft",
            "domain_mode": "adaptive",
            "domain_adapt_interval": interval,
            "nonlocal_mode": "on",
            "homeostat_mode": "domain",
            "homeostat_target": "A_active",
            "homeostat_source_shape": "mask_high",
            "homeostat_source_balance": "global",
        }
    }
    lines = [
        f"Using device: {device}",
        f"[P18_KNOB_ECHO] {json.dumps(knobs, sort_keys=True)}",
        "[INIT] source=compiled_field path=/tmp/repo/outputs/landscapes/cell-4-nx128/init_field.npz key=C0 layout=nx_ny",
        f"[HEADLESS DONE] steps={steps}  dt=6.250e-03  mass=1.0  I_mass=1.0  ids=1",
        f"wall_seconds={wall_seconds:.2f}",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _write_command(path: Path, *, interval: int = 3) -> Path:
    text = (
        "./venv/bin/python simulations/active/simulation-v21-cuda.py "
        "--headless --headless-steps 220 --domain-mode adaptive "
        f"--domain-adapt-interval {interval} "
        "--homeostat-mode domain --homeostat-target A_active"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n", encoding="utf-8")
    return path


def _policy() -> dict:
    return {
        "schema_id": "v21_performance_baseline_smoke_policy_v1",
        "policy_id": "v21_performance_baseline_smoke_policy_v1",
        "benchmarks": {
            "homeostat_cell4_nx128_steps220_lowsoft_slope_low": {
                "required_device": "cuda",
                "required_steps": 220,
                "required_init_field_suffix": "outputs/landscapes/cell-4-nx128/init_field.npz",
                "required_knob_values": {
                    "closure_mode": "soft",
                    "domain_mode": "adaptive",
                    "nonlocal_mode": "on",
                    "homeostat_mode": "domain",
                    "homeostat_target": "A_active",
                    "homeostat_source_shape": "mask_high",
                    "homeostat_source_balance": "global",
                },
                "required_command_tokens": [
                    "--domain-mode adaptive",
                    "--domain-adapt-interval 3",
                    "--homeostat-mode domain",
                    "--homeostat-target A_active",
                ],
                "max_regression_ratio": 1.25,
            }
        },
    }


def test_build_report_passes_on_matching_signature_and_ratio(tmp_path: Path) -> None:
    base = _write_run_log(tmp_path / "baseline.log", wall_seconds=10.0, interval=3)
    meas = _write_run_log(tmp_path / "measured.log", wall_seconds=11.0, interval=3)
    base_cmd = _write_command(tmp_path / "baseline.cmd", interval=3)
    meas_cmd = _write_command(tmp_path / "measured.cmd", interval=3)
    payload = perf.build_report(
        baseline_run_log=base,
        measured_run_log=meas,
        baseline_command_path=base_cmd,
        measured_command_path=meas_cmd,
        policy_payload=_policy(),
        benchmark_id="homeostat_cell4_nx128_steps220_lowsoft_slope_low",
    )
    assert payload["hard_checks"]["all_pass"] is True
    ratio = float(payload["comparison"]["regression_ratio_measured_over_baseline"])
    assert abs(ratio - 1.1) < 1.0e-12


def test_build_report_fails_when_ratio_exceeds_policy(tmp_path: Path) -> None:
    base = _write_run_log(tmp_path / "baseline.log", wall_seconds=10.0, interval=3)
    meas = _write_run_log(tmp_path / "measured.log", wall_seconds=13.0, interval=3)
    base_cmd = _write_command(tmp_path / "baseline.cmd", interval=3)
    meas_cmd = _write_command(tmp_path / "measured.cmd", interval=3)
    payload = perf.build_report(
        baseline_run_log=base,
        measured_run_log=meas,
        baseline_command_path=base_cmd,
        measured_command_path=meas_cmd,
        policy_payload=_policy(),
        benchmark_id="homeostat_cell4_nx128_steps220_lowsoft_slope_low",
    )
    assert payload["hard_checks"]["regression_within_tolerance_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_dt_interval_signature_drifts(tmp_path: Path) -> None:
    base = _write_run_log(tmp_path / "baseline.log", wall_seconds=10.0, interval=3)
    meas = _write_run_log(tmp_path / "measured.log", wall_seconds=11.0, interval=3)
    base_cmd = _write_command(tmp_path / "baseline.cmd", interval=3)
    meas_cmd = _write_command(tmp_path / "measured.cmd", interval=5)
    payload = perf.build_report(
        baseline_run_log=base,
        measured_run_log=meas,
        baseline_command_path=base_cmd,
        measured_command_path=meas_cmd,
        policy_payload=_policy(),
        benchmark_id="homeostat_cell4_nx128_steps220_lowsoft_slope_low",
    )
    assert payload["hard_checks"]["measured_signature_match_policy_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
