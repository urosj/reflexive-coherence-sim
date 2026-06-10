# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `500`
- snapshot_interval: `20`

#### 1) Parameter summary
- beta_rb baseline/test/frg2: `0.0 / 0.1 / 0.2`
- active_q_pct: `5.0`
- rli_origin_q_pct: `5.0`
- field_interval: `1`
- field_downsample: `2`

#### 2) Executive summary (1 screen)
- Decision (legacy / loose): `Weak-effective`
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['OCR_active', 'FRG_ratio']`
- strict_margins: `{'OCR_active': -0.04716328324296472, 'FRG1': 4.8393451426682494, 'FRG2': 2.543606117004299, 'FRG_ratio': -0.07390079733253496, 'LCE_auc': 138.9230412428851, '|DeltaRLI_auc|': 1.7163142986419038}`
- OCR_active median: `0.0028367167570352843`
- FRG1/FRG2: `4.844345142668249` / `2.548606117004299`
- FRG saturation ratio: `0.526099202667465`
- LCE_C AUC: `138.93304124288508`
- DeltaRLI mean/AUC: `0.003450895675956171` / `1.7263142986419038`
- ALI global/active medians: `0.3702256381511688` / `0.7914315760135651`
- CAI bottleneck snapshot step: `500`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.0`

#### 3) Tier A: Counterfactual snapshot results
- step: `500`
- DeltaJ: `0.03216451406478882`
- DeltaG: `51295.80859375`
- DeltaL: `0.776036262512207`
- `figures/tierA_deltaJ_heatmap_t500.png`
- `figures/tierA_deltaG_heatmap_t500.png`
- `figures/tierA_delta_distributions_t500.png`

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
- DeltaJ_preClamp: `0.02901005744934082`
- DeltaJ_postClamp: `0.03216451406478882`
- DeltaK_raw: `0.0003201837029109811`
- DeltaK_reg: `0.0009246096014976501`
- DeltaG_preBlend: `51295.80859375`
- DeltaG_postBlend: `0.0165863037109375`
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
