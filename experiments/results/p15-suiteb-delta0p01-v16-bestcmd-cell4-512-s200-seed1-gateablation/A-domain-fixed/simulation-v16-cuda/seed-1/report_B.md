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
- FRG1_B: `24.188667983302498`
- FRG2_B: `13.054342514138538`
- FRG_ratio_B (ratio-of-medians): `0.5396883583316554`
- FRG_ratio_B (per-step ratio median): `0.5551368945748573`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.01544853624320186`
- FRG_inc_delta_to_2delta: `27.538693109979825`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.26031164166834464`
- margin_ratio_max_B: `0.7103116416683446`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.02296696889416662`
- OCR_global_B: `0.007129159806260435`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8595563805376356` / `0.8621963722906816` / `0.8619372279942701`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.027033031105833383`
- FRG_noise (same-beta repeat): `0.0` (enabled: `True`, samples: `200`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `0.0` / `0.0`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.027046076953411102`
- log_detK_mean_median_ref: `-3.610213487018229`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0001137828003265895` / `0.00011378277486073785`
- traceK_median_ref / froK_median_ref: `0.00022756574617233127` / `0.0001609163882676512`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011378287308616564` / `0.00011378217459423468`
- lambda2_raw_q10/q50/q90 medians: `0.00011376991460565478` / `0.00011378217459423468` / `0.25308549404144287`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.026305914670228955` / `0.030180025845766068`
- detK_raw_q10/q50/q90 medians: `1.294491802639186e-08` / `1.29478232580027e-08` / `0.06532854959368706`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `1.1444091796875e-05` / `0.5625057220458984`
- detK_postshift_q10/q50/q90 medians: `1.2404848348523956e-06` / `1.2405137681525957e-06` / `0.06584099307656288`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011137699475511909` / `0.0011137822293676436` / `0.2540854811668396`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.0266342163086`
- deg_detK_frac_ref: `0.51`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0015602546627633274` / `0.09337134286761284` / `0.010160557460039854`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0151295131072402` / `5.565433979034424`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-delta0p01-v16-bestcmd-cell4-512-s200-seed1-gateablation/A-domain-fixed/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-delta0p01-v16-bestcmd-cell4-512-s200-seed1-gateablation/A-domain-fixed/simulation-v16-cuda/seed-1/report.md`
