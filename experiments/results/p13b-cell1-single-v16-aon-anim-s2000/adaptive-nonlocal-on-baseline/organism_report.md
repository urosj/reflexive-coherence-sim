# Organism Persistence Report

## 1) Identity Persistence

- score_id: `0.734437`
- input_mode: `telemetry`
- steps: `1` -> `2000`
- stable_frac: `0.9995`
- alive_frac: `1`
- turnover_norm: `0.000472458`
- I_mass_cv: `0.307442`

## 2) Field Persistence

- source_field: `C_direct`
- Rg_tail_median: `19.059` (gate min `8`; margin `11.059`)
- Aq_tail_median: `0.0500031` (gate min `0.03`; margin `0.0200031`)
- fp_tail_samples: `50`
- Hn_tail_median: `0.830588`
- ring_tail_median: `0.251046`
- cortexJ_tail_median: `0.713705`
- Rg_tail_cv: `0.0381146`
- Aq_tail_cv: `4.27217e-05`
- S_morph: `0.96252`
- S_edge (ring_tail_median): `0.0476152`
- score_field: `0.214081`

## 3) Failure Mode Classifier

- mode: `internal_implosion`
- confidence: `1.0`

## 4) Composite Decision

- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.
- hard_gate_pass: `True`
- score_org: `0.157229`
- score_org_min: `0`
- margin_score_org: `0.157229`
- decision_org: `Pass`

## 5) Artifacts

- organism_scores.json: `outputs/p13b-cell1-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/organism_scores.json`
- persistence_score.json: `outputs/p13b-cell1-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/persistence_score.json`
- field_scores.json: `outputs/p13b-cell1-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/field_scores.json`
- field_series.npz: `outputs/p13b-cell1-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/field_series.npz`