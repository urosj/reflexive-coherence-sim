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
- FRG1_B: `11.109052357321392`
- FRG2_B: `5.8636719167999996`
- FRG_ratio_B (ratio-of-medians): `0.5278282726730542`
- FRG_ratio_B (per-step ratio median): `0.5271670544250981`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.0006612182479560635`
- FRG_inc_delta_to_2delta: `6.830701025170063`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.27217172732694583`
- margin_ratio_max_B: `0.7221717273269458`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0777601067306154`
- OCR_global_B: `0.07387107839649423`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8964126721418036` / `0.8898500576701266` / `0.9459619952494059`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.027760106730615394`
- FRG_noise (same-beta repeat): `0.0` (enabled: `True`, samples: `200`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `0.0` / `0.0`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.025820095092058182`
- log_detK_mean_median_ref: `-3.656602623656173`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011425051707192324` / `0.00011425051707192324`
- traceK_median_ref / froK_median_ref: `0.00022850103414384648` / `0.00016157772188307717`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011425051707192324` / `0.00011425051707192324`
- lambda2_raw_q10/q50/q90 medians: `0.00011425051343394443` / `0.00011425051707192324` / `0.25216910243034363`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02547011896967888` / `0.030095685832202436`
- detK_raw_q10/q50/q90 medians: `1.3054461067696366e-08` / `1.3054461955874785e-08` / `0.06514426320791245`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5753307342529297`
- detK_postshift_q10/q50/q90 medians: `1.2415556511768955e-06` / `1.2415556511768955e-06` / `0.06565572693943977`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011142505682073534` / `0.0011142505682073534` / `0.25316908955574036`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.6767692565918`
- deg_detK_frac_ref: `0.47`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.001342268195003271` / `0.020169253461062908` / `0.0013316733529791236`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.06887957453727722` / `4.859543800354004`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-delta0p02-v16-bestcmd-cell4-512-s200-seed1-gateablation/B-nonlocal-off/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-delta0p02-v16-bestcmd-cell4-512-s200-seed1-gateablation/B-nonlocal-off/simulation-v16-cuda/seed-1/report.md`
