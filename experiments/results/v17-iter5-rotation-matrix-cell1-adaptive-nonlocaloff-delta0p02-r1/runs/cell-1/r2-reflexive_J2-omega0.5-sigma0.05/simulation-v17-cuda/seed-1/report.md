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
- strict_failed_thresholds: `['OCR_active', 'FRG_ratio']`
- strict_margins: `{'OCR_active': -0.04519110627058098, 'FRG1': 2.9222862196555885, 'FRG2': 1.0461378298284565, 'FRG_ratio': -0.24091730327901806, 'LCE_auc': 0.5717622652040093, '|DeltaRLI_auc|': 0.2876224412563444}`
- OCR_active median: `0.004808893729419019`
- FRG1/FRG2: `2.9272862196555884` / `1.0511378298284564`
- FRG_inc_1to2: `3.599906088367229`
- FRG saturation ratio (ratio-of-medians): `0.3590826967209819`
- FRG saturation ratio (per-step ratio median): `0.385573348031284`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9616881173301404` / `0.9729078868151713` / `0.9511759452217919`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `0.5817622652040093`
- DeltaRLI mean/AUC: `0.0015011712668292771` / `0.2976224412563444`
- ALI global/active medians: `0.3547971695661545` / `0.887875497341156`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.0025352600000000006`
- validity_label / reason: `warning` / `clamp_dependent`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=1.0617116356547678`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=1.1507193624383352`
- core_mass_frac_tail_median (rb): `0.4051238077235807`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `2.7733040042221546e-06`
- DeltaG: `0.038330078125`
- DeltaL: `2.117827534675598e-06`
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
- DeltaJ_preClamp: `2.7733040042221546e-06`
- DeltaJ_postClamp: `2.7733040042221546e-06`
- DeltaK_raw: `2.2737367544323206e-13`
- DeltaK_reg: `2.421438694000244e-08`
- DeltaG_preBlend: `0.038330078125`
- DeltaG_postBlend: `9.918212890625e-05`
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
- FRG1_B / FRG2_B / FRG_ratio_B: `2.9272862196555884` / `1.0511378298284564` / `0.3590826967209819`
- FRG_ratio_B_stepwise_median: `0.385573348031284`
- FRG_ratio_B_aggregation_gap: `0.026490651310302094`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9616881173301404` / `0.9729078868151713` / `0.9511759452217919`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.5` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
