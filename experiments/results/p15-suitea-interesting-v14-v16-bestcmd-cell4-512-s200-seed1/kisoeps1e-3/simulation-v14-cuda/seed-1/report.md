# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v14-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`
- snapshot_interval: `20`

#### 1) Parameter summary
- frg_suite: `A`
- beta_rb baseline/test/frg2: `0.0 / 1.0 / 2.0`
- delta_beta1/delta_beta2: `1.0` / `2.0`
- baseline/ semantics: `off branch (`baseline/`)`
- ocr_mask_source / ocr_mask_q: `off` / `5.0`
- Gate scope: Suite A strict gates (OCR/FRG1/FRG2/FRG_ratio/LCE/|DeltaRLI|).
- active_q_pct: `5.0`
- rli_origin_q_pct: `5.0`
- field_interval: `1`
- field_downsample: `2`

#### 2) Executive summary (1 screen)
- Decision (legacy / loose): `Weak-effective`
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['FRG_ratio']`
- strict_margins: `{'OCR_active': 0.004324079369494568, 'FRG1': 0.31947681853911614, 'FRG2': 0.1536556593298271, 'FRG_ratio': -0.11104162065059198, 'LCE_auc': 36.01943953273727, '|DeltaRLI_auc|': 2.659489181638521}`
- OCR_active median: `0.05432407936949457`
- FRG1/FRG2: `0.32447681853911614` / `0.15865565932982711`
- FRG_inc_1to2: `0.32800629517257646`
- FRG saturation ratio: `0.488958379349408`
- LCE_C AUC: `36.02943953273727`
- DeltaRLI mean/AUC: `-0.013444478830697744` / `-2.6694891816385207`
- ALI global/active medians: `0.3593340367078781` / `0.8203329145908356`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.45614249999999995`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.0452820360660553`
- DeltaG: `0.0302734375`
- DeltaL: `30.84349822998047`
- `figures/tierA_deltaJ_heatmap_t200.png`
- `figures/tierA_deltaG_heatmap_t200.png`
- `figures/tierA_delta_distributions_t200.png`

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
- DeltaJ_preClamp: `0.06738969683647156`
- DeltaJ_postClamp: `0.0452820360660553`
- DeltaK_raw: `0.0017661150853882646`
- DeltaK_reg: `0.0023050084710121155`
- DeltaG_preBlend: `0.0302734375`
- DeltaG_postBlend: `0.00681304931640625`
- `figures/cai_waterfall_t200.png`

#### 9) ALI: Redundancy / alignment
- `figures/ali_over_time.png`
- `figures/ali_hist.png`

#### 10) Cross-version fingerprints (when running experiment matrix)
- matrix output is produced by `experiments/scripts/run_readback_matrix.py`.
- for single Tier B runs this section is informational only.

#### 11) Notes / anomalies (auto + manual)
- RB_dominated: `False`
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
