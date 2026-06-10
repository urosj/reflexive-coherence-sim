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
- FRG1_B: `0.06379810365765927`
- FRG2_B: `0.06389737086411645`
- FRG_ratio_B (ratio-of-medians): `1.0015559585593372`
- FRG_ratio_B (per-step ratio median): `1.161127591474814`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.15957163291547682`
- FRG_inc_delta_to_2delta: `0.09000231664148056`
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
- margin_ratio_min_B: `0.20155595855933717`
- margin_ratio_max_B: `0.2484440414406628`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.10792130078427713`
- OCR_global_B: `0.09199497877990387`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9999999999999951` / `0.9902912621359176` / `0.9902912621359176`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.057921300784277124`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.01952414307743311`
- log_detK_mean_median_ref: `-3.9361034983793335`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0010615807259455323` / `0.0010692551149986684`
- traceK_median_ref / froK_median_ref: `0.0021382238483056426` / `0.0015119528397917747`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0010692652431316674` / `0.0010615772334858775`
- lambda2_raw_q10/q50/q90 medians: `9.429655847270624e-07` / `0.0010615772334858775` / `0.2245900109410286`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.018910094536840914` / `0.02376812342554331`
- detK_raw_q10/q50/q90 medians: `8.902773266858399e-13` / `1.143168560702179e-06` / `0.05080532655119896`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `6.103515625e-05` / `0.497650146484375`
- detK_postshift_q10/q50/q90 medians: `8.902773266858399e-13` / `1.143168560702179e-06` / `0.05080532655119896`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.497650146484375`
- lambda2_post_q10/q50/q90 medians: `9.429655847270624e-07` / `0.0010615772334858775` / `0.2245900109410286`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.497650146484375` / `0.497650146484375`
- detK_used_floor_frac_median_ref: `0.497650146484375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `27.206636428833008`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0009202743240166456` / `0.0068384879268705845` / `4.2837202272494324e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.08350508660078049` / `4.782101154327393`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/report.md`
