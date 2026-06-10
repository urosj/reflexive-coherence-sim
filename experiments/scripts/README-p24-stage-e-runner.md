# P24 Stage-E Runner Usage Contract

Authority note:
- authoritative/default P24 usage is `run_p24_governed_campaign.py` in `--mode campaign`.
- direct stage-runner invocation in this document is probe/diagnostic-only unless rerun through governed campaign mode.

This note documents the Stage-E redistribution runner and its hardening wrappers.

## Scope

- Runner: `experiments/scripts/p24_stage_e_redistribution_runner.py`
- Multi-unit wrapper: `experiments/scripts/p24_stage_e_multi_unit_runner.py`
- Smoke wrapper: `experiments/scripts/run_p24_stage_e_smoke.sh`
- Fail-closed checks: `experiments/scripts/run_p24_stage_e_fail_closed_checks.sh`
- Archetype matrix: `experiments/scripts/p24_stage_e_hardening_archetype_matrix.py`

## Purpose

Stage-E evaluates redistribution outcome only (with explicit Stage-D dependency), emits contract-shaped artifacts, and remains explore-only / non-promotional.

## Required Inputs

Per run, Stage-E requires:

- startup packet (`--startup-packet-path`)
- taxonomy rows (`--taxonomy-rows-path`)
- primitive rows (`--primitive-rows-path`)
- reinforcement observer rows (`--reinforcement-rows-path`)
- reinforcement regime summary (`--reinforcement-regime-summary-path`)
- persistence summary (`--persistence-summary-path`)
- Stage-D rows (`--stage-d-rows-path`)
- target row id (`--row-id`)

## Stage-D Dependency

Stage-E is blocked when Stage-D is non-pass for the same unit.

- dependency reason format:
  - `BLOCKED_BY_D_BIFURCATION_ACTIVATION_<STATUS>`

Stage-D row lookup prefers `comparator_match_group_id` with format:

- `<campaign_id>:<row_id>:D_bifurcation_activation`

If only one Stage-D row exists and no row id can be extracted, Stage-E falls back to the requested `--row-id`.

## Comparator / Near-Miss Semantics

Stage-E candidate-vs-near-miss rows are now selected from observed rows in the same artifact bundle:

- deterministic lexicographic selection rule:
  - `p24_e_near_miss_selection_lexicographic_v1`
- emitted reconstructability fields:
  - `near_miss_selection_rule_id`
  - `delta_metrics.near_miss_selection_score`
  - `delta_metrics.near_miss_selection_score_components`

If no observed near-miss is available, Stage-E fails closed with:

- `CMP_CANDIDATE_NEAR_MISS_MISSING`

and comparator minimum-set flag is forced false in stage/verdict/summary surfaces.

## Support-Retention Source Coverage

Stage-E tracks source coverage for `post_split_support_retained_fraction` via:

- `support_retention_source_present_flag`
- `support_retention_pre_window_observed_steps`
- `support_retention_redistribution_window_observed_steps`

Missing support slices are represented explicitly in redistribution decision logic (contract-bound insufficiency), not silently hidden by numeric fallback.

## Determinism Checks

Stage-E performs in-run deterministic recomputation for stage outcome integrity:

- recomputes Stage-E status/reasons/required-fields-present from the same metrics
- sets `rerun_stability_check_passed_flag` accordingly
- adds `RERUN_STABILITY_CHECK_FAILED` on mismatch

Hardening wrappers additionally validate rerun parity by comparing emitted row digests across identical reruns.

## Output Surfaces

Primary outputs include:

- `p24_stage_rows_v1.jsonl`
- `p24_verdict_rows_v1.jsonl`
- `p24_candidate_vs_nearby_miss_rows_v1.jsonl`
- `p24_redistribution_decision_rows_v1.jsonl`
- `p24_rejected_regimes_v1.jsonl`
- `p24_campaign_summary_v1.json`
- `p24_manifest_v1.json`

All outputs are schema-validated before write (`--strict-schema` default on).

## Wrapper Workflows

### Smoke

`run_p24_stage_e_smoke.sh` runs a deterministic multi-unit adapt3 sweep:

- `cell1`/`cell4`
- `prepare`/`execute`
- negative control execute

### Fail-Closed

`run_p24_stage_e_fail_closed_checks.sh` verifies:

- `D pass + E insufficient`
- `D pass + E downgrade`
- `D non-pass + E blocked`

and emits `p24_stage_e_fail_closed_checks_v1.json`.

### Archetype Hardening

`p24_stage_e_hardening_archetype_matrix.py` runs natural + synthetic archetype coverage with two-pass rerun stability checks for:

- `collapse_dominant`
- `fragmentation_dominant`
- `mixed_with_disruption`
- `daughter_supported_redistribution`
