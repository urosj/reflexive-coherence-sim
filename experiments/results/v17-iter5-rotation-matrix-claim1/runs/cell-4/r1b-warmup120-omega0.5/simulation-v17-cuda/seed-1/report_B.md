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
- FRG1_B: `0.22303249351920462`
- FRG2_B: `0.17544639598833978`
- FRG_ratio_B (ratio-of-medians): `0.7866405169004936`
- FRG_ratio_B (per-step ratio median): `0.8400234244400493`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.05338290753955566`
- FRG_inc_delta_to_2delta: `0.2380388707135005`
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
- margin_ratio_min_B: `-0.013359483099506408`
- margin_ratio_max_B: `0.46335948309950636`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.1365781954758228`
- OCR_global_B: `0.10833861851968907`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9806763285024107` / `0.9806763285024107` / `0.9759150873281262`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.08657819547582281`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02287667617201805`
- log_detK_mean_median_ref: `-3.7776374138753597`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0008860942325554788` / `0.0008854369516484439`
- traceK_median_ref / froK_median_ref: `0.0017764951917342842` / `0.0012579100439324975`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0008902887930162251` / `0.0008829670259729028`
- lambda2_raw_q10/q50/q90 medians: `6.363086981764354e-07` / `0.0008829670259729028` / `0.25001536309719086`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.022613083943724632` / `0.028600601479411125`
- detK_raw_q10/q50/q90 medians: `4.051241763933233e-13` / `7.868826230605919e-07` / `0.0628783255815506`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00030517578125` / `0.504547119140625`
- detK_postshift_q10/q50/q90 medians: `4.051241763933233e-13` / `7.868826230605919e-07` / `0.0628783255815506`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.504547119140625`
- lambda2_post_q10/q50/q90 medians: `6.363086981764354e-07` / `0.0008829670259729028` / `0.25001536309719086`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.504547119140625` / `0.504547119140625`
- detK_used_floor_frac_median_ref: `0.504547119140625`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `26.08867359161377`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0004417909076437354` / `0.003969024866819382` / `4.8146968765649945e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.09806127846240997` / `6.425530195236206`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/report.md`
