# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.01`
- beta_triplet: `[1.0, 1.01, 1.02]`

#### 2) Gain-stability outputs
- FRG1_B: `20.734652286804888`
- FRG2_B: `8.293352177479537`
- FRG_ratio_B (ratio-of-medians): `0.39997546439478315`
- FRG_ratio_B (per-step ratio median): `0.45494868031988933`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.05497321592510618`
- FRG_inc_delta_to_2delta: `19.738815684182093`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.4000245356052169`
- margin_ratio_max_B: `0.8500245356052168`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.06521556865212351`
- OCR_global_B: `0.058685677056610576`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8865860679332179` / `0.9077281731406308` / `0.913576805462352`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.015215568652123507`
- FRG_noise (same-beta repeat): `0.0` (enabled: `True`, samples: `200`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `0.0` / `0.0`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.026062484830617905`
- log_detK_mean_median_ref: `-3.6472583618644405`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011421336603234522` / `0.00011421336603234522`
- traceK_median_ref / froK_median_ref: `0.00022842673206469044` / `0.00016152518946910277`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011421336603234522` / `0.00011421336603234522`
- lambda2_raw_q10/q50/q90 medians: `0.0001142133587563876` / `0.00011421336603234522` / `0.2515806555747986`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.025533995218575` / `0.030193243920803067`
- detK_raw_q10/q50/q90 medians: `1.3046026481333683e-08` / `1.3046028257690523e-08` / `0.0646052435040474`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5746383666992188`
- detK_postshift_q10/q50/q90 medians: `1.2414728871590341e-06` / `1.2414728871590341e-06` / `0.06511517986655235`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011142134317196906` / `0.0011142134317196906` / `0.2525806427001953`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.6411018371582`
- deg_detK_frac_ref: `0.475`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0014206042396835983` / `0.02255874127149582` / `0.002296301885508001`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.05851434916257858` / `4.8356287479400635`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-delta0p01-v16-bestcmd-cell4-512-s200-seed1-gateablation/B-nonlocal-off/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-delta0p01-v16-bestcmd-cell4-512-s200-seed1-gateablation/B-nonlocal-off/simulation-v16-cuda/seed-1/report.md`
