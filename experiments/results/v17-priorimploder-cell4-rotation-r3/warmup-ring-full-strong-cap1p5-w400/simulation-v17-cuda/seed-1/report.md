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
- strict_margins: `{'OCR_active': -0.042387623121412636, 'FRG1': 22.559973918123514, 'FRG2': 11.934353234931077, 'FRG_ratio': -0.07089000509142096, 'LCE_auc': 715.6894964840071, '|DeltaRLI_auc|': 4.593496450514556}`
- OCR_active median: `0.007612376878587364`
- FRG1/FRG2: `22.564973918123513` / `11.939353234931078`
- FRG_inc_1to2: `24.371910257955456`
- FRG saturation ratio (ratio-of-medians): `0.529109994908579`
- FRG saturation ratio (per-step ratio median): `0.543048644836868`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.5645738839818571` / `0.48431663096820776` / `0.48886877288176445`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `715.6994964840071`
- DeltaRLI mean/AUC: `-0.002298582164296778` / `-4.603496450514556`
- ALI global/active medians: `0.30887937545776367` / `0.8318282663822174`
- CAI bottleneck snapshot step: `2000`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.38498338125000003`
- validity_label / reason: `warning` / `clamp_dependent`
- non_implosion_pass: `False`
- morphology ratios (rb): `R_tail/R_init=0.7630789050942416`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=4.478601719808918`
- core_mass_frac_tail_median (rb): `0.9119487489082991`

#### 3) Tier A: Counterfactual snapshot results
- step: `2000`
- DeltaJ: `0.008810043334960938`
- DeltaG: `0.0521392822265625`
- DeltaL: `15.428665161132812`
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
- DeltaJ_preClamp: `0.0029717683792114258`
- DeltaJ_postClamp: `0.008810043334960938`
- DeltaK_raw: `1.333281397819519e-05`
- DeltaK_reg: `0.0553852915763855`
- DeltaG_preBlend: `0.0521392822265625`
- DeltaG_postBlend: `0.19712066650390625`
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
- FRG1_B / FRG2_B / FRG_ratio_B: `22.564973918123513` / `11.939353234931078` / `0.529109994908579`
- FRG_ratio_B_stepwise_median: `0.543048644836868`
- FRG_ratio_B_aggregation_gap: `0.013938649928288971`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.5645738839818571` / `0.48431663096820776` / `0.48886877288176445`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.0765` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
