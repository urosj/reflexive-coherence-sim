# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.
- `fp_mask_update_attempts_observed` counts observed frame-to-frame mask comparisons (`fp_mask_frames_seen - 1`), not policy-level update attempts.

## 1) Source `unknown`

- cases: `5`
- status_ok: `0`
- decision_pass: `0`
- failure_detected: `0`
- mode_counts: `{'unknown': 5}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_failure_detected | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mask_attempts_are_real | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_tail_samples | fp_mask_update_attempts_observed | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | slope_RM_full | slope_RM_tail | slope_Rg_full | slope_Rg_tail | corr_RM_lag1_Rg_full | corr_RM_lag2_Rg_full | corr_RM_lag5_Rg_full | delta_Rg_after_update_mean | delta_RM_at_update_mean | mask_update_event_count_from_churn | mask_update_steps_str | delta_RM_per_update_str | delta_Rg_per_update_str | delta_RM_update_min | delta_RM_update_max | delta_RM_update_mean | delta_RM_update_mean_abs | delta_RM_update_mean_signed | delta_RM_update_frac_negative | delta_RM_update_frac_positive | delta_Rg_update_mean | delta_Rg_update_mean_given_RM_shrink | contractile_evidence | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed-nonlocal-off-baseline | error | nan | nan | nan | None | None | None | None | None | None | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan |
| fixed-nonlocal-on-baseline | error | nan | nan | nan | None | None | None | None | None | None | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan |
| adaptive-nonlocal-off-baseline | error | nan | nan | nan | None | None | None | None | None | None | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan |
| adaptive-nonlocal-on-baseline | error | nan | nan | nan | None | None | None | None | None | None | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan |
| adaptive-stress | error | nan | nan | nan | None | None | None | None | None | None | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | None | None | None | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan | nan |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| fixed-nonlocal-off-baseline | `None` | `None` | `None` | `None` |
| fixed-nonlocal-on-baseline | `None` | `None` | `None` | `None` |
| adaptive-nonlocal-off-baseline | `None` | `None` | `None` | `None` |
| adaptive-nonlocal-on-baseline | `None` | `None` | `None` | `None` |
| adaptive-stress | `None` | `None` | `None` | `None` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary.md`