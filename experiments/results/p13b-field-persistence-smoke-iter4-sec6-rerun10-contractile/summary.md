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
| fixed-nonlocal-off-baseline | ok | 0.59975 | Pass | undetermined | 13.2601 | 0.0500488 |
| fixed-nonlocal-on-baseline | ok | 0.597922 | Pass | undetermined | 13.179 | 0.0500488 |
| adaptive-nonlocal-off-baseline | ok | 0.59975 | Pass | undetermined | 13.2601 | 0.0500488 |
| adaptive-nonlocal-on-baseline | ok | 0.597922 | Pass | undetermined | 13.179 | 0.0500488 |
| adaptive-stress | ok | 0.399827 | Pass | undetermined | 12.6258 | 0.0500488 |

## 3) Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary.md`
- `summary_detailed.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary_detailed.md`