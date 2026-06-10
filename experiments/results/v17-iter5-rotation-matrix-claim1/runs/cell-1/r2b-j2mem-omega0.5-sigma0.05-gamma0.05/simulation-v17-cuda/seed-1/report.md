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
- strict_failed_thresholds: `['FRG_ratio']`
- strict_margins: `{'OCR_active': 0.05378793438553833, 'FRG1': 0.22212334311661786, 'FRG2': 0.11624633263523135, 'FRG_ratio': -0.06616525201267909, 'LCE_auc': 0.3027467170902712, '|DeltaRLI_auc|': 0.12562061125685284}`
- OCR_active median: `0.10378793438553834`
- FRG1/FRG2: `0.22712334311661786` / `0.12124633263523135`
- FRG_inc_1to2: `0.1337348365180193`
- FRG saturation ratio (ratio-of-medians): `0.5338347479873209`
- FRG saturation ratio (per-step ratio median): `0.5270583382188545`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9902912621359176` / `0.9902912621359176`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `0.3127467170902712`
- DeltaRLI mean/AUC: `0.0011352284135486375` / `0.13562061125685285`
- ALI global/active medians: `0.4519438296556473` / `0.8690381944179535`
- CAI bottleneck snapshot step: `120`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.0`
- validity_label / reason: `warning` / `clamp_dependent`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=1.0205284696821444`, `A_tail/A_init=0.9999999999803078`, `p2r_tail/p2r_init=1.057633115031875`
- core_mass_frac_tail_median (rb): `0.3961741892040288`

#### 3) Tier A: Counterfactual snapshot results
- step: `120`
- DeltaJ: `5.8996956795454025e-06`
- DeltaG: `0.28765869140625`
- DeltaL: `1.2606382369995117e-05`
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
- DeltaJ_preClamp: `2.9853545129299164e-06`
- DeltaJ_postClamp: `5.8996956795454025e-06`
- DeltaK_raw: `2.6693669497035444e-10`
- DeltaK_reg: `4.2654573917388916e-07`
- DeltaG_preBlend: `0.28765869140625`
- DeltaG_postBlend: `0.02359771728515625`
- `figures/cai_waterfall_t120.png`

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
- FRG1_B / FRG2_B / FRG_ratio_B: `0.22712334311661786` / `0.12124633263523135` / `0.5338347479873209`
- FRG_ratio_B_stepwise_median: `0.5270583382188545`
- FRG_ratio_B_aggregation_gap: `-0.006776409768466385`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9902912621359176` / `0.9902912621359176`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `clamp-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `1.0` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
