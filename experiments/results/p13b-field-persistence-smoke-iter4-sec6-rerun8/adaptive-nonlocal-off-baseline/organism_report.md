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
- Rg_tail_median: `12.9283` (gate min `8`; margin `4.92831`)
- Aq_tail_median: `0.0500488` (gate min `0.03`; margin `0.0200488`)
- fp_tail_samples: `3`
- Hn_tail_median: `0.965586`
- ring_tail_median: `1.02032`
- cortexJ_tail_median: `0.796987`
- Rg_tail_cv: `0.0305361`
- Aq_tail_cv: `0`
- S_morph: `0.969925`
- S_edge (ring_tail_median): `0.520309`
- score_field: `0.710395`

## 3) Failure Mode Classifier

- mode: `undetermined`
- confidence: `0.0`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.580515`
- score_org_min: `0`
- margin_score_org: `0.580515`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-off-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-off-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-off-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/adaptive-nonlocal-off-baseline/field_series.npz`