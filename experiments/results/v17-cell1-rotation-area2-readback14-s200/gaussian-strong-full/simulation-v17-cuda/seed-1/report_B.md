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
- FRG1_B: `10.48869780097774`
- FRG2_B: `4.596420246023733`
- FRG_ratio_B (ratio-of-medians): `0.4382260155874473`
- FRG_ratio_B (per-step ratio median): `0.43311523314497025`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.005110782442477035`
- FRG_inc_delta_to_2delta: `10.287135337355558`
- frg_envelope_clean: `False`
- frg_attribution: `non_attributable_rotation_envelope`
- rotation_envelope_issues: `['rot_outside_domain_l1_nonzero:baseline', 'rot_outside_domain_l1_nonzero:rb', 'rot_outside_domain_l1_nonzero:rb2']`
- rotation_envelope_warnings: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.36177398441255276`
- margin_ratio_max_B: `0.8117739844125527`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.07159244419543687`
- OCR_global_B: `0.06612127384874204`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.925381903642773` / `0.9433654986092543` / `0.9234042967323555`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.021592444195436863`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02086271531879902`
- log_detK_mean_median_ref: `-3.8697918670053912`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011404148608562537` / `0.00011404148608562537`
- traceK_median_ref / froK_median_ref: `0.00022808297217125073` / `0.00016128212155308574`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011404148608562537` / `0.00011404148608562537`
- lambda2_raw_q10/q50/q90 medians: `0.00011403949247323908` / `0.00011404148608562537` / `0.2281343787908554`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020711351186037064` / `0.02437226064503193`
- detK_raw_q10/q50/q90 medians: `1.3006865362541475e-08` / `1.3007320109892362e-08` / `0.05208372138440609`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5906848907470703`
- detK_postshift_q10/q50/q90 medians: `1.2410860108502675e-06` / `1.241090330950101e-06` / `0.052541159093379974`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.001114039565436542` / `0.0011140414862893522` / `0.22913438081741333`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `68.01686096191406`
- deg_detK_frac_ref: `0.33`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0007049583073239774` / `0.011850643437355757` / `0.0019454681896604598`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.06565149128437042` / `6.671929836273193`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-cell1-rotation-area2-readback14-s200/gaussian-strong-full/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-cell1-rotation-area2-readback14-s200/gaussian-strong-full/simulation-v17-cuda/seed-1/report.md`
