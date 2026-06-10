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
- FRG1_B: `1.3581364050353653`
- FRG2_B: `0.731583099055827`
- FRG_ratio_B (ratio-of-medians): `0.5386668793671268`
- FRG_ratio_B (per-step ratio median): `0.5285679640017009`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.010098915365425842`
- FRG_inc_delta_to_2delta: `0.39445224181831934`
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
- margin_ratio_min_B: `-0.2613331206328733`
- margin_ratio_max_B: `0.7113331206328732`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.06582781287447548`
- OCR_global_B: `0.05657508287180211`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9431279620853036` / `0.9431279620853036` / `0.9806763285024107`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.015827812874475475`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.020723669789731503`
- log_detK_mean_median_ref: `-3.876479073440186`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.001642463554162532` / `0.0016432976117357612`
- traceK_median_ref / froK_median_ref: `0.0032852799631655216` / `0.0023230439983308315`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0016435845755040646` / `0.0016383402980864048`
- lambda2_raw_q10/q50/q90 medians: `6.163799980640761e-06` / `0.0016383402980864048` / `0.23743216693401337`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.019411629624664785` / `0.02501833736896515`
- detK_raw_q10/q50/q90 medians: `3.8083182440917795e-11` / `2.6957773116009776e-06` / `0.05845886096358299`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.000244140625` / `0.481109619140625`
- detK_postshift_q10/q50/q90 medians: `3.8083182440917795e-11` / `2.6957773116009776e-06` / `0.05845886096358299`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.481109619140625`
- lambda2_post_q10/q50/q90 medians: `6.163799980640761e-06` / `0.0016383402980864048` / `0.23743216693401337`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.481109619140625` / `0.481109619140625`
- detK_used_floor_frac_median_ref: `0.481109619140625`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `31.218875885009766`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.001221483398694545` / `0.023886749520897865` / `0.0001100376684917137`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.05075499042868614` / `4.90842342376709`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/baseline-off/simulation-v17-cuda/seed-1/report.md`
