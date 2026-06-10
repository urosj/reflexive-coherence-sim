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
- FRG1_B: `24.11261947505991`
- FRG2_B: `12.507990525534478`
- FRG_ratio_B (ratio-of-medians): `0.518732132710475`
- FRG_ratio_B (per-step ratio median): `0.5229849161001128`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.004252783389637749`
- FRG_inc_delta_to_2delta: `23.878558586383015`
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
- margin_ratio_min_B: `-0.281267867289525`
- margin_ratio_max_B: `0.731267867289525`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.00827252665289989`
- OCR_global_B: `0.00748784920009485`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.4932786511733879` / `0.4569301058058353` / `0.47429987243497385`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.041727473347100114`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.12083403021097183`
- log_detK_mean_median_ref: `-2.1133375852197878`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.010732539929449558` / `0.010732539929449558`
- traceK_median_ref / froK_median_ref: `0.021465079858899117` / `0.0151781034655869`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.010732539929449558` / `0.010732539929449558`
- lambda2_raw_q10/q50/q90 medians: `0.010732512455433607` / `0.010732539929449558` / `0.2838299870491028`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.027038184739649297` / `0.6965701818466188`
- detK_raw_q10/q50/q90 medians: `0.00011519072722876444` / `0.00011519131294335239` / `0.08437542244791985`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `7.62939453125e-06` / `8.0108642578125e-05`
- detK_postshift_q10/q50/q90 medians: `0.00013765575567958876` / `0.0001376563959638588` / `0.08495879173278809`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.01173251261934638` / `0.011732540093362331` / `0.2848299741744995`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0055`
- detg_mean_median_ref: `75.63268280029297`
- deg_detK_frac_ref: `0.102`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.005878941155970097` / `0.7984775602817535` / `1.1781251430511475`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.007120298454537988` / `4.538732051849365`
- conditioning_samples_ref: `2000`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-priorimploder-cell4-rotation-r3/baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-priorimploder-cell4-rotation-r3/baseline-off/simulation-v17-cuda/seed-1/report.md`
