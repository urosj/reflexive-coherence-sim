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
- FRG1_B: `0.22712334311661786`
- FRG2_B: `0.12124633263523135`
- FRG_ratio_B (ratio-of-medians): `0.5338347479873209`
- FRG_ratio_B (per-step ratio median): `0.5270583382188545`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.006776409768466385`
- FRG_inc_delta_to_2delta: `0.1337348365180193`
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
- margin_ratio_min_B: `-0.26616525201267915`
- margin_ratio_max_B: `0.7161652520126791`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.10378793438553834`
- OCR_global_B: `0.0847347980423957`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9902912621359176` / `0.9902912621359176`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.05378793438553833`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.01922236569225788`
- log_detK_mean_median_ref: `-3.951680840483464`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0010833912529051304` / `0.0010889801196753979`
- traceK_median_ref / froK_median_ref: `0.00215347483754158` / `0.001525131578091532`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0010975810000672936` / `0.0010760114528238773`
- lambda2_raw_q10/q50/q90 medians: `1.0794527156576805e-06` / `0.0010760114528238773` / `0.2269187942147255`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.018889150768518447` / `0.023690224252641202`
- detK_raw_q10/q50/q90 medians: `1.1661614057224823e-12` / `1.1594509032875067e-06` / `0.051834387704730034`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `6.103515625e-05` / `0.496795654296875`
- detK_postshift_q10/q50/q90 medians: `1.1661614057224823e-12` / `1.1594509032875067e-06` / `0.051834387704730034`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.496795654296875`
- lambda2_post_q10/q50/q90 medians: `1.0794527156576805e-06` / `0.0010760114528238773` / `0.2269187942147255`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.496795654296875` / `0.496795654296875`
- detK_used_floor_frac_median_ref: `0.496795654296875`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `27.449981689453125`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0003482099709799513` / `0.003510218230076134` / `2.9086994800309185e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.07706782221794128` / `4.0791521072387695`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/report.md`
