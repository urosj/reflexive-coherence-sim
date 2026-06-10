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
- FRG1_B: `3.1226199759550193`
- FRG2_B: `1.3419544730770694`
- FRG_ratio_B (ratio-of-medians): `0.4297527343737105`
- FRG_ratio_B (per-step ratio median): `0.4169430871632949`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.012809647210415553`
- FRG_inc_delta_to_2delta: `3.2135662644781138`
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
- margin_ratio_min_B: `-0.37024726562628957`
- margin_ratio_max_B: `0.8202472656262896`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.06647584515997529`
- OCR_global_B: `0.11017221321386045`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9448071216617208` / `0.945384387058474` / `0.943653618030842`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.016475845159975286`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.020289843901991844`
- log_detK_mean_median_ref: `-3.897634818665103`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `6.623296940233558e-05` / `6.623296940233558e-05`
- traceK_median_ref / froK_median_ref: `0.00013246593880467117` / `9.367290476802737e-05`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `6.623296940233558e-05` / `6.623296940233558e-05`
- lambda2_raw_q10/q50/q90 medians: `6.623296576435678e-05` / `6.623296940233558e-05` / `0.22346460074186325`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020065172761678695` / `0.02226650360971689`
- detK_raw_q10/q50/q90 medians: `4.388083896245121e-09` / `4.3880845623789355e-09` / `0.050111813470721245`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5921859741210938`
- detK_postshift_q10/q50/q90 medians: `1.1368541095180262e-06` / `1.1368541095180262e-06` / `0.05056052841246128`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0010662330314517021` / `0.0010662330314517021` / `0.22446460276842117`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `67.93944931030273`
- deg_detK_frac_ref: `0.5`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `4.713163070846349e-05` / `0.0004799613816430792` / `0.00013513736485037953`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.10744559019804001` / `22.478503227233887`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/report.md`
