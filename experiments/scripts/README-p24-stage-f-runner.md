# P24 Stage-F Runner (`p24_stage_f_persistence_autonomy_runner.py`)

Authority note:
- authoritative/default P24 usage is `run_p24_governed_campaign.py` in `--mode campaign`.
- direct stage-runner invocation in this document is probe/diagnostic-only unless rerun through governed campaign mode.

## Purpose

Stage F evaluates `F_strong_persistence_autonomy` under the P24 stage-gate contract and remains fail-closed by design.

It does **not** certify autonomy on its own. It only emits Stage-F diagnostics/verdict surfaces that are:
- deterministic,
- schema-validated,
- provenance-attested,
- blocked from autonomy-like promotion unless Stage-F pass conditions are genuinely satisfied.

## Required Inputs

- Startup packet:
  - `--startup-packet-path`
- Taxonomy rows:
  - `--taxonomy-rows-path`
- Persistence summary:
  - `--persistence-summary-path`
- Daughter-localization summary:
  - `--daughter-localization-summary-path`
- Stage-E handoff surfaces:
  - `--stage-e-rows-path`
  - `--stage-e-verdict-rows-path`
  - `--stage-e-campaign-summary-path`
  - `--stage-e-candidate-vs-rows-path`
  - `--redistribution-decision-rows-path`
- Target unit:
  - `--row-id`

## Stage-E Handoff Ownership

Stage F consumes redistribution truth from Stage E and cross-checks:
- `redistribution_class`
- `insufficient_evidence_flag`
- `reason_codes`
- `derivation_rule_ids`
- `interaction_rule_ids`
- `row_digest`

Cross-check source:
- `p24_campaign_summary_v1.json` -> `stage_summary.redistribution_decision_rollup`
- `p24_redistribution_decision_rows_v1.jsonl`

Any mismatch is fail-closed (`STAGE_E_HANDOFF_MISMATCH:*`).

## Long-Horizon Metric Ownership

Stage-F long-horizon metric ownership is pinned by:
- `experiments/policies/p24/p24_stage_f_metric_contract_v1.json`

The runner emits:
- `p24_stage_f_metric_ownership_v1.json`

This makes explicit:
- derivation rule ids,
- source artifacts/fields,
- source-availability flags,
- daughter-localization ambiguity status.

## Comparator Semantics

Stage F consumes emitted comparator context from Stage E (`candidate_vs_near_miss`) and computes Stage-F metric deltas against that near-miss reference.

If comparator evidence is missing/incomplete, Stage F fails closed (`CMP_CANDIDATE_NEAR_MISS_*`).

## Output Pack

Primary outputs:
- `p24_stage_rows_v1.jsonl`
- `p24_verdict_rows_v1.jsonl`
- `p24_candidate_vs_nearby_miss_rows_v1.jsonl`
- `p24_redistribution_decision_rows_v1.jsonl`
- `p24_rejected_regimes_v1.jsonl`
- `p24_campaign_summary_v1.json`
- `p24_manifest_v1.json`
- `p24_stage_f_metric_ownership_v1.json`
- `file_hashes.sha256`

## Smoke and Fail-Closed Harnesses

- Smoke:
  - `bash experiments/scripts/run_p24_stage_f_smoke.sh`
- Fail-closed matrix:
  - `bash experiments/scripts/run_p24_stage_f_fail_closed_checks.sh`

The fail-closed harness verifies multiple blocked/insufficient paths and asserts `L7_autonomous_daughter_candidate` never appears without genuine Stage-F pass.
