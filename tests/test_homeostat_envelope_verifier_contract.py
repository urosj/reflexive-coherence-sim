from __future__ import annotations

import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERIFY_PATH = ROOT / "experiments" / "scripts" / "verify_readback_audit_packet.py"


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_telemetry(
    path: Path,
    *,
    homeostat_mode: str,
    homeostat_source: str,
    model_class: str,
    homeostat_params_resolved: dict[str, object],
    dt_policy: str = "fixed",
    dt_hash: str = "dt-hash",
    homeostat_config_hash: str = "hs-hash",
    homeostat_source_scope: str = "rc_only",
    homeostat_allow_post_intervention_source: bool = False,
    homeostat_uses_post_intervention_source: bool = False,
    homeostat_source_guard_policy_id: str = "homeostat_provenance_rc_only_v1",
    homeostat_saturation_invalid_threshold: float | None = 0.1,
    domain_cap_hit_invalid_threshold: float | None = 0.1,
    homeostat_saturation_step_policy_id: str | None = "clamp_delta_action_eps1e-12_v1",
    homeostat_validity_precedence_policy_id: str | None = "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10",
    low_bandwidth_policy_id: str | None = "domain_remap_interval_gate_v1",
    A_active_policy_id: str | None = "A0_postRK2_preRemap_thr0p5_nomorph",
    homeostat_threshold_manifest: dict[str, object] | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    manifest = homeostat_threshold_manifest
    if manifest is None:
        manifest = {
            "saturation_eps": 1e-12,
            "saturation_invalid_threshold": homeostat_saturation_invalid_threshold,
            "domain_cap_hit_invalid_threshold": domain_cap_hit_invalid_threshold,
            "validity_precedence_policy_id": homeostat_validity_precedence_policy_id,
        }
    semantics_manifest = {
        "homeostat_saturation_invalid_threshold": homeostat_saturation_invalid_threshold,
        "domain_cap_hit_invalid_threshold": domain_cap_hit_invalid_threshold,
        "homeostat_saturation_step_policy_id": homeostat_saturation_step_policy_id,
        "homeostat_validity_precedence_policy_id": homeostat_validity_precedence_policy_id,
        "low_bandwidth_policy_id": low_bandwidth_policy_id,
        "A_active_policy_id": A_active_policy_id,
        "homeostat_threshold_manifest": manifest,
    }
    rows = [
        {
            "record_type": "hook_stream_metadata",
            "homeostat_mode": homeostat_mode,
            "homeostat_source": homeostat_source,
            "model_class": model_class,
            "homeostat_params_resolved": homeostat_params_resolved,
            "homeostat_semantics_manifest": semantics_manifest,
            "homeostat_saturation_invalid_threshold": homeostat_saturation_invalid_threshold,
            "domain_cap_hit_invalid_threshold": domain_cap_hit_invalid_threshold,
            "homeostat_saturation_step_policy_id": homeostat_saturation_step_policy_id,
            "homeostat_validity_precedence_policy_id": homeostat_validity_precedence_policy_id,
            "homeostat_low_bandwidth_policy_id": low_bandwidth_policy_id,
            "low_bandwidth_policy_id": low_bandwidth_policy_id,
            "A_active_policy_id": A_active_policy_id,
            "homeostat_source_scope": homeostat_source_scope,
            "homeostat_allow_post_intervention_source": homeostat_allow_post_intervention_source,
            "homeostat_uses_post_intervention_source": homeostat_uses_post_intervention_source,
            "homeostat_source_guard_policy_id": homeostat_source_guard_policy_id,
        },
        {
            "stage": "run_summary",
            "homeostat_mode": homeostat_mode,
            "homeostat_source": homeostat_source,
            "model_class": model_class,
            "dt_policy": dt_policy,
            "dt_hash": dt_hash,
            "homeostat_config_hash": homeostat_config_hash,
            "homeostat_saturation_invalid_threshold": homeostat_saturation_invalid_threshold,
            "domain_cap_hit_invalid_threshold": domain_cap_hit_invalid_threshold,
            "homeostat_saturation_step_policy_id": homeostat_saturation_step_policy_id,
            "homeostat_validity_precedence_policy_id": homeostat_validity_precedence_policy_id,
            "low_bandwidth_policy_id": low_bandwidth_policy_id,
            "A_active_policy_id": A_active_policy_id,
            "homeostat_semantics_manifest": semantics_manifest,
            "homeostat_source_scope": homeostat_source_scope,
            "homeostat_allow_post_intervention_source": homeostat_allow_post_intervention_source,
            "homeostat_uses_post_intervention_source": homeostat_uses_post_intervention_source,
            "homeostat_source_guard_policy_id": homeostat_source_guard_policy_id,
        },
    ]
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


def _scores_with_artifacts(base: Path, rb: Path, rb2: Path) -> dict[str, object]:
    return {
        "frg_suite": "A",
        "frg_envelope_clean": False,
        "artifacts": {
            "baseline_telemetry": str(base),
            "rb_telemetry": str(rb),
            "rb2_telemetry": str(rb2),
        },
    }


def test_verify_homeostat_envelope_detects_mode_mismatch(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_homeostat_mode_mismatch")
    tmp = tmp_path / "mode_mismatch"
    base_t = tmp / "baseline.jsonl"
    rb_t = tmp / "rb.jsonl"
    rb2_t = tmp / "rb2.jsonl"
    params = {"homeostat_mode": "off", "homeostat_target": "A_active"}
    _write_telemetry(
        base_t,
        homeostat_mode="off",
        homeostat_source="none",
        model_class="rc_v16",
        homeostat_params_resolved=params,
    )
    _write_telemetry(
        rb_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved={"homeostat_mode": "domain", "homeostat_target": "A_active"},
    )
    _write_telemetry(
        rb2_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved={"homeostat_mode": "domain", "homeostat_target": "A_active"},
    )
    errs = mod._validate_homeostat_envelope_from_scores(
        _scores_with_artifacts(base_t, rb_t, rb2_t),
        mismatch_allowed=False,
    )
    assert any("homeostat_mode_mismatch" in err for err in errs)


def test_verify_homeostat_envelope_detects_dt_hash_mismatch(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_homeostat_dt_hash_mismatch")
    tmp = tmp_path / "dt_hash_mismatch"
    base_t = tmp / "baseline.jsonl"
    rb_t = tmp / "rb.jsonl"
    rb2_t = tmp / "rb2.jsonl"
    params = {"homeostat_mode": "domain", "homeostat_target": "A_active"}
    _write_telemetry(
        base_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved=params,
        dt_hash="hash-a",
        homeostat_config_hash="cfg-a",
    )
    _write_telemetry(
        rb_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved=params,
        dt_hash="hash-b",
        homeostat_config_hash="cfg-a",
    )
    _write_telemetry(
        rb2_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved=params,
        dt_hash="hash-a",
        homeostat_config_hash="cfg-a",
    )
    errs = mod._validate_homeostat_envelope_from_scores(
        _scores_with_artifacts(base_t, rb_t, rb2_t),
        mismatch_allowed=False,
    )
    assert any("dt_hash_mismatch" in err for err in errs)


def test_verify_homeostat_envelope_rejects_post_intervention_source_drift(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_homeostat_provenance_guard")
    tmp = tmp_path / "provenance_drift"
    base_t = tmp / "baseline.jsonl"
    rb_t = tmp / "rb.jsonl"
    rb2_t = tmp / "rb2.jsonl"
    params = {"homeostat_mode": "domain", "homeostat_target": "A_active"}
    _write_telemetry(
        base_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved=params,
    )
    _write_telemetry(
        rb_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved=params,
        homeostat_uses_post_intervention_source=True,
        homeostat_allow_post_intervention_source=False,
    )
    _write_telemetry(
        rb2_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved=params,
    )
    errs = mod._validate_homeostat_envelope_from_scores(
        _scores_with_artifacts(base_t, rb_t, rb2_t),
        mismatch_allowed=False,
    )
    assert any("homeostat_provenance_violation" in err for err in errs)


def test_verify_homeostat_envelope_detects_missing_semantics_keys(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_homeostat_missing_semantics")
    tmp = tmp_path / "missing_semantics"
    base_t = tmp / "baseline.jsonl"
    rb_t = tmp / "rb.jsonl"
    rb2_t = tmp / "rb2.jsonl"
    params = {
        "homeostat_mode": "domain",
        "homeostat_target": "A_active",
        "homeostat_saturation_invalid_threshold": 0.1,
        "homeostat_saturation_step_policy_id": "clamp_delta_action_eps1e-12_v1",
        "homeostat_validity_precedence_policy_id": "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10",
        "homeostat_threshold_manifest": {
            "saturation_eps": 1e-12,
            "saturation_invalid_threshold": 0.1,
            "domain_cap_hit_invalid_threshold": 0.1,
            "validity_precedence_policy_id": "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10",
        },
        "A_active_policy_id": "A0_postRK2_preRemap_thr0p5_nomorph",
        "low_bandwidth_policy_id": "domain_remap_interval_gate_v1",
    }
    _write_telemetry(
        base_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved=params,
    )
    _write_telemetry(
        rb_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved={k: v for k, v in params.items() if k != "low_bandwidth_policy_id"},
        low_bandwidth_policy_id=None,
    )
    _write_telemetry(
        rb2_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved=params,
    )
    errs = mod._validate_homeostat_envelope_from_scores(
        _scores_with_artifacts(base_t, rb_t, rb2_t),
        mismatch_allowed=False,
    )
    assert any("homeostat_semantics_missing:rb:low_bandwidth_policy_id" in err for err in errs)


def test_verify_run_dir_rejects_false_clean_attribution_on_homeostat_drift(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_homeostat_false_clean")
    run_dir = tmp_path / "packet" / "simulation-v18-cuda" / "seed-1"
    figures = run_dir / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    report_lines = ["# Report", ""]
    report_lines.extend(mod.REQUIRED_REPORT_SECTIONS)
    (run_dir / "report.md").write_text("\n".join(report_lines), encoding="utf-8")
    for fig in mod.REQUIRED_FIGURE_EXACT:
        (figures / fig).write_text("x", encoding="utf-8")
    for pattern in mod.REQUIRED_FIGURE_GLOBS:
        (figures / pattern.replace("*", "1")).write_text("x", encoding="utf-8")

    base_t = run_dir / "baseline.jsonl"
    rb_t = run_dir / "rb.jsonl"
    rb2_t = run_dir / "rb2.jsonl"
    _write_telemetry(
        base_t,
        homeostat_mode="off",
        homeostat_source="none",
        model_class="rc_v16",
        homeostat_params_resolved={"homeostat_mode": "off"},
    )
    _write_telemetry(
        rb_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved={"homeostat_mode": "domain"},
    )
    _write_telemetry(
        rb2_t,
        homeostat_mode="domain",
        homeostat_source="domain_remap_policy",
        model_class="homeostat_domain_v1",
        homeostat_params_resolved={"homeostat_mode": "domain"},
    )

    scores = {
        "frg_suite": "A",
        "frg_envelope_clean": True,
        "artifacts": {
            "baseline_telemetry": str(base_t),
            "rb_telemetry": str(rb_t),
            "rb2_telemetry": str(rb2_t),
        },
    }
    (run_dir / "scores.json").write_text(json.dumps(scores), encoding="utf-8")

    result = mod._check_run_dir(
        run_dir,
        rotation_mode_mismatch_allowed=False,
        homeostat_mode_mismatch_allowed=False,
    )
    assert result["ok"] is False
    assert any("strict homeostat envelope checks failed" in err for err in result["score_errors"])
