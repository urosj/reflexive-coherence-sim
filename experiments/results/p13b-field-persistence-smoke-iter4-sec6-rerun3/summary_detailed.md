# Field Persistence Ablation Detailed Summary

## 0) Notes

- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.
- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.

## 1) Source `C_direct`

- cases: `4`
- status_ok: `4`
- decision_pass: `0`
- mode_counts: `{'undetermined': 4}`

| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mode_evidence_missing | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | margin_Rg | margin_Aq | margin_score_org |
|---|---|---:|---:|---:|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed-nonlocal-off-baseline | ok | 0.711446 | 0.00981078 | 0 | Fail | undetermined | True | True | derived | ['mask'] | 5.13743 | 0.0507812 | 0.991666 | 1.31632 | 0.56419 | 0 | 0 | 0 | nan | -2.86257 | 0.0207813 | 0 |
| fixed-nonlocal-on-baseline | ok | 0.711446 | 0.0100046 | 0 | Fail | undetermined | True | True | derived | ['mask'] | 5.35206 | 0.0507812 | 0.991787 | 1.36423 | 0.56419 | 0 | 0 | 0 | nan | -2.64794 | 0.0207813 | 0 |
| adaptive-nonlocal-off-baseline | ok | 0.711446 | 0.00981078 | 0 | Fail | undetermined | True | False | telemetry | [] | 5.13743 | 0.0507812 | 0.991666 | 1.31632 | 0.56419 | 0 | 0 | 0 | nan | -2.86257 | 0.0207813 | 0 |
| adaptive-nonlocal-on-baseline | ok | 0.711446 | 0.0100046 | 0 | Fail | undetermined | True | False | telemetry | [] | 5.35206 | 0.0507812 | 0.991787 | 1.36423 | 0.56419 | 0 | 0 | 0 | nan | -2.64794 | 0.0207813 | 0 |

### Case Artifacts

| case | organism_report | field_report | classifier_json | organism_scores |
|---|---|---|---|---|
| fixed-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/fixed-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/fixed-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/fixed-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/fixed-nonlocal-off-baseline/organism_scores.json` |
| fixed-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/fixed-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/fixed-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/fixed-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/fixed-nonlocal-on-baseline/organism_scores.json` |
| adaptive-nonlocal-off-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-off-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-off-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-off-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-off-baseline/organism_scores.json` |
| adaptive-nonlocal-on-baseline | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-on-baseline/organism_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-on-baseline/field_report.md` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-on-baseline/classifier.json` | `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-on-baseline/organism_scores.json` |

## 2) Summary Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/summary.md`