# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda-diag-kappa10-blend-0p0225.py`
- seed: `3`
- nx,ny,dx: `128,128,0.1`
- steps: `200`
- snapshot_interval: `20`

#### 1) Parameter summary
- beta_rb baseline/test/frg2: `0.0 / 1.0 / 2.0`
- active_q_pct: `5.0`
- rli_origin_q_pct: `5.0`
- field_interval: `1`
- field_downsample: `2`

#### 2) Executive summary (1 screen)
- Decision (legacy / loose): `Effective`
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['OCR_active']`
- strict_margins: `{'OCR_active': -0.004378524412373623, 'FRG1': 0.08515516347190033, 'FRG2': 0.11166156391256474, 'FRG_ratio': 0.6940086781344691, 'LCE_auc': 2.612812558302852, '|DeltaRLI_auc|': 0.1861884590582092}`
- OCR_active median: `0.04562147558762638`
- FRG1/FRG2: `0.09015516347190033` / `0.11666156391256474`
- FRG saturation ratio: `1.294008678134469`
- LCE_C AUC: `2.6228125583028516`
- DeltaRLI mean/AUC: `0.0009852063428291745` / `0.1961884590582092`
- ALI global/active medians: `0.46727119386196136` / `0.8575837016105652`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.4469590125`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.00018877815455198288`
- DeltaG: `18.6005859375`
- DeltaL: `0.0014785230159759521`
- `figures/tierA_deltaJ_heatmap_t200.png`
- `figures/tierA_deltaG_heatmap_t200.png`
- `figures/tierA_delta_distributions_t200.png`

#### 4) OCR: Term dominance over time
- `figures/ocr_term_energy_stack.png`
- `figures/ocr_over_time.png`

#### 5) FRG: Gain and saturation
- `figures/frg_vs_beta.png`
- `figures/frg_saturation_ratio.png`

#### 6) Tier B: Lagged causal effects (experience accumulation)
- `figures/lce_lag_curves.png`
- `figures/lce_divergence_map_tau1.png` (if available)
- `figures/lce_divergence_map_tau2.png` (if available)
- `figures/lce_divergence_map_tau5.png` (if available)

#### 7) RLI: Return / loop closure
- `figures/rli_curves.png`

#### 8) CAI: Attenuation bottleneck
- DeltaJ_preClamp: `0.00018877815455198288`
- DeltaJ_postClamp: `0.00018877815455198288`
- DeltaK_raw: `7.3690671342774294e-09`
- DeltaK_reg: `7.120706140995026e-05`
- DeltaG_preBlend: `18.6005859375`
- DeltaG_postBlend: `0.007720947265625`
- `figures/cai_waterfall_t200.png`

#### 9) ALI: Redundancy / alignment
- `figures/ali_over_time.png`
- `figures/ali_hist.png`

#### 10) Cross-version fingerprints (when running experiment matrix)
- matrix output is produced by `experiments/scripts/run_readback_matrix.py`.
- for single Tier B runs this section is informational only.

#### 11) Notes / anomalies (auto + manual)
- RB_dominated: `True`
- Saturation_clamp: `False`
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
