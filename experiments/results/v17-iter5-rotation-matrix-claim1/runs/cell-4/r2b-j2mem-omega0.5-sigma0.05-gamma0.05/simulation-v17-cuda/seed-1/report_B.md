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
- FRG1_B: `0.09764287382714125`
- FRG2_B: `0.11591830234260604`
- FRG_ratio_B (ratio-of-medians): `1.187166024492795`
- FRG_ratio_B (per-step ratio median): `1.129812887456526`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.057353137036268986`
- FRG_inc_delta_to_2delta: `0.1865386746466991`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- gain_stability_pass_B: `True`
- decision_gain_stability_B: `Pass`
- decision_gain_stability: `Pass`
- regime_B_base: `linear-ish`
- regime_B: `linear-ish`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `0.387166024492795`
- margin_ratio_max_B: `0.06283397550720493`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.12962486535660445`
- OCR_global_B: `0.09665986999229709`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9806763285024107` / `0.9806763285024107`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.07962486535660444`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.022987602278590202`
- log_detK_mean_median_ref: `-3.772800318086192`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.001032352214679122` / `0.0010296805412508547`
- traceK_median_ref / froK_median_ref: `0.002064696280285716` / `0.0014599609421566129`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0010323664173483849` / `0.0010296788532286882`
- lambda2_raw_q10/q50/q90 medians: `9.902283295559755e-07` / `0.0010296788532286882` / `0.24975091964006424`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02261981703341007` / `0.028378069028258325`
- detK_raw_q10/q50/q90 medians: `9.811693558320345e-13` / `1.0657878988240554e-06` / `0.06270581856369972`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0001220703125` / `0.498931884765625`
- detK_postshift_q10/q50/q90 medians: `9.811693558320345e-13` / `1.0657878988240554e-06` / `0.06270581856369972`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.498931884765625`
- lambda2_post_q10/q50/q90 medians: `9.902283295559755e-07` / `0.0010296788532286882` / `0.24975091964006424`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.498931884765625` / `0.498931884765625`
- detK_used_floor_frac_median_ref: `0.498931884765625`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `26.61117458343506`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0005739201733376831` / `0.004763624165207148` / `6.186033715493977e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.08781963214278221` / `5.640697240829468`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/report.md`
