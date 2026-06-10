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
- FRG1_B: `1.441034130487151`
- FRG2_B: `0.8157832929036886`
- FRG_ratio_B (ratio-of-medians): `0.5661096261664126`
- FRG_ratio_B (per-step ratio median): `0.5692504080952894`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.00314078192887679`
- FRG_inc_delta_to_2delta: `0.7031684823762941`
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
- margin_ratio_min_B: `-0.23389037383358746`
- margin_ratio_max_B: `0.6838903738335874`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.03290799711391057`
- OCR_global_B: `0.03988544241238082`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9248826291079769` / `0.9158878504672855` / `0.961722488038273`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.017092002886089433`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.021875631995499134`
- log_detK_mean_median_ref: `-3.8223820651314218`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011331337009323761` / `0.0001135518577939365`
- traceK_median_ref / froK_median_ref: `0.00022647423611488193` / `0.00016040449554566294`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011390435611247085` / `0.00011286877997918054`
- lambda2_raw_q10/q50/q90 medians: `6.37442053630366e-06` / `0.00011286877997918054` / `0.23980459570884705`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020378473959863187` / `0.02674736957997084`
- detK_raw_q10/q50/q90 medians: `4.0779662632828284e-11` / `1.2770312807219852e-08` / `0.059962522238492966`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.000213623046875` / `0.56634521484375`
- detK_postshift_q10/q50/q90 medians: `4.0779662632828284e-11` / `1.2770312807219852e-08` / `0.059962522238492966`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.56634521484375`
- lambda2_post_q10/q50/q90 medians: `6.37442053630366e-06` / `0.00011286877997918054` / `0.23980459570884705`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.56634521484375` / `0.56634521484375`
- detK_used_floor_frac_median_ref: `0.56634521484375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `29.27563762664795`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0013415197026915848` / `0.03930989094078541` / `0.0024692508159205317`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.03761070966720581` / `5.084484338760376`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r1a-seed-stronger/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r1a-seed-stronger/simulation-v17-cuda/seed-1/report.md`
