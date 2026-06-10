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
- FRG1_B: `8.091212279556473`
- FRG2_B: `6.08048470931651`
- FRG_ratio_B (ratio-of-medians): `0.7514924215594879`
- FRG_ratio_B (per-step ratio median): `0.6668180939482744`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.08467432761121352`
- FRG_inc_delta_to_2delta: `11.733943825284872`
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
- margin_ratio_min_B: `-0.04850757844051212`
- margin_ratio_max_B: `0.4985075784405121`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.07707684740270118`
- OCR_global_B: `0.07200037237852318`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9267970429556889` / `0.8863146167004218` / `0.9010877847309302`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.02707684740270118`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.025914737954735756`
- log_detK_mean_median_ref: `-3.652943443129853`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011420435839681886` / `0.00011420435839681886`
- traceK_median_ref / froK_median_ref: `0.00022840872406959534` / `0.00016151245654327795`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011420436203479767` / `0.00011420435839681886`
- lambda2_raw_q10/q50/q90 medians: `0.00011420141163398512` / `0.00011420435839681886` / `0.25131314992904663`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02551098484545946` / `0.030180025845766068`
- detK_raw_q10/q50/q90 medians: `1.304334151797093e-08` / `1.3044013869034643e-08` / `0.06461557000875473`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5713748931884766`
- detK_postshift_q10/q50/q90 medians: `1.2414462275955884e-06` / `1.2414528782755951e-06` / `0.06512504443526268`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011142014409415424` / `0.001114204409532249` / `0.25231313705444336`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.63821029663086`
- deg_detK_frac_ref: `0.38`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0013726030592806637` / `0.02114949095994234` / `0.002217629342339933`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0698028914630413` / `4.832288026809692`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/baseline-off/simulation-v17-cuda/seed-1/report.md`
