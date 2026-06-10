# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.711446`
- input_mode: `telemetry`
- steps: `1` -> `20`
- stable_frac: `0.95`
- alive_frac: `1`
- turnover_norm: `0.0116959`
- I_mass_cv: `0.271618`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `5.13743` (gate min `8`; margin `-2.86257`)
- Aq_tail_median: `0.0507812` (gate min `0.03`; margin `0.0207813`)
- Hn_tail_median: `0.991666`
- ring_tail_median: `1.31632`
- cortexJ_tail_median: `0.965693`
- Rg_tail_cv: `nan`
- Aq_tail_cv: `nan`
- S_morph: `0.00012341`
- S_edge (ring_tail_median): `0.779933`
- score_field: `0.00981078`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.0`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `False`
- score_org: `0`
- score_org_min: `0`
- margin_score_org: `0`
- decision_org: `Fail`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-off-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-off-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-off-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/adaptive-nonlocal-off-baseline/field_series.npz`