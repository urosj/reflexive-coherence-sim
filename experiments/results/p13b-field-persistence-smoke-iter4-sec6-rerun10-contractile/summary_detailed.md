# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.

## 1) Source `C_direct`

- cases: `5`
- status_ok: `5`
- decision_pass: `5`
- failure_detected: `0`
- mode_counts: `{'undetermined': 5}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_failure_detected | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_tail_samples | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | slope_RM_full | slope_RM_tail | slope_Rg_full | slope_Rg_tail | corr_RM_lag1_Rg_full | corr_RM_lag2_Rg_full | corr_RM_lag5_Rg_full | delta_Rg_after_update_mean | delta_RM_at_update_mean | mask_update_event_count_from_churn | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed-nonlocal-off-baseline | ok | 0.817172 | 0.733933 | 0.59975 | Pass | undetermined | False | True | True | derived | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 0 | 0 | 0.980564 | 0.549335 | 0.0196272 | 0 | 0 | 13.2601 | 0.0500488 | 0.962951 | 1.0495 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0736344 | 0.0318443 | nan | nan | nan | nan | nan | 0 | 5.2601 | 0.0200488 | 0.59975 |
| fixed-nonlocal-on-baseline | ok | 0.817172 | 0.731697 | 0.597922 | Pass | undetermined | False | True | True | derived | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 0 | 0 | 0.996619 | 0.537196 | 0.00338657 | 0 | 0 | 13.179 | 0.0500488 | 0.963054 | 1.03727 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0719203 | -0.000290413 | nan | nan | nan | nan | nan | 0 | 5.17904 | 0.0200488 | 0.597922 |
| adaptive-nonlocal-off-baseline | ok | 0.817172 | 0.733933 | 0.59975 | Pass | undetermined | False | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 0 | 0 | 0.980564 | 0.549335 | 0.0196272 | 0 | 0 | 13.2601 | 0.0500488 | 0.962951 | 1.0495 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0736344 | 0.0318443 | nan | nan | nan | nan | nan | 0 | 5.2601 | 0.0200488 | 0.59975 |
| adaptive-nonlocal-on-baseline | ok | 0.817172 | 0.731697 | 0.597922 | Pass | undetermined | False | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 0 | 0 | 0.996619 | 0.537196 | 0.00338657 | 0 | 0 | 13.179 | 0.0500488 | 0.963054 | 1.03727 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0719203 | -0.000290413 | nan | nan | nan | nan | nan | 0 | 5.17904 | 0.0200488 | 0.597922 |
| adaptive-stress | ok | 0.844707 | 0.473332 | 0.399827 | Pass | undetermined | False | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 0 | 0 | 0.889756 | 0.251803 | 0.103077 | 0.00686511 | 0 | 12.6258 | 0.0500488 | 0.973373 | 0.727745 | 0.48485 | 0 | 0 | 0 | nan | 0 | 0 | 0.114731 | 0.158137 | nan | nan | nan | nan | nan | 0 | 4.62577 | 0.0200488 | 0.399827 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| fixed-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/fixed-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/fixed-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/fixed-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/fixed-nonlocal-off-baseline/organism_scores.json` |
| fixed-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/fixed-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/fixed-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/fixed-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/fixed-nonlocal-on-baseline/organism_scores.json` |
| adaptive-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-nonlocal-off-baseline/organism_scores.json` |
| adaptive-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-nonlocal-on-baseline/organism_scores.json` |
| adaptive-stress | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-stress/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-stress/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-stress/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-stress/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary.md`