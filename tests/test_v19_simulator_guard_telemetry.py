from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-v19-cuda.py"
TELEMETRY_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)


def _run_v19_smoke() -> tuple[list[dict[str, object]], dict[str, object]]:
    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_TELEMETRY_BASE_DIR"] = str((ROOT / "outputs" / "v19-section1-telemetry-smoke").resolve())
    proc = subprocess.run(
        [
            sys.executable,
            str(SIM_PATH),
            "--headless",
            "--no-vispy",
            "--headless-steps",
            "3",
            "--nx",
            "64",
            "--ny",
            "64",
            "--snapshot-interval",
            "100",
            "--storage-mode",
            "memory",
            "--seed",
            "1",
        ],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout
    match = TELEMETRY_RE.search(proc.stdout)
    assert match is not None, proc.stdout
    telemetry_path = Path(match.group("path").strip())
    if not telemetry_path.is_absolute():
        telemetry_path = (ROOT / telemetry_path).resolve()
    rows = [
        json.loads(line)
        for line in telemetry_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    run_summary = {}
    for row in rows:
        if isinstance(row, dict) and row.get("stage") == "run_summary":
            run_summary = row
    assert isinstance(run_summary, dict) and run_summary
    return rows, run_summary


def test_v19_simulator_emits_native_guard_aggregates_and_fallback_witness() -> None:
    rows, run_summary = _run_v19_smoke()
    assert run_summary["guard_schema_version"] == "v19_guard_v1"
    assert run_summary["sim_device"] in {"cuda", "cpu"}
    assert run_summary["v_guard_active"] is True
    assert run_summary["v_guard_mode"] == "adaptive_radial_p95"
    assert run_summary["v_guard_aggregation_policy_id"] == "v19_v_guard_agg_v1_step_mean_and_step_p95"
    assert run_summary["v_guard_step_witness_stage"] == "post_v_guard"
    assert run_summary["v_guard_quantile_method"] == "nearest_rank_kthvalue"
    assert run_summary["v_guard_reference_stat"] == "p95(|v|)"
    assert run_summary["v_guard_stage"] == "post_phi_gradient_pre_J_transport"
    assert run_summary["v_guard_claim_gate_enabled"] is False
    assert isinstance(run_summary["v_guard_radius_mean"], (int, float))
    assert isinstance(run_summary["v_guard_radius_p95"], (int, float))
    assert isinstance(run_summary["v_guard_radius_floor"], (int, float))
    assert isinstance(run_summary["v_guard_floor_active_frac"], (int, float))
    assert isinstance(run_summary["v_guard_scale_mean"], (int, float))
    assert isinstance(run_summary["v_guard_scale_p95"], (int, float))
    assert isinstance(run_summary["v_guard_severity_mean"], (int, float))
    assert isinstance(run_summary["v_guard_severity_p95"], (int, float))
    assert float(run_summary["v_guard_radius_mean"]) > 0.0
    assert float(run_summary["v_guard_radius_p95"]) > 0.0
    assert float(run_summary["v_guard_radius_floor"]) > 0.0
    assert float(run_summary["v_guard_radius_p95"]) >= float(run_summary["v_guard_radius_floor"])
    assert 0.0 <= float(run_summary["v_guard_floor_active_frac"]) <= 1.0
    assert 0.0 < float(run_summary["v_guard_scale_mean"]) <= 1.0
    assert 0.0 < float(run_summary["v_guard_scale_p95"]) <= 1.0
    assert 0.0 <= float(run_summary["v_guard_severity_mean"]) < 1.0
    assert 0.0 <= float(run_summary["v_guard_severity_p95"]) < 1.0
    assert abs(float(run_summary["v_guard_severity_mean"]) - (1.0 - float(run_summary["v_guard_scale_mean"]))) < 1e-6
    assert abs(float(run_summary["v_guard_severity_p95"]) - (1.0 - float(run_summary["v_guard_scale_p95"]))) < 1e-6

    assert run_summary["J_guard_mode"] == "hard_radial"
    assert run_summary["J_guard_aggregation_policy_id"] == "v19_j_guard_agg_v1_step_mean_and_step_p95"
    assert run_summary["J_guard_step_witness_stage"] == "post_J_guard"
    assert isinstance(run_summary["J_guard_rational_p"], (int, float))
    assert isinstance(run_summary["J_guard_radius_eps"], (int, float))
    assert isinstance(run_summary["J_guard_scale_mean"], (int, float))
    assert isinstance(run_summary["J_guard_scale_p95"], (int, float))
    assert isinstance(run_summary["J_guard_severity_mean"], (int, float))
    assert isinstance(run_summary["J_guard_severity_p95"], (int, float))
    assert 0.0 < float(run_summary["J_guard_scale_mean"]) <= 1.0
    assert 0.0 < float(run_summary["J_guard_scale_p95"]) <= 1.0
    assert 0.0 <= float(run_summary["J_guard_severity_mean"]) < 1.0
    assert 0.0 <= float(run_summary["J_guard_severity_p95"]) < 1.0
    assert abs(float(run_summary["J_guard_severity_mean"]) - (1.0 - float(run_summary["J_guard_scale_mean"]))) < 1e-6
    assert abs(float(run_summary["J_guard_severity_p95"]) - (1.0 - float(run_summary["J_guard_scale_p95"]))) < 1e-6

    assert run_summary["metric_reg_policy_id"] == "v19_metric_reg_relative_spd_v1"
    assert run_summary["metric_reg_mode"] == "relative_spd"
    assert run_summary["metric_detg_ref_method"] == "nearest_rank_quantile_finite_fill0"
    assert run_summary["K_reg_policy_id"] == "v19_k_reg_relative_spd_v1"
    assert run_summary["K_reg_mode"] == "relative_spd"
    assert isinstance(run_summary["metric_reg_severity_mean"], (int, float))
    assert isinstance(run_summary["metric_reg_severity_p95"], (int, float))
    assert isinstance(run_summary["metric_reg_fallback_frac"], (int, float))
    assert isinstance(run_summary["metric_reg_severity_step_mean"], (int, float))
    assert isinstance(run_summary["metric_reg_severity_step_p95"], (int, float))
    assert isinstance(run_summary["metric_reg_fallback_frac_step_mean"], (int, float))
    assert isinstance(run_summary["K_reg_severity_mean"], (int, float))
    assert isinstance(run_summary["K_reg_severity_p95"], (int, float))
    assert isinstance(run_summary["K_reg_severity_step_mean"], (int, float))
    assert isinstance(run_summary["K_reg_severity_step_p95"], (int, float))
    assert isinstance(run_summary["eig_shift_rel_mean"], (int, float))
    assert isinstance(run_summary["eig_shift_rel_max"], (int, float))
    assert isinstance(run_summary["eig_shift_rel_step_mean"], (int, float))
    assert isinstance(run_summary["eig_shift_rel_step_max"], (int, float))
    assert 0.0 <= float(run_summary["metric_reg_severity_mean"]) <= 1.0
    assert 0.0 <= float(run_summary["metric_reg_severity_p95"]) <= 1.0
    assert 0.0 <= float(run_summary["metric_reg_fallback_frac"]) <= 1.0
    assert 0.0 <= float(run_summary["K_reg_severity_mean"]) <= 1.0
    assert 0.0 <= float(run_summary["K_reg_severity_p95"]) <= 1.0
    assert 0.0 <= float(run_summary["eig_shift_rel_mean"]) <= 1.0
    assert 0.0 <= float(run_summary["eig_shift_rel_max"]) <= 1.0
    assert isinstance(run_summary["K_reg_trace_abs_ref_mean"], (int, float))
    assert isinstance(run_summary["K_reg_trace_abs_max_p95"], (int, float))
    assert float(run_summary["K_reg_trace_abs_ref_mean"]) >= 0.0
    assert float(run_summary["K_reg_trace_abs_max_p95"]) >= 0.0
    assert isinstance(run_summary["homeostat_sat_severity_mean"], (int, float))
    assert isinstance(run_summary["homeostat_sat_severity_p95"], (int, float))
    assert isinstance(run_summary["domain_scale_cap_severity_mean"], (int, float))
    assert isinstance(run_summary["I_cap_severity_mean"], (int, float))
    assert isinstance(run_summary["I_birth_gate_pressure_mean"], (int, float))
    assert 0.0 <= float(run_summary["homeostat_sat_severity_mean"]) <= 1.0
    assert 0.0 <= float(run_summary["homeostat_sat_severity_p95"]) <= 1.0
    assert 0.0 <= float(run_summary["domain_scale_cap_severity_mean"]) <= 1.0
    assert 0.0 <= float(run_summary["I_cap_severity_mean"]) <= 1.0
    assert 0.0 <= float(run_summary["I_birth_gate_pressure_mean"]) <= 1.0
    assert run_summary["homeostat_sat_severity_policy_id"] == "v19_homeostat_sat_severity_v1_step_saturation_fraction"
    assert run_summary["domain_scale_cap_severity_policy_id"] == "v19_domain_scale_cap_severity_v1_step_cap_hit"
    assert run_summary["I_cap_severity_policy_id"] == "v19_identity_cap_severity_v1_scale_complement"
    assert run_summary["I_birth_gate_pressure_policy_id"] == "v19_identity_birth_gate_pressure_v1_mass_factor_complement"
    assert run_summary["metric_reg_step_witness_stage"] == "post_closure"
    assert run_summary["K_reg_step_witness_stage"] == "post_closure"
    assert run_summary["homeostat_sat_step_witness_stage"] == "post_closure"
    assert run_summary["domain_scale_cap_step_witness_stage"] == "post_closure"
    assert run_summary["identity_step_witness_stage"] == "post_closure"
    assert isinstance(run_summary["I_cap_fraction"], (int, float))
    assert isinstance(run_summary["I_birth_gate_fraction"], (int, float))
    assert run_summary["guard_schema_version"] == "v19_guard_v1"

    assert isinstance(run_summary["C_emergency_fallback_frac"], (int, float))
    assert isinstance(run_summary["C_emergency_fallback_severity_mean"], (int, float))
    assert run_summary["C_emergency_fallback_policy_id"] == "v19_c_emergency_fallback_v1_nonfinite_nan_to_num"
    assert run_summary["C_emergency_fallback_step_witness_stage"] == "post_closure"
    assert 0.0 <= float(run_summary["C_emergency_fallback_frac"]) <= 1.0
    assert 0.0 <= float(run_summary["C_emergency_fallback_severity_mean"]) <= 1.0
    assert bool(run_summary["fallback_triggered"]) == (
        (float(run_summary["C_emergency_fallback_frac"]) > 0.0)
        or (float(run_summary["metric_reg_fallback_frac"]) > 0.0)
    )
    assert run_summary["C_primary_upper_cap_mode"] == "nonneg_only_primary"
    assert isinstance(run_summary["C_primary_upper_clip_applied_frac"], (int, float))
    assert isinstance(run_summary["dt_adv_fallback_fraction"], (int, float))
    assert 0.0 <= float(run_summary["dt_adv_fallback_fraction"]) <= 1.0
    if float(run_summary["C_emergency_fallback_frac"]) == 0.0:
        assert float(run_summary["C_primary_upper_clip_applied_frac"]) == 0.0

    v_guard_rows = [row for row in rows if isinstance(row, dict) and row.get("stage") == "post_v_guard"]
    assert v_guard_rows, "expected per-step post_v_guard telemetry rows"
    j_guard_rows = [row for row in rows if isinstance(row, dict) and row.get("stage") == "post_J_guard"]
    assert j_guard_rows, "expected per-step post_J_guard telemetry rows"
    closure_rows = [row for row in rows if isinstance(row, dict) and row.get("stage") == "post_closure"]
    assert closure_rows, "expected per-step post_closure telemetry rows"
    last_closure = closure_rows[-1]
    assert isinstance(last_closure.get("homeostat_sat_severity_step"), (int, float))
    assert isinstance(last_closure.get("domain_scale_cap_severity_step"), (int, float))
    assert isinstance(last_closure.get("I_cap_severity_step"), (int, float))
    assert isinstance(last_closure.get("I_birth_gate_pressure_step"), (int, float))
    assert isinstance(last_closure.get("metric_reg_severity_mean_step"), (int, float))
    assert isinstance(last_closure.get("K_reg_severity_mean_step"), (int, float))
    metric_step_vals = [float(row.get("metric_reg_severity_mean_step", 0.0)) for row in closure_rows]
    metric_fb_step_vals = [float(row.get("metric_reg_fallback_frac_step", 0.0)) for row in closure_rows]
    k_step_vals = [float(row.get("K_reg_severity_mean_step", 0.0)) for row in closure_rows]
    homeostat_step_vals = [float(row.get("homeostat_sat_severity_step", 0.0)) for row in closure_rows]
    i_cap_step_vals = [float(row.get("I_cap_severity_step", 0.0)) for row in closure_rows]
    i_birth_pressure_vals = [float(row.get("I_birth_gate_pressure_step", 0.0)) for row in closure_rows]
    assert abs(float(run_summary["metric_reg_severity_step_mean"]) - (sum(metric_step_vals) / len(metric_step_vals))) < 1e-6
    assert abs(float(run_summary["metric_reg_fallback_frac_step_mean"]) - (sum(metric_fb_step_vals) / len(metric_fb_step_vals))) < 1e-6
    assert abs(float(run_summary["K_reg_severity_step_mean"]) - (sum(k_step_vals) / len(k_step_vals))) < 1e-6
    assert abs(float(run_summary["homeostat_sat_severity_mean"]) - (sum(homeostat_step_vals) / len(homeostat_step_vals))) < 1e-6
    assert abs(float(run_summary["I_cap_severity_mean"]) - (sum(i_cap_step_vals) / len(i_cap_step_vals))) < 1e-6
    assert abs(float(run_summary["I_birth_gate_pressure_mean"]) - (sum(i_birth_pressure_vals) / len(i_birth_pressure_vals))) < 1e-6
