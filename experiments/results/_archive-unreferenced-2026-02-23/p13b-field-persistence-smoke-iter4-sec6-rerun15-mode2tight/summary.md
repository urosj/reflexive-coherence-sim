# Field Persistence Ablation Summary

## 0) Notes

- Identity and field persistence are separate axes; composite decision is shown in `decision_org`.
- Sources are split by `source_field` to avoid mixing `C_direct` and `J_proxy` rows.
- Prefer `fp_*` columns for field-persistence values in mixed-schema downstream tables.
- Event-audit vectors stay in per-case `classifier.json`; tables expose compact strings and scalar aggregates only.

## 1) Cases

- total_cases: `5`
- source_groups: `unknown`

## 2) Source: `unknown`

| case | status | score_org | decision_org | mode_classifier | Rg_tail | Aq_tail |
|---|---|---:|---|---|---:|---:|
| fixed-nonlocal-off-baseline | error | nan | None | None | nan | nan |
| fixed-nonlocal-on-baseline | error | nan | None | None | nan | nan |
| adaptive-nonlocal-off-baseline | error | nan | None | None | nan | nan |
| adaptive-nonlocal-on-baseline | error | nan | None | None | nan | nan |
| adaptive-stress | error | nan | None | None | nan | nan |

## 3) Artifacts

- `summary.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary.json`
- `summary.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary.tsv`
- `summary_C_direct.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary_C_direct.tsv`
- `summary_J_proxy.tsv`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary_J_proxy.tsv`
- `summary.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary.md`
- `summary_detailed.md`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight/summary_detailed.md`