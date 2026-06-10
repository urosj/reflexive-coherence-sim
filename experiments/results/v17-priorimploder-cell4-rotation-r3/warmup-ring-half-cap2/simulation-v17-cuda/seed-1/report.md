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
- Decision (legacy / loose): `Effective`
- Decision (strict Paper-15): `Not-effective`
- strict_failed_thresholds: `['OCR_active']`
- strict_margins: `{'OCR_active': -0.03837712064303019, 'FRG1': 21.021018748548446, 'FRG2': 13.720750787353733, 'FRG_ratio': 0.05279837098502804, 'LCE_auc': 734.4953976411842, '|DeltaRLI_auc|': 3.912734824553917}`
- OCR_active median: `0.01162287935696981`
- FRG1/FRG2: `21.026018748548445` / `13.725750787353734`
- FRG_inc_1to2: `26.999567066143815`
- FRG saturation ratio (ratio-of-medians): `0.652798370985028`
- FRG saturation ratio (per-step ratio median): `0.6410821788057841`
- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `0.5999025701807545` / `0.450481372192624` / `0.4556359194700368`
- FRG_noise (same-beta repeat): `None` (enabled: `False`)
- LCE_C AUC: `734.5053976411842`
- DeltaRLI mean/AUC: `-0.001962049668817189` / `-3.922734824553917`
- ALI global/active medians: `0.33738791942596436` / `0.8618951439857483`
- CAI bottleneck snapshot step: `2000`
- Negative-control pass: `None`
- readback_score (ranking heuristic): `0.4764043687499999`
- validity_label / reason: `phenotype_failure` / `implosion`
- non_implosion_pass: `False`
- morphology ratios (rb): `R_tail/R_init=0.7370423413104248`, `A_tail/A_init=0.9999999999800195`, `p2r_tail/p2r_init=4.7098898044147885`
- core_mass_frac_tail_median (rb): `0.8669811809471514`

#### 3) Tier A: Counterfactual snapshot results
- step: `2000`
- DeltaJ: `0.0051801204681396484`
- DeltaG: `3.2317466735839844`
- DeltaL: `8.436813354492188`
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
- DeltaJ_preClamp: `0.0027730464935302734`
- DeltaJ_postClamp: `0.0051801204681396484`
- DeltaK_raw: `8.865352720022202e-05`
- DeltaK_reg: `0.08813023567199707`
- DeltaG_preBlend: `3.2317466735839844`
- DeltaG_postBlend: `0.2513427734375`
- `figures/cai_waterfall_t2000.png`

#### 9) ALI: Redundancy / alignment
- `figures/ali_over_time.png`
- `figures/ali_hist.png`

#### 10) Cross-version fingerprints (when running experiment matrix)
- matrix output is produced by `experiments/scripts/run_readback_matrix.py`.
- for single Tier B runs this section is informational only.

#### 11) Notes / anomalies (auto + manual)
- RB_dominated: `True`
- Saturation_clamp: `False`
- Redundant_channel: `False`
- Negative_control_fail: `None`
- Non_reproducible: `None`
- Closure_dependent: `None`
- rationale_labels: `{'implosion': True, 'forcing_like': False, 'CFL_risk': False, 'CFL_fail': False, 'clamp_dependent': False}`
- rationale_ordered: `['implosion']`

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
- FRG1_B / FRG2_B / FRG_ratio_B: `21.026018748548445` / `13.725750787353734` / `0.652798370985028`
- FRG_ratio_B_stepwise_median: `0.6410821788057841`
- FRG_ratio_B_aggregation_gap: `-0.011716192179243912`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.5999025701807545` / `0.450481372192624` / `0.4556359194700368`
- FRG_noise: `None` (enabled: `False`)
- gain_stability_pass_B: `False`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ocr_mask_source / ocr_mask_q: `reference` / `5.0` (informational only)
- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `None` / `0.062` / `0.0`
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
<!-- TIERC_SUITE_B_END -->
