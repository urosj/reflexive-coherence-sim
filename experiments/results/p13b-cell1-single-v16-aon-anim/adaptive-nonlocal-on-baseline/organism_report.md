# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.885647`
- input_mode: `telemetry`
- steps: `1` -> `200`
- stable_frac: `0.995`
- alive_frac: `1`
- turnover_norm: `0.00167504`
- I_mass_cv: `0.113911`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `25.2464` (gate min `8`; margin `17.2464`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- fp_tail_samples: `5`
- Hn_tail_median: `0.911097`
- ring_tail_median: `1.1078`
- cortexJ_tail_median: `0.897664`
- Rg_tail_cv: `0.00201942`
- Aq_tail_cv: `0`
- S_morph: `0.997983`
- S_edge (ring_tail_median): `0.606157`
- score_field: `0.777775`

## 3) Failure Mode Classifier

- mode: `internal_implosion`
- confidence: `1.0`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.688835`
- score_org_min: `0`
- margin_score_org: `0.688835`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-cell1-single-v16-aon-anim/adaptive-nonlocal-on-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-cell1-single-v16-aon-anim/adaptive-nonlocal-on-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-cell1-single-v16-aon-anim/adaptive-nonlocal-on-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-cell1-single-v16-aon-anim/adaptive-nonlocal-on-baseline/field_series.npz`