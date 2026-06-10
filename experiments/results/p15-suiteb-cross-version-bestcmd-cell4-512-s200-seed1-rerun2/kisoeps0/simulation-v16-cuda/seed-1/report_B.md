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
- FRG1_B: `2.7854530570430565`
- FRG2_B: `1.360972289018331`
- FRG_ratio_B: `0.4885999731988321`
- FRG_inc_delta_to_2delta: `3.090720785690334`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.31140002680116796`
- margin_ratio_max_B: `0.7614000268011679`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.07860857338747543`
- OCR_global_B: `0.0710650515370032`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.028608573387475425`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02564215287566185`
- log_detK_mean_median_ref: `-3.6635176881258653`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011530582560226321` / `0.00011530582560226321`
- traceK_median_ref / froK_median_ref: `0.00023061165120452642` / `0.0001630701299291104`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011530582560226321` / `0.0001153058219642844`
- lambda2_raw_q10/q50/q90 medians: `0.00011530286428751424` / `0.0001153058219642844` / `0.2514038234949112`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.025262353755533696` / `0.029907892271876336`
- detK_raw_q10/q50/q90 medians: `1.3296242329374763e-08` / `1.3296924450401093e-08` / `0.06462384760379791`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5712890625`
- detK_postshift_q10/q50/q90 medians: `1.3296242329374763e-08` / `1.3296924450401093e-08` / `0.06462384760379791`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.5712890625`
- lambda2_post_q10/q50/q90 medians: `0.00011530286428751424` / `0.0001153058219642844` / `0.2514038234949112`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.5712890625` / `0.5712890625`
- detK_used_floor_frac_median_ref: `0.5712890625`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `65.68840789794922`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0013439783360809088` / `0.02053513191640377` / `0.0021615789737552404`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.06975826993584633` / `4.8772876262664795`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/kisoeps0/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/kisoeps0/simulation-v16-cuda/seed-1/report.md`
