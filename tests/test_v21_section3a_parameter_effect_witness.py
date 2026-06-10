from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section3a_parameter_effect_witness as s3w  # noqa: E402


def _write_jsonl(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n"
    path.write_text(text, encoding="utf-8")
    return path


def _run_summary(*, base: float, slope: float, active: float, pixels: float, score: float, device: str = "cuda") -> dict:
    return {
        "stage": "run_summary",
        "sim_device": device,
        "spark_threshold_policy_id": "v21_spark_threshold_affine_formula_v1",
        "spark_threshold_policy_hash": "hash",
        "spark_threshold_policy_hash_canonicalization": "json_sorted_keys_no_whitespace_utf8_sha256",
        "spark_threshold_formula": "spark_threshold = spark_threshold_base - spark_threshold_closure_slope * closure_softness_local",
        "spark_threshold_base": base,
        "spark_threshold_closure_slope": slope,
        "spark_proxy_active_step_fraction": active,
        "spark_proxy_pixels_mean": pixels,
        "spark_proxy_score_mean_mean": score,
        "spark_proxy_score_max_mean": score * 1.2,
        "identity_births_step_total": 10.0 * score,
        "I_mass_step_mean": 1.0 + score,
        "I_cont_mass_step_mean": 0.5 + score,
    }


def _run_dir(repo: Path, name: str, summary: dict) -> Path:
    run_dir = repo / "runs" / name
    _write_jsonl(run_dir / "telemetry.jsonl", [summary])
    return run_dir


def test_build_report_passes_with_detectable_and_directional_effects(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    runs = {
        "baseline": _run_dir(repo, "baseline", _run_summary(base=0.5, slope=0.35, active=0.20, pixels=12.0, score=0.10)),
        "base_up": _run_dir(repo, "base_up", _run_summary(base=0.65, slope=0.35, active=0.10, pixels=8.0, score=0.08)),
        "base_down": _run_dir(repo, "base_down", _run_summary(base=0.40, slope=0.35, active=0.32, pixels=18.0, score=0.16)),
        "slope_up": _run_dir(repo, "slope_up", _run_summary(base=0.5, slope=0.45, active=0.28, pixels=16.0, score=0.14)),
        "slope_down": _run_dir(repo, "slope_down", _run_summary(base=0.5, slope=0.20, active=0.14, pixels=9.0, score=0.09)),
    }
    payload = s3w.build_report(
        repo_root=repo,
        run_dirs=runs,
        baseline_label="baseline",
        closure_softness_reference=0.6,
        min_primary_metric_abs_delta=1.0e-3,
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["nontrivial_effect_detected_hard_check_pass"] is True
    assert hard["directional_consistency_hard_check_pass"] is True
    dep = payload["deprecation"]
    assert dep["status"] == "deprecated_noncanonical"
    assert dep["superseded_by_schema_id"] == "v21_section3a_parameter_effect_witness_dt_v1"
    assert dep["canonical_gate"] is False


def test_build_report_fails_when_no_effect_detected(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    baseline = _run_summary(base=0.5, slope=0.35, active=0.20, pixels=12.0, score=0.10)
    runs = {
        "baseline": _run_dir(repo, "baseline", baseline),
        "base_up": _run_dir(repo, "base_up", _run_summary(base=0.65, slope=0.35, active=0.20, pixels=12.0, score=0.10)),
        "base_down": _run_dir(repo, "base_down", _run_summary(base=0.4, slope=0.35, active=0.20, pixels=12.0, score=0.10)),
        "slope_up": _run_dir(repo, "slope_up", _run_summary(base=0.5, slope=0.45, active=0.20, pixels=12.0, score=0.10)),
    }
    payload = s3w.build_report(
        repo_root=repo,
        run_dirs=runs,
        baseline_label="baseline",
        closure_softness_reference=0.6,
        min_primary_metric_abs_delta=1.0e-3,
    )
    assert payload["hard_checks"]["nontrivial_effect_detected_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_any_run_not_cuda(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    runs = {
        "baseline": _run_dir(repo, "baseline", _run_summary(base=0.5, slope=0.35, active=0.20, pixels=12.0, score=0.10)),
        "base_up": _run_dir(
            repo,
            "base_up",
            _run_summary(base=0.65, slope=0.35, active=0.10, pixels=8.0, score=0.08, device="cpu"),
        ),
        "slope_up": _run_dir(repo, "slope_up", _run_summary(base=0.5, slope=0.45, active=0.28, pixels=16.0, score=0.14)),
    }
    payload = s3w.build_report(
        repo_root=repo,
        run_dirs=runs,
        baseline_label="baseline",
        closure_softness_reference=0.6,
        min_primary_metric_abs_delta=1.0e-3,
    )
    assert payload["hard_checks"]["all_runs_cuda_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
