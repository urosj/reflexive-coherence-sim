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
- FRG1_B: `1.7517295222245495`
- FRG2_B: `0.8087204939846323`
- FRG_ratio_B (ratio-of-medians): `0.4616697291013075`
- FRG_ratio_B (per-step ratio median): `0.49109193864495426`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.02942220954364677`
- FRG_inc_delta_to_2delta: `1.0049035676097486`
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
- margin_ratio_min_B: `-0.33833027089869255`
- margin_ratio_max_B: `0.7883302708986926`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.14443888819206263`
- OCR_global_B: `0.1143433096039018`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.976477683956574` / `0.9794623980670489` / `0.9812575574365172`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.09443888819206263`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02401673700660467`
- log_detK_mean_median_ref: `-3.729004316419811`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `4.6701701648999006e-05` / `4.6701701648999006e-05`
- traceK_median_ref / froK_median_ref: `9.340340329799801e-05` / `6.605375165236183e-05`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `4.6701701648999006e-05` / `4.6701701648999006e-05`
- lambda2_raw_q10/q50/q90 medians: `4.6699751692358404e-05` / `4.6701701648999006e-05` / `0.26129184663295746`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.023826356790959836` / `0.02512400858104229`
- detK_raw_q10/q50/q90 medians: `2.1817977424731794e-09` / `2.1819794859823105e-09` / `0.06847463175654411`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5695724487304688`
- detK_postshift_q10/q50/q90 medians: `1.0955814673252462e-06` / `1.0955854463645665e-06` / `0.06899897754192352`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0010466998210176826` / `0.0010467017418704927` / `0.2622918337583542`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.468994140625`
- deg_detK_frac_ref: `0.505`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `5.7028772062039934e-05` / `0.0005186635535210371` / `2.6229912691633217e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.1128481961786747` / `5.908557653427124`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
