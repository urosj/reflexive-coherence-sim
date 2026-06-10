from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section3a_parameter_effect_witness_dt as s3dt  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_jsonl(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n", encoding="utf-8")
    return path


def _run_summary(*, base: float, slope: float, births: float, births_mean: float, i_mass: float, i_cont: float) -> dict:
    return {
        "stage": "run_summary",
        "sim_device": "cuda",
        "spark_threshold_policy_id": "v21_spark_threshold_affine_formula_v1",
        "spark_threshold_base": base,
        "spark_threshold_closure_slope": slope,
        "identity_births_step_total": births,
        "spark_proxy_feedback_indirect_births_step_mean": births_mean,
        "I_mass_step_mean": i_mass,
        "I_cont_mass_step_mean": i_cont,
    }


def _dt_summary(*, ratio: float, first_dip: int | None, duration: int) -> dict:
    return {
        "schema_id": "v20_dt_collapse_summary_v1",
        "selected_range": {
            "dt_collapse_ratio_baseline_over_min": ratio,
            "first_dip_step": first_dip,
            "duration_below_threshold_steps": duration,
        },
    }


def _seed_case(repo: Path) -> tuple[Path, Path]:
    runs_root = repo / "runs"
    dt_root = repo / "dt"
    labels = ("baseline", "base_high", "slope_low")
    for cell in ("cell1", "cell4"):
        for label in labels:
            run_dir = runs_root / cell / label / "telemetry"
            dt_dir = dt_root / cell / label / "reports"
            if cell == "cell1":
                baseline = _run_summary(base=0.5, slope=0.35, births=31, births_mean=0.044, i_mass=208.2, i_cont=106.3)
                base_high = _run_summary(base=0.85, slope=0.35, births=33, births_mean=0.047, i_mass=209.5, i_cont=106.2)
                slope_low = _run_summary(base=0.5, slope=0.05, births=31, births_mean=0.044, i_mass=208.2, i_cont=106.3)
                dt_baseline = _dt_summary(ratio=12.05, first_dip=549, duration=6)
                dt_base_high = _dt_summary(ratio=9.77, first_dip=549, duration=6)
                dt_slope_low = _dt_summary(ratio=12.05, first_dip=549, duration=6)
            else:
                baseline = _run_summary(base=0.5, slope=0.35, births=35, births_mean=0.05, i_mass=225.5, i_cont=110.3)
                base_high = _run_summary(base=0.85, slope=0.35, births=30, births_mean=0.043, i_mass=226.9, i_cont=110.6)
                slope_low = _run_summary(base=0.5, slope=0.05, births=31, births_mean=0.044, i_mass=225.7, i_cont=110.3)
                dt_baseline = _dt_summary(ratio=8.68, first_dip=429, duration=7)
                dt_base_high = _dt_summary(ratio=8.09, first_dip=429, duration=8)
                dt_slope_low = _dt_summary(ratio=8.69, first_dip=429, duration=7)
            rows = {
                "baseline": baseline,
                "base_high": base_high,
                "slope_low": slope_low,
            }
            dt_rows = {
                "baseline": dt_baseline,
                "base_high": dt_base_high,
                "slope_low": dt_slope_low,
            }
            _write_jsonl(run_dir / "sim.jsonl", [rows[label]])
            _write_json(dt_dir / "dt_collapse_summary_v1.json", dt_rows[label])
    return runs_root, dt_root


def test_build_report_passes_with_dt_window_effects(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    runs_root, dt_root = _seed_case(repo)
    payload = s3dt.build_report(
        runs_root=runs_root,
        dt_root=dt_root,
        labels=("baseline", "base_high", "slope_low"),
        expected_cell1_dip_step=549,
        expected_cell4_dip_step=429,
        min_births_delta=1.0,
        min_dt_ratio_delta=1.0e-3,
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["dt_window_effect_detected_hard_check_pass"] is True
    assert hard["nontrivial_effect_detected_hard_check_pass"] is True


def test_build_report_fails_when_baseline_anchor_wrong(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    runs_root, dt_root = _seed_case(repo)
    payload = s3dt.build_report(
        runs_root=runs_root,
        dt_root=dt_root,
        labels=("baseline", "base_high", "slope_low"),
        expected_cell1_dip_step=999,
        expected_cell4_dip_step=429,
        min_births_delta=1.0,
        min_dt_ratio_delta=1.0e-3,
    )
    hard = payload["hard_checks"]
    assert hard["baseline_cell1_dip_anchor_hard_check_pass"] is False
    assert hard["all_pass"] is False
