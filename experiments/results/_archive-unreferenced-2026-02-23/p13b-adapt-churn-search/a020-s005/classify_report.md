# Field Failure-Mode Classifier

## 0) Decision

- mode: `undetermined`
- confidence: `0.1250`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- undetermined_reason: `['mask_static', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop']`
- corr_RM_Rg_tail: `nan`
- corr_RM_Rg_full: `nan`
- delta_Rg_tail: `0.749915`
- delta_RM_tail: `0`
- delta_p2r_tail: `-0.0291347`
- delta_Hn_tail: `0.000444868`
- delta_Rg_full: `1.93589`
- delta_RM_full: `0`
- delta_p2r_full: `-0.170109`
- delta_Hn_full: `0.000768724`
- slope_Rg_tail: `0.0462045`
- slope_RM_tail: `0`
- slope_p2r_tail: `-0.00193612`
- slope_Hn_tail: `2.99188e-05`
- slope_Rg_full: `0.0278196`
- slope_RM_full: `0`
- slope_p2r_full: `-0.0027411`
- slope_Hn_full: `8.72884e-06`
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
- domain_rg: `-0.759915`
- domain_corr: `nan`
- internal_rm_flat: `0.001`
- internal_rg: `-0.759915`
- internal_p2r: `-0.129135`
- internal_hn: `-0.00144487`
- mixed_rm: `-0.001`
- mixed_rg: `-0.759915`
- mixed_shape: `-0.00144487`