# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v12-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `500`
- snapshot_interval: `20`

#### 1) Parameter summary
- beta_rb baseline/test/frg2: `0.0 / 1.0 / 2.0`
- active_q_pct: `5.0`
- rli_origin_q_pct: `5.0`
- field_interval: `1`
- field_downsample: `2`

#### 2) Executive summary (1 screen)
- Decision (legacy / loose): `Weak-effective`
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['OCR_active', 'FRG_ratio']`
- strict_margins: `{'OCR_active': -0.02205322274195385, 'FRG1': 0.6221324144315935, 'FRG2': 0.3117985511115786, 'FRG_ratio': -0.09484583507263555, 'LCE_auc': 175.28932789155797, '|DeltaRLI_auc|': 0.39246839767135966}`
- OCR_active median: `0.027946777258046153`
- FRG1/FRG2: `0.6271324144315935` / `0.3167985511115786`
- FRG saturation ratio: `0.5051541649273644`
- LCE_C AUC: `175.29932789155797`
- DeltaRLI mean/AUC: `-0.0008342690791416727` / `-0.40246839767135967`
- ALI global/active medians: `0.36531931161880493` / `0.8016220927238464`
- CAI bottleneck snapshot step: `500`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.51170496`

#### 3) Tier A: Counterfactual snapshot results
- step: `500`
- DeltaJ: `0.00027626752853393555`
- DeltaG: `196911.7734375`
- DeltaL: `9.597345352172852`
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
- DeltaJ_preClamp: `0.008688390254974365`
- DeltaJ_postClamp: `0.00027626752853393555`
- DeltaK_raw: `0.0032937303261633133`
- DeltaK_reg: `0.003242257982492447`
- DeltaG_preBlend: `196911.7734375`
- DeltaG_postBlend: `0.022612571716308594`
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
