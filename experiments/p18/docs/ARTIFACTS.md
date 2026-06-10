# P18 Artifact Map

Authoritative artifacts are JSON files consumed by downstream phases and audits. CSV/MD outputs are mirrors.

## v18/v19 Comparability Boundary

- Artifact key names can overlap across simulator families; this does not imply semantic comparability.
- Treat `sim_family`, `sim_version`, `baseline_health_policy_id`, calibration policy id, calibration bundle id, and guard schema/runtime provenance as mandatory identity fields for interpretation.
- Default contract: claim and nightly comparisons are same-family only; cross-family compare requires explicit opt-in and reasoned override.
- Normative `v19` semantics live in:
  - `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`,
  - `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`,
  - `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`.

## Claim Path (authoritative)

- `campaign/reports/1B.row_plan.json`
- `campaign/reports/promotion_report.json`
- `campaign/reports/campaign_verdict.json`
- `campaign/reports/campaign_digest.json`
- `campaign/reports/2A.robustness_verdict.json`
- `campaign/reports/2C2.delta_series.json`
- `campaign/reports/2C2.derived_scalars.json`
- `campaign/reports/2B.taxonomy.json`
- `campaign/reports/2D.operator_regime_verdict.json`
- `campaign/reports/boundary_probe_summary.json`
- `campaign/reports/3B.crosspaper_envelope_mapping.json`
- `campaign/reports/3B.crosspaper_verdict.json`
- `reports/3C.done.json`
- `nightly_digest.json`
- `nightly_digest_diff.json`
- `reports/3D.replay_check.json`

## Explore Path (authoritative)

- `campaign/reports/1B.row_plan.json`
- `campaign/reports/promotion_report.json`
- `campaign/reports/campaign_verdict.json`
- `campaign/reports/campaign_digest.json`
- `campaign/reports/2C1.scalar_series.json`
- `campaign/reports/2C1.analysis_bundle_resolved.json`
- `campaign/reports/2B.explore_taxonomy.json`
- `campaign/reports/taxonomy_explore_summary.json`
- `campaign/reports/2D1.operator_series.json`
- `campaign/reports/2D1.operator_regime_verdict.json`
- `campaign/reports/3B.crosspaper_envelope_mapping.json`
- `campaign/reports/3B.crosspaper_verdict.json`
- `reports/3C.done.json`
- `nightly_digest.json`
- `nightly_digest_diff.json`
- `reports/3D.replay_check_explore.json`

## Mirrors / Derived-only

- `campaign/reports/*csv`
- `campaign/reports/crosspaper_report.json` (compat mirror)
- `campaign/reports/crosspaper_envelope_mapping.json` (compat mirror)
- markdown summaries and ad-hoc debug exports
