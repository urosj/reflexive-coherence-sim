# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.712194`
- input_mode: `telemetry`
- steps: `1` -> `1000`
- stable_frac: `0.999`
- alive_frac: `1`
- turnover_norm: `0.001001`
- I_mass_cv: `0.336903`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `25.0795` (gate min `8`; margin `17.0795`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- fp_tail_samples: `50`
- Hn_tail_median: `0.906415`
- ring_tail_median: `1.28614`
- cortexJ_tail_median: `0.444319`
- Rg_tail_cv: `0.00683849`
- Aq_tail_cv: `0`
- S_morph: `0.993185`
- S_edge (ring_tail_median): `0.758518`
- S_edge calibration (ring->score, center=1, scale=0.25): `0.5->0.119203, 1.0->0.5, 1.5->0.880797`
- score_field: `0.867957`

## 3) Failure Mode Classifier

- mode: `internal_implosion`
- confidence: `None`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.618153`
- score_org_min: `0`
- margin_score_org: `0.618153`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/v17-cell1-rotation-area2-ring-strong-s1000/area-half/organism_scores.json`
- persistence_score.json: `outputs/v17-cell1-rotation-area2-ring-strong-s1000/area-half/persistence_score.json`
- field_scores.json: `outputs/v17-cell1-rotation-area2-ring-strong-s1000/area-half/field_scores.json`
- field_series.npz: `outputs/v17-cell1-rotation-area2-ring-strong-s1000/area-half/field_series.npz`