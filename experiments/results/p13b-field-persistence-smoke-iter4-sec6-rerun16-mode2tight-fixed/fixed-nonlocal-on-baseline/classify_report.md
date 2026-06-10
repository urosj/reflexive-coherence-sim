# Field Failure-Mode Classifier

## 0) Decision

- mode: `undetermined`
- confidence: `0.2000`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `True`
- fp_mask_evidence_source: `derived`
- fp_mode_evidence_missing: `['mask']`
- fp_tail_samples: `3`
- fp_failure_detected: `False`
- undetermined_reason: `['mask_evidence_missing', 'no_size_collapse_signal', 'no_peakiness_rise', 'no_strong_Rg_slope']`
- corr_RM_Rg_tail: `nan`
- corr_RM_Rg_full: `nan`
- delta_Rg_tail: `nan`
- delta_RM_tail: `nan`
- delta_p2r_tail: `nan`
- delta_Hn_tail: `nan`
- delta_Rg_full: `2.53371`
- delta_RM_full: `0`
- delta_p2r_full: `0.15562`
- delta_Hn_full: `-0.012001`
- Rg_drop_frac_full: `-0.238077`
- p2r_ratio_full: `1.04617`
- Hn_drop_full: `0.012001`
- slope_Rg_tail: `-0.000290413`
- slope_RM_tail: `0`
- slope_p2r_tail: `-0.0197339`
- slope_Hn_tail: `-0.000216302`
- slope_Rg_full: `0.0719203`
- slope_RM_full: `0`
- slope_p2r_full: `0.00566424`
- slope_Hn_full: `-0.000274138`
- mask_churn_tail_median: `0`
- mask_churn_fullrun_mean: `0`
- mask_churn_max: `0`
- corr_RM_lag1_Rg_full: `nan`
- corr_RM_lag2_Rg_full: `nan`
- corr_RM_lag5_Rg_full: `nan`
- corr_RM_lag1_pairs: `7`
- corr_RM_lag2_pairs: `6`
- corr_RM_lag5_pairs: `3`
- corr_lag_max_supported: `5`
- delta_Rg_after_update_mean: `nan`
- delta_RM_at_update_mean: `nan`
- delta_RM_update_min: `nan`
- delta_RM_update_frac_negative: `nan`
- delta_Rg_update_mean_given_RM_shrink: `nan`
- contractile_evidence: `nan`
- mask_update_event_count_from_churn: `0`
- internal_size_signal: `False`
- internal_peak_signal: `False`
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
- internal_rg: `-0.0819203`
- internal_p2r: `-0.00433576`
- internal_hn: `0.00200101`
- mixed_rm: `nan`
- mixed_rg: `nan`
- mixed_shape: `-inf`