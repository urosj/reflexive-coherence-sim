# Field Persistence Ablation Summary

## 0) Notes

- Identity and field persistence are separate axes; composite decision is shown in `decision_org`.
- Sources are split by `source_field` to avoid mixing `C_direct` and `J_proxy` rows.
- Prefer `fp_*` columns for field-persistence values in mixed-schema downstream tables.

## 1) Cases

- total_cases: `5`
- source_groups: `C_direct`

## 2) Source: `C_direct`

| case | status | score_org | decision_org | mode_classifier | Rg_tail | Aq_tail |
|---|---|---:|---|---|---:|---:|
| fixed-nonlocal-off-baseline | ok | 0.00699994 | Pass | undetermined | 13.5652 | 0.0500488 |
| fixed-nonlocal-on-baseline | ok | 0.00686654 | Pass | undetermined | 13.1732 | 0.0500488 |
| adaptive-nonlocal-off-baseline | ok | 0.00699994 | Pass | undetermined | 13.5652 | 0.0500488 |
| adaptive-nonlocal-on-baseline | ok | 0.00686654 | Pass | undetermined | 13.1732 | 0.0500488 |
| adaptive-stress | ok | 0.00641658 | Pass | undetermined | 13.7224 | 0.0500488 |

## 3) Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7/summary.md`
- `summary_detailed.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7/summary_detailed.md`