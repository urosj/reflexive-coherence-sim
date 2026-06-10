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
- FRG1_B: `0.8854023891186489`
- FRG2_B: `0.2143575825852788`
- FRG_ratio_B (ratio-of-medians): `0.24210187957411483`
- FRG_ratio_B (per-step ratio median): `0.19825512772597334`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.04384675184814149`
- FRG_inc_delta_to_2delta: `0.8203327232110054`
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
- margin_ratio_min_B: `-0.5578981204258853`
- margin_ratio_max_B: `1.0078981204258852`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.07945477105695052`
- OCR_global_B: `0.06527143858429915`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.898148148148144` / `0.9431279620853036` / `0.9158878504672855`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.02945477105695052`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.025007188320159912`
- log_detK_mean_median_ref: `-3.688592176526236`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0028840850573033094` / `0.0028623989783227444`
- traceK_median_ref / froK_median_ref: `0.005746555281803012` / `0.00406351825222373`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.002884373185224831` / `0.002858574967831373`
- lambda2_raw_q10/q50/q90 medians: `4.081105998920975e-06` / `0.002858574967831373` / `0.25458717346191406`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02355119101703167` / `0.028788090124726298`
- detK_raw_q10/q50/q90 medians: `1.6687344214783018e-11` / `8.255850389105035e-06` / `0.06765260547399521`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00048828125` / `0.46319580078125`
- detK_postshift_q10/q50/q90 medians: `1.6687344214783018e-11` / `8.255850389105035e-06` / `0.06765260547399521`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.46319580078125`
- lambda2_post_q10/q50/q90 medians: `4.081105998920975e-06` / `0.002858574967831373` / `0.25458717346191406`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.46319580078125` / `0.46319580078125`
- detK_used_floor_frac_median_ref: `0.46319580078125`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `29.11514663696289`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0015813471400178969` / `0.026493494398891926` / `0.00010424552237964235`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.058771396055817604` / `3.7033718824386597`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
