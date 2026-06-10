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
- delta_Rg_tail: `0.271174`
- delta_RM_tail: `0`
- delta_p2r_tail: `-0.0246185`
- delta_Hn_tail: `0.000617567`
- delta_Rg_full: `1.15678`
- delta_RM_full: `0`
- delta_p2r_full: `-0.187936`
- delta_Hn_full: `0.00106904`
- slope_Rg_tail: `0.0158345`
- slope_RM_tail: `0`
- slope_p2r_tail: `-0.00168331`
- slope_Hn_tail: `4.01104e-05`
- slope_Rg_full: `0.0160519`
- slope_RM_full: `0`
- slope_p2r_full: `-0.00294924`
- slope_Hn_full: `1.46236e-05`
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
- domain_rg: `-0.281174`
- domain_corr: `nan`
- internal_rm_flat: `0.001`
- internal_rg: `-0.281174`
- internal_p2r: `-0.124619`
- internal_hn: `-0.00161757`
- mixed_rm: `-0.001`
- mixed_rg: `-0.281174`
- mixed_shape: `-0.00161757`