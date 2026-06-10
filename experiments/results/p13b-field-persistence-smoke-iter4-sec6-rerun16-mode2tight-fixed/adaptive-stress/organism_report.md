# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.817172`
- input_mode: `telemetry`
- steps: `1` -> `80`
- stable_frac: `0.9875`
- alive_frac: `1`
- turnover_norm: `0.00421941`
- I_mass_cv: `0.182998`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `13.417` (gate min `8`; margin `5.41699`)
- Aq_tail_median: `0.0500488` (gate min `0.03`; margin `0.0200488`)
- fp_tail_samples: `3`
- Hn_tail_median: `0.971637`
- ring_tail_median: `1.00864`
- cortexJ_tail_median: `0.862729`
- Rg_tail_cv: `0.0274508`
- Aq_tail_cv: `0`
- S_morph: `0.972923`
- S_edge (ring_tail_median): `0.508642`
- score_field: `0.703469`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.22715838962706844`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.574855`
- score_org_min: `0`
- margin_score_org: `0.574855`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun16-mode2tight-fixed/adaptive-stress/organism_scores.json`
- persistence_score.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun16-mode2tight-fixed/adaptive-stress/persistence_score.json`
- field_scores.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun16-mode2tight-fixed/adaptive-stress/field_scores.json`
- field_series.npz: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun16-mode2tight-fixed/adaptive-stress/field_series.npz`