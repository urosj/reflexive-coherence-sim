from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import p22_guardrails as guardrails  # noqa: E402


def _valid_contract_payload() -> dict[str, object]:
    return {
        "schema_id": "p22_i0_carryforward_baseline_contract_v1",
        "policy_id": "p22_i0_carryforward_baseline_lock_policy_v1",
        "parity_basis": "p21e_i14_i18_carryforward_locked_v1",
        "contract_scope": {
            "explore_only": True,
            "non_promotion": True,
            "runtime_split_operator_in_scope": False,
            "normal_form_witness_enabled": False,
            "authoritative_fitting_surface": "none",
        },
        "non_override_rule": {
            "appendix_c_may_explain_or_refine": True,
            "appendix_c_may_override_shadow_labels_on_parity_surfaces": False,
        },
        "preserved_surfaces": {
            "topology_witness_schema": "p21e_i11_split_topology_per_step_v1",
            "shadow_partition_labels": list(guardrails.V22_REQUIRED_SHADOW_LABELS),
            "split_block_taxonomy": list(guardrails.V22_REQUIRED_BLOCK_TAXONOMY),
            "minimal_explanatory_bundle": list(guardrails.V22_REQUIRED_MINIMAL_BUNDLE),
        },
        "carry_forward_reasoncode_parity_scope": {
            "phase_a_parity_must_preserve": list(guardrails.V22_REQUIRED_REASONCODE_PARITY_SCOPE)
        },
    }


def test_v22_contract_compat_and_schema_drift_pass() -> None:
    payload = _valid_contract_payload()
    guardrails.assert_v22_contract_compat(payload)
    guardrails.assert_v22_explore_lane_boundary(payload)
    projection = guardrails.build_v22_contract_projection(payload)
    guardrails.assert_v22_schema_drift_compatible(projection=projection)


def test_v22_schema_drift_smoke_detects_parity_basis_drift() -> None:
    projection = guardrails.build_v22_contract_projection(_valid_contract_payload())
    projection["parity_basis"] = "drifted"
    try:
        guardrails.assert_v22_schema_drift_compatible(projection=projection)
    except ValueError as exc:
        assert "parity_basis" in str(exc).lower()
    else:
        raise AssertionError("Expected schema drift guard to fail.")


def test_v22_authoritative_fitting_surface_lock_requires_disagreement_on_mixed() -> None:
    guardrails.assert_v22_authoritative_fitting_surface_lock(
        {
            "normal_form_witness_enabled": False,
            "authoritative_fitting_surface": "none",
            "comparison_surfaces": [],
        }
    )
    try:
        guardrails.assert_v22_authoritative_fitting_surface_lock(
            {
                "normal_form_witness_enabled": True,
                "authoritative_fitting_surface": "smoothed_C",
                "comparison_surfaces": ["phi"],
                "mixed_surface_summary": True,
                "disagreement_field_present": False,
            }
        )
    except ValueError as exc:
        assert "disagreement_field_present" in str(exc)
    else:
        raise AssertionError("Expected mixed-surface lock to fail without disagreement field.")


def test_v22_semantic_witness_and_split_claim_boundary_smokes() -> None:
    guardrails.assert_v22_semantic_witness_lock("Explore-only witness report.")
    guardrails.assert_v22_split_claim_boundary(
        report_text="Explore-only witness report.",
        certification_artifacts_present=False,
    )
    try:
        guardrails.assert_v22_semantic_witness_lock("Formal spark event observed.")
    except ValueError as exc:
        assert "formal split/event language blocked" in str(exc).lower()
    else:
        raise AssertionError("Expected semantic witness lock to fail on formal language.")


def test_v22_synthetic_gate_and_negative_control_smokes() -> None:
    guardrails.assert_v22_synthetic_normal_form_gate(
        {
            "synthetic_harness_present": False,
            "synthetic_harness_passed": False,
            "real_packet_witness_attempted": False,
        }
    )
    try:
        guardrails.assert_v22_synthetic_normal_form_gate(
            {
                "synthetic_harness_present": False,
                "synthetic_harness_passed": False,
                "real_packet_witness_attempted": True,
            }
        )
    except ValueError as exc:
        assert "synthetic normal-form gate failed" in str(exc).lower()
    else:
        raise AssertionError("Expected synthetic gate smoke to fail.")

    guardrails.assert_v22_negative_control_specificity({"false_positive_rate": 0.05})
    try:
        guardrails.assert_v22_negative_control_specificity({"false_positive_rate": 0.20}, max_false_positive_rate=0.10)
    except ValueError as exc:
        assert "negative-control specificity failed" in str(exc).lower()
    else:
        raise AssertionError("Expected negative-control specificity smoke to fail.")


def test_v22_small_compatibility_smoke_suite() -> None:
    sim_v21_source = 'SIM_FAMILY = "v21"\nSPARK_SEMANTICS = "proxy_instability"\nSPLIT_SEMANTICS = "none"\n'
    result = guardrails.run_v22_small_compatibility_smoke_suite(
        contract_payload=_valid_contract_payload(),
        report_text="Explore-only witness report.",
        sim_v21_source_text=sim_v21_source,
        certification_artifacts_present=False,
    )
    assert result["status"] == "ok"
