# **Basin Birth Validation Implementation Checklist (Paper-23A)**

Date: 2026-03-24

Companion to:
- `experiments/papers/23-BasinSplitValidation-GapAndPlan.md`
- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`
- `experiments/papers/22D-NormalFormWitness-ExperimentationLog.md`
- `experiments/papers/23D-BasinSplitValidation-ExperimentationLog.md`
- `2025-11-RC-IdentityChoiceAbundance.md`

Program scope:
- Build the first explore-only, theorem-anchored basin-birth validation layer on top of closed P22 `I/J` execution.
- Preserve P22 runtime semantics as baseline truth while adding a formal basin-proof observer stack.
- Keep all outputs non-promotional and fail-closed.

---

## **P22 Baseline Import Lock (P0 Precondition)**

- [x] Pin decisive P22 roots as immutable baseline inputs:
  - `S141` (700-step authoritative J7),
  - `S150` (1000-step authoritative extension),
  - `S151` (identity-impact on `S150`),
  - `S152` (split-vs-nosplit geometry/readback on `S150`).
- [x] Record baseline empirical constraints as hard interpretation guardrails:
  - zero pre-activation divergence lock,
  - post-activation causal-onset lock (`t*+1`),
  - late identity divergence lock,
  - channel-specific reinforcement lock (`geometry/identity` reinforced, `dt/readback` not reinforced),
  - bounded one-split dominant pattern lock.
- [x] Verify baseline lineage/provenance fields are present in imported roots:
  - witness/event/action/instrumentation/split policy ids,
  - authoritative/probe separation markers,
  - run-level determinism hashes.
- [x] Fail if P23 runner/summary attempts to reinterpret P22 split execution as formal basin birth without additional P23 evidence.
- [x] Implement deterministic P0 import-lock runner spine:
  - `experiments/scripts/p23_lib.py`
  - `experiments/scripts/p23_p0_baseline_import_lock_runner.py`
  - `experiments/configs/p23_import_plan_v1.example.json`
  - `experiments/policies/p23/basin_split/p23_policy_ids_v1.json`
  - `experiments/policies/p23/basin_split/p23_policy_bundle_v1.json`
  - `experiments/schemas/p23/p23_import_manifest_schema_v1.json`
  - `experiments/schemas/p23/p23_baseline_packet_schema_v1.json`
  - `experiments/schemas/p23/p23_detector_contract_schema_v1.json`
  - `experiments/schemas/p23/p23_witness_import_schema_v1.json`
  - `experiments/schemas/p23/p23_identity_basin_sidecar_schema_v1.json`
  - `experiments/schemas/p23/p23_decision_packet_schema_v1.json`
- [x] Require P0 outputs:
  - `p23_import_summary_v1.json`
  - `p23_import_manifest_v1.json`
  - `p23_imported_root_index_v1.json`
  - `p23_baseline_packets_v1.jsonl`
  - `p23_row_plan_v1.json`
  - `p23_root_manifest_v1.json`
  - `file_hashes.sha256`
- [x] Validate deterministic row-plan hashing across rerun with compare-path check (`row_plan_hash_matches_prior=true`).
- [x] Enforce baseline import coverage tags:
  - strong positive split-feedback lane,
  - stability/long-horizon lane,
  - identity-impact sidecar evidence,
  - readback sidecar evidence,
  - geometry-change / no-identity-change evidence path.

Acceptance:
- P23 inputs are reproducibly pinned and baseline interpretation constraints are machine-readable.

---

## **Dual Envelope Observation Contract**

- [x] Pin dual observation envelope classes in policy:
  - `domain-adapt-interval=3` as `spark_activity_lane`,
  - `domain-adapt-interval=50` as `stability_tracking_lane`.
- [x] Emit envelope class on each P23 baseline row:
  - `observation_envelope_policy_id`,
  - `observation_envelope_class`,
  - `domain_adapt_interval`.
- [ ] Require P1/P2/P3/P4 reports to include per-envelope summaries (not only pooled aggregates).
- [ ] Forbid Level-C support claims from a single envelope class alone.
- [ ] Require explicit interpretation note for envelope disagreement:
  - activity-rich lane positive but stability lane weak,
  - or stability lane positive but activity lane weak.

Acceptance:
- Basin interpretation is envelope-aware and robust to adaptive-interval operating-point differences.

---

## **P1 Pre-Lock Closure (Required Before P1)**

- [x] Close semantic boundary lock artifact:
  - `experiments/policies/p23/basin_split/p23_semantic_boundary_lock_v1.json`
- [x] Close surface + basin detector lock artifact:
  - `experiments/policies/p23/basin_split/p23_surface_detector_lock_v1.json`
- [x] Close primitive ontology lock artifact:
  - `experiments/policies/p23/basin_split/p23_primitive_ontology_lock_v1.json`
- [x] Close shape taxonomy lock artifact:
  - `experiments/policies/p23/basin_split/p23_shape_taxonomy_lock_v1.json`
- [x] Close theory-to-code bridge lock artifact:
  - `experiments/policies/p23/basin_split/p23_theory_bridge_lock_v1.json`
- [x] Freeze required pre-P1 fields in one machine-validated closure packet:
  - semantic boundary decision fields,
  - `analysis_surface_policy_id`,
  - `hessian_surface_id`,
  - `basin_detector_policy_id`,
  - primitive hierarchy semantics,
  - shape taxonomy classes + progression/interpretation constraints,
  - theory bridge estimator/prediction/localization/persistence contract policy ids,
  - lineage/matching policy ids.
- [x] Run deterministic pre-lock closure validator:
  - `experiments/scripts/p23_p1_prelock_closure_runner.py`
- [x] Emit pre-lock closure artifacts:
  - `p23_p1_prelock_closure_summary_v1.json`
  - `p23_p1_prelock_plan_v1.json`
  - `p23_p1_prelock_manifest_v1.json`
  - `p23_root_manifest_v1.json`
  - `file_hashes.sha256`

Acceptance:
- P1 is allowed only after pre-lock closure root is green (`all_pass=true`) and lock-plan hash is stable across rerun.

Status note:
- closed via `outputs/p23/S002-p1-prelock-closure-2026-03-25-r7`
  (`all_pass=true`, `prelock_plan_hash_matches_prior=true`, `shape_taxonomy_classes_locked=true`, `shape_taxonomy_constraints_locked=true`, `theory_bridge_policy_ids_locked=true`, `theory_bridge_determinism_locked=true`, `theory_bridge_diagnostic_only_locked=true`).

---

## **Semantic Boundary Lock**

- [x] Preserve level separation in all outputs:
  - Level-B (phenomenology),
  - Level-I/J (closed execution baseline),
  - Level-C (formal basin-birth target).
- [x] Require explicit level decision per candidate event.
- [x] Forbid silent escalation from Level-I/J to Level-C.
- [x] Keep non-claim boundary explicit:
  - no claim-lane promotion,
  - no unrestricted topology claims,
  - no merge/reversal claims.

Acceptance:
- Every authoritative summary emits explicit level-decision fields and non-claim boundary text.

Status note:
- semantic boundary lock closed via:
  - `experiments/policies/p23/basin_split/p23_semantic_boundary_lock_v1.json`
  - `outputs/p23/S002-p1-prelock-closure-2026-03-25-r7/reports/p23_p1_prelock_closure_summary_v1.json`
  (`semantic_boundary_fields_locked=true`, `all_pass=true`).

---

## **Surface + Basin Detector Lock**

- [x] Pin one authoritative Hessian surface policy for a run:
  - `hessian_surface_id`,
  - declared source surface (`raw_C` / smoothed / declared surrogate),
  - smoothing rule + scale,
  - boundary handling rule.
- [x] Forbid mixed-surface Hessian evidence inside one authoritative decision table.
- [x] If `analysis_surface_policy_id` and `hessian_surface_id` differ in a packet:
  - require explicit dual-surface declaration fields,
  - require channel-specific provenance (`detector_surface_ref`, `bridge_surface_ref`),
  - keep packet non-Level-C by default unless a separately versioned surface-equivalence policy is passed.
- [x] Pin basin detector policy before P1:
  - `basin_detector_policy_id`,
  - connectivity rule,
  - minimum-area rule,
  - merge-distance rule,
  - split/merge tie-break rule.
- [x] Emit detector policy lineage in P23 baseline packets and in all basin observer rows/summaries once P1 runs.

Acceptance:
- Hessian and basin evidence are detector-stable and policy-auditable.

Status note:
- surface + basin detector lock closed via:
  - `experiments/policies/p23/basin_split/p23_surface_detector_lock_v1.json`
  - `outputs/p23/S002-p1-prelock-closure-2026-03-25-r7/reports/p23_p1_prelock_closure_summary_v1.json`
  - `outputs/p23/S001-p0-baseline-import-lock-2026-03-25-r10/reports/p23_import_summary_v1.json`
  (`surface_detector_ids_locked=true`, `cross_lock_consistency_pass=true`, `required_policy_ids_emitted=true`).

---

## **Primitive Grid-Geometric Ontology Lock (Sections 3A-3D)**

- [x] Pin authoritative analysis surface preprocessing contract:
  - `analysis_surface_policy_id`,
  - `analysis_surface_source`,
  - preprocessing rule + parameters.
- [x] Pin support-set contract fields for deterministic P1 emission:
  - support quantity `Q`,
  - support threshold `tau_supp`,
  - support set `A_h` semantics.
- [x] Pin support-component contract fields for deterministic P1 emission:
  - connectivity convention (4-neighbor / 8-neighbor),
  - deterministic component id policy.
- [x] Pin primitive candidate hierarchy field contract for per-step P1 emission:
  - support component count,
  - basin-region count,
  - subbasin-candidate count,
  - noise-extremum count.
- [x] Enforce ontology distinction:
  - one support component does not imply one basin,
  - two extrema do not imply two basins,
  - two subbasin candidates do not imply true separation.
- [x] Pin representative-point provenance field contract for all promoted regions:
  - centroid and/or deepest-extremum under pinned policy.
- [x] Pin one canonical representative-point rule for:
  - localization comparison,
  - persistence tracking,
  - remerge logic.
  Secondary representatives may be emitted only as diagnostic sidecars.
- [x] Pin cross-time component/region matching policy:
  - `component_lineage_match_policy_id`,
  - deterministic match/tie-break rules across splits/merges/relabels.
- [x] Keep this primitive layer authoritative for later labels:
  - downstream morphology labels may summarize detector state, but may not override detector state.

Acceptance:
- Primitive detector hierarchy is emitted deterministically and is sufficient to reconstruct morphology labels without ad hoc heuristics.

Status note:
- primitive ontology lock closed (contract phase) via:
  - `experiments/policies/p23/basin_split/p23_primitive_ontology_lock_v1.json`
  - `experiments/policies/p23/basin_split/p23_policy_bundle_v1.json` (`primitive_ontology_contract`, `lineage_matching_contract`)
  - `outputs/p23/S002-p1-prelock-closure-2026-03-25-r7/reports/p23_p1_prelock_closure_summary_v1.json`
  (`primitive_hierarchy_semantics_locked=true`, `lineage_matching_policy_ids_locked=true`, `cross_lock_consistency_pass=true`).
- Runtime per-step hierarchy emission acceptance is executed/verified in `P1` (not claimed here).

---

## **Geometric Shape Taxonomy Lock (Section 4A)**

- [x] Pin first-wave authoritative shape classes:
  - `single_basin_compact`,
  - `single_basin_rough`,
  - `connected_multi_center_basin`,
  - `subbasin_cluster_within_single_support`,
  - `connected_two_lobe`,
  - `necked_preseparation`,
  - `two_basin_separated_transient`,
  - `two_basin_separated_persistent`,
  - `persistent_with_remerge_late`.
- [x] Pin per-step shape emission contract with detector evidence fields for P1+ runtime:
  - support-component count,
  - basin-region count,
  - subbasin/non-noise-extremum counts,
  - representative points,
  - area metrics,
  - prominence/barrier metrics,
  - neck/bridge metrics,
  - soft-axis alignment metrics,
  - persistence counters and remerge flags.
- [x] Lock allowed morphology progression discipline:
  - connected/necked classes must not be claimed without satisfying prerequisite detector conditions they imply.
- [x] Forbid direct jump acceptance to `two_basin_separated_persistent` unless:
  - sampled `two_basin_separated_transient` exists in same lineage, or
  - explicit direct-separation detector event is emitted proving separator + persistence thresholds.
- [x] Enforce shape-label interpretation constraints:
  - no class below `two_basin_separated_persistent` may support Level-C,
  - `persistent_with_remerge_late` is non-Level-C by default unless separately re-versioned.
- [x] Require shape labels to remain non-certifying by themselves:
  - Level-C still requires integrated decision channels (basin-count + persistence primary; localization + degeneracy supporting).

Acceptance:
- Shape taxonomy is policy-pinned, evidence-backed, and cannot silently bypass detector ontology or Level-C gate rules.

Status note:
- geometric shape taxonomy lock closed (contract phase) via:
  - `experiments/policies/p23/basin_split/p23_shape_taxonomy_lock_v1.json`
  - `experiments/policies/p23/basin_split/p23_policy_bundle_v1.json` (`shape_taxonomy_lock_contract`)
  - `outputs/p23/S002-p1-prelock-closure-2026-03-25-r7/reports/p23_p1_prelock_closure_summary_v1.json`
  (`shape_taxonomy_classes_locked=true`, `shape_taxonomy_constraints_locked=true`, `shape_taxonomy_non_certifying_locked=true`).
- Runtime per-step shape emission acceptance is executed/verified in `P1+` (not claimed here).

---

## **Theory-to-Code Bridge Contract**

- [x] Pin deterministic estimator contract for critical-region center `x_s` (runtime emission in P2/P3):
  - [x] Pin `x_s_selector_policy_id`:
    - maximal low-gradient component centroid, or
    - gradient-argmin selector, or
    - declared weighted-center selector.
- [x] Pin deterministic local Hessian estimator contract `H` (runtime emission in P2/P3).
- [x] Pin deterministic soft-direction estimator contract `e_1` (min-eigen mode).
- [x] Pin normal-form fit tuple contract (`mu`, `sigma`) with fit diagnostics.
- [x] Pin predicted daughter loci contract (`x_+`, `x_-`) from fit tuple.
- [x] Pin observed daughter loci contract from basin/minima tracking.
  - [x] Pin `observed_daughter_representative_policy_id` for non-unimodal daughter basins:
    - centroid-only, or
    - deepest-minimum-point-only, or
    - centroid+minimum pair (both emitted).
- [x] Pin localization error metric contract between predicted vs observed daughters.
- [x] Use the same canonical representative-point policy id as P1/P4 for observed daughter loci.
- [x] Pin persistence and re-merge metric contract for daughter candidates.
- [x] Require deterministic reproduction of bridge outputs on matched reruns.
- [x] Keep bridge layer diagnostic-only in this paper (no runtime mutation gate).

Acceptance:
- Bridge objects are extractable, deterministic, and auditable on decisive envelopes.

Status note:
- theory-to-code bridge contract closed (contract phase) via:
  - `experiments/policies/p23/basin_split/p23_theory_bridge_lock_v1.json`
  - `experiments/policies/p23/basin_split/p23_policy_bundle_v1.json` (`theory_bridge_contract`)
  - `outputs/p23/S002-p1-prelock-closure-2026-03-25-r7/reports/p23_p1_prelock_closure_summary_v1.json`
  (`theory_bridge_policy_ids_locked=true`, `theory_bridge_determinism_locked=true`, `theory_bridge_diagnostic_only_locked=true`).
- Runtime bridge object emission/extraction acceptance is executed/verified in `P2/P3/P4` (not claimed here).

---

## **P1 - Basin Observer**

- [x] Implement detector over authoritative analysis surface with full hierarchy outputs.
- [x] Emit per-step support and basin hierarchy:
  - support component count `N_supp(t)`,
  - basin-region count `N_basin(t)`,
  - subbasin-candidate count,
  - noise-extremum count.
- [x] Emit deterministic synthetic `step=0` init-surface row (from `init_field`) when runtime telemetry starts at step `>=1`.
- [x] Emit basin-centroid (or declared representative-point) trajectories.
- [x] Emit cross-step lineage fields:
  - `support_component_id_lineage`,
  - `basin_region_id_lineage`.
- [x] Emit deterministic cross-time match diagnostics per step:
  - `component_lineage_match_status`,
  - `component_lineage_match_reason`.
- [x] Emit candidate transition events:
  - `N_basin -> N_basin+1`,
  - `N_basin+1 -> N_basin`.
- [x] Emit parent/daughter candidate linkage ids.
- [x] Enforce minima-vs-basin distinction:
  - two local minima points alone do not count as Level-C candidate,
  - candidate must include two daughter basin regions under declared detector.
- [x] Add matched prepare-vs-execute basin-count comparator.
- [x] Validate determinism of basin-count trajectories on matched reruns.
- [x] Emit basin-count summaries per envelope class (`interval=3` vs `interval=50`).
- [x] Emit parallel geometry-native internal-structure lens fields (non-certifying, side-by-side with operational observer fields):
  - `geom_non_noise_extremum_count`,
  - `geom_subbasin_candidate_count`,
  - `geom_local_minima_point_count`,
  - `geom_connected_multi_center_flag`,
  - `geom_nested_structure_class`,
  - `geom_separator_candidate_count`.
- [x] Emit explicit observer-vs-geometry agreement/disagreement fields:
  - `observer_vs_geom_structure_agreement`,
  - `observer_underrecognition_flag`,
  - `observer_oversegmentation_flag`,
  - `structure_disagreement_note`.
- [x] Preserve existing operational P1 fields unchanged while adding geometry-native lens in parallel.

Acceptance:
- Basin observer rows and summary pass determinism and schema checks.

Status note:
- P1 runner implemented and validated via:
  - `experiments/scripts/p23_p1_basin_observer_runner.py`
  - `outputs/p23/S003-p1-basin-observer-2026-03-25-r4/reports/p23_basin_observer_summary_v1.json`
  - `outputs/p23/S003-p1-basin-observer-2026-03-25-r4/reports/p23_basin_observer_rows_v1.json`
  - `outputs/p23/S003-p1-basin-observer-2026-03-25-r4/reports/p23_basin_observer_prepare_execute_comparator_v1.json`
  (`all_pass=true`, `basin_count_trajectory_determinism_pass=true`).
- Envelope class reporting includes `interval=3` with observed cases and `interval=50` as explicit empty bucket under current imported baseline set.
- Parallel geometry-native lens extension validated via:
  - `outputs/p23/S031-p1-cell1-shape-smoke10-geom-lens-2026-03-25-r1/reports/p23_basin_observer_summary_v1.json`
  - `outputs/p23/S031-p1-cell1-shape-smoke10-geom-lens-2026-03-25-r1/reports/p23_basin_observer_rows_v1.json`
  - `outputs/p23/S032-p1-basin-observer-geom-lens-2026-03-25-r1/reports/p23_basin_observer_summary_v1.json`
  (`geometry_lens_fields_present=true`, `geometry_lens_split_state_independent_fields_present=true`, `all_pass=true`).
- Init-field `step=0` emission validated via:
  - `outputs/p23/S037-p1-cell1-shape-smoke10-step0-2026-03-25-r1/reports/p23_basin_observer_rows_v1.json`
  (rows span `step=0..10`; `step=0` preserves operational-vs-geometry disagreement visibility for nested structure).

---

## **P1b - Topological Element Observer (Next Wave)**

- [x] Extend geometry-native lens from aggregate structure counts to element-map outputs:
  - `geom_center_count`,
  - `geom_wall_count`,
  - `geom_neck_count`,
  - `geom_separator_candidate_count`,
  - `geom_bridge_count`,
  - `geom_enclosure_count`,
  - `geom_junction_count`.
- [x] Emit deterministic representative points (or declared masks) per element family.
- [x] Emit per-element confidence/status under pinned detector thresholds.
- [x] Keep P1 operational split-era fields unchanged (element layer is parallel, non-certifying).
- [x] Validate deterministic rerun stability against prior P1b summary digest.

Acceptance:
- Element-map outputs are deterministic, schema-valid, and emitted for all authoritative rows.

Status note:
- P1b runner implemented and validated via:
  - `experiments/scripts/p23_p1b_topological_element_observer_runner.py`
  - `outputs/p23/S033-p1b-topological-element-observer-2026-03-25-r1/reports/p23_topological_element_observer_summary_v1.json`
  - `outputs/p23/S033-p1b-topological-element-observer-2026-03-25-r1/reports/p23_topological_element_observer_rows_v1.json`
  - `outputs/p23/S033-p1b-topological-element-observer-2026-03-25-r2/reports/p23_topological_element_observer_summary_v1.json`
  (`all_pass=true`, `element_rows_determinism_pass=true` on compare rerun).

---

## **P1c - Topology Relation Graph (Next Wave)**

- [x] Build per-step relation packet over detected elements:
  - center-within-enclosure relation,
  - center-to-center bridge/channel relation,
  - neck-between-lobes relation,
  - separator completeness relation,
  - nested containment relation,
  - junction connectivity relation.
- [x] Emit deterministic relation graph ids and lineage across steps.
- [x] Emit ambiguity flags when relation evidence is insufficient.
- [x] Keep relation layer non-certifying by itself (supporting channel only).
- [x] Validate deterministic rerun stability against prior P1c summary digest.

Acceptance:
- Relation graph is deterministic and reconstructs topology conditions needed by taxonomy mapping.

Status note:
- P1c runner implemented and validated via:
  - `experiments/scripts/p23_p1c_topology_relation_runner.py`
  - `outputs/p23/S035-p1c-topology-relation-2026-03-25-r1/reports/p23_topology_relation_summary_v1.json`
  - `outputs/p23/S035-p1c-topology-relation-2026-03-25-r1/reports/p23_topology_relation_rows_v1.json`
  - `outputs/p23/S035-p1c-topology-relation-2026-03-25-r2/reports/p23_topology_relation_summary_v1.json`
  (`all_pass=true`, `topology_relation_rows_determinism_pass=true` on compare rerun).
- Cell1 smoke-slice relation behavior validated via:
  - `outputs/p23/S036-p1c-cell1-shape-smoke10-2026-03-25-r1/reports/p23_topology_relation_rows_v1.json`
  (pre-transition steps emit candidate separator completeness with explicit ambiguity; execute step 10 emits `separator_completeness_status=complete`).

---

## **P1d - Taxonomy Readout from Topology Graph (Next Wave)**

- [x] Implement read-only, rule-based classifier that consumes:
  - primitive detector outputs,
  - geometry-native element outputs,
  - topology relation graph.
- [x] Emit taxonomy class + explicit reason fields + ambiguity flags.
- [x] Forbid direct taxonomy jumps from raw extremum counts without relation support.
- [x] Preserve hard rule: taxonomy summarizes detector/topology state and may not override it.
- [x] Validate deterministic rerun stability against prior P1d summary digest.
- [x] Emit full cross-envelope checkpoint comparison (`P1+P1b+P1c+P1d`) for decisive execute lanes:
  - fixed checkpoints: `0, 1, 10, 100, 700, 1000`,
  - derived checkpoints: `dt_drop_start`, `dt_drop_end`,
  - both cells (`cell1`, `cell4`) and both envelopes (`interval=3`, `interval=50`).

Acceptance:
- Taxonomy classification is auditable from emitted element + relation evidence and stable on matched reruns.

Status note:
- P1d runner implemented and validated via:
  - `experiments/scripts/p23_p1d_taxonomy_readout_runner.py`
  - `outputs/p23/S040-p1d-taxonomy-readout-2026-03-25-r1/reports/p23_taxonomy_readout_summary_v1.json`
  - `outputs/p23/S040-p1d-taxonomy-readout-2026-03-25-r1/reports/p23_taxonomy_readout_rows_v1.json`
  - `outputs/p23/S040-p1d-taxonomy-readout-2026-03-25-r2/reports/p23_taxonomy_readout_summary_v1.json`
  (`all_pass=true`, `taxonomy_rows_determinism_pass=true` on compare rerun).
- Step-0 smoke readout (cell1, prepare/execute) validated via:
  - `outputs/p23/S041-p1d-cell1-shape-smoke10-step0-2026-03-25-r1/reports/p23_taxonomy_readout_rows_v1.json`
  (init-surface `step=0` rows are refined from operational `single_basin_rough` to topology-supported connected-lobe taxonomy class).
- Full checkpoint comparison runner implemented and executed via:
  - `experiments/scripts/p23_p1_full_checkpoint_comparison_runner.py`
  - `outputs/p23/S058-p1full-checkpoint-comparison-adapt3-adapt50-2026-03-25-r1/reports/p23_p1_full_checkpoint_comparison_summary_v1.json`
  - `outputs/p23/S058-p1full-checkpoint-comparison-adapt3-adapt50-2026-03-25-r1/reports/p23_p1_full_checkpoint_comparison_rows_v1.jsonl`
  (`rows_count=32`, both envelopes/cells covered at requested checkpoints).

---

## **P1e - Primitive-Composition Observer (Next Wave)**

- [x] Add parallel primitive-composition element layer (non-certifying, non-overriding) with per-step counts/masks/representatives for:
  - `basin_core`,
  - `subbasin_core`,
  - `ridge_wall`,
  - `valley_channel`,
  - `saddle_pass`,
  - `junction_node`,
  - `enclosing_ring`.
- [x] Emit deterministic relation readout fields:
  - `encloses(basin, subbasin)`,
  - `connects(channel, basin_i, basin_j)`,
  - `separates(ridge, region_i, region_j)`,
  - `routes_via(junction, channel_a, channel_b)`.
- [x] Keep `P1` operational observer fields unchanged and keep primitive-composition layer explicitly non-certifying.
- [x] Enforce relation guard:
  - `separates=complete` requires `p1_basin_region_count>=2`.
- [x] Validate deterministic rerun stability against prior P1e summary digest.
- [x] Emit per-envelope summaries with explicit empty-envelope bucket preservation.

Acceptance:
- Primitive-composition outputs are deterministic, policy-pinned, and auditable as taxonomy-supporting language without certifying Level-C on their own.

Status note:
- P1e runner implemented and validated via:
  - `experiments/scripts/p23_p1e_primitive_composition_observer_runner.py`
  - `outputs/p23/S059-p1e-primitive-composition-observer-adapt3-2026-03-25-r2/reports/p23_primitive_composition_observer_summary_v1.json`
  - `outputs/p23/S059-p1e-primitive-composition-observer-adapt3-2026-03-25-r2/reports/p23_primitive_composition_observer_rows_v1.json`
  - `outputs/p23/S060-p1e-primitive-composition-observer-adapt50-2026-03-25-r1/reports/p23_primitive_composition_observer_summary_v1.json`
  (`all_pass=true`, `primitive_composition_rows_determinism_pass=true` on adapt3 compare rerun; adapt50 lane green).

---

## **P1e-v2 - Geometry-Native Primitive-Composition Observer (Current Wave)**

- [x] Add geometry-native primitive detection from per-step surfaces/masks when available:
  - `ridge_wall`,
  - `enclosing_ring`,
  - `valley_channel`,
  - `junction_node`,
  - `saddle_pass`.
- [x] Lock staged detector order:
  - wall/ring -> channel/junction -> saddle -> relation logic -> taxonomy diagnostic compare.
- [x] Emit explicit detection provenance on every row:
  - `primitive_detection_mode in {direct_surface_step, init_surface_step0, fallback_proxy}`.
- [x] Emit topology relation fields from geometry-native primitives:
  - `encloses`, `connects`, `separates`, `routes_via`.
- [x] Add taxonomy diagnostic comparison against `P1d`:
  - `agreement`,
  - `under_description`,
  - `over_description`,
  - `disagree`,
  - `unknown`.
- [x] Keep taxonomy revision suggestion diagnostic-only and non-certifying.
- [x] Validate deterministic rerun stability on adapt3 compare rerun.
- [x] Preserve explicit per-envelope accounting and empty-envelope bucket visibility.

Acceptance:
- Geometry-native primitive layer is executable and deterministic, with explicit provenance separating direct-surface evidence from proxy fallback.

Status note:
- P1e-v2 runner implemented and validated via:
  - `experiments/scripts/p23_p1e_v2_primitive_composition_observer_runner.py`
  - `outputs/p23/S062-p1e-v2-primitive-composition-observer-adapt3-2026-03-25-r4/reports/p23_primitive_composition_observer_v2_summary_v1.json`
  - `outputs/p23/S062-p1e-v2-primitive-composition-observer-adapt3-2026-03-25-r4/reports/p23_primitive_composition_observer_v2_rows_v1.json`
  - `outputs/p23/S063-p1e-v2-primitive-composition-observer-adapt50-2026-03-25-r3/reports/p23_primitive_composition_observer_v2_summary_v1.json`
  (`all_pass=true`, `primitive_composition_v2_rows_determinism_pass=true` on adapt3 compare rerun).
- Current decisive imports expose `init_surface_step0` direct geometry on step0 and `fallback_proxy` on later steps because imported telemetry omits per-step `C_field`/mask arrays.
  Strong per-step primitive claims remain gated on future roots with `direct_surface_step` coverage.

---

## **P1e-v3 - Plateau Primitive Parity (Next Wave)**

- [x] Add explicit plateau primitive detection to close five-primitives parity with `papers/2026-02-ComposingCells.md`:
  - low-gradient shared support region,
  - supports multi-center coexistence,
  - does not imply separator completion by itself.
- [x] Emit plateau primitive fields on every `P1e-v3` row:
  - `primitive_plateau_count`
  - `primitive_plateau_area`
  - `primitive_plateau_center_count`
  - `plateau_contains_multiple_basins_flag`
  - `plateau_gradient_flatness_score`
- [x] Emit plateau relation fields:
  - `relation_supports_plateau_basin_i_basin_j`
  - `plateau_encloses_substructure`
  - `plateau_separator_absent_flag`
- [x] Add enum/shape locks and non-negativity checks for plateau fields.
- [ ] Add plateau-specific negative controls:
  - fail if low-gradient flood is misread as multi-center plateau support,
  - require center-support consistency before plateau-multi-center interpretation.
- [x] Keep plateau layer explore-only, non-certifying, and non-overriding:
  - no Level-C promotion from plateau evidence alone,
  - no implicit separator completion from plateau evidence alone.
- [ ] Add compare runner pass criteria against legacy `P1e`/`P1e-v2`:
  - separator under-recognition must not regress,
  - prepare/probe lanes remain non-promoted and clean.

Acceptance:
- Primitive vocabulary parity is machine-readable as basin/plateau/valley/ridge/saddle.
- Plateau outputs are deterministic, policy-lineaged, and fail-closed.
- Plateau semantics improve interpretability of shared-flat-support multi-center structure without forcing premature separation language.

Status note:
- `P1e-v3` runner implemented and validated via:
  - `experiments/scripts/p23_p1e_v3_primitive_composition_observer_runner.py`
  - `outputs/p23/S211-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r6/reports/p23_primitive_composition_observer_v3_summary_v1.json`
  - `outputs/p23/S211-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r6/reports/p23_primitive_composition_observer_v3_rows_v1.json`
  (`all_pass=true`; plateau field/flag consistency checks pass; direct-surface rows remain `5000`, fallback remains `0`; valley geometry/core-link checks pass).
- Legacy-separator parity check on decisive execute lanes is currently non-regressive (`under_count=0` for cell1/cell4 vs `P1e`).
- Active reference freeze: `P1e-v3` baseline for ongoing work is `S211 ... r6`.

---

## **P1viz - Topology Visualization (`P1viz-a` + `P1viz-b` from Pre-Run Artifacts)**

- [x] Implement a visualization runner that consumes existing artifacts only:
  - `P0` packets (analysis surfaces/masks),
  - `P1` rows/summary,
  - `P1d` rows/summary,
  - active-reference `P1e-v3` rows/summary.
- [x] Emit `P1viz-a` single-step topology plates for requested `(row_id, step)` checkpoints.
- [x] Emit `P1viz-b` checkpoint panels:
  - per-case strips,
  - combined panel across decisive execute rows.
- [x] Keep primitive overlays color-distinct by object class and include taxonomy/compare readout in-panel.
- [x] Emit deterministic visualization summary + figure hash coverage:
  - `p23_p1viz_b_checkpoint_panel_summary_v1.json`,
  - `p23_p1viz_b_checkpoint_panel_summary_v1.md`,
  - `file_hashes.sha256`,
  - `p23_root_manifest_v1.json`.
- [ ] Optional `P1viz-c` full animation sidecar over the same pre-run artifact set.
- [x] Preserve explore-only/non-certifying/probe-exclusion discipline.

Acceptance:
- `P1viz-a` and `P1viz-b` are co-generated in one deterministic run from pinned pre-run artifacts.
- Checkpoint visualization is inspectable for decisive execute rows (`cell1`, `cell4`) at canonical steps (`0,1,10,100,700,1000`).
- Visualization outputs remain diagnostic and do not alter observer/taxonomy decision semantics.

Status note:
- Combined `P1viz-a` + `P1viz-b` runner implemented and validated via:
  - `experiments/scripts/p23_p1viz_b_checkpoint_panel_runner.py`
  - `outputs/p23/S212-p1viz-ab-checkpoint-and-plate-adapt3-s202-execute-2026-03-30-r1/reports/p23_p1viz_b_checkpoint_panel_summary_v1.json`
  - `outputs/p23/S212-p1viz-ab-checkpoint-and-plate-adapt3-s202-execute-2026-03-30-r1/reports/p23_p1viz_b_checkpoint_panel_summary_v1.md`
  (`all_pass=true`; `rendered_panels=12/12`; `single_step_plate_count=12`; `figure_count=15`; direct pre-run provenance only).

---

## **P1f-a - Basin Reinforcement Observer (Observable Emission)**

- [x] Add diagnostic-only reinforcement observer layer above `P1/P1d/P1e-v3`.
- [x] Pin reinforcement observer policy ids:
  - `p23_reinforcement_observer_policy_id`
  - `p23_reinforcement_observable_panel_policy_id`
  - `p23_reinforcement_smoothing_policy_id`
  - `p23_reinforcement_derivative_policy_id`
  - `p23_reinforcement_window_policy_id`
  - `p23_reinforcement_object_attachment_policy_id`
- [x] Emit per-step reinforcement observable panel (policy-pinned fields):
  - barrier/separator/escape cost observables,
  - curvature/softmode/sharpness observables,
  - basin/support/subbasin/ratio observables,
  - outside depletion/contrast/flux-margin observables,
  - topology complexity/channel-routing/enclosure observables.
- [x] Emit explicit attachment semantics:
  - `reinforcement_object_kind`,
  - `reinforcement_object_id`,
  - support/basin lineage refs.
- [x] Emit deterministic window flags and case-window summaries:
  - `early`,
  - `dt-drop`,
  - `post-activation`,
  - checkpoint `700`,
  - checkpoint `1000`.
- [x] Keep outputs explore-only/non-certifying/non-mutating.

Acceptance:
- Reinforcement observable panel emits deterministically with explicit attachment semantics and lineage.
- Missing/invalid observables remain fail-closed via explicit validity flags.
- No `P1f-a` field can promote or override Level-C adjudication.

Status note:
- `P1f-a` runner implemented and validated via:
  - `experiments/scripts/p23_p1f_a_reinforcement_observer_runner.py`
  - `outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_summary_v1.json`
  - `outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.json`
  (`all_pass=true`; `rows_count=5005`; deterministic ordering/policy-lineage checks pass).

---

## **P1f-b - Basin Reinforcement Observer (Growth-Regime Classification)**

- [x] Add closed regime enum classifier over `P1f-a` trajectories:
  - `insufficient_data`
  - `flat_or_none`
  - `monotone_increasing`
  - `monotone_saturating`
  - `slow_fast_slow_candidate`
  - `thresholded_transition`
  - `nonmonotone_competitive`
  - `reversal_or_decay`
  - `split_disrupted`
  - `ambiguous_mixed`
- [x] Pin regime-classifier policy ids:
  - `p23_reinforcement_regime_classifier_policy_id`
  - `p23_reinforcement_inflection_policy_id`
  - `p23_reinforcement_regime_enum_policy_id`
  - `p23_reinforcement_disagreement_policy_id`
- [x] Emit derived trend quantities per trajectory:
  - smoothed series surrogate,
  - first/second finite-difference trend metrics,
  - inflection candidate steps,
  - monotonicity/saturation/disruption/competition scores.
- [x] Emit explicit disruption/competition flags:
  - `reinforcement_regime_disrupted_by_split`
  - `reinforcement_regime_disrupted_by_degeneracy`
  - `reinforcement_regime_competitive_multicenter`
  - `reinforcement_regime_topology_reorganization`
- [x] Emit cross-observable panel agreement/disagreement layer:
  - `reinforcement_panel_agreement_status`
  - `reinforcement_panel_disagreement_note`
  - candidate slow-fast-slow supported/unsupported observable lists.
- [x] Keep outputs explore-only/non-certifying/non-mutating.

Acceptance:
- Regime classification is deterministic and enum-closed.
- Disagreement handling is explicit and policy-lineaged.
- Candidate S-like behavior remains diagnostic only (never theorem/Level-C promotion).

Status note:
- `P1f-b` runner implemented and validated via:
  - `experiments/scripts/p23_p1f_b_reinforcement_regime_runner.py`
  - `outputs/p23/S225-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json`
  - `outputs/p23/S225-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_regime_rows_v1.json`
  (`all_pass=true`; `regime_enum_closed=true`; `split_competition_disruption_fields_emitted=true`; panel disagreement layer emitted).

---

## **P2 - Degeneracy Witness Layer**

- [x] At each basin-birth candidate, compute local gradient and Hessian signatures near `x_s`.
- [x] Pin local neighborhood policy for gradient/Hessian estimation:
  - `hessian_neighborhood_policy_id`,
  - neighborhood radius/shape,
  - multi-scale rule (if used),
  - fallback rule for boundary-touching neighborhoods.
- [x] Emit eigen-spectrum and near-singularity metrics with explicit tolerances.
  - [x] Include codimension-one transverse-support checks:
    - one near-soft mode,
    - positive transverse eigenvalue support under declared conditioning tolerance.
- [x] Emit degeneracy status classification:
  - `none`,
  - `candidate_degeneracy`,
  - `degeneracy_supported`.
- [x] Ensure degeneracy outputs are diagnostic-only and cannot auto-certify Level-C.
- [x] Validate determinism of degeneracy classification on matched reruns.
- [x] Emit degeneracy summaries per envelope class (`interval=3` vs `interval=50`).

Acceptance:
- Degeneracy evidence exists for all candidates and is deterministic.

Status note:
- P2 runner implemented and validated via:
  - `experiments/scripts/p23_p2_degeneracy_witness_runner.py`
  - `outputs/p23/S004-p2-degeneracy-witness-2026-03-25-r2/reports/p23_degeneracy_witness_summary_v1.json`
  - `outputs/p23/S004-p2-degeneracy-witness-2026-03-25-r2/reports/p23_degeneracy_witness_rows_v1.json`
  (`all_pass=true`, `degeneracy_classification_determinism_pass=true`).
- Status distribution in authoritative envelope includes all expected classes (`none`, `candidate_degeneracy`, `degeneracy_supported`) under diagnostic-only bridge discipline.

---

## **P3 - Daughter Localization Comparator**

- [x] Compute predicted daughter loci from (`x_s`, `e_1`, `mu`, `sigma`).
- [x] Compute observed daughter loci from basin observer.
- [x] Emit per-candidate localization errors:
  - absolute distance,
  - normalized distance by local scale.
- [x] Emit localization decision bucket:
  - `aligned`,
  - `weakly_aligned`,
  - `mismatch`.
- [x] Emit per-cell and per-envelope localization summaries.
- [x] Emit soft-axis alignment sanity metric:
  - cosine/projected-separation alignment to `±e_1`,
  - alignment bucket used alongside distance error buckets.
- [x] Validate deterministic localization bucket assignment on matched reruns.

Acceptance:
- Localization comparator is stable and reports actionable alignment/mismatch outcomes.

Status note:
- P3 runner implemented and validated via:
  - `experiments/scripts/p23_p3_daughter_localization_comparator_runner.py`
  - `outputs/p23/S005-p3-daughter-localization-2026-03-25-r2/reports/p23_daughter_localization_summary_v1.json`
  - `outputs/p23/S005-p3-daughter-localization-2026-03-25-r2/reports/p23_daughter_localization_rows_v1.json`
  (`all_pass=true`, `localization_bucket_determinism_pass=true`).
- Current imported decisive set yields mixed localization outcomes on candidate rows (`weakly_aligned` + `mismatch`) and explicit fail-closed handling for missing-input candidate rows.
- Envelope class reporting includes `interval=3` with observed cases and `interval=50` as explicit empty bucket under current imported baseline set.

---

## **P4 - Persistence and Re-merge Validation**

- [x] Declare persistence window policy (fixed and versioned).
- [x] For each candidate daughter pair, track lifetime and re-merge behavior.
- [x] Emit persistence decision:
  - `transient`,
  - `persistent`,
  - `persistent_with_remerge_late`.
- [x] Emit re-merge rate and time-to-remerge distributions.
- [x] Emit lineage-aware persistence payloads:
  - `support_component_id_lineage`,
  - `basin_region_id_lineage`
  for each tracked candidate pair across the persistence window.
- [x] Add transient-fragmentation filter:
  - minimum-hold rule and/or minimum-duty-cycle rule for daughter-basin pair,
  - prevent short-lived fragmentation from counting as persistent split.
- [x] Forbid Level-C acceptance if persistence window fails.
- [x] Default decision rule for `persistent_with_remerge_late`:
  - not sufficient for `level_c_supported_explore_only` unless separately re-versioned.
- [x] Validate persistence/re-merge determinism on matched reruns.
- [x] Emit persistence/re-merge summaries per envelope class (`interval=3` vs `interval=50`).

Acceptance:
- Transient events are filtered and persistent candidates are reproducibly identified.

Status note:
- P4 runner implemented and validated via:
  - `experiments/scripts/p23_p4_persistence_remerge_runner.py`
  - `outputs/p23/S006-p4-persistence-remerge-2026-03-25-r2/reports/p23_persistence_remerge_summary_v1.json`
  - `outputs/p23/S006-p4-persistence-remerge-2026-03-25-r2/reports/p23_persistence_remerge_rows_v1.json`
  (`all_pass=true`, `persistence_remerge_determinism_pass=true`).
- Decisive execute lanes classify as `persistent`; prepare control stays `transient`; probe control stays `none`.
- Current imported decisive set has no `persistent_with_remerge_late` case, but default non-Level-C rule remains enforced and emitted.
- Envelope class reporting includes `interval=3` with observed cases and `interval=50` as explicit empty bucket under current imported baseline set.

---

## **P5 - Integrated Level Decision Table**

- [x] Emit one integrated decision table per candidate with all required channels:
  - basin-count transition evidence,
  - degeneracy witness evidence,
  - localization evidence,
  - persistence/re-merge evidence.
- [x] Require explicit final decision:
  - `level_b_only`,
  - `level_ij_only`,
  - `level_c_not_reached`,
  - `level_c_supported_explore_only`.
- [x] Enforce hard rule:
  - no `level_c_supported_explore_only` without all required channels passing.
- [x] Keep authoritative/probe separation enforced in final table.
- [x] Emit lineage fields in integrated decision rows:
  - `support_component_id_lineage`,
  - `basin_region_id_lineage`.
- [x] Emit deterministic table hashes across matched reruns.
- [x] Emit proof-obligation status fields (one-to-one mapping):
  - `parent_basin_identified`,
  - `degeneracy_status`,
  - `transverse_positivity_status`,
  - `daughter_separator_status`,
  - `barrier_depth_status`,
  - `persistence_status`,
  - `remerge_status`,
  - `localization_bucket`,
  - `soft_axis_alignment_bucket`,
  - `classification_determinism_pass`,
  - `projection_determinism_pass`,
  - `authoritative_case`,
  - `non_authoritative_probe_case`.

Acceptance:
- Final level decisions are explicit, deterministic, and policy-auditable.

Status note:
- P5 runner implemented and validated via:
  - `experiments/scripts/p23_p5_integrated_level_decision_runner.py`
  - `outputs/p23/S007-p5-level-decision-table-2026-03-25-r4/reports/p23_level_decision_summary_v1.json`
  - `outputs/p23/S007-p5-level-decision-table-2026-03-25-r4/reports/p23_level_decision_table_v1.json`
  (`all_pass=true`, `integrated_table_determinism_pass=true`).
- P5 lineage representative selection is pinned to persistent daughter-lineage rows when available (prevents parent-only lineage carryover on Level-C positive rows).
- Current integrated outcomes:
  - `s141_cell1_execute_r1`: `level_c_supported_explore_only`,
  - `s141_cell4_execute_r1`: `level_c_supported_explore_only`,
  - `s150_cell1_prepare`: `level_ij_only`,
  - `s150_negative_control_execute`: `level_b_only`.
- Probe/non-authoritative separation is enforced; no probe row is allowed to reach `level_c_supported_explore_only`.

---

## **Reinforcement Lens Requirement (`700 -> 1000`)**

- [x] For decisive envelopes, report early-post (`activation..700`) vs tail (`701..1000`) spread for:
  - geometry channel,
  - identity channel,
  - `dt` side channel,
  - readback side channel.
- [x] Prevent single-channel certification:
  - geometry-only or identity-only reinforcement cannot certify Level-C by itself.
- [x] Require explicit interpretation note when channels disagree in reinforcement behavior.
- [x] Enforce channel-priority interpretation order on disagreement:
  - primary: basin-count + persistence,
  - supporting: localization + degeneracy,
  - sidecar: geometry/identity/readback/dt.

Acceptance:
- Long-horizon interpretation is channel-complete and non-overclaiming.

Status note:
- Reinforcement-lens runner implemented and validated on the decisive 1000-step envelope:
  - `experiments/scripts/p23_p6_reinforcement_lens_runner.py`
  - `outputs/p23/S014-p6-reinforcement-lens-2026-03-25-r1/reports/p23_reinforcement_lens_summary_v1.json`
  - `outputs/p23/S014-p6-reinforcement-lens-2026-03-25-r1/reports/p23_reinforcement_lens_rows_v1.json`
  (`all_pass=true`, complete `activation..700` and `701..1000` windows on authoritative rows).
- Current reinforcement profile on decisive rows is channel-disagreement (geometry+identity reinforced; dt+readback not reinforced), with mandatory non-certifying interpretation note and priority-order enforcement.
- `domain_adapt_interval_50` remains explicitly emitted as an empty envelope bucket in this run (no 1000-step adapt50 decisive rows imported yet).
- `P6` remains complementary to `P1f`:
  - `P6` = post-P5 channel spread sidecar (`700 -> 1000`),
  - `P1f` = observer-level basin/topology reinforcement trajectory + regime program.

---

## **Identity/Basin-Area Sidecar Requirement**

- [x] Emit daughter-basin area/support measures per step:
  - basin area per daughter,
  - overlap/separation area metrics,
  - parent residual area metric (if applicable).
- [x] Emit identity-impact sidecar status together with basin evidence:
  - agreement/disagreement flag between basin evidence and identity channel.
- [x] Declare explicitly that identity sidecar is non-certifying for Level-C by itself.
- [x] Require interpretation note when basin and identity channels disagree.

Acceptance:
- Basin evidence and identity evidence are jointly reported with explicit agreement/disagreement semantics.

Status note:
- Identity/Basin-Area sidecar runner implemented and validated:
  - `experiments/scripts/p23_p7_identity_basin_sidecar_runner.py`
  - `outputs/p23/S024-p7-identity-basin-sidecar-2026-03-25-r1/reports/p23_identity_basin_sidecar_summary_v1.json`
  - `outputs/p23/S024-p7-identity-basin-sidecar-2026-03-25-r1/reports/p23_identity_basin_sidecar_rows_v1.json`
  (`all_pass=true`, per-step area/support emission present, identity sidecar non-certifying enforced, agreement/disagreement semantics emitted deterministically).
- Current decisive-row behavior:
  - authoritative execute rows (`cell1`,`cell4`) emit `agreement` with identity sidecar,
  - prepare/probe rows emit `not_applicable`,
  - explicit `domain_adapt_interval_50` empty bucket remains reported in this run.

---

## **Data/Schema/Determinism Contract**

- [x] Add P23 schema ids for:
  - basin observer rows,
  - degeneracy witness rows,
  - localization summary,
  - persistence/re-merge summary,
  - integrated level decision table.
- [x] Emit output manifest with artifact hashes and policy lineage fields.
- [x] Enforce deterministic sort/order contracts in all emitted tables.
- [x] Enforce no free-text status enums on authoritative decision surfaces.

Acceptance:
- All authoritative artifacts are reproducible and machine-diffable.

Status note:
- Data/schema/determinism closure validated by:
  - `experiments/scripts/p23_p8_data_schema_safety_closure_runner.py`
  - `outputs/p23/S025-p8-data-schema-safety-closure-2026-03-25-r2/reports/p23_data_schema_safety_closure_summary_v1.json`
  - `outputs/p23/S025-p8-data-schema-safety-closure-2026-03-25-r2/reports/p23_data_schema_safety_closure_details_v1.json`
  (`all_pass=true`, required schema ids present, root manifests + hash sheets present, deterministic row/table ordering verified, authoritative decision enums pinned/no free-text violations).
- Matched-rerun digest stability is now explicit for post-P5 layers:
  - `P6` rows digest stable (`S014 ... r1/r2`, `reinforcement_rows_determinism_pass=true`),
  - `P7` rows digest stable (`S024 ... r1/r2`, `sidecar_rows_determinism_pass=true`),
  - `P8` closure hash stable (`S025 ... r2/r3`, `closure_hash_matches_prior=true`).

---

## **Safety and Discipline Guards**

- [x] Keep P23 lane explore-only/non-promotion.
- [x] Keep probe/sentinel cases excluded from authoritative acceptance accounting.
- [x] Preserve P22 lineage pins; no hardcoded bypass constants.
- [x] Prevent policy drift by requiring explicit policy ids for all P23 components.
- [x] Forbid runtime behavior mutation from P23 diagnostics.

Acceptance:
- P23 diagnostics cannot silently alter split execution semantics.

Status note:
- Safety/discipline closure validated by the same P8 root:
  - `explore_only_non_promotion_pass=true`
  - `probe_excluded_from_authoritative_acceptance_pass=true`
  - `preserve_p22_lineage_pins_no_bypass_pass=true`
  - `explicit_policy_ids_for_components_pass=true`
  - `diagnostics_non_mutating_pass=true`
  (`outputs/p23/S025-p8-data-schema-safety-closure-2026-03-25-r2`).

---

## **Execution Mapping**

- [x] `P0` baseline import lock runner.
- [x] `P1` basin observer runner.
- [x] `P1b` topological element observer runner.
- [x] `P1c` topology relation graph runner.
- [x] `P1d` taxonomy readout runner.
- [x] `P1e` primitive-composition observer runner.
- [x] `P1e-v2` geometry-native primitive-composition observer runner.
- [x] `P1e-v3` plateau-complete primitive-composition observer runner.
- [x] `P1viz-a` single-step topology plate renderer.
- [x] `P1viz-b` checkpoint panel renderer.
- [ ] `P1viz-c` optional animation renderer.
- [x] `P1f-a` reinforcement observable emission runner.
- [x] `P1f-b` reinforcement growth-regime classifier runner.
- [x] `P2` degeneracy witness runner.
- [x] `P3` localization comparator runner.
- [x] `P4` persistence/re-merge runner.
- [x] `P5` integrated decision-table closure runner.
- [x] `P6` reinforcement-lens runner (`700 -> 1000`).
- [x] `P7` identity/basin-area sidecar runner.
- [x] `P8` data/schema/determinism + safety/discipline closure runner.

Status note:
- `P0` implemented and envelope/coverage-contract-hardened/validated (`outputs/p23/S001-p0-baseline-import-lock-2026-03-25-r10`).
- `P1` implemented/validated (`outputs/p23/S003-p1-basin-observer-2026-03-25-r4`).
- `P1b` implemented/validated (`outputs/p23/S033-p1b-topological-element-observer-2026-03-25-r1`, compare rerun `...-r2`).
- `P1c` implemented/validated (`outputs/p23/S035-p1c-topology-relation-2026-03-25-r1`, compare rerun `...-r2`).
- `P1d` implemented/validated (`outputs/p23/S040-p1d-taxonomy-readout-2026-03-25-r1`, compare rerun `...-r2`; step0 smoke `S041`).
- `P1e` implemented/validated (`outputs/p23/S059-p1e-primitive-composition-observer-adapt3-2026-03-25-r2`, adapt50 lane `outputs/p23/S060-p1e-primitive-composition-observer-adapt50-2026-03-25-r1`).
- `P1e-v2` implemented/validated (`outputs/p23/S062-p1e-v2-primitive-composition-observer-adapt3-2026-03-25-r4`, adapt50 lane `outputs/p23/S063-p1e-v2-primitive-composition-observer-adapt50-2026-03-25-r3`).
- `P1e-v3` implemented/validated and frozen as active reference (`outputs/p23/S211-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r6`).
- `P1viz-a` + `P1viz-b` implemented/validated from pre-run artifacts (`outputs/p23/S212-p1viz-ab-checkpoint-and-plate-adapt3-s202-execute-2026-03-30-r1`).
- `P1viz-c` remains optional/pending.
- `P1f-a` implemented/validated (`outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1`).
- `P1f-b` implemented/validated (`outputs/p23/S225-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r1`).
- `P2` implemented/validated (`outputs/p23/S004-p2-degeneracy-witness-2026-03-25-r2`).
- `P3` implemented/validated (`outputs/p23/S005-p3-daughter-localization-2026-03-25-r2`).
- `P4` implemented/validated (`outputs/p23/S006-p4-persistence-remerge-2026-03-25-r2`).
- `P5` implemented/validated (`outputs/p23/S007-p5-level-decision-table-2026-03-25-r4`).
- `P6` implemented/validated (`outputs/p23/S014-p6-reinforcement-lens-2026-03-25-r1`).
- `P7` implemented/validated (`outputs/p23/S024-p7-identity-basin-sidecar-2026-03-25-r1`).
- `P8` implemented/validated (`outputs/p23/S025-p8-data-schema-safety-closure-2026-03-25-r2`).
- Additional adapt50 lane execution (`S136` anchored) is green end-to-end:
  - `P0`: `outputs/p23/S008-p0-baseline-import-lock-adapt50-2026-03-25-r1`
  - `P1`: `outputs/p23/S009-p1-basin-observer-adapt50-2026-03-25-r1`
  - `P2`: `outputs/p23/S010-p2-degeneracy-witness-adapt50-2026-03-25-r1`
  - `P3`: `outputs/p23/S011-p3-daughter-localization-adapt50-2026-03-25-r1`
  - `P4`: `outputs/p23/S012-p4-persistence-remerge-adapt50-2026-03-25-r1`
  - `P5`: `outputs/p23/S013-p5-level-decision-adapt50-2026-03-25-r1`

---

## **Acceptance Boundary**

- Passing Paper-23A means:
  - theorem-to-code basin validation machinery is complete and evidence-backed.
- Passing Paper-23A does not imply:
  - unrestricted topology-changing reflexivity,
  - merge/reversal completeness,
  - claim-lane promotion.
