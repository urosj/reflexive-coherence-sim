# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda-diag-kappa-x3.py`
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
- Decision: `Weak-effective`
- OCR_active median: `2.719409279899725e-05`
- FRG1/FRG2: `0.17714688141616466` / `0.10371532593318486`
- FRG saturation ratio: `0.5854764425061753`
- LCE_C AUC: `0.4792053868764157`
- DeltaRLI mean/AUC: `0.00012059799193880033` / `0.025491009123241523`
- ALI global/active medians: `0.5056215524673462` / `0.9394950568675995`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.0`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `2.0637759007513523e-05`
- DeltaG: `2.3111572265625`
- DeltaL: `6.693601608276367e-05`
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
- DeltaJ_preClamp: `2.0637759007513523e-05`
- DeltaJ_postClamp: `2.0637759007513523e-05`
- DeltaK_raw: `1.2278178473934531e-11`
- DeltaK_reg: `2.4478882551193237e-05`
- DeltaG_preBlend: `2.3111572265625`
- DeltaG_postBlend: `0.02136993408203125`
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
- OCR_active_min: `0.05`
- FRG_min: `0.005`
- FRG_saturation_ratio_min: `0.6`
- ALI_redundant_min: `0.9`
- LCE_auc_min: `0.01`
- seed_var_max: `0.1`
