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
- Decision (legacy / loose): `Effective`
- Decision (strict Paper-15): `Effective`
- strict_failed_thresholds: `[]`
- strict_margins: `{'OCR_active': 0.07979612489780925, 'FRG1': 0.0963855688655165, 'FRG2': 0.08313623571821367, 'FRG_ratio': 0.26931736640204873, 'LCE_auc': 0.19916553179906915, '|DeltaRLI_auc|': 0.0017662908222173344}`
- OCR_active median: `0.12979612489780926`
- FRG1/FRG2: `0.1013855688655165` / `0.08813623571821368`
- FRG_inc_1to2: `0.10788265165985372`
- FRG saturation ratio (ratio-of-medians): `0.8693173664020487`
- FRG saturation ratio (per-step ratio median): `0.8808179294117112`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9806763285024107` / `0.9902912621359176`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `0.20916553179906916`
- DeltaRLI mean/AUC: `0.00010791312412818411` / `0.011766290822217335`
- ALI global/active medians: `0.46556031703948975` / `0.83895343542099`
- CAI bottleneck snapshot step: `120`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.0`
- validity_label / reason: `valid` / `pass`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=1.0657752644913558`, `A_tail/A_init=0.9999999999803078`, `p2r_tail/p2r_init=1.0554544708573614`
- core_mass_frac_tail_median (rb): `0.3876362462547424`

#### 3) Tier A: Counterfactual snapshot results
- step: `120`
- DeltaJ: `0.0006206855177879333`
- DeltaG: `1.301513671875`
- DeltaL: `0.0005945265293121338`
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
- DeltaJ_preClamp: `0.0006012478843331337`
- DeltaJ_postClamp: `0.0006206855177879333`
- DeltaK_raw: `8.929268915380817e-07`
- DeltaK_reg: `2.47173011302948e-06`
- DeltaG_preBlend: `1.301513671875`
- DeltaG_postBlend: `0.006561279296875`
- `figures/cai_waterfall_t120.png`

#### 9) ALI: Redundancy / alignment
- `figures/ali_over_time.png`
- `figures/ali_hist.png`

#### 10) Cross-version fingerprints (when running experiment matrix)
- matrix output is produced by `experiments/scripts/run_readback_matrix.py`.
- for single Tier B runs this section is informational only.

#### 11) Notes / anomalies (auto + manual)
- RB_dominated: `False`
- Saturation_clamp: `False`
- Redundant_channel: `False`
- Negative_control_fail: `None`
- Non_reproducible: `None`
- Closure_dependent: `None`
- rationale_labels: `{'implosion': False, 'forcing_like': False, 'CFL_risk': False, 'CFL_fail': False, 'clamp_dependent': False}`
- rationale_ordered: `[]`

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
- FRG1_B / FRG2_B / FRG_ratio_B: `0.1013855688655165` / `0.08813623571821368` / `0.8693173664020487`
- FRG_ratio_B_stepwise_median: `0.8808179294117112`
- FRG_ratio_B_aggregation_gap: `0.011500563009662512`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9806763285024107` / `0.9902912621359176`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `True`
- decision_gain_stability: `Pass`
- regime_B_base: `linear-ish`
- regime_B: `linear-ish`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `1.0` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
