# Tier B Lagged + Core Metrics Report

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `64,64,0.1`
- steps: `12`
- snapshot_interval: `6`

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
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['|DeltaRLI_auc|']`
- strict_margins: `{'OCR_active': 0.3652892014307581, 'FRG1': 0.7555798693619586, 'FRG2': 0.6000908897742349, 'FRG_ratio': 0.19556521826043438, 'LCE_auc': 0.10150639961623707, '|DeltaRLI_auc|': -0.009784173244932219}`
- OCR_active median: `0.4152892014307581`
- FRG1/FRG2: `0.7605798693619586` / `0.6050908897742349`
- FRG_inc_1to2: `0.9396286482750862`
- FRG saturation ratio (ratio-of-medians): `0.7955652182604344`
- FRG saturation ratio (per-step ratio median): `0.6981109452347896`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8477987421383495` / `0.7285714285714162` / `0.7979135618479742`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `0.11150639961623707`
- DeltaRLI mean/AUC: `-3.402846874216159e-06` / `-0.00021582675506778143`
- ALI global/active medians: `0.7782080471515656` / `0.7757867574691772`
- CAI bottleneck snapshot step: `12`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.4166666666666667`
- validity_label / reason: `invalid_for_rc_claims` / `forcing_like`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=1.222417625859942`, `A_tail/A_init=0.9999999999803078`, `p2r_tail/p2r_init=1.0017822253351358`
- core_mass_frac_tail_median (rb): `0.1821974702798449`

#### 3) Tier A: Counterfactual snapshot results
- step: `12`
- DeltaJ: `0.0948486328125`
- DeltaG: `0.0007650852203369141`
- DeltaL: `7.0434722900390625`
- `figures/tierA_deltaJ_heatmap_t12.png`
- `figures/tierA_deltaG_heatmap_t12.png`
- `figures/tierA_delta_distributions_t12.png`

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
- DeltaJ_preClamp: `0.019365310668945312`
- DeltaJ_postClamp: `0.0948486328125`
- DeltaK_raw: `0.010792329907417297`
- DeltaK_reg: `0.03860735893249512`
- DeltaG_preBlend: `0.0007650852203369141`
- DeltaG_postBlend: `0.0006356239318847656`
- `figures/cai_waterfall_t12.png`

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
- rationale_labels: `{'implosion': False, 'forcing_like': True, 'CFL_risk': True, 'CFL_fail': False, 'clamp_dependent': False}`
- rationale_ordered: `['forcing_like']`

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
- FRG1_B / FRG2_B / FRG_ratio_B: `0.7605798693619586` / `0.6050908897742349` / `0.7955652182604344`
- FRG_ratio_B_stepwise_median: `0.6981109452347896`
- FRG_ratio_B_aggregation_gap: `-0.0974542730256448`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8477987421383495` / `0.7285714285714162` / `0.7979135618479742`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.0` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
