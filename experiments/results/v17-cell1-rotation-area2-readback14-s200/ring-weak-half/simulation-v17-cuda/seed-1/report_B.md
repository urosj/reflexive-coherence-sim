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
- FRG1_B: `1.4148488622919206`
- FRG2_B: `0.5223850548805637`
- FRG_ratio_B (ratio-of-medians): `0.3692161536137368`
- FRG_ratio_B (per-step ratio median): `0.42709306062577784`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.05787690701204107`
- FRG_inc_delta_to_2delta: `1.2189426285684068`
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
- margin_ratio_min_B: `-0.43078384638626327`
- margin_ratio_max_B: `0.8807838463862632`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.12248229568847335`
- OCR_global_B: `0.13002691049789758`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9770739064856709` / `0.9836561743341402` / `0.9681681681681679`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.07248229568847335`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.020169982686638832`
- log_detK_mean_median_ref: `-3.9035597855218698`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `6.453025343944319e-05` / `6.453025343944319e-05`
- traceK_median_ref / froK_median_ref: `0.00012906050687888637` / `9.126503937295638e-05`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `6.453025343944319e-05` / `6.453025343944319e-05`
- lambda2_raw_q10/q50/q90 medians: `6.452878733398393e-05` / `6.453025343944319e-05` / `0.2220407947897911`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020033197849988936` / `0.020805150270462036`
- detK_raw_q10/q50/q90 medians: `4.165217726281867e-09` / `4.165406908285263e-09` / `0.04935438558459282`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.589263916015625`
- detK_postshift_q10/q50/q90 medians: `1.13322283823436e-06` / `1.1332260214658163e-06` / `0.04979970492422581`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0010645288275554776` / `0.0010645302827470005` / `0.22304078936576843`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `67.9171257019043`
- deg_detK_frac_ref: `0.455`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0002600656443974003` / `0.0018780779791995883` / `0.0005433907499536872`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.12762067466974258` / `17.424463272094727`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-cell1-rotation-area2-readback14-s200/ring-weak-half/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-cell1-rotation-area2-readback14-s200/ring-weak-half/simulation-v17-cuda/seed-1/report.md`
