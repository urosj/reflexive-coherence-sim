# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.862328`
- input_mode: `telemetry`
- steps: `1` -> `200`
- stable_frac: `1`
- alive_frac: `1`
- turnover_norm: `0.00111669`
- I_mass_cv: `0.146445`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `25.9638` (gate min `8`; margin `17.9638`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- Hn_tail_median: `0.896681`
- ring_tail_median: `1.16508`
- cortexJ_tail_median: `0.831431`
- Rg_tail_cv: `0.0302133`
- Aq_tail_cv: `0`
- S_morph: `0.970239`
- S_edge (ring_tail_median): `0.659333`
- score_field: `0.799819`

## 3) Failure Mode Classifier

- mode: `internal_implosion`
- confidence: `0.99999999975`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.689706`
- score_org_min: `0`
- margin_score_org: `0.689706`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/field_series.npz`