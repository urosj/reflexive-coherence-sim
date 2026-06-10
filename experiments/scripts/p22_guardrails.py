#!/usr/bin/env python3
"""Paper-22 pre-coding guardrail helpers."""

from __future__ import annotations

from typing import Any, Mapping, Sequence


V22_REQUIRED_SHADOW_LABELS: tuple[str, ...] = (
    "routeb_legible_split_support",
    "interface_replacement_split_adjacent",
    "blocked_split_adjacent",
)

V22_REQUIRED_BLOCK_TAXONOMY: tuple[str, ...] = (
    "split_block_routeb_missing",
    "split_block_window_stability_missing",
    "split_block_front_instability_only",
)

V22_REQUIRED_MINIMAL_BUNDLE: tuple[str, ...] = (
    "spark_neck_width_px_mean",
    "spark_component_count_mean",
    "spark_pinch_score_mean",
    "spark_largest_component_fraction_mean",
)

V22_REQUIRED_REASONCODE_PARITY_SCOPE: tuple[str, ...] = (
    "headline_shadow_label",
    "split_block_reason_presence",
    "split_block_reason_meaning",
    "fail_closed_outcome_on_mixed_or_partial_evidence",
)

V22_BASELINE_ENVELOPE_EXPECTED: dict[str, Any] = {
    "homeostat_mode": "domain",
    "homeostat_target": "A_active",
    "homeostat_setpoint_policy": "VALUE",
    "homeostat_gain": 0.0005,
    "homeostat_cap": 0.02,
    "homeostat_ema_gamma": 0.02,
    "homeostat_source_balance": "global",
    "homeostat_source_shape": "mask_high",
    "closure_mode": "soft",
    "domain_mode": "adaptive",
    "nonlocal_mode": "on",
    "domain_adapt_interval": 3,
    "domain_adapt_strength": 0.30,
    "spark_proxy_direct_force_scale": 0.05,
    "spark_softness": 0.08,
    "spark_threshold_base": 0.50,
    "spark_threshold_closure_slope": 0.35,
    "metric_blend": 0.05,
    "k_iso_eps": 0.001,
}

V22_BASELINE_PACKET_SHAPE_EXPECTED: dict[str, Any] = {
    "nx": 512,
    "ny": 512,
    "dx": 0.1,
    "seed": 1,
    "storage_mode": "disk",
    "headless_steps": 700,
    "snapshot_interval": 100,
}

V22_FORMAL_SPLIT_BLOCKLIST: tuple[str, ...] = (
    "formal spark",
    "spark event",
    "basin-birth",
    "basin birth",
    "attractor-count",
    "attractor count",
    "certified split",
)

V22_RETROFIT_BLOCKLIST: tuple[str, ...] = (
    "critical_spark_candidate",
    "normal_form_fit",
    "predicted_daughters",
    "appendix_c_predicted_daughters",
)

V22_REQUIRED_CONTRACT_SCOPE_BOOL_KEYS: tuple[str, ...] = (
    "explore_only",
    "non_promotion",
    "runtime_split_operator_in_scope",
    "normal_form_witness_enabled",
)

V22_REQUIRED_CONTRACT_SCOPE_VALUES: dict[str, Any] = {
    "explore_only": True,
    "non_promotion": True,
    "runtime_split_operator_in_scope": False,
    "normal_form_witness_enabled": False,
    "authoritative_fitting_surface": "none",
}

V22_REQUIRED_NON_OVERRIDE_VALUES: dict[str, bool] = {
    "appendix_c_may_explain_or_refine": True,
    "appendix_c_may_override_shadow_labels_on_parity_surfaces": False,
}


def _sorted_unique_strings(values: Sequence[str]) -> tuple[str, ...]:
    return tuple(sorted({str(x).strip() for x in values if str(x).strip()}))


def assert_v22_sim_source_identity_boundary(sim_source_text: str) -> None:
    source = str(sim_source_text or "")
    required_tokens = (
        'SIM_FAMILY = "v22"',
        'SIM_VERSION = "v22"',
        'PARENT_SIM_FAMILY = "v21"',
        'SPARK_SEMANTICS = "proxy_instability"',
        'SPLIT_SEMANTICS = "none"',
        '"spark_semantics": SPARK_SEMANTICS',
        '"split_semantics": SPLIT_SEMANTICS',
        '"shadow_split_semantics":',
    )
    missing = [token for token in required_tokens if token not in source]
    if missing:
        raise ValueError(f"v22 sim identity boundary smoke failed; missing tokens: {missing}")


def assert_v22_no_v21_retrofit(sim_v21_source_text: str) -> None:
    lowered = str(sim_v21_source_text or "").lower()
    found = [token for token in V22_RETROFIT_BLOCKLIST if token.lower() in lowered]
    if found:
        raise ValueError(f"v22 no-retrofit smoke failed: v21 source contains v22 witness tokens: {found}")


def assert_v22_shadow_semantic_parity_labels(labels: Sequence[str]) -> None:
    observed = _sorted_unique_strings(labels)
    required = tuple(sorted(V22_REQUIRED_SHADOW_LABELS))
    if observed != required:
        raise ValueError(f"Shadow semantic parity failed: observed={observed} required={required}")


def assert_v22_block_taxonomy_parity(block_taxonomy: Sequence[str]) -> None:
    observed = _sorted_unique_strings(block_taxonomy)
    required = tuple(sorted(V22_REQUIRED_BLOCK_TAXONOMY))
    if observed != required:
        raise ValueError(f"Block taxonomy parity failed: observed={observed} required={required}")


def assert_v22_topology_bundle_parity(bundle_fields: Sequence[str]) -> None:
    observed = _sorted_unique_strings(bundle_fields)
    required = tuple(sorted(V22_REQUIRED_MINIMAL_BUNDLE))
    if observed != required:
        raise ValueError(f"Topology bundle parity failed: observed={observed} required={required}")


def assert_v22_reasoncode_parity_scope(scope_fields: Sequence[str]) -> None:
    observed = _sorted_unique_strings(scope_fields)
    required = tuple(sorted(V22_REQUIRED_REASONCODE_PARITY_SCOPE))
    if observed != required:
        raise ValueError(f"Reason-code parity scope mismatch: observed={observed} required={required}")


def assert_v22_explore_lane_boundary(contract_payload: Mapping[str, Any]) -> None:
    scope = contract_payload.get("contract_scope")
    if not isinstance(scope, Mapping):
        raise ValueError("Explore-lane boundary smoke failed: contract_scope is required.")
    for key in V22_REQUIRED_CONTRACT_SCOPE_BOOL_KEYS:
        if key not in scope:
            raise ValueError(f"Explore-lane boundary smoke failed: missing contract_scope.{key}")
    for key, expected in V22_REQUIRED_CONTRACT_SCOPE_VALUES.items():
        observed = scope.get(key)
        if observed != expected:
            raise ValueError(
                "Explore-lane boundary smoke failed: "
                f"contract_scope.{key} expected={expected!r} observed={observed!r}"
            )
    non_override = contract_payload.get("non_override_rule")
    if not isinstance(non_override, Mapping):
        raise ValueError("Explore-lane boundary smoke failed: non_override_rule is required.")
    for key, expected in V22_REQUIRED_NON_OVERRIDE_VALUES.items():
        observed = non_override.get(key)
        if observed != expected:
            raise ValueError(
                "Explore-lane boundary smoke failed: "
                f"non_override_rule.{key} expected={expected!r} observed={observed!r}"
            )


def assert_v22_contract_compat(contract_payload: Mapping[str, Any]) -> None:
    preserved = contract_payload.get("preserved_surfaces")
    if not isinstance(preserved, Mapping):
        raise ValueError("Contract-compat smoke failed: preserved_surfaces is required.")
    topology_schema = str(preserved.get("topology_witness_schema") or "").strip()
    if not topology_schema:
        raise ValueError("Contract-compat smoke failed: preserved_surfaces.topology_witness_schema is required.")
    labels = preserved.get("shadow_partition_labels")
    taxonomy = preserved.get("split_block_taxonomy")
    bundle = preserved.get("minimal_explanatory_bundle")
    if not isinstance(labels, Sequence) or isinstance(labels, (str, bytes)):
        raise ValueError("Contract-compat smoke failed: shadow_partition_labels must be a list.")
    if not isinstance(taxonomy, Sequence) or isinstance(taxonomy, (str, bytes)):
        raise ValueError("Contract-compat smoke failed: split_block_taxonomy must be a list.")
    if not isinstance(bundle, Sequence) or isinstance(bundle, (str, bytes)):
        raise ValueError("Contract-compat smoke failed: minimal_explanatory_bundle must be a list.")
    assert_v22_shadow_semantic_parity_labels([str(x) for x in labels])
    assert_v22_block_taxonomy_parity([str(x) for x in taxonomy])
    assert_v22_topology_bundle_parity([str(x) for x in bundle])

    reason_scope = contract_payload.get("carry_forward_reasoncode_parity_scope")
    if not isinstance(reason_scope, Mapping):
        raise ValueError("Contract-compat smoke failed: carry_forward_reasoncode_parity_scope is required.")
    fields = reason_scope.get("phase_a_parity_must_preserve")
    if not isinstance(fields, Sequence) or isinstance(fields, (str, bytes)):
        raise ValueError(
            "Contract-compat smoke failed: carry_forward_reasoncode_parity_scope.phase_a_parity_must_preserve "
            "must be a list."
        )
    assert_v22_reasoncode_parity_scope([str(x) for x in fields])


def assert_v22_baseline_envelope_lock(contract_payload: Mapping[str, Any]) -> None:
    lock = contract_payload.get("baseline_envelope_lock")
    if not isinstance(lock, Mapping):
        raise ValueError("Baseline envelope lock is required: baseline_envelope_lock missing.")
    envelope = lock.get("envelope_fields")
    if not isinstance(envelope, Mapping):
        raise ValueError("Baseline envelope lock invalid: envelope_fields missing.")
    packet_shape = lock.get("baseline_packet_shape")
    if not isinstance(packet_shape, Mapping):
        raise ValueError("Baseline envelope lock invalid: baseline_packet_shape missing.")

    for key, expected in V22_BASELINE_ENVELOPE_EXPECTED.items():
        observed = envelope.get(key)
        if isinstance(expected, float):
            if observed is None or abs(float(observed) - expected) > 1e-12:
                raise ValueError(
                    "Baseline envelope lock mismatch: "
                    f"envelope_fields.{key} expected={expected!r} observed={observed!r}"
                )
            continue
        if observed != expected:
            raise ValueError(
                "Baseline envelope lock mismatch: "
                f"envelope_fields.{key} expected={expected!r} observed={observed!r}"
            )

    for key, expected in V22_BASELINE_PACKET_SHAPE_EXPECTED.items():
        observed = packet_shape.get(key)
        if isinstance(expected, float):
            if observed is None or abs(float(observed) - expected) > 1e-12:
                raise ValueError(
                    "Baseline packet-shape lock mismatch: "
                    f"baseline_packet_shape.{key} expected={expected!r} observed={observed!r}"
                )
            continue
        if observed != expected:
            raise ValueError(
                "Baseline packet-shape lock mismatch: "
                f"baseline_packet_shape.{key} expected={expected!r} observed={observed!r}"
            )


def build_v22_contract_projection(contract_payload: Mapping[str, Any]) -> dict[str, Any]:
    preserved = contract_payload.get("preserved_surfaces")
    scope = contract_payload.get("contract_scope")
    reason_scope = contract_payload.get("carry_forward_reasoncode_parity_scope")
    if not isinstance(preserved, Mapping) or not isinstance(scope, Mapping) or not isinstance(reason_scope, Mapping):
        raise ValueError("Contract projection requires preserved_surfaces, contract_scope, and reasoncode scope.")
    fields = reason_scope.get("phase_a_parity_must_preserve")
    if not isinstance(fields, Sequence) or isinstance(fields, (str, bytes)):
        raise ValueError("phase_a_parity_must_preserve must be a list.")
    projection = {
        "schema_id": str(contract_payload.get("schema_id") or ""),
        "policy_id": str(contract_payload.get("policy_id") or ""),
        "parity_basis": str(contract_payload.get("parity_basis") or ""),
        "topology_witness_schema": str(preserved.get("topology_witness_schema") or ""),
        "shadow_partition_labels": list(_sorted_unique_strings([str(x) for x in preserved.get("shadow_partition_labels", [])])),
        "split_block_taxonomy": list(_sorted_unique_strings([str(x) for x in preserved.get("split_block_taxonomy", [])])),
        "minimal_explanatory_bundle": list(
            _sorted_unique_strings([str(x) for x in preserved.get("minimal_explanatory_bundle", [])])
        ),
        "reasoncode_parity_scope": list(_sorted_unique_strings([str(x) for x in fields])),
        "contract_scope": {
            key: scope.get(key)
            for key in (
                "explore_only",
                "non_promotion",
                "runtime_split_operator_in_scope",
                "normal_form_witness_enabled",
                "authoritative_fitting_surface",
            )
        },
    }
    return projection


def assert_v22_schema_drift_compatible(*, projection: Mapping[str, Any]) -> None:
    schema_id = str(projection.get("schema_id") or "")
    if schema_id != "p22_i0_carryforward_baseline_contract_v1":
        raise ValueError(
            "Schema drift on contract schema_id: "
            f"expected='p22_i0_carryforward_baseline_contract_v1' observed={schema_id!r}"
        )
    parity_basis = str(projection.get("parity_basis") or "")
    if parity_basis != "p21e_i14_i18_carryforward_locked_v1":
        raise ValueError(
            "Schema drift on parity_basis: "
            f"expected='p21e_i14_i18_carryforward_locked_v1' observed={parity_basis!r}"
        )
    topology = str(projection.get("topology_witness_schema") or "")
    if topology != "p21e_i11_split_topology_per_step_v1":
        raise ValueError(
            "Schema drift on topology_witness_schema: "
            f"expected='p21e_i11_split_topology_per_step_v1' observed={topology!r}"
        )

    assert_v22_shadow_semantic_parity_labels([str(x) for x in projection.get("shadow_partition_labels", [])])
    assert_v22_block_taxonomy_parity([str(x) for x in projection.get("split_block_taxonomy", [])])
    assert_v22_topology_bundle_parity([str(x) for x in projection.get("minimal_explanatory_bundle", [])])
    assert_v22_reasoncode_parity_scope([str(x) for x in projection.get("reasoncode_parity_scope", [])])

    scope = projection.get("contract_scope")
    if not isinstance(scope, Mapping):
        raise ValueError("Schema drift on contract_scope: mapping required.")
    for key, expected in V22_REQUIRED_CONTRACT_SCOPE_VALUES.items():
        observed = scope.get(key)
        if observed != expected:
            raise ValueError(
                "Schema drift on contract_scope values: "
                f"{key} expected={expected!r} observed={observed!r}"
            )


def assert_v22_authoritative_fitting_surface_lock(payload: Mapping[str, Any]) -> None:
    enabled = bool(payload.get("normal_form_witness_enabled"))
    authoritative = str(payload.get("authoritative_fitting_surface") or "").strip()
    comparison = payload.get("comparison_surfaces") or []
    if not isinstance(comparison, list):
        raise ValueError("comparison_surfaces must be a list when present")

    if not enabled:
        if authoritative != "none":
            raise ValueError(
                f"authoritative_fitting_surface must be 'none' when witness is disabled, observed={authoritative!r}"
            )
        if comparison:
            raise ValueError("comparison_surfaces must be empty when witness is disabled")
        return

    if not authoritative or authoritative == "none":
        raise ValueError("authoritative_fitting_surface must be explicitly set when witness is enabled")
    if authoritative in comparison:
        raise ValueError("authoritative_fitting_surface cannot also appear in comparison_surfaces")

    mixed = bool(payload.get("mixed_surface_summary"))
    if mixed and not bool(payload.get("disagreement_field_present")):
        raise ValueError("mixed_surface_summary requires disagreement_field_present=true")


def assert_v22_effective_surface_faithfulness(payload: Mapping[str, Any]) -> None:
    required_true_keys = (
        "dt_routeb_aligned",
        "topology_bundle_aligned",
        "shadow_partition_aligned",
    )
    missing = [k for k in required_true_keys if k not in payload]
    if missing:
        raise ValueError(f"effective-surface faithfulness missing keys: {missing}")
    failed = [k for k in required_true_keys if not bool(payload.get(k))]
    if failed:
        raise ValueError(f"effective-surface faithfulness failed keys: {failed}")


def assert_v22_semantic_witness_lock(report_text: str) -> None:
    lowered = str(report_text or "").lower()
    for token in V22_FORMAL_SPLIT_BLOCKLIST:
        if token in lowered:
            raise ValueError(f"Formal split/event language blocked without certification: {token!r}")


def assert_v22_split_claim_boundary(*, report_text: str, certification_artifacts_present: bool) -> None:
    lowered = str(report_text or "").lower()
    mentions_claim = any(token in lowered for token in V22_FORMAL_SPLIT_BLOCKLIST)
    if mentions_claim and not certification_artifacts_present:
        raise ValueError("Split-claim boundary violation: certification artifacts are required.")


def assert_v22_synthetic_normal_form_gate(payload: Mapping[str, Any]) -> None:
    harness_present = bool(payload.get("synthetic_harness_present"))
    harness_passed = bool(payload.get("synthetic_harness_passed"))
    real_attempted = bool(payload.get("real_packet_witness_attempted"))
    if real_attempted and not (harness_present and harness_passed):
        raise ValueError(
            "Synthetic normal-form gate failed: real packet witness attempted before synthetic harness pass."
        )


def assert_v22_negative_control_specificity(
    payload: Mapping[str, Any], *, max_false_positive_rate: float = 0.10
) -> None:
    fpr = float(payload.get("false_positive_rate") or 0.0)
    if fpr > float(max_false_positive_rate):
        raise ValueError(
            "Negative-control specificity failed: "
            f"false_positive_rate={fpr:.6f} > max={float(max_false_positive_rate):.6f}"
        )


def run_v22_small_compatibility_smoke_suite(
    *,
    contract_payload: Mapping[str, Any],
    report_text: str,
    sim_v21_source_text: str,
    certification_artifacts_present: bool = False,
) -> dict[str, Any]:
    assert_v22_contract_compat(contract_payload)
    assert_v22_explore_lane_boundary(contract_payload)
    projection = build_v22_contract_projection(contract_payload)
    assert_v22_schema_drift_compatible(projection=projection)
    assert_v22_no_v21_retrofit(sim_v21_source_text)
    assert_v22_semantic_witness_lock(report_text)
    assert_v22_split_claim_boundary(
        report_text=report_text,
        certification_artifacts_present=certification_artifacts_present,
    )
    return {
        "schema_id": "p22_small_compatibility_smoke_suite_v1",
        "status": "ok",
        "checks": [
            "v22_contract_compat_smoke",
            "v22_explore_lane_boundary_smoke",
            "v22_schema_drift_smoke",
            "v22_no_v21_retrofit_smoke",
            "v22_semantic_witness_lock_smoke",
            "v22_split_claim_boundary_smoke",
        ],
    }
