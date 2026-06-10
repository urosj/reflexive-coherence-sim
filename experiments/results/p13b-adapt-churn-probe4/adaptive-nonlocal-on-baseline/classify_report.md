# Field Failure-Mode Classifier

## 0) Decision

- mode: `internal_implosion`
- confidence: `1.0000`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- fp_tail_samples: `10`
- fp_failure_detected: `True`
- undetermined_reason: `[]`
- corr_RM_Rg_tail: `nan`
- corr_RM_Rg_full: `-0.574075`
- delta_Rg_tail: `-1.36625`
- delta_RM_tail: `0`
- delta_p2r_tail: `1.59996`
- delta_Hn_tail: `-0.00332389`
- delta_Rg_full: `-8.46406`
- delta_RM_full: `0`
- delta_p2r_full: `2.4878`
- delta_Hn_full: `-0.0213864`
- Rg_drop_frac_full: `0.2364`
- p2r_ratio_full: `1.50935`
- Hn_drop_full: `0.0213864`
- slope_Rg_tail: `-0.0545955`
- slope_RM_tail: `0`
- slope_p2r_tail: `0.062704`
- slope_Hn_tail: `-0.000133216`
- slope_Rg_full: `-0.0852852`
- slope_RM_full: `1.51335e-05`
- slope_p2r_full: `0.029205`
- slope_Hn_full: `-0.000223989`
- mask_churn_tail_median: `0`
- mask_churn_fullrun_mean: `0.000820513`
- mask_churn_max: `0.016064`
- corr_RM_lag1_Rg_full: `-0.564997`
- corr_RM_lag2_Rg_full: `-0.563369`
- corr_RM_lag5_Rg_full: `-0.576694`
- corr_RM_lag1_pairs: `39`
- corr_RM_lag2_pairs: `38`
- corr_RM_lag5_pairs: `35`
- corr_lag_max_supported: `5`
- delta_Rg_after_update_mean: `-0.934393`
- delta_RM_at_update_mean: `0.00440773`
- delta_RM_update_min: `0.00440773`
- delta_RM_update_frac_negative: `0`
- delta_Rg_update_mean_given_RM_shrink: `nan`
- contractile_evidence: `0`
- mask_update_event_count_from_churn: `2`
- internal_size_signal: `True`
- internal_peak_signal: `True`
- internal_entropy_signal: `True`
- internal_signal: `True`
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

- domain_rm: `-0.001`
- domain_rg: `1.35625`
- domain_corr: `nan`
- internal_rm_flat: `0.001`
- internal_rg: `8.45406`
- internal_p2r: `0.409348`
- internal_hn: `0.0113864`
- mixed_rm: `-0.001`
- mixed_rg: `1.35625`
- mixed_shape: `1.49996`