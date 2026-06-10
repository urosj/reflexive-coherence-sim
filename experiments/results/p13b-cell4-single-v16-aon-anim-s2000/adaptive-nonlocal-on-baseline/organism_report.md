# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.454632`
- input_mode: `telemetry`
- steps: `1` -> `2000`
- stable_frac: `0.6405`
- alive_frac: `1`
- turnover_norm: `0.000555833`
- I_mass_cv: `0.341928`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `20.9639` (gate min `8`; margin `12.9639`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- fp_tail_samples: `50`
- Hn_tail_median: `0.810404`
- ring_tail_median: `0.46333`
- cortexJ_tail_median: `0.762311`
- Rg_tail_cv: `0.0260014`
- Aq_tail_cv: `0`
- S_morph: `0.974334`
- S_edge (ring_tail_median): `0.104642`
- score_field: `0.319306`

## 3) Failure Mode Classifier

- mode: `internal_implosion`
- confidence: `1.0`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.145166`
- score_org_min: `0`
- margin_score_org: `0.145166`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-cell4-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-cell4-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-cell4-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-cell4-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/field_series.npz`