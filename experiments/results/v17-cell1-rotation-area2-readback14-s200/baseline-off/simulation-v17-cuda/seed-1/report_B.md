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
- FRG1_B: `7.219592011948278`
- FRG2_B: `6.263911847267249`
- FRG_ratio_B (ratio-of-medians): `0.8676268460738132`
- FRG_ratio_B (per-step ratio median): `0.7117981029338276`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.15582874313998563`
- FRG_inc_delta_to_2delta: `13.315137965676888`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- rotation_envelope_warnings: `[]`
- gain_stability_pass_B: `True`
- decision_gain_stability_B: `Pass`
- decision_gain_stability: `Pass`
- regime_B_base: `linear-ish`
- regime_B: `linear-ish`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `0.0676268460738132`
- margin_ratio_max_B: `0.38237315392618676`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.07640374522606301`
- OCR_global_B: `0.06756296223208968`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9353318428583633` / `0.91777619320874` / `0.9124598774438282`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.026403745226063008`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.0208482863381505`
- log_detK_mean_median_ref: `-3.8704835245918856`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0001140442764153704` / `0.0001140442764153704`
- traceK_median_ref / froK_median_ref: `0.0002280885528307408` / `0.00016128605784615502`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0001140442764153704` / `0.0001140442764153704`
- lambda2_raw_q10/q50/q90 medians: `0.0001140423264587298` / `0.0001140442764153704` / `0.22794248908758163`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020703704655170442` / `0.024364472180604935`
- detK_raw_q10/q50/q90 medians: `1.3007538601783608e-08` / `1.3007982690993458e-08` / `0.052002083510160446`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.590667724609375`
- detK_postshift_q10/q50/q90 medians: `1.2410922636263422e-06` / `1.2410965268827567e-06` / `0.05245916545391083`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011140423594042659` / `0.001114044280257076` / `0.22894249856472015`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `68.01548385620117`
- deg_detK_frac_ref: `0.345`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0006992373964749277` / `0.011015692725777626` / `0.0018387160380370915`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.06834177672863007` / `6.789820194244385`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-cell1-rotation-area2-readback14-s200/baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-cell1-rotation-area2-readback14-s200/baseline-off/simulation-v17-cuda/seed-1/report.md`
