# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`
- snapshot_interval: `20`

#### 1) Parameter summary
- frg_suite: `A`
- beta_rb baseline/test/frg2: `1.0 / 1.01 / 1.02`
- delta_beta1/delta_beta2: `0.010000000000000009` / `0.020000000000000018`
- baseline/ semantics: `reference branch (`baseline/`)`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0`
- Gate scope: Suite A strict gates (OCR/FRG1/FRG2/FRG_ratio/LCE/|DeltaRLI|).
- active_q_pct: `5.0`
- rli_origin_q_pct: `5.0`
- field_interval: `1`
- field_downsample: `2`
- run_noise_floor: `True`

#### 2) Executive summary (1 screen)
- Decision (legacy / loose): `Weak-effective`
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['OCR_active', 'FRG_ratio']`
- strict_margins: `{'OCR_active': -0.027033031105833383, 'FRG1': 24.1836679833025, 'FRG2': 13.049342514138537, 'FRG_ratio': -0.06031164166834457, 'LCE_auc': 25.42725690848002, '|DeltaRLI_auc|': 1.04232236077724}`
- OCR_active median: `0.02296696889416662`
- FRG1/FRG2: `24.188667983302498` / `13.054342514138538`
- FRG_inc_1to2: `27.538693109979825`
- FRG saturation ratio (ratio-of-medians): `0.5396883583316554`
- FRG saturation ratio (per-step ratio median): `0.5551368945748573`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8595563805376356` / `0.8621963722906816` / `0.8619372279942701`
- FRG_noise (same-beta repeat): `0.0` (enabled: `True`)
- LCE_C AUC: `25.437256908480023`
- DeltaRLI mean/AUC: `0.005274106925953901` / `1.05232236077724`
- ALI global/active medians: `0.3819217085838318` / `0.810806393623352`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.43718399999999996`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.027249008417129517`
- DeltaG: `0.2994384765625`
- DeltaL: `14.063068866729736`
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
- DeltaJ_preClamp: `0.04272449016571045`
- DeltaJ_postClamp: `0.027249008417129517`
- DeltaK_raw: `0.0007555297343060374`
- DeltaK_reg: `0.003445276990532875`
- DeltaG_preBlend: `0.2994384765625`
- DeltaG_postBlend: `0.00067138671875`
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


<!-- TIERC_SUITE_B_START -->
## Suite B (Gain-Stability Around Operating Point)

- frg_suite: `B`
- beta_triplet: `[1.0, 1.01, 1.02]`
- FRG1_B / FRG2_B / FRG_ratio_B: `24.188667983302498` / `13.054342514138538` / `0.5396883583316554`
- FRG_ratio_B_stepwise_median: `0.5551368945748573`
- FRG_ratio_B_aggregation_gap: `0.01544853624320186`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8595563805376356` / `0.8621963722906816` / `0.8619372279942701`
- FRG_noise: `0.0` (enabled: `True`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.51` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
