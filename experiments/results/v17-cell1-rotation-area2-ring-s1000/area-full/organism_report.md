# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.703939`
- input_mode: `telemetry`
- steps: `1` -> `1000`
- stable_frac: `0.999`
- alive_frac: `1`
- turnover_norm: `0.00105661`
- I_mass_cv: `0.348479`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `25.2878` (gate min `8`; margin `17.2878`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- fp_tail_samples: `50`
- Hn_tail_median: `0.903803`
- ring_tail_median: `0.872647`
- cortexJ_tail_median: `0.423955`
- Rg_tail_cv: `0.00586798`
- Aq_tail_cv: `0`
- S_morph: `0.994149`
- S_edge (ring_tail_median): `0.375331`
- S_edge calibration (ring->score, center=1, scale=0.25): `0.5->0.119203, 1.0->0.5, 1.5->0.880797`
- score_field: `0.610848`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `None`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.429999`
- score_org_min: `0`
- margin_score_org: `0.429999`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/v17-cell1-rotation-area2-ring-s1000/area-full/organism_scores.json`
- persistence_score.json: `outputs/v17-cell1-rotation-area2-ring-s1000/area-full/persistence_score.json`
- field_scores.json: `outputs/v17-cell1-rotation-area2-ring-s1000/area-full/field_scores.json`
- field_series.npz: `outputs/v17-cell1-rotation-area2-ring-s1000/area-full/field_series.npz`