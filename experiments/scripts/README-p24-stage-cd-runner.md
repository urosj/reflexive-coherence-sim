# P24 Stage C/D Runner Usage Contract

Authority note:
- authoritative/default P24 usage is `run_p24_governed_campaign.py` in `--mode campaign`.
- direct stage-runner invocation in this document is probe/diagnostic-only unless rerun through governed campaign mode.

This document defines usage and failure semantics for:

- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/scripts/p24_stage_cd_multi_unit_runner.py`

## Purpose

Stage C/D evaluates:

- `C_differentiation` (topology + primitive differentiation),
- `D_bifurcation_activation` (semantic activation + topology-transition guard).

Scope is explore-only and ceiling-capped at `L4_semantic_bifurcation_activation`.

## Required Inputs

Single-unit runner requires:

- `--startup-packet-path`
- `--taxonomy-rows-path` (JSONL row file)
- `--primitive-rows-path` (JSONL row file)
- `--activation-evidence-rows-path` (P22 closure rows JSON doc)
- `--reinforcement-regime-summary-path`
- `--row-id`

Important:

- taxonomy/primitive inputs must be row JSONL (`*.jsonl`), not report JSON docs.
- activation evidence must resolve to a row name for the selected `row-id`, fail-closed otherwise.

## Provenance and Activation Ownership

The runner emits activation provenance in stage metrics:

- `activation_evidence_source_path`
- `activation_evidence_schema_id`
- `activation_evidence_policy_id`
- `activation_evidence_name`
- `activation_evidence_row_found_flag`

Missing/mismatched activation evidence blocks progression (fail-closed).

## Stage-C Derivation Transparency

Stage C emits `stage_c_field_derivation_bindings` with derivation metadata for:

- `internal_differentiation_flag`
- `primitive_ridge_count`
- `primitive_valley_channel_count`
- `differentiation_persistence_steps`

This allows re-derivation from emitted row + referenced artifacts.

## Comparator and Near-Miss Reconstructability

C/D comparator rows emit:

- `near_miss_id`
- `near_miss_selection_rule_id`
- `delta_metrics.near_miss_selection_score`
- `delta_metrics.near_miss_selection_score_components`

Selection is deterministic and can be recomputed from emitted artifacts.

## Determinism Behavior

Runner performs in-run deterministic recomputation checks of stage outcomes.
`rerun_stability_check_passed_flag` is set per stage and fails if recomputed stage status/reasons diverge.

## Multi-Unit Mode

`p24_stage_cd_multi_unit_runner.py` runs multiple units in one command and emits aggregated deterministic ordering:

- stage rows ordered by `comparator_match_group_id,stage_id`
- verdict rows ordered by `verdict_unit_id`
- comparator rows ordered by `candidate_id,stage_id`

## Common Failure Modes

- JSON decode errors from passing report JSON instead of JSONL rows.
- activation evidence schema/policy mismatch.
- unmapped activation evidence names.
- preflight startup mismatch (hash/profile/tier lineage mismatch).

## Test Hooks

`--test-force-d-no-match` (single-unit runner) is a harness-only switch used to force a `C pass + D blocked` no-rule-match scenario for fail-closed path tests.
