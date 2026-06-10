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
- FRG1_B: `8.356171352715652`
- FRG2_B: `4.966720620832029`
- FRG_ratio_B (ratio-of-medians): `0.5943775457904309`
- FRG_ratio_B (per-step ratio median): `0.534036128449568`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.060341417340862846`
- FRG_inc_delta_to_2delta: `8.31952952315519`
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
- margin_ratio_min_B: `-0.20562245420956915`
- margin_ratio_max_B: `0.6556224542095691`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0721794919319001`
- OCR_global_B: `0.06618877031171924`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9302017794477083` / `0.9245342156898924` / `0.9511759452217919`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.022179491931900094`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02097015269100666`
- log_detK_mean_median_ref: `-3.8646573038696097`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011405444820411503` / `0.00011405444820411503`
- traceK_median_ref / froK_median_ref: `0.00022810889640823007` / `0.00016130044969031587`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011405444820411503` / `0.00011405444820411503`
- lambda2_raw_q10/q50/q90 medians: `0.00011405243640183471` / `0.00011405444820411503` / `0.2281986102461815`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02072551213204861` / `0.024377131834626198`
- detK_raw_q10/q50/q90 medians: `1.3009890942328184e-08` / `1.3010349686481959e-08` / `0.05211012810468674`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5907154083251953`
- detK_postshift_q10/q50/q90 medians: `1.2411148873070488e-06` / `1.241119264250301e-06` / `0.052567681297659874`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011140524875372648` / `0.0011140544665977359` / `0.2291986122727394`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `68.0243911743164`
- deg_detK_frac_ref: `0.355`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0008249332604464144` / `0.014378955122083426` / `0.0018586130463518202`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.057283297181129456` / `7.436716556549072`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-cell1-rotation-area2-readback14-s200/gaussian-weak-half/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-cell1-rotation-area2-readback14-s200/gaussian-weak-half/simulation-v17-cuda/seed-1/report.md`
