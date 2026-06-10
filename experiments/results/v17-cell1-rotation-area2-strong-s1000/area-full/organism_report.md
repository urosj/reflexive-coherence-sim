# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.75756`
- input_mode: `telemetry`
- steps: `1` -> `1000`
- stable_frac: `0.999`
- alive_frac: `1`
- turnover_norm: `0.00094539`
- I_mass_cv: `0.275234`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `21.0962` (gate min `8`; margin `13.0962`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- fp_tail_samples: `50`
- Hn_tail_median: `0.879803`
- ring_tail_median: `0.380714`
- cortexJ_tail_median: `0.5868`
- Rg_tail_cv: `0.0225784`
- Aq_tail_cv: `0`
- S_morph: `0.977675`
- S_edge (ring_tail_median): `0.077476`
- S_edge calibration (ring->score, center=1, scale=0.25): `0.5->0.119203, 1.0->0.5, 1.5->0.880797`
- score_field: `0.275221`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `None`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.208496`
- score_org_min: `0`
- margin_score_org: `0.208496`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/v17-cell1-rotation-area2-strong-s1000/area-full/organism_scores.json`
- persistence_score.json: `outputs/v17-cell1-rotation-area2-strong-s1000/area-full/persistence_score.json`
- field_scores.json: `outputs/v17-cell1-rotation-area2-strong-s1000/area-full/field_scores.json`
- field_series.npz: `outputs/v17-cell1-rotation-area2-strong-s1000/area-full/field_series.npz`