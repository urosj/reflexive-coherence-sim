# Field Failure-Mode Classifier

## 0) Decision

- mode: `undetermined`
- confidence: `0.3333`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- fp_tail_samples: `50`
- fp_failure_detected: `False`
- undetermined_reason: `['mask_static', 'no_size_collapse_signal', 'no_peakiness_rise', 'no_strong_Rg_slope']`
- corr_RM_Rg_tail: `nan`
- corr_RM_Rg_full: `nan`
- delta_Rg_tail: `-0.0296476`
- delta_RM_tail: `0`
- delta_p2r_tail: `-0.416553`
- delta_Hn_tail: `-0.00151763`
- delta_Rg_full: `0.096254`
- delta_RM_full: `0`
- delta_p2r_full: `-10.9612`
- delta_Hn_full: `-0.0744433`
- Rg_drop_frac_full: `-0.00296239`
- p2r_ratio_full: `0.456033`
- Hn_drop_full: `0.0744433`
- slope_Rg_tail: `-0.000218561`
- slope_RM_tail: `0`
- slope_p2r_tail: `-0.00229948`
- slope_Hn_tail: `-8.41073e-06`
- slope_Rg_full: `-0.000767574`
- slope_RM_full: `0`
- slope_p2r_full: `-0.0119953`
- slope_Hn_full: `-6.73404e-05`
- mask_churn_tail_median: `0`
- mask_churn_fullrun_mean: `0`
- mask_churn_max: `0`
- corr_RM_lag1_Rg_full: `nan`
- corr_RM_lag2_Rg_full: `nan`
- corr_RM_lag5_Rg_full: `nan`
- corr_RM_lag1_pairs: `199`
- corr_RM_lag2_pairs: `198`
- corr_RM_lag5_pairs: `195`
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
- mode_evidence_domain: `0`
- mode_evidence_internal: `0.333333`
- mixed_driver_hint: `unclear`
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
- domain_rg: `0.0196476`
- domain_corr: `nan`
- internal_rm_flat: `0.001`
- internal_rg: `-0.00923243`
- internal_p2r: `-0.0219953`
- internal_hn: `0.0644433`
- mixed_rm: `-0.001`
- mixed_rg: `0.0196476`
- mixed_shape: `0.000517628`