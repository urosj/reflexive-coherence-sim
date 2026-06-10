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
- strict_margins: `{'OCR_active': 0.0852834969720143, 'FRG1': 0.26488251579732386, 'FRG2': 0.19014186487011095, 'FRG_ratio': 0.12306227134749026, 'LCE_auc': 0.8172794860187442, '|DeltaRLI_auc|': 0.30878268597900915}`
- OCR_active median: `0.1352834969720143`
- FRG1/FRG2: `0.26988251579732386` / `0.19514186487011095`
- FRG_inc_1to2: `0.6345105101823494`
- FRG saturation ratio (ratio-of-medians): `0.7230622713474902`
- FRG saturation ratio (per-step ratio median): `0.4760200027810675`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9711538461538415` / `0.961722488038273` / `0.9523809523809479`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `0.8272794860187442`
- DeltaRLI mean/AUC: `-0.002662225815987749` / `-0.31878268597900916`
- ALI global/active medians: `0.47668875753879547` / `0.8431275486946106`
- CAI bottleneck snapshot step: `120`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.18511111111111114`
- validity_label / reason: `valid` / `pass`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=0.9819560735467242`, `A_tail/A_init=0.9999999999803078`, `p2r_tail/p2r_init=0.965609450393524`
- core_mass_frac_tail_median (rb): `0.38787162781622264`

#### 3) Tier A: Counterfactual snapshot results
- step: `120`
- DeltaJ: `9.530829265713692e-05`
- DeltaG: `0.57623291015625`
- DeltaL: `0.0003240928053855896`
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
- DeltaJ_preClamp: `9.993882849812508e-05`
- DeltaJ_postClamp: `9.530829265713692e-05`
- DeltaK_raw: `2.1284108697727788e-08`
- DeltaK_reg: `1.3485550880432129e-06`
- DeltaG_preBlend: `0.57623291015625`
- DeltaG_postBlend: `0.00653839111328125`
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
- rationale_labels: `{'implosion': False, 'forcing_like': False, 'CFL_risk': True, 'CFL_fail': False, 'clamp_dependent': False}`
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
- FRG1_B / FRG2_B / FRG_ratio_B: `0.26988251579732386` / `0.19514186487011095` / `0.7230622713474902`
- FRG_ratio_B_stepwise_median: `0.4760200027810675`
- FRG_ratio_B_aggregation_gap: `-0.24704226856642275`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9711538461538415` / `0.961722488038273` / `0.9523809523809479`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `clamp-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `1.0` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
