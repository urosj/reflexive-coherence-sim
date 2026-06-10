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
- corr_RM_Rg_tail: `0.466161`
- corr_RM_Rg_full: `0.241879`
- delta_Rg_tail: `-0.731591`
- delta_RM_tail: `0`
- delta_p2r_tail: `-0.384501`
- delta_Hn_tail: `-0.0104413`
- delta_Rg_full: `-4.07251`
- delta_RM_full: `0`
- delta_p2r_full: `-7.89343`
- delta_Hn_full: `-0.0743522`
- Rg_drop_frac_full: `0.159787`
- p2r_ratio_full: `0.624675`
- Hn_drop_full: `0.0743522`
- slope_Rg_tail: `-0.00271808`
- slope_RM_tail: `-3.38649e-06`
- slope_p2r_tail: `-0.00205375`
- slope_Hn_tail: `-4.13049e-05`
- slope_Rg_full: `-0.00550612`
- slope_RM_full: `-1.84336e-06`
- slope_p2r_full: `-0.00467766`
- slope_Hn_full: `-6.58105e-05`
- mask_churn_tail_median: `0`
- mask_churn_fullrun_mean: `0.0165921`
- mask_churn_max: `0.0615234`
- corr_RM_lag1_Rg_full: `0.194011`
- corr_RM_lag2_Rg_full: `0.164716`
- corr_RM_lag5_Rg_full: `0.256952`
- corr_RM_lag1_pairs: `199`
- corr_RM_lag2_pairs: `198`
- corr_RM_lag5_pairs: `195`
- corr_lag_max_supported: `5`
- delta_Rg_after_update_mean: `-0.495463`
- delta_RM_at_update_mean: `-0.000223176`
- delta_RM_update_min: `-0.0176309`
- delta_RM_update_frac_negative: `0.506329`
- delta_Rg_update_mean_given_RM_shrink: `-1.26143`
- contractile_evidence: `0.000113001`
- mask_update_event_count_from_churn: `79`
- internal_size_signal: `True`
- internal_peak_signal: `False`
- internal_entropy_signal: `True`
- internal_signal: `True`
- domain_driver_contractile: `False`
- mode_evidence_domain: `0.000113001`
- mode_evidence_internal: `0.666667`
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
- domain_rg: `0.721591`
- domain_corr: `-0.133839`
- internal_rm_flat: `0.001`
- internal_rg: `4.06251`
- internal_p2r: `-0.0146777`
- internal_hn: `0.0643522`
- mixed_rm: `-0.001`
- mixed_rg: `0.721591`
- mixed_shape: `0.00944131`