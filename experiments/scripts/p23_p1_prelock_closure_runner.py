#!/usr/bin/env python3
"""P23 pre-P1 lock closure runner.

This runner validates that the pre-P1 lock layer is fully pinned before P1
basin-observer implementation starts:

1. semantic boundary lock,
2. surface + basin detector lock,
3. primitive ontology lock.
4. shape taxonomy lock.
5. theory-to-code bridge lock.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from p23_lib import (
    canonical_hash,
    ensure_output_root,
    now_utc_iso,
    read_json,
    rel,
    resolve_from_root,
    sha256_path,
    write_json,
    write_text,
)

OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p23_p1_prelock_closure_summary_v1"
RUNNER_POLICY_ID = "p23_p1_prelock_closure_runner_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S002-p1-prelock-closure-2026-03-25-r1"
DEFAULT_SEMANTIC_LOCK_PATH = (
    "experiments/policies/p23/basin_split/p23_semantic_boundary_lock_v1.json"
)
DEFAULT_SURFACE_LOCK_PATH = (
    "experiments/policies/p23/basin_split/p23_surface_detector_lock_v1.json"
)
DEFAULT_PRIMITIVE_LOCK_PATH = (
    "experiments/policies/p23/basin_split/p23_primitive_ontology_lock_v1.json"
)
DEFAULT_SHAPE_LOCK_PATH = (
    "experiments/policies/p23/basin_split/p23_shape_taxonomy_lock_v1.json"
)
DEFAULT_BRIDGE_LOCK_PATH = (
    "experiments/policies/p23/basin_split/p23_theory_bridge_lock_v1.json"
)
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--semantic-lock-path", default=DEFAULT_SEMANTIC_LOCK_PATH)
    parser.add_argument("--surface-lock-path", default=DEFAULT_SURFACE_LOCK_PATH)
    parser.add_argument("--primitive-lock-path", default=DEFAULT_PRIMITIVE_LOCK_PATH)
    parser.add_argument("--shape-lock-path", default=DEFAULT_SHAPE_LOCK_PATH)
    parser.add_argument("--bridge-lock-path", default=DEFAULT_BRIDGE_LOCK_PATH)
    parser.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    parser.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    parser.add_argument(
        "--compare-prelock-plan-path",
        default="",
        help="Optional prior p23_p1_prelock_plan_v1.json for determinism comparison.",
    )
    parser.add_argument("--claim-lane", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _require_fields(payload: dict[str, Any], required: list[str], ctx: str) -> None:
    missing = [k for k in required if k not in payload]
    if missing:
        raise ValueError(f"Missing required fields in {ctx}: {', '.join(missing)}")


def _summary_markdown(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P23 P1 Pre-Lock Closure Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- prelock_plan_hash: `{payload['prelock_plan_hash']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Frozen Fields",
        "",
    ]
    for key, value in payload["frozen_fields"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Checks", ""])
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def _scope_prelock_ok(scope: Any) -> bool:
    if not isinstance(scope, dict):
        return False
    return (
        bool(scope.get("explore_only")) is True
        and bool(scope.get("non_promotion")) is True
        and str(scope.get("phase") or "") == "p23_pre_p1_lock"
    )


def main() -> None:
    args = parse_args()
    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    semantic_lock_path = resolve_from_root(args.semantic_lock_path)
    surface_lock_path = resolve_from_root(args.surface_lock_path)
    primitive_lock_path = resolve_from_root(args.primitive_lock_path)
    shape_lock_path = resolve_from_root(args.shape_lock_path)
    bridge_lock_path = resolve_from_root(args.bridge_lock_path)
    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)

    semantic_lock = read_json(semantic_lock_path)
    surface_lock = read_json(surface_lock_path)
    primitive_lock = read_json(primitive_lock_path)
    shape_lock = read_json(shape_lock_path)
    bridge_lock = read_json(bridge_lock_path)
    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)

    _require_fields(semantic_lock, ["schema_id", "policy_id", "scope"], "semantic_lock")
    _require_fields(surface_lock, ["schema_id", "policy_id", "scope"], "surface_lock")
    _require_fields(primitive_lock, ["schema_id", "policy_id", "scope"], "primitive_lock")
    _require_fields(shape_lock, ["schema_id", "policy_id", "scope"], "shape_lock")
    _require_fields(bridge_lock, ["schema_id", "policy_id", "scope"], "bridge_lock")
    _require_fields(policy_ids, ["schema_id", "policy_id", "p23_policy_ids"], "policy_ids")
    _require_fields(policy_bundle, ["schema_id", "policy_id", "scope"], "policy_bundle")

    claim_lane_requested = bool(args.claim_lane)
    if claim_lane_requested:
        raise ValueError("Claim-lane execution is forbidden for P23 pre-P1 lock closure")

    pids = policy_ids["p23_policy_ids"]

    frozen_fields = {
        "semantic_boundary_policy_id": str(semantic_lock.get("policy_id") or ""),
        "analysis_surface_policy_id": str(
            (
                (surface_lock.get("analysis_surface_contract") or {}).get(
                    "analysis_surface_policy_id"
                )
            )
            or ""
        ),
        "hessian_surface_id": str(
            ((surface_lock.get("hessian_surface_contract") or {}).get("hessian_surface_id")) or ""
        ),
        "basin_detector_policy_id": str(
            ((surface_lock.get("basin_detector_contract") or {}).get("basin_detector_policy_id"))
            or ""
        ),
        "primitive_hierarchy_semantics_id": str(primitive_lock.get("policy_id") or ""),
        "shape_taxonomy_lock_policy_id": str(shape_lock.get("policy_id") or ""),
        "shape_taxonomy_policy_id": str(shape_lock.get("shape_taxonomy_policy_id") or ""),
        "theory_bridge_lock_policy_id": str(bridge_lock.get("policy_id") or ""),
        "soft_direction_estimator_policy_id": str(
            ((bridge_lock.get("estimator_contract") or {}).get("soft_direction_estimator_policy_id"))
            or ""
        ),
        "normal_form_fit_policy_id": str(
            ((bridge_lock.get("estimator_contract") or {}).get("normal_form_fit_policy_id")) or ""
        ),
        "daughter_prediction_policy_id": str(
            ((bridge_lock.get("estimator_contract") or {}).get("daughter_prediction_policy_id"))
            or ""
        ),
        "observed_daughter_representative_policy_id": str(
            (
                (bridge_lock.get("observed_daughter_contract") or {}).get(
                    "observed_daughter_representative_policy_id"
                )
            )
            or ""
        ),
        "localization_error_policy_id": str(
            ((bridge_lock.get("observed_daughter_contract") or {}).get("localization_error_policy_id"))
            or ""
        ),
        "bridge_persistence_remerge_policy_id": str(
            (
                (bridge_lock.get("observed_daughter_contract") or {}).get(
                    "persistence_remerge_policy_id"
                )
            )
            or ""
        ),
        "component_lineage_match_policy_id": str(
            (
                (primitive_lock.get("lineage_matching_contract") or {}).get(
                    "component_lineage_match_policy_id"
                )
            )
            or ""
        ),
        "basin_region_lineage_match_policy_id": str(
            (
                (primitive_lock.get("lineage_matching_contract") or {}).get(
                    "basin_region_lineage_match_policy_id"
                )
            )
            or ""
        ),
    }

    semantic_decision_contract = semantic_lock.get("decision_contract") or {}
    semantic_allowed = semantic_decision_contract.get("allowed_level_decisions") or []
    semantic_boundary_fields_locked = (
        "level_c_supported_explore_only" in semantic_allowed
        and bool(semantic_decision_contract.get("level_c_requires_p23_evidence_channels")) is True
        and bool(
            semantic_decision_contract.get("p22_split_execution_alone_cannot_certify_level_c")
        )
        is True
        and bool(
            ((semantic_lock.get("level_boundary") or {}).get("silent_escalation_forbidden"))
        )
        is True
    )

    surface_analysis_id = (surface_lock.get("analysis_surface_contract") or {}).get(
        "analysis_surface_policy_id"
    )
    surface_hessian_id = (surface_lock.get("hessian_surface_contract") or {}).get("hessian_surface_id")
    surface_detector_id = (surface_lock.get("basin_detector_contract") or {}).get(
        "basin_detector_policy_id"
    )
    surface_detector_ids_locked = (
        str(surface_analysis_id or "") == str(pids.get("p23_analysis_surface_policy_id") or "")
        and str(surface_hessian_id or "") == str(pids.get("p23_hessian_surface_id") or "")
        and str(surface_detector_id or "") == str(pids.get("p23_basin_detector_policy_id") or "")
    )

    primitive_hierarchy = (primitive_lock.get("primitive_hierarchy_contract") or {}).get(
        "ordered_objects"
    ) or []
    bundle_hierarchy = (policy_bundle.get("primitive_ontology_contract") or {}).get("ordered_objects") or []
    primitive_hierarchy_semantics_locked = (
        isinstance(primitive_hierarchy, list)
        and len(primitive_hierarchy) > 0
        and primitive_hierarchy == bundle_hierarchy
        and bool(
            ((primitive_lock.get("primitive_hierarchy_contract") or {}).get("ontology_order_strict"))
        )
        is True
    )

    primitive_component_lineage_id = (primitive_lock.get("lineage_matching_contract") or {}).get(
        "component_lineage_match_policy_id"
    )
    primitive_basin_lineage_id = (primitive_lock.get("lineage_matching_contract") or {}).get(
        "basin_region_lineage_match_policy_id"
    )
    bundle_component_lineage_id = (
        (policy_bundle.get("lineage_matching_contract") or {}).get(
            "p23_component_lineage_match_policy_id"
        )
    )
    bundle_basin_lineage_id = (
        (policy_bundle.get("lineage_matching_contract") or {}).get(
            "p23_basin_region_lineage_match_policy_id"
        )
    )
    lineage_matching_policy_ids_locked = (
        str(primitive_component_lineage_id or "")
        == str(pids.get("p23_component_lineage_match_policy_id") or "")
        and str(primitive_basin_lineage_id or "")
        == str(pids.get("p23_basin_region_lineage_match_policy_id") or "")
        and str(primitive_component_lineage_id or "") == str(bundle_component_lineage_id or "")
        and str(primitive_basin_lineage_id or "") == str(bundle_basin_lineage_id or "")
    )

    expected_shape_classes = [
        "single_basin_compact",
        "single_basin_rough",
        "connected_multi_center_basin",
        "subbasin_cluster_within_single_support",
        "connected_two_lobe",
        "necked_preseparation",
        "two_basin_separated_transient",
        "two_basin_separated_persistent",
        "persistent_with_remerge_late",
    ]
    shape_classes = shape_lock.get("authoritative_shape_classes") or []
    shape_classes_locked = isinstance(shape_classes, list) and list(shape_classes) == expected_shape_classes
    shape_progression_contract = shape_lock.get("morphology_progression_contract") or {}
    shape_interpretation_contract = shape_lock.get("interpretation_constraints") or {}
    bundle_shape_contract = policy_bundle.get("shape_taxonomy_lock_contract") or {}
    shape_taxonomy_constraints_locked = (
        bool(
            shape_progression_contract.get(
                "direct_jump_to_two_basin_separated_persistent_requires_transient_or_direct_event"
            )
        )
        is True
        and bool(shape_progression_contract.get("direct_separation_event_policy_required")) is True
        and bool(shape_interpretation_contract.get("below_two_basin_separated_persistent_not_level_c"))
        is True
        and bool(shape_interpretation_contract.get("persistent_with_remerge_late_not_level_c_by_default"))
        is True
        and bool(shape_interpretation_contract.get("shape_labels_non_certifying")) is True
        and shape_classes == (bundle_shape_contract.get("required_shape_classes") or [])
    )
    shape_taxonomy_non_certifying_locked = (
        bool(shape_interpretation_contract.get("shape_labels_non_certifying")) is True
        and bool(bundle_shape_contract.get("shape_labels_non_certifying")) is True
        and str(shape_lock.get("shape_taxonomy_policy_id") or "")
        == str(pids.get("p23_shape_taxonomy_policy_id") or "")
        and str(shape_lock.get("policy_id") or "")
        == str(pids.get("p23_shape_taxonomy_lock_policy_id") or "")
        and str((policy_bundle.get("shape_and_identity_contract") or {}).get("p23_shape_taxonomy_lock_policy_id") or "")
        == str(pids.get("p23_shape_taxonomy_lock_policy_id") or "")
    )

    bridge_estimator_contract = bridge_lock.get("estimator_contract") or {}
    bridge_observed_contract = bridge_lock.get("observed_daughter_contract") or {}
    bridge_determinism_contract = bridge_lock.get("determinism_contract") or {}
    bridge_diagnostic_boundary = bridge_lock.get("diagnostic_boundary") or {}
    bundle_bridge_contract = policy_bundle.get("theory_bridge_contract") or {}
    theory_bridge_policy_ids_locked = (
        str(bridge_lock.get("policy_id") or "")
        == str(pids.get("p23_theory_bridge_lock_policy_id") or "")
        and str(bridge_estimator_contract.get("x_s_selector_policy_id") or "")
        == str(pids.get("p23_xs_selector_policy_id") or "")
        and str(bridge_estimator_contract.get("hessian_surface_id") or "")
        == str(pids.get("p23_hessian_surface_id") or "")
        and str(bridge_estimator_contract.get("hessian_neighborhood_policy_id") or "")
        == str(pids.get("p23_hessian_neighborhood_policy_id") or "")
        and str(bridge_estimator_contract.get("soft_direction_estimator_policy_id") or "")
        == str(pids.get("p23_soft_direction_estimator_policy_id") or "")
        and str(bridge_estimator_contract.get("normal_form_fit_policy_id") or "")
        == str(pids.get("p23_normal_form_fit_policy_id") or "")
        and str(bridge_estimator_contract.get("daughter_prediction_policy_id") or "")
        == str(pids.get("p23_daughter_prediction_policy_id") or "")
        and str(bridge_observed_contract.get("observed_daughter_representative_policy_id") or "")
        == str(pids.get("p23_observed_daughter_representative_policy_id") or "")
        and str(bridge_observed_contract.get("localization_error_policy_id") or "")
        == str(pids.get("p23_localization_error_policy_id") or "")
        and str(bridge_observed_contract.get("persistence_remerge_policy_id") or "")
        == str(pids.get("p23_bridge_persistence_remerge_policy_id") or "")
        and str(bundle_bridge_contract.get("p23_theory_bridge_lock_policy_id") or "")
        == str(pids.get("p23_theory_bridge_lock_policy_id") or "")
    )
    theory_bridge_determinism_locked = (
        bool(bridge_determinism_contract.get("deterministic_reproduction_required")) is True
        and bool(bridge_determinism_contract.get("matched_rerun_required")) is True
        and bool(bundle_bridge_contract.get("deterministic_reproduction_required")) is True
    )
    theory_bridge_diagnostic_only_locked = (
        bool(bridge_diagnostic_boundary.get("bridge_layer_diagnostic_only")) is True
        and bool(bridge_diagnostic_boundary.get("runtime_mutation_gate_forbidden")) is True
        and bool(bundle_bridge_contract.get("bridge_layer_diagnostic_only")) is True
        and bool(bundle_bridge_contract.get("runtime_mutation_gate_forbidden")) is True
    )

    cross_lock_consistency_pass = (
        str(surface_analysis_id or "")
        == str(
            ((primitive_lock.get("analysis_surface_contract") or {}).get("analysis_surface_policy_id"))
            or ""
        )
        and str(surface_hessian_id or "")
        == str((policy_bundle.get("effective_surface_contract") or {}).get("p23_hessian_surface_id") or "")
        and str(surface_detector_id or "")
        == str((policy_bundle.get("basin_detector_contract") or {}).get("p23_basin_detector_policy_id") or "")
        and str(
            ((primitive_lock.get("representative_point_contract") or {}).get(
                "representative_point_policy_id"
            ))
            or ""
        )
        == str(pids.get("p23_representative_point_policy_id") or "")
        and str(
            ((primitive_lock.get("xs_selector_contract") or {}).get("x_s_selector_policy_id")) or ""
        )
        == str(pids.get("p23_xs_selector_policy_id") or "")
        and str(shape_lock.get("shape_taxonomy_policy_id") or "")
        == str((policy_bundle.get("shape_and_identity_contract") or {}).get("p23_shape_taxonomy_policy_id") or "")
        and str(bridge_estimator_contract.get("x_s_selector_policy_id") or "")
        == str((policy_bundle.get("xs_selector_contract") or {}).get("p23_xs_selector_policy_id") or "")
        and str(bridge_observed_contract.get("observed_daughter_representative_policy_id") or "")
        == str(pids.get("p23_representative_point_policy_id") or "")
        and bool(bridge_observed_contract.get("use_same_canonical_representative_policy_as_p1_p4"))
        is True
    )

    scope_explore_only_non_promotion = (
        _scope_prelock_ok(semantic_lock.get("scope"))
        and _scope_prelock_ok(surface_lock.get("scope"))
        and _scope_prelock_ok(primitive_lock.get("scope"))
        and _scope_prelock_ok(shape_lock.get("scope"))
        and _scope_prelock_ok(bridge_lock.get("scope"))
        and _scope_prelock_ok(policy_bundle.get("scope"))
        and bool((policy_ids.get("scope") or {}).get("explore_only")) is True
        and bool((policy_ids.get("scope") or {}).get("non_promotion")) is True
    )

    prelock_plan_hash_payload = {
        "schema_id": "p23_p1_prelock_plan_v1",
        "policy_id": RUNNER_POLICY_ID,
        "semantic_lock_sha256": sha256_path(semantic_lock_path),
        "surface_lock_sha256": sha256_path(surface_lock_path),
        "primitive_lock_sha256": sha256_path(primitive_lock_path),
        "shape_lock_sha256": sha256_path(shape_lock_path),
        "bridge_lock_sha256": sha256_path(bridge_lock_path),
        "policy_ids_sha256": sha256_path(policy_ids_path),
        "policy_bundle_sha256": sha256_path(policy_bundle_path),
        "frozen_fields": frozen_fields,
    }
    prelock_plan_hash = canonical_hash(prelock_plan_hash_payload)
    prelock_plan_hash_stable = prelock_plan_hash == canonical_hash(prelock_plan_hash_payload)

    compare_prelock_plan_hash_match = None
    if args.compare_prelock_plan_path:
        compare_path = resolve_from_root(args.compare_prelock_plan_path)
        if not compare_path.exists():
            raise ValueError(f"--compare-prelock-plan-path not found: {compare_path}")
        compare_payload = read_json(compare_path)
        compare_prelock_plan_hash_match = (
            str(compare_payload.get("prelock_plan_hash") or "") == prelock_plan_hash
        )

    checks: dict[str, Any] = {
        "semantic_boundary_fields_locked": semantic_boundary_fields_locked,
        "surface_detector_ids_locked": surface_detector_ids_locked,
        "primitive_hierarchy_semantics_locked": primitive_hierarchy_semantics_locked,
        "shape_taxonomy_classes_locked": shape_classes_locked,
        "shape_taxonomy_constraints_locked": shape_taxonomy_constraints_locked,
        "shape_taxonomy_non_certifying_locked": shape_taxonomy_non_certifying_locked,
        "theory_bridge_policy_ids_locked": theory_bridge_policy_ids_locked,
        "theory_bridge_determinism_locked": theory_bridge_determinism_locked,
        "theory_bridge_diagnostic_only_locked": theory_bridge_diagnostic_only_locked,
        "lineage_matching_policy_ids_locked": lineage_matching_policy_ids_locked,
        "cross_lock_consistency_pass": cross_lock_consistency_pass,
        "scope_explore_only_non_promotion": scope_explore_only_non_promotion,
        "claim_lane_execution_rejected": not claim_lane_requested,
        "prelock_plan_hash_stable": prelock_plan_hash_stable,
    }
    if compare_prelock_plan_hash_match is not None:
        checks["prelock_plan_hash_matches_prior"] = bool(compare_prelock_plan_hash_match)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    prelock_plan_payload = {
        **prelock_plan_hash_payload,
        "generated_at_utc": now_utc_iso(),
        "prelock_plan_hash": prelock_plan_hash,
    }
    prelock_manifest_payload = {
        "schema_id": "p23_p1_prelock_manifest_v1",
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1_prelock_closure",
        },
        "locks": [
            {
                "kind": "semantic_boundary_lock",
                "path": rel(semantic_lock_path),
                "policy_id": str(semantic_lock.get("policy_id") or ""),
                "sha256": sha256_path(semantic_lock_path),
            },
            {
                "kind": "surface_detector_lock",
                "path": rel(surface_lock_path),
                "policy_id": str(surface_lock.get("policy_id") or ""),
                "sha256": sha256_path(surface_lock_path),
            },
            {
                "kind": "primitive_ontology_lock",
                "path": rel(primitive_lock_path),
                "policy_id": str(primitive_lock.get("policy_id") or ""),
                "sha256": sha256_path(primitive_lock_path),
            },
            {
                "kind": "shape_taxonomy_lock",
                "path": rel(shape_lock_path),
                "policy_id": str(shape_lock.get("policy_id") or ""),
                "sha256": sha256_path(shape_lock_path),
            },
            {
                "kind": "theory_bridge_lock",
                "path": rel(bridge_lock_path),
                "policy_id": str(bridge_lock.get("policy_id") or ""),
                "sha256": sha256_path(bridge_lock_path),
            },
        ],
    }
    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1_prelock_closure",
        },
        "inputs": {
            "semantic_lock_path": rel(semantic_lock_path),
            "semantic_lock_sha256": sha256_path(semantic_lock_path),
            "surface_lock_path": rel(surface_lock_path),
            "surface_lock_sha256": sha256_path(surface_lock_path),
            "primitive_lock_path": rel(primitive_lock_path),
            "primitive_lock_sha256": sha256_path(primitive_lock_path),
            "shape_lock_path": rel(shape_lock_path),
            "shape_lock_sha256": sha256_path(shape_lock_path),
            "bridge_lock_path": rel(bridge_lock_path),
            "bridge_lock_sha256": sha256_path(bridge_lock_path),
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
        },
        "frozen_fields": frozen_fields,
        "prelock_plan_hash": prelock_plan_hash,
        "checks": checks,
    }

    summary_json_path = reports / "p23_p1_prelock_closure_summary_v1.json"
    summary_md_path = reports / "p23_p1_prelock_closure_summary_v1.md"
    prelock_plan_path = reports / "p23_p1_prelock_plan_v1.json"
    prelock_manifest_path = reports / "p23_p1_prelock_manifest_v1.json"

    write_json(summary_json_path, summary_payload)
    write_text(summary_md_path, _summary_markdown(summary_payload))
    write_json(prelock_plan_path, prelock_plan_payload)
    write_json(prelock_manifest_path, prelock_manifest_payload)

    artifact_paths = [
        summary_json_path,
        summary_md_path,
        prelock_plan_path,
        prelock_manifest_path,
    ]
    root_manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1_prelock_closure",
        },
        "artifacts": [rel(path) for path in artifact_paths],
        "artifacts_sha256": {rel(path): sha256_path(path) for path in artifact_paths},
    }
    root_manifest_path = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest_path, root_manifest)

    hash_paths = artifact_paths + [root_manifest_path]
    hash_lines = [f"{sha256_path(path)}  {rel(path)}" for path in sorted(hash_paths)]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_json_path))


if __name__ == "__main__":
    main()
