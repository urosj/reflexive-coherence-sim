# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.633776`
- input_mode: `telemetry`
- steps: `1` -> `120`
- stable_frac: `0.808333`
- alive_frac: `0.991667`
- turnover_norm: `0.000933707`
- I_mass_cv: `0.23351`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `9.05427` (gate min `8`; margin `1.05427`)
- Aq_tail_median: `0.0500488` (gate min `0.03`; margin `0.0200488`)
- Hn_tail_median: `0.995787`
- ring_tail_median: `1.08132`
- cortexJ_tail_median: `1.06027`
- Rg_tail_cv: `0.126148`
- Aq_tail_cv: `0`
- S_morph: `0.881484`
- S_edge (ring_tail_median): `0.580608`
- score_field: `0.7154`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.124999999875`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.453403`
- score_org_min: `0`
- margin_score_org: `0.453403`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-search/a005-s005/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-search/a005-s005/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-search/a005-s005/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-search/a005-s005/field_series.npz`