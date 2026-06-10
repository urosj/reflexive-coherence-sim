# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda-diag-kappa10-blend-0p0125.py`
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
- OCR_active median: `0.0423157190391342`
- FRG1/FRG2: `0.2456616195395773` / `0.12280130689740082`
- FRG saturation ratio: `0.4998799044273053`
- LCE_C AUC: `22.768988730386603`
- DeltaRLI mean/AUC: `-0.005235224332625635` / `-1.0486720792295778`
- ALI global/active medians: `0.4652605801820755` / `0.7874363660812378`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.529536`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.12160319089889526`
- DeltaG: `670.26611328125`
- DeltaL: `2.506106376647949`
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
- DeltaJ_preClamp: `0.12160319089889526`
- DeltaJ_postClamp: `0.12160319089889526`
- DeltaK_raw: `0.002346032306718371`
- DeltaK_reg: `0.003257783129811287`
- DeltaG_preBlend: `670.26611328125`
- DeltaG_postBlend: `0.12474822998046875`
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
