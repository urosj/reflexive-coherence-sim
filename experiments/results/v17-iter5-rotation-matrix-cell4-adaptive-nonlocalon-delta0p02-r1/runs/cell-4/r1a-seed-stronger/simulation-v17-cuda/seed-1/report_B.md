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
- FRG1_B: `9.96147877986011`
- FRG2_B: `5.14469279887665`
- FRG_ratio_B (ratio-of-medians): `0.5164587419768997`
- FRG_ratio_B (per-step ratio median): `0.4772924273780329`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.03916631459886677`
- FRG_inc_delta_to_2delta: `9.188396387838429`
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
- margin_ratio_min_B: `-0.2835412580231004`
- margin_ratio_max_B: `0.7335412580231003`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.05148533300500304`
- OCR_global_B: `0.04691284750311557`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9052325581395346` / `0.9088394172087997` / `0.9319086639251731`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.001485333005003038`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.0272356690838933`
- log_detK_mean_median_ref: `-3.6032279019796976`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011429731239331886` / `0.00011429731239331886`
- traceK_median_ref / froK_median_ref: `0.00022859462478663772` / `0.0001616439039935358`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011429731239331886` / `0.00011429730875534005`
- lambda2_raw_q10/q50/q90 medians: `0.00011429439473431557` / `0.00011429730875534005` / `0.2482195720076561`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.026205247081816197` / `0.03008734919130802`
- detK_raw_q10/q50/q90 medians: `1.306469510353736e-08` / `1.3065360349173716e-08` / `0.06302310153841972`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5713748931884766`
- detK_postshift_q10/q50/q90 medians: `1.2416536492310115e-06` / `1.2416601293807616e-06` / `0.0635262057185173`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.001114294456783682` / `0.0011142973671667278` / `0.24921957403421402`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.6266975402832`
- deg_detK_frac_ref: `0.335`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0015172346029430628` / `0.0427537988871336` / `0.021717130206525326`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0539996512234211` / `5.082500219345093`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r1a-seed-stronger/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r1a-seed-stronger/simulation-v17-cuda/seed-1/report.md`
