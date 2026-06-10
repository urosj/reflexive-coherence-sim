# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.

## 1) Source `C_direct`

- cases: `1`
- status_ok: `1`
- decision_pass: `1`
- mode_counts: `{'internal_implosion': 1}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive-nonlocal-on-baseline | ok | 0.862328 | 0.799819 | 0.689706 | Pass | internal_implosion | True | False | telemetry | [] | [] | 40 | 2 | 0.0512821 | 0.970239 | 0.659333 | 0.0302133 | 0 | 0 | 25.9638 | 0.0500031 | 0.896681 | 1.16508 | 0.550966 | 0 | 0.000820513 | 0.016064 | -0.574075 | 17.9638 | 0.0200031 | 0.689706 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| adaptive-nonlocal-on-baseline | `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/field_report.md` | `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/classifier.json` | `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-adapt-churn-probe4/summary.json`
- `summary.tsv`: `outputs/p13b-adapt-churn-probe4/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-adapt-churn-probe4/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-adapt-churn-probe4/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-adapt-churn-probe4/summary.md`