# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.820594`
- input_mode: `telemetry`
- steps: `1` -> `40`
- stable_frac: `0.975`
- alive_frac: `1`
- turnover_norm: `0.0042735`
- I_mass_cv: `0.165999`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `28.6333` (gate min `8`; margin `20.6333`)
- Aq_tail_median: `0.0500488` (gate min `0.03`; margin `0.0200488`)
- Hn_tail_median: `0.997489`
- ring_tail_median: `1.27411`
- cortexJ_tail_median: `1.04162`
- Rg_tail_cv: `0.0752534`
- Aq_tail_cv: `0.00765635`
- S_morph: `0.913414`
- S_edge (ring_tail_median): `0.749591`
- score_field: `0.827458`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.3128005295565964`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.679007`
- score_org_min: `0`
- margin_score_org: `0.679007`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-probe3/adaptive-nonlocal-on-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-probe3/adaptive-nonlocal-on-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-probe3/adaptive-nonlocal-on-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-probe3/adaptive-nonlocal-on-baseline/field_series.npz`