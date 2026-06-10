from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section7_consumer_compat as compat  # noqa: E402


def test_build_report_all_pass_minimal_payloads() -> None:
    payload = compat.build_report(
        section1_inventory_payload={
            "schema_id": "telemetry_key_inventory_v1",
            "n_run_rows": 1,
            "required_key_missing_by_run": [],
        },
        section2_runner_audit_payload={
            "schema_id": "v21_section2_runner_audit_v1",
            "hard_checks": {"required_entrypoints_parametric_hard_check_pass": True},
        },
        routeb_evaluability_payload={
            "schema_id": "v20_dt_collapse_routeb_evaluability_report_v1",
            "key_findings": {"cell1_routeb_informative": True, "cell4_routeb_informative": True},
        },
        routeb_window_stability_payload={
            "schema_id": "v20_dt_collapse_routeb_window_stability_v1",
            "key_findings": {"routeb_local_window_stability_pass": True},
        },
        meta_synthesis_payload={
            "schema_id": "v20_dt_collapse_meta_synthesis_v1",
            "section11_checks": {"cross_branch_transition_hard_check_pass": True},
        },
        confidence_payload={
            "schema_id": "v20_dt_collapse_confidence_layer_v1",
            "summary": {"computed_pair_count": 4},
        },
        context_payload={
            "schema_id": "v21_dt_collapse_context_index_witness_v1",
            "summary": {"status": "computed", "computed_cell_count": 3},
        },
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["consumed_shape_contract_hard_check_pass"] is True
    assert payload["summary"]["section7_computed_pair_count"] == 4
    assert payload["consumed_shape_contract"]["shape_checks"]["all_pass"] is True
    assert payload["local_allowances"]["allowance_scope"] == "section7_context_consumer_compat_only"
    assert payload["interpretation_scope"]["level"] == "A"
    assert payload["interpretation_scope"]["target"] == 1


def test_build_report_fails_when_section1_missing_rows() -> None:
    payload = compat.build_report(
        section1_inventory_payload={
            "schema_id": "telemetry_key_inventory_v1",
            "n_run_rows": 0,
            "required_key_missing_by_run": [],
        },
        section2_runner_audit_payload={
            "schema_id": "v21_section2_runner_audit_v1",
            "hard_checks": {"required_entrypoints_parametric_hard_check_pass": True},
        },
        routeb_evaluability_payload={
            "schema_id": "v20_dt_collapse_routeb_evaluability_report_v1",
            "key_findings": {"cell1_routeb_informative": True, "cell4_routeb_informative": True},
        },
        routeb_window_stability_payload={
            "schema_id": "v20_dt_collapse_routeb_window_stability_v1",
            "key_findings": {"routeb_local_window_stability_pass": True},
        },
        meta_synthesis_payload={
            "schema_id": "v20_dt_collapse_meta_synthesis_v1",
            "section11_checks": {"cross_branch_transition_hard_check_pass": True},
        },
        confidence_payload={
            "schema_id": "v20_dt_collapse_confidence_layer_v1",
            "summary": {"computed_pair_count": 4},
        },
        context_payload={
            "schema_id": "dt_collapse_context_index_witness_v1",
            "summary": {"status": "computed", "computed_cell_count": 3},
        },
    )
    assert payload["hard_checks"]["section1_consumer_on_v21_packet_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_on_consumed_shape_type_drift() -> None:
    payload = compat.build_report(
        section1_inventory_payload={
            "schema_id": "telemetry_key_inventory_v1",
            "n_run_rows": 1,
            "required_key_missing_by_run": [],
        },
        section2_runner_audit_payload={
            "schema_id": "v21_section2_runner_audit_v1",
            "hard_checks": {"required_entrypoints_parametric_hard_check_pass": True},
        },
        routeb_evaluability_payload={
            "schema_id": "v20_dt_collapse_routeb_evaluability_report_v1",
            "key_findings": {"cell1_routeb_informative": True, "cell4_routeb_informative": True},
        },
        routeb_window_stability_payload={
            "schema_id": "v20_dt_collapse_routeb_window_stability_v1",
            "key_findings": {"routeb_local_window_stability_pass": True},
        },
        meta_synthesis_payload={
            "schema_id": "v20_dt_collapse_meta_synthesis_v1",
            "section11_checks": {"cross_branch_transition_hard_check_pass": True},
        },
        confidence_payload={
            "schema_id": "v20_dt_collapse_confidence_layer_v1",
            "summary": {"computed_pair_count": "4"},
        },
        context_payload={
            "schema_id": "v21_dt_collapse_context_index_witness_v1",
            "summary": {"status": "computed", "computed_cell_count": 3},
        },
    )
    assert payload["consumed_shape_contract"]["shape_checks"]["all_pass"] is False
    assert payload["hard_checks"]["consumed_shape_contract_hard_check_pass"] is False
    assert payload["hard_checks"]["section7_confidence_layer_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
