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
- strict_margins: `{'OCR_active': 0.07962486535660444, 'FRG1': 0.09264287382714124, 'FRG2': 0.11091830234260604, 'FRG_ratio': 0.5871660244927951, 'LCE_auc': 0.2469240759159358, '|DeltaRLI_auc|': 0.007345761745722887}`
- OCR_active median: `0.12962486535660445`
- FRG1/FRG2: `0.09764287382714125` / `0.11591830234260604`
- FRG_inc_1to2: `0.1865386746466991`
- FRG saturation ratio (ratio-of-medians): `1.187166024492795`
- FRG saturation ratio (per-step ratio median): `1.129812887456526`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9806763285024107` / `0.9806763285024107`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `0.2569240759159358`
- DeltaRLI mean/AUC: `0.00015013341404325893` / `0.017345761745722887`
- ALI global/active medians: `0.44893310964107513` / `0.8415353298187256`
- CAI bottleneck snapshot step: `120`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.0`
- validity_label / reason: `valid` / `pass`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=1.0618311206372986`, `A_tail/A_init=0.9999999999803078`, `p2r_tail/p2r_init=1.0605722730257863`
- core_mass_frac_tail_median (rb): `0.38815100420900017`

#### 3) Tier A: Counterfactual snapshot results
- step: `120`
- DeltaJ: `0.00040769949555397034`
- DeltaG: `0.654144287109375`
- DeltaL: `0.000580519437789917`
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
- DeltaJ_preClamp: `0.00038017332553863525`
- DeltaJ_postClamp: `0.00040769949555397034`
- DeltaK_raw: `1.189002432511188e-06`
- DeltaK_reg: `7.562339305877686e-07`
- DeltaG_preBlend: `0.654144287109375`
- DeltaG_postBlend: `0.01497650146484375`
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
- FRG1_B / FRG2_B / FRG_ratio_B: `0.09764287382714125` / `0.11591830234260604` / `1.187166024492795`
- FRG_ratio_B_stepwise_median: `1.129812887456526`
- FRG_ratio_B_aggregation_gap: `-0.057353137036268986`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9806763285024107` / `0.9806763285024107`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `True`
- decision_gain_stability: `Pass`
- regime_B_base: `linear-ish`
- regime_B: `linear-ish`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `1.0` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
