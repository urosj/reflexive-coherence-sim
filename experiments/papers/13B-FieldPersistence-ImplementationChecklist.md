# **Paper 13B — Field Persistence Implementation Plan & Checklist**

Companion to:
- `experiments/papers/13-ActivitySlider-PersistenceSearch.md`
- `experiments/papers/13A-Activity-FieldPersistence.md`
- `experiments/papers/13D-FieldPersistence-AgenticGuide.md`
- `experiments/papers/13E-FieldPersistence-AgenticParameterSearchSpaceGuide.md`

Path policy:
- Canonical paths only (`simulations/active/...`, `experiments/scripts/...`).
- Preserve Paper-13 identity persistence flow while adding a second field-persistence axis.

---

## **0) Baseline and Compatibility**

- [x] Keep Paper-13 identity persistence scorer (`S_id`) unchanged as a standalone section.
- [x] Keep artifact workflow via `experiments/scripts/run_active.py`.
- [x] Keep `experiments/scripts/score_persistence.py` backward-compatible (`--snapshot-dir`) and artifact-friendly (`--artifact-dir` / telemetry).
- [x] Add explicit docs statement in score outputs that identity and field persistence are separate axes.

**Acceptance**
- Existing Paper-13 workflows run unchanged.
- New field persistence can be added without breaking old runs.

---

## **1) Field Telemetry Contract (New)**

- [x] Define `FieldPersistenceSample` contract in a new module:
  - `experiments/scripts/field_persistence_schema.py`
- [x] Required per-step scalar fields:
  - `Rg_C`, `Aq_C`, `p2r_C`, `Hn_C`
  - `ring_C`, optional `cortexJ`
  - `A_M`, `R_M`, `mask_churn` (when adaptive domain active)
- [x] Required metadata:
  - run envelope (seed/grid/steps/sim script/version),
  - thresholds (`tau`, `q`, boundary radius, tail fraction),
  - data source (`C` direct vs `J` proxy),
  - mask provenance fields (`fp_mask_available`, `fp_mask_is_synthetic`, `fp_mask_evidence_source`),
  - Rg scale fields (`rg_coordinate_space`, `rg_grid_shape`, `rg_base_grid_shape`, `rg_field_downsample`).
- [x] Add validator:
  - `experiments/scripts/validate_field_persistence_schema.py`.

**Acceptance**
- Schema-valid packets can be scored and compared across runs/versions.

---

## **2) Field Extraction Pipeline**

- [x] Add extractor script:
  - `experiments/scripts/extract_field_persistence.py`
- [x] Input support:
  - `fields.npz` (preferred),
  - fallback to telemetry-only + available field proxies.
- [x] Compute per-step metrics:
  - extent (`Rg`, `Aq`, perimeter proxy),
  - collapse (`p2r`, `Hn`, optional Gini),
  - cortex (`ring`, optional `cortexJ`),
  - domain (`A_M`, `R_M`, `mask_churn`) when mask available.
- [x] Output:
  - `field_series.npz` (time-series arrays),
  - `field_scores.json` (summaries + classifier inputs),
  - `field_report.md` (deterministic report).

**Acceptance**
- One command computes field persistence from one run directory.

---

## **3) Data Availability Upgrades (Simulator/Hook)**

- [x] Add low-overhead `C_field` persistence to field dump cadence (downsampled).
- [x] Add domain mask `M_field` dump when `domain-mode=adaptive`.
- [x] Keep dumps sparse and configurable:
  - cadence: `RC_READBACK_FIELD_INTERVAL`,
  - downsample: `RC_READBACK_FIELD_DOWNSAMPLE`.
- [x] Add step-level scalar emission at source if possible:
  - `C_mass`, `Rg_C`, `Aq_C`, `p2r_C`, `Hn_C`,
  - `A_M`, `R_M`, `mask_churn`.

**Acceptance**
- Field persistence no longer depends on weak `J` proxy for primary analyses.

---

## **4) Failure-Mode Classifier (Mode 1/2/3)**

- [x] Implement classifier utility:
  - `experiments/scripts/classify_field_failure_mode.py`
- [x] Tail-window trend features:
  - slopes of `R_M`, `R_g`, `p2r`, `Hn`,
  - `corr(R_M, R_g)`,
  - mask churn diagnostics.
- [x] Full-run companion evidence:
  - `mask_churn_fullrun_mean`, `mask_churn_max`,
  - `corr_RM_Rg_full`,
  - full-run slope/delta companions for `R_M`, `R_g`, `p2r`, `Hn`.
- [x] Added domain-coupling witnesses for Mode-1 disambiguation:
  - `corr_RM_lag1_Rg_full`, `corr_RM_lag2_Rg_full`, `corr_RM_lag5_Rg_full`,
  - `delta_Rg_after_update_mean`, `delta_RM_at_update_mean`,
  - `mask_update_event_count_from_churn`.
- [x] Added event-level audit payload for update-index verification:
  - `mask_update_frame_idxs`, `mask_update_steps`,
  - `RM_before_update`, `RM_after_update`, `delta_RM_per_update`,
  - `Rg_before_update`, `Rg_after_update`, `delta_Rg_per_update`.
- [x] Added compact event-audit summary columns to ablation tables (kept sortable/parsable):
  - stringified/truncated: `mask_update_steps_str`, `delta_RM_per_update_str`, `delta_Rg_per_update_str`
  - scalar aggregates: `delta_RM_update_{min,max,mean}`, `delta_RM_update_frac_{negative,positive}`,
    `delta_Rg_update_mean`, `delta_Rg_update_mean_given_RM_shrink`.
  - provenance/strength helpers: `fp_mask_attempts_are_real`, `fp_mask_update_attempts_observed` (frame-comparison based: `fp_mask_frames_seen - 1`),
    `delta_RM_update_mean_{signed,abs}`, `contractile_evidence`.
- [x] Tightened Mode-2 (`internal_implosion`) contract:
  - requires explicit size-collapse signal and implosion-shape signal(s),
  - excludes domain-driven contraction via event-conditioned contractile evidence,
  - hardens proxy (`J_proxy`) lanes relative to `C_direct`.
- [x] Tightened Mode-3 (`mixed`) contract:
  - strict `domain_cond AND internal_signal` semantics,
  - mixed implies Mode-2 size-collapse evidence (no peak/entropy-only mixed calls).
- [x] Added explicit implosion-signal fields in classifier payload:
  - `Rg_drop_frac_full`, `p2r_ratio_full`, `Hn_drop_full`,
  - `internal_{size,peak,entropy}_signal`, `domain_driver_contractile`.
- [x] Added mixed interpretability fields in classifier payload:
  - `mode_evidence.domain`, `mode_evidence.internal`,
  - `mixed_driver_hint` (`domain_first` / `internal_first` / `unclear`).
- [x] Added lag-support diagnostics:
  - `corr_RM_lag1_pairs`, `corr_RM_lag2_pairs`, `corr_RM_lag5_pairs`, `corr_lag_max_supported`.
- [x] Emit deterministic class:
  - `domain_contractile`, `internal_implosion`, `mixed`, `undetermined`.
- [x] Emit failure-status boolean:
  - `fp_failure_detected` (true for failure-mode classes, false otherwise).
- [x] Store confidence/margins for each class.
- [x] Emit classifier evidence-availability marker:
  - `fp_mode_evidence_missing` (e.g. `["mask"]` when mask evidence is non-telemetry).
- [x] Emit explicit `undetermined_reason` list when classifier mode is `undetermined`.

**Acceptance**
- Classifier output is reproducible and traceable to numeric evidence.

---

## **5) Composite Gate (`S_id` + `S_field`)**

- [x] Add optional combined scorer:
  - `experiments/scripts/score_organism_persistence.py`
- [x] Keep separate sections mandatory:
  - Identity persistence block,
  - Field persistence block.
- [x] Add hard collapse gates:
  - `Rg_tail_median >= Rg_min`,
  - `Aq_tail_median >= A_min`.
- [x] Composite formula:
  - `S_org = S_id * sqrt(S_morph * S_edge)` after hard-gate pass.
- [x] Store gate margins in `organism_scores.json`.

**Acceptance**
- Runs cannot pass as “non-imploding” using identity stability alone.

---

## **6) Report and Aggregation Contract**

- [x] Add summary TSV fields:
  - `score_id`, `score_field`, `score_org`,
  - `mode_classifier`,
  - `data_source_field` (`C_direct` or `J_proxy`).
- [x] Add provenance/mask dynamics fields to aggregates:
  - `fp_mask_frames_seen`, `fp_tail_samples`, `fp_mask_update_events`, `fp_mask_update_event_frac`,
  - `undetermined_reason`, `fp_failure_detected`.
- [x] Add composite-component diagnostics to detailed aggregates:
  - `S_morph`, `S_edge`, `Rg_tail_cv`, `Aq_tail_cv`, `Hn_shortfall`.
- [x] Update aggregators to avoid mixing incomparable sources:
  - separate tables for `C_direct` and `J_proxy`.
- [x] Report sections in stable order:
  1. Identity Persistence
  2. Field Persistence
  3. Failure Mode Classifier
  4. Composite Decision

**Acceptance**
- Cross-run summaries preserve axis/source clarity.

Section-6 status note:
- `run_field_persistence_ablation.py` now writes both legacy and scoped aggregate columns:
  - legacy: `score_id`, `score_field`, `score_org`, `mode_classifier`, `data_source_field`
  - scoped aliases: `id_score`, `fp_score_field`, `fp_score_org`, `fp_mode_classifier`, `fp_data_source_field`
- Source-separated aggregate tables are now emitted automatically:
  - `summary_C_direct.tsv`
  - `summary_J_proxy.tsv`
- Detailed report emitted by default:
  - `summary_detailed.md`
- Detailed aggregate now includes composite-decomposition columns:
  - `S_morph`, `S_edge`, `Rg_tail_cv`, `Aq_tail_cv`, `Hn_shortfall`
- Composite reports/scores now include edge-calibration anchors for scorer transparency:
  - `edge_map_ring_0p5`, `edge_map_ring_1p0`, `edge_map_ring_1p5`
  - plus report line: `S_edge calibration (ring->score, center/scale)`
- Mask provenance is explicit in field packets and aggregates:
  - `fp_mask_available`
  - `fp_mask_is_synthetic`
  - `fp_mask_evidence_source` (`telemetry`/`derived`/`none`)
  - classifier/report now labels mask evidence source explicitly and preserves derived-vs-telemetry distinction.
  - classifier emits `fp_mode_evidence_missing` (e.g. `["mask"]`) when mask evidence is non-telemetry.
  - classifier emits `undetermined_reason` for traceable undetermined outcomes (e.g. `mask_static`, `no_strong_Rg_slope`, `no_entropy_drop`).
- Mask-dynamics counters are now carried in field packets/aggregates:
  - `fp_mask_frames_seen`
  - `fp_tail_samples`
  - `fp_mask_update_events`
  - `fp_mask_update_event_frac`
  - classifier emits `tail_window_too_short` in `undetermined_reason` when tail diagnostics are under-sampled.
  - classifier emits `corr_insufficient_samples` when lag-correlation support is too sparse.
- Detailed aggregate includes failure-state/status markers:
  - `fp_failure_detected`
- Classifier payloads now include mixed interpretability helpers:
  - `mode_evidence.domain`, `mode_evidence.internal`
  - `mixed_driver_hint`
- Detailed aggregate includes full-run companion evidence:
  - `mask_churn_fullrun_mean`
  - `mask_churn_max`
  - `corr_RM_Rg_full`
- Field extraction now records Rg scale metadata to prevent false “shrink by units” interpretation:
  - `rg_coordinate_space`, `rg_grid_shape`, `rg_base_grid_shape`, `rg_field_downsample`
- Stable report ordering is enforced in composite report template (`organism_report.md`) and covered by test:
  - `tests/test_field_persistence_report_order_contract.py`

---

## **7) Ablation Harness**

- [x] Add helper runner for fast disambiguation matrix:
  - `experiments/scripts/run_field_persistence_ablation.py`
- [x] Required knobs:
  - `domain-mode` fixed/adaptive,
  - adaptive controls (min radius/inertia),
  - nonlocal on/off,
  - optional geometry/homeostasis terms.
- [x] Optional micro/meso perturbation lens:
  - evaluate at local `delta=0.01` and `delta=0.02` where applicable.
- [x] Smoke harness supports optional adaptive stress case:
  - `INCLUDE_ADAPTIVE_STRESS=1`
  - `ADAPTIVE_STRESS_ARGS=\"...\"` for override.
- [x] Smoke harness supports expected-dynamics checks for stress case:
  - `EXPECTED_MIN_MASK_UPDATE_EVENTS`
  - `EXPECTED_MIN_MASK_CHURN_MAX`
  - `STRICT_STRESS_DYNAMICS` (`0` warn, `1` fail)

**Acceptance**
- One script emits a compact matrix sufficient for Mode-1/2/3 disambiguation.

---

## **8) Tests and Smoke Checks**

- [x] Unit tests for metric primitives (`Rg`, `Aq`, `p2r`, entropy, ringness, mask churn).
- [x] Contract tests for `field_scores.json` required keys.
- [x] Regression tests on synthetic fixtures:
  - stable blob,
  - shrinking knot,
  - mask-contraction toy.
- [x] Mixed-mode invariants and contract tests:
  - no `mixed` when domain-only evidence is present without internal size-collapse,
  - `mixed -> domain_driver_contractile && internal_signal && internal_size_signal`,
  - `field_scores.json` classifier payload includes `mode_evidence` and `mixed_driver_hint` when updated.
- [x] End-to-end smoke:
  - run `run_active.py`,
  - extract field persistence,
  - produce classifier + composite score.

**Acceptance**
- CI catches schema/metric/report drift.

---

## **Suggested Delivery Order**

1. Schema + extractor
2. Minimal `C` and mask dumps
3. Classifier
4. Composite score
5. Aggregation/report upgrades
6. Ablation harness + tests

---

## **Implementation Iterations (13B)**

### **Iteration 1 — Contract + Extractor MVP**

- [x] Define schema and validator.
- [x] Implement extractor from existing `fields.npz`.
- [x] Emit `field_scores.json` + `field_report.md`.

**Exit criteria**
- Field persistence can be computed post-hoc for at least one v16 run.

Iteration-1 status note:
- Implemented scripts:
  - `experiments/scripts/field_persistence_schema.py`
  - `experiments/scripts/validate_field_persistence_schema.py`
  - `experiments/scripts/extract_field_persistence.py`
- Validated on artifact:
  - `outputs/v16-activity-nonlocal/a0.65-s2/field_scores.json`
  - `outputs/v16-activity-nonlocal/a0.65-s2/field_series.npz`
  - `outputs/v16-activity-nonlocal/a0.65-s2/field_report.md`

### **Iteration 2 — Direct Field Coverage**

- [x] Add `C_field` and `M_field` dumps at sparse cadence.
- [x] Switch primary metrics from `J_proxy` to `C_direct`.
- [x] Preserve fallback path when `C` is unavailable.

**Exit criteria**
- `C_direct` runs supported and clearly tagged.

Iteration-2 status note:
- `C_field` dump is active via `post_core_pre_closure` hook and sparse dump controls.
- `M_field` dump is now emitted in `simulation-v16-cuda.py` as an effective adaptive-domain mask from remap coordinates.
- For v12/v13/v14/v15 fixed-domain lanes, `M_field` is now emitted as an all-ones fixed mask at the same hook point, keeping the `fields.npz` contract consistent across v12-v16.
- Step-level field scalars are now emitted from source telemetry at `post_core_pre_closure` across v12-v16:
  - `C_mass`, `Rg_C`, `Aq_C`, `p2r_C`, `Hn_C`, `A_M`, `R_M`, `mask_churn`, `support_q_C`
  - metadata includes `field_support_q` and `field_metric_downsample`
- `extract_field_persistence.py` now defaults to `source_field=C_direct` and falls back to `J_proxy` when `C_field` is missing.
- Validation/smoke artifacts:
  - `/tmp/run-active-mask-smoke/fields.npz` includes `post_core_pre_closure__M_field`
  - `/tmp/run-active-mask-smoke/field_scores.json`
  - `/tmp/run-active-mask-smoke/field_report.md`

### **Iteration 3 — Classifier + Composite Gate**

- [x] Implement Mode 1/2/3 classifier.
- [x] Add hard-gate + composite score pipeline.
- [x] Integrate into deterministic report templates.

**Exit criteria**
- “Non-imploding organism” decision requires both identity and field evidence.

Iteration-3 status note:
- Implemented scripts:
  - `experiments/scripts/classify_field_failure_mode.py`
  - `experiments/scripts/score_organism_persistence.py`
- Classifier now emits deterministic mode + confidence + margins + mode scores in `classifier.json`, with optional in-place injection into `field_scores.json`.
- Composite scorer now emits:
  - `organism_scores.json` with `score_id`, `score_field`, `score_org`, hard-gate booleans, and gate margins.
  - `organism_report.md` with stable section order:
    1. Identity Persistence
    2. Field Persistence
    3. Failure Mode Classifier
    4. Composite Decision
- Smoke validated on:
  - `outputs/v16-activity-nonlocal/a0.65-s2/classifier.json`
  - `outputs/v16-activity-nonlocal/a0.65-s2/organism_scores.json`
  - `outputs/v16-activity-nonlocal/a0.65-s2/organism_report.md`

### **Iteration 4 — Ablations + Test Matrix**

- [x] Add disambiguation matrix runner (fixed/adaptive, nonlocal toggles, interventions).
- [x] Add synthetic + real-run regression tests.
- [x] Publish first comparison note with classifier-backed conclusions.

**Exit criteria**
- Failure mode can be localized with reproducible ablation evidence.

Iteration-4 status note:
- Implemented ablation harness:
  - `experiments/scripts/run_field_persistence_ablation.py`
  - `experiments/scripts/run_field_persistence_smoke.sh`
- Smoke wrapper now supports optional adaptive stress injection:
  - `INCLUDE_ADAPTIVE_STRESS=1`
  - `ADAPTIVE_STRESS_PRESET={default,force-contractile}`
  - `ADAPTIVE_STRESS_ARGS=\"--domain-mode adaptive --nonlocal-mode on ...\"`
- Smoke wrapper now checks stress-case dynamics against expected minima:
  - emits warning by default when unmet
  - optional strict failure with `STRICT_STRESS_DYNAMICS=1`
- Smoke wrapper default field cadence is tightened for short smoke diagnostics:
  - `FIELD_INTERVAL=10` (improves frame count for tail/correlation witnesses)
- Harness output contract:
  - `summary.tsv` includes both legacy and scoped fields:
    - legacy: `score_id`, `score_field`, `score_org`, `mode_classifier`, `data_source_field`
    - scoped: `id_score`, `fp_score_field`, `fp_score_org`, `fp_mode_classifier`, `fp_data_source_field`
  - source-separated tables are emitted:
    - `summary_C_direct.tsv`
    - `summary_J_proxy.tsv`
  - `summary.md` separates `C_direct` and `J_proxy` groups to avoid source mixing.
  - `summary_detailed.md` includes composite-decomposition terms:
    - `S_morph`, `S_edge`, `Rg_tail_cv`, `Aq_tail_cv`, `Hn_shortfall`
  - `summary_detailed.md` includes Mode-1 witness terms:
    - `slope_RM_full`, `slope_RM_tail`, `slope_Rg_full`, `slope_Rg_tail`
    - `corr_RM_lag1_Rg_full`, `corr_RM_lag2_Rg_full`, `corr_RM_lag5_Rg_full`
    - `delta_Rg_after_update_mean`, `delta_RM_at_update_mean`, `mask_update_event_count_from_churn`
- Added tests:
  - `tests/test_field_persistence_metrics_primitives.py`
  - `tests/test_field_persistence_schema_contract.py`
  - `tests/test_field_failure_classifier_regression.py`
  - `tests/test_field_persistence_ablation_contract.py`
  - `tests/test_field_persistence_report_order_contract.py`
- Test run:
  - `16 passed` on the field-persistence test subset.
  - latest targeted contract run:
    - `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_field_failure_classifier_regression.py tests/test_field_persistence_ablation_contract.py tests/test_field_persistence_schema_contract.py`
  - Mode-2 invariants are now asserted in classifier regression:
    - `internal_implosion -> fp_failure_detected == True`
    - `internal_implosion -> internal_size_signal AND (internal_peak_signal OR internal_entropy_signal)`
- Real smoke artifact (run/extract/classify/composite):
  - `outputs/p13b-field-persistence-smoke-iter4/summary.md`
  - `outputs/p13b-field-persistence-smoke-iter4-sec6/summary.md`
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun3/summary_detailed.md`
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun4/summary_detailed.md`
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/summary_detailed.md`
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/summary.md` (stress expected-dynamics warning path validated)
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7/summary_detailed.md` (lag/event Mode-1 witness columns validated end-to-end)
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/summary_detailed.md` (explicit `fp_tail_samples` and finite tail CV diagnostics validated)
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun9/summary_detailed.md` (stress dynamics check passing; `fp_failure_detected` and sample-aware correlation diagnostics validated)
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary_detailed.md` (new `ADAPTIVE_STRESS_PRESET=force-contractile` path validated; warning semantics preserved when dynamics remain static)
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun11-default-audit/adaptive-stress/classifier.json` (event-audit payload validated with explicit update indices and RM/Rg before-after pairs)
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun13-contractile-metric/summary_detailed.md` (compact event-audit columns + contractile-strength scalar columns validated end-to-end)
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/summary.tsv` (`delta_RM_update_mean_abs` fixed to mean(abs(ΔRM)))
  - `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun16-mode2tight-fixed/summary.tsv` (tightened Mode-2 classifier logic validated end-to-end)
  - per-case: `persistence_score.json`, `field_scores.json`, `classifier.json`, `organism_scores.json`, reports.
- Adaptive-mask activation probes (nonzero update witness):
  - `outputs/p13b-adapt-churn-probe4/` (`fp_mask_update_events=2`)
  - `outputs/p13b-adapt-churn-probe5/` (`fp_mask_update_events=7`, reclassified to `domain_contractile` under tightened Mode-2 rules)
- First classifier-backed comparison note:
  - `experiments/papers/13C-FieldPersistence-ComparisonNote-Iteration1.md`
- Long-horizon matched-cell ablations (adaptive + fixed, with animation):
  - `outputs/p13b-cell1-single-v16-aon-anim-s2000/`
  - `outputs/p13b-cell1-single-v16-fon-anim-s2000/`
  - `outputs/p13b-cell4-single-v16-aon-anim-s2000/`
  - `outputs/p13b-cell4-single-v16-fon-anim-s2000/`
  - finding: fixed-domain does not remove Mode-2 in cell-1/cell-4; adaptive domain amplifies geometric shrink.
- Scorer-only sensitivity sweep (no reruns):
  - `outputs/p13b-edge-sensitivity-s2000/summary.md`
  - confirms current envelope is dominated by `S_edge` mapping (entropy shortfall term inactive for these artifacts).
