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
- FRG1_B: `4.838258704702193`
- FRG2_B: `2.3001673761788086`
- FRG_ratio_B: `0.47541223331915944`
- FRG_inc_delta_to_2delta: `4.736961520527024`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.3245877666808406`
- margin_ratio_max_B: `0.7745877666808405`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.044900540279977294`
- OCR_global_B: `0.003871381446458118`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.005099459720022709`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.026450559496879578`
- log_detK_mean_median_ref: `-3.632477990007958`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.025531440414488314` / `0.029836103878915308`
- detK_floor_value / pin_threshold: `1e-08` / `1.000001e-08`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `64.03147506713867`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0015508267097175121` / `0.040345506742596626` / `0.003551876754499972`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.04531479626893997` / `4.985103130340576`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-detk-floor-ablation/r512_s200_detk1e-8/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-detk-floor-ablation/r512_s200_detk1e-8/simulation-v16-cuda/seed-1/report.md`
