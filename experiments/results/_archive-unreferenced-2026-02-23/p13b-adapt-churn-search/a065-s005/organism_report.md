# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.898492`
- input_mode: `telemetry`
- steps: `1` -> `120`
- stable_frac: `0.991667`
- alive_frac: `1`
- turnover_norm: `0.00140056`
- I_mass_cv: `0.0965686`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `8.23575` (gate min `8`; margin `0.235754`)
- Aq_tail_median: `0.0500488` (gate min `0.03`; margin `0.0200488`)
- Hn_tail_median: `0.995725`
- ring_tail_median: `1.1006`
- cortexJ_tail_median: `1.06275`
- Rg_tail_cv: `0.0258647`
- Aq_tail_cv: `0`
- S_morph: `0.974467`
- S_edge (ring_tail_median): `0.599268`
- score_field: `0.764177`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.124999999875`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.686607`
- score_org_min: `0`
- margin_score_org: `0.686607`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-search/a065-s005/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-search/a065-s005/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-search/a065-s005/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-search/a065-s005/field_series.npz`