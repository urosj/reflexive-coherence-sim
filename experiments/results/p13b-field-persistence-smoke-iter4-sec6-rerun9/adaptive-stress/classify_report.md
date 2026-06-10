# Field Failure-Mode Classifier

## 0) Decision

- mode: `undetermined`
- confidence: `0.0000`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- fp_tail_samples: `3`
- fp_failure_detected: `False`
- undetermined_reason: `['mask_updates_without_net_contraction', 'no_strong_Rg_slope', 'no_peakiness_rise', 'no_entropy_drop']`
- corr_RM_Rg_tail: `nan`
- corr_RM_Rg_full: `-0.0716173`
- delta_Rg_tail: `nan`
- delta_RM_tail: `nan`
- delta_p2r_tail: `nan`
- delta_Hn_tail: `nan`
- delta_Rg_full: `2.40167`
- delta_RM_full: `0`
- delta_p2r_full: `0.342238`
- delta_Hn_full: `-0.00349032`
- slope_Rg_tail: `0.0441131`
- slope_RM_tail: `0`
- slope_p2r_tail: `0.027515`
- slope_Hn_tail: `-0.000261773`
- slope_Rg_full: `0.0754815`
- slope_RM_full: `-3.14838e-05`
- slope_p2r_full: `0.0136295`
- slope_Hn_full: `-0.000120877`
- mask_churn_tail_median: `0`
- mask_churn_fullrun_mean: `0.0261579`
- mask_churn_max: `0.0915527`
- corr_RM_lag1_Rg_full: `-0.19406`
- corr_RM_lag2_Rg_full: `-0.434527`
- corr_RM_lag5_Rg_full: `nan`
- corr_RM_lag1_pairs: `7`
- corr_RM_lag2_pairs: `6`
- corr_RM_lag5_pairs: `3`
- corr_lag_max_supported: `5`
- delta_Rg_after_update_mean: `0.173248`
- delta_RM_at_update_mean: `0`
- mask_update_event_count_from_churn: `2`

## 2) Thresholds

- delta_rg_thr: `0.01`
- delta_rm_thr: `0.001`
- delta_p2r_thr: `0.1`
- delta_hn_thr: `0.001`
- corr_min: `0.6`

## 3) Margins

- domain_rm: `nan`
- domain_rg: `nan`
- domain_corr: `nan`
- internal_rm_flat: `nan`
- internal_rg: `nan`
- internal_p2r: `nan`
- internal_hn: `nan`
- mixed_rm: `nan`
- mixed_rg: `nan`
- mixed_shape: `-inf`