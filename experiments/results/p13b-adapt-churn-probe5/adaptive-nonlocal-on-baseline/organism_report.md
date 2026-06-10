# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.935306`
- input_mode: `telemetry`
- steps: `1` -> `200`
- stable_frac: `1`
- alive_frac: `1`
- turnover_norm: `0.000558347`
- I_mass_cv: `0.0660439`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `44.5533` (gate min `8`; margin `36.5533`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- Hn_tail_median: `0.925409`
- ring_tail_median: `0.956724`
- cortexJ_tail_median: `0.791707`
- Rg_tail_cv: `0.0122121`
- Aq_tail_cv: `0`
- S_morph: `0.987862`
- S_edge (ring_tail_median): `0.456832`
- score_field: `0.671779`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.374999999875`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.628319`
- score_org_min: `0`
- margin_score_org: `0.628319`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-adapt-churn-probe5/adaptive-nonlocal-on-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-adapt-churn-probe5/adaptive-nonlocal-on-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-adapt-churn-probe5/adaptive-nonlocal-on-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-adapt-churn-probe5/adaptive-nonlocal-on-baseline/field_series.npz`