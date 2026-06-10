# Field Persistence Ablation Summary

## 0) Notes

- Identity and field persistence are separate axes; composite decision is shown in `decision_org`.
- Sources are split by `source_field` to avoid mixing `C_direct` and `J_proxy` rows.
- Prefer `fp_*` columns for field-persistence values in mixed-schema downstream tables.

## 1) Cases

- total_cases: `1`
- source_groups: `C_direct`

## 2) Source: `C_direct`

| case | status | score_org | decision_org | mode_classifier | Rg_tail | Aq_tail |
|---|---|---:|---|---|---:|---:|
| adaptive-nonlocal-on-baseline | ok | 0.714057 | Pass | undetermined | 79.9922 | 0.0500488 |

## 3) Artifacts

- `summary.json`: `outputs/p13b-adapt-churn-probe2/summary.json`
- `summary.tsv`: `outputs/p13b-adapt-churn-probe2/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-adapt-churn-probe2/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-adapt-churn-probe2/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-adapt-churn-probe2/summary.md`
- `summary_detailed.md`: `outputs/p13b-adapt-churn-probe2/summary_detailed.md`