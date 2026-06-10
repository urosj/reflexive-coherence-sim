# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.
- `fp_mask_update_attempts_observed` counts observed frame-to-frame mask comparisons (`fp_mask_frames_seen - 1`), not policy-level update attempts.

## 1) Source `C_direct`

- cases: `5`
- status_ok: `5`
- decision_pass: `5`
- failure_detected: `0`
- mode_counts: `{'undetermined': 5}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_failure_detected | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mask_attempts_are_real | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_tail_samples | fp_mask_update_attempts_observed | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | slope_RM_full | slope_RM_tail | slope_Rg_full | slope_Rg_tail | corr_RM_lag1_Rg_full | corr_RM_lag2_Rg_full | corr_RM_lag5_Rg_full | delta_Rg_after_update_mean | delta_RM_at_update_mean | mask_update_event_count_from_churn | mask_update_steps_str | delta_RM_per_update_str | delta_Rg_per_update_str | delta_RM_update_min | delta_RM_update_max | delta_RM_update_mean | delta_RM_update_mean_abs | delta_RM_update_mean_signed | delta_RM_update_frac_negative | delta_RM_update_frac_positive | delta_Rg_update_mean | delta_Rg_update_mean_given_RM_shrink | contractile_evidence | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed-nonlocal-off-baseline | ok | 0.817172 | 0.733933 | 0.59975 | Pass | undetermined | False | True | True | derived | False | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 7 | 0 | 0 | 0.980564 | 0.549335 | 0.0196272 | 0 | 0 | 13.2601 | 0.0500488 | 0.962951 | 1.0495 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0736344 | 0.0318443 | nan | nan | nan | nan | nan | 0 | [] | [] | [] | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | 5.2601 | 0.0200488 | 0.59975 |
| fixed-nonlocal-on-baseline | ok | 0.817172 | 0.731697 | 0.597922 | Pass | undetermined | False | True | True | derived | False | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 7 | 0 | 0 | 0.996619 | 0.537196 | 0.00338657 | 0 | 0 | 13.179 | 0.0500488 | 0.963054 | 1.03727 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0719203 | -0.000290413 | nan | nan | nan | nan | nan | 0 | [] | [] | [] | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | 5.17904 | 0.0200488 | 0.597922 |
| adaptive-nonlocal-off-baseline | ok | 0.817172 | 0.733933 | 0.59975 | Pass | undetermined | False | True | False | telemetry | True | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 7 | 0 | 0 | 0.980564 | 0.549335 | 0.0196272 | 0 | 0 | 13.2601 | 0.0500488 | 0.962951 | 1.0495 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0736344 | 0.0318443 | nan | nan | nan | nan | nan | 0 | [] | [] | [] | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | 5.2601 | 0.0200488 | 0.59975 |
| adaptive-nonlocal-on-baseline | ok | 0.817172 | 0.731697 | 0.597922 | Pass | undetermined | False | True | False | telemetry | True | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 7 | 0 | 0 | 0.996619 | 0.537196 | 0.00338657 | 0 | 0 | 13.179 | 0.0500488 | 0.963054 | 1.03727 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0719203 | -0.000290413 | nan | nan | nan | nan | nan | 0 | [] | [] | [] | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | 5.17904 | 0.0200488 | 0.597922 |
| adaptive-stress | ok | 0.817172 | 0.703469 | 0.574855 | Pass | undetermined | False | True | False | telemetry | True | [] | ['mask_updates_without_net_contraction', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 8 | 3 | 7 | 2 | 0.285714 | 0.972923 | 0.508642 | 0.0274508 | 0 | 0 | 13.417 | 0.0500488 | 0.971637 | 1.00864 | 0.56419 | 0 | 0.0261579 | 0.0915527 | -0.0716173 | -3.14838e-05 | 0 | 0.0754815 | 0.0441131 | -0.19406 | -0.434527 | nan | 0.173248 | 0 | 2 | [50,60] | [-0.0264464,0.0264464] | [-0.433642,0.780137] | -0.0264464 | 0.0264464 | 0 | 0.0264464 | 0 | 0.5 | 0.5 | 0.173248 | -0.433642 | 0 | 5.41699 | 0.0200488 | 0.574855 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| fixed-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/fixed-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/fixed-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/fixed-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/fixed-nonlocal-off-baseline/organism_scores.json` |
| fixed-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/fixed-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/fixed-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/fixed-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/fixed-nonlocal-on-baseline/organism_scores.json` |
| adaptive-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-nonlocal-off-baseline/organism_scores.json` |
| adaptive-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-nonlocal-on-baseline/organism_scores.json` |
| adaptive-stress | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-stress/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-stress/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-stress/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/adaptive-stress/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/summary.md`