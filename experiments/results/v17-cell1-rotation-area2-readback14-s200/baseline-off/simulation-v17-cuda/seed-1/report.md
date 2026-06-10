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
- strict_margins: `{'OCR_active': 0.026403745226063008, 'FRG1': 7.2145920119482785, 'FRG2': 6.258911847267249, 'FRG_ratio': 0.26762684607381326, 'LCE_auc': 10.83487771157308, '|DeltaRLI_auc|': 0.3847051118068013}`
- OCR_active median: `0.07640374522606301`
- FRG1/FRG2: `7.219592011948278` / `6.263911847267249`
- FRG_inc_1to2: `13.315137965676888`
- FRG saturation ratio (ratio-of-medians): `0.8676268460738132`
- FRG saturation ratio (per-step ratio median): `0.7117981029338276`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9353318428583633` / `0.91777619320874` / `0.9124598774438282`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `10.84487771157308`
- DeltaRLI mean/AUC: `0.0020001715912815023` / `0.3947051118068013`
- ALI global/active medians: `0.3589668571949005` / `0.8458960652351379`
- CAI bottleneck snapshot step: `200`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.9702`
- validity_label / reason: `valid` / `pass`
- non_implosion_pass: `True`
- morphology ratios (rb): `R_tail/R_init=1.0789568756247565`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=3.6623168947166844`
- core_mass_frac_tail_median (rb): `0.41521248481322504`

#### 3) Tier A: Counterfactual snapshot results
- step: `200`
- DeltaJ: `0.0017804354429244995`
- DeltaG: `0.01678466796875`
- DeltaL: `0.01640087366104126`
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
- DeltaJ_preClamp: `0.0017804354429244995`
- DeltaJ_postClamp: `0.0017804354429244995`
- DeltaK_raw: `2.4583423510193825e-05`
- DeltaK_reg: `1.1136755347251892e-05`
- DeltaG_preBlend: `0.01678466796875`
- DeltaG_postBlend: `0.0003814697265625`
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
- FRG1_B / FRG2_B / FRG_ratio_B: `7.219592011948278` / `6.263911847267249` / `0.8676268460738132`
- FRG_ratio_B_stepwise_median: `0.7117981029338276`
- FRG_ratio_B_aggregation_gap: `-0.15582874313998563`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9353318428583633` / `0.91777619320874` / `0.9124598774438282`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `True`
- decision_gain_stability: `Pass`
- regime_B_base: `linear-ish`
- regime_B: `linear-ish`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.345` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
