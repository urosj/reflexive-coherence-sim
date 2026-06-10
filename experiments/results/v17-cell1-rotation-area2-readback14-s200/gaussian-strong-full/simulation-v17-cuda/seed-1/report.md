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
- frg_envelope_clean: `False`
- frg_attribution: `non_attributable_rotation_envelope`
- rotation_envelope_issues: `['rot_outside_domain_l1_nonzero:baseline', 'rot_outside_domain_l1_nonzero:rb', 'rot_outside_domain_l1_nonzero:rb2']`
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
- strict_margins: `{'OCR_active': 0.021592444195436863, 'FRG1': 10.483697800977739, 'FRG2': 4.591420246023733, 'FRG_ratio': -0.1617739844125527, 'LCE_auc': 12.383328289013855, '|DeltaRLI_auc|': 0.047032834185921336}`
- OCR_active median: `0.07159244419543687`
- FRG1/FRG2: `10.48869780097774` / `4.596420246023733`
- FRG_inc_1to2: `10.287135337355558`
- FRG saturation ratio (ratio-of-medians): `0.4382260155874473`
- FRG saturation ratio (per-step ratio median): `0.43311523314497025`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.925381903642773` / `0.9433654986092543` / `0.9234042967323555`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `12.393328289013855`
- DeltaRLI mean/AUC: `0.00031691909815527707` / `0.05703283418592134`
- ALI global/active medians: `0.2920360267162323` / `0.8452460467815399`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.9702`
- validity_label / reason: `warning` / `clamp_dependent`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=1.0734711712440856`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=3.3923798300049235`
- core_mass_frac_tail_median (rb): `0.41693077806359286`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.0030166953802108765`
- DeltaG: `0.01788330078125`
- DeltaL: `0.014766097068786621`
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
- DeltaJ_preClamp: `0.0030168741941452026`
- DeltaJ_postClamp: `0.0030166953802108765`
- DeltaK_raw: `1.0602525435388088e-06`
- DeltaK_reg: `1.632794737815857e-05`
- DeltaG_preBlend: `0.01788330078125`
- DeltaG_postBlend: `0.00494384765625`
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
- rationale_labels: `{'implosion': False, 'forcing_like': False, 'CFL_risk': False, 'CFL_fail': False, 'clamp_dependent': True}`
- rationale_ordered: `['clamp_dependent']`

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
- FRG1_B / FRG2_B / FRG_ratio_B: `10.48869780097774` / `4.596420246023733` / `0.4382260155874473`
- FRG_ratio_B_stepwise_median: `0.43311523314497025`
- FRG_ratio_B_aggregation_gap: `-0.005110782442477035`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.925381903642773` / `0.9433654986092543` / `0.9234042967323555`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.33` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
