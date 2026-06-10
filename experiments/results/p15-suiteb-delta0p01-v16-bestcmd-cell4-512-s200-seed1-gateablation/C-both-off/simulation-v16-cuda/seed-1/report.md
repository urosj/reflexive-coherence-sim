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
- strict_failed_thresholds: `['FRG_ratio']`
- strict_margins: `{'OCR_active': 0.008766915328009689, 'FRG1': 29.820803924985807, 'FRG2': 13.31920540911999, 'FRG_ratio': -0.15326584179823122, 'LCE_auc': 44.55425046349977, '|DeltaRLI_auc|': 2.0465103795569735}`
- OCR_active median: `0.05876691532800969`
- FRG1/FRG2: `29.825803924985806` / `13.32420540911999`
- FRG_inc_1to2: `28.719983559254654`
- FRG saturation ratio (ratio-of-medians): `0.44673415820176876`
- FRG saturation ratio (per-step ratio median): `0.4917215891561054`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8798231377670808` / `0.8787444846319097` / `0.9016393842854762`
- FRG_noise (same-beta repeat): `0.0` (enabled: `True`)
- LCE_C AUC: `44.56425046349977`
- DeltaRLI mean/AUC: `0.010344010507227502` / `2.0565103795569732`
- ALI global/active medians: `0.37014228105545044` / `0.815637618303299`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.38290725`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.0034503936767578125`
- DeltaG: `0.14459228515625`
- DeltaL: `9.757867336273193`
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
- DeltaJ_preClamp: `0.00162506103515625`
- DeltaJ_postClamp: `0.0034503936767578125`
- DeltaK_raw: `9.543565101921558e-05`
- DeltaK_reg: `0.00040443800389766693`
- DeltaG_preBlend: `0.14459228515625`
- DeltaG_postBlend: `0.0033111572265625`
- `figures/cai_waterfall_t200.png`

#### 9) ALI: Redundancy / alignment
- `figures/ali_over_time.png`
- `figures/ali_hist.png`

#### 10) Cross-version fingerprints (when running experiment matrix)
- matrix output is produced by `experiments/scripts/run_readback_matrix.py`.
- for single Tier B runs this section is informational only.

#### 11) Notes / anomalies (auto + manual)
- RB_dominated: `False`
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
- FRG1_B / FRG2_B / FRG_ratio_B: `29.825803924985806` / `13.32420540911999` / `0.44673415820176876`
- FRG_ratio_B_stepwise_median: `0.4917215891561054`
- FRG_ratio_B_aggregation_gap: `0.04498743095433666`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8798231377670808` / `0.8787444846319097` / `0.9016393842854762`
- FRG_noise: `0.0` (enabled: `True`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.74` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
