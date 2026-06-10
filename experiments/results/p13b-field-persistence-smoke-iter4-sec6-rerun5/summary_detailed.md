# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.

## 1) Source `C_direct`

- cases: `5`
- status_ok: `5`
- decision_pass: `5`
- mode_counts: `{'undetermined': 5}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed-nonlocal-off-baseline | ok | 0.763635 | 0.00816533 | 0.00623533 | Pass | undetermined | True | True | derived | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.540253 | nan | nan | 0 | 15.4278 | 0.0500488 | 0.959981 | 1.04034 | 0.56419 | 0 | 0 | 0 | nan | 7.42784 | 0.0200488 | 0.00623533 |
| fixed-nonlocal-on-baseline | ok | 0.763635 | 0.00877932 | 0.0067042 | Pass | undetermined | True | True | derived | ['mask'] | ['mask_evidence_missing', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.624557 | nan | nan | 0 | 14.5477 | 0.0500488 | 0.959848 | 1.12723 | 0.56419 | 0 | 0 | 0 | nan | 6.54771 | 0.0200488 | 0.0067042 |
| adaptive-nonlocal-off-baseline | ok | 0.763635 | 0.00816533 | 0.00623533 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.540253 | nan | nan | 0 | 15.4278 | 0.0500488 | 0.959981 | 1.04034 | 0.56419 | 0 | 0 | 0 | nan | 7.42784 | 0.0200488 | 0.00623533 |
| adaptive-nonlocal-on-baseline | ok | 0.763635 | 0.00877932 | 0.0067042 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.624557 | nan | nan | 0 | 14.5477 | 0.0500488 | 0.959848 | 1.12723 | 0.56419 | 0 | 0 | 0 | nan | 6.54771 | 0.0200488 | 0.0067042 |
| adaptive-stress | ok | 0.785379 | 0.00734467 | 0.00576835 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 4 | 0 | 0 | 0.00012341 | 0.437114 | nan | nan | 0 | 15.643 | 0.0500488 | 0.972806 | 0.936779 | 0.48485 | 0 | 0 | 0 | nan | 7.64302 | 0.0200488 | 0.00576835 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| fixed-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/fixed-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/fixed-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/fixed-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/fixed-nonlocal-off-baseline/organism_scores.json` |
| fixed-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/fixed-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/fixed-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/fixed-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/fixed-nonlocal-on-baseline/organism_scores.json` |
| adaptive-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-nonlocal-off-baseline/organism_scores.json` |
| adaptive-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-nonlocal-on-baseline/organism_scores.json` |
| adaptive-stress | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-stress/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-stress/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-stress/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/adaptive-stress/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/summary.md`