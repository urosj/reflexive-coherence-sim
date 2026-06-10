# 24G - Coherence Loops Predictors

Date: 2026-04-08

Companion context:
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

## 1. Purpose

24G defines a bounded predictive layer over the full currently-available `24F` supervised surface (`A2 + B1 + C + D0`), with explicit multi-context identity and governed objective modes.

Working identity:

> 24G is a bounded predictive surrogate that maps prepare-side structure into expected execute regime and lead-priority ranking across condition families and policy contexts.

24G is a decision instrument. It is not a new truth ladder and does not replace tranche/batch authority.

## 2. Scope lock

24G is locked to:
1. tooling and analysis artifacts only;
2. no full long experiment dispatch unless explicitly authorized;
3. governance-safe, auditable JSON/MD outputs;
4. family-/anchor-/mode-/policy-aware prediction applicable to any compatible `P22` prepare lane set.

Portability lock:
- `A2/B1` are default calibration examples, not hardcoded boundaries.
- tooling is input-contract driven (paths/globs/adapters), not run-id hardwired.
- lane identity is context-aware (`lane_context_key`, `lane_run_context_key`) to prevent cross-regime key collisions.

24G is not:
- an organism detector,
- a promotion lane,
- a replacement for execute closeout authority.

## 3. Predictor stack

### 3.1 P1 - Execute-behavior predictor (pre-execute)

Question:
- given a prepare run, what execute regime is most likely?

Targets:
- primary mechanistic target:
  - `sustained_single_episode`
  - `no_feedback_regime`
- secondary operational target:
  - strict class `2/2` vs `0/2`

Role:
- pre-execute forecast for execute-budget prioritization.

### 3.2 P2a - Pre-execute lead-priority scorer

Question:
- given prepare-side structure, which lanes are highest-value execute leads toward organism-like behavior?

Inputs:
- prepare-only features + context + optional matched comparator deltas.

Outputs:
- bounded lead-priority bands:
  - `strong_candidate`
  - `promising_but_conditional`
  - `narrow_microregime_only`
  - `recovery_candidate`
  - `poor_candidate`

Role:
- pre-execute ranking for budget allocation.

### 3.3 P2b - Post-execute organism-quality scorer

Question:
- after execute is observed, how organism-like is the completed lane under bounded criteria?

Inputs:
- prepare + execute-aligned evidence.

Role:
- retrospective quality characterization; not a pre-execute ranking authority.

## 4. Anti-leakage and mode boundaries

Leakage policy (hard):
1. `P1` and `P2a` training/inference predictors must be prepare-derived only.
2. execute-derived fields are allowed only for:
   - retrospective analysis,
   - scorer calibration,
   - post-hoc evaluation,
   - `P2b` scoring.
3. every artifact must declare `mode` explicitly:
   - `pre_execute_forecast` (`P1`, `P2a`), or
   - `post_execute_assessment` (`P2b`).
4. mixing execute-derived predictors into pre-execute mode is forbidden.

## 5. Input contract (general `P22` compatibility)

Required for feature extraction/application:
1. one or more prepare summary artifacts (`p22_j7_custom_family_source_summary_v1.json`) with per-case telemetry paths;
2. telemetry JSONL rows containing prepare-side fields needed for feature extraction;
3. parseable lane identity (`family`, `anchor`, `xi`, `z`, `rerun`) via:
   - canonical case-name parser, or
   - explicit parser adapter config (regex + field mapping).

Required for supervised training/evaluation:
1. execute labels via execute summaries and/or atlas-like lane-label artifacts;
2. deterministic join key between prepare features and labels.

Optional augmenters:
1. matched baseline-comparator deltas (for example `B - A2`);
2. atlas/taxonomy metadata for scoring/reporting.

Fallback mode:
- if labels are absent, tooling runs in inference-only mode and emits unlabeled predictions with confidence/coverage diagnostics.

Default source examples (`24F-A2/B1/C/D0`):
1. `outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
2. `outputs/p22/S24f-a2-execute-*/reports/p22_j7_custom_family_source_summary_v1.json`
3. `outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.json`
4. `outputs/p22/S24f-b1-r1-cell1-prepare-*-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
5. `outputs/p22/S24f-b1-r*-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r*_a2_execute_compare_v1.json`
6. `outputs/p22/S24f-c-19_12-policy-synthesis-2026-04-09-r1/reports/p24f_c_19_12_policy_synthesis_v1.json`
7. `outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.json`
8. optional delta: `outputs/p22/S24f-b1-r1-a2-prepare-geometry-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_prepare_geometry_compare_v1.json`

## 6. Labels and deterministic remapping

### 6.1 P1 labels (A2-first)

Primary label source:
- `lane_regime_class` collapsed to `{sustained_single_episode, no_feedback_regime}`.

Secondary label source:
- strict status collapsed to `{2/2, 0/2}`.

### 6.2 P2 source taxonomy classes

Source taxonomy classes are governed and multi-source (atlas + overlays), then deterministically remapped by objective mode.

Atlas/A2-native classes:
- `anchor_redistributed_positive`
- `narrow_carrier`
- `boundary_contact_suppressed`
- `residual_dark_near_threshold`
- `dead_flat_dark`
- `prepare_holdout`
- `viable_dark`

B1 transition classes:
- `b1_stable_positive`
- `b1_dark_to_positive`
- `b1_dark_to_partial`
- `b1_positive_to_partial`
- `b1_transition_other`
- `b1_persistent_dark`
- `b1_positive_to_dark`

C policy classes:
- `c_policy_promote_positive`
- `c_policy_null_positive`
- `c_policy_null_baseline`
- `c_policy_partial`
- `c_policy_unknown_baseline`
- `c_policy_null_dark`
- `c_policy_suppress_dark`

D0 tuple classes:
- `d0_requires_intervention_positive`
- `d0_requires_intervention_partial`
- `d0_requires_intervention_dark`
- `d0_resolved_positive`
- `d0_resolved_partial`
- `d0_resolved_dark`
- `d0_decision_unknown`

Labeling discipline:
- taxonomy classes are source classes, not direct truth labels unless explicitly remapped.
- remapping from source class -> score band must be deterministic and versioned.
- `P2` default objective mode is `broad_stability`.
- under `broad_stability`, `narrow_carrier` is penalized relative to `anchor_redistributed_positive`.
- standardized alternate objective mode:
  - `narrow_regime_discovery`
- alternative objective modes beyond standardized set are allowed only via versioned remapping/policy artifacts.

## 7. Training-data eligibility (v1 default)

`P1` v1 training inclusion policy:
1. include only lanes with deterministic primary labels:
   - `sustained_single_episode`
   - `no_feedback_regime`
2. exclude unresolved, `NA-context`, and non-primary cases by default.
3. inclusion of non-primary cases is allowed only if a deterministic collapse mapping is explicitly versioned.

`v1.x` lock:
- non-primary rows remain strict-excluded for `P1` training in all `v1.x` releases.

Policy artifact (required):
- `schema_id`: `p24g_training_inclusion_policy_v1`
- required fields:
  - inclusion classes,
  - exclusion classes,
  - collapse mapping (if any),
  - rationale,
  - policy version hash.

## 8. Feature surface and provenance

### 8.1 Feature partitions

Core raw prepare features (portable base):
- `prepare_first_exec_eligible_step`
- `prepare_exec_eligible_fraction`
- `prepare_late_decay_ratio`
- `prepare_oscillation_sign_changes_norm`
- `rb_vs_grad`, `gradC_rms`, `T_rb_rms`
- `C_mass`, `C_max`, `Rg_C`, `p2r_C`

Structural aggregate scores:
- support-shape metrics
- coupling-support metrics
- prepare-dynamics shift metrics

Context features:
- `family_id`
- `anchor_id`
- `homeostat_mode`

Optional comparator-delta features (current enrichment):
- matched `B - A2` prepare deltas per lane.

Base-vs-extension rule:
- base predictors (`P1`, `P2a`) must run without delta features;
- delta-aware extension is optional and layered on top.

### 8.2 Categorical handling lock

Encoding policy must be explicit and versioned:
- `family_id`, `anchor_id`, `homeostat_mode` encoding method (`one_hot` / interaction-expanded / grouped-model) is declared in model card.
- ad hoc encoding drift across runs is forbidden.

### 8.3 Feature provenance tags

Each feature entry must include metadata:
- `source_phase`: `prepare | execute | delta | atlas`
- `requires_baseline_match`: `true|false`
- `portable`: `true|false`
- `allowed_modes`: list of allowed inference modes.

## 9. Dataset products (explicit schema split)

Three dataset artifacts are required:
1. prepare-only feature dataset (valid for `P1`, `P2a`):
   - `schema_id`: `p24g_prepare_feature_dataset_v1`
2. prepare+delta feature dataset (valid for delta-aware extension):
   - `schema_id`: `p24g_prepare_delta_feature_dataset_v1`
3. prepare+execute assessment dataset (valid for `P2b` and retrospective evaluation):
   - `schema_id`: `p24g_prepare_execute_assessment_dataset_v1`

Identity and join integrity requirements:
- include `lane_context_key` and `lane_run_context_key` in dataset products;
- prevent dedupe/merge across differing `homeostat_mode` / `policy_cell` contexts;
- lane-level aggregation must be context-aware, not flat lane-key-only.

Misuse guard:
- `P1/P2a` tooling must reject assessment-only execute-derived fields in pre-execute mode.

## 10. Predictor task table

| Predictor | Allowed inputs | Target | Allowed use time | Forbidden use |
|---|---|---|---|---|
| `P1` | prepare-only + context (+ optional deltas) | execute regime (`sustained_single_episode` vs `no_feedback_regime`), strict `2/2` vs `0/2` | before execute | any execute-derived predictor field |
| `P2a` | prepare-only + context (+ optional deltas) | pre-execute lead-priority score band | before execute | execute persistence/onset-derived predictor fields |
| `P2b` | prepare + execute-aligned evidence | post-execute organism-quality score band | after execute | being used as sole pre-execute prioritization authority |

## 11. Modeling progression

### 11.1 Stage A (interpretable baseline)

Start with compact interpretable models:
- shallow tree (depth 2-3), and/or
- regularized logistic regression.

### 11.2 Stage B (family-aware extension)

Add family/anchor/homeostat-aware terms and interactions.

### 11.3 Stage C (delta-aware extension)

For comparator programs (for example B), use:
- raw prepare features,
- plus matched comparator deltas (`target - baseline`).

Goal:
- improve suppression/preservation/shift forecasting while preserving base-model portability.

## 12. Evaluation protocol and baselines

Primary scoring unit:
- lane-level (aggregate reruns first), with run-level metrics as secondary diagnostics.

Default split policy (must report all where sample permits):
1. grouped by `family`;
2. grouped by `anchor`;
3. grouped by `(family, anchor)`.

Constraint:
- random row-level split cannot be the only reported metric.

Minimum sample support rule:
1. every family-level or anchor-level claim must report `n_support`.
2. below configured minimum support, outputs must be labeled `bounded_small_sample`.
3. `bounded_small_sample` outputs cannot be used as sole batch-selection authority.

Required baselines:
1. random baseline;
2. family-only baseline;
3. anchor-only baseline;
4. family+anchor-only baseline;
5. readiness-only logistic baseline.

Calibration requirements (`P1` and `P2a`):
1. reliability bins/calibration curve artifact;
2. Brier score (or equivalent proper scoring metric);
3. calibration-by-family where sample permits.
4. calibration metrics must be reported both overall and by family where support permits.

Ranking utility requirements (`P2a`):
1. top-k hit rate;
2. precision@k;
3. recall@k;
4. regret vs oracle under budgeted execute selection;
5. budgeted selection utility summary.
6. ranking metrics must be reported both overall and by family where support permits.

Acceptance emphasis:
- decision usefulness versus baselines has higher priority than in-sample accuracy.

## 13. Uncertainty and distribution-shift safeguards

Every prediction artifact must include:
1. class probabilities/confidence;
2. uncertainty band or interval where applicable;
3. coverage notes;
4. out-of-support indicator.

Shift warning policy:
- emit `distribution_shift_warning=true` when any of the following holds:
  - feature values fall outside training support;
  - nearest-neighbor/support distance exceeds threshold;
  - family/anchor context is underrepresented in training data.

Trust boundary:
- flagged rows are advisory-only and must not be used as sole execute-prioritization authority.

## 14. Output governance requirements

All model cards and forecast artifacts must carry:
1. mode declaration (`pre_execute_forecast` vs `post_execute_assessment`);
2. leakage-compliance declaration;
3. support declaration (`n_support`, boundedness flags, shift flags);
4. scope statement:
   - predictions are bounded surrogates,
   - predictions are not authority,
   - execute closeout remains authoritative.

## 15. Immediate B1 use policy

First bounded use:
1. train `P1` + `P2a` on the active governed supervision surface (default now whole-set `A2+B1+C+D0`; A2-only allowed for constrained backtests);
2. apply to B1 `R1` prepare rows (`cell1`);
3. inspect anchor-clustered shifts;
4. prioritize highest-value early execute lanes.

Current evidence note:
- current evidence suggests likely first emphasis on `anchorb`, subject to predictor output and shift diagnostics.

Generalization note:
- the same apply pipeline accepts any `P22` prepare summary set that satisfies the input contract.

## 16. Planned tooling surfaces

Planned scripts:
1. `experiments/scripts/p24f_predictive_build_feature_dataset.py`
2. `experiments/scripts/p24f_predictive_train_execute_behavior_predictor.py`
3. `experiments/scripts/p24f_predictive_train_organism_lead_scorer.py`
4. `experiments/scripts/p24f_predictive_apply_prepare.py`
5. `experiments/scripts/p24f_predictive_phase2_diagnostics.py`
6. `experiments/scripts/p24f_predictive_compare_p1_p2_combination.py`
7. `experiments/scripts/p24f_predictive_phase3_validate_scorer.py`
8. `experiments/scripts/p24f_predictive_phase4_validate_against_execute.py`

CLI contract (all scripts):
- source selection by `--prepare-summary-glob`, `--execute-summary-glob`, `--atlas-json`, `--delta-json`;
- explicit `--mode pre_execute_forecast|post_execute_assessment|evaluate`;
- explicit parser adapter for non-canonical naming via `--case-name-parser-config`.
- apply-time stability knobs:
  - `--stability-trials`
  - `--stability-noise-sigma-fraction`
  - `--stability-core-threshold`
  - `--stability-random-seed`

Portable-core vs enrichment requirement:
- each model card and run report must include two explicit subsections:
  1. `portable_core`
  2. `current_calibration_enrichments`

## 17. Policy artifacts and versioning

The following policy artifacts are required and versioned:
1. taxonomy-to-score mapping:
   - `schema_id`: `p24g_p2_taxonomy_to_score_mapping_v1`
2. shift-warning threshold policy:
   - `schema_id`: `p24g_shift_warning_threshold_policy_v1`
3. categorical encoding policy:
   - `schema_id`: `p24g_categorical_encoding_policy_v1`
4. training inclusion policy:
   - `schema_id`: `p24g_training_inclusion_policy_v1`
5. probability-to-band mapping policy (`P2a/P2b`):
   - `schema_id`: `p24g_probability_to_band_mapping_policy_v1`

All model artifacts must record active policy ids and policy content hashes.

## 18. Governance defaults (locked)

1. Fail-closed default:
   - missing required inputs hard-fail by default.
   - optional override: `--allow-partial-inputs true` (must be explicit and logged).
2. Non-canonical naming:
   - explicit parser config is required.
   - best-effort heuristic parsing is disabled by default.
3. Shift policy default:
   - default threshold profile is `strict`.
   - optional CLI override is allowed but must be explicitly logged in artifacts.
4. `P1` training inclusion default:
   - `v1.x` keeps non-primary rows strict-excluded by default.
5. `P2` objective default:
   - `broad_stability` is the default objective mode.
   - under this mode, `narrow_carrier` is penalized relative to broad-carrier positives.
6. standardized secondary `P2` objective:
   - `narrow_regime_discovery` is allowed and policy-governed in `v1.1+`.

## 19. v1 execution plan (historical baseline)

1. Build prepare-only A2 feature dataset.
2. Train `P1` on A2 primary deterministic labels.
3. Build deterministic `P2a` score mapping from source taxonomy classes.
4. Evaluate with lane-level grouped splits, calibration artifacts, and ranking utility metrics.
5. Apply predictors to `B1 R1 cell1` prepare rows.
6. Emit forecast artifact that must include:
   - top-ranked lanes,
   - confidence/probability,
   - shift flag per lane,
   - explicit recommended first execute subset size,
   - recommended first execute subset membership.

## 19A. Current design and capabilities lock (implemented)

Current implemented capability surface (supersedes the historical v1 baseline where different):
1. supervision surface:
   - whole-set multi-source assessment (`A2 + B1 + C + D0`) with deterministic overlay priority.
2. identity/join design:
   - context-aware keys (`lane_context_key`, `lane_run_context_key`) and context-aware lane aggregation.
3. predictor design:
   - `P1` supports context-aware encoded features (family/anchor/homeostat + interactions where configured).
   - `P2a` supports both objective modes:
     - `broad_stability`
     - `narrow_regime_discovery`
4. apply design:
   - bounded bridge scoring with policy-traced blend,
   - strict supported vs advisory partition,
   - manual-review tranche contract,
   - stability-aware selected subset tiering:
     - `stable_core_selected`
     - `unstable_fringe_selected`
5. evaluation/validation design:
   - execute-side validator includes tiered realized-hit reporting for:
     - supported high-score,
     - advisory-only high-score,
     - stable core selected,
     - unstable fringe selected,
     - manual-review tranche.
6. compatibility lock:
   - Phase-4 apply supports whole-set selected model types:
     - `P1`: sklearn logistic (context-aware coefficient surface)
     - `P2a`: sklearn tree and sklearn multinomial logistic.

## 20. Open decisions (pending lock)

1. For `v2`, under what trigger criteria should `P1` admit non-primary rows via deterministic collapse mapping?
2. Beyond standardized `broad_stability` and `narrow_regime_discovery`, which additional `P2` objective modes (if any) should be standardized?
3. What minimum stability thresholds should gate automatic subset authority per mode (`stable_core_selected` policy)?

## 21. 24G implementation plan (historical phased baseline)

### Phase 0 - lock inputs and policies

Goal:
- freeze the minimum contracts needed before coding and prevent silent drift.

Work:
1. materialize the required policy artifacts:
   - `p24g_training_inclusion_policy_v1`
   - `p24g_p2_taxonomy_to_score_mapping_v1`
   - `p24g_shift_warning_threshold_policy_v1`
   - `p24g_categorical_encoding_policy_v1`
   - `p24g_probability_to_band_mapping_policy_v1`
2. confirm `v1.x` inclusion rule:
   - `P1` uses only deterministic primary rows.
3. confirm `P2` default objective:
   - `broad_stability`.
4. define the exact lane join key:
   - `family, anchor, xi, z, rerun`.
5. confirm parser policy:
   - canonical parser first,
   - explicit parser config required for non-canonical names.

Deliverables:
- all five policy JSONs
- one short MD lock note with hashes and active policy ids

Exit criteria:
- all policy files exist
- each policy has schema id, version, rationale, content hash
- no unresolved default remains for `v1`

### Phase 1 - feature dataset builder

Goal:
- build the three governed dataset products from A2/B1 artifacts.

Work:
1. implement:
   - `experiments/scripts/p24f_predictive_build_feature_dataset.py`
2. support output modes:
   - prepare-only dataset
   - prepare+delta dataset
   - prepare+execute assessment dataset
3. extract:
   - raw prepare features
   - aggregate structural scores
   - context fields
   - provenance tags
4. enforce misuse guards:
   - no execute-derived fields in pre-execute datasets
   - fail closed on missing required inputs
5. emit JSON/JSONL + MD summary.

Checklist:
- parser resolves all A2 lane ids correctly
- rerun aggregation rules are explicit
- provenance tags exist for every feature
- `portable_core` vs `current_calibration_enrichments` are separated
- feature counts and missingness are reported

Exit criteria:
- `p24g_prepare_feature_dataset_v1` materialized from A2
- `p24g_prepare_delta_feature_dataset_v1` materialized for B1-vs-A2 where available
- `p24g_prepare_execute_assessment_dataset_v1` materialized from A2
- all datasets pass schema/integrity checks
- no unlabeled row is silently included in supervised training sets

### Phase 2 - P1 execute-behavior predictor

Goal:
- train the first pre-execute regime predictor on A2 primary rows.

Work:
1. implement:
   - `experiments/scripts/p24f_predictive_train_execute_behavior_predictor.py`
2. train baseline models:
   - shallow tree
   - regularized logistic regression
3. targets:
   - primary: `sustained_single_episode` vs `no_feedback_regime`
   - secondary: `2/2` vs `0/2`
4. use lane-level training rows only
5. evaluation:
   - grouped by family
   - grouped by anchor
   - grouped by `(family, anchor)` where possible
6. baselines:
   - random
   - family-only
   - anchor-only
   - family+anchor-only
   - readiness-only logistic

Checklist:
- only `v1`-eligible rows included
- no execute-derived predictors enter model
- calibration artifact emitted
- `n_support` reported everywhere
- small-sample outputs flagged
- best model chosen by decision usefulness, not only in-sample fit

Exit criteria:
- model card JSON/MD exists
- grouped evaluation exists
- calibration artifact exists
- predictor beats readiness-only and trivial baselines on at least one meaningful grouped setting
- no leakage violation detected

### Phase 3 - P2a pre-execute lead-priority scorer

Goal:
- build the first budget-allocation scorer for candidate execute lanes.

Work:
1. implement:
   - `experiments/scripts/p24f_predictive_train_organism_lead_scorer.py`
2. use deterministic remap from atlas classes to score bands
3. default objective:
   - `broad_stability`
4. train or calibrate a ranking/scoring model on prepare-only data
5. evaluate:
   - top-k hit rate
   - precision@k
   - recall@k
   - regret vs oracle
   - budgeted selection utility
6. report overall and by family where support permits.

Checklist:
- taxonomy-to-score mapping artifact is recorded
- `narrow_carrier` penalty follows default objective
- no execute-derived predictors used
- score-band mapping is versioned and reproducible
- output includes confidence and boundedness flags

Exit criteria:
- scorer card JSON/MD exists
- ranking metrics exist overall and by family where possible
- scorer improves over family-only and family+anchor-only ranking baselines
- score-band outputs are calibrated enough to separate at least high vs low priority subsets meaningfully

### Phase 4 - B1 application forecast

Goal:
- apply `P1` and `P2a` to `B1 R1 cell1` prepare rows and produce the first governed recommendation.

Work:
1. implement:
   - `experiments/scripts/p24f_predictive_apply_prepare.py`
2. apply trained A2 predictors to B1 prepare rows
3. ingest optional A2->B delta features if present
4. emit per-lane:
   - predicted execute regime
   - lead-priority band
   - confidence
   - shift warning
   - support status
5. emit recommended first execute subset:
   - explicit size
   - explicit membership
   - rationale summary

Checklist:
- forecast mode is explicitly `pre_execute_forecast`
- shift-warning thresholds come from versioned policy
- out-of-support rows are flagged
- no flagged row is treated as sole authority
- anchor-clustered summary is included
- recommended subset is traceable back to scores and flags

Exit criteria:
- B1 forecast JSON/MD exists
- every lane has probability/confidence + shift flag
- explicit first execute subset size and membership are emitted
- recommendation can be explained in terms of model outputs and policy ids
- current evidence note about likely `anchorb` emphasis is either confirmed or explicitly contradicted by predictor output, not left implicit

### Phase 5 - post-application review

Goal:
- decide whether predictor output is good enough to guide B execute spend.

Work:
1. review forecast artifact
2. compare:
   - high-ranked lanes
   - low-ranked lanes
   - shift-flagged lanes
3. record whether first B execute subset is authorized from predictor output
4. record whether additional calibration is needed before broader use

Checklist:
- recommendation is not dominated by flagged out-of-support rows
- high-priority subset is not trivially identical to family-only baseline
- predictor rationale is interpretable
- subset size is operationally reasonable

Exit criteria:
- one short decision note exists:
  - `predictor_usable_for_B1_subset = yes/no`
  - if yes, exact first subset authorized
  - if no, exact failure reason and remediation path

## 22. Implementation checklist

Status snapshot (as of 2026-04-08):
- Phases 0-4 implemented and validated.
- Phase 5 decision-note recording remains pending.

### Spec / governance

- [x] all required policy artifacts exist
- [x] active policy ids and hashes recorded
- [x] parser policy locked and implemented
- [x] fail-closed behavior implemented
- [x] mode declarations enforced

### Data

- [x] A2 prepare-only dataset built
- [x] A2 assessment dataset built
- [x] B1 delta dataset built where available
- [x] lane join key validated
- [x] provenance tags present for all features
- [x] no leakage fields in pre-execute datasets

### P1

- [x] deterministic `v1` training inclusion enforced
- [x] baseline models trained
- [x] grouped evaluation reported
- [x] calibration reported
- [x] baseline comparisons reported
- [x] model card emitted

### P2a

- [x] taxonomy-to-score mapping implemented
- [x] broad-stability default enforced
- [x] ranking metrics reported
- [x] score-band mapping versioned
- [x] scorer card emitted

### B1 apply

- [x] B1 prepare rows scored
- [x] confidence and shift flags emitted
- [x] anchor summary emitted
- [x] explicit recommended subset size emitted
- [x] explicit recommended subset membership emitted

### Review

- [ ] usability note recorded
- [ ] first execute subset authorized or blocked
- [ ] next action recorded

## 23. Exit criteria

### Minimum exit for "24G v1 implemented"

All of the following must be true:
1. policy layer complete
2. three dataset products materialized
3. `P1` trained and evaluated with grouped splits and calibration
4. `P2a` trained/calibrated with ranking metrics
5. B1 forecast artifact emitted with:
   - probabilities
   - score bands
   - shift flags
   - recommended subset size
   - recommended subset membership
6. one governance note records whether predictor-guided B1 execute selection is approved.

### Strong exit for "24G v1 usable for B selection"

In addition to the minimum exit:
1. `P1` and `P2a` both beat trivial baselines in decision-useful ways
2. calibration is acceptable overall and not clearly broken in major family groups
3. recommended B1 subset is not dominated by out-of-support warnings
4. recommendation is interpretable and stable enough to justify first execute spend

### Fail exit

Stop and revise before using for B selection if any of these occur:
1. leakage or dataset misuse detected
2. grouped performance collapses while random-split metrics look good
3. calibration is poor enough that scores are not actionable
4. predictor recommendations are mostly shift-flagged
5. family-only or readiness-only baselines perform as well as the full model
6. recommended subset cannot be justified transparently from scores + policy rules

## 24. Reproducible Implementation Runbook (exact commands)

This section records the exact command flow used to implement 24G Phase 0-4 artifacts in this repository. It is intentionally deterministic and policy-pinned so the same outputs can be regenerated later.

General execution context:
1. run from the repository root
2. use project venv python:
   - `./venv/bin/python`
3. use strict governance defaults unless explicitly overridden:
   - fail-closed inputs
   - `shift_profile=strict`
   - no execute-field leakage in pre-execute mode

### 24.1 Phase 0: policy lock and validation

Implementation detail / reasoning:
1. freeze decision surfaces before coding (`inclusion`, `taxonomy remap`, `shift`, `encoding`, `probability-to-band`) so downstream scripts cannot drift silently.
2. verify every policy has `schema_id`, `policy_id`, version metadata, and stable content hash.

Commands:

```bash
ls -la experiments/policies/p24g
cat experiments/policies/p24g/p24g_phase0_policy_lock_note_v1.md
cat experiments/policies/p24g/p24g_phase0_validation_report_v1.md
```

Primary outputs:
1. `experiments/policies/p24g/p24g_training_inclusion_policy_v1.json`
2. `experiments/policies/p24g/p24g_p2_taxonomy_to_score_mapping_v1.json`
3. `experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json`
4. `experiments/policies/p24g/p24g_categorical_encoding_policy_v1.json`
5. `experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json`
6. `experiments/policies/p24g/p24g_phase0_policy_lock_note_v1.md`
7. `experiments/policies/p24g/p24g_phase0_validation_report_v1.md`

### 24.2 Phase 1: governed dataset build

Implementation detail / reasoning:
1. build all three schema-separated products (`prepare`, `prepare+delta`, `prepare+execute_assessment`) from one governed entrypoint.
2. keep anti-leakage boundaries explicit by mode and validate joins/provenance.

Build command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_build_feature_dataset.py \
  --mode all \
  --prepare-summary-glob 'outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --delta-prepare-summary-glob 'outputs/p22/S24f-b1-r1-cell1-prepare-*-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --atlas-json outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.json \
  --delta-json outputs/p22/S24f-b1-r1-a2-prepare-geometry-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_prepare_geometry_compare_v1.json \
  --shift-profile strict \
  --out-root outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1 \
  --allow-overwrite
```

Validation command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_validate_feature_datasets.py \
  --dataset-root outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1 \
  --expected-a2-run-rows 216 \
  --expected-p1-eligible 148 \
  --expected-p1-excluded 68 \
  --expected-execute-lane-2of2 14 \
  --expected-execute-lane-0of2 60 \
  --simulate-forbidden-injection
```

Primary outputs:
1. `outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json`
2. `outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1/reports/p24g_prepare_delta_feature_dataset_v1.json`
3. `outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1/reports/p24g_prepare_execute_assessment_dataset_v1.json`
4. `outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1/reports/p24g_phase1_dataset_validation_v1.json`

### 24.3 Phase 2: P1 execute-behavior predictor

Implementation detail / reasoning:
1. use deterministic `v1` inclusion only.
2. train interpretable/baseline-comparable models under grouped evaluation.
3. keep calibration + threshold behavior explicit because this is a decision-support predictor.

Training command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_train_execute_behavior_predictor.py \
  --dataset-json outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1/reports/p24g_prepare_execute_assessment_dataset_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --encoding-policy experiments/policies/p24g/p24g_categorical_encoding_policy_v1.json \
  --training-inclusion-policy experiments/policies/p24g/p24g_training_inclusion_policy_v1.json \
  --probability-band-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --shift-profile strict \
  --l2 0.1 \
  --random-seed 13 \
  --out-root outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2 \
  --allow-overwrite
```

Diagnostics command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase2_diagnostics.py \
  --model-card-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --grouped-eval-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_grouped_eval_v1.json \
  --training-rows-jsonl outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --probability-band-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --axis family_anchor \
  --target-id p1_regime_sustained_vs_dark \
  --thresholds 0.45,0.5,0.55,0.6 \
  --topk 4,6,8,12 \
  --compare-models logistic_core_balanced,readiness_logistic,readiness_logistic_balanced,logistic_core,logistic_familyaware,logistic_familyaware_balanced,tree_core \
  --out-root outputs/p22/S24g-phase2-diagnostics-smoke-2026-04-08-r2 \
  --allow-overwrite
```

Primary outputs:
1. `outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_v1.json`
2. `outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_grouped_eval_v1.json`
3. `outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_calibration_v1.json`
4. `outputs/p22/S24g-phase2-diagnostics-smoke-2026-04-08-r2/reports/p24g_phase2_p1_diagnostics_v1.json`

### 24.4 Phase 3: P2a lead-priority scorer + bridge validation

Implementation detail / reasoning:
1. remap taxonomy deterministically via policy.
2. enforce strict holdout exclusion and standalone-authority guard.
3. compare blended `P1+P2a` utility to avoid over-promoting either component.

Training command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_train_organism_lead_scorer.py \
  --dataset-json outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1/reports/p24g_prepare_execute_assessment_dataset_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --encoding-policy experiments/policies/p24g/p24g_categorical_encoding_policy_v1.json \
  --probability-band-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --p2-mapping-policy experiments/policies/p24g/p24g_p2_taxonomy_to_score_mapping_v1.json \
  --shift-profile strict \
  --random-seed 17 \
  --topk 4,6,8,12 \
  --out-root outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3 \
  --allow-overwrite
```

Combination command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_compare_p1_p2_combination.py \
  --p1-model-card-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-grouped-eval-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_grouped_eval_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_v1.json \
  --p2-grouped-eval-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_grouped_eval_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --axis family_anchor \
  --k-values 4,6,8,12 \
  --weight-grid-step 0.05 \
  --normalize minmax \
  --objective-weights 0.35,0.35,0.30 \
  --out-root outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3 \
  --allow-overwrite
```

Validation command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase3_validate_scorer.py \
  --model-card-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_v1.json \
  --grouped-eval-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_grouped_eval_v1.json \
  --model-bundle-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --training-rows-jsonl outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --excluded-rows-jsonl outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_excluded_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3/reports/p24g_p1_p2_combination_compare_v1.json \
  --p2-mapping-policy experiments/policies/p24g/p24g_p2_taxonomy_to_score_mapping_v1.json \
  --probability-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --axis family_anchor \
  --k-values 4,6,8,12 \
  --out-root outputs/p22/S24g-phase3-validation-smoke-2026-04-08-r3 \
  --allow-overwrite
```

Primary outputs:
1. `outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_v1.json`
2. `outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3/reports/p24g_p1_p2_combination_compare_v1.json`
3. `outputs/p22/S24g-phase3-validation-smoke-2026-04-08-r3/reports/p24g_phase3_validation_v1.json`

### 24.5 Phase 4: B1 R1 cell1 apply forecast

Implementation detail / reasoning:
1. build scoped B1 prepare dataset first, then apply predictors.
2. enforce strict shift override (`high score` can still be `advisory-only`).
3. emit both:
   - governed subset recommendation artifact, and
   - full-forecast artifact listing all lanes with complete score vectors.

B1 prepare dataset command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_build_feature_dataset.py \
  --mode prepare \
  --prepare-summary-glob 'outputs/p22/S24f-b1-r1-cell1-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --prepare-summary-glob 'outputs/p22/S24f-b1-r1-cell1-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --prepare-summary-glob 'outputs/p22/S24f-b1-r1-cell1-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --default-homeostat-mode off \
  --shift-profile strict \
  --out-root outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1 \
  --allow-overwrite
```

Apply command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_apply_prepare.py \
  --target-prepare-dataset-json outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json \
  --target-prepare-lane-rows-jsonl outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl \
  --p1-model-card-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-model-bundle-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_model_bundle_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_v1.json \
  --p2-model-bundle-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3/reports/p24g_p1_p2_combination_compare_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --probability-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --shift-profile strict \
  --out-root outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3 \
  --allow-overwrite
```

Primary outputs:
1. `outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/p24g_phase4_prepare_apply_forecast_v1.json`
2. `outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/p24g_phase4_prepare_apply_rows_v1.jsonl`
3. `outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/p24g_phase4_prepare_full_forecast_v1.json`
4. `outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/p24g_phase4_prepare_full_forecast_v1.csv`

### 24.6 Post-hoc validation against realized execute outcomes

Implementation detail / reasoning:
1. join full Phase-4 forecast rows with realized B1 execute lane outcomes.
2. quantify prediction-to-outcome agreement at lane level (coverage, confusion, top-k behavior).
3. keep comparison auditable with a full joined rows artifact.

Validation command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase4_validate_against_execute.py \
  --forecast-json outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/p24g_phase4_prepare_apply_forecast_v1.json \
  --forecast-rows-jsonl outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/p24g_phase4_prepare_apply_rows_v1.jsonl \
  --execute-compare-json outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json \
  --k-values 4,6,8,12 \
  --out-root outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r1 \
  --allow-overwrite
```

Primary outputs:
1. `outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_v1.json`
2. `outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_rows_v1.jsonl`
3. `outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_v1.md`

### 24.7 Current stopping point and remaining step

Implemented through Phase 4 plus post-hoc validation:
1. full governed forecast exists (subset + all-lanes full score table).
2. strict shift override is encoded and auditable per lane.

Remaining for full Section 22 completion:
1. Phase 5 decision note artifact to record:
   - `predictor_usable_for_B1_subset = yes/no`
   - authorization/blocked state for first subset
   - explicit next action

### 24.8 Realized execute validation command and observed results

Executed command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase4_validate_against_execute.py \
  --forecast-json outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/p24g_phase4_prepare_apply_forecast_v1.json \
  --forecast-rows-jsonl outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/p24g_phase4_prepare_apply_rows_v1.jsonl \
  --execute-compare-json outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json \
  --k-values 4,6,8,12 \
  --out-root outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r1 \
  --allow-overwrite
```

Observed run output:
- `joined_rows=27`
- `p1_confusion={tp:18, tn:0, fp:0, fn:9}` at threshold `0.55`
- findings: `p1_false_negatives_present_at_operational_threshold`

Observed validation summary (from generated artifact):
1. coverage:
   - forecast rows: `27`
   - actual rows: `27`
   - joined rows: `27`
   - forecast-only lanes: `0`
   - actual-only lanes: `0`
2. P1 classification:
   - accuracy: `0.6667`
   - precision: `1.0000`
   - recall: `0.6667`
   - F1: `0.8000`
   - Brier: `0.269661`
3. ranking outcomes:
   - top-4 precision@k: `1.0000`
   - top-6 precision@k: `1.0000`
   - top-8 precision@k: `1.0000`
   - top-12 precision@k: `1.0000`
4. recommended subset realized outcome:
   - subset size: `4`
   - subset actual positive rate: `1.0000`
5. anchor-level realized outcomes:
   - `anchora`: `9/9` positive, shift warnings `0`, selected `4`
   - `anchorb`: `9/9` positive, shift warnings `9`, selected `0`
   - `anchorc`: `9/9` positive, shift warnings `9`, selected `0`

Recorded artifacts:
1. `outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_v1.json`
2. `outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_rows_v1.jsonl`
3. `outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_v1.md`

### 24.9 Manual-review tranche contract + tiered realized-hit reporting

Implementation additions:
1. `manual_review_execute_tranche` policy contract added to:
   - `experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json`
2. `p24f_predictive_apply_prepare.py` now emits:
   - `manual_review_tranche_membership`
   - `manual_review_tranche_rank`
   - `manual_review_tranche_reason`
   - top-level `manual_review_execute_tranche` summary block (bounded, non-authoritative).
3. `p24f_predictive_phase4_validate_against_execute.py` now emits:
   - `realized_hit_rate_supported_high_score`
   - `realized_hit_rate_advisory_only_high_score`
   - `n_supported_high_score`
   - `n_advisory_high_score`
   - `realized_hit_rate_manual_review_tranche`
   - `n_manual_review_tranche`.

Re-run commands used:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_apply_prepare.py \
  --target-prepare-dataset-json outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json \
  --target-prepare-lane-rows-jsonl outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl \
  --p1-model-card-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-model-bundle-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_model_bundle_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_v1.json \
  --p2-model-bundle-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3/reports/p24g_p1_p2_combination_compare_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --probability-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --shift-profile strict \
  --out-root outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r4 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase4_validate_against_execute.py \
  --forecast-json outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r4/reports/p24g_phase4_prepare_apply_forecast_v1.json \
  --forecast-rows-jsonl outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r4/reports/p24g_phase4_prepare_apply_rows_v1.jsonl \
  --execute-compare-json outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json \
  --k-values 4,6,8,12 \
  --out-root outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r2 \
  --allow-overwrite
```

Observed results from new tiered reporting:
1. `n_supported_high_score=9`, `realized_hit_rate_supported_high_score=1.0`
2. `n_advisory_high_score=9`, `realized_hit_rate_advisory_only_high_score=1.0`
3. `n_manual_review_tranche=3`, `realized_hit_rate_manual_review_tranche=1.0`

### 24.10 R2 iii1 pre-execute forecast record (pending execute validation)

Scope:
1. target dispatch run: `R2-iii1`
2. inputs: three prepare summaries
   - `outputs/p22/S24f-b1-r2-iii1-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
   - `outputs/p22/S24f-b1-r2-iii1-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
   - `outputs/p22/S24f-b1-r2-iii1-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`

Commands executed:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_build_feature_dataset.py \
  --mode prepare \
  --prepare-summary-glob outputs/p22/S24f-b1-r2-iii1-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json \
  --prepare-summary-glob outputs/p22/S24f-b1-r2-iii1-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json \
  --prepare-summary-glob outputs/p22/S24f-b1-r2-iii1-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json \
  --default-homeostat-mode off \
  --shift-profile strict \
  --out-root outputs/p22/S24g-phase4-b1-r2-iii1-prepare-dataset-2026-04-08-r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_apply_prepare.py \
  --target-prepare-dataset-json outputs/p22/S24g-phase4-b1-r2-iii1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json \
  --target-prepare-lane-rows-jsonl outputs/p22/S24g-phase4-b1-r2-iii1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl \
  --p1-model-card-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-model-bundle-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_model_bundle_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_v1.json \
  --p2-model-bundle-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3/reports/p24g_p1_p2_combination_compare_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --probability-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --shift-profile strict \
  --target-program 24F-B1 \
  --target-dispatch-run R2-iii1 \
  --out-root outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r1 \
  --allow-overwrite
```

Observed forecast summary:
1. dataset: `run_rows=10`, `lane_rows=5`
2. apply: `rows_scored=5`
3. `high_score_total=0`
4. `selected_subset_count=0`
5. `manual_review_tranche_count=0`
6. partition note: all 5 lanes are `low_score_or_noneligible` under current strict policy and thresholds.

Recorded artifacts:
1. `outputs/p22/S24g-phase4-b1-r2-iii1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json`
2. `outputs/p22/S24g-phase4-b1-r2-iii1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl`
3. `outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r1/reports/p24g_phase4_prepare_apply_forecast_v1.json`
4. `outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r1/reports/p24g_phase4_prepare_apply_rows_v1.jsonl`
5. `outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r1/reports/p24g_phase4_prepare_full_forecast_v1.json`
6. `outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r1/reports/p24g_phase4_prepare_full_forecast_v1.csv`

Validation status:
1. superseded by Section `24.11` after execute rows became available.

### 24.11 R2 iii1 execute-side validation (prediction vs realized execute)

Implementation additions used for this validation:
1. `experiments/scripts/p24f_b1_r2_a2_execute_compare.py`
   - builds `R2-iii1` A2->B1 execute compare artifact in the same lane-row schema family used by Phase-4 validator.
2. `experiments/scripts/p24f_predictive_phase4_validate_against_execute.py`
   - added `--family-id` to support non-`cell1` forecasts (`iii1` here).

Commands executed:

```bash
./venv/bin/python experiments/scripts/p24f_b1_r2_a2_execute_compare.py \
  --out-dir outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase4_validate_against_execute.py \
  --forecast-json outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r1/reports/p24g_phase4_prepare_apply_forecast_v1.json \
  --forecast-rows-jsonl outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r1/reports/p24g_phase4_prepare_apply_rows_v1.jsonl \
  --execute-compare-json outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.json \
  --family-id iii1 \
  --k-values 1,2,3,4,5 \
  --out-root outputs/p22/S24g-phase4-validate-against-execute-r2-iii1-2026-04-08-r1 \
  --allow-overwrite
```

Observed execute compare summary (`R2 iii1`):
1. coverage: `run_rows=10`, `lane_rows=5`, `pass_basic_total=10`, parser failures `0`
2. B1 strict status total: `2/2: 5`
3. A2->B1 transitions: `0/2->2/2: 4`, `2/2->2/2: 1`
4. checks: `all_pass=true`

Observed prediction-vs-actual validation summary:
1. coverage:
   - forecast rows: `5`
   - actual rows: `5`
   - joined rows: `5`
2. P1 thresholded classification at `0.55`:
   - confusion: `tp=0, tn=0, fp=0, fn=5`
   - accuracy: `0.0000`
   - recall: `0.0000`
   - Brier: `0.853301`
3. subset/tier outcomes under current strict policy:
   - selected subset size: `0`
   - realized hit rate supported-high: `0.0` (`n=0`)
   - realized hit rate advisory-high: `0.0` (`n=0`)
   - manual-review tranche: `n=0`
4. top-k ranking diagnostics:
   - precision@1..5: all `1.0` (bounded note: all realized outcomes are positive in this set).

Interpretation boundary:
1. this validation confirms mismatch for thresholded pre-execute positivity calls on `R2 iii1` under current `P1/P2a` gates.
2. because realized outcomes are uniformly positive (`5/5`), top-k precision is non-discriminative and cannot be used as evidence of ranking quality on this slice.

Recorded artifacts:
1. `outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.json`
2. `outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.md`
3. `outputs/p22/S24g-phase4-validate-against-execute-r2-iii1-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_v1.json`
4. `outputs/p22/S24g-phase4-validate-against-execute-r2-iii1-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_rows_v1.jsonl`
5. `outputs/p22/S24g-phase4-validate-against-execute-r2-iii1-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_v1.md`

### 24.12 24G v1.1 hardening after R2 iii1 counterexample

Implementation changes:
1. objective mode switch for `P2a`:
   - `experiments/policies/p24g/p24g_p2_taxonomy_to_score_mapping_v1.json`
     - added `supported_objective_modes: [broad_stability, narrow_regime_discovery]`
     - added deterministic taxonomy remap rows for `narrow_regime_discovery`.
   - `experiments/scripts/p24f_predictive_train_organism_lead_scorer.py`
     - added `--objective-mode` (`policy_default` or explicit mode)
     - target ids now objective-specific (`p2a_score_band_<mode>`, `p2a_score_value_<mode>`).
2. discovery fallback tranche:
   - `experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json`
     - added `manual_review_execute_tranche.discovery_fallback` contract
     - includes historically narrow family lock (`historically_narrow_family_ids: [iii1]`).
   - `experiments/scripts/p24f_predictive_apply_prepare.py`
     - added fallback tranche selection when advisory-high partition is empty
     - emits `manual_review_tranche_source` and fallback usage counts.
3. counterexample diagnostics:
   - `experiments/scripts/p24f_predictive_phase4_validate_against_execute.py`
     - added `counterexample_diagnostics` block
     - adds explicit finding:
       - `all_positive_realized_slice_with_zero_selected_subset_counterexample`.

Smoke command (objective switch operational check):

```bash
./venv/bin/python experiments/scripts/p24f_predictive_train_organism_lead_scorer.py \
  --dataset-json outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1/reports/p24g_prepare_execute_assessment_dataset_v1.json \
  --objective-mode narrow_regime_discovery \
  --shift-profile strict \
  --out-root outputs/p22/S24g-phase3-organism-lead-train-narrow-discovery-2026-04-08-r1 \
  --allow-overwrite
```

Observed: training completed (`eligible_lane_rows=74`, selected model `tree_core`).

R2 iii1 apply + re-validation under v1.1 contracts:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_apply_prepare.py \
  --target-prepare-dataset-json outputs/p22/S24g-phase4-b1-r2-iii1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json \
  --target-prepare-lane-rows-jsonl outputs/p22/S24g-phase4-b1-r2-iii1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl \
  --p1-model-card-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-model-bundle-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_model_bundle_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_v1.json \
  --p2-model-bundle-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3/reports/p24g_p1_p2_combination_compare_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --probability-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --shift-profile strict \
  --target-program 24F-B1 \
  --target-dispatch-run R2-iii1 \
  --out-root outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r3 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase4_validate_against_execute.py \
  --forecast-json outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r3/reports/p24g_phase4_prepare_apply_forecast_v1.json \
  --forecast-rows-jsonl outputs/p22/S24g-phase4-apply-b1-r2-iii1-2026-04-08-r3/reports/p24g_phase4_prepare_apply_rows_v1.jsonl \
  --execute-compare-json outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.json \
  --family-id iii1 \
  --k-values 1,2,3,4,5 \
  --out-root outputs/p22/S24g-phase4-validate-against-execute-r2-iii1-2026-04-08-r2 \
  --allow-overwrite
```

Observed v1.1 outcome on `R2 iii1`:
1. supported subset remains empty (`selected_subset_count=0`)
2. discovery fallback tranche now non-empty:
   - `manual_review_selected_count=1`
   - `manual_review_selection_source=discovery_fallback`
3. realized tranche hit:
   - `n_manual_review_tranche=1`
   - `realized_hit_rate_manual_review_tranche=1.0`
4. thresholded `P1` still blind on this slice (`tp=0, fn=5`), and counterexample finding is explicit:
   - `all_positive_realized_slice_with_zero_selected_subset_counterexample`.

Bounded interpretation:
1. v1.1 does not resolve thresholded positivity blindness on `R2 iii1`.
2. v1.1 adds governed discovery sensitivity (manual-only fallback tranche) so the bridge no longer fully suppresses this family-expansion slice.

### 24.13 R3 z2c pre-execute forecast record (anchors a/c currently available)

Scope:
1. target dispatch run: `R3-z2c`
2. currently available prepare summaries:
   - `outputs/p22/S24f-b1-r3-z2c-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
   - `outputs/p22/S24f-b1-r3-z2c-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`

Commands executed:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_build_feature_dataset.py \
  --mode prepare \
  --prepare-summary-glob outputs/p22/S24f-b1-r3-z2c-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json \
  --prepare-summary-glob outputs/p22/S24f-b1-r3-z2c-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json \
  --default-homeostat-mode off \
  --shift-profile strict \
  --out-root outputs/p22/S24g-phase4-b1-r3-z2c-prepare-dataset-2026-04-08-r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_apply_prepare.py \
  --target-prepare-dataset-json outputs/p22/S24g-phase4-b1-r3-z2c-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json \
  --target-prepare-lane-rows-jsonl outputs/p22/S24g-phase4-b1-r3-z2c-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl \
  --p1-model-card-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-model-bundle-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_model_bundle_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_v1.json \
  --p2-model-bundle-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3/reports/p24g_p1_p2_combination_compare_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --probability-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --shift-profile strict \
  --target-program 24F-B1 \
  --target-dispatch-run R3-z2c \
  --out-root outputs/p22/S24g-phase4-apply-b1-r3-z2c-2026-04-08-r1 \
  --allow-overwrite
```

Observed forecast summary:
1. dataset: `run_rows=14`, `lane_rows=7`
2. apply: `rows_scored=7`
3. `high_score_total=0`
4. `selected_subset_count=0`
5. `manual_review_selected_count=0`
6. anchor summary:
   - `anchora`: `rows=5`, `shift_warning=5`
   - `anchorc`: `rows=2`, `shift_warning=2`
7. all scored lanes classified:
   - `assigned_p1_decision_band=dark_confident`
   - `assigned_p2_score_band=poor_candidate`
   - `support_status=out_of_support`.

Recorded artifacts:
1. `outputs/p22/S24g-phase4-b1-r3-z2c-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json`
2. `outputs/p22/S24g-phase4-b1-r3-z2c-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl`
3. `outputs/p22/S24g-phase4-apply-b1-r3-z2c-2026-04-08-r1/reports/p24g_phase4_prepare_apply_forecast_v1.json`
4. `outputs/p22/S24g-phase4-apply-b1-r3-z2c-2026-04-08-r1/reports/p24g_phase4_prepare_apply_rows_v1.jsonl`
5. `outputs/p22/S24g-phase4-apply-b1-r3-z2c-2026-04-08-r1/reports/p24g_phase4_prepare_full_forecast_v1.json`
6. `outputs/p22/S24g-phase4-apply-b1-r3-z2c-2026-04-08-r1/reports/p24g_phase4_prepare_full_forecast_v1.csv`

Validation status:
1. superseded by Section `24.14` after execute comparator became available.

### 24.14 R3 z2c execute-side validation (prediction vs realized execute)

Execute comparator status:
1. used `S24f-b1-r3-a2-execute-compare-2026-04-08-r1`:
   - `run_rows=14`, `lane_rows=7`, `checks.all_pass=true`
   - strict totals: `2/2=5`, `1/2=1`, `0/2=1`
   - transitions: `0/2->2/2=5`, `0/2->1/2=1`, `0/2->0/2=1`.

Validation command:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase4_validate_against_execute.py \
  --forecast-json outputs/p22/S24g-phase4-apply-b1-r3-z2c-2026-04-08-r1/reports/p24g_phase4_prepare_apply_forecast_v1.json \
  --forecast-rows-jsonl outputs/p22/S24g-phase4-apply-b1-r3-z2c-2026-04-08-r1/reports/p24g_phase4_prepare_apply_rows_v1.jsonl \
  --execute-compare-json outputs/p22/S24f-b1-r3-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r3_a2_execute_compare_v1.json \
  --family-id z2c \
  --k-values 1,2,3,4,5,7 \
  --out-root outputs/p22/S24g-phase4-validate-against-execute-r3-z2c-2026-04-08-r1 \
  --allow-overwrite
```

Observed validation summary:
1. coverage:
   - forecast rows: `7`
   - actual rows: `7`
   - joined rows: `7`
2. P1 thresholded classification at `0.55`:
   - confusion: `tp=0`, `tn=2`, `fp=0`, `fn=5`
   - accuracy: `0.2857`
   - recall: `0.0000`
   - Brier: `0.605388`
3. subset/tier outcomes:
   - selected subset size: `0`
   - supported-high count: `0`
   - advisory-high count: `0`
   - manual-review tranche count: `0`
4. grouped outcome read:
   - `anchora`: `3/5` strict-positive (`2/2`), plus `1/2` and `0/2` heterogeneity
   - `anchorc`: `2/2` strict-positive.
5. findings:
   - `p1_false_negatives_present_at_operational_threshold`.

Recorded artifacts:
1. `outputs/p22/S24g-phase4-validate-against-execute-r3-z2c-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_v1.json`
2. `outputs/p22/S24g-phase4-validate-against-execute-r3-z2c-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_rows_v1.jsonl`
3. `outputs/p22/S24g-phase4-validate-against-execute-r3-z2c-2026-04-08-r1/reports/p24g_phase4_execute_outcome_validation_v1.md`

Bounded interpretation:
1. current `24G` bridge remains threshold-blind for strict-positive lift on this `z2c` selected subset (no pre-execute surfaced rows despite `5/7` strict-positive realized outcomes).
2. unlike `R2 iii1`, this slice is not uniformly positive (`2/2`, `1/2`, `0/2` coexist), so ranking precision@k is partially discriminative but does not alter the zero-subset gate outcome.

### 24.15 R4 s6 pre-execute forecast attempt (blocked by fail-closed required-feature gate)

Scope:
1. target dispatch run: `R4-s6`
2. available prepare summaries:
   - `outputs/p22/S24f-b1-r4-s6-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
   - `outputs/p22/S24f-b1-r4-s6-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
   - `outputs/p22/S24f-b1-r4-s6-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`

Commands executed:

```bash
./venv/bin/python experiments/scripts/p24f_predictive_build_feature_dataset.py \
  --mode prepare \
  --prepare-summary-glob outputs/p22/S24f-b1-r4-s6-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json \
  --prepare-summary-glob outputs/p22/S24f-b1-r4-s6-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json \
  --prepare-summary-glob outputs/p22/S24f-b1-r4-s6-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json \
  --default-homeostat-mode off \
  --shift-profile strict \
  --out-root outputs/p22/S24g-phase4-b1-r4-s6-prepare-dataset-2026-04-08-r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_apply_prepare.py \
  --target-prepare-dataset-json outputs/p22/S24g-phase4-b1-r4-s6-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json \
  --target-prepare-lane-rows-jsonl outputs/p22/S24g-phase4-b1-r4-s6-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl \
  --p1-model-card-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-model-bundle-json outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_model_bundle_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_v1.json \
  --p2-model-bundle-json outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3/reports/p24g_p1_p2_combination_compare_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --probability-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --shift-profile strict \
  --target-program 24F-B1 \
  --target-dispatch-run R4-s6 \
  --out-root outputs/p22/S24g-phase4-apply-b1-r4-s6-2026-04-08-r1 \
  --allow-overwrite
```

Observed outcome:
1. dataset build succeeded:
   - `run_rows=54`
   - `lane_rows=27`.
2. apply failed fail-closed with:
   - `ValueError: No rows remain after pre-score exclusions`.
3. required-feature audit on built lane rows:
   - `rows_with_any_missing_required=27/27`
   - missing required portable-core feature: `prepare_first_exec_eligible_step` (`27/27` rows).

Recorded artifact:
1. `outputs/p22/S24g-phase4-b1-r4-s6-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json`

Bounded interpretation:
1. this is a governance-contract block, not a scored forecast result.
2. under current fail-closed `24G` pre-execute contract, `R4 s6` cannot be classified until required portable-core feature completeness is resolved or a separately versioned missing-feature policy override is introduced.

### 24.16 Whole-set predictor rebuild (`A2 + B1 + C + D0`) (`v2` tooling pass)

Scope:
1. objective: move from A2-only supervision to a whole-set supervised surface using completed `24F` outcomes, including:
   - `A2` atlas labels,
   - `B1` execute compare overlays (`R1/R2/R3`),
   - `C` policy-synthesis strict maps,
   - `D0` tuple-ledger strict overlays.
2. governance lock retained:
   - pre-execute feature leakage guards unchanged,
   - strict fail-closed parser contract retained,
   - shift policy remains `strict`.

Tooling changes used:
1. mode-aware keys added:
   - `lane_context_key`,
   - `lane_run_context_key`.
2. assessment enrichment now supports multi-source label overlays:
   - `execute_compare`,
   - `c_policy`,
   - `d0_tuple_ledger`,
   with deterministic overlay priority.
3. non-canonical `24F-C` parser config introduced:
   - `experiments/configs/p24g_case_name_parser_24fc_v1.json`.
4. training/diagnostics keying updated to prefer `lane_context_key`.

Reproducible command set (executed):

```bash
./venv/bin/python experiments/scripts/p24f_predictive_build_feature_dataset.py \
  --mode assessment \
  --prepare-summary-glob 'outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --prepare-summary-glob 'outputs/p22/S24f-b1-r*-*-prepare-*-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --prepare-summary-glob 'outputs/p22/S24f-c-prepare-pc*_anchor*-1000steps-2026-04-09-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --case-name-parser-config experiments/configs/p24g_case_name_parser_24fc_v1.json \
  --atlas-json outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.json \
  --execute-compare-json outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json \
  --execute-compare-json outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.json \
  --execute-compare-json outputs/p22/S24f-b1-r3-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r3_a2_execute_compare_v1.json \
  --c-policy-synthesis-json outputs/p22/S24f-c-19_12-policy-synthesis-2026-04-09-r1/reports/p24f_c_19_12_policy_synthesis_v1.json \
  --d0-tuple-ledger-json outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.json \
  --out-root outputs/p22/S24g-wholeset-phase1-assessment-2026-04-09-r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_train_execute_behavior_predictor.py \
  --dataset-json outputs/p22/S24g-wholeset-phase1-assessment-2026-04-09-r1/reports/p24g_prepare_execute_assessment_dataset_v1.json \
  --out-root outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase2_diagnostics.py \
  --model-card-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1/reports/p24g_execute_behavior_predictor_v1.json \
  --grouped-eval-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1/reports/p24g_execute_behavior_predictor_grouped_eval_v1.json \
  --training-rows-jsonl outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --axis family_anchor \
  --out-root outputs/p22/S24g-wholeset-phase2-diagnostics-2026-04-09-r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_train_organism_lead_scorer.py \
  --dataset-json outputs/p22/S24g-wholeset-phase1-assessment-2026-04-09-r1/reports/p24g_prepare_execute_assessment_dataset_v1.json \
  --out-root outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_train_organism_lead_scorer.py \
  --dataset-json outputs/p22/S24g-wholeset-phase1-assessment-2026-04-09-r1/reports/p24g_prepare_execute_assessment_dataset_v1.json \
  --objective-mode narrow_regime_discovery \
  --out-root outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_compare_p1_p2_combination.py \
  --p1-model-card-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-grouped-eval-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1/reports/p24g_execute_behavior_predictor_grouped_eval_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r1/reports/p24g_organism_lead_scorer_v1.json \
  --p2-grouped-eval-json outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r1/reports/p24g_organism_lead_scorer_grouped_eval_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r1/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --axis family_anchor \
  --out-root outputs/p22/S24g-wholeset-phase3-combo-2026-04-09-r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_compare_p1_p2_combination.py \
  --p1-model-card-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-grouped-eval-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1/reports/p24g_execute_behavior_predictor_grouped_eval_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r1/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r1/reports/p24g_organism_lead_scorer_v1.json \
  --p2-grouped-eval-json outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r1/reports/p24g_organism_lead_scorer_grouped_eval_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r1/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --axis family_anchor \
  --out-root outputs/p22/S24g-wholeset-phase3-combo-narrow-2026-04-09-r1 \
  --allow-overwrite
```

Observed outcomes:
1. whole-set assessment dataset:
   - `run_rows=444`, `lane_rows=222`
   - label-source contributions (`run_rows`):
     - `atlas=204`,
     - `execute_compare=78`,
     - `c_policy=70`,
     - `d0_tuple_ledger=26`
   - `missing_label_rows=66` (retained, excluded from supervised training via policy).
2. `P1` whole-set training:
   - selected model: `logistic_familyaware_balanced`
   - eligible lane rows after completeness filter: `150`
   - excluded for missing required numeric core features: `10`
   - grouped decision-usefulness beats readiness/family/anchor/family_anchor baselines across axes.
3. `P2a` whole-set training remains taxonomy-limited:
   - eligible lane rows: `74`
   - exclusions dominated by `missing_taxonomy_class=120` plus `prepare_holdout_excluded_by_contract=27`
   - selected model: `tree_core`
   - standalone authority remains blocked on grouped baseline criterion in validation.
4. blend comparison (`family_anchor` axis):
   - best blend remains `P1/P2 = 0.00/1.00` for both `broad_stability` and `narrow_regime_discovery` runs
   - interpretation: current blend score is still driven by `P2` on the overlap subset; `P1` gains are material on broader supervised coverage but are not yet reflected in this `P1+P2` overlap objective.

Bounded interpretation:
1. this pass successfully upgrades `P1` to whole-set supervision (`A2+B1+C+D0` labels) under governed contracts.
2. `P2a` remains bounded by taxonomy availability; non-A2 overlays currently provide strict regime labels but not atlas taxonomy classes.
3. next upgrade path for a truly whole-set `P2a` is a versioned non-A2 taxonomy mapping layer (or a governed alternate target for `P2a` that does not require atlas class labels).

### 24.17 Whole-set non-A2 taxonomy remap activation (`v3` governed rerun)

Scope:
1. activate deterministic non-A2 source taxonomy classes in `P2` mapping policy and rerun whole-set training stack.
2. objective: remove A2-only taxonomy bottleneck for `P2a` while keeping:
   - strict holdout exclusion,
   - prepare-only leakage lock,
   - strict shift governance.

Policy update:
1. `experiments/policies/p24g/p24g_p2_taxonomy_to_score_mapping_v1.json`:
   - expanded mapping includes `B1/C/D0` source classes for both:
     - `broad_stability`,
     - `narrow_regime_discovery`.
2. policy hash aligned to normative rules:
   - `content_hash_sha256=31d6e2f16e0695a1ffbcbedb1e6a04ed69ae4c55e8901119ab196c8198e8afe9`.

Reproducible command set (executed):

```bash
./venv/bin/python experiments/scripts/p24f_predictive_build_feature_dataset.py \
  --mode assessment \
  --prepare-summary-glob 'outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --prepare-summary-glob 'outputs/p22/S24f-b1-r*-*-prepare-*-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --prepare-summary-glob 'outputs/p22/S24f-c-prepare-pc*_anchor*-1000steps-2026-04-09-r1/reports/p22_j7_custom_family_source_summary_v1.json' \
  --atlas-json outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.json \
  --atlas-default-homeostat-mode domain \
  --execute-compare-json outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json \
  --execute-compare-json outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.json \
  --execute-compare-json outputs/p22/S24f-b1-r3-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r3_a2_execute_compare_v1.json \
  --execute-compare-homeostat-mode off \
  --c-policy-synthesis-json outputs/p22/S24f-c-19_12-policy-synthesis-2026-04-09-r1/reports/p24f_c_19_12_policy_synthesis_v1.json \
  --c-policy-homeostat-mode domain \
  --d0-tuple-ledger-json outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.json \
  --d0-homeostat-mode domain \
  --case-name-parser-config experiments/configs/p24g_case_name_parser_24fc_v1.json \
  --shift-profile strict \
  --out-root outputs/p22/S24g-wholeset-phase1-assessment-2026-04-09-r2 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_train_execute_behavior_predictor.py \
  --dataset-json outputs/p22/S24g-wholeset-phase1-assessment-2026-04-09-r2/reports/p24g_prepare_execute_assessment_dataset_v1.json \
  --shift-profile strict \
  --out-root outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase2_diagnostics.py \
  --model-card-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --grouped-eval-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_grouped_eval_v1.json \
  --training-rows-jsonl outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --out-root outputs/p22/S24g-wholeset-phase2-diagnostics-2026-04-09-r2 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_train_organism_lead_scorer.py \
  --dataset-json outputs/p22/S24g-wholeset-phase1-assessment-2026-04-09-r2/reports/p24g_prepare_execute_assessment_dataset_v1.json \
  --objective-mode policy_default \
  --shift-profile strict \
  --topk 4,6,8,12 \
  --out-root outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_train_organism_lead_scorer.py \
  --dataset-json outputs/p22/S24g-wholeset-phase1-assessment-2026-04-09-r2/reports/p24g_prepare_execute_assessment_dataset_v1.json \
  --objective-mode narrow_regime_discovery \
  --shift-profile strict \
  --topk 4,6,8,12 \
  --out-root outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_compare_p1_p2_combination.py \
  --p1-model-card-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-grouped-eval-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_grouped_eval_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_v1.json \
  --p2-grouped-eval-json outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_grouped_eval_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --axis family_anchor \
  --k-values 4,6,8,12 \
  --weight-grid-step 0.05 \
  --normalize minmax \
  --out-root outputs/p22/S24g-wholeset-phase3-combo-2026-04-09-r2 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_compare_p1_p2_combination.py \
  --p1-model-card-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-grouped-eval-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_grouped_eval_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_v1.json \
  --p2-grouped-eval-json outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_grouped_eval_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --axis family_anchor \
  --k-values 4,6,8,12 \
  --weight-grid-step 0.05 \
  --normalize minmax \
  --out-root outputs/p22/S24g-wholeset-phase3-combo-narrow-2026-04-09-r2 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase3_validate_scorer.py \
  --model-card-json outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_v1.json \
  --grouped-eval-json outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_grouped_eval_v1.json \
  --model-bundle-json outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --training-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --excluded-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_excluded_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-wholeset-phase3-combo-2026-04-09-r2/reports/p24g_p1_p2_combination_compare_v1.json \
  --axis family_anchor \
  --k-values 4,6,8,12 \
  --out-root outputs/p22/S24g-wholeset-phase3-validation-2026-04-09-r3 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase3_validate_scorer.py \
  --model-card-json outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_v1.json \
  --grouped-eval-json outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_grouped_eval_v1.json \
  --model-bundle-json outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --training-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --excluded-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_excluded_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-wholeset-phase3-combo-narrow-2026-04-09-r2/reports/p24g_p1_p2_combination_compare_v1.json \
  --axis family_anchor \
  --k-values 4,6,8,12 \
  --out-root outputs/p22/S24g-wholeset-phase3-validation-narrow-2026-04-09-r1 \
  --allow-overwrite
```

Observed outcomes:
1. assessment dataset stable:
   - `run_rows=444`, `lane_rows=222`, `features=86`.
2. `P1` whole-set remains stable and strong:
   - selected model: `logistic_familyaware_balanced`
   - eligible lane rows: `150`
   - grouped baseline-beat checks: pass (family/anchor/family_anchor and readiness baselines).
3. `P2a` bottleneck materially reduced:
   - `eligible_lane_rows: 74 -> 151`
   - `missing_taxonomy_class: 120 -> 33`
   - `prepare_holdout_excluded_by_contract: 27` retained unchanged by policy.
4. `P2a` broad mode (`broad_stability`):
   - selected model: `tree_core`
   - blend best remains `P1/P2=0.00/1.00` on overlap objective.
5. `P2a` narrow mode (`narrow_regime_discovery`):
   - selected model: `logistic_familyaware_balanced`
   - blend best shifts to `P1/P2=0.05/0.95` (`n_common_lane_keys=85`, previously `74`).
6. phase3 validation summary for both modes:
   - `standalone_authority_approved=true`
   - `combined_bridge_component_approved=true`
   - `bridge_component_ready=false` due robustness warnings:
     - subset-stability perturbation check flagged (`warn`) in both modes,
     - broad mode also has single-point blend plateau warning.

Bounded interpretation:
1. whole-set `P2a` is no longer A2-bound; non-A2 taxonomy remap converted the prior coverage bottleneck into a governed, trainable full-program surface.
2. main remaining constraint is not label coverage but stability robustness of top-k membership under small perturbations.
3. operational recommendation: keep both objective modes available (`broad_stability` and `narrow_regime_discovery`) with explicit stability diagnostics attached to any execute-prioritization output.

### 24.18 Stability-aware Phase-4 output contract (`stable_core_selected` vs `unstable_fringe_selected`)

Scope:
1. implement stability-aware subset diagnostics directly in Phase-4 apply outputs.
2. keep all existing governance gates unchanged (`strict` shift warning, holdout exclusion, bounded manual-review tranche).

Tooling updates:
1. `experiments/scripts/p24f_predictive_apply_prepare.py` now emits per-lane:
   - `selection_stability_score`,
   - `selection_stability_tier`,
   - `stable_core_selected`,
   - `unstable_fringe_selected`.
2. apply summary now includes:
   - `stable_core_selected_count`,
   - `unstable_fringe_selected_count`,
   - `stability_diagnostics` (trials, sigma, jaccard-to-base, tie-fragility flag).
3. `experiments/scripts/p24f_predictive_phase4_validate_against_execute.py` now reports realized hit rates for:
   - stable core selected subset,
   - unstable fringe selected subset,
   in addition to supported/advisory/manual-review tiers.

New apply knobs:
1. `--stability-trials` (default `200`)
2. `--stability-noise-sigma-fraction` (default `0.01`)
3. `--stability-core-threshold` (default `0.80`)
4. `--stability-random-seed` (default `24`)

Reproducible smoke commands (executed):

```bash
./venv/bin/python experiments/scripts/p24f_predictive_apply_prepare.py \
  --out-root outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-09-r5-smoke \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase4_validate_against_execute.py \
  --forecast-json outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-09-r5-smoke/reports/p24g_phase4_prepare_apply_forecast_v1.json \
  --forecast-rows-jsonl outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-09-r5-smoke/reports/p24g_phase4_prepare_apply_rows_v1.jsonl \
  --execute-compare-json outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json \
  --family-id cell1 \
  --k-values 1,2,4,6,8,12 \
  --out-root outputs/p22/S24g-phase4-validate-against-execute-2026-04-09-r5-smoke \
  --allow-overwrite
```

Observed smoke outcomes:
1. apply summary:
   - `selected_subset_count=4`
   - `stable_core_selected_count=0`
   - `unstable_fringe_selected_count=4`
   - `stability_diagnostics.tie_fragility_mode=true`
2. validation summary:
   - `n_stable_core_selected=0`, `realized_hit_rate_stable_core_selected=0.0`
   - `n_unstable_fringe_selected=4`, `realized_hit_rate_unstable_fringe_selected=1.0`.

Bounded interpretation:
1. Phase-4 outputs now explicitly separate stable core vs unstable fringe membership instead of presenting a single opaque ranked subset.
2. this gives an operational path to keep both objective modes active while constraining execute spend to a stability-aware recommendation surface.

### 24.19 Whole-set apply compatibility lock (`context-aware P1` + `tree/logistic P2`)

Scope:
1. remove apply-time incompatibility with whole-set selected models:
   - `P1` context-aware logistic (`logistic_familyaware_balanced`)
   - `P2a` support for both `sklearn_tree_classifier` and `sklearn_multinomial_logistic`.

Tooling update:
1. `experiments/scripts/p24f_predictive_apply_prepare.py` now:
   - reconstructs encoded feature surfaces using serialized encoder config (`include_context`, `include_interactions`, family/anchor orders),
   - aligns P1 coefficients via `coef_feature_names`,
   - refits P2 estimator by model type (`tree` or `multinomial logistic`) from serialized params + training rows.

Reproducible whole-set apply commands (executed):

```bash
./venv/bin/python experiments/scripts/p24f_predictive_apply_prepare.py \
  --target-prepare-dataset-json outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json \
  --target-prepare-lane-rows-jsonl outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl \
  --p1-model-card-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-model-bundle-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_model_bundle_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_v1.json \
  --p2-model-bundle-json outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-2026-04-09-r2/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-wholeset-phase3-combo-2026-04-09-r2/reports/p24g_p1_p2_combination_compare_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --probability-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --shift-profile strict \
  --target-program 24F-B1 \
  --target-dispatch-run R1-cell1 \
  --stability-trials 200 \
  --stability-noise-sigma-fraction 0.01 \
  --stability-core-threshold 0.8 \
  --stability-random-seed 24 \
  --out-root outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-09-r6 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_apply_prepare.py \
  --target-prepare-dataset-json outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_dataset_v1.json \
  --target-prepare-lane-rows-jsonl outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/p24g_prepare_feature_lane_rows_v1.jsonl \
  --p1-model-card-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_v1.json \
  --p1-model-bundle-json outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_model_bundle_v1.json \
  --p1-training-rows-jsonl outputs/p22/S24g-wholeset-phase2-train-2026-04-09-r2/reports/p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl \
  --p2-model-card-json outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_v1.json \
  --p2-model-bundle-json outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_model_bundle_v1.json \
  --p2-training-rows-jsonl outputs/p22/S24g-wholeset-phase3-train-narrow-2026-04-09-r2/reports/p24g_organism_lead_scorer_training_lane_rows_v1.jsonl \
  --combo-json outputs/p22/S24g-wholeset-phase3-combo-narrow-2026-04-09-r2/reports/p24g_p1_p2_combination_compare_v1.json \
  --shift-policy experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json \
  --probability-policy experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json \
  --shift-profile strict \
  --target-program 24F-B1 \
  --target-dispatch-run R1-cell1 \
  --stability-trials 200 \
  --stability-noise-sigma-fraction 0.01 \
  --stability-core-threshold 0.8 \
  --stability-random-seed 24 \
  --out-root outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-09-r7-narrow \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/p24f_predictive_phase4_validate_against_execute.py \
  --forecast-json outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-09-r6/reports/p24g_phase4_prepare_apply_forecast_v1.json \
  --forecast-rows-jsonl outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-09-r6/reports/p24g_phase4_prepare_apply_rows_v1.jsonl \
  --execute-compare-json outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json \
  --family-id cell1 \
  --k-values 1,2,4,6,8,12 \
  --out-root outputs/p22/S24g-phase4-validate-against-execute-2026-04-09-r6 \
  --allow-overwrite
```

Observed outcomes:
1. broad apply (`r6`):
   - `rows_scored=27`
   - `selected_subset_count=9`
   - `stable_core_selected_count=9`, `unstable_fringe_selected_count=0`
   - stability diagnostics: `subset_jaccard_to_base_mean=1.0`.
2. execute validation (`r6`):
   - `joined_rows=27`
   - `p1_confusion={tp:27, tn:0, fp:0, fn:0}`
   - `findings=no_critical_validation_findings`
   - `realized_hit_rate_stable_core_selected=1.0` (`n=9`).

Bounded interpretation:
1. whole-set selected models are now directly usable in Phase-4 apply (no A2-smoke compatibility fallback required).
2. stability-aware subset tiering works end-to-end with execute-side validation metrics.
