# Field Failure-Mode Classifier

## 0) Decision

- mode: `undetermined`
- confidence: `0.3128`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- undetermined_reason: `['mask_static', 'no_strong_Rg_slope']`
- corr_RM_Rg_tail: `nan`
- corr_RM_Rg_full: `nan`
- delta_Rg_tail: `1.65172`
- delta_RM_tail: `0`
- delta_p2r_tail: `0.15024`
- delta_Hn_tail: `-0.00214491`
- delta_Rg_full: `11.7505`
- delta_RM_full: `0`
- delta_p2r_full: `-0.554558`
- delta_Hn_full: `0.00206292`
- slope_Rg_tail: `0.326741`
- slope_RM_tail: `0`
- slope_p2r_tail: `0.021963`
- slope_Hn_tail: `-0.000423904`
- slope_Rg_full: `0.684623`
- slope_RM_full: `0`
- slope_p2r_full: `-0.0193855`
- slope_Hn_full: `8.06642e-05`
- mask_churn_tail_median: `0`
- mask_churn_fullrun_mean: `0`
- mask_churn_max: `0`

## 2) Thresholds

- delta_rg_thr: `0.01`
- delta_rm_thr: `0.001`
- delta_p2r_thr: `0.1`
- delta_hn_thr: `0.001`
- corr_min: `0.6`

## 3) Margins

- domain_rm: `-0.001`
- domain_rg: `-1.66172`
- domain_corr: `nan`
- internal_rm_flat: `0.001`
- internal_rg: `-1.66172`
- internal_p2r: `0.0502404`
- internal_hn: `0.00114491`
- mixed_rm: `-0.001`
- mixed_rg: `-1.66172`
- mixed_shape: `0.0502404`