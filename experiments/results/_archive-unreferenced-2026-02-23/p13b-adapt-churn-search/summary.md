# Field Persistence Ablation Summary

## 0) Notes

- Identity and field persistence are separate axes; composite decision is shown in `decision_org`.
- Sources are split by `source_field` to avoid mixing `C_direct` and `J_proxy` rows.
- Prefer `fp_*` columns for field-persistence values in mixed-schema downstream tables.

## 1) Cases

- total_cases: `7`
- source_groups: `C_direct`

## 2) Source: `C_direct`

| case | status | score_org | decision_org | mode_classifier | Rg_tail | Aq_tail |
|---|---|---:|---|---|---:|---:|
| adaptive-nonlocal-on-baseline | ok | 0.524651 | Pass | undetermined | 26.3724 | 0.234009 |
| a005-s005 | ok | 0.453403 | Pass | undetermined | 9.05427 | 0.0500488 |
| a020-s005 | ok | 0.485807 | Pass | undetermined | 9.49025 | 0.0500488 |
| a065-s005 | ok | 0.686607 | Pass | undetermined | 8.23575 | 0.0500488 |
| a020-s030 | ok | 0.498277 | Pass | undetermined | 38.1114 | 0.0500488 |
| a065-s030 | ok | 0.699947 | Pass | undetermined | 35.0275 | 0.0500488 |
| a065-s100 | ok | 0.635823 | Pass | undetermined | 21.8252 | 0.264771 |

## 3) Artifacts

- `summary.json`: `outputs/p13b-adapt-churn-search/summary.json`
- `summary.tsv`: `outputs/p13b-adapt-churn-search/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-adapt-churn-search/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-adapt-churn-search/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-adapt-churn-search/summary.md`
- `summary_detailed.md`: `outputs/p13b-adapt-churn-search/summary_detailed.md`