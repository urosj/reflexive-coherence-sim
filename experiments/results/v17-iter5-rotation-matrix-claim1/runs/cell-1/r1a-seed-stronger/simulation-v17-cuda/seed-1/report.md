# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `128,128,0.1`
- steps: `120`
- snapshot_interval: `20`

#### 1) Parameter summary
- frg_suite: `A`
- beta_rb baseline/test/frg2: `1.0 / 1.1 / 1.2`
- delta_beta1/delta_beta2: `0.10000000000000009` / `0.19999999999999996`
- baseline/ semantics: `reference branch (`baseline/`)`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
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
- strict_margins: `{'OCR_active': -0.017092002886089433, 'FRG1': 1.4360341304871511, 'FRG2': 0.8107832929036886, 'FRG_ratio': -0.033890373833587395, 'LCE_auc': 9.273186091555166, '|DeltaRLI_auc|': 0.4087008562530446}`
- OCR_active median: `0.03290799711391057`
- FRG1/FRG2: `1.441034130487151` / `0.8157832929036886`
- FRG_inc_1to2: `0.7031684823762941`
- FRG saturation ratio (ratio-of-medians): `0.5661096261664126`
- FRG saturation ratio (per-step ratio median): `0.5692504080952894`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9248826291079769` / `0.9158878504672855` / `0.961722488038273`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `9.283186091555166`
- DeltaRLI mean/AUC: `-0.003427472550597041` / `-0.4187008562530446`
- ALI global/active medians: `0.3956942558288574` / `0.8041031062602997`
- CAI bottleneck snapshot step: `120`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.853125`
- validity_label / reason: `warning` / `clamp_dependent`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=1.3496579425718669`, `A_tail/A_init=0.9999999999803078`, `p2r_tail/p2r_init=1.119184543189078`
- core_mass_frac_tail_median (rb): `0.4112064941592378`

#### 3) Tier A: Counterfactual snapshot results
- step: `120`
- DeltaJ: `0.01777896285057068`
- DeltaG: `577.8531341552734`
- DeltaL: `0.06963235139846802`
- `figures/tierA_deltaJ_heatmap_t120.png`
- `figures/tierA_deltaG_heatmap_t120.png`
- `figures/tierA_delta_distributions_t120.png`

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
- DeltaJ_preClamp: `0.01777896285057068`
- DeltaJ_postClamp: `0.01777896285057068`
- DeltaK_raw: `0.00014062074478715658`
- DeltaK_reg: `0.0002145618200302124`
- DeltaG_preBlend: `577.8531341552734`
- DeltaG_postBlend: `0.026580810546875`
- `figures/cai_waterfall_t120.png`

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
- rationale_labels: `{'implosion': False, 'forcing_like': False, 'CFL_risk': False, 'CFL_fail': False, 'clamp_dependent': True}`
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
- beta_triplet: `[1.0, 1.1, 1.2]`
- FRG1_B / FRG2_B / FRG_ratio_B: `1.441034130487151` / `0.8157832929036886` / `0.5661096261664126`
- FRG_ratio_B_stepwise_median: `0.5692504080952894`
- FRG_ratio_B_aggregation_gap: `0.00314078192887679`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9248826291079769` / `0.9158878504672855` / `0.961722488038273`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `clamp-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `1.0` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
