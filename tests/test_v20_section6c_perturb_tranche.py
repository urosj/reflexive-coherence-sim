from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section6c_perturb_tranche as s6c  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_source_telemetry(path: Path) -> Path:
    rows = []
    for step in range(0, 801, 100):
        rows.append({"stage": "post_core_pre_closure", "step": step, "C_mass": 100.0 + step * 0.01})
        rows.append({"stage": "post_g_postblend", "step": step, "detg_mean": 5000.0 + step * 0.1})
        rows.append({"stage": "post_K_raw", "step": step, "rb_vs_grad": 0.01 + step * 1e-6})
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    return path


def _write_source_telemetry_with_p2r(path: Path, *, crossover_step: int) -> Path:
    rows = []
    for step in range(0, 2001, 100):
        if step < int(crossover_step):
            p2r = 0.9
        else:
            p2r = 1.1
        rows.append({"stage": "post_core_pre_closure", "step": step, "C_mass": 100.0 + step * 0.01, "p2r_C": p2r})
        rows.append({"stage": "post_g_postblend", "step": step, "detg_mean": 5000.0 + step * 0.1})
        rows.append({"stage": "post_K_raw", "step": step, "rb_vs_grad": 0.01 + step * 1e-6})
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    return path


def _write_source_fields(path: Path, *, max_step: int = 800) -> Path:
    steps = np.arange(0, int(max_step) + 1, 100, dtype=np.int64)
    c_field = np.stack([np.full((8, 8), fill_value=0.2 + 0.01 * i, dtype=np.float32) for i in range(len(steps))], axis=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, post_core_pre_closure__C_field=c_field, post_core_pre_closure__C_field__steps=steps)
    return path


def _threshold_bundle() -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_values_hash_sha256": "sha256:test",
        "threshold_families": {},
    }


def _threshold_bundle_with_boundary_calibrated() -> dict:
    payload = _threshold_bundle()
    payload["threshold_families"] = {
        "boundary_sensitivity": {
            "family_policy_id": "v20_boundary_sensitivity_thresholds_v1",
            "calibration_status": "calibrated",
            "metric_id": "return_distance_l1",
            "rb_contrast_abs_threshold": 0.0001,
            "min_samples_per_lane_per_epsilon": 1,
        }
    }
    return payload


def _anchors_payload(*, rb_on_tel: Path, rb_on_fields: Path, rb_off_tel: Path, rb_off_fields: Path) -> dict:
    return {
        "schema_id": "anchors_v1",
        "anchors": [
            {
                "anchor_id": "cell-1::gic_1::seed1::t800",
                "landscape_id": "cell-1",
                "gic_id": "gic_1",
                "cluster_index": 1,
                "n_runs_in_gic": 19,
                "t_star_step": 800,
                "anchor_state_hash_sha256": "sha256:anchor",
                "source_run_paths": {
                    "RB_on": {"telemetry_jsonl": str(rb_on_tel), "fields_npz": str(rb_on_fields)},
                    "RB_off": {"telemetry_jsonl": str(rb_off_tel), "fields_npz": str(rb_off_fields)},
                },
            }
        ],
    }


def _replay_payload() -> dict:
    return {
        "schema_id": "replay_runner_evidence_v1",
        "replay_state_binding_evidence_present": True,
        "forward_replay_determinism_evidence_present": False,
        "evidence_scope": "state_binding_only",
    }


def test_resolve_t_star_nonterminal_policy() -> None:
    resolved, meta = s6c._resolve_t_star_nonterminal(  # noqa: SLF001
        step_values=[0, 100, 200, 300, 400, 500, 600, 700, 800],
        source_t_star_step=800,
        forward_horizon_steps=80,
        override_target_step=700,
        t_star_policy_id=s6c.T_STAR_POLICY_FIXED_ID,  # noqa: SLF001
    )
    assert resolved == 700
    assert meta["forward_steps_available"] == 100
    assert meta["resolved_t_star_step"] == 700


def test_run_simulation_uses_forward_horizon_for_headless_steps(monkeypatch, tmp_path: Path) -> None:
    fake_root = tmp_path / "repo"
    sim_script = fake_root / "simulations" / "active" / "simulation-v19-cuda.py"
    sim_script.parent.mkdir(parents=True, exist_ok=True)
    sim_script.write_text("#!/usr/bin/env python3\n", encoding="utf-8")
    py_bin = fake_root / "venv" / "bin" / "python"
    py_bin.parent.mkdir(parents=True, exist_ok=True)
    py_bin.write_text("#!/usr/bin/env python3\n", encoding="utf-8")

    captured: dict[str, object] = {}

    class _Proc:
        returncode = 0

    def _fake_subprocess_run(cmd, cwd, env, stdout, stderr, text, check):  # noqa: ANN001
        captured["cmd"] = list(cmd)
        return _Proc()

    monkeypatch.setattr(s6c, "ROOT", fake_root)
    monkeypatch.setattr(s6c.subprocess, "run", _fake_subprocess_run)

    spec = s6c.RunSpec(
        run_id="run",
        lane="RB_on",
        epsilon_label="eps_mid",
        epsilon_value=5e-4,
        variant_seed=11,
        cuda_device="0",
        init_field_path=tmp_path / "init_field_perturbed.npz",
        hooks_base_dir=tmp_path / "hooks",
        run_dir=tmp_path / "run",
        source_fields_npz=tmp_path / "source_fields.npz",
        source_telemetry_jsonl=tmp_path / "source_telemetry.jsonl",
        t_star_step_requested=500,
        t_star_step_resolved=500,
        c_field_shape=(8, 8),
        c_field_std=0.1,
        forward_horizon_steps=120,
        delta_type="delta_random",
        init_perturb_policy_id="v20_delta_random_gaussian_sigmaeps_v1",
        delta_proxy_alignment_basis=None,
        proxy_vector_norm=None,
        proxy_vector_hash_sha256=None,
        proxy_alignment_score=None,
        proxy_alignment_note=None,
        sim_script=sim_script,
    )

    code, _ = s6c._run_simulation(spec)  # noqa: SLF001
    assert code == 0
    cmd = captured["cmd"]
    assert isinstance(cmd, list)
    i = cmd.index("--headless-steps")
    assert cmd[i + 1] == "120"


def test_parse_args_accepts_sim_script_override(monkeypatch, tmp_path: Path) -> None:
    argv = [
        "v20_section6c_perturb_tranche.py",
        "run-tranche",
        "--threshold-bundle",
        str(tmp_path / "thresholds.json"),
        "--anchors",
        str(tmp_path / "anchors.json"),
        "--replay-evidence",
        str(tmp_path / "replay.json"),
        "--landscape-id",
        "cell-1",
        "--gic-id",
        "gic_1",
        "--out-dir",
        str(tmp_path / "out"),
        "--sim-script",
        "simulations/active/simulation-v21-cuda.py",
    ]
    monkeypatch.setattr(sys, "argv", argv)
    args = s6c._parse_args()  # noqa: SLF001
    assert str(args.sim_script) == "simulations/active/simulation-v21-cuda.py"


def test_t_cross_p2r_equal10_and_window_policy_tstar(monkeypatch, tmp_path: Path) -> None:
    rb_on_tel = _write_source_telemetry_with_p2r(tmp_path / "source" / "rb_on" / "telemetry.jsonl", crossover_step=600)
    rb_off_tel = _write_source_telemetry_with_p2r(tmp_path / "source" / "rb_off" / "telemetry.jsonl", crossover_step=1000)
    rb_on_fields = _write_source_fields(tmp_path / "source" / "rb_on" / "fields.npz", max_step=2000)
    rb_off_fields = _write_source_fields(tmp_path / "source" / "rb_off" / "fields.npz", max_step=2000)

    assert s6c._t_cross_p2r_from_telemetry_equal10(rb_on_tel) == 600  # noqa: SLF001
    assert s6c._t_cross_p2r_from_telemetry_equal10(rb_off_tel) == 1000  # noqa: SLF001

    threshold_payload = _threshold_bundle()
    anchors_payload = _anchors_payload(
        rb_on_tel=rb_on_tel,
        rb_on_fields=rb_on_fields,
        rb_off_tel=rb_off_tel,
        rb_off_fields=rb_off_fields,
    )
    anchors_payload["anchors"][0]["t_star_step"] = 2000
    replay_payload = _replay_payload()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    anchors_path = _write_json(tmp_path / "anchors.json", anchors_payload)
    replay_path = _write_json(tmp_path / "replay.json", replay_payload)

    def _fake_run(spec: s6c.RunSpec) -> tuple[int, str]:
        spec.hooks_base_dir.mkdir(parents=True, exist_ok=True)
        telemetry = spec.hooks_base_dir / f"{spec.run_id}.jsonl"
        fields = spec.hooks_base_dir / f"{spec.run_id}.fields.npz"
        with telemetry.open("w", encoding="utf-8") as handle:
            handle.write(json.dumps({"stage": "post_core_pre_closure", "step": 80, "C_mass": 101.0}) + "\n")
            handle.write(json.dumps({"stage": "post_g_postblend", "step": 80, "detg_mean": 5010.0}) + "\n")
            handle.write(json.dumps({"stage": "post_K_raw", "step": 80, "rb_vs_grad": 0.0108}) + "\n")
            handle.write(json.dumps({"stage": "run_summary", "step": 80, "sim_device": "cuda"}) + "\n")
        np.savez(
            fields,
            post_core_pre_closure__C_field=np.zeros((2, 8, 8), dtype=np.float32),
            post_core_pre_closure__C_field__steps=np.array([0, 80], dtype=np.int64),
        )
        run_log = spec.run_dir / "run.log"
        run_log.parent.mkdir(parents=True, exist_ok=True)
        run_log.write_text("ok\n", encoding="utf-8")
        return 0, str(run_log)

    monkeypatch.setattr(s6c, "_run_simulation", _fake_run)

    out_dir = tmp_path / "out"
    results, _, _, _, summary = s6c.build_s40_tranche_artifacts(
        delta_type="delta_random",
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        anchors_payload=anchors_payload,
        anchors_path=anchors_path,
        replay_payload=replay_payload,
        replay_path=replay_path,
        landscape_id="cell-1",
        gic_id="gic_1",
        high_support_min=10,
        epsilon_labels=["eps_mid"],
        variant_seeds=[11],
        cuda_devices=["0"],
        target_override_t_star_step=700,
        forward_horizon_steps=80,
        out_dir=out_dir,
        t_star_policy_id=s6c.T_STAR_POLICY_WINDOW_INFORMED_ID,
    )

    assert results["t_star_policy_id"] == s6c.T_STAR_POLICY_WINDOW_INFORMED_ID
    assert results["t_star_selection_meta"]["requested_t_star_step"] == 1000
    assert results["t_star_selection_meta"]["requested_t_star_source"] == "max_lane_t_cross_p2r"
    assert all(int(item["t_star_step_requested"]) == 1000 for item in results["records"])
    assert all(int(item["t_star_step_resolved"]) == 1000 for item in results["records"])
    assert summary["t_star_policy_id"] == s6c.T_STAR_POLICY_WINDOW_INFORMED_ID


def test_build_s40_artifacts_single_delta_is_non_computable(monkeypatch, tmp_path: Path) -> None:
    rb_on_tel = _write_source_telemetry(tmp_path / "source" / "rb_on" / "telemetry.jsonl")
    rb_off_tel = _write_source_telemetry(tmp_path / "source" / "rb_off" / "telemetry.jsonl")
    rb_on_fields = _write_source_fields(tmp_path / "source" / "rb_on" / "fields.npz")
    rb_off_fields = _write_source_fields(tmp_path / "source" / "rb_off" / "fields.npz")

    threshold_payload = _threshold_bundle()
    anchors_payload = _anchors_payload(
        rb_on_tel=rb_on_tel,
        rb_on_fields=rb_on_fields,
        rb_off_tel=rb_off_tel,
        rb_off_fields=rb_off_fields,
    )
    replay_payload = _replay_payload()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    anchors_path = _write_json(tmp_path / "anchors.json", anchors_payload)
    replay_path = _write_json(tmp_path / "replay.json", replay_payload)

    def _fake_run(spec: s6c.RunSpec) -> tuple[int, str]:
        spec.hooks_base_dir.mkdir(parents=True, exist_ok=True)
        telemetry = spec.hooks_base_dir / f"{spec.run_id}.jsonl"
        fields = spec.hooks_base_dir / f"{spec.run_id}.fields.npz"
        with telemetry.open("w", encoding="utf-8") as handle:
            handle.write(json.dumps({"stage": "post_core_pre_closure", "step": 80, "C_mass": 101.0}) + "\n")
            handle.write(json.dumps({"stage": "post_g_postblend", "step": 80, "detg_mean": 5010.0}) + "\n")
            handle.write(json.dumps({"stage": "post_K_raw", "step": 80, "rb_vs_grad": 0.0108}) + "\n")
            handle.write(json.dumps({"stage": "run_summary", "step": 80, "sim_device": "cuda"}) + "\n")
        np.savez(fields, post_core_pre_closure__C_field=np.zeros((2, 8, 8), dtype=np.float32), post_core_pre_closure__C_field__steps=np.array([0, 80], dtype=np.int64))
        run_log = spec.run_dir / "run.log"
        run_log.parent.mkdir(parents=True, exist_ok=True)
        run_log.write_text("ok\n", encoding="utf-8")
        return 0, str(run_log)

    monkeypatch.setattr(s6c, "_run_simulation", _fake_run)

    out_dir = tmp_path / "out"
    results, ret, switch, directionality, summary = s6c.build_s40_tranche_artifacts(
        delta_type="delta_random",
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        anchors_payload=anchors_payload,
        anchors_path=anchors_path,
        replay_payload=replay_payload,
        replay_path=replay_path,
        landscape_id="cell-1",
        gic_id="gic_1",
        high_support_min=10,
        epsilon_labels=["eps_mid"],
        variant_seeds=[11],
        cuda_devices=["0"],
        target_override_t_star_step=700,
        forward_horizon_steps=80,
        out_dir=out_dir,
    )

    assert results["run_count"] == 2
    assert all(int(item["t_star_step_resolved"]) == 700 for item in results["records"])
    assert all(item["delta_type"] == "delta_random" for item in results["records"])
    assert all(item["delta_proxy_alignment_basis"] is None for item in results["records"])
    assert results["section11_checks"]["nonterminal_tstar_hard_check_pass"] is True
    assert results["section11_checks"]["cuda_device_integrity_hard_check_pass"] is True

    assert ret["directionality_computable"] is False
    assert all(item["return_verdict"] == "insufficient" for item in ret["records"])

    assert switch["switch_hysteresis_H"] == 3
    assert all(item["switch_event_count"] == 0 for item in switch["records"])

    assert directionality["directionality_computable"] is False
    assert directionality["delta_types_present"] == ["delta_random"]
    assert "delta_proxy_aligned" in directionality["missing_delta_types"]
    assert directionality["verdict"] == "insufficient"

    assert summary["artifact_status"]["directionality_computable"] is False
    assert summary["section11_checks"]["nonterminal_tstar_hard_check_pass"] is True


def test_build_s40_artifacts_proxy_aligned_emits_integrity_payload(monkeypatch, tmp_path: Path) -> None:
    rb_on_tel = _write_source_telemetry(tmp_path / "source" / "rb_on" / "telemetry.jsonl")
    rb_off_tel = _write_source_telemetry(tmp_path / "source" / "rb_off" / "telemetry.jsonl")
    rb_on_fields = _write_source_fields(tmp_path / "source" / "rb_on" / "fields.npz")
    rb_off_fields = _write_source_fields(tmp_path / "source" / "rb_off" / "fields.npz")

    threshold_payload = _threshold_bundle()
    anchors_payload = _anchors_payload(
        rb_on_tel=rb_on_tel,
        rb_on_fields=rb_on_fields,
        rb_off_tel=rb_off_tel,
        rb_off_fields=rb_off_fields,
    )
    replay_payload = _replay_payload()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    anchors_path = _write_json(tmp_path / "anchors.json", anchors_payload)
    replay_path = _write_json(tmp_path / "replay.json", replay_payload)

    def _fake_run(spec: s6c.RunSpec) -> tuple[int, str]:
        spec.hooks_base_dir.mkdir(parents=True, exist_ok=True)
        telemetry = spec.hooks_base_dir / f"{spec.run_id}.jsonl"
        fields = spec.hooks_base_dir / f"{spec.run_id}.fields.npz"
        with telemetry.open("w", encoding="utf-8") as handle:
            handle.write(json.dumps({"stage": "post_core_pre_closure", "step": 80, "C_mass": 101.0}) + "\n")
            handle.write(json.dumps({"stage": "post_g_postblend", "step": 80, "detg_mean": 5010.0}) + "\n")
            handle.write(json.dumps({"stage": "post_K_raw", "step": 80, "rb_vs_grad": 0.0108}) + "\n")
            handle.write(json.dumps({"stage": "run_summary", "step": 80, "sim_device": "cuda"}) + "\n")
        np.savez(fields, post_core_pre_closure__C_field=np.zeros((2, 8, 8), dtype=np.float32), post_core_pre_closure__C_field__steps=np.array([0, 80], dtype=np.int64))
        run_log = spec.run_dir / "run.log"
        run_log.parent.mkdir(parents=True, exist_ok=True)
        run_log.write_text("ok\n", encoding="utf-8")
        return 0, str(run_log)

    monkeypatch.setattr(s6c, "_run_simulation", _fake_run)

    out_dir = tmp_path / "out"
    results, _, _, directionality, summary = s6c.build_s40_tranche_artifacts(
        delta_type="delta_proxy_aligned",
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        anchors_payload=anchors_payload,
        anchors_path=anchors_path,
        replay_payload=replay_payload,
        replay_path=replay_path,
        landscape_id="cell-1",
        gic_id="gic_1",
        high_support_min=10,
        epsilon_labels=["eps_mid"],
        variant_seeds=[11],
        cuda_devices=["0"],
        target_override_t_star_step=700,
        forward_horizon_steps=80,
        out_dir=out_dir,
    )

    assert results["delta_types_present"] == ["delta_proxy_aligned"]
    assert all(item["delta_type"] == "delta_proxy_aligned" for item in results["records"])
    assert all(str(item["delta_proxy_alignment_basis"]).startswith("unit(centered_C0)") for item in results["records"])
    assert all(float(item["proxy_vector_norm"]) > 0.0 for item in results["records"])
    assert all(str(item["proxy_vector_hash_sha256"]).startswith("sha256:") for item in results["records"])
    assert all(float(item["proxy_alignment_score"]) == 1.0 for item in results["records"])
    assert all("not gradient-aligned" in str(item["proxy_alignment_note"]) for item in results["records"])

    assert directionality["delta_types_present"] == ["delta_proxy_aligned"]
    assert directionality["missing_delta_types"] == ["delta_random"]
    assert directionality["directionality_computable"] is False
    assert "missing_delta_type:delta_random" in directionality["section12_watchlist"]
    assert "missing_delta_type:delta_random" in summary["track_b_blockers_remaining"]


def test_build_standard_tranche_artifacts_emits_divergence_sensitivity(monkeypatch, tmp_path: Path) -> None:
    rb_on_tel = _write_source_telemetry(tmp_path / "source" / "rb_on" / "telemetry.jsonl")
    rb_off_tel = _write_source_telemetry(tmp_path / "source" / "rb_off" / "telemetry.jsonl")
    rb_on_fields = _write_source_fields(tmp_path / "source" / "rb_on" / "fields.npz")
    rb_off_fields = _write_source_fields(tmp_path / "source" / "rb_off" / "fields.npz")

    threshold_payload = _threshold_bundle_with_boundary_calibrated()
    anchors_payload = _anchors_payload(
        rb_on_tel=rb_on_tel,
        rb_on_fields=rb_on_fields,
        rb_off_tel=rb_off_tel,
        rb_off_fields=rb_off_fields,
    )
    replay_payload = _replay_payload()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    anchors_path = _write_json(tmp_path / "anchors.json", anchors_payload)
    replay_path = _write_json(tmp_path / "replay.json", replay_payload)

    def _fake_run(spec: s6c.RunSpec) -> tuple[int, str]:
        spec.hooks_base_dir.mkdir(parents=True, exist_ok=True)
        telemetry = spec.hooks_base_dir / f"{spec.run_id}.jsonl"
        fields = spec.hooks_base_dir / f"{spec.run_id}.fields.npz"
        base_c = 101.0
        base_g = 5010.0
        if spec.delta_type == "delta_proxy_aligned":
            base_c += 0.8
            base_g += 4.0
        if spec.lane == "RB_on":
            base_c -= 0.2
            base_g -= 2.0
        with telemetry.open("w", encoding="utf-8") as handle:
            handle.write(json.dumps({"stage": "post_core_pre_closure", "step": 80, "C_mass": base_c}) + "\n")
            handle.write(json.dumps({"stage": "post_g_postblend", "step": 80, "detg_mean": base_g}) + "\n")
            handle.write(json.dumps({"stage": "post_K_raw", "step": 80, "rb_vs_grad": 0.0108}) + "\n")
            handle.write(json.dumps({"stage": "run_summary", "step": 80, "sim_device": "cuda"}) + "\n")
        np.savez(
            fields,
            post_core_pre_closure__C_field=np.zeros((2, 8, 8), dtype=np.float32),
            post_core_pre_closure__C_field__steps=np.array([0, 80], dtype=np.int64),
        )
        run_log = spec.run_dir / "run.log"
        run_log.parent.mkdir(parents=True, exist_ok=True)
        run_log.write_text("ok\n", encoding="utf-8")
        return 0, str(run_log)

    monkeypatch.setattr(s6c, "_run_simulation", _fake_run)

    out_dir = tmp_path / "out"
    results, ret, switch, directionality, divergence, summary = s6c.build_standard_tranche_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        anchors_payload=anchors_payload,
        anchors_path=anchors_path,
        replay_payload=replay_payload,
        replay_path=replay_path,
        landscape_id="cell-1",
        gic_id="gic_1",
        high_support_min=10,
        epsilon_labels=["eps_mid"],
        variant_seeds=[11],
        cuda_devices=["0"],
        target_override_t_star_step=700,
        forward_horizon_steps=80,
        out_dir=out_dir,
    )

    assert results["run_count"] == 4
    assert set(results["delta_types_present"]) == {"delta_random", "delta_proxy_aligned"}
    assert ret["directionality_computable"] is True
    assert switch["record_count"] == 4
    assert directionality["directionality_computable"] is True
    assert directionality["verdict"] == "computed"
    assert directionality["replay_evidence_scope"] == "state_binding_only"
    assert directionality["replay_state_binding_evidence_present"] is True
    assert directionality["forward_replay_determinism_evidence_present"] is False
    assert divergence["schema_id"] == "divergence_sensitivity_report_v1"
    assert divergence["record_count"] == 2
    assert divergence["computed_row_count"] == 2
    assert all(item["boundary_sensitive_status"] == "computed" for item in divergence["records"])
    assert summary["artifact_status"]["divergence_sensitivity_status"] == "computed"
    assert summary["section11_checks"]["epsilon_coverage_hard_check_pass"] is True
    assert summary["section11_checks"]["lane_coverage_hard_check_pass"] is True
    assert summary["section11_checks"]["delta_epsilon_lane_cell_coverage_hard_check_pass"] is True
    assert summary["section11_checks"]["expected_run_count_hard_check_pass"] is True
