# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.

## 1) Source `C_direct`

- cases: `5`
- status_ok: `5`
- decision_pass: `5`
- mode_counts: `{'undetermined': 5}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | slope_RM_full | slope_RM_tail | slope_Rg_full | slope_Rg_tail | corr_RM_lag1_Rg_full | corr_RM_lag2_Rg_full | corr_RM_lag5_Rg_full | delta_Rg_after_update_mean | delta_RM_at_update_mean | mask_update_event_count_from_churn | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed-nonlocal-off-baseline | ok | 0.817172 | 0.00856605 | 0.00699994 | Pass | undetermined | True | True | derived | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.594582 | nan | nan | 0 | 13.5652 | 0.0500488 | 0.960571 | 1.09573 | 0.56419 | 0 | 0 | 0 | nan | 0 | nan | 0.056288 | nan | nan | nan | nan | nan | nan | 0 | 5.5652 | 0.0200488 | 0.00699994 |
| fixed-nonlocal-on-baseline | ok | 0.817172 | 0.0084028 | 0.00686654 | Pass | undetermined | True | True | derived | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.572135 | nan | nan | 0 | 13.1732 | 0.0500488 | 0.961194 | 1.07264 | 0.56419 | 0 | 0 | 0 | nan | 0 | nan | 0.0501912 | nan | nan | nan | nan | nan | nan | 0 | 5.17323 | 0.0200488 | 0.00686654 |
| adaptive-nonlocal-off-baseline | ok | 0.817172 | 0.00856605 | 0.00699994 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.594582 | nan | nan | 0 | 13.5652 | 0.0500488 | 0.960571 | 1.09573 | 0.56419 | 0 | 0 | 0 | nan | 0 | nan | 0.056288 | nan | nan | nan | nan | nan | nan | 0 | 5.5652 | 0.0200488 | 0.00699994 |
| adaptive-nonlocal-on-baseline | ok | 0.817172 | 0.0084028 | 0.00686654 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.572135 | nan | nan | 0 | 13.1732 | 0.0500488 | 0.961194 | 1.07264 | 0.56419 | 0 | 0 | 0 | nan | 0 | nan | 0.0501912 | nan | nan | nan | nan | nan | nan | 0 | 5.17323 | 0.0200488 | 0.00686654 |
| adaptive-stress | ok | 0.817172 | 0.00785218 | 0.00641658 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.499609 | nan | nan | 0 | 13.7224 | 0.0500488 | 0.968834 | 0.999609 | 0.56419 | 0 | 0 | 0 | nan | 0 | nan | 0.0571714 | nan | nan | nan | nan | nan | nan | 0 | 5.72237 | 0.0200488 | 0.00641658 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| fixed-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/fixed-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/fixed-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/fixed-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/fixed-nonlocal-off-baseline/organism_scores.json` |
| fixed-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/fixed-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/fixed-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/fixed-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/fixed-nonlocal-on-baseline/organism_scores.json` |
| adaptive-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-nonlocal-off-baseline/organism_scores.json` |
| adaptive-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-nonlocal-on-baseline/organism_scores.json` |
| adaptive-stress | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-stress/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-stress/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-stress/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/adaptive-stress/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/summary.md`