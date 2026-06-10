# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `2000`
- snapshot_interval: `50`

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
- strict_failed_thresholds: `['OCR_active', 'FRG_ratio']`
- strict_margins: `{'OCR_active': -0.0461515935460896, 'FRG1': 36.65570757891106, 'FRG2': 18.889397197410805, 'FRG_ratio': -0.08461449750415562, 'LCE_auc': 1191.5004762234307, '|DeltaRLI_auc|': 25.53069254758447}`
- OCR_active median: `0.0038484064539104036`
- FRG1/FRG2: `36.660707578911065` / `18.894397197410804`
- FRG_inc_1to2: `38.32269034719602`
- FRG saturation ratio (ratio-of-medians): `0.5153855024958444`
- FRG saturation ratio (per-step ratio median): `0.513706595460925`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.765387237409103` / `0.768006474237928` / `0.758047210300429`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `1191.5104762234307`
- DeltaRLI mean/AUC: `0.012774337906355073` / `25.54069254758447`
- ALI global/active medians: `0.393634557723999` / `0.7261078059673309`
- CAI bottleneck snapshot step: `2000`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.1877465655`
- validity_label / reason: `warning` / `clamp_dependent`
- non_implosion_pass: `False`
- morphology ratios (rb): `R_tail/R_init=1.1772754644427288`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=5.295981193810003`
- core_mass_frac_tail_median (rb): `0.7483359687887601`

#### 3) Tier A: Counterfactual snapshot results
- step: `2000`
- DeltaJ: `0.036297619342803955`
- DeltaG: `0.9160919189453125`
- DeltaL: `27.200897216796875`
- `figures/tierA_deltaJ_heatmap_t2000.png`
- `figures/tierA_deltaG_heatmap_t2000.png`
- `figures/tierA_delta_distributions_t2000.png`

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
- DeltaJ_preClamp: `0.04480338096618652`
- DeltaJ_postClamp: `0.036297619342803955`
- DeltaK_raw: `0.00014372356235980988`
- DeltaK_reg: `2.3245811462402344e-06`
- DeltaG_preBlend: `0.9160919189453125`
- DeltaG_postBlend: `0.2769775390625`
- `figures/cai_waterfall_t2000.png`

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
- rationale_labels: `{'implosion': True, 'forcing_like': False, 'CFL_risk': False, 'CFL_fail': False, 'clamp_dependent': True}`
- rationale_ordered: `['clamp_dependent', 'implosion']`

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
- FRG1_B / FRG2_B / FRG_ratio_B: `36.660707578911065` / `18.894397197410804` / `0.5153855024958444`
- FRG_ratio_B_stepwise_median: `0.513706595460925`
- FRG_ratio_B_aggregation_gap: `-0.0016789070349193524`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.765387237409103` / `0.768006474237928` / `0.758047210300429`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.576` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
