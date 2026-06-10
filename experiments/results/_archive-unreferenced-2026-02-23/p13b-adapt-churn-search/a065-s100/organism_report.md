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
- Rg_tail_median: `21.8252` (gate min `8`; margin `13.8252`)
- Aq_tail_median: `0.264771` (gate min `0.03`; margin `0.234771`)
- Hn_tail_median: `0.989441`
- ring_tail_median: `1.88886`
- cortexJ_tail_median: `0.979366`
- Rg_tail_cv: `0.0509837`
- Aq_tail_cv: `0.306221`
- S_morph: `0.515084`
- S_edge (ring_tail_median): `0.972224`
- score_field: `0.707656`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.124999999875`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.635823`
- score_org_min: `0`
- margin_score_org: `0.635823`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-search/a065-s100/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-search/a065-s100/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-search/a065-s100/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-search/a065-s100/field_series.npz`