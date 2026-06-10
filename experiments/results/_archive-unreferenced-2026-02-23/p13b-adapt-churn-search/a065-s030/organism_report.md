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
- Rg_tail_median: `35.0275` (gate min `8`; margin `27.0275`)
- Aq_tail_median: `0.0500488` (gate min `0.03`; margin `0.0200488`)
- Hn_tail_median: `0.998048`
- ring_tail_median: `1.13376`
- cortexJ_tail_median: `0.910323`
- Rg_tail_cv: `0.0328501`
- Aq_tail_cv: `0.00279387`
- S_morph: `0.962291`
- S_edge (ring_tail_median): `0.63066`
- score_field: `0.779024`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.249999999875`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.699947`
- score_org_min: `0`
- margin_score_org: `0.699947`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-search/a065-s030/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-search/a065-s030/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-search/a065-s030/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-search/a065-s030/field_series.npz`