# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v15-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.05`
- beta_triplet: `[1.0, 1.05, 1.1]`

#### 2) Gain-stability outputs
- FRG1_B: `5.46257152721147`
- FRG2_B: `2.8205978326458254`
- FRG_ratio_B: `0.5163498214338561`
- FRG_inc_delta_to_2delta: `5.626470980313634`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.28365017856614394`
- margin_ratio_max_B: `0.7336501785661439`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.04032132342669718`
- OCR_global_B: `0.01936427631255002`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.009678676573302826`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.026799457147717476`
- log_detK_mean_median_ref: `-3.6193736473579943`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `None` / `None`
- traceK_median_ref / froK_median_ref: `None` / `None`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `None` / `None`
- lambda2_raw_q10/q50/q90 medians: `None` / `None` / `None`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02616098653525114` / `0.029842083901166917`
- detK_raw_q10/q50/q90 medians: `None` / `None` / `None`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0006561279296875` / `0.5635662078857422`
- detK_postshift_q10/q50/q90 medians: `None` / `None` / `None`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.5635662078857422`
- lambda2_post_q10/q50/q90 medians: `None` / `None` / `None`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.5635662078857422` / `0.5635662078857422`
- detK_used_floor_frac_median_ref: `0.5635662078857422`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `8.783215522766113`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0015815047081559896` / `0.05235162936151028` / `0.005997531581670046`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.03292781673371792` / `5.605201721191406`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/kisoeps0/simulation-v15-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/kisoeps0/simulation-v15-cuda/seed-1/report.md`
