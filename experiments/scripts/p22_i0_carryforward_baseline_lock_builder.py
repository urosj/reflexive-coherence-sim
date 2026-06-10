#!/usr/bin/env python3
"""Build P22 I0 carry-forward baseline lock artifacts from authoritative P21E roots."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_i0_carryforward_baseline_lock_policy_v1"
PARITY_BASIS = "p21e_i14_i18_carryforward_locked_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
BASELINE_ENVELOPE_POLICY_ID = "p22_baseline_envelope_lock_policy_v1"

P22_BASELINE_ENVELOPE_LOCK: dict[str, Any] = {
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

P22_BASELINE_PACKET_SHAPE: dict[str, Any] = {
    "nx": 512,
    "ny": 512,
    "dx": 0.1,
    "seed": 1,
    "storage_mode": "disk",
    "headless_steps": 700,
    "snapshot_interval": 100,
}


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object JSON payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use a new immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _validate_source(
    *,
    repo_root: Path,
    iteration: str,
    source_root: Path,
    expected_policy_id: str,
    required_reports: list[str],
) -> dict[str, Any]:
    manifest_path = source_root / "p21e_root_manifest_v1.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing source manifest for {iteration}: {manifest_path}")
    manifest = _read_json(manifest_path)
    actual_policy = str(manifest.get("policy_id") or "")
    if actual_policy != expected_policy_id:
        raise ValueError(
            f"Policy mismatch for {iteration}: expected={expected_policy_id}, observed={actual_policy}"
        )
    schema = str(manifest.get("schema_id") or "")
    if schema != "p21e_output_manifest_v1":
        raise ValueError(
            f"Schema mismatch for {iteration}: expected=p21e_output_manifest_v1, observed={schema}"
        )

    resolved_reports: list[str] = []
    for rel_report in required_reports:
        report_path = source_root / "reports" / rel_report
        if not report_path.exists():
            raise FileNotFoundError(f"Missing required report for {iteration}: {report_path}")
        resolved_reports.append(_rel(report_path, repo_root))

    return {
        "iteration": iteration,
        "root": _rel(source_root, repo_root),
        "root_manifest": _rel(manifest_path, repo_root),
        "key_reports": resolved_reports,
    }


def _build_policy_lock(*, generated_at_utc: str) -> dict[str, Any]:
    return {
        "schema_id": "p22_i0_carryforward_policy_lock_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "stage": "I0",
        "status": "locked",
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "runtime_split_operator_enabled": False,
        },
        "carry_forward_policy_bindings": {
            "topology_witness_policy_id": "p21e_i11_split_topology_witness_policy_v1",
            "topology_per_step_schema_id": "p21e_i11_split_topology_per_step_v1",
            "reasoncode_directionality_policy_id": "p21e_i16_reasoncode_directionality_policy_v1",
            "shadow_partition_policy_id": "p21e_i17_shadow_semantic_partition_policy_v1",
            "shadow_adjudication_policy_id": "p21e_i18_shadow_adjudication_test_policy_v1",
        },
        "additional_policy_locks": {
            "authoritative_fitting_surface_lock_policy_id": "p22_authoritative_fitting_surface_lock_policy_v1",
            "shadow_non_override_policy_id": "p22_shadow_non_override_policy_v1",
            "witness_failure_taxonomy_policy_id": "p22_witness_failure_taxonomy_policy_v1",
            "reasoncode_behavior_parity_policy_id": "p22_reasoncode_behavior_parity_policy_v1",
            "baseline_envelope_lock_policy_id": BASELINE_ENVELOPE_POLICY_ID,
        },
        "constraints": {
            "exactly_one_authoritative_fitting_surface_per_packet": True,
            "alternate_surfaces_comparison_only": True,
            "mixed_surface_summary_requires_disagreement_field": True,
            "shadow_labels_non_override_on_parity_surfaces": True,
            "no_policy_reinterpretation_without_new_policy_version": True,
        },
        "witness_failure_taxonomy": [
            "fit_unstable",
            "surface_mismatch",
            "scale_sensitive",
            "nonpersistent_candidate",
            "no_critical_point",
            "topology_mismatch",
            "prerequisites_missing_not_attempted",
        ],
        "lobe_count_first_wave": {
            "spark_lobe_count_status": "optional_non_gating",
            "becomes_required_only_if_explicitly_versioned": True,
        },
    }


def _build_contract(*, generated_at_utc: str) -> dict[str, Any]:
    return {
        "schema_id": "p22_i0_carryforward_baseline_contract_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "stage": "I0",
        "parity_basis": PARITY_BASIS,
        "contract_scope": {
            "purpose": "carry_forward_baseline_lock_before_v22_phase1",
            "explore_only": True,
            "non_promotion": True,
            "runtime_split_operator_in_scope": False,
            "normal_form_witness_enabled": False,
            "authoritative_fitting_surface": "none",
        },
        "preserved_surfaces": {
            "topology_witness_schema": "p21e_i11_split_topology_per_step_v1",
            "split_block_taxonomy": [
                "split_block_routeb_missing",
                "split_block_window_stability_missing",
                "split_block_front_instability_only",
            ],
            "minimal_explanatory_bundle": [
                "spark_neck_width_px_mean",
                "spark_component_count_mean",
                "spark_pinch_score_mean",
                "spark_largest_component_fraction_mean",
            ],
            "shadow_partition_labels": [
                "routeb_legible_split_support",
                "interface_replacement_split_adjacent",
                "blocked_split_adjacent",
            ],
        },
        "carry_forward_reasoncode_parity_scope": {
            "phase_a_parity_must_preserve": [
                "headline_shadow_label",
                "split_block_reason_presence",
                "split_block_reason_meaning",
                "fail_closed_outcome_on_mixed_or_partial_evidence",
            ]
        },
        "surface_partition_rules": {
            "preserve_exact": [
                "split-block reason semantics",
                "minimal explanatory bundle field semantics",
                "shadow label meanings on parity surfaces",
            ],
            "additive_only": [
                "appendix_c_normal_form_witness_fields",
                "cross_surface_disagreement_fields",
            ],
            "requires_new_policy_version": [
                "shadow_label_reinterpretation",
                "routeb_legible_upgrade_rule_changes",
                "witness_failure_taxonomy_changes",
            ],
        },
        "anchor_tranches": {
            "stable_anchor_tranche": [
                "fs0p00-tb0p50-ss0p08-sl0p35",
                "fs0p10-tb0p50-ss0p08-sl0p50",
            ],
            "interface_replacement_anchor_tranche": [
                "fs0p00-tb0p50-ss0p05-sl0p50",
                "fs0p10-tb0p50-ss0p05-sl0p35",
            ],
            "blocked_partial_evidence_tranche_source": "outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1",
        },
        "authoritative_fitting_surface_lock": {
            "exactly_one_authoritative_surface": True,
            "comparison_surfaces_allowed": True,
            "comparison_requires_disagreement_field": True,
        },
        "non_override_rule": {
            "appendix_c_may_explain_or_refine": True,
            "appendix_c_may_override_shadow_labels_on_parity_surfaces": False,
        },
        "baseline_envelope_lock": {
            "policy_id": BASELINE_ENVELOPE_POLICY_ID,
            "envelope_fields": dict(P22_BASELINE_ENVELOPE_LOCK),
            "baseline_packet_shape": dict(P22_BASELINE_PACKET_SHAPE),
        },
        "completion_status": {
            "check_1_freeze_baseline_input": "complete",
            "check_2_publish_contract": "complete",
            "check_3_pin_policy_provenance": "complete",
        },
    }


def _policy_lock_md(*, generated_at_utc: str) -> str:
    return f"""# P22 I0 Carry-Forward Policy Lock v1

- schema_id: `p22_i0_carryforward_policy_lock_v1`
- policy_id: `{POLICY_ID}`
- generated_at_utc: `{generated_at_utc}`

## Locked carry-forward policy bindings

- `topology_witness_policy_id = p21e_i11_split_topology_witness_policy_v1`
- `topology_per_step_schema_id = p21e_i11_split_topology_per_step_v1`
- `reasoncode_directionality_policy_id = p21e_i16_reasoncode_directionality_policy_v1`
- `shadow_partition_policy_id = p21e_i17_shadow_semantic_partition_policy_v1`
- `shadow_adjudication_policy_id = p21e_i18_shadow_adjudication_test_policy_v1`

## Additional anti-drift locks

- `authoritative_fitting_surface_lock_policy_id = p22_authoritative_fitting_surface_lock_policy_v1`
- `shadow_non_override_policy_id = p22_shadow_non_override_policy_v1`
- `witness_failure_taxonomy_policy_id = p22_witness_failure_taxonomy_policy_v1`
- `reasoncode_behavior_parity_policy_id = p22_reasoncode_behavior_parity_policy_v1`
- `baseline_envelope_lock_policy_id = {BASELINE_ENVELOPE_POLICY_ID}`

## Fail-closed constraints

- exactly one authoritative fitting surface per packet/report
- alternate surfaces comparison-only
- mixed-surface summaries require disagreement fields
- shadow labels cannot be overridden on parity surfaces
- no reinterpretation without explicit new policy version
- first-wave `spark_lobe_count` remains optional/non-gating unless versioned

## Witness failure taxonomy (locked)

- `fit_unstable`
- `surface_mismatch`
- `scale_sensitive`
- `nonpersistent_candidate`
- `no_critical_point`
- `topology_mismatch`
- `prerequisites_missing_not_attempted`
"""


def _index_md(*, generated_at_utc: str, i14: str, i15: str, i16: str, i17: str, i18: str) -> str:
    return f"""# P22 I0 Authoritative Root Index v1

- schema_id: `p22_i0_carryforward_authoritative_root_index_v1`
- policy_id: `{POLICY_ID}`
- generated_at_utc: `{generated_at_utc}`

## Locked roots

- I14: `{i14}`
- I15: `{i15}`
- I16: `{i16}`
- I17: `{i17}`
- I18: `{i18}`

Each root is locked with its root manifest and key reports as listed in the paired JSON index.
"""


def _contract_md(*, generated_at_utc: str) -> str:
    return f"""# P22 I0 Carry-Forward Baseline Contract v1

- schema_id: `p22_i0_carryforward_baseline_contract_v1`
- policy_id: `{POLICY_ID}`
- generated_at_utc: `{generated_at_utc}`
- parity_basis: `{PARITY_BASIS}`

## Contract objective

Lock I14-I18 as authoritative carry-forward baseline before any v22 Phase-1 implementation execution.

## Phase-A disabled normal-form state

- `normal_form_witness_enabled = false`
- `authoritative_fitting_surface = none`

## Preserved baseline surfaces

- topology witness schema: `p21e_i11_split_topology_per_step_v1`
- split-block taxonomy: `split_block_routeb_missing`, `split_block_window_stability_missing`, `split_block_front_instability_only`
- minimal explanatory bundle:
  - `spark_neck_width_px_mean`
  - `spark_component_count_mean`
  - `spark_pinch_score_mean`
  - `spark_largest_component_fraction_mean`
- shadow labels:
  - `routeb_legible_split_support`
  - `interface_replacement_split_adjacent`
  - `blocked_split_adjacent`

## Carry-forward reason-code parity scope

Phase-A parity packets must preserve:

- headline shadow label
- split-block reason presence
- split-block reason meaning
- fail-closed outcome on mixed/partial evidence

## Surface partition rules

- preserve exact: split-block reason semantics, minimal-bundle semantics, shadow-label meanings on parity surfaces.
- additive-only: Appendix-C witness fields and disagreement outputs.
- requires new policy version: shadow-label reinterpretation, routeb-legible upgrade rules, witness-failure taxonomy changes.

## Anchor tranches

- stable anchors: `fs0p00-tb0p50-ss0p08-sl0p35`, `fs0p10-tb0p50-ss0p08-sl0p50`
- interface-replacement anchors: `fs0p00-tb0p50-ss0p05-sl0p50`, `fs0p10-tb0p50-ss0p05-sl0p35`
- blocked partial-evidence tranche source: `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1`

## P22 baseline envelope lock (carried from P21E)

- policy id: `{BASELINE_ENVELOPE_POLICY_ID}`
- envelope:
  - `homeostat_mode=domain`
  - `homeostat_target=A_active`
  - `homeostat_setpoint_policy=VALUE`
  - `homeostat_gain=0.0005`
  - `homeostat_cap=0.02`
  - `homeostat_ema_gamma=0.02`
  - `homeostat_source_balance=global`
  - `homeostat_source_shape=mask_high`
  - `closure_mode=soft`
  - `domain_mode=adaptive`
  - `nonlocal_mode=on`
  - `domain_adapt_interval=3`
  - `domain_adapt_strength=0.30`
  - `spark_proxy_direct_force_scale=0.05`
  - `spark_softness=0.08`
  - `spark_threshold_base=0.50`
  - `spark_threshold_closure_slope=0.35`
  - `metric_blend=0.05`
  - `k_iso_eps=0.001`
- baseline packet shape:
  - `nx=512`, `ny=512`, `dx=0.1`, `seed=1`
  - `storage_mode=disk`
  - `headless_steps=700`
  - `snapshot_interval=100`

## Lock completion state

- check 1 (freeze baseline input): complete
- check 2 (publish contract): complete
- check 3 (pin policy provenance): complete
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-root",
        default="outputs/p22/S002-e000-i0-carryforward-baseline-lock-2026-03-13-r1",
        help="Output root for generated carry-forward lock artifacts.",
    )
    parser.add_argument(
        "--i14-root",
        default="outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1",
        help="Authoritative I14 root.",
    )
    parser.add_argument(
        "--i15-root",
        default="outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2",
        help="Authoritative I15 root.",
    )
    parser.add_argument(
        "--i16-root",
        default="outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1",
        help="Authoritative I16 root.",
    )
    parser.add_argument(
        "--i17-root",
        default="outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2",
        help="Authoritative I17 root.",
    )
    parser.add_argument(
        "--i18-root",
        default="outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1",
        help="Authoritative I18 root.",
    )
    parser.add_argument(
        "--allow-overwrite",
        action="store_true",
        help="Allow writing into a non-empty out root (not recommended for immutable roots).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    repo_root = ROOT

    out_root = (repo_root / args.out_root).resolve()
    reports = out_root / "reports"
    _ensure_output_root(out_root, allow_overwrite=args.allow_overwrite)
    reports.mkdir(parents=True, exist_ok=True)

    i14_root = (repo_root / args.i14_root).resolve()
    i15_root = (repo_root / args.i15_root).resolve()
    i16_root = (repo_root / args.i16_root).resolve()
    i17_root = (repo_root / args.i17_root).resolve()
    i18_root = (repo_root / args.i18_root).resolve()

    sources = [
        _validate_source(
            repo_root=repo_root,
            iteration="I14",
            source_root=i14_root,
            expected_policy_id="p21e_i11_split_topology_witness_policy_v1",
            required_reports=[
                "p21e_i11_phaseb_schema_policy_binding_v1.json",
                "p21e_i11_phaseb_stable_vs_unstable_comparison_v1.json",
                "p21e_i11_phaseb_witness_completeness_report_v1.json",
            ],
        ),
        _validate_source(
            repo_root=repo_root,
            iteration="I15",
            source_root=i15_root,
            expected_policy_id="p21e_i11_e015_topology_interpretation_policy_v1",
            required_reports=[
                "p21e_i11_e015_explanatory_value_report_v1.json",
                "p21e_i11_e015_legacy_signature_saturation_v1.json",
                "p21e_i11_e015_topology_effects_by_cell_v1.json",
            ],
        ),
        _validate_source(
            repo_root=repo_root,
            iteration="I16",
            source_root=i16_root,
            expected_policy_id="p21e_i16_reasoncode_directionality_policy_v1",
            required_reports=[
                "p21e_i16_reasoncode_transition_behavior_v1.json",
                "p21e_i16_directional_consistency_matrix_v1.json",
                "p21e_i16_minimal_explanatory_bundle_v1.json",
            ],
        ),
        _validate_source(
            repo_root=repo_root,
            iteration="I17",
            source_root=i17_root,
            expected_policy_id="p21e_i17_shadow_semantic_partition_policy_v1",
            required_reports=[
                "p21e_i17_shadow_semantic_partition_policy_v1.json",
                "p21e_i17_shadow_label_table_v1.json",
                "p21e_i17_shadow_partition_summary_v1.json",
            ],
        ),
        _validate_source(
            repo_root=repo_root,
            iteration="I18",
            source_root=i18_root,
            expected_policy_id="p21e_i18_shadow_adjudication_test_policy_v1",
            required_reports=[
                "p21e_i18_shadow_adjudication_table_v1.json",
                "p21e_i18_shadow_adjudication_summary_v1.json",
            ],
        ),
    ]

    generated_at_utc = _now_utc()

    policy_lock = _build_policy_lock(generated_at_utc=generated_at_utc)
    root_index = {
        "schema_id": "p22_i0_carryforward_authoritative_root_index_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "authoritative_roots": sources,
    }
    contract = _build_contract(generated_at_utc=generated_at_utc)

    policy_lock_json = reports / "p22_i0_carryforward_policy_lock_v1.json"
    policy_lock_md = reports / "p22_i0_carryforward_policy_lock_v1.md"
    root_index_json = reports / "p22_i0_carryforward_authoritative_root_index_v1.json"
    root_index_md = reports / "p22_i0_carryforward_authoritative_root_index_v1.md"
    contract_json = reports / "p22_i0_carryforward_baseline_contract_v1.json"
    contract_md = reports / "p22_i0_carryforward_baseline_contract_v1.md"

    _write_json(policy_lock_json, policy_lock)
    _write_text(policy_lock_md, _policy_lock_md(generated_at_utc=generated_at_utc))
    _write_json(root_index_json, root_index)
    _write_text(
        root_index_md,
        _index_md(
            generated_at_utc=generated_at_utc,
            i14=_rel(i14_root, repo_root),
            i15=_rel(i15_root, repo_root),
            i16=_rel(i16_root, repo_root),
            i17=_rel(i17_root, repo_root),
            i18=_rel(i18_root, repo_root),
        ),
    )
    _write_json(contract_json, contract)
    _write_text(contract_md, _contract_md(generated_at_utc=generated_at_utc))

    artifacts = [
        _rel(policy_lock_json, repo_root),
        _rel(policy_lock_md, repo_root),
        _rel(root_index_json, repo_root),
        _rel(root_index_md, repo_root),
        _rel(contract_json, repo_root),
        _rel(contract_md, repo_root),
    ]

    hash_map: dict[str, str] = {}
    for artifact in artifacts:
        hash_map[artifact] = _sha256(repo_root / artifact)

    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "output_root": _rel(out_root, repo_root),
        "parity_basis": PARITY_BASIS,
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "I0_carryforward_baseline_lock",
        },
        "checks": {
            "check_1_freeze_baseline_input": True,
            "check_2_publish_contract": True,
            "check_3_pin_policy_provenance": True,
            "all_three_checks_complete": True,
        },
        "source_roots": {
            "i14": _rel(i14_root, repo_root),
            "i15": _rel(i15_root, repo_root),
            "i16": _rel(i16_root, repo_root),
            "i17": _rel(i17_root, repo_root),
            "i18": _rel(i18_root, repo_root),
        },
        "artifacts": artifacts,
        "artifact_hashes": hash_map,
    }

    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    print(json.dumps({"ok": True, "output_root": _rel(out_root, repo_root), "artifact_count": len(artifacts)}, indent=2))


if __name__ == "__main__":
    main()
