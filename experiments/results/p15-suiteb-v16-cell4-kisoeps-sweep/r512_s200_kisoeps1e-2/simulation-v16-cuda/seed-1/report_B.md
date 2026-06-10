# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.05`
- beta_triplet: `[1.0, 1.05, 1.1]`

#### 2) Gain-stability outputs
- FRG1_B: `3.7298173452490486`
- FRG2_B: `1.8601505776296492`
- FRG_ratio_B: `0.4987243088454627`
- FRG_inc_delta_to_2delta: `3.3756786610164733`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.30127569115453734`
- margin_ratio_max_B: `0.7512756911545373`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.05024268239227948`
- OCR_global_B: `0.04382190624008045`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.0002426823922794738`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.029883988201618195`
- log_detK_mean_median_ref: `-3.510432529139959`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011424005788285285` / `0.00011424005788285285`
- traceK_median_ref / froK_median_ref: `0.0002284801157657057` / `0.00016156293713720515`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011424005788285285` / `0.00011424003969295882`
- lambda2_raw_q10/q50/q90 medians: `0.0001142399305535946` / `0.00011424003969295882` / `0.25555045902729034`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02911844104528427` / `0.03256498761475086`
- detK_raw_q10/q50/q90 medians: `1.3052095404475494e-08` / `1.3052122049828085e-08` / `0.06699885427951813`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0001773834228515625` / `0.5640449523925781`
- detK_postshift_q10/q50/q90 medians: `0.00010229784311377443` / `0.00010229784311377443` / `0.07228342071175575`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.010114239528775215` / `0.010114239528775215` / `0.2655504494905472`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0`
- detg_mean_median_ref: `64.48073959350586`
- deg_detK_frac_ref: `0.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0017263301997445524` / `0.05495026707649231` / `0.004815113730728626`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.038803426548838615` / `4.527440547943115`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-2/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-2/simulation-v16-cuda/seed-1/report.md`
