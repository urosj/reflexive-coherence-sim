# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `2000`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.02`
- beta_triplet: `[1.0, 1.02, 1.04]`

#### 2) Gain-stability outputs
- FRG1_B: `22.63978825295549`
- FRG2_B: `11.78190586922571`
- FRG_ratio_B (ratio-of-medians): `0.5204070699595493`
- FRG_ratio_B (per-step ratio median): `0.509683206782825`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.010723863176724358`
- FRG_inc_delta_to_2delta: `22.427777628525256`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- rotation_envelope_warnings: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.2795929300404507`
- margin_ratio_max_B: `0.7295929300404507`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.007563850565204198`
- OCR_global_B: `0.007483549362058604`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.48431663096820776` / `0.45144546760639437` / `0.5167788484378237`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.0424361494347958`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.14146989583969116`
- log_detK_mean_median_ref: `-1.955668383484775`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.009871265385299921` / `0.009871265385299921`
- traceK_median_ref / froK_median_ref: `0.019742530770599842` / `0.013960077427327633`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.009871265385299921` / `0.009871265385299921`
- lambda2_raw_q10/q50/q90 medians: `0.009871239773929119` / `0.009871265385299921` / `0.2885677367448807`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.025028625503182415` / `0.4563745647668839`
- detK_raw_q10/q50/q90 medians: `9.744621638674289e-05` / `9.744672570377588e-05` / `0.08478378877043724`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `3.814697265625e-06` / `3.4332275390625e-05`
- detK_postshift_q10/q50/q90 medians: `0.00011818869825219736` / `0.00011818925850093365` / `0.08536713570356369`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.010871239937841892` / `0.010871265549212694` / `0.2895677238702774`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0005`
- detg_mean_median_ref: `73.94391632080078`
- deg_detK_frac_ref: `0.094`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.00461677904240787` / `0.7426714301109314` / `1.9639293551445007`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.007439921610057354` / `4.715988397598267`
- conditioning_samples_ref: `2000`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-priorimploder-cell4-rotation-r3/warmup-ring-full-cap2/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-priorimploder-cell4-rotation-r3/warmup-ring-full-cap2/simulation-v17-cuda/seed-1/report.md`
