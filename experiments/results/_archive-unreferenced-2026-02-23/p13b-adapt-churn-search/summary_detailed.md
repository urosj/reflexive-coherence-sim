# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.

## 1) Source `C_direct`

- cases: `7`
- status_ok: `7`
- decision_pass: `7`
- mode_counts: `{'undetermined': 7}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive-nonlocal-on-baseline | ok | 0.865979 | 0.605847 | 0.524651 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 120 | 0 | 0 | 0.888157 | 0.413271 | 0.0103957 | 0.0541053 | 0 | 26.3724 | 0.234009 | 0.993922 | 0.912385 | 0.56419 | 0 | 0 | 0 | nan | 18.3724 | 0.204009 | 0.524651 |
| a005-s005 | ok | 0.633776 | 0.7154 | 0.453403 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 120 | 0 | 0 | 0.881484 | 0.580608 | 0.126148 | 0 | 0 | 9.05427 | 0.0500488 | 0.995787 | 1.08132 | 0.546559 | 0 | 0 | 0 | nan | 1.05427 | 0.0200488 | 0.453403 |
| a020-s005 | ok | 0.643156 | 0.755349 | 0.485807 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 120 | 0 | 0 | 0.954148 | 0.59797 | 0.0469368 | 0 | 0 | 9.49025 | 0.0500488 | 0.995185 | 1.09925 | 0.546559 | 0 | 0 | 0 | nan | 1.49025 | 0.0200488 | 0.485807 |
| a065-s005 | ok | 0.898492 | 0.764177 | 0.686607 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 120 | 0 | 0 | 0.974467 | 0.599268 | 0.0258647 | 0 | 0 | 8.23575 | 0.0500488 | 0.995725 | 1.1006 | 0.546559 | 0 | 0 | 0 | nan | 0.235754 | 0.0200488 | 0.686607 |
| a020-s030 | ok | 0.643156 | 0.774736 | 0.498277 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 120 | 0 | 0 | 0.96623 | 0.621194 | 0.0319209 | 0.0012164 | 0 | 38.1114 | 0.0500488 | 0.998481 | 1.12366 | 0.528928 | 0 | 0 | 0 | nan | 30.1114 | 0.0200488 | 0.498277 |
| a065-s030 | ok | 0.898492 | 0.779024 | 0.699947 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_peakiness_rise', 'no_entropy_drop'] | 120 | 0 | 0 | 0.962291 | 0.63066 | 0.0328501 | 0.00279387 | 0 | 35.0275 | 0.0500488 | 0.998048 | 1.13376 | 0.528928 | 0 | 0 | 0 | nan | 27.0275 | 0.0200488 | 0.699947 |
| a065-s100 | ok | 0.898492 | 0.707656 | 0.635823 | Pass | undetermined | True | False | telemetry | [] | ['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop'] | 120 | 0 | 0 | 0.515084 | 0.972224 | 0.0509837 | 0.306221 | 0 | 21.8252 | 0.264771 | 0.989441 | 1.88886 | 0.476035 | 0 | 0 | 0 | nan | 13.8252 | 0.234771 | 0.635823 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| adaptive-nonlocal-on-baseline | `outputs/p13b-adapt-churn-search/adaptive-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-adapt-churn-search/adaptive-nonlocal-on-baseline/field_report.md` | `outputs/p13b-adapt-churn-search/adaptive-nonlocal-on-baseline/classifier.json` | `outputs/p13b-adapt-churn-search/adaptive-nonlocal-on-baseline/organism_scores.json` |
| a005-s005 | `outputs/p13b-adapt-churn-search/a005-s005/organism_report.md` | `outputs/p13b-adapt-churn-search/a005-s005/field_report.md` | `outputs/p13b-adapt-churn-search/a005-s005/classifier.json` | `outputs/p13b-adapt-churn-search/a005-s005/organism_scores.json` |
| a020-s005 | `outputs/p13b-adapt-churn-search/a020-s005/organism_report.md` | `outputs/p13b-adapt-churn-search/a020-s005/field_report.md` | `outputs/p13b-adapt-churn-search/a020-s005/classifier.json` | `outputs/p13b-adapt-churn-search/a020-s005/organism_scores.json` |
| a065-s005 | `outputs/p13b-adapt-churn-search/a065-s005/organism_report.md` | `outputs/p13b-adapt-churn-search/a065-s005/field_report.md` | `outputs/p13b-adapt-churn-search/a065-s005/classifier.json` | `outputs/p13b-adapt-churn-search/a065-s005/organism_scores.json` |
| a020-s030 | `outputs/p13b-adapt-churn-search/a020-s030/organism_report.md` | `outputs/p13b-adapt-churn-search/a020-s030/field_report.md` | `outputs/p13b-adapt-churn-search/a020-s030/classifier.json` | `outputs/p13b-adapt-churn-search/a020-s030/organism_scores.json` |
| a065-s030 | `outputs/p13b-adapt-churn-search/a065-s030/organism_report.md` | `outputs/p13b-adapt-churn-search/a065-s030/field_report.md` | `outputs/p13b-adapt-churn-search/a065-s030/classifier.json` | `outputs/p13b-adapt-churn-search/a065-s030/organism_scores.json` |
| a065-s100 | `outputs/p13b-adapt-churn-search/a065-s100/organism_report.md` | `outputs/p13b-adapt-churn-search/a065-s100/field_report.md` | `outputs/p13b-adapt-churn-search/a065-s100/classifier.json` | `outputs/p13b-adapt-churn-search/a065-s100/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-adapt-churn-search/summary.json`
- `summary.tsv`: `outputs/p13b-adapt-churn-search/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-adapt-churn-search/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-adapt-churn-search/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-adapt-churn-search/summary.md`