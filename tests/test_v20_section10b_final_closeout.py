from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section10b_final_closeout as s10b  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_text(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _threshold_bundle(*, policy_id: str = "v20_thresholds_v20b_v5") -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": policy_id,
        "threshold_values_hash_sha256": "sha256:test",
        "pre_calibration_safe_defaults": {
            "directionality_confirmed": "insufficient",
            "boundary_sensitive": "insufficient",
            "model_generalization_ok": "insufficient",
        },
    }


def _section7_summary(*, policy_id: str = "v20_thresholds_v20b_v5") -> dict:
    return {
        "schema_id": "section7b_populated_summary_v1",
        "threshold_policy_id": policy_id,
        "artifact_status": {
            "directionality_tables_status": "computed",
            "spark_flow_status": "complete_no_switch_events",
            "pre_switch_tension_status": "blocked",
            "history_interaction_status": "blocked",
        },
    }


def _section8_summary(*, policy_id: str = "v20_thresholds_v20b_v5") -> dict:
    return {
        "schema_id": "sci_cross_landscape_summary_v1",
        "threshold_policy_id": policy_id,
        "record_count": 4,
    }


def _section9a_summary(*, policy_id: str = "v20_thresholds_v20b_v5") -> dict:
    return {
        "schema_id": "section9a_synthesis_summary_v0",
        "threshold_policy_id": policy_id,
        "global_monotone_rb_claim_suppressed": True,
    }


def _section9b_summary(*, policy_id: str = "v20_thresholds_v20b_v5") -> dict:
    return {
        "schema_id": "section9b_model_diagnostics_summary_v1",
        "threshold_policy_id": policy_id,
        "model_generalization_ok": "insufficient",
    }


def _pre_coding_summary(snapshot_path: Path) -> dict:
    return {
        "schema_id": "v20_pre_coding_guardrails_smoke_summary_v2",
        "status": "ok",
        "claim_surface_snapshot_path": str(snapshot_path),
    }


def _manifest_payload() -> dict:
    artifacts = [
        "outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json",
        "outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json",
        "outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json",
    ]
    return {
        "schema_id": "v20_output_manifest_v1",
        "output_root": "outputs/v20-gic-section7b-populated-2026-03-05-r3",
        "declared_artifacts": artifacts,
        "artifact_hashes": {path: f"hash-{idx:02d}" for idx, path in enumerate(artifacts)},
    }


def _ac_matrix_markdown(*, ac20_status: str = "PASS") -> str:
    return "\n".join(
        [
            "## **13) Acceptance Criteria Validation Matrix**",
            "",
            "| AC ID | Criterion | Verification Method | Pass Rule | Evidence (authoritative path/test) | Status |",
            "| --- | --- | --- | --- | --- | --- |",
            "| AC-19 | Cross-landscape synthesis remains conditional | synthesis review | no global monotone RB claim; conditional tables present | outputs/... | PASS |",
            f"| AC-20 | Closure package is complete | closure workflow | closure report + evidence index + AC matrix filled | outputs/v20-closeout/... | {ac20_status} |",
            "| AC-22 | Spark mechanism baseline diagnostics are complete | pre-switch mechanism diagnostics pipeline | requires switch-edge baselines | outputs/... | DEFERRED |",
        ]
    )


def test_section10b_final_closeout_passes_with_no_pending_ac(tmp_path: Path) -> None:
    snapshot_path = _write_json(tmp_path / "snapshot.json", {"schema_id": "v20_claim_surface_snapshot_v1", "snapshot": {}})
    pre_coding = _pre_coding_summary(snapshot_path)

    threshold_path = _write_json(tmp_path / "thresholds.json", _threshold_bundle())
    pre_coding_path = _write_json(
        tmp_path / "outputs" / "v20-gic-precoding-guardrails-2026-03-04" / "reports" / "v20_pre_coding_guardrails_smoke_summary.json",
        pre_coding,
    )
    section0_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section0-hygiene-2026-03-04" / "reports" / "v20_output_roots_inventory.json",
        {"schema_id": "v20_output_roots_inventory_v1"},
    )
    section7_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section7b-populated-2026-03-05-r3" / "reports" / "section7b_populated_summary_v1.json",
        _section7_summary(),
    )
    section8_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section8b-sci-enabled-2026-03-05-r2" / "reports" / "sci_cross_landscape_summary_v1.json",
        _section8_summary(),
    )
    section9a_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section9a-synthesis-2026-03-05-r13" / "reports" / "section9a_synthesis_summary_v0.json",
        _section9a_summary(),
    )
    section9b_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section9b-predictive-loo-2026-03-05-r3" / "reports" / "section9b_model_diagnostics_summary_v1.json",
        _section9b_summary(),
    )
    manifest_path = _write_json(tmp_path / "manifest.json", _manifest_payload())
    ac_matrix_path = _write_text(tmp_path / "20A.md", _ac_matrix_markdown(ac20_status="PASS"))

    closure, evidence, ac_snapshot, summary = s10b.build_section10b_artifacts(
        repo_root=tmp_path,
        threshold_bundle_payload=_threshold_bundle(),
        threshold_bundle_path=threshold_path,
        pre_coding_summary_payload=pre_coding,
        pre_coding_summary_path=pre_coding_path,
        section0_inventory_path=section0_path,
        section7_summary_payload=_section7_summary(),
        section7_summary_path=section7_path,
        section8_summary_payload=_section8_summary(),
        section8_summary_path=section8_path,
        section9a_summary_payload=_section9a_summary(),
        section9a_summary_path=section9a_path,
        section9b_summary_payload=_section9b_summary(),
        section9b_summary_path=section9b_path,
        ac_matrix_path=ac_matrix_path,
        manifest_paths=[manifest_path],
        expected_threshold_policy_id="v20_thresholds_v20b_v5",
    )

    assert closure["schema_id"] == "section10b_closure_report_v1"
    assert closure["section11_checks"]["final_acceptance_10b_hard_check_pass"] is True
    assert closure["section11_checks"]["ac_matrix_pending_count_hard_check_pass"] is True
    assert closure["section12_watchlist"]["deferred_acceptance_criteria"] == "warn"

    assert evidence["schema_id"] == "section10b_evidence_index_v1"
    assert evidence["entry_count"] >= 4
    assert evidence["section11_checks"]["explore_paths_only_hard_check_pass"] is True

    assert ac_snapshot["schema_id"] == "section10b_ac_matrix_snapshot_v1"
    assert ac_snapshot["status_counts"]["PASS"] == 2
    assert ac_snapshot["status_counts"]["DEFERRED"] == 1
    assert ac_snapshot["section11_checks"]["pending_count_hard_check_pass"] is True

    assert summary["schema_id"] == "section10b_final_snapshot_summary_v1"
    assert summary["final_acceptance_10b_pass"] is True
    assert summary["pending_acceptance_criteria_count"] == 0
    assert summary["deferred_acceptance_criteria_count"] == 1


def test_section10b_rejects_threshold_policy_mismatch(tmp_path: Path) -> None:
    snapshot_path = _write_json(tmp_path / "snapshot.json", {"schema_id": "v20_claim_surface_snapshot_v1", "snapshot": {}})
    pre_coding = _pre_coding_summary(snapshot_path)

    threshold_payload = _threshold_bundle(policy_id="v20_thresholds_other_v1")
    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    pre_coding_path = _write_json(
        tmp_path / "outputs" / "v20-gic-precoding-guardrails-2026-03-04" / "reports" / "v20_pre_coding_guardrails_smoke_summary.json",
        pre_coding,
    )
    section0_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section0-hygiene-2026-03-04" / "reports" / "v20_output_roots_inventory.json",
        {"schema_id": "v20_output_roots_inventory_v1"},
    )
    section7_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section7b-populated-2026-03-05-r3" / "reports" / "section7b_populated_summary_v1.json",
        _section7_summary(policy_id="v20_thresholds_other_v1"),
    )
    section8_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section8b-sci-enabled-2026-03-05-r2" / "reports" / "sci_cross_landscape_summary_v1.json",
        _section8_summary(policy_id="v20_thresholds_other_v1"),
    )
    section9a_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section9a-synthesis-2026-03-05-r13" / "reports" / "section9a_synthesis_summary_v0.json",
        _section9a_summary(policy_id="v20_thresholds_other_v1"),
    )
    section9b_path = _write_json(
        tmp_path / "outputs" / "v20-gic-section9b-predictive-loo-2026-03-05-r3" / "reports" / "section9b_model_diagnostics_summary_v1.json",
        _section9b_summary(policy_id="v20_thresholds_other_v1"),
    )
    manifest_path = _write_json(tmp_path / "manifest.json", _manifest_payload())
    ac_matrix_path = _write_text(tmp_path / "20A.md", _ac_matrix_markdown(ac20_status="PASS"))

    try:
        _ = s10b.build_section10b_artifacts(
            repo_root=tmp_path,
            threshold_bundle_payload=threshold_payload,
            threshold_bundle_path=threshold_path,
            pre_coding_summary_payload=pre_coding,
            pre_coding_summary_path=pre_coding_path,
            section0_inventory_path=section0_path,
            section7_summary_payload=_section7_summary(policy_id="v20_thresholds_other_v1"),
            section7_summary_path=section7_path,
            section8_summary_payload=_section8_summary(policy_id="v20_thresholds_other_v1"),
            section8_summary_path=section8_path,
            section9a_summary_payload=_section9a_summary(policy_id="v20_thresholds_other_v1"),
            section9a_summary_path=section9a_path,
            section9b_summary_payload=_section9b_summary(policy_id="v20_thresholds_other_v1"),
            section9b_summary_path=section9b_path,
            ac_matrix_path=ac_matrix_path,
            manifest_paths=[manifest_path],
            expected_threshold_policy_id="v20_thresholds_v20b_v5",
        )
    except ValueError as exc:
        assert "Unexpected threshold_policy_id" in str(exc)
    else:
        raise AssertionError("Expected threshold_policy_id mismatch failure.")
