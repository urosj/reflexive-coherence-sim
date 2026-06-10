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
- FRG1_B: `0.38788180007293427`
- FRG2_B: `0.24997012573928512`
- FRG_ratio_B (ratio-of-medians): `0.6444492257477362`
- FRG_ratio_B (per-step ratio median): `0.45049951665145344`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.19394970909628279`
- FRG_inc_delta_to_2delta: `0.361774070265398`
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
- margin_ratio_min_B: `-0.15555077425226382`
- margin_ratio_max_B: `0.6055507742522638`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.13320735809846046`
- OCR_global_B: `0.11683038634837004`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9664381670960572` / `0.9523809523809479` / `0.961722488038273`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.08320735809846046`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02343698777258396`
- log_detK_mean_median_ref: `-3.75343986073924`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00098540069302544` / `0.0009854005184024572`
- traceK_median_ref / froK_median_ref: `0.001972155296243727` / `0.0013945247628726065`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.000986080674920231` / `0.0009801067062653601`
- lambda2_raw_q10/q50/q90 medians: `8.008879319731932e-07` / `0.0009801067062653601` / `0.24429446458816528`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.022731037624180314` / `0.028600601479411125`
- detK_raw_q10/q50/q90 medians: `6.42200187342748e-13` / `9.718336286823615e-07` / `0.06117387302219868`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.000244140625` / `0.500579833984375`
- detK_postshift_q10/q50/q90 medians: `6.42200187342748e-13` / `9.718336286823615e-07` / `0.06117387302219868`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.500579833984375`
- lambda2_post_q10/q50/q90 medians: `8.008879319731932e-07` / `0.0009801067062653601` / `0.24429446458816528`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.500579833984375` / `0.500579833984375`
- detK_used_floor_frac_median_ref: `0.500579833984375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `26.211848258972168`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.001202709274366498` / `0.009329860098659992` / `0.00013533178571378812`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.10576541721820831` / `4.2649455070495605`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/report.md`
