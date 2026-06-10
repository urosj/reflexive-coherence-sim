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
- FRG1_B: `5.25408701079586`
- FRG2_B: `3.575686885732595`
- FRG_ratio_B (ratio-of-medians): `0.6805534202963816`
- FRG_ratio_B (per-step ratio median): `0.6865407946216018`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.005987374325220229`
- FRG_inc_delta_to_2delta: `8.198100221400116`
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
- margin_ratio_min_B: `-0.1194465797036185`
- margin_ratio_max_B: `0.5694465797036184`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.05623103444600966`
- OCR_global_B: `0.03572269379849917`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9818566676746293` / `0.9705351773902583` / `0.9732049220284829`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.006231034446009656`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.021603403612971306`
- log_detK_mean_median_ref: `-3.8349052593259345`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011423414252931252` / `0.00011423414252931252`
- traceK_median_ref / froK_median_ref: `0.00022846828505862504` / `0.00016155456978594884`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011423414252931252` / `0.00011423414252931252`
- lambda2_raw_q10/q50/q90 medians: `0.00011423413889133371` / `0.00011423414252931252` / `0.22619766741991043`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02138623781502247` / `0.024289241433143614`
- detK_raw_q10/q50/q90 medians: `1.3051424385679411e-08` / `1.305142527385783e-08` / `0.0512041375041008`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5941658020019531`
- detK_postshift_q10/q50/q90 medians: `1.2415197261361754e-06` / `1.2415197261361754e-06` / `0.05165770463645458`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011142341536469758` / `0.0011142341536469758` / `0.22719766944646835`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `68.01836395263672`
- deg_detK_frac_ref: `0.5`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0011692610569298267` / `0.022146319039165974` / `0.0163401672616601`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.05155942216515541` / `7.291811466217041`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r1a-seed-stronger/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r1a-seed-stronger/simulation-v17-cuda/seed-1/report.md`
