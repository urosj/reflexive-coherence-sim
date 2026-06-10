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
- FRG1_B: `1.6171442583309026`
- FRG2_B: `0.9541756516316355`
- FRG_ratio_B (ratio-of-medians): `0.5900374358784017`
- FRG_ratio_B (per-step ratio median): `0.6102329068220693`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.02019547094366758`
- FRG_inc_delta_to_2delta: `1.0573688732791182`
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
- margin_ratio_min_B: `-0.2099625641215983`
- margin_ratio_max_B: `0.6599625641215983`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.06665176404204287`
- OCR_global_B: `0.05063253193339115`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8552036199094984` / `0.7982456140350842` / `0.8807339449541244`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.01665176404204287`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02618404757231474`
- log_detK_mean_median_ref: `-3.642605274414186`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0016429818933829665` / `0.0016430188552476466`
- traceK_median_ref / froK_median_ref: `0.003294709138572216` / `0.0023297113366425037`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0016517762560397387` / `0.0016426669317297637`
- lambda2_raw_q10/q50/q90 medians: `6.352317313940148e-06` / `0.0016426669317297637` / `0.261126384139061`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02460969239473343` / `0.030525786988437175`
- detK_raw_q10/q50/q90 medians: `4.0455366487335276e-11` / `2.7127128987558535e-06` / `0.07271530106663704`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00042724609375` / `0.478515625`
- detK_postshift_q10/q50/q90 medians: `4.0455366487335276e-11` / `2.7127128987558535e-06` / `0.07271530106663704`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.478515625`
- lambda2_post_q10/q50/q90 medians: `6.352317313940148e-06` / `0.0016426669317297637` / `0.261126384139061`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.478515625` / `0.478515625`
- detK_used_floor_frac_median_ref: `0.478515625`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `30.668221473693848`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0017224014736711979` / `0.037362825125455856` / `0.0007122515817172825`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.04665188491344452` / `3.683173656463623`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/baseline-off/simulation-v17-cuda/seed-1/report.md`
