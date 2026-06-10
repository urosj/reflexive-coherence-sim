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
- FRG1_B: `0.22366994995634287`
- FRG2_B: `0.1627506958401197`
- FRG_ratio_B (ratio-of-medians): `0.7276377352932686`
- FRG_ratio_B (per-step ratio median): `0.5860791543012702`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.14155858099199836`
- FRG_inc_delta_to_2delta: `0.3087067296557289`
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
- margin_ratio_min_B: `-0.07236226470673146`
- margin_ratio_max_B: `0.5223622647067314`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.13305806265553333`
- OCR_global_B: `0.11771283320374651`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9806763285024107` / `0.9711538461538415` / `0.9711538461538415`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.08305806265553332`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02334274910390377`
- log_detK_mean_median_ref: `-3.757468898543179`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0020176450489088893` / `0.0020127941388636827`
- traceK_median_ref / froK_median_ref: `0.004029807168990374` / `0.002849994460120797`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0020181438885629177` / `0.0020119468681514263`
- lambda2_raw_q10/q50/q90 medians: `8.004465712474484e-07` / `0.0020119468681514263` / `0.24316853284835815`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.022587972320616243` / `0.02849440909922123`
- detK_raw_q10/q50/q90 medians: `6.414898993944984e-13` / `4.059112143295351e-06` / `0.06083526462316513`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0003662109375` / `0.47698974609375`
- detK_postshift_q10/q50/q90 medians: `6.414898993944984e-13` / `4.059112143295351e-06` / `0.06083526462316513`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.47698974609375`
- lambda2_post_q10/q50/q90 medians: `8.004465712474484e-07` / `0.0020119468681514263` / `0.24316853284835815`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.47698974609375` / `0.47698974609375`
- detK_used_floor_frac_median_ref: `0.47698974609375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `25.97606658935547`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0011912132613360882` / `0.009159608744084835` / `3.959806235798169e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.10709640756249428` / `4.2937421798706055`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/report.md`
