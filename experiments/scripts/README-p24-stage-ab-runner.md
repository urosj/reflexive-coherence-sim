# P24 Stage A/B Runner Usage Contract

Authority note:
- authoritative/default P24 usage is `run_p24_governed_campaign.py` in `--mode campaign`.
- direct stage-runner invocation in this document is probe/diagnostic-only unless rerun through governed campaign mode.

This document defines usage and failure semantics for:

- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_stage_ab_multi_unit_runner.py`

## Purpose

Stage A/B evaluates:

- `A_growth` (support presence + concentration + growth window mass change),
- `B_maturation` (parent persistence + internal structure stability).

Scope is explore-only and ceiling-capped at `L2_structured_mature_parent`.

## Required Inputs

Single-unit runner requires:

- `--startup-packet-path`
- `--taxonomy-rows-path` (JSONL row file)
- `--primitive-rows-path` (JSONL row file)
- `--reinforcement-rows-path` (JSONL row file)
- `--reinforcement-regime-summary-path` (JSON summary JSON)
- `--row-id`

Important:

- taxonomy/primitive/reinforcement inputs must be row JSONL (`*.jsonl`), not report JSON docs.
- startup packet must satisfy hash/profile/tier parity checks against pinned policy bundle and inherited roots.

## Startup and Expansion Ownership

Startup packet is primary runner input. Runner preflight enforces:

- startup required fields from campaign contract,
- upstream summary-hash parity,
- policy bundle hash parity,
- prior-registry and selected-band parity,
- required `expansion_context` with:
  - `axis_radius_by_family` covering all configured axis families,
  - `free_axis_count`,
  - values within `p24_search_budget_contract_v1.json` limits.

Missing/mismatched startup or expansion context blocks both stages (fail-closed).

## Determinism Behavior

Runner performs in-run deterministic recomputation checks per stage:

- stage outcome parity (`stage_status`, reason codes, required-upstream flag),
- stage-row canonical digest parity.

`rerun_stability_check_passed_flag` is set per stage and fails when either parity check diverges.

## Comparator and Near-Miss Reconstructability

A/B comparator rows emit observed near-miss provenance when available:

- `near_miss_selection_rule_id`,
- `delta_metrics.near_miss_selection_score`,
- `delta_metrics.near_miss_selection_score_components`,
- threshold margin deltas for A/B pass and B fragility buffers.

When no observed near-miss exists, rows stay fail-closed and reason-coded.

## Multi-Unit Mode

`p24_stage_ab_multi_unit_runner.py` runs multiple units in one command and emits aggregated deterministic ordering:

- stage rows ordered by `comparator_match_group_id,stage_id`,
- verdict rows ordered by `verdict_unit_id`,
- comparator rows ordered by `candidate_id,stage_id`,
- expansion rows ordered by `campaign_id,expansion_step_index,expansion_wave_id`.

## Common Failure Modes

- startup packet policy/hash mismatch,
- upstream summary hash mismatch,
- missing startup `expansion_context` or axis coverage gaps,
- insufficient reinforcement coverage causing missing required stage metrics,
- passing report JSON instead of row JSONL input files.

## Reproducible Wrappers

- Smoke: `experiments/scripts/run_p24_stage_ab_smoke.sh`
- Fail-closed checks: `experiments/scripts/run_p24_stage_ab_fail_closed_checks.sh`
