# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda-diag-dv-a1p0.py`
- seed: `1`
- nx,ny,dx: `128,128,0.1`
- steps: `20`
- snapshot_interval: `20`

#### 1) Parameter summary
- beta_rb baseline/test/frg2: `0.0 / 1.0 / 2.0`
- active_q_pct: `5.0`
- rli_origin_q_pct: `5.0`
- field_interval: `1`
- field_downsample: `2`

#### 2) Executive summary (1 screen)
- Decision: `Effective`
- OCR_active median: `0.0012789042940101185`
- FRG1/FRG2: `0.03138285290399663` / `0.02096297064826986`
- FRG saturation ratio: `0.6679753020456669`
- LCE_C AUC: `0.020175048312730013`
- DeltaRLI mean/AUC: `0.0006744881091299809` / `0.014807490068905776`
- ALI global/active medians: `0.4670136272907257` / `0.9033307731151581`
- CAI bottleneck snapshot step: `20`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.0`

#### 3) Tier A: Counterfactual snapshot results
- step: `20`
- DeltaJ: `0.00018801423721015453`
- DeltaG: `2.1242523193359375`
- DeltaL: `0.0022031553089618683`
- `figures/tierA_deltaJ_heatmap_t20.png`
- `figures/tierA_deltaG_heatmap_t20.png`
- `figures/tierA_delta_distributions_t20.png`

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
- DeltaJ_preClamp: `0.00018801423721015453`
- DeltaJ_postClamp: `0.00018801423721015453`
- DeltaK_raw: `3.34580363414716e-10`
- DeltaK_reg: `1.5031546354293823e-06`
- DeltaG_preBlend: `2.1242523193359375`
- DeltaG_postBlend: `0.012037277221679688`
- `figures/cai_waterfall_t20.png`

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
