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
- strict_margins: `{'OCR_active': -0.04596264576559964, 'FRG1': 40.95760119843985, 'FRG2': 21.40290623908818, 'FRG_ratio': -0.07737922854608614, 'LCE_auc': 1321.4533140926567, '|DeltaRLI_auc|': 35.7850474400669}`
- OCR_active median: `0.004037354234400362`
- FRG1/FRG2: `40.962601198439856` / `21.407906239088177`
- FRG_inc_1to2: `37.10659623337371`
- FRG saturation ratio (ratio-of-medians): `0.5226207714539138`
- FRG saturation ratio (per-step ratio median): `0.5123018134356906`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.7143604499084487` / `0.7041081643265729` / `0.7931600547195621`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `1321.4633140926567`
- DeltaRLI mean/AUC: `-0.017907929662468583` / `-35.795047440066895`
- ALI global/active medians: `0.3921816945075989` / `0.714597225189209`
- CAI bottleneck snapshot step: `2000`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.22276900800000002`
- validity_label / reason: `warning` / `clamp_dependent`
- non_implosion_pass: `False`
- morphology ratios (rb): `R_tail/R_init=1.077493354161682`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=2.970164378730882`
- core_mass_frac_tail_median (rb): `0.7653508805459228`

#### 3) Tier A: Counterfactual snapshot results
- step: `2000`
- DeltaJ: `0.02469789981842041`
- DeltaG: `1.4908599853515625`
- DeltaL: `65.03453063964844`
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
- DeltaJ_preClamp: `0.013873457908630371`
- DeltaJ_postClamp: `0.02469789981842041`
- DeltaK_raw: `0.00016136234626173973`
- DeltaK_reg: `0.06299459934234619`
- DeltaG_preBlend: `1.4908599853515625`
- DeltaG_postBlend: `0.2913970947265625`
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
- FRG1_B / FRG2_B / FRG_ratio_B: `40.962601198439856` / `21.407906239088177` / `0.5226207714539138`
- FRG_ratio_B_stepwise_median: `0.5123018134356906`
- FRG_ratio_B_aggregation_gap: `-0.010318958018223245`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.7143604499084487` / `0.7041081643265729` / `0.7931600547195621`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.468` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
