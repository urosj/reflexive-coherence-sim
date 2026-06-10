# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda-diag-kappa-x10.py`
- seed: `1`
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
- Decision: `Effective`
- OCR_active median: `0.002213640387885294`
- FRG1/FRG2: `0.09927879560729058` / `0.0711634135147835`
- FRG saturation ratio: `0.7168037553110765`
- LCE_C AUC: `2.787853283984967`
- DeltaRLI mean/AUC: `0.0033264144199279685` / `0.6605918915593809`
- ALI global/active medians: `0.5116832256317139` / `0.9198750555515289`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.2547443775`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `5.9142010286450386e-05`
- DeltaG: `17.88677978515625`
- DeltaL: `5.9604644775390625e-05`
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
- DeltaJ_preClamp: `5.9142010286450386e-05`
- DeltaJ_postClamp: `5.9142010286450386e-05`
- DeltaK_raw: `1.1006022759829648e-09`
- DeltaK_reg: `1.1056661605834961e-05`
- DeltaG_preBlend: `17.88677978515625`
- DeltaG_postBlend: `0.205291748046875`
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
- OCR_active_min: `0.05`
- FRG_min: `0.005`
- FRG_saturation_ratio_min: `0.6`
- ALI_redundant_min: `0.9`
- LCE_auc_min: `0.01`
- seed_var_max: `0.1`
