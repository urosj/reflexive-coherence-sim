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
- FRG1_B: `11.862827217689116`
- FRG2_B: `3.61260837989912`
- FRG_ratio_B (ratio-of-medians): `0.30453182142886787`
- FRG_ratio_B (per-step ratio median): `0.29421093609896676`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.010320885329901108`
- FRG_inc_delta_to_2delta: `12.120753135783843`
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
- margin_ratio_min_B: `-0.4954681785711322`
- margin_ratio_max_B: `0.9454681785711321`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0762396878757513`
- OCR_global_B: `0.06694837923747535`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9259476932118716` / `0.9520476977959167` / `0.9236866934627925`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.026239687875751302`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.020869605243206024`
- log_detK_mean_median_ref: `-3.8694620192624427`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.000114052789285779` / `0.000114052789285779`
- traceK_median_ref / froK_median_ref: `0.000228105578571558` / `0.0001612980995560065`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.000114052789285779` / `0.000114052789285779`
- lambda2_raw_q10/q50/q90 medians: `0.00011405278564780019` / `0.000114052789285779` / `0.22830189764499664`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02073110342025757` / `0.024385223910212514`
- detK_raw_q10/q50/q90 medians: `1.3009882060543987e-08` / `1.3009882948722407e-08` / `0.05216361582279205`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5939464569091797`
- detK_postshift_q10/q50/q90 medians: `1.241115569428075e-06` / `1.241115569428075e-06` / `0.052621401846408844`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011140528367832303` / `0.0011140528367832303` / `0.22930189967155457`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `68.0185432434082`
- deg_detK_frac_ref: `0.5`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0007150800374802202` / `0.011611007153987885` / `0.001722608518321067`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0652523972094059` / `6.6943745613098145`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/baseline-off/simulation-v17-cuda/seed-1/report.md`
