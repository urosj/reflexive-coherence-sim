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
- FRG1_B: `40.962601198439856`
- FRG2_B: `21.407906239088177`
- FRG_ratio_B (ratio-of-medians): `0.5226207714539138`
- FRG_ratio_B (per-step ratio median): `0.5123018134356906`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.010318958018223245`
- FRG_inc_delta_to_2delta: `37.10659623337371`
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
- margin_ratio_min_B: `-0.2773792285460862`
- margin_ratio_max_B: `0.7273792285460862`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.004037354234400362`
- OCR_global_B: `0.0035689822880755253`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.7143604499084487` / `0.7041081643265729` / `0.7931600547195621`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.04596264576559964`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.05493747442960739`
- log_detK_mean_median_ref: `-2.901564689891148`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.009286702144891024` / `0.009286702610552311`
- traceK_median_ref / froK_median_ref: `0.018573451787233353` / `0.01313341548666358`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.009286728221923113` / `0.009286662563681602`
- lambda2_raw_q10/q50/q90 medians: `0.009285959880799055` / `0.009286662563681602` / `0.20393674075603485`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020701979100704194` / `0.28352263867855076`
- detK_raw_q10/q50/q90 medians: `8.622905806987546e-05` / `8.62425658851862e-05` / `0.04192596115171909`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00011444091796875` / `0.000759124755859375`
- detK_postshift_q10/q50/q90 medians: `0.00010580098023638129` / `0.00010581653987173922` / `0.04233682341873646`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.010285960044711828` / `0.010286662727594376` / `0.20493673533201218`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0015`
- detg_mean_median_ref: `70.79368591308594`
- deg_detK_frac_ref: `0.468`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0034939537290483713` / `0.8797089159488678` / `0.282339945435524`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.003950524143874645` / `9.010582447052002`
- conditioning_samples_ref: `2000`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-priorimploder-pairs-r2/cell1-fixed-on-seed-only/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-priorimploder-pairs-r2/cell1-fixed-on-seed-only/simulation-v17-cuda/seed-1/report.md`
