# Field Persistence Ablation Summary

## 0) Notes

- Identity and field persistence are separate axes; composite decision is shown in `decision_org`.
- Sources are split by `source_field` to avoid mixing `C_direct` and `J_proxy` rows.
- Prefer `fp_*` columns for field-persistence values in mixed-schema downstream tables.
- Event-audit vectors stay in per-case `classifier.json`; tables expose compact strings and scalar aggregates only.

## 1) Cases

- total_cases: `1`
- source_groups: `C_direct`

## 2) Source: `C_direct`

| case | status | score_org | decision_org | mode_classifier | Rg_tail | Aq_tail |
|---|---|---:|---|---|---:|---:|
| adaptive-nonlocal-on-baseline | ok | 0.145166 | Pass | internal_implosion | 20.9639 | 0.0500031 |

## 3) Artifacts

- `summary.json`: `outputs/p13b-cell4-single-v16-aon-anim-s2000/summary.json`
- `summary.tsv`: `outputs/p13b-cell4-single-v16-aon-anim-s2000/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-cell4-single-v16-aon-anim-s2000/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-cell4-single-v16-aon-anim-s2000/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-cell4-single-v16-aon-anim-s2000/summary.md`
- `summary_detailed.md`: `outputs/p13b-cell4-single-v16-aon-anim-s2000/summary_detailed.md`