# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.814226`
- input_mode: `telemetry`
- steps: `1` -> `2000`
- stable_frac: `0.9995`
- alive_frac: `1`
- turnover_norm: `0.000361292`
- I_mass_cv: `0.204476`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `32.3433` (gate min `8`; margin `24.3433`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- fp_tail_samples: `50`
- Hn_tail_median: `0.800382`
- ring_tail_median: `0.7608`
- cortexJ_tail_median: `0.652918`
- Rg_tail_cv: `0.00327816`
- Aq_tail_cv: `0`
- S_morph: `0.996727`
- S_edge (ring_tail_median): `0.277519`
- S_edge calibration (ring->score, center=1, scale=0.25): `0.5->0.119203, 1.0->0.5, 1.5->0.880797`
- score_field: `0.525938`

## 3) Failure Mode Classifier

- mode: `internal_implosion`
- confidence: `1.0`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.428232`
- score_org_min: `0`
- margin_score_org: `0.428232`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-cell4-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-cell4-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-cell4-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-cell4-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline/field_series.npz`