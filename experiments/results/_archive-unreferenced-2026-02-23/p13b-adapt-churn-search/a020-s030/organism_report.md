# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.643156`
- input_mode: `telemetry`
- steps: `1` -> `120`
- stable_frac: `0.816667`
- alive_frac: `0.991667`
- turnover_norm: `0.000933707`
- I_mass_cv: `0.229074`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `38.1114` (gate min `8`; margin `30.1114`)
- Aq_tail_median: `0.0500488` (gate min `0.03`; margin `0.0200488`)
- Hn_tail_median: `0.998481`
- ring_tail_median: `1.12366`
- cortexJ_tail_median: `0.910524`
- Rg_tail_cv: `0.0319209`
- Aq_tail_cv: `0.0012164`
- S_morph: `0.96623`
- S_edge (ring_tail_median): `0.621194`
- score_field: `0.774736`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.124999999875`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.498277`
- score_org_min: `0`
- margin_score_org: `0.498277`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-search/a020-s030/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-search/a020-s030/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-search/a020-s030/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-search/a020-s030/field_series.npz`