# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`
- snapshot_interval: `20`

#### 1) Parameter summary
- frg_suite: `A`
- beta_rb baseline/test/frg2: `1.0 / 1.02 / 1.04`
- delta_beta1/delta_beta2: `0.020000000000000018` / `0.040000000000000036`
- baseline/ semantics: `reference branch (`baseline/`)`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- rotation_envelope_warnings: `[]`
- Gate scope: Suite A strict gates (OCR/FRG1/FRG2/FRG_ratio/LCE/|DeltaRLI|).
- active_q_pct: `5.0`
- rli_origin_q_pct: `5.0`
- field_interval: `1`
- field_downsample: `2`
- run_noise_floor: `False`

#### 2) Executive summary (1 screen)
- Decision (legacy / loose): `Weak-effective`
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['FRG_ratio']`
- strict_margins: `{'OCR_active': 0.09443888819206263, 'FRG1': 1.7467295222245496, 'FRG2': 0.8037204939846323, 'FRG_ratio': -0.1383302708986925, 'LCE_auc': 0.37327448771078886, '|DeltaRLI_auc|': 0.15111014986978327}`
- OCR_active median: `0.14443888819206263`
- FRG1/FRG2: `1.7517295222245495` / `0.8087204939846323`
- FRG_inc_1to2: `1.0049035676097486`
- FRG saturation ratio (ratio-of-medians): `0.4616697291013075`
- FRG saturation ratio (per-step ratio median): `0.49109193864495426`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.976477683956574` / `0.9794623980670489` / `0.9812575574365172`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `0.38327448771078887`
- DeltaRLI mean/AUC: `-0.0008059739303873442` / `-0.16111014986978328`
- ALI global/active medians: `0.37698543071746826` / `0.8958942294120789`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.0`
- validity_label / reason: `warning` / `clamp_dependent`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=1.0371294134722753`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=1.0213319307931406`
- core_mass_frac_tail_median (rb): `0.3969302489080767`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `1.5135155990719795e-06`
- DeltaG: `0.1593017578125`
- DeltaL: `3.3192336559295654e-06`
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
- DeltaJ_preClamp: `1.5136320143938065e-06`
- DeltaJ_postClamp: `1.5135155990719795e-06`
- DeltaK_raw: `3.410605131648481e-13`
- DeltaK_reg: `2.9243528842926025e-07`
- DeltaG_preBlend: `0.1593017578125`
- DeltaG_postBlend: `7.62939453125e-05`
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
- rationale_labels: `{'implosion': False, 'forcing_like': False, 'CFL_risk': True, 'CFL_fail': False, 'clamp_dependent': True}`
- rationale_ordered: `['clamp_dependent']`

## Thresholds
- thresholds_source: `DEFAULT_THRESHOLDS`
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
- beta_triplet: `[1.0, 1.02, 1.04]`
- FRG1_B / FRG2_B / FRG_ratio_B: `1.7517295222245495` / `0.8087204939846323` / `0.4616697291013075`
- FRG_ratio_B_stepwise_median: `0.49109193864495426`
- FRG_ratio_B_aggregation_gap: `0.02942220954364677`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.976477683956574` / `0.9794623980670489` / `0.9812575574365172`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.505` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
