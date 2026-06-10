from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_guardrails as guardrails  # noqa: E402


def _valid_last_stage_rows() -> dict[str, dict[str, object]]:
    run_summary = {
        "sim_family": "v21",
        "sim_version": "v21",
        "sim_script": "simulations/active/simulation-v21-cuda.py",
        "sim_script_name": "simulation-v21-cuda.py",
        "sim_script_hash": "abc123",
        "rb_term_metric_update_norm_tail200_mean": 1.0e-6,
        "rb_term_metric_update_norm_early200_mean": 1.4e-6,
        "rb_injection_norm_tail200_mean": 1.1e-6,
        "sim_device": "cuda",
        "guard_schema_version": "v19_guard_v1",
        "metric_reg_mode": "relative_spd",
        "K_reg_mode": "relative_trace",
        "spark_semantics": "proxy_instability",
        "split_semantics": "none",
        "spark_proxy_direct_force_scale": 0.05,
        "spark_proxy_direct_force_l1_mean": 2.0e-3,
        "spark_proxy_direct_force_l1_p95": 3.0e-3,
        "spark_proxy_direct_force_abs_max_mean": 7.0e-3,
        "spark_proxy_direct_force_abs_max_p95": 1.0e-2,
        "spark_proxy_direct_force_step_witness_stage": "post_core_pre_closure",
        "spark_threshold_policy_id": "v21_spark_threshold_affine_formula_v1",
        "spark_threshold_policy_hash": "sha256dummy",
        "spark_threshold_policy_hash_canonicalization": "json_sorted_keys_no_whitespace_utf8_sha256",
        "spark_threshold_formula": "spark_threshold = spark_threshold_base - spark_threshold_closure_slope * closure_softness_local",
        "spark_threshold_base": 0.5,
        "spark_threshold_closure_slope": 0.35,
    }
    return {
        "post_core_pre_closure": {"stage": "post_core_pre_closure", "step": 1, "C_mass": 100.0},
        "post_g_postblend": {"stage": "post_g_postblend", "step": 1, "detg_mean": 5000.0},
        "post_K_raw": {"stage": "post_K_raw", "step": 1, "rb_vs_grad": 0.01},
        "run_summary": run_summary,
    }


def test_v21_sim_identity_boundary_smoke_from_source() -> None:
    source = (ROOT / "simulations" / "active" / "simulation-v21-cuda.py").read_text(encoding="utf-8")
    guardrails.assert_v21_sim_source_identity_boundary(source)


def test_v21_explore_lane_boundary_smoke_detects_claim_surface_drift(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    policy = repo / "experiments" / "scripts" / "manifests" / "p18_thresholds_v1.json"
    policy.parent.mkdir(parents=True, exist_ok=True)
    policy.write_text('{"id":"p1"}\n', encoding="utf-8")

    before = guardrails.build_v19_claim_surface_snapshot(
        repo_root=repo,
        relative_globs=("experiments/scripts/manifests/p18_thresholds_v1.json",),
    )
    policy.write_text('{"id":"p2"}\n', encoding="utf-8")
    after = guardrails.build_v19_claim_surface_snapshot(
        repo_root=repo,
        relative_globs=("experiments/scripts/manifests/p18_thresholds_v1.json",),
    )

    try:
        guardrails.assert_v19_claim_surface_unchanged(before, after)
    except ValueError as exc:
        assert "drift detected" in str(exc).lower()
    else:
        raise AssertionError("Expected claim-surface drift guard to fail.")


def test_v21_contract_compat_smoke_requires_stage_surface() -> None:
    rows = _valid_last_stage_rows()
    guardrails.assert_required_stage_surfaces(rows)
    rows.pop("post_K_raw")
    try:
        guardrails.assert_required_stage_surfaces(rows)
    except ValueError as exc:
        assert "missing required stage surfaces" in str(exc).lower()
    else:
        raise AssertionError("Expected required-stage compatibility guard to fail.")


def test_v21_required_keys_compat_smoke_requires_keys_and_types() -> None:
    rows = _valid_last_stage_rows()
    run_summary = dict(rows["run_summary"])
    guardrails.assert_required_run_summary_keys_types(run_summary)

    run_summary_missing = dict(run_summary)
    run_summary_missing.pop("metric_reg_mode")
    try:
        guardrails.assert_required_run_summary_keys_types(run_summary_missing)
    except ValueError as exc:
        assert "missing required run_summary keys" in str(exc).lower()
    else:
        raise AssertionError("Expected required-key compatibility guard to fail.")

    run_summary_bad_type = dict(run_summary)
    run_summary_bad_type["rb_injection_norm_tail200_mean"] = "1.0e-6"
    try:
        guardrails.assert_required_run_summary_keys_types(run_summary_bad_type)
    except ValueError as exc:
        assert "type drift" in str(exc).lower()
    else:
        raise AssertionError("Expected required-key type compatibility guard to fail.")


def test_v21_schema_drift_smoke_projection_fail_closed() -> None:
    projection = guardrails.build_contract_projection(_valid_last_stage_rows())
    guardrails.assert_schema_drift_compatible(projection=projection)

    drifted = dict(projection)
    drifted["run_summary_types"] = dict(projection["run_summary_types"])
    drifted["run_summary_types"]["metric_reg_mode"] = "float"
    try:
        guardrails.assert_schema_drift_compatible(projection=drifted)
    except ValueError as exc:
        assert "schema drift on required run_summary key types" in str(exc).lower()
    else:
        raise AssertionError("Expected schema drift guard to fail.")


def test_v21_small_compatibility_smoke_suite() -> None:
    report_text = "Explore-only summary; simulator spark proxy only."
    result = guardrails.run_small_compatibility_smoke_suite(
        last_stage_rows=_valid_last_stage_rows(),
        report_text=report_text,
    )
    assert result["status"] == "ok"


def test_v21_hidden_forcing_guard_smoke() -> None:
    source = (ROOT / "simulations" / "active" / "simulation-v21-cuda.py").read_text(encoding="utf-8")
    guardrails.assert_hidden_forcing_provenance_in_source(source)


def test_v21_direct_force_numeric_witness_smoke() -> None:
    run_summary = _valid_last_stage_rows()["run_summary"]
    guardrails.assert_direct_force_ablation_numeric_witness(run_summary=run_summary)

    zero_scale = dict(run_summary)
    zero_scale["spark_proxy_direct_force_scale"] = 0.0
    zero_scale["spark_proxy_direct_force_l1_mean"] = 0.0
    zero_scale["spark_proxy_direct_force_l1_p95"] = 0.0
    zero_scale["spark_proxy_direct_force_abs_max_mean"] = 0.0
    zero_scale["spark_proxy_direct_force_abs_max_p95"] = 0.0
    guardrails.assert_direct_force_ablation_numeric_witness(run_summary=zero_scale)

    zero_scale_bad = dict(zero_scale)
    zero_scale_bad["spark_proxy_direct_force_l1_mean"] = 1.0e-4
    try:
        guardrails.assert_direct_force_ablation_numeric_witness(
            run_summary=zero_scale_bad,
            zero_scale_tolerance=1.0e-12,
        )
    except ValueError as exc:
        assert "ablation witness failed" in str(exc).lower()
    else:
        raise AssertionError("Expected direct-force numeric witness guard to fail for non-zero ablation witness.")


def test_v21_spark_semantics_lock_smoke() -> None:
    run_summary = _valid_last_stage_rows()["run_summary"]
    guardrails.assert_spark_semantics_lock(
        payload=run_summary,
        report_text="Simulator spark proxy field is reported without formal claims.",
    )
    try:
        guardrails.assert_spark_semantics_lock(
            payload=run_summary,
            report_text="Formal spark event observed in this packet.",
        )
    except ValueError as exc:
        assert "formal/event spark language blocked" in str(exc).lower()
    else:
        raise AssertionError("Expected spark semantics lock to fail on formal wording.")


def test_v21_summary_surface_semantics_lock_smoke() -> None:
    safe_payload = {
        "summary": "Simulator spark proxy only.",
        "details": {"notes": ["No level-c claims.", "Descriptive phenomenology only."]},
    }
    guardrails.assert_summary_payload_semantics_lock(safe_payload)

    bad_payload = {
        "summary": "Formal spark event observed.",
        "details": {"verdict": "basin-birth certified"},
    }
    try:
        guardrails.assert_summary_payload_semantics_lock(bad_payload)
    except ValueError as exc:
        assert "semantic lock failed" in str(exc).lower()
    else:
        raise AssertionError("Expected summary-surface semantic lock to fail on formal wording.")


def test_v21_split_claim_boundary_smoke() -> None:
    guardrails.assert_split_claim_boundary(
        report_text="No basin-birth claim; descriptive only.",
        certification_artifacts_present=True,
    )
    try:
        guardrails.assert_split_claim_boundary(
            report_text="We claim basin-birth occurred without certification.",
            certification_artifacts_present=False,
        )
    except ValueError as exc:
        assert "split-claim boundary violation" in str(exc).lower()
    else:
        raise AssertionError("Expected split-claim boundary guard to fail.")


def test_v21_direct_runner_path_guard_smoke() -> None:
    guardrails.assert_direct_runner_path_guard(
        ROOT / "experiments" / "scripts" / "v20_section6c_perturb_tranche.py"
    )


def test_v21_performance_baseline_smoke() -> None:
    guardrails.assert_performance_baseline(
        measured_seconds=1.04,
        baseline_seconds=1.0,
        max_regression_ratio=1.10,
    )
    try:
        guardrails.assert_performance_baseline(
            measured_seconds=1.25,
            baseline_seconds=1.0,
            max_regression_ratio=1.10,
        )
    except ValueError as exc:
        assert "performance baseline smoke failed" in str(exc).lower()
    else:
        raise AssertionError("Expected performance baseline smoke to fail.")
