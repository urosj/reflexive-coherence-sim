# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.844707`
- input_mode: `telemetry`
- steps: `1` -> `80`
- stable_frac: `1`
- alive_frac: `1`
- turnover_norm: `0.00562588`
- I_mass_cv: `0.160327`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `12.6258` (gate min `8`; margin `4.62577`)
- Aq_tail_median: `0.0500488` (gate min `0.03`; margin `0.0200488`)
- fp_tail_samples: `3`
- Hn_tail_median: `0.973373`
- ring_tail_median: `0.727745`
- cortexJ_tail_median: `0.919312`
- Rg_tail_cv: `0.103077`
- Aq_tail_cv: `0.00686511`
- S_morph: `0.889756`
- S_edge (ring_tail_median): `0.251803`
- score_field: `0.473332`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.0`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.399827`
- score_org_min: `0`
- margin_score_org: `0.399827`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-stress/organism_scores.json`
- persistence_score.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-stress/persistence_score.json`
- field_scores.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-stress/field_scores.json`
- field_series.npz: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/adaptive-stress/field_series.npz`