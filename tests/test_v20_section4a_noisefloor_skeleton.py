from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section4a_noisefloor_skeleton as s4a  # noqa: E402


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def _build_summary_fixture(tmp_path: Path) -> Path:
    matrix_spec = {"init_field": str(tmp_path / "outputs" / "landscapes" / "cell-test" / "init_field.npz")}
    matrix_spec_path = tmp_path / "matrix_spec.json"
    _write_json(matrix_spec_path, matrix_spec)
    (tmp_path / "outputs" / "landscapes" / "cell-test").mkdir(parents=True, exist_ok=True)

    on_tel = tmp_path / "RB_on" / "seed-1" / "telemetry.jsonl"
    off_tel = tmp_path / "RB_off" / "seed-1" / "telemetry.jsonl"
    _write_jsonl(
        on_tel,
        [
            {"stage": "post_core_pre_closure", "step": 1, "C_mass": 100.0},
            {"stage": "post_core_pre_closure", "step": 2, "C_mass": 100.5},
            {"stage": "post_divergence", "step": 1, "dCdt_flux_rms": 1.0},
            {"stage": "post_g_postblend", "step": 1, "detg_mean": 10.0},
            {"stage": "run_summary", "sim_device": "cuda:0"},
        ],
    )
    _write_jsonl(
        off_tel,
        [
            {"stage": "post_core_pre_closure", "step": 1, "C_mass": 101.0},
            {"stage": "post_core_pre_closure", "step": 2, "C_mass": 101.5},
            {"stage": "post_divergence", "step": 1, "dCdt_flux_rms": 1.1},
            {"stage": "post_g_postblend", "step": 1, "detg_mean": 11.0},
            {"stage": "run_summary", "sim_device": "cuda:0"},
        ],
    )

    summary = {
        "schema_id": "v19_readback_persistence_controls_summary_v1",
        "spec_path": str(matrix_spec_path),
        "per_run": [
            {
                "condition": "RB_on",
                "seed": 1,
                "paths": {"telemetry_jsonl": str(on_tel)},
                "persistence_metrics": {"I_mass_cv": 0.1},
            },
            {
                "condition": "RB_off",
                "seed": 1,
                "paths": {"telemetry_jsonl": str(off_tel)},
                "persistence_metrics": {"I_mass_cv": 0.2},
            },
        ],
    }
    summary_path = tmp_path / "summary.json"
    _write_json(summary_path, summary)
    return summary_path


def _threshold_bundle() -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_values_hash_sha256": "sha256:test",
        "threshold_families": {},
    }


def _threshold_bundle_calibrated_noise_floor() -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v4",
        "threshold_values_hash_sha256": "sha256:testv4",
        "threshold_families": {
            "noise_floor_classification": {
                "family_policy_id": "v20_noise_floor_classification_thresholds_v1",
                "calibration_status": "calibrated",
                "budget_proxy_name": "post_core_pre_closure.C_mass",
                "budget_proxy_source_surface": "telemetry_jsonl",
                "budget_proxy_stage": "post_core_pre_closure",
                "budget_proxy_key": "C_mass",
                "rb_off_noise_band": {"lower": -0.1, "upper": 0.1},
                "rb_off_noise_band_by_landscape": {
                    "cell-test": {"lower": -0.1, "upper": 0.1}
                },
            }
        },
    }


def _assignments() -> dict:
    return {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "cell-test",
                "assignments": [
                    {"cluster_index": 0, "gic_id": "gic_0", "pairing_key": {"landscape_id": "cell-test", "seed": 1}},
                    {"cluster_index": 1, "gic_id": "gic_1", "pairing_key": {"landscape_id": "cell-test", "seed": 1}},
                ],
            }
        ],
    }


def test_build_section4a_artifacts_selects_c_mass_and_emits_skeleton(tmp_path: Path) -> None:
    summary_path = _build_summary_fixture(tmp_path)
    bundle = _threshold_bundle()
    assignments = _assignments()
    bundle_path = tmp_path / "bundle.json"
    assignments_path = tmp_path / "assignments.json"
    _write_json(bundle_path, bundle)
    _write_json(assignments_path, assignments)

    discovery, status, ledger = s4a.build_section4a_artifacts(
        threshold_bundle_payload=bundle,
        threshold_bundle_path=bundle_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
        summary_paths=[summary_path],
    )

    assert discovery["schema_id"] == "budget_proxy_discovery_status_v1"
    assert discovery["selected_budget_proxy_status"] == "selected"
    assert discovery["selected_budget_proxy"]["proxy_name"] == "post_core_pre_closure.C_mass"
    assert discovery["provisional_budget_proxy_diagnostics_rb_off"]["status"] == "ok"
    assert discovery["provisional_budget_proxy_diagnostics_rb_off"]["proxy_name"] == "post_core_pre_closure.C_mass"
    assert status["schema_id"] == "budget_noise_floor_status_v1"
    assert status["noise_floor_calibration_status"] == "insufficient"
    assert status["budget_proxy_name"] == "post_core_pre_closure.C_mass"
    assert status["required_threshold_family_canonical_key"] == "noise_floor_classification"
    assert status["threshold_family_present"] is False
    assert "missing_threshold_family:noise_floor_classification" in status["missing_assets"]
    assert ledger["schema_id"] == "redistribution_ledger_v0"
    assert ledger["lane_labels_available"] is True
    assert ledger["lane_join_mode"] == "summary_seed_join"
    assert ledger["occupancy_shift_status"] == "computed"
    assert "no_lane_labels_in_gic_assignments" not in ledger["missing_assets"]
    assert ledger["section11_checks"]["fail_closed_defaults_hard_check_pass"] is True
    assert ledger["record_count"] == 2
    for row in ledger["records"]:
        assert row["redistribution_above_noise"] == "insufficient"
        assert row["leakage_classification"] == "insufficient"
        assert row["rb_on_count"] == 1
        assert row["rb_off_count"] == 1
        assert row["occupancy_shift_rb_on_minus_rb_off"] == 0.0


def test_structural_leakage_is_forbidden_while_noise_floor_uncalibrated() -> None:
    rows = [
        {"landscape_id": "a", "gic_id": "g0", "leakage_classification": "insufficient"},
        {"landscape_id": "a", "gic_id": "g1", "leakage_classification": "structural_leakage"},
    ]
    try:
        s4a.assert_no_structural_leakage_without_noise_floor(
            noise_floor_calibration_status="insufficient",
            records=rows,
        )
    except ValueError as exc:
        assert "structural_leakage is forbidden while noise floor is uncalibrated" in str(exc)
    else:
        raise AssertionError("Expected structural leakage guard failure.")


def test_lane_labels_enable_pending_occupancy_status(tmp_path: Path) -> None:
    summary_path = _build_summary_fixture(tmp_path)
    bundle = _threshold_bundle()
    assignments = {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "cell-test",
                "assignments": [
                    {"cluster_index": 0, "gic_id": "gic_0", "condition": "RB_on"},
                ],
            }
        ],
    }
    bundle_path = tmp_path / "bundle.json"
    assignments_path = tmp_path / "assignments.json"
    _write_json(bundle_path, bundle)
    _write_json(assignments_path, assignments)

    _, _, ledger = s4a.build_section4a_artifacts(
        threshold_bundle_payload=bundle,
        threshold_bundle_path=bundle_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
        summary_paths=[summary_path],
    )
    assert ledger["lane_labels_available"] is True
    assert ledger["lane_join_mode"] == "assignment_fields"
    assert ledger["occupancy_shift_status"] == "computed"


def test_missing_lane_sources_keep_occupancy_shift_insufficient(tmp_path: Path) -> None:
    summary_path = _build_summary_fixture(tmp_path)
    bundle = _threshold_bundle()
    assignments = {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "cell-test",
                "assignments": [
                    {"cluster_index": 0, "gic_id": "gic_0"},
                ],
            }
        ],
    }
    bundle_path = tmp_path / "bundle.json"
    assignments_path = tmp_path / "assignments.json"
    _write_json(bundle_path, bundle)
    _write_json(assignments_path, assignments)

    _, _, ledger = s4a.build_section4a_artifacts(
        threshold_bundle_payload=bundle,
        threshold_bundle_path=bundle_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
        summary_paths=[summary_path],
    )
    assert ledger["lane_labels_available"] is False
    assert ledger["lane_join_mode"] == "none"
    assert ledger["occupancy_shift_status"] == "insufficient"
    assert "no_lane_labels_in_gic_assignments" in ledger["missing_assets"]


def test_build_section4b_enabled_artifacts_emits_calibrated_band_and_flags(tmp_path: Path) -> None:
    summary_path = _build_summary_fixture(tmp_path)
    bundle = _threshold_bundle_calibrated_noise_floor()
    assignments = _assignments()
    bundle_path = tmp_path / "bundle_v4.json"
    assignments_path = tmp_path / "assignments.json"
    _write_json(bundle_path, bundle)
    _write_json(assignments_path, assignments)

    discovery, noise_floor, ledger = s4a.build_section4b_enabled_artifacts(
        threshold_bundle_payload=bundle,
        threshold_bundle_path=bundle_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
        summary_paths=[summary_path],
        expected_threshold_policy_id="v20_thresholds_v20b_v4",
    )

    assert discovery["selected_budget_proxy_status"] == "selected"
    assert noise_floor["schema_id"] == "budget_noise_floor_v1"
    assert noise_floor["noise_floor_calibration_status"] == "calibrated"
    assert noise_floor["track_b_gate_open"] is True
    assert noise_floor["rb_off_noise_band"]["upper"] == 0.1
    assert ledger["schema_id"] == "redistribution_ledger_v1"
    assert ledger["noise_floor_calibration_status"] == "calibrated"
    assert ledger["lane_labels_available"] is True
    assert ledger["lane_join_mode"] == "summary_seed_join"
    assert ledger["occupancy_shift_status"] == "computed"
    assert "no_lane_labels_in_gic_assignments" not in ledger["missing_assets"]
    assert ledger["record_count"] == 2
    assert ledger["section11_checks"]["noise_floor_family_calibrated_hard_check_pass"] is True
    assert ledger["section11_checks"]["above_noise_value_domain_hard_check_pass"] is True
    assert all(row["redistribution_above_noise"] in {True, False, "insufficient"} for row in ledger["records"])
    assert any(row["redistribution_above_noise"] is True for row in ledger["records"])
