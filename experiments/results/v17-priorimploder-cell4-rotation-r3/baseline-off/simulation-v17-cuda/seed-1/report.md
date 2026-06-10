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
- strict_margins: `{'OCR_active': -0.041727473347100114, 'FRG1': 24.10761947505991, 'FRG2': 12.502990525534477, 'FRG_ratio': -0.08126786728952495, 'LCE_auc': 968.5189002944705, '|DeltaRLI_auc|': 4.148583565656736}`
- OCR_active median: `0.00827252665289989`
- FRG1/FRG2: `24.11261947505991` / `12.507990525534478`
- FRG_inc_1to2: `23.878558586383015`
- FRG saturation ratio (ratio-of-medians): `0.518732132710475`
- FRG saturation ratio (per-step ratio median): `0.5229849161001128`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.4932786511733879` / `0.4569301058058353` / `0.47429987243497385`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `968.5289002944705`
- DeltaRLI mean/AUC: `0.002077837375193007` / `4.158583565656736`
- ALI global/active medians: `0.2853059619665146` / `0.8404167592525482`
- CAI bottleneck snapshot step: `2000`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.36485203275000005`
- validity_label / reason: `warning` / `clamp_dependent`
- non_implosion_pass: `False`
- morphology ratios (rb): `R_tail/R_init=0.7266915266688629`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=4.022143755947758`
- core_mass_frac_tail_median (rb): `0.9173534032114445`

#### 3) Tier A: Counterfactual snapshot results
- step: `2000`
- DeltaJ: `0.027397632598876953`
- DeltaG: `2.8104724884033203`
- DeltaL: `13.234100341796875`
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
- DeltaJ_preClamp: `0.026722431182861328`
- DeltaJ_postClamp: `0.027397632598876953`
- DeltaK_raw: `0.0003016432747244835`
- DeltaK_reg: `0.20063525438308716`
- DeltaG_preBlend: `2.8104724884033203`
- DeltaG_postBlend: `0.0499267578125`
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
- beta_triplet: `[1.0, 1.02, 1.04]`
- FRG1_B / FRG2_B / FRG_ratio_B: `24.11261947505991` / `12.507990525534478` / `0.518732132710475`
- FRG_ratio_B_stepwise_median: `0.5229849161001128`
- FRG_ratio_B_aggregation_gap: `0.004252783389637749`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.4932786511733879` / `0.4569301058058353` / `0.47429987243497385`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.102` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
