from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section10a_interim_closeout as s10a  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _threshold_bundle(*, policy_id: str = "v20_thresholds_v20b_v1") -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": policy_id,
        "threshold_values_hash_sha256": "sha256:test",
        "pre_calibration_safe_defaults": {
            "directionality_confirmed": "insufficient",
            "boundary_sensitive": "insufficient",
            "model_generalization_ok": "insufficient",
        },
        "threshold_families": {
            "activity_bucket_policy": {"calibration_status": "calibrated"},
            "history_stratification_validity": {"calibration_status": "calibrated"},
            "directionality_materiality": {"calibration_status": "insufficient"},
            "tension_buildup_detection": {"calibration_status": "insufficient"},
            "model_generalization_thresholds": {"calibration_status": "insufficient"},
        },
    }


def _section7_summary() -> dict:
    return {
        "schema_id": "section7a_skeleton_summary_v0",
        "artifact_status": {
            "directionality_verdict": "insufficient",
            "spark_flow_verdict": "insufficient",
            "pre_switch_tension_verdict": "insufficient",
        },
        "track_b_blockers": [
            "missing_artifact:directionality_delta_payload_v1",
            "missing_artifact:perturb_results_v1",
        ],
    }


def _section8_summary() -> dict:
    return {
        "schema_id": "sci_cross_landscape_summary_v0",
        "global_sci_status_counts": {"insufficient": 4, "pending": 0, "complete": 0},
        "track_b_blockers": [
            "missing_calibrated_budget_cost_artifact",
            "missing_calibrated_stability_gain_artifact",
        ],
    }


def _section9_summary() -> dict:
    return {
        "schema_id": "section9a_synthesis_summary_v0",
        "artifact_status": {
            "landscape_summary_status": "complete",
            "typology_recurrence_status": "complete",
            "conditional_rb_effect_table_status": "insufficient",
            "model_diagnostics_status": "insufficient",
        },
        "global_monotone_rb_claim_suppressed": True,
        "global_narrative_policy": "conditional_only_no_monotone_rb_claim",
        "track_b_blockers": [
            "missing_threshold_family:noise_floor_classification",
            "missing_artifact:predictive_model_metrics_v1",
        ],
        "section12_watchlist": {
            "missing_noise_floor_calibration": "warn",
            "model_overfit_risk": "warn",
        },
    }


def _section0_inventory() -> dict:
    return {
        "schema_id": "v20_output_roots_inventory_v1",
        "output_roots": ["outputs/v20-gic-section9a-synthesis-2026-03-04-r3"],
        "output_root_count": 1,
    }


def _pre_coding_summary(snapshot_path: Path) -> dict:
    return {
        "schema_id": "v20_pre_coding_guardrails_smoke_summary_v2",
        "status": "ok",
        "claim_surface_unchanged_self_check": True,
        "claim_surface_snapshot_path": str(snapshot_path),
    }


def _manifest_with_all_sections() -> dict:
    artifacts = [
        "outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json",
        "outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json",
        "outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json",
        "outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json",
        "outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json",
        "outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json",
        "outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json",
        "outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json",
        "outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json",
        "outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json",
        "outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_summary_v0.json",
        "outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json",
        "outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json",
        "outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json",
        "outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json",
        "outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json",
    ]
    return {
        "schema_id": "v20_output_manifest_v1",
        "output_root": "outputs/v20-gic-section9a-synthesis-2026-03-04-r3",
        "declared_artifacts": artifacts,
        "artifact_hashes": {path: f"hash-{idx:02d}" for idx, path in enumerate(artifacts)},
    }


def test_section10a_interim_closeout_artifacts_are_complete_and_fail_closed(tmp_path: Path) -> None:
    snapshot_path = _write_json(tmp_path / "snapshot.json", {"schema_id": "v20_claim_surface_snapshot_v1", "snapshot": {}})
    pre_coding_summary_payload = _pre_coding_summary(snapshot_path)
    pre_coding_summary_path = _write_json(tmp_path / "pre_coding_summary.json", pre_coding_summary_payload)
    section0_inventory_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section0-hygiene-2026-03-04" / "reports" / "v20_output_roots_inventory.json",
        _section0_inventory(),
    )
    threshold_path = _write_json(tmp_path / "thresholds.json", _threshold_bundle())
    section7_path = _write_json(tmp_path / "section7.json", _section7_summary())
    section8_path = _write_json(tmp_path / "section8.json", _section8_summary())
    section9_path = _write_json(tmp_path / "section9.json", _section9_summary())
    manifest_path = _write_json(tmp_path / "manifest.json", _manifest_with_all_sections())

    progress, evidence, summary = s10a.build_section10a_artifacts(
        repo_root=tmp_path,
        threshold_bundle_payload=_threshold_bundle(),
        threshold_bundle_path=threshold_path,
        pre_coding_summary_payload=pre_coding_summary_payload,
        pre_coding_summary_path=pre_coding_summary_path,
        section0_inventory_payload=_section0_inventory(),
        section0_inventory_path=section0_inventory_path,
        section7_summary_payload=_section7_summary(),
        section7_summary_path=section7_path,
        section8_summary_payload=_section8_summary(),
        section8_summary_path=section8_path,
        section9_summary_payload=_section9_summary(),
        section9_summary_path=section9_path,
        manifest_paths=[manifest_path],
    )

    assert progress["schema_id"] == "section10a_interim_progress_report_v0"
    assert progress["explore_boundary_verification"]["claim_surface_unchanged"] is True
    assert progress["non_promoting_defaults"]["active"] is True
    assert progress["section11_checks"]["global_monotone_rb_claim_suppressed_hard_check_pass"] is True
    assert "threshold_family_uncalibrated:directionality_materiality:insufficient" in progress["pending_calibrated_dependencies"]

    assert evidence["schema_id"] == "section10a_evidence_index_v0"
    assert evidence["entry_count"] >= 17
    assert "Section-10A Interim Snapshot" not in evidence["completed_sections"]
    assert "Section-9A Synthesis Skeleton" in evidence["completed_sections"]
    section0_entries = [e for e in evidence["entries"] if Path(str(e["artifact_path"])).name == "v20_output_roots_inventory.json"]
    assert len(section0_entries) == 1

    assert summary["schema_id"] == "section10a_interim_snapshot_summary_v0"
    assert summary["interim_acceptance_10a_pass"] is True
    assert summary["completed_section_count"] == len(s10a.EXPECTED_SECTION_COVERAGE)
    assert summary["pending_section_count"] == 0


def test_section10a_rejects_threshold_policy_mismatch(tmp_path: Path) -> None:
    snapshot_path = _write_json(tmp_path / "snapshot.json", {"schema_id": "v20_claim_surface_snapshot_v1", "snapshot": {}})
    pre_coding_summary_payload = _pre_coding_summary(snapshot_path)
    pre_coding_summary_path = _write_json(tmp_path / "pre_coding_summary.json", pre_coding_summary_payload)
    section0_inventory_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section0-hygiene-2026-03-04" / "reports" / "v20_output_roots_inventory.json",
        _section0_inventory(),
    )
    threshold_payload = _threshold_bundle(policy_id="v20_thresholds_other_v1")
    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    section7_path = _write_json(tmp_path / "section7.json", _section7_summary())
    section8_path = _write_json(tmp_path / "section8.json", _section8_summary())
    section9_path = _write_json(tmp_path / "section9.json", _section9_summary())
    manifest_path = _write_json(tmp_path / "manifest.json", _manifest_with_all_sections())

    try:
        _ = s10a.build_section10a_artifacts(
            repo_root=tmp_path,
            threshold_bundle_payload=threshold_payload,
            threshold_bundle_path=threshold_path,
            pre_coding_summary_payload=pre_coding_summary_payload,
            pre_coding_summary_path=pre_coding_summary_path,
            section0_inventory_payload=_section0_inventory(),
            section0_inventory_path=section0_inventory_path,
            section7_summary_payload=_section7_summary(),
            section7_summary_path=section7_path,
            section8_summary_payload=_section8_summary(),
            section8_summary_path=section8_path,
            section9_summary_payload=_section9_summary(),
            section9_summary_path=section9_path,
            manifest_paths=[manifest_path],
        )
    except ValueError as exc:
        assert "Unexpected threshold_policy_id" in str(exc)
    else:
        raise AssertionError("Expected threshold_policy_id mismatch failure.")
