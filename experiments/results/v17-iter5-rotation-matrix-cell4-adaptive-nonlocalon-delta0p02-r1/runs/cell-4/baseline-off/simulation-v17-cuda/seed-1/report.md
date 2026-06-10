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
- Decision (legacy / loose): `Effective`
- Decision (strict Paper-15): `Effective`
- strict_failed_thresholds: `[]`
- strict_margins: `{'OCR_active': 0.02707684740270118, 'FRG1': 8.086212279556472, 'FRG2': 6.07548470931651, 'FRG_ratio': 0.15149242155948794, 'LCE_auc': 14.21094187427863, '|DeltaRLI_auc|': 0.6036743256997527}`
- OCR_active median: `0.07707684740270118`
- FRG1/FRG2: `8.091212279556473` / `6.08048470931651`
- FRG_inc_1to2: `11.733943825284872`
- FRG saturation ratio (ratio-of-medians): `0.7514924215594879`
- FRG saturation ratio (per-step ratio median): `0.6668180939482744`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9267970429556889` / `0.8863146167004218` / `0.9010877847309302`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `14.22094187427863`
- DeltaRLI mean/AUC: `0.003108412928464097` / `0.6136743256997527`
- ALI global/active medians: `0.3717040717601776` / `0.9007556438446045`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.9553499999999999`
- validity_label / reason: `valid` / `pass`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=0.9844585857801709`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=2.6672295696439465`
- core_mass_frac_tail_median (rb): `0.41912745984113675`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.0020006000995635986`
- DeltaG: `0.0428466796875`
- DeltaL: `0.02227330207824707`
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
- DeltaJ_preClamp: `0.0020006000995635986`
- DeltaJ_postClamp: `0.0020006000995635986`
- DeltaK_raw: `2.8627924621105194e-05`
- DeltaK_reg: `3.0338764190673828e-05`
- DeltaG_preBlend: `0.0428466796875`
- DeltaG_postBlend: `0.002532958984375`
- `figures/cai_waterfall_t200.png`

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
- beta_triplet: `[1.0, 1.02, 1.04]`
- FRG1_B / FRG2_B / FRG_ratio_B: `8.091212279556473` / `6.08048470931651` / `0.7514924215594879`
- FRG_ratio_B_stepwise_median: `0.6668180939482744`
- FRG_ratio_B_aggregation_gap: `-0.08467432761121352`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9267970429556889` / `0.8863146167004218` / `0.9010877847309302`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.38` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
