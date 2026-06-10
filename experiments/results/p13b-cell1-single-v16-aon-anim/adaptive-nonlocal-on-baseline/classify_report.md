# Field Failure-Mode Classifier

## 0) Decision

- mode: `internal_implosion`
- confidence: `1.0000`

## 1) Tail Features

- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mode_evidence_missing: `[]`
- fp_tail_samples: `5`
- fp_failure_detected: `True`
- undetermined_reason: `[]`
- corr_RM_Rg_tail: `0.693319`
- corr_RM_Rg_full: `0.265032`
- delta_Rg_tail: `0.0521017`
- delta_RM_tail: `0`
- delta_p2r_tail: `0.646109`
- delta_Hn_tail: `4.34246e-05`
- delta_Rg_full: `-1.59605`
- delta_RM_full: `0`
- delta_p2r_full: `2.28122`
- delta_Hn_full: `-0.00047728`
- Rg_drop_frac_full: `0.0593472`
- p2r_ratio_full: `1.37701`
- Hn_drop_full: `0.00047728`
- slope_Rg_tail: `6.73296e-05`
- slope_RM_tail: `-8.81546e-05`
- slope_p2r_tail: `0.0262495`
- slope_Hn_tail: `-8.76024e-06`
- slope_Rg_full: `-0.0340975`
- slope_RM_full: `-5.30253e-06`
- slope_p2r_full: `0.0269529`
- slope_Hn_full: `-8.74399e-06`
- mask_churn_tail_median: `0`
- mask_churn_fullrun_mean: `0.00573409`
- mask_churn_max: `0.015564`
- corr_RM_lag1_Rg_full: `0.200366`
- corr_RM_lag2_Rg_full: `0.139751`
- corr_RM_lag5_Rg_full: `0.322455`
- corr_RM_lag1_pairs: `19`
- corr_RM_lag2_pairs: `18`
- corr_RM_lag5_pairs: `15`
- corr_lag_max_supported: `5`
- delta_Rg_after_update_mean: `-1.53868`
- delta_RM_at_update_mean: `-0.000629676`
- delta_RM_update_min: `-0.00440773`
- delta_RM_update_frac_negative: `0.571429`
- delta_Rg_update_mean_given_RM_shrink: `-2.90581`
- contractile_evidence: `0.000359815`
- mask_update_event_count_from_churn: `7`
- internal_size_signal: `True`
- internal_peak_signal: `True`
- internal_entropy_signal: `False`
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
- domain_rg: `-0.0621017`
- domain_corr: `0.0933191`
- internal_rm_flat: `0.001`
- internal_rg: `1.58605`
- internal_p2r: `0.277012`
- internal_hn: `-9.1256e-05`
- mixed_rm: `-0.001`
- mixed_rg: `-0.0621017`
- mixed_shape: `0.546109`