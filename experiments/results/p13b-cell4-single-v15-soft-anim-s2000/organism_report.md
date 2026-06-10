# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.808455`
- input_mode: `telemetry`
- steps: `1` -> `2000`
- stable_frac: `0.9995`
- alive_frac: `1`
- turnover_norm: `0.000361292`
- I_mass_cv: `0.211589`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `32.5462` (gate min `8`; margin `24.5462`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- fp_tail_samples: `50`
- Hn_tail_median: `0.798633`
- ring_tail_median: `0.833449`
- cortexJ_tail_median: `0.67991`
- Rg_tail_cv: `0.00512137`
- Aq_tail_cv: `0`
- S_morph: `0.989467`
- S_edge (ring_tail_median): `0.339347`
- S_edge calibration (ring->score, center=1, scale=0.25): `0.5->0.119203, 1.0->0.5, 1.5->0.880797`
- score_field: `0.579459`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.3333333333333333`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.468467`
- score_org_min: `0`
- margin_score_org: `0.468467`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-cell4-single-v15-soft-anim-s2000/organism_scores.json`
- persistence_score.json: `outputs/p13b-cell4-single-v15-soft-anim-s2000/persistence_score.json`
- field_scores.json: `outputs/p13b-cell4-single-v15-soft-anim-s2000/field_scores.json`
- field_series.npz: `outputs/p13b-cell4-single-v15-soft-anim-s2000/field_series.npz`