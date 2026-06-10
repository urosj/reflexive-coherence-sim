# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda-diag-kappa10-blend-0p02.py`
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
- OCR_active median: `0.04994448397599495`
- FRG1/FRG2: `0.1505745639423505` / `0.09738685004611548`
- FRG saturation ratio: `0.6467682687944198`
- LCE_C AUC: `7.051070029515344`
- DeltaRLI mean/AUC: `-0.04634158621378032` / `-9.124629953965972`
- ALI global/active medians: `0.47590431571006775` / `0.838187962770462`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.9405`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.05853758379817009`
- DeltaG: `66.9835205078125`
- DeltaL: `0.11269262433052063`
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
- DeltaJ_preClamp: `0.05853758379817009`
- DeltaJ_postClamp: `0.05853758379817009`
- DeltaK_raw: `8.675671449509537e-05`
- DeltaK_reg: `0.00012753158807754517`
- DeltaG_preBlend: `66.9835205078125`
- DeltaG_postBlend: `0.04273223876953125`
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
