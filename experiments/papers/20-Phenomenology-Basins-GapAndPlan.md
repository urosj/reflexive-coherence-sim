# Paper 20 - Phenomenology of Basins, Identities, Persistence and Readback (GapAndPlan, Explore-Only)

Date: 2026-03-04

Companion inputs:
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `experiments/papers/13-ActivitySlider-PersistenceSearch.md`
- `experiments/papers/14-ExperienceReadback-GapAndPlan.md`
- `experiments/papers/14A-ExperienceReadback-ImplementationChecklist.md`
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`

Companion checklist:
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md` (authoritative execution checklist)

Companion guides:
- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md` (operator usage and interpretation)
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md` (agent execution protocol)

## Purpose

Define an explore-only, telemetry-native program for basin phenomenology on top of sealed `v19` runtime semantics and established `Paper-18/19` machinery.

This paper operationalizes:
1. identity as a joint state+geometry object,
2. basin behavior as feature-space Geometric Identity Clusters (GICs),
3. perturb-and-return as the primary causal assay for identity reinforcement,
4. readback (RB) as a basin-conditional geometry feedback mechanism.

## Status, Scope, and Discipline Contract

Status:
- Explore-only.

Locked non-goals:
- no simulator-family semantic changes (`v19` stays sealed),
- no claim policy/bundle/default changes,
- no claim-gate rewiring,
- no reinterpretation of prior `v19` claim outcomes.

Allowed:
- new analysis consumers over existing outputs,
- new explore-only perturb-and-return scripts and reports,
- new cluster summaries and basin cards,
- new derived lenses that are explicitly non-gating.

Hard constraints:
1. Native telemetry only (all outputs trace to existing run artifacts).
2. No proxy claim gates (derived metrics are explore lenses only).
3. Post-hoc typology only (clusters describe outcomes; they are not runtime predictors).
4. Terminology lock:
   - "basin" in this paper means GIC unless spatial evidence is explicitly present,
   - "spatial basin" is reserved for future region-localized evidence.

## Input Data Contract (Required Source Surfaces)

Paper-20 analyses require these source artifacts per run:
1. hook stream jsonl (`[TELEMETRY] hook_stream=...`), when present, as authoritative high-frequency stage surface (for example `post_core_pre_closure.dt`),
2. `telemetry.jsonl` (stage-wise stream, including `post_g_postblend` records),
3. run summary record (from telemetry stream with `stage='run_summary'`),
4. `persistence_score.json` and/or `organism_scores.json` for score correlates,
5. optional `fields.npz` for deeper diagnostics (not required for baseline Paper-20 closure).

Required data-contract note:
- some geometry features (for example tail log-detg deltas) are derived from `telemetry.jsonl` stage records and are not expected to be present as precomputed `run_summary` fields.
- adaptive timestep collapse diagnostics use hook-stream `post_core_pre_closure.dt` as authoritative when available (`telemetry.jsonl` only as fallback).

## Motivation from v19 Closeout (S37-S51)

Empirical prerequisites are now established:
1. RB on/off is a true equation-level ablation of injected readback tensor contribution.
2. RB changes trajectories materially (state/geometry divergence is real).
3. Score-level effect is conditional by basin/landscape/horizon; global monotone claims fail.
4. Simple global classifiers and low-dimensional portable rules do not generalize robustly under LOO.

Paper-20 objective:
- move from ad hoc score-direction checks to a basin-structured phenomenology with perturb-and-return evidence and guardrailed interpretation.

## Most Significant Empirical Outcome (Carry-Forward from S37-S51)

Current evidence is strongly aligned with the paper-level prediction when phrased correctly:
- validated: readback is causally active in the geometry loop and behaves as a basin-conditional identity reinforcer,
- not validated: a global monotone claim that RB always increases persistence.

Why this framing is locked for Paper-20:
1. RB_on/RB_off is a true equation-level ablation of injected geometry-coupled readback term.
2. Trajectories diverge materially under ablation (dynamics-level effect is real).
3. Score direction varies by basin/landscape/horizon, consistent with conditional reinforcement rather than universal gain.

Interpretation contract for this paper:
- all conclusions must be conditional by basin type and perturbation context,
- "consistent with theory" means structural alignment of mechanism and conditional effects, not universal monotone improvement.

## Core Theoretical Translation to Operations

### Identity (operational)

Identity is a stable regime in a joint feature space with:
1. state-signature stability,
2. geometry-signature stability,
3. closure under perturbation (return tendency to same regime).

Interpretation note:
- state-stable with geometry drift is not automatically "same identity"; it may indicate migration/learning within or across regimes.

### Basin (operational)

Basin is the set of conditions/perturbations converging to the same identity regime.

In this paper, operational basin object is:
- **GIC** (Geometric Identity Cluster), i.e., feature-space basin approximation.

### Persistence (operational)

Identity persistence is measured by:
1. tail stability in identity signatures,
2. return probability/time/depth after perturbation,
3. low switch/spark rate under matched perturbations.

Explicitly excluded as sufficient alone:
- stationarity proxies from frozen or near-zero activity regimes.

### RB as identity reinforcer (operational hypothesis)

RB is a geometry-coupled feedback mechanism that may:
1. reinforce closure in some basins,
2. destabilize or redirect in others.

Claim discipline:
- evaluate conditionally by basin/landscape/horizon, not as a universal positive control.

## Theoretical Guardrails and Interpretation Discipline

### Guardrail A - Telemetry fidelity vs tensor reality

Risk:
- scalar telemetry summaries may hide directional tensor effects.

Requirement (directional confirmation):
1. perturb tests must include at least two directionally distinct perturbation families:
   - random,
   - gradient-aligned (or best available proxy).
2. orthogonal family is required when technically feasible from stored state.
3. any "RB stabilizes geometry" statement requires directional contrast evidence; otherwise report as scalar correlation only.
4. `directionality_confirmed=true` requires material contrast, not sign noise:
   - at least one primary return metric (`ReturnProb`, `SparkRate`, `ReturnTime`) must show RB_on/off contrast across perturbation families above a pinned effect threshold and/or a pinned confidence rule (for example bootstrap CI non-overlap).
   - threshold/confidence policy id must be emitted in artifact metadata.

Mandatory basin-card fields:
- `directionality_confirmed = true|false|insufficient`
- `directionality_basis`.
- `directionality_effect_size` (per primary metric and perturb family).
- `directionality_threshold_policy_id`.

Threshold lifecycle rule (mandatory):
1. calibrate directionality/materiality and model-generalization thresholds empirically in early exploratory runs,
2. once behavior is stable, freeze threshold values under versioned policy ids,
3. after freeze, threshold changes require explicit policy-id bump and trace entry.

### Guardrail B - Spatial basins vs feature-space basins

Risk:
- GIC clusters are not spatial basin proofs.

Requirement:
1. use "GIC" terminology by default,
2. reserve "spatial basin" language for explicit spatial evidence.

Mandatory basin-card fields:
- `basin_type=geometric_identity_cluster`
- `spatial_basin_evidence = none|partial|strong`.

### Guardrail C - Conservation diagnostic and noise floor

Risk:
- discrete numerics can violate exact budget conservation.

Requirement:
1. compute RB_off baseline drift/noise bands on selected budget proxy,
2. only label redistribution as substantive when shifts exceed RB_off noise floor.
3. when budget proxy exceeds noise band, classify as:
   - `drift` unless structural change evidence co-occurs,
   - `structural_leakage` only when deviation co-occurs with structural indicators (for example spark-flow increase, sustained geometry destabilization, or persistent frozen/death regime markers),
   - `insufficient` when evidence is incomplete.

Mandatory basin-card fields:
- `budget_proxy_name`
- `rb_off_noise_band`
- `redistribution_above_noise = true|false`.
- `leakage_classification = drift|structural_leakage|insufficient`.

## Telemetry-Native Measurements and Derived Lenses

### Windowing policy

Required windows:
1. `tail200` (identity regime signature),
2. `early200` (transient/entry comparison),
3. optional mid window(s) for transition diagnostics.

### Exact Derivation Definitions (Pinned)

The following derived fields are normative for Paper-20 analyses:

1. `rb_vs_grad_tail_delta_on_minus_off(seed)`:
   - `mean_tail200(rb_vs_grad, RB_on, seed) - mean_tail200(rb_vs_grad, RB_off, seed)`
   - pairing key: same landscape + same seed + same envelope hash.

2. `detg_tail200_log10(run, condition, seed)`:
   - collect `detg_mean` from `telemetry.jsonl` records where `stage='post_g_postblend'` and `detg_mean>0`,
   - transform `log10(detg_mean)`,
   - take last 200 valid samples (or all if fewer than 200),
   - aggregate by arithmetic mean.

3. `detg_tail200_log10_delta_on_minus_off(seed)`:
   - `detg_tail200_log10(RB_on, seed) - detg_tail200_log10(RB_off, seed)`.

4. Quantile policy for stratification:
   - method: `nearest_rank`,
   - default thresholds: `q20`, `q80`,
   - tie/degenerate handling is mandatory (see next section).

### Minimal GIC feature vector v0 (required composition)

At least one feature from each class:
- A (RB injection witness),
- B (RB alignment axis),
- C (geometry proxy),
- D (activity proxy),
- E (volatility proxy).

Recommended mandatory core:
1. `rb_term_metric_update_norm_tail200_mean`
2. `rb_vs_grad_tail_delta_on_minus_off`
3. `detg_tail200_log10_delta`
4. one non-RB activity magnitude tail metric
5. one tail volatility metric (std or p95-mean spread).

Feature vector requirements:
- robust scaling,
- explicit feature vector version id in outputs (for example `gic_feature_vec_v0`),
- per-feature provenance metadata.

### Drift/Stability lenses

Define and report:
1. Geometry Drift (early->tail or within-tail slope/magnitude),
2. Geometry Stability (tail volatility),
3. Identity Stability (state proxy stability),
4. Activity regime status (active vs frozen).

Interpretation labels:
- identity-stable,
- geometry-drifting,
- frozen stationarity,
- metastable/competitive.

### Basin Depth / History Lens (Cumulative Invariant Proxy)

Sidecar definition (telemetry-native, pinned policy):
1. primary history axis per run (must exist in both RB_on and RB_off):
   - define `x_t = log10(max(detg_mean(t), detg_floor))` on valid telemetry rows.
   - define `tail_samples = last min(200, N_valid)` values of `x_t`.
   - define `tail_pair_count = max(0, len(tail_samples)-1)`.
   - `basin_geom_accum_tail200 = sum_{i=0..tail_pair_count-1} abs(tail_samples[i+1]-tail_samples[i])`.
   - `basin_geom_accum_tail200_norm = basin_geom_accum_tail200 / max(1, tail_pair_count)`.
   - this removes off-by-one ambiguity and avoids implicit division by fixed 200 when valid samples are fewer.
2. RB-specific auxiliary diagnostic (not history axis):
   - `rb_injection_accum_tail200 = sum_t(rb_term_metric_update_norm(t))`.
   - `rb_injection_tail_sample_count = min(200, total_post_K_raw_steps)`.
   - `rb_injection_accum_tail200_norm = rb_injection_accum_tail200 / max(1, rb_injection_tail_sample_count)`.
3. per GIC aggregate:
   - robust center/spread for both geometry accumulation and RB-injection accumulation.

Fallback (pinned):
1. `basin_geom_accum_tail200_fallback = abs(median(window_tail)-median(window_early))` on `log10(max(detg_mean, detg_floor))`.
2. `basin_geom_accum_tail200_fallback_norm = basin_geom_accum_tail200_fallback` (no per-step normalization; fallback is a one-shot delta, not a rate).

Pinned ids (versioned):
1. `basin_geom_accum_policy_id` (primary geometry accumulation metric),
2. `rb_injection_accum_policy_id` (auxiliary RB accumulation metric),
3. `window_policy_id`,
4. `detg_floor_policy_id`.

Metric-validity requirement:
1. history stratification is valid only if `basin_geom_accum_tail200_norm` is non-degenerate in RB_off,
2. if degenerate, switch to pinned fallback geometry accumulation policy id and record fallback usage.
3. record validity counters per run:
   - `detg_valid_tail_sample_count`,
   - `detg_valid_early_sample_count`,
   - `detg_floor_hit_count_tail`,
   - `detg_nonfinite_count_tail`,
   - `history_metric_degenerate` and `degenerate_reason`.

Interpretation discipline:
1. geometry accumulation is a sidecar lens for cumulative geometric deformation, not direct curvature reconstruction,
2. high accumulation does not imply stability by itself (can reflect turbulence/learning),
3. history conclusions must be conditioned by activity regime and RB condition,
4. primary history normalization remains per-step (`sum / max(1, tail_pair_count)`); per-landscape max-normalization is not the primary axis normalization.

### Adaptive Timestep Collapse Sidecar Lens (Diagnostic-Only)

This branch is an explore-only diagnostic sidecar for adaptive timestep collapse under extreme conditions.

#### Purpose and scope

Scientific question:
- when `dt` collapses, is it generic numerical stiffness, or is it systematically associated with geometry/identity stress (*collapse-adjacent* regimes) that co-vary with directionality and boundary sensitivity?

Discipline contract:
1. explore-only diagnostics and correlations across existing Paper-20 surfaces,
2. deterministic artifact emission + manifest-driven joins,
3. no new runtime sensors,
4. no claim-bundle/policy mutation,
5. no spark/tension promotion without switch-edge evidence.

#### Evidence surfaces and source authority

Adaptive `dt` source authority (pinned):
1. hook stream stage `post_core_pre_closure.dt` (authoritative),
2. run-log pointer extraction to hook stream (`[TELEMETRY] hook_stream=...`),
3. `telemetry.jsonl` fallback only, explicitly degraded (stage-incompatible/constant `dt` risk).

Companion surfaces (existing Paper-20 outputs):
1. directionality assay outputs (`DeltaDelta` under dual perturbation families),
2. boundary sensitivity outputs (boolean and magnitude when available),
3. optional geometry sidecars (for example detg churn/history),
4. switch-event payloads when present.

Spark/tension evidence rule:
- dt-collapse is a sidecar diagnostic and may support collapse-adjacent language only;
- spark/tension claims still require switch-edge evidence.

#### Operational definition

Baseline and severity:
1. `dt_baseline_median_global` as robust baseline in selected step range,
2. per-step `collapse_ratio_step = dt_baseline / dt_step`,
3. dip when `collapse_ratio_step >= threshold`.

Per-step fields:
1. `step`,
2. `dt`,
3. `log_dt = log10(dt)`,
4. `dt_drop_vs_pre_median` over rolling baseline `W_pre`,
5. `geom_churn = abs(diff(log10(max(detg_mean, detg_floor))))`,
6. optional metric-update witness (for example `post_K_raw.rb_term_metric_update_norm`).

Candidate classes (non-promoting, evidence-tiered):
1. `none`,
2. `stiffness_only`,
3. `spark_adjacent`,
4. `strong`.

Fail-closed degradation semantics (mandatory):
1. emit `geom_spike_evaluable`,
2. emit `metric_spike_evaluable`,
3. emit `classification_degraded_due_to_missing_surfaces`,
4. never silently interpret missing surfaces as negative evidence.

Required summary witnesses:
1. `dt_baseline_median_global`,
2. `dt_min`,
3. `dt_collapse_ratio_baseline_over_min`,
4. `first_dip_step`,
5. `duration_below_threshold_steps`,
6. `recovery_step`,
7. overlap counts with geometry/metric spikes.

#### Analysis method: join-first, narrative-last

Central method:
1. compute deterministic dt-collapse rows/summaries,
2. align collapse bands with anchor windows and perturb outputs,
3. report stratifications/correlations under explicit missing-field semantics.

Required artifacts:
1. `dt_collapse_rows_v1.json`,
2. `dt_collapse_summary_v1.json`,
3. `anchor_sensitivity_dt_context_comparison_v1.json`,
4. `anchor_sensitivity_dt_coupling_report_v1.json` (derived report, deterministic, manifest-backed).

Hypothesis framing:
- `H0` (generic stiffness): weak/inconsistent coupling to anchor-local directionality context.
- `H1` (collapse-adjacent coupling): phase-dependent dt-collapse severity with systematic co-movement against directionality and/or boundary stress context.

#### Current empirical status (explore-only)

Known evidence to carry forward:
1. hook-stream dt collapse is real on `v19_cell1_2000_h1stable` (`dt` baseline ~`6.25e-3`, min ~`5.95e-4`, ratio ~`10.5x`),
2. cell-4 control lanes show collapse in both RB states (RB_on ~`88.35x`, RB_off ~`91.92x`), so dt-collapse is not RB-lane-induced,
3. anchor-sweep packets are clean-context tranches (`hook_stream` present, directionality computed, boundary-sensitive present, switch events absent, degraded fraction `0.0`),
4. anchor shifts change dt-collapse severity; in at least one family (cell-4), severity co-moves strongly with `DeltaDelta`.

Interpretation rule:
- this supports phase-/anchor-sensitive stiffness/collapse-adjacent diagnostics, not spark claims.

#### RC consistency qualifiers (interpretation filters)

dt-collapse interpretation must carry three explicit qualifiers:
1. curvature/tension support (`available_and_aligned`, `available_not_aligned`, `missing`),
2. boundary stress/integrity state (`present_resolved`, `present_saturated`, `absent`, `unknown`),
3. anchor basin quality (`basin_like`, `transitional`, `unknown`).

Boundary ceiling rule:
- when `boundary_sensitive=true` is saturated, treat boundary as stress-present but non-discriminative;
- prefer numeric boundary magnitude when available, else emit `boundary_magnitude_missing=true`.

Combined interpretation policy:
1. dt-collapse alone -> stiffness diagnostic only,
2. dt-collapse + aligned support without contradictory qualifiers -> collapse-adjacent candidate,
3. strongest collapse-adjacent wording requires aligned curvature/tension support, non-compromised boundary reading, and basin-like anchor context,
4. even strongest collapse-adjacent wording remains non-promoting for spark/tension without switch edges.

#### Simulator spark semantics vs paper spark semantics

Semantic lock:
1. paper-level spark is a formal bifurcation/attractor-structure event,
2. v19 runtime spark is an instability proxy channel (curvature/gradient proxy conditions),
3. Paper-20 phenomenology must read runtime spark as simulator instability semantics, not theorem-level spark proof.

Practical consequence:
- dt-collapse can be compared against simulator spark-proxy surfaces and directionality/boundary outputs;
- it cannot be used as direct evidence of formal RC spark bifurcation.

#### Reporting contract

All dt-collapse comparison/coupling outputs must include:
1. source authority flags (hook-stream vs degraded),
2. pinned analysis parameters (`W_pre`, thresholds, correlation method, locality window),
3. explicit qualifier states (`curvature_support_state`, `boundary_state`, `anchor_basin_quality_state`),
4. fail-closed `missing_fields` when required surfaces are absent.

### Compact Phenomenology Synthesis Note (S83 Handoff)

1. dt-collapse in Paper-20:
- dt-collapse is an explore-only, hook-stream-authoritative stiffness/collapse-adjacent sidecar diagnostic with fail-closed semantics; it is not a spark/tension promotion surface.

2. cell-1 vs cell-4 behavior:
- cell-1 and cell-4 both show dt-collapse context and computed directionality under no-switch conditions;
- cell-4 remains the clean single-GIC contrast case where directionality/redistribution signals can coexist with persistent no-switch/no-tension status.

3. anchor-phase coupling under resolved locality/boundary context:
- with Section-9C refinements (S82/S83), coupling reports now use explicit per-run collapse-band intervals (locality) and explicit numeric boundary magnitude sidecars;
- anchor-phase shifts remain associated with material dt-collapse context changes and directionality `DeltaDelta` shifts in this no-switch regime.

4. non-promotion ceiling:
- switch-edge evidence remains absent in this branch (`no_switch_events_regime=warn`), so spark/tension claims remain gated off;
- outputs are constrained to conditional phenomenology language and do not escalate to formal paper-spark claims.

### Compact Phenomenology Synthesis Artifact (S84)

The handoff summary above is now materialized as deterministic artifacts:
- `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.md`
- `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/v20_output_manifest.json`

Interpretation lock:
- this synthesis artifact is explore-only and non-promoting;
- it preserves the no-switch ceiling and three-level spark semantics distinction.

### Hypothesis Assessment Layer (S85)

Follow-on deterministic candidate assessment is now available from the S84/S83 stack:
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.md`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/v20_output_manifest.json`

Current candidate readout:
- `cell-4 anchor shift 400->500`: `H1_collapse_adjacent_coupling_candidate`,
- `cell-1 anchor shift 500->600`: `H0_generic_stiffness_or_mixed_candidate`,
- both remain under non-promoting/no-switch ceiling (`no_switch_events_regime=warn`).

Threshold-robustness canonicalization (S87):
- reusable sweep script:
  - `experiments/scripts/v20_dt_collapse_hypothesis_robustness.py`
- canonical scripted output root:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`
- current result:
  - labels remain stable in tested neighborhood (`cell-1` stays H0/mixed, `cell-4` stays H1 candidate).

Pair-label generalization (S88):
- robustness script now emits per-label stability over all available anchor-pair labels (`pair_label_summary`, `pair_tags`) instead of assuming only two fixed labels.
- current S88 output remains unchanged in substance:
  - `cell-1` stable H0/mixed,
  - `cell-4` stable H1 candidate,
  - no-switch/non-promotion ceiling remains active.

### Final Phenomenology Split (S105 Closeout Lock)

Final branch state (explore-only, non-promoting):
1. legacy off / early-window branch:
- one substantive contradiction (`PF-E2`),
- two non-evaluable families (`PF-E1`, `PF-C1`) due dt-axis degeneracy under that packet policy.
2. homeostasis-on Route-B branch:
- evaluable and control-supported on dip-aligned windows (`S100`),
- locally stable under ±20-step neighborhood sweep (`S101`).
3. synthesis/consumer integration:
- S102/S103/S104 surfaces are deterministic, descriptive, and explicitly non-gating in `5B/9B`.
4. no-switch ceiling remains in force:
- dt-collapse and coupling findings remain contextual and non-promoting for spark/tension without switch edges.

Canonical root set for this branch:
- `S84` synthesis note:
  - `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.json`
- `S85` hypothesis assessment:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
- `S87` robustness machinery:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`
- `S100/S101` positive Route-B evidence:
  - `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
  - `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json`
- `S90/S93` cautionary/negative branch:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
- `S102/S103` synthesis-confidence layer:
  - `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2/reports/dt_collapse_meta_synthesis_v1.json`
  - `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2/reports/dt_collapse_confidence_layer_v1.json`
- `S104` consumer integration (audit-refined):
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3/reports/basin_cards_v1.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_synthesis_summary_v0.json`

Terminology lock (mandatory):
- formal paper spark, simulator spark proxy, and P20 phenomenology spark/tension language remain distinct;
- this branch does not upgrade dt-collapse context into formal spark claims.

## Basin Taxonomy via GICs

### Clustering principles

1. Cluster per landscape first.
2. Avoid forced global clusters across landscapes.
3. Prefer stable/interpretible cluster counts over high-resolution unstable partitions.

### Validation principle

Cluster validation target is stability/interpretability, not supervised prediction accuracy.

Minimum checks:
1. resampling/subset stability,
2. parameter sensitivity summary,
3. tag interpretability against telemetry signatures.

### Degenerate Quantile Handling Rule

When quantile thresholds collapse (for example `q20 == q80` due concentrated deltas), analyses must:
1. emit `quantile_degenerate=true`,
2. record fallback bucket assignment policy,
3. suppress any sign-threshold interpretation that assumes separable lower/upper tails.

### Small-Sample Predictive Guard (LOO-Authoritative)

Any predictive/modeling statement must be validated with leave-one-out (LOO) metrics as authoritative.

Interpretation rule:
1. in-sample metrics are descriptive only,
2. LOO metrics gate interpretive strength,
3. if LOO generalization collapses (for example negative `R2` or unstable balanced accuracy), model output is labeled exploratory and not portable.

Threshold lifecycle note:
- `model_generalization_ok` thresholds follow the same early-calibrate-then-freeze rule under explicit policy id versioning.

### GIC typology tags (post-hoc, descriptive)

Required tag vocabulary:
- closure-strong / closure-weak,
- geometry-stable / geometry-drifting,
- high-activity / low-activity,
- RB-dominant / RB-weak,
- competitive / multi-attractor.

## Primary Causal Assay: Perturb-and-Return

### Purpose

Perturb-and-return is the theory-aligned causal test for closure and basin reinforcement.

### Test skeleton

Per landscape and per selected GIC:
1. deterministic anchor selection from tail states,
2. apply perturbations at fixed `t*`,
3. resume under RB_on and RB_off from matched anchors,
4. evaluate return/switch outcomes over fixed horizon `T`.

Deterministic restart contract (mandatory):
1. anchor record must include `anchor_id`, source run id, source seed, and `t*`,
2. anchor state hash must be persisted,
3. resumed run must carry `anchor_id` + `anchor_state_hash` provenance,
4. replay-to-anchor determinism check must pass before perturb runs are accepted.

### Perturbation families

Minimum:
1. random,
2. gradient-aligned/proxy-aligned.

Target (when feasible):
3. orthogonal.

Optional:
4. RB-aligned proxy.

### Epsilon schedule

At least three magnitudes:
- local (`eps_small`),
- boundary-probing (`eps_mid`),
- switch-probing (`eps_large`).

### Local Unpredictability / Irreducibility Sensitivity Assay

For each tested anchor, run micro-variants with near-identical perturbations:
1. fixed `delta_type` with epsilon micro-grid around baseline epsilon, and/or
2. fixed epsilon with perturbation seed micro-variants.

Required outputs:
1. micro outcome distribution (`return` vs `switch-to-*`),
2. micro outcome entropy/variance,
3. boundary sensitivity tag (`boundary_sensitive=true|false`) under pinned threshold policy.

Interpretation:
- this is a sensitivity probe for structured local unpredictability, not a predictive classifier.

### Compute Integrity Guard

Perturb experiments are valid only when compute class is consistent and explicit:
1. `sim_device` must be recorded for every resumed run,
2. mixed device-class datasets are invalid for comparative perturb summaries unless explicitly marked as exploratory mixed-device (non-default),
3. default Paper-20 perturb evidence expects CUDA-only execution.

### Return metrics

Required:
1. `ReturnProb(T)`,
2. `ReturnTime`,
3. `RecoveryDepth`,
4. `EscapeRate`,
5. `SparkRate` (operationalized as GIC switch rate).

### Pre-Switch Tension Profile (Mechanism Diagnostic)

For each switch event:
1. define `t_switch` as first stable transition into a new GIC (with hysteresis hold),
2. compute pre-window `[t_switch-W, t_switch)` diagnostics.

Required diagnostics (where source data exists):
1. `pre_switch_activity_spike`,
2. `pre_switch_geometry_volatility`,
3. `pre_switch_rb_injection_spike` (RB_on lane),
4. optional composite `pre_switch_tension_score`.

Mechanism interpretation rule:
- classify switch events as mechanism-consistent only when pre-switch tension exceeds matched non-switch baseline bands.

Dual-return rule:
- count as identity return only when both state and geometry signatures re-enter original GIC bounds.

Frozen-control rule:
- low-activity/frozen regimes are excluded or separately labeled in persistence tallies.

## RB Causal Evaluation in Basin Framework

Per landscape x GIC, compare RB_on vs RB_off on:
1. stability lenses,
2. perturb return metrics,
3. spark/switch behavior,
4. secondary persistence scores (correlates only).

Reporting discipline:
- no global "RB works" statements,
- only conditional claims by landscape/GIC/perturb family/epsilon.

### Within-GIC Geometry-Accumulation Stratification (Mechanism Interaction Test)

For each Landscape x GIC, run guarded stratification:
1. support/validity gates:
   - if `n_runs_in_gic < N_min` (default `10`), set `history_stratification_status=insufficient_data`,
   - if history metric quantiles collapse, set `history_stratification_status=degenerate_metric`.
2. activity-controlled stratification:
   - bucket runs by activity regime first,
   - stratify by history quantiles within each activity bucket.
3. interaction output:
   - compute history effect inside each condition,
   - emit interaction `DeltaDelta = Delta_history_effect_on - Delta_history_effect_off`.

Interpretation rule:
- report history-depth conclusions only as conditional, activity-controlled interaction results (no universal monotone claims).

## Redistribution Ledger and Stability-Cost Coupling Index (SCI)

### Redistribution ledger

Per landscape:
1. occupancy shifts by GIC (RB_on vs RB_off),
2. budget proxy shifts by GIC,
3. spark-flow transition graph between GICs under perturbation.
4. leakage classification per GIC and landscape aggregate (`drift|structural_leakage|insufficient`).

All redistribution interpretations must include noise-floor qualification.

### Stability-Cost Coupling Index (SCI)

Per GIC:
- `SCI = StabilityGain / (BudgetCost + eps)`

Where:
1. StabilityGain is a selected perturb metric delta (`ReturnProb`, `ReturnTime`, or `SparkRate` inversion),
2. BudgetCost is selected budget proxy delta.

SCI is a descriptive coupling lens, not an optimization objective and not a conservation proof.

## Output Artifacts

### Basin Card (Landscape x GIC)

Each card must include:
1. identity signature (tail),
2. geometry signature + drift/stability,
3. history/depth block (`basin_geom_accum_*`) plus auxiliary `rb_injection_accum_*`,
4. activity regime,
5. RB causal deltas,
6. redistribution ledger slice + noise-floor status + leakage classification,
7. perturb-and-return outcomes by perturb family and epsilon,
8. pre-switch tension profile summary,
9. SCI,
10. typology tags,
11. guardrail compliance fields (A/B/C).

Mandatory inconclusive/quality flags in each card:
1. `directionality_confirmed`,
2. `redistribution_above_noise`,
3. `quantile_degenerate`,
4. `frozen_regime_flag`,
5. `model_generalization_ok` (LOO-based),
6. `history_metric_degenerate`,
7. `history_stratification_status`,
8. `history_interpretation_warning`.

Mandatory directional evidence block:
1. per-metric RB effect by perturb family:
   - `delta_random`,
   - `delta_grad_aligned`,
   - `delta_orthogonal` (or `not_available` with reason),
2. materiality verdict relative to `directionality_threshold_policy_id`.

### Cross-card summaries

Required:
1. per-landscape GIC table (occupancy, stability, spark, SCI),
2. spark-flow graph,
3. cross-landscape tag recurrence matrix,
4. history-depth stratification and History x Condition interaction (`DeltaDelta`) summary by GIC type.

## Acceptance Criteria (Explore-Only Closure)

Paper-20 is complete when:
1. identity/basin/persistence operational definitions are implemented and documented,
2. GIC clustering is available per landscape with stability summaries,
3. perturb-and-return harness exists with deterministic anchors and required perturb families,
4. divergence sensitivity assay is implemented for matched anchors,
5. basin cards are generated with mandatory guardrail fields,
6. redistribution interpretations are noise-floor qualified and leakage-classified,
7. pre-switch tension diagnostics are emitted for switch events,
8. findings are reported as conditional basin statements (no global monotone RB claim),
9. all outputs remain explore-only and do not alter claim surfaces,
10. derivation formulas and quantile tie-handling are explicitly pinned in output metadata,
11. any predictive model interpretations are LOO-qualified.
12. adaptive timestep collapse sidecar diagnostics are available from native telemetry sources and remain explicitly non-promoting without switch-edge evidence.
13. dt-collapse coupling/locality reports record source authority, qualifier states, and fail-closed degraded semantics, while preserving the formal-spark vs simulator-spark-proxy vs P20-phenomenology distinction.

## Execution Mapping

Execution is governed by:
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`.

Phase intent:
1. phase 0: data/feature contract and guardrails,
2. phase 1: GIC construction and stability,
3. phase 2: basin cards + ledger baseline,
4. phase 3: perturb-and-return assays,
5. phase 4: RB conditional synthesis and closure report.
