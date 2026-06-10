# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.02`
- beta_triplet: `[1.0, 1.02, 1.04]`

#### 2) Gain-stability outputs
- FRG1_B: `13.32420540911999`
- FRG2_B: `7.737596391242833`
- FRG_ratio_B (ratio-of-medians): `0.5807172850957488`
- FRG_ratio_B (per-step ratio median): `0.5660097878209219`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.014707497274826897`
- FRG_inc_delta_to_2delta: `13.654038907403265`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.21928271490425122`
- margin_ratio_max_B: `0.6692827149042512`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.03437645515693902`
- OCR_global_B: `0.025729063459233044`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8787444846319097` / `0.8524590163934425` / `0.8819813740424276`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.015623544843060985`
- FRG_noise (same-beta repeat): `0.0` (enabled: `True`, samples: `200`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `0.0` / `0.0`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.028521236032247543`
- log_detK_mean_median_ref: `-3.557106347614093`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0001137227300205268` / `0.0001137227300205268`
- traceK_median_ref / froK_median_ref: `0.0002274454600410536` / `0.0001608313323231414`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0001137227300205268` / `0.00011372271910659038`
- lambda2_raw_q10/q50/q90 medians: `0.00011372262088116258` / `0.00011372271910659038` / `0.25298574566841125`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.027429484575986863` / `0.030965024419128892`
- detK_raw_q10/q50/q90 medians: `1.2934122661789615e-08` / `1.2934147530785367e-08` / `0.06533361598849297`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `4.57763671875e-05` / `0.5636749267578125`
- detK_postshift_q10/q50/q90 medians: `1.2403795039972465e-06` / `1.2403796176840842e-06` / `0.06584582850337029`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011137226829305291` / `0.00111372274113819` / `0.253985732793808`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.02593994140625`
- deg_detK_frac_ref: `0.74`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0020541370613500476` / `0.6294320225715637` / `0.041107434779405594`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.003153991885483265` / `7.156053304672241`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-delta0p02-v16-bestcmd-cell4-512-s200-seed1-gateablation/C-both-off/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-delta0p02-v16-bestcmd-cell4-512-s200-seed1-gateablation/C-both-off/simulation-v16-cuda/seed-1/report.md`
