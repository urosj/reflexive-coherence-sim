# Field Failure-Mode Classifier

## 0) Decision

- mode: `internal_implosion`
- confidence: `1.0000`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- fp_tail_samples: `50`
- fp_failure_detected: `True`
- undetermined_reason: `[]`
- corr_RM_Rg_tail: `0.220466`
- corr_RM_Rg_full: `0.204674`
- delta_Rg_tail: `1.04204`
- delta_RM_tail: `0`
- delta_p2r_tail: `-1.31585`
- delta_Hn_tail: `-0.00838038`
- delta_Rg_full: `-4.64161`
- delta_RM_full: `0`
- delta_p2r_full: `-4.59818`
- delta_Hn_full: `-0.0619991`
- Rg_drop_frac_full: `0.190225`
- p2r_ratio_full: `0.807494`
- Hn_drop_full: `0.0619991`
- slope_Rg_tail: `0.00384084`
- slope_RM_tail: `-3.65106e-06`
- slope_p2r_tail: `-0.00569264`
- slope_Hn_tail: `-3.71963e-05`
- slope_Rg_full: `-0.00437041`
- slope_RM_full: `-1.17855e-06`
- slope_p2r_full: `0.000788637`
- slope_Hn_full: `-5.29477e-05`
- mask_churn_tail_median: `0`
- mask_churn_fullrun_mean: `0.0114455`
- mask_churn_max: `0.0463257`
- corr_RM_lag1_Rg_full: `0.178268`
- corr_RM_lag2_Rg_full: `0.163601`
- corr_RM_lag5_Rg_full: `0.213448`
- corr_RM_lag1_pairs: `199`
- corr_RM_lag2_pairs: `198`
- corr_RM_lag5_pairs: `195`
- corr_lag_max_supported: `5`
- delta_Rg_after_update_mean: `-0.254676`
- delta_RM_at_update_mean: `-0.000167382`
- delta_RM_update_min: `-0.0132232`
- delta_RM_update_frac_negative: `0.506329`
- delta_Rg_update_mean_given_RM_shrink: `-0.560002`
- contractile_evidence: `8.47505e-05`
- mask_update_event_count_from_churn: `79`
- internal_size_signal: `True`
- internal_peak_signal: `False`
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
- domain_rg: `-1.05204`
- domain_corr: `-0.379534`
- internal_rm_flat: `0.001`
- internal_rg: `4.63161`
- internal_p2r: `-0.00921136`
- internal_hn: `0.0519991`
- mixed_rm: `-0.001`
- mixed_rg: `-1.05204`
- mixed_shape: `0.00738038`