# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.02`
- beta_triplet: `[1.0, 1.02, 1.04]`

#### 2) Gain-stability outputs
- FRG1_B: `0.05349233120077759`
- FRG2_B: `0.03322425794572843`
- FRG_ratio_B (ratio-of-medians): `0.6211031973985902`
- FRG_ratio_B (per-step ratio median): `0.647576612676555`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.026473415277964762`
- FRG_inc_delta_to_2delta: `0.07874142412493959`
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
- margin_ratio_min_B: `-0.17889680260140983`
- margin_ratio_max_B: `0.6288968026014098`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.1569350646728696`
- OCR_global_B: `0.09892444080825327`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9848576620230161` / `0.9884708737864075` / `0.9818566676746293`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.1069350646728696`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02011462301015854`
- log_detK_mean_median_ref: `-3.9063082155072735`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `5.88770581089193e-05` / `5.88770581089193e-05`
- traceK_median_ref / froK_median_ref: `0.0001177541162178386` / `8.327074101543985e-05`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `5.88770581089193e-05` / `5.88770581089193e-05`
- lambda2_raw_q10/q50/q90 medians: `5.8875695685856044e-05` / `5.88770581089193e-05` / `0.22101039439439774`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.019862832874059676` / `0.02023153603076935`
- detK_raw_q10/q50/q90 medians: `3.467447329263962e-09` / `3.4676076454687177e-09` / `0.04888673685491085`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.58905029296875`
- detK_postshift_q10/q50/q90 medians: `1.12121887241301e-06` / `1.1212218282707909e-06` / `0.04932994395494461`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0010588756995275617` / `0.0010588770965114236` / `0.22201039642095566`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `67.92018127441406`
- deg_detK_frac_ref: `0.47`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `2.3536646040156484e-05` / `0.00026233475364279` / `1.886078007373726e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.09698010236024857` / `10.611046314239502`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-cell1-rotation-area2-readback14-s200/ring-strong-half/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-cell1-rotation-area2-readback14-s200/ring-strong-half/simulation-v17-cuda/seed-1/report.md`
