from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section3a_slope_softness_probe as s33  # noqa: E402


def _write_jsonl(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n", encoding="utf-8")
    return path


def _run_summary(*, slope: float, births: float, births_mean: float, i_mass: float, pixels: float) -> dict:
    return {
        "stage": "run_summary",
        "sim_device": "cuda",
        "spark_threshold_policy_id": "v21_spark_threshold_affine_formula_v1",
        "spark_threshold_base": 0.5,
        "spark_threshold_closure_slope": slope,
        "identity_births_step_total": births,
        "spark_proxy_feedback_indirect_births_step_mean": births_mean,
        "I_mass_step_mean": i_mass,
        "spark_proxy_pixels_mean": pixels,
    }


def _seed_runs(repo: Path) -> Path:
    runs_root = repo / "runs"
    rows = {
        "lowsoft_slope_low": _run_summary(slope=0.05, births=10, births_mean=0.045, i_mass=14.07, pixels=793.27),
        "lowsoft_slope_high": _run_summary(slope=0.5, births=10, births_mean=0.045, i_mass=14.07, pixels=793.27),
        "highsoft_slope_low": _run_summary(slope=0.05, births=13, births_mean=0.059, i_mass=14.25, pixels=712.95),
        "highsoft_slope_high": _run_summary(slope=0.5, births=11, births_mean=0.050, i_mass=14.18, pixels=702.92),
    }
    for label, summary in rows.items():
        _write_jsonl(runs_root / label / "telemetry" / "sim.jsonl", [summary])
    return runs_root


def test_build_report_passes_for_softness_amplified_slope_effect(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    runs_root = _seed_runs(repo)
    payload = s33.build_report(
        runs_root=runs_root,
        low_softness_value=0.2,
        high_softness_value=1.0,
        low_softness_slope_low_label="lowsoft_slope_low",
        low_softness_slope_high_label="lowsoft_slope_high",
        high_softness_slope_low_label="highsoft_slope_low",
        high_softness_slope_high_label="highsoft_slope_high",
        high_softness_births_delta_min_abs=1.0,
        high_softness_pixels_delta_min_abs=1.0,
        low_softness_births_delta_max_abs=0.1,
        low_softness_pixels_delta_max_abs=0.1,
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["low_softness_slope_suppressed_hard_check_pass"] is True
    assert hard["high_softness_slope_effect_detected_hard_check_pass"] is True


def test_build_report_fails_when_high_softness_effect_missing(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    runs_root = _seed_runs(repo)
    # overwrite high-softness high-slope run to match low slope (no effect)
    _write_jsonl(
        runs_root / "highsoft_slope_high" / "telemetry" / "sim.jsonl",
        [_run_summary(slope=0.5, births=13, births_mean=0.059, i_mass=14.25, pixels=712.95)],
    )
    payload = s33.build_report(
        runs_root=runs_root,
        low_softness_value=0.2,
        high_softness_value=1.0,
        low_softness_slope_low_label="lowsoft_slope_low",
        low_softness_slope_high_label="lowsoft_slope_high",
        high_softness_slope_low_label="highsoft_slope_low",
        high_softness_slope_high_label="highsoft_slope_high",
        high_softness_births_delta_min_abs=1.0,
        high_softness_pixels_delta_min_abs=1.0,
        low_softness_births_delta_max_abs=0.1,
        low_softness_pixels_delta_max_abs=0.1,
    )
    hard = payload["hard_checks"]
    assert hard["high_softness_slope_effect_detected_hard_check_pass"] is False
    assert hard["all_pass"] is False
