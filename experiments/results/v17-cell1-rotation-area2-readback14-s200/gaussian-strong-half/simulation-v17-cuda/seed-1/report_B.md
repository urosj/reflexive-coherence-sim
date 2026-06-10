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
- FRG1_B: `9.806410168311679`
- FRG2_B: `4.80492167386515`
- FRG_ratio_B (ratio-of-medians): `0.4899776361987416`
- FRG_ratio_B (per-step ratio median): `0.500793415507803`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.010815779309061413`
- FRG_inc_delta_to_2delta: `7.434765346158995`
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
- margin_ratio_min_B: `-0.31002236380125847`
- margin_ratio_max_B: `0.7600223638012584`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.08298110310916497`
- OCR_global_B: `0.08320884641523274`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9347601897525399` / `0.9361890694239289` / `0.9593423019431986`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.032981103109164966`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.020803414285182953`
- log_detK_mean_median_ref: `-3.8726394581338845`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0001140321146522183` / `0.0001140321146522183`
- traceK_median_ref / froK_median_ref: `0.0002280642293044366` / `0.0001612688647583127`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0001140321146522183` / `0.0001140321146522183`
- lambda2_raw_q10/q50/q90 medians: `0.00011403013922972605` / `0.0001140321146522183` / `0.2280997708439827`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020664555579423906` / `0.024415255710482597`
- detK_raw_q10/q50/q90 medians: `1.3004740839761553e-08` / `1.300519159030955e-08` / `0.05205311253666878`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.590911865234375`
- detK_postshift_q10/q50/q90 medians: `1.2410651493155456e-06` / `1.2410695831022167e-06` / `0.05251041799783707`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.001114030194003135` / `0.001114032173063606` / `0.22909977287054062`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `68.03002548217773`
- deg_detK_frac_ref: `0.33`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0006916988349985331` / `0.009196466766297817` / `0.0012373876525089145`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.07573322206735611` / `6.279388189315796`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-cell1-rotation-area2-readback14-s200/gaussian-strong-half/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-cell1-rotation-area2-readback14-s200/gaussian-strong-half/simulation-v17-cuda/seed-1/report.md`
