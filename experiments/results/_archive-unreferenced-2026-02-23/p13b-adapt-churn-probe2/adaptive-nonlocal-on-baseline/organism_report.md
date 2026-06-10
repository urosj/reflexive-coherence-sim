# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.919156`
- input_mode: `telemetry`
- steps: `1` -> `120`
- stable_frac: `0.991667`
- alive_frac: `1`
- turnover_norm: `0.000933707`
- I_mass_cv: `0.0745309`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `79.9922` (gate min `8`; margin `71.9922`)
- Aq_tail_median: `0.0500488` (gate min `0.03`; margin `0.0200488`)
- Hn_tail_median: `0.956019`
- ring_tail_median: `1.1208`
- cortexJ_tail_median: `0.952771`
- Rg_tail_cv: `0.022831`
- Aq_tail_cv: `0.000852344`
- S_morph: `0.975763`
- S_edge (ring_tail_median): `0.618505`
- score_field: `0.776862`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.249999999875`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.714057`
- score_org_min: `0`
- margin_score_org: `0.714057`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/field_series.npz`