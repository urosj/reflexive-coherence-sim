# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `500`
- snapshot_interval: `20`

#### 1) Parameter summary
- frg_suite: `A`
- beta_rb baseline/test/frg2: `1.0 / 1.1 / 1.2`
- delta_beta1/delta_beta2: `0.10000000000000009` / `0.19999999999999996`
- baseline/ semantics: `reference branch (`baseline/`)`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0`
- Gate scope: Suite A strict gates (OCR/FRG1/FRG2/FRG_ratio/LCE/|DeltaRLI|).
- active_q_pct: `5.0`
- rli_origin_q_pct: `5.0`
- field_interval: `1`
- field_downsample: `2`

#### 2) Executive summary (1 screen)
- Decision (legacy / loose): `Weak-effective`
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['OCR_active', 'FRG_ratio']`
- strict_margins: `{'OCR_active': -0.0369537431340845, 'FRG1': 5.192253635139935, 'FRG2': 2.36348308313372, 'FRG_ratio': -0.14428179777116207, 'LCE_auc': 169.54493741798558, '|DeltaRLI_auc|': 4.57909599719393}`
- OCR_active median: `0.013046256865915505`
- FRG1/FRG2: `5.197253635139935` / `2.36848308313372`
- FRG_inc_1to2: `5.237998928113907`
- FRG saturation ratio: `0.4557182022288379`
- LCE_C AUC: `169.55493741798557`
- DeltaRLI mean/AUC: `-0.009191010863355385` / `-4.58909599719393`
- ALI global/active medians: `0.3697732836008072` / `0.791953831911087`
- CAI bottleneck snapshot step: `500`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.23913561599999997`

#### 3) Tier A: Counterfactual snapshot results
- step: `500`
- DeltaJ: `0.02804851531982422`
- DeltaG: `1226.458984375`
- DeltaL: `8.062591552734375`
- `figures/tierA_deltaJ_heatmap_t500.png`
- `figures/tierA_deltaG_heatmap_t500.png`
- `figures/tierA_delta_distributions_t500.png`

#### 4) OCR: Term dominance over time
- `figures/ocr_term_energy_stack.png`
- `figures/ocr_over_time.png`

#### 5) FRG: Gain and saturation
- `figures/frg_vs_beta.png`
- `figures/frg_saturation_ratio.png`
- Suite A `FRG_ratio` is a global concavity indicator across the turn-on envelope (`baseline -> rb -> rb2`).
- In this implementation, normalized local linearity would target ratio near `1`; Suite A ratio is not a local operating-point test.

#### 6) Tier B: Lagged causal effects (experience accumulation)
- `figures/lce_lag_curves.png`
- `figures/lce_divergence_map_tau1.png` (if available)
- `figures/lce_divergence_map_tau2.png` (if available)
- `figures/lce_divergence_map_tau5.png` (if available)

#### 7) RLI: Return / loop closure
- `figures/rli_curves.png`

#### 8) CAI: Attenuation bottleneck
- DeltaJ_preClamp: `0.03482300043106079`
- DeltaJ_postClamp: `0.02804851531982422`
- DeltaK_raw: `4.4393353164196014e-05`
- DeltaK_reg: `0.0049961283802986145`
- DeltaG_preBlend: `1226.458984375`
- DeltaG_postBlend: `0.02881622314453125`
- `figures/cai_waterfall_t500.png`

#### 9) ALI: Redundancy / alignment
- `figures/ali_over_time.png`
- `figures/ali_hist.png`

#### 10) Cross-version fingerprints (when running experiment matrix)
- matrix output is produced by `experiments/scripts/run_readback_matrix.py`.
- for single Tier B runs this section is informational only.

#### 11) Notes / anomalies (auto + manual)
- RB_dominated: `True`
- Saturation_clamp: `True`
- Redundant_channel: `False`
- Negative_control_fail: `None`
- Non_reproducible: `None`
- Closure_dependent: `None`

## Thresholds
- thresholds_source: `experiments/scripts/landscape_readback_thresholds.json`
- OCR_active_min: `0.05`
- FRG_min: `0.005`
- FRG1_min: `0.005`
- FRG2_min: `0.005`
- FRG_saturation_ratio_min: `0.6`
- ALI_redundant_min: `0.9`
- LCE_auc_min: `0.01`
- DeltaRLI_auc_abs_min: `0.01`
- seed_var_max: `0.1`


<!-- TIERC_SUITE_B_START -->
## Suite B (Gain-Stability Around Operating Point)

- frg_suite: `B`
- beta_triplet: `[1.0, 1.1, 1.2]`
- FRG1_B / FRG2_B / FRG_ratio_B: `5.197253635139935` / `2.36848308313372` / `0.4557182022288379`
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
