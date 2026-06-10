# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v15-cuda.py`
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
- strict_failed_thresholds: `['OCR_active', 'FRG_ratio']`
- strict_margins: `{'OCR_active': -0.002119843906940408, 'FRG1': 0.29801328419399475, 'FRG2': 0.1720007659862352, 'FRG_ratio': -0.015864665945365286, 'LCE_auc': 27.18406919848807, '|DeltaRLI_auc|': 0.9057115386400859}`
- OCR_active median: `0.047880156093059595`
- FRG1/FRG2: `0.30301328419399476` / `0.1770007659862352`
- FRG_inc_1to2: `0.29275424067540745`
- FRG saturation ratio: `0.5841353340546347`
- LCE_C AUC: `27.194069198488073`
- DeltaRLI mean/AUC: `-0.004578630310460177` / `-0.9157115386400859`
- ALI global/active medians: `0.36502426862716675` / `0.8124523162841797`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.8402624999999999`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.00325852632522583`
- DeltaG: `6751.537353515625`
- DeltaL: `0.00544130802154541`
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
- DeltaJ_preClamp: `0.00325852632522583`
- DeltaJ_postClamp: `0.00325852632522583`
- DeltaK_raw: `0.0013607050135533427`
- DeltaK_reg: `0.00024053826928138733`
- DeltaG_preBlend: `6751.537353515625`
- DeltaG_postBlend: `0.001522064208984375`
- `figures/cai_waterfall_t200.png`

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
