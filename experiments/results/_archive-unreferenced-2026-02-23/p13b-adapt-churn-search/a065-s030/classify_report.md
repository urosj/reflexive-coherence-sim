# Field Failure-Mode Classifier

## 0) Decision

- mode: `undetermined`
- confidence: `0.2500`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- undetermined_reason: `['mask_static', 'no_peakiness_rise', 'no_entropy_drop']`
- corr_RM_Rg_tail: `nan`
- corr_RM_Rg_full: `nan`
- delta_Rg_tail: `-2.10812`
- delta_RM_tail: `0`
- delta_p2r_tail: `-0.090583`
- delta_Hn_tail: `0.000560674`
- delta_Rg_full: `22.291`
- delta_RM_full: `0`
- delta_p2r_full: `-0.418415`
- delta_Hn_full: `0.00159729`
- slope_Rg_tail: `-0.0974335`
- slope_RM_tail: `0`
- slope_p2r_tail: `-0.00498805`
- slope_Hn_tail: `3.34537e-05`
- slope_Rg_full: `0.319937`
- slope_RM_full: `0`
- slope_p2r_full: `-0.00622589`
- slope_Hn_full: `3.33114e-05`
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
- domain_rg: `2.09812`
- domain_corr: `nan`
- internal_rm_flat: `0.001`
- internal_rg: `2.09812`
- internal_p2r: `-0.190583`
- internal_hn: `-0.00156067`
- mixed_rm: `-0.001`
- mixed_rg: `2.09812`
- mixed_shape: `-0.00156067`