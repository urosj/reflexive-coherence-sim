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
- FRG1_B: `7.90491596603668`
- FRG2_B: `5.623631156523858`
- FRG_ratio_B (ratio-of-medians): `0.7114093534561241`
- FRG_ratio_B (per-step ratio median): `0.6046135674686579`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.1067957859874662`
- FRG_inc_delta_to_2delta: `9.767828379619873`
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
- margin_ratio_min_B: `-0.08859064654387594`
- margin_ratio_max_B: `0.5385906465438759`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.062372754744297834`
- OCR_global_B: `0.04559692105380349`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9430773791876665` / `0.9066182221565506` / `0.9174956114686948`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.012372754744297831`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.026469594798982143`
- log_detK_mean_median_ref: `-3.6317585999148765`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011432628525653854` / `0.00011432628525653854`
- traceK_median_ref / froK_median_ref: `0.00022865257051307708` / `0.00016168487491086125`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011432628525653854` / `0.00011432628525653854`
- lambda2_raw_q10/q50/q90 medians: `0.00011432334576966241` / `0.00011432628525653854` / `0.24819780886173248`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.026094396971166132` / `0.030103687755763532`
- detK_raw_q10/q50/q90 medians: `1.3071304483247559e-08` / `1.3071975502043642e-08` / `0.06296765431761742`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5714092254638672`
- detK_postshift_q10/q50/q90 medians: `1.2417181096679997e-06` / `1.2417247035045875e-06` / `0.06347203254699707`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.001114323385991156` / `0.0011143263545818627` / `0.2491978034377098`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.62932968139648`
- deg_detK_frac_ref: `0.335`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.001460761937778443` / `0.02999745775014162` / `0.01682553719729185`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.054255926981568336` / `5.037564754486084`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r1a-seed-canonical/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r1a-seed-canonical/simulation-v17-cuda/seed-1/report.md`
