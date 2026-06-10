# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`
- snapshot_interval: `20`

#### 1) Parameter summary
- frg_suite: `A`
- beta_rb baseline/test/frg2: `1.0 / 1.05 / 1.1`
- delta_beta1/delta_beta2: `0.050000000000000044` / `0.10000000000000009`
- baseline/ semantics: `reference branch (`baseline/`)`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0`
- Gate scope: Suite A strict gates (OCR/FRG1/FRG2/FRG_ratio/LCE/|DeltaRLI|).
- active_q_pct: `5.0`
- rli_origin_q_pct: `5.0`
- field_interval: `1`
- field_downsample: `2`

#### 2) Executive summary (1 screen)
- Decision (legacy / loose): `Effective`
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['OCR_active']`
- strict_margins: `{'OCR_active': -0.015106563741794435, 'FRG1': 4.336018473849845, 'FRG2': 2.785866023579622, 'FRG_ratio': 0.04290581585659359, 'LCE_auc': 21.482958403759955, '|DeltaRLI_auc|': 0.4027480772350266}`
- OCR_active median: `0.03489343625820557`
- FRG1/FRG2: `4.341018473849845` / `2.790866023579622`
- FRG_inc_1to2: `5.536406751256198`
- FRG saturation ratio: `0.6429058158565936`
- LCE_C AUC: `21.492958403759957`
- DeltaRLI mean/AUC: `0.0020694146337457025` / `0.4127480772350266`
- ALI global/active medians: `0.3691618889570236` / `0.8117996752262115`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.5389064999999998`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.010361164808273315`
- DeltaG: `49.005126953125`
- DeltaL: `7.1023887395858765`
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
- DeltaJ_preClamp: `0.016368865966796875`
- DeltaJ_postClamp: `0.010361164808273315`
- DeltaK_raw: `0.00028351484797894955`
- DeltaK_reg: `0.0005172714591026306`
- DeltaG_preBlend: `49.005126953125`
- DeltaG_postBlend: `0.00244140625`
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


<!-- TIERC_SUITE_B_START -->
## Suite B (Gain-Stability Around Operating Point)

- frg_suite: `B`
- beta_triplet: `[1.0, 1.05, 1.1]`
- FRG1_B / FRG2_B / FRG_ratio_B: `4.341018473849845` / `2.790866023579622` / `0.6429058158565936`
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `1.0` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
