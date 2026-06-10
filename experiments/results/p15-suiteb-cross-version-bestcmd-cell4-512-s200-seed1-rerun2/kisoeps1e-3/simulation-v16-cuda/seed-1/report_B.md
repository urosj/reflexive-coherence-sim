# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.05`
- beta_triplet: `[1.0, 1.05, 1.1]`

#### 2) Gain-stability outputs
- FRG1_B: `3.6488112941220634`
- FRG2_B: `2.474915345583266`
- FRG_ratio_B: `0.6782798961320565`
- FRG_inc_delta_to_2delta: `4.73936404986452`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.12172010386794352`
- margin_ratio_max_B: `0.5717201038679435`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0736671486460754`
- OCR_global_B: `0.07067523609643173`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.0236671486460754`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.025914737954735756`
- log_detK_mean_median_ref: `-3.652943443129853`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011420435839681886` / `0.00011420435839681886`
- traceK_median_ref / froK_median_ref: `0.00022840872406959534` / `0.00016151245654327795`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011420436203479767` / `0.00011420435839681886`
- lambda2_raw_q10/q50/q90 medians: `0.00011420141163398512` / `0.00011420435839681886` / `0.25131314992904663`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02551098484545946` / `0.030180025845766068`
- detK_raw_q10/q50/q90 medians: `1.304334151797093e-08` / `1.3044013869034643e-08` / `0.06461557000875473`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5713748931884766`
- detK_postshift_q10/q50/q90 medians: `1.2414462275955884e-06` / `1.2414528782755951e-06` / `0.06512504443526268`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011142014409415424` / `0.001114204409532249` / `0.25231313705444336`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.63821029663086`
- deg_detK_frac_ref: `0.38`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0013726030592806637` / `0.02114949095994234` / `0.002217629342339933`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0698028914630413` / `4.832288026809692`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/kisoeps1e-3/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/kisoeps1e-3/simulation-v16-cuda/seed-1/report.md`
