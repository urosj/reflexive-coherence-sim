# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `2000`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.02`
- beta_triplet: `[1.0, 1.02, 1.04]`

#### 2) Gain-stability outputs
- FRG1_B: `36.660707578911065`
- FRG2_B: `18.894397197410804`
- FRG_ratio_B (ratio-of-medians): `0.5153855024958444`
- FRG_ratio_B (per-step ratio median): `0.513706595460925`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.0016789070349193524`
- FRG_inc_delta_to_2delta: `38.32269034719602`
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
- margin_ratio_min_B: `-0.2846144975041557`
- margin_ratio_max_B: `0.7346144975041556`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0038484064539104036`
- OCR_global_B: `0.0035267168581666723`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.765387237409103` / `0.768006474237928` / `0.758047210300429`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.0461515935460896`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.0778903178870678`
- log_detK_mean_median_ref: `-2.5524538631311553`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.009224963840097189` / `0.009224966168403625`
- traceK_median_ref / froK_median_ref: `0.018450040370225906` / `0.013046155218034983`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.009225028567016125` / `0.009224859066307545`
- lambda2_raw_q10/q50/q90 medians: `0.009223485365509987` / `0.009224859066307545` / `0.20390748977661133`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02138396129012108` / `0.3839666813611985`
- detK_raw_q10/q50/q90 medians: `8.507270831614733e-05` / `8.509909821441397e-05` / `0.04195959307253361`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0001583099365234375` / `0.00091552734375`
- detK_postshift_q10/q50/q90 medians: `0.00010451968046254478` / `0.0001045504141075071` / `0.04237128980457783`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.01022348552942276` / `0.010224859230220318` / `0.20490749180316925`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.007`
- detg_mean_median_ref: `70.83655548095703`
- deg_detK_frac_ref: `0.576`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0042111510410904884` / `1.2072089314460754` / `0.3330099880695343`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0032857470214366913` / `9.4857177734375`
- conditioning_samples_ref: `2000`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-priorimploder-pairs-r2/cell1-fixed-on-baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-priorimploder-pairs-r2/cell1-fixed-on-baseline-off/simulation-v17-cuda/seed-1/report.md`
