# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.

## 1) Source `C_direct`

- cases: `1`
- status_ok: `1`
- decision_pass: `1`
- mode_counts: `{'undetermined': 1}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive-nonlocal-on-baseline | ok | 0.919156 | 0.776862 | 0.714057 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_peakiness_rise', 'no_entropy_drop'] | 120 | 0 | 0 | 0.975763 | 0.618505 | 0.022831 | 0.000852344 | 0 | 79.9922 | 0.0500488 | 0.956019 | 1.1208 | 0.537743 | 0 | 0 | 0 | nan | 71.9922 | 0.0200488 | 0.714057 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| adaptive-nonlocal-on-baseline | `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/field_report.md` | `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/classifier.json` | `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-adapt-churn-probe2/summary.json`
- `summary.tsv`: `outputs/p13b-adapt-churn-probe2/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-adapt-churn-probe2/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-adapt-churn-probe2/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-adapt-churn-probe2/summary.md`