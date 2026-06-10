# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.
- `fp_mask_update_attempts_observed` counts observed frame-to-frame mask comparisons (`fp_mask_frames_seen - 1`), not policy-level update attempts.

## 1) Source `C_direct`

- cases: `1`
- status_ok: `1`
- decision_pass: `1`
- failure_detected: `1`
- mode_counts: `{'internal_implosion': 1}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_failure_detected | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mask_attempts_are_real | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_tail_samples | fp_mask_update_attempts_observed | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | slope_RM_full | slope_RM_tail | slope_Rg_full | slope_Rg_tail | corr_RM_lag1_Rg_full | corr_RM_lag2_Rg_full | corr_RM_lag5_Rg_full | delta_Rg_after_update_mean | delta_RM_at_update_mean | mask_update_event_count_from_churn | mask_update_steps_str | delta_RM_per_update_str | delta_Rg_per_update_str | delta_RM_update_min | delta_RM_update_max | delta_RM_update_mean | delta_RM_update_mean_abs | delta_RM_update_mean_signed | delta_RM_update_frac_negative | delta_RM_update_frac_positive | delta_Rg_update_mean | delta_Rg_update_mean_given_RM_shrink | contractile_evidence | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed-nonlocal-on-baseline | ok | 0.804047 | 0.342939 | 0.275739 | Pass | internal_implosion | True | True | True | derived | False | ['mask'] | [] | 200 | 50 | 199 | 0 | 0 | 0.994195 | 0.118294 | 0.00582142 | 0 | 0 | 27.1542 | 0.0500031 | 0.813117 | 0.497828 | 0.56419 | 0 | 0 | 0 | nan | 0 | 0 | -0.00177507 | -0.00107375 | nan | nan | nan | nan | nan | 0 | [] | [] | [] | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | 19.1542 | 0.0200031 | 0.275739 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| fixed-nonlocal-on-baseline | `outputs/p13b-cell1-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-cell1-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline/field_report.md` | `outputs/p13b-cell1-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline/classifier.json` | `outputs/p13b-cell1-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-cell1-single-v16-fon-anim-s2000/summary.json`
- `summary.tsv`: `outputs/p13b-cell1-single-v16-fon-anim-s2000/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-cell1-single-v16-fon-anim-s2000/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-cell1-single-v16-fon-anim-s2000/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-cell1-single-v16-fon-anim-s2000/summary.md`