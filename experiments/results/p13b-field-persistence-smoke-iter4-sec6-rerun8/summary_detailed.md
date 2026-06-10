# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.

## 1) Source `C_direct`

- cases: `5`
- status_ok: `5`
- decision_pass: `5`
- mode_counts: `{'undetermined': 5}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_tail_samples | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | slope_RM_full | slope_RM_tail | slope_Rg_full | slope_Rg_tail | corr_RM_lag1_Rg_full | corr_RM_lag2_Rg_full | corr_RM_lag5_Rg_full | delta_Rg_after_update_mean | delta_RM_at_update_mean | mask_update_event_count_from_churn | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed-nonlocal-off-baseline | ok | 0.817172 | 0.710395 | 0.580515 | Pass | undetermined | True | True | derived | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 3 | 0 | 0 | 0.969925 | 0.520309 | 0.0305361 | 0 | 0 | 12.9283 | 0.0500488 | 0.965586 | 1.02032 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.056288 | 0.0239414 | nan | nan | nan | nan | nan | 0 | 4.92831 | 0.0200488 | 0.580515 |
| fixed-nonlocal-on-baseline | ok | 0.817172 | 0.687598 | 0.561886 | Pass | undetermined | True | True | derived | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 3 | 0 | 0 | 0.973449 | 0.485686 | 0.0269101 | 0 | 0 | 13.1732 | 0.0500488 | 0.96552 | 0.985682 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0501912 | 0.0183798 | nan | nan | nan | nan | nan | 0 | 5.17323 | 0.0200488 | 0.561886 |
| adaptive-nonlocal-off-baseline | ok | 0.817172 | 0.710395 | 0.580515 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 3 | 0 | 0 | 0.969925 | 0.520309 | 0.0305361 | 0 | 0 | 12.9283 | 0.0500488 | 0.965586 | 1.02032 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.056288 | 0.0239414 | nan | nan | nan | nan | nan | 0 | 4.92831 | 0.0200488 | 0.580515 |
| adaptive-nonlocal-on-baseline | ok | 0.817172 | 0.687598 | 0.561886 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 3 | 0 | 0 | 0.973449 | 0.485686 | 0.0269101 | 0 | 0 | 13.1732 | 0.0500488 | 0.96552 | 0.985682 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0501912 | 0.0183798 | nan | nan | nan | nan | nan | 0 | 5.17323 | 0.0200488 | 0.561886 |
| adaptive-stress | ok | 0.817172 | 0.692926 | 0.56624 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 3 | 0 | 0 | 0.961045 | 0.499609 | 0.0397343 | 0 | 0 | 12.8401 | 0.0500488 | 0.971985 | 0.999609 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | 0.0571714 | 0.0307189 | nan | nan | nan | nan | nan | 0 | 4.84011 | 0.0200488 | 0.56624 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| fixed-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/fixed-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/fixed-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/fixed-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/fixed-nonlocal-off-baseline/organism_scores.json` |
| fixed-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/fixed-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/fixed-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/fixed-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/fixed-nonlocal-on-baseline/organism_scores.json` |
| adaptive-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-off-baseline/organism_scores.json` |
| adaptive-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-on-baseline/organism_scores.json` |
| adaptive-stress | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-stress/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-stress/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-stress/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-stress/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/summary.md`