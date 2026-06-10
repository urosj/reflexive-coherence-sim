# Paper-18 Campaign Report (AC-01..AC-24)

Scope:
- Claim delivery smoke root: `outputs/p18-delivery/claim/p18-iter2a-example-core-mobility/p18-3d-claim-wrapper-smoke-v8`
- Explore delivery smoke root: `outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v2`
- Replay evidence:
  - `outputs/p18-delivery/claim/p18-iter2a-example-core-mobility/p18-3d-claim-wrapper-smoke-v8/reports/3D.replay_check.json`
  - `outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v2/reports/3D.replay_check_explore.json`

Result: `AC-01..AC-24` satisfied for Paper-18 delivery packaging and runner contracts.

| AC | Status | Evidence |
|---|---|---|
| AC-01 Manifest contract | Pass | `experiments/scripts/validate_p18_campaign_manifest.py`, `outputs/p18-delivery/claim/p18-iter2a-example-core-mobility/p18-3d-claim-wrapper-smoke-v8/campaign/manifest/campaign_manifest.lock.json` |
| AC-02 Baseline health gate | Pass | `.../campaign/baseline/baseline_health.json`, `.../campaign/reports/1C.done.json`; runtime-policy non-claim root `outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/reports/campaign_verdict.json` (`claim_eligible=false`) |
| AC-03 Campaign-kind enforcement | Pass | `experiments/scripts/manifests/p18_knob_families_v1.json`, `outputs/p18-iter1b-neg-unknown-knob/reports/1B.failure.json` (`failed_manifest_validation`) |
| AC-04 Core-only anti-footgun | Pass | `outputs/p18-iter1b-neg-readback/reports/1B.row_plan.json` (`blocked_core_only_readback_lever`) |
| AC-05 Scalar definition pinning | Pass | `.../campaign/reports/promotion_report.json` (`scalar_policy_id`), `.../campaign/reports/2C.analysis_bundle_resolved.json` |
| AC-06 Window-policy consistency | Pass | `.../campaign/reports/2C.analysis_bundle_resolved.json`, `.../campaign/reports/equal10_metrics.csv`, `.../campaign/reports/event_window_report.json` |
| AC-07 Two-stage horizon gate | Pass | `.../campaign/reports/promotion_report.json` (`stage2_selected_row_ids`), `outputs/p18-iter1c-neg-stage2-orphan/reports/1C.failure.json` (`failed_stage2_orphan`) |
| AC-08 Robustness gate | Pass | `.../campaign/reports/2A.robustness_verdict.json`, `outputs/p18-iter2a-neg-missing-baseline/reports/2A.failure.json` (`failed_missing_seed_baseline`) |
| AC-09 Identity invariance gate | Pass | `.../campaign/reports/2A.seed_matrix.json` (`identity_invariance_*`), `.../campaign/reports/2A.robustness_verdict.json` |
| AC-10 Operator-attribution diagnostics | Pass | `.../campaign/reports/2D.operator_series.json`, `.../campaign/reports/2D.operator_regime_verdict.json`, `outputs/p18-iter2d-neg-regime-shift/reports/2D.failure.json` |
| AC-11 Discretization comparability | Pass | `.../campaign/reports/3B.crosspaper_envelope_mapping.json`, `outputs/p18-iter3b-neg-blocked-noncomparable/reports/3B.failure.json` |
| AC-12 Failure taxonomy completeness | Pass | `.../campaign/reports/2B.taxonomy.json`, `outputs/p18-iter2b-neg-non-unique/reports/2B.failure.json`, `outputs/p18-iter2b-neg-unclassified/reports/2B.failure.json` |
| AC-13 Boundary-width evidence | Pass | `.../campaign/reports/3A.boundary_probe_rows.json`, `.../campaign/reports/3A.boundary_probe_summary.json` |
| AC-14 Cross-paper check bundle | Pass | `.../campaign/reports/3B.crosspaper_verdict.json`, `outputs/p18-iter3b-neg-evaluator-failed/reports/3B.failure.json` |
| AC-15 Nightly regression integrity | Pass | `.../reports/3C.done.json`, `.../nightly_digest.json`, `.../nightly_digest_diff.json`, `outputs/p18-nightly/p18-iter3c-explore-recheck-v2/reports/3C.failure.json` (`failed_identity_drift`) |
| AC-16 Campaign completion gate | Pass | `.../campaign/reports/campaign_verdict.json` present in claim/explore delivery roots |
| AC-17 Nondeterminism audit | Pass | `.../campaign/reports/1D.done.json`, `.../campaign/reports/determinism_audit.json` |
| AC-18 NaN/Inf scalar policy | Pass | `experiments/scripts/manifests/p18_policy_ids_v1.json` (`nan_policy_id`), `outputs/p18-iter2d-neg-operator-nan-v1/reports/2D.failure.json` |
| AC-19 Missing-metric policy | Pass | `experiments/scripts/manifests/p18_policy_ids_v1.json` (`missing_metric_policy_id`), `outputs/p18-iter2c-neg-missing-metric/reports/2C.failure.json` |
| AC-20 Cross-paper envelope mapping | Pass | `.../campaign/reports/3B.crosspaper_envelope_mapping.json` (campaign vs paper envelope keys/hashes) |
| AC-21 Replay reproducibility | Pass | `.../reports/3D.replay_check.json` (`hash_equal=true`), per-row replay artifacts under `.../campaign/stage1_fast/<row_id>/replay_row.{sh,cmd.json}` |
| AC-22 Analysis lineage separation | Pass | `.../campaign/reports/2C.analysis_bundle_resolved.json`, `outputs/p18-iter2c-neg-cross-lineage/reports/2C.failure.json` (`failed_cross_lineage_aggregation_blocked`) |
| AC-23 Promotion reproducibility gate | Pass | `.../campaign/reports/1D.done.json`, `.../campaign/reports/promotion_report.json`, `.../campaign/reports/campaign_verdict.json`, `outputs/p18-iter1d-neg-row-result-tamper/reports/1D.failure.json` |
| AC-24 Stage2 launch discipline | Pass | `outputs/p18-iter1c-neg-manual-stage2-no-allow/reports/1C.failure.json` (`failed_stage2_manual_launch`) |

