# Field Failure-Mode Classifier

## 0) Decision

- mode: `domain_contractile`
- confidence: `0.1419`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- fp_tail_samples: `10`
- fp_failure_detected: `True`
- undetermined_reason: `[]`
- corr_RM_Rg_tail: `0.770336`
- corr_RM_Rg_full: `0.404779`
- delta_Rg_tail: `0.562553`
- delta_RM_tail: `0`
- delta_p2r_tail: `4.39794`
- delta_Hn_tail: `-0.00346116`
- delta_Rg_full: `-0.602646`
- delta_RM_full: `0`
- delta_p2r_full: `2.43461`
- delta_Hn_full: `-0.00964254`
- Rg_drop_frac_full: `0.0132703`
- p2r_ratio_full: `1.32571`
- Hn_drop_full: `0.00964254`
- slope_Rg_tail: `0.00519377`
- slope_RM_tail: `-0.000192337`
- slope_p2r_tail: `0.193008`
- slope_Hn_tail: `-0.000132688`
- slope_Rg_full: `-0.00362427`
- slope_RM_full: `-1.19083e-05`
- slope_p2r_full: `0.0462013`
- slope_Hn_full: `-9.83672e-05`
- mask_churn_tail_median: `0`
- mask_churn_fullrun_mean: `0.0110427`
- mask_churn_max: `0.0615234`
- corr_RM_lag1_Rg_full: `0.218655`
- corr_RM_lag2_Rg_full: `0.164455`
- corr_RM_lag5_Rg_full: `0.00566486`
- corr_RM_lag1_pairs: `39`
- corr_RM_lag2_pairs: `38`
- corr_RM_lag5_pairs: `35`
- corr_lag_max_supported: `5`
- delta_Rg_after_update_mean: `-1.08042`
- delta_RM_at_update_mean: `-0.0025187`
- delta_RM_update_min: `-0.0176309`
- delta_RM_update_frac_negative: `0.571429`
- delta_Rg_update_mean_given_RM_shrink: `-2.04261`
- contractile_evidence: `0.00143926`
- mask_update_event_count_from_churn: `7`
- internal_size_signal: `True`
- internal_peak_signal: `True`
- internal_entropy_signal: `False`
- internal_signal: `True`
- domain_driver_contractile: `True`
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

- domain_rm: `-0.001`
- domain_rg: `-0.572553`
- domain_corr: `0.170336`
- internal_rm_flat: `0.001`
- internal_rg: `0.592646`
- internal_p2r: `0.225711`
- internal_hn: `-1.63284e-06`
- mixed_rm: `-0.001`
- mixed_rg: `-0.572553`
- mixed_shape: `4.29794`