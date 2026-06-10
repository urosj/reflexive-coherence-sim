# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `64,64,0.1`
- steps: `12`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.1`
- beta_triplet: `[1.0, 1.1, 1.2]`

#### 2) Gain-stability outputs
- FRG1_B: `0.345889479835259`
- FRG2_B: `0.2679704792238853`
- FRG_ratio_B (ratio-of-medians): `0.7747286195311293`
- FRG_ratio_B (per-step ratio median): `0.5769947583921947`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.19773386113893454`
- FRG_inc_delta_to_2delta: `0.4878805618963926`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.025271380468870785`
- margin_ratio_max_B: `0.47527138046887074`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.10329066170954548`
- OCR_global_B: `0.06503990121284733`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9647197420634845` / `0.8673202614379021` / `0.8931100217864858`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.05329066170954548`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `3.430241107940674`
- log_detK_mean_median_ref: `1.2321346226183127`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `1.6379401087760925` / `1.6413889527320862`
- traceK_median_ref / froK_median_ref: `3.4940123558044434` / `2.5965700149536133`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `2.259462356567383` / `1.1108452677726746`
- lambda2_raw_q10/q50/q90 medians: `0.7708876729011536` / `1.1108452677726746` / `1.6280943751335144`
- detK_mean_q10_ref / detK_mean_q90_ref: `2.694544148445129` / `4.316055870056153`
- detK_raw_q10/q50/q90 medians: `1.0566601753234863` / `2.6546391248703003` / `6.55793309211731`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.0`
- detK_postshift_q10/q50/q90 medians: `1.0566601753234863` / `2.6546391248703003` / `6.55793309211731`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.7708876729011536` / `1.1108452677726746` / `1.6280943751335144`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0`
- detg_mean_median_ref: `0.9305720627307892`
- deg_detK_frac_ref: `0.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.11054031178355217` / `1.8630856275558472` / `0.5970897078514099`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.05946798250079155` / `0.6520087420940399`
- conditioning_samples_ref: `12`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/r1a-seed-stronger/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/r1a-seed-stronger/simulation-v17-cuda/seed-1/report.md`
