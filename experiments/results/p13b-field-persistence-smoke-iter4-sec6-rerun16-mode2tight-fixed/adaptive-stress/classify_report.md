# Field Failure-Mode Classifier

## 0) Decision

- mode: `undetermined`
- confidence: `0.2272`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- fp_tail_samples: `3`
- fp_failure_detected: `False`
- undetermined_reason: `['mask_updates_without_net_contraction', 'no_size_collapse_signal', 'no_strong_Rg_slope']`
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
- Rg_drop_frac_full: `-0.223892`
- p2r_ratio_full: `1.10238`
- Hn_drop_full: `0.00349032`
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
- delta_RM_update_min: `-0.0264464`
- delta_RM_update_frac_negative: `0.5`
- delta_Rg_update_mean_given_RM_shrink: `-0.433642`
- contractile_evidence: `0`
- mask_update_event_count_from_churn: `2`
- internal_size_signal: `False`
- internal_peak_signal: `True`
- internal_entropy_signal: `True`
- internal_signal: `False`
- domain_driver_contractile: `False`
- data_source_field: `C_direct`

## 2) Thresholds

- delta_rg_thr: `0.01`
- delta_rm_thr: `0.001`
- delta_p2r_thr: `0.1`
- delta_hn_thr: `0.001`
- corr_min: `0.6`
- rg_drop_frac_min: `0.05`
- rg_slope_min: `0.01`
- p2r_slope_min: `0.01`
- p2r_ratio_min: `1.1`
- hn_drop_min: `0.01`
- hn_slope_min: `0.0001`
- contractile_evidence_min: `0.001`
- rm_negative_frac_min: `0.6`
- min_mode_samples: `8`

## 3) Margins

- domain_rm: `nan`
- domain_rg: `nan`
- domain_corr: `nan`
- internal_rm_flat: `nan`
- internal_rg: `-0.0854815`
- internal_p2r: `0.0036295`
- internal_hn: `2.08773e-05`
- mixed_rm: `nan`
- mixed_rg: `nan`
- mixed_shape: `-inf`