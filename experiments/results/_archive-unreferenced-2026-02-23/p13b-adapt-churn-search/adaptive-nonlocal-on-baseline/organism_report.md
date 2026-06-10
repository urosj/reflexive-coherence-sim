# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.865979`
- input_mode: `telemetry`
- steps: `1` -> `120`
- stable_frac: `0.991667`
- alive_frac: `1`
- turnover_norm: `0.00186741`
- I_mass_cv: `0.132725`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `26.3724` (gate min `8`; margin `18.3724`)
- Aq_tail_median: `0.234009` (gate min `0.03`; margin `0.204009`)
- Hn_tail_median: `0.993922`
- ring_tail_median: `0.912385`
- cortexJ_tail_median: `0.930046`
- Rg_tail_cv: `0.0103957`
- Aq_tail_cv: `0.0541053`
- S_morph: `0.888157`
- S_edge (ring_tail_median): `0.413271`
- score_field: `0.605847`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.124999999875`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.524651`
- score_org_min: `0`
- margin_score_org: `0.524651`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-search/adaptive-nonlocal-on-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-search/adaptive-nonlocal-on-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-search/adaptive-nonlocal-on-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-search/adaptive-nonlocal-on-baseline/field_series.npz`