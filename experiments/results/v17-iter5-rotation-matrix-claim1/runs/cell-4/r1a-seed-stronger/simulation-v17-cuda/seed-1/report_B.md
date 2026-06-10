# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `128,128,0.1`
- steps: `120`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.1`
- beta_triplet: `[1.0, 1.1, 1.2]`

#### 2) Gain-stability outputs
- FRG1_B: `1.414607292108225`
- FRG2_B: `0.8058677781127039`
- FRG_ratio_B (ratio-of-medians): `0.5696759677458817`
- FRG_ratio_B (per-step ratio median): `0.5139885163323031`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.05568745141357856`
- FRG_inc_delta_to_2delta: `2.052888307655583`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `clamp-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.23032403225411835`
- margin_ratio_max_B: `0.6803240322541183`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.04431216173796804`
- OCR_global_B: `0.03739452780845404`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8636363636363598` / `0.8636363636363598` / `0.8181907571288066`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.005687838262031966`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.027645510621368885`
- log_detK_mean_median_ref: `-3.5882926314274153`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0001405713555868715` / `0.0001404804570483975`
- traceK_median_ref / froK_median_ref: `0.0002808773278957233` / `0.00019982852973043919`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00014225505583453923` / `0.0001388954187859781`
- lambda2_raw_q10/q50/q90 medians: `6.585479468412814e-06` / `0.0001388954187859781` / `0.26352186501026154`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.026719817332923414` / `0.03216493614017964`
- detK_raw_q10/q50/q90 medians: `4.351310978201184e-11` / `1.9664556205611916e-08` / `0.07485312968492508`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00042724609375` / `0.54217529296875`
- detK_postshift_q10/q50/q90 medians: `4.351310978201184e-11` / `1.9664556205611916e-08` / `0.07485312968492508`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.54217529296875`
- lambda2_post_q10/q50/q90 medians: `6.585479468412814e-06` / `0.0001388954187859781` / `0.26352186501026154`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.54217529296875` / `0.54217529296875`
- detK_used_floor_frac_median_ref: `0.54217529296875`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `27.898914337158203`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0018454962992109358` / `0.05149069242179394` / `0.0035311245592311025`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.03459956869482994` / `3.764565587043762`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1a-seed-stronger/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1a-seed-stronger/simulation-v17-cuda/seed-1/report.md`
