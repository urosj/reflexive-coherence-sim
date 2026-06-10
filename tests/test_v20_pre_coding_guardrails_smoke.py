from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_guardrails as guardrails  # noqa: E402


def test_v20_explore_surface_guard_smoke_detects_hash_drift(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    policy = repo / "policies" / "policy.json"
    policy.parent.mkdir(parents=True, exist_ok=True)
    policy.write_text('{"id":"p1"}\n', encoding="utf-8")

    before = guardrails.build_claim_surface_snapshot(
        repo_root=repo,
        relative_globs=("policies/*.json",),
    )
    policy.write_text('{"id":"p2"}\n', encoding="utf-8")
    after = guardrails.build_claim_surface_snapshot(
        repo_root=repo,
        relative_globs=("policies/*.json",),
    )

    try:
        guardrails.assert_claim_surface_unchanged(before, after)
    except ValueError as exc:
        assert "drift detected" in str(exc).lower()
    else:
        raise AssertionError("Expected claim-surface drift guard to fail.")


def test_v20_native_telemetry_guard_smoke_requires_keys() -> None:
    summary = {
        "sim_device": "cuda",
        "rb_term_metric_update_norm_tail200_mean": 1.0,
        "rb_term_metric_update_norm_early200_mean": 2.0,
    }
    try:
        guardrails.assert_native_telemetry_guard(summary, native_key_provenance={})
    except ValueError as exc:
        assert "missing required native telemetry keys" in str(exc).lower()
        assert "guard_schema_version" in str(exc)
    else:
        raise AssertionError("Expected native telemetry guard to fail on missing key.")


def test_v20_native_telemetry_guard_smoke_requires_provenance_and_blocks_derived_key() -> None:
    summary = {
        "rb_term_metric_update_norm_early200_mean": 1.0,
        "rb_term_metric_update_norm_tail200_mean": 1.1,
        "sim_device": "cuda",
        "guard_schema_version": "v19_guard_v1",
    }
    try:
        guardrails.assert_native_telemetry_guard(summary, native_key_provenance=None)
    except ValueError as exc:
        assert "native_key_provenance mapping is required" in str(exc)
    else:
        raise AssertionError("Expected provenance requirement failure.")

    guardrails.assert_native_telemetry_guard(
        summary,
        native_key_provenance={
            "rb_term_metric_update_norm_early200_mean": "telemetry_jsonl:run_summary",
            "rb_term_metric_update_norm_tail200_mean": "telemetry_jsonl:run_summary",
            "sim_device": "telemetry_jsonl:run_summary",
            "guard_schema_version": "run_summary_native",
        },
    )

    try:
        guardrails.assert_native_telemetry_guard(
            {"derived_rb_metric": 0.1},
            required_keys=("derived_rb_metric",),
            native_key_provenance={"derived_rb_metric": "telemetry_jsonl:run_summary"},
        )
    except ValueError as exc:
        assert "derived keys cannot be treated as native telemetry requirements" in str(exc).lower()
    else:
        raise AssertionError("Expected derived-key native guard to fail.")


def test_v20_gic_terminology_guard_smoke_blocks_spatial_basin_without_evidence() -> None:
    try:
        guardrails.assert_gic_terminology_guard("This report claims a spatial basin exists.")
    except ValueError as exc:
        assert "spatial-basin wording requires explicit spatial evidence" in str(exc).lower()
    else:
        raise AssertionError("Expected terminology guard to fail without evidence.")

    guardrails.assert_gic_terminology_guard(
        "This report claims a spatial basin exists.",
        spatial_evidence={"basin_type": "spatial_basin", "spatial_basin_evidence": "strong"},
    )


def test_v20_output_root_segregation_guard_smoke() -> None:
    repo = ROOT
    ok_path = repo / "outputs" / "v20-gic-s1" / "artifact.json"
    guardrails.assert_output_root_segregation(repo_root=repo, output_path=ok_path)
    bad_path = repo / "outputs" / "v19-claim-lane" / "artifact.json"
    try:
        guardrails.assert_output_root_segregation(repo_root=repo, output_path=bad_path)
    except ValueError as exc:
        assert "denied claim-family root" in str(exc).lower()
    else:
        raise AssertionError("Expected output-root segregation guard to fail for non-v20 root.")

    outside_repo = Path("/tmp") / "v20-gic-test" / "artifact.json"
    try:
        guardrails.assert_output_root_segregation(repo_root=repo, output_path=outside_repo)
    except ValueError as exc:
        assert "inside repository root" in str(exc).lower()
    else:
        raise AssertionError("Expected output-root segregation guard to fail outside repo.")


def test_v20_noise_floor_guard_smoke_requires_band_payload() -> None:
    payload = {"redistribution_above_noise": True, "budget_proxy_name": "mass_proxy"}
    try:
        guardrails.assert_noise_floor_guard(payload)
    except ValueError as exc:
        assert "requires rb_off_noise_band" in str(exc).lower()
    else:
        raise AssertionError("Expected noise-floor guard to fail.")

    guardrails.assert_noise_floor_guard(
        {
            "redistribution_above_noise": False,
            "budget_proxy_name": "mass_proxy",
            "rb_off_noise_band": {"lower": -0.01, "upper": 0.01},
        }
    )


def test_v20_data_contract_smoke_requires_source_surfaces() -> None:
    payload = {
        "telemetry_jsonl": "/tmp/telemetry.jsonl",
        "run_summary_present": True,
    }
    try:
        guardrails.assert_data_contract_guard(payload)
    except ValueError as exc:
        assert "require persistence_score_json and/or organism_scores_json" in str(exc).lower()
    else:
        raise AssertionError("Expected data contract guard to fail without score artifacts.")

    guardrails.assert_data_contract_guard(
        {
            "telemetry_jsonl": "/tmp/telemetry.jsonl",
            "run_summary_present": True,
            "persistence_score_json": "/tmp/persistence_score.json",
        }
    )


def test_v20_derivation_contract_smoke_requires_pinned_formulas() -> None:
    payload = {
        "derivation_contract": {
            "rb_vs_grad_tail_delta_on_minus_off": "a",
            "detg_tail200_log10": "b",
            "detg_tail200_log10_delta_on_minus_off": "c",
        },
        "window_policy": {"tail_window_steps": 200, "early_window_steps": 200},
        "quantile_policy": {"method": "nearest_rank"},
    }
    guardrails.assert_derivation_contract_guard(payload)

    bad_payload = dict(payload)
    bad_payload["quantile_policy"] = {"method": "linear"}
    try:
        guardrails.assert_derivation_contract_guard(bad_payload)
    except ValueError as exc:
        assert "nearest_rank" in str(exc)
    else:
        raise AssertionError("Expected derivation guard to fail for quantile method drift.")


def test_v20_model_guard_smoke_requires_loo() -> None:
    bad = {"predictive_model": True, "model_metrics": {"r2": 0.9}, "model_generalization_ok": False}
    try:
        guardrails.assert_model_guard(bad)
    except ValueError as exc:
        assert "loo_metrics" in str(exc)
    else:
        raise AssertionError("Expected model guard to fail without loo_metrics.")

    guardrails.assert_model_guard(
        {
            "predictive_model": True,
            "model_metrics": {"r2": 0.9},
            "loo_metrics": {"r2": -0.1},
            "model_generalization_ok": False,
        }
    )


def test_v20_history_integral_guard_smoke_requires_fields() -> None:
    card = {"basin_geom_accum_tail200": 0.1}
    try:
        guardrails.assert_history_integral_guard(card)
    except ValueError as exc:
        assert "policy_id" in str(exc).lower()
    else:
        raise AssertionError("Expected history-integral guard to fail without policy id.")

    guardrails.assert_history_integral_guard(
        {
            "basin_geom_accum_tail200": 0.1,
            "basin_geom_accum_policy_id": "v20_geom_accum_detg_log10_absdiffsum_tail200_v1",
        }
    )


def test_v20_explore_surface_guard_smoke_snapshot_writer(tmp_path: Path) -> None:
    out = tmp_path / "snapshot.json"
    guardrails.write_claim_surface_snapshot(repo_root=ROOT, out_path=out)
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "v20_claim_surface_snapshot_v1"
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
    assert isinstance(payload.get("snapshot"), dict)


def test_v20_switch_hysteresis_placeholder_guard() -> None:
    payload = {"switch_events": [{"from": "GIC_0", "to": "GIC_1"}]}
    try:
        guardrails.assert_switch_hysteresis_contract(payload)
    except ValueError as exc:
        assert "switch_hysteresis_h" in str(exc).lower()
    else:
        raise AssertionError("Expected switch hysteresis contract guard failure.")

    guardrails.assert_switch_hysteresis_contract(
        {"switch_hysteresis_H": 3, "switch_events": [{"from": "GIC_0", "to": "GIC_1"}]}
    )


def test_v20_guard_summary_schema_lock(tmp_path: Path) -> None:
    payload = {
        "schema_id": "v20_pre_coding_guardrails_smoke_summary_v2",
        "section": "Pre-Coding Guardrails",
        "guard_suite": "v20_pre_coding_guardrails_smoke",
        "status": "ok",
        "tests_passed": 10,
        "explore_only_header": {
            "schema_id": "v20_explore_output_header_v1",
            "paper_id": "paper20",
            "paper_title": "Phenomenology of Basins, Identities, Persistence and Readback",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "scope_contract": "v19_sealed_no_claim_surface_mutation",
        },
        "guards": [{"name": "v20_explore_surface_guard_smoke", "status": "pass"}],
        "negative_tests": [
            {
                "name": "output_root_segregation",
                "expected_fail_case": "writes_into_claim_root",
                "status": "pass",
            }
        ],
        "claim_surface_snapshot": {
            "schema_version": "v20_claim_surface_snapshot_v1",
            "entry_count": 2,
            "keys": ["a", "b"],
            "canonical_hash_sha256": "sha256:abc",
            "groups": {},
            "calibration_policy_coverage": {"source_files": [], "note": "n/a"},
        },
        "claim_surface_snapshot_path": str(tmp_path / "claim_surface_snapshot.json"),
        "claim_surface_unchanged_self_check": True,
        "repro": {"git_rev": "unknown", "python": "3.12.0", "platform": "linux", "host": "host"},
    }
    guardrails.assert_guard_summary_schema(payload)

    broken = dict(payload)
    del broken["tests_passed"]
    try:
        guardrails.assert_guard_summary_schema(broken)
    except ValueError as exc:
        assert "missing required keys" in str(exc).lower()
    else:
        raise AssertionError("Expected summary schema lock to fail on missing key.")

    bad_count = dict(payload)
    bad_count["claim_surface_snapshot"] = dict(payload["claim_surface_snapshot"])
    bad_count["claim_surface_snapshot"]["entry_count"] = 3
    try:
        guardrails.assert_guard_summary_schema(bad_count)
    except ValueError as exc:
        assert "entry_count must equal len(keys)" in str(exc)
    else:
        raise AssertionError("Expected summary schema lock to fail on count mismatch.")


def test_v20_build_pre_coding_guardrails_summary_is_count_consistent() -> None:
    snapshot = {
        "experiments/scripts/manifests/p18_thresholds_v1.json": "h1",
        "experiments/scripts/manifests/p18_policy_ids_v1.json": "h2",
    }
    payload = guardrails.build_pre_coding_guardrails_summary(
        repo_root=ROOT,
        snapshot=snapshot,
        snapshot_path=ROOT / "outputs" / "dummy" / "claim_surface_snapshot.json",
        tests_passed=13,
        guard_statuses=[{"name": "v20_data_contract_smoke", "status": "pass"}],
        negative_tests=[{"name": "claim_surface_drift", "expected_fail_case": "hash_changed", "status": "pass"}],
    )
    claim_surface = payload["claim_surface_snapshot"]
    assert int(claim_surface["entry_count"]) == len(snapshot)
    assert sorted(claim_surface["keys"]) == sorted(snapshot.keys())
    assert str(claim_surface["canonical_hash_sha256"]).startswith("sha256:")
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"


def test_v20_reports_json_header_propagation_contract(tmp_path: Path) -> None:
    snapshot_path = tmp_path / "reports" / "claim_surface_snapshot.json"
    guardrails.write_claim_surface_snapshot(repo_root=ROOT, out_path=snapshot_path)
    snapshot_payload = json.loads(snapshot_path.read_text(encoding="utf-8"))
    assert snapshot_payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"

    summary = guardrails.build_pre_coding_guardrails_summary(
        repo_root=ROOT,
        snapshot=snapshot_payload["snapshot"],
        snapshot_path=snapshot_path,
        tests_passed=14,
        guard_statuses=[{"name": "v20_explore_surface_guard_smoke", "status": "pass"}],
        negative_tests=[{"name": "claim_surface_drift", "expected_fail_case": "hash_changed", "status": "pass"}],
    )
    summary_path = tmp_path / "reports" / "summary.json"
    guardrails.write_pre_coding_guardrails_summary(out_path=summary_path, payload=summary)
    summary_payload = json.loads(summary_path.read_text(encoding="utf-8"))
    assert summary_payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
