# Paper 31A - Adaptive Voxel Substrate Implementation Checklist

Status: in progress.

This checklist starts the P31 implementation branch. The purpose is to test the
adaptive spatial-capacity hypothesis raised by P30 Step 60. It should not modify
v22 or v23. Those remain fixed-grid evidence baselines.

## Boundary

- [x] Treat P31 as a new implementation family, not a v22/v23 patch.
- [x] Treat the target as a general voxel-based RC simulator, not a direct
      replacement of `simulation-v22-cuda.py`.
- [x] Use a separate simulator lineage:

```text
simulation-voxel-v1.py
simulation-voxel-v2.py
...
simulation-voxel-v1-cuda.py only after CUDA backend transition
```

- [x] Do not call the voxel line `simulation-v24-cuda.py`; v24 would imply a
      continuation of the fixed Cartesian mesh lineage.
- [x] Preserve v22/v23 outputs and claims as fixed-grid references.
- [x] Use the first 2D adaptive finite-volume prototype as a transition study:
      learn how to move from fixed-grid PDE stencils to face-based adaptive
      cells.
- [x] Do not mistake the transition prototype for the final voxel simulator.
- [x] Make mass conservation a hard invariant for every refinement and update.
- [x] Do not add manual split redistribution in the first adaptive substrate
      smoke tests.

Initial implementation artifact:

```text
simulations/active/simulation-voxel-v1.py
outputs/p31/simulation-voxel-v1-smoke-v1/
outputs/p31/simulation-voxel-v1-step5-refinement-smoke-v1/
tests/test_simulation_voxel_v1.py
```

Current high-resolution readiness branch:

```text
simulations/active/simulation-voxel-v8.py
outputs/p31/step24a-v8-scalable-face-index-readiness-v1/
tests/test_simulation_voxel_v8.py
```

Pass 1 boundary:

```text
CPU/reference transition prototype only.
Uniform 2D transport with conservative refinement overlay.
No unequal-face adaptive transport, no split topology, no CUDA.
```

## Step 1 - Substrate Boundary and Simulator Target

- [x] Define P31 as a general voxel/cell-based RC simulation branch.
- [x] State that v22/v23 remain fixed-grid baselines, not obsolete versions.
- [x] Record the initial implementation filename as `simulation-voxel-v1.py`.
- [x] Reserve `simulation-voxel-v1-cuda.py` or later `*-cuda.py` names for the
      first real CUDA-backed voxel implementation.
- [x] Separate three layers:

```text
transition prototype:
  minimal 2D adaptive finite-volume implementation for learning.

general voxel simulator:
  adaptive cell/voxel substrate with face-based transport and local scale.

comparative evidence:
  matched fixed-grid versus voxel runs after the voxel simulator is coherent.
```

- [x] Define what "voxel" means in P31:
      adaptive spatial capacity, local cell scale, conserved C mass, and
      face-based neighbor relations.
- [x] Define the theory-alignment contract before writing simulator code:

```text
C / Q
-> K[C]
-> g[K]
-> face flux J / F
-> conservative update of Q
```

- [x] Keep the primitive/derived boundary explicit:

```text
primitive:
  Q/C

derived:
  K, g, metric volume, gradients, basin labels, event pressure, support class
```

- [x] Record `R_i(t)` as support capacity / representational capacity:
      fixed in v22/v23, dynamic through refinement/coarsening in P31.

## Step 2 - Substrate Specification

- [x] Evaluate the candidate RC voxel definition:

```text
voxel:
  finite conservative coherence-support cell

primary stored quantity:
  Q_i, conserved coherence content

derived density:
  C_i = Q_i / volume(V_i)

exchange:
  explicit face flux F_ij only
```

- [x] Decide whether `Q_i` is conserved against geometric cell volume, induced
      metric volume, or both as separate measures.
- [x] For v1, split mass accounting explicitly:

```text
Q_i^E:
  Euclidean/control-volume coherence mass, primary conserved implementation
  quantity.

Q_i^g:
  induced-metric coherence mass estimate, diagnostic/correction layer.
```

- [x] Keep metric-volume semantics explicit. If `g[C]` changes, do not let the
      definition silently change what "conserved coherence" means.
- [ ] Define the full adaptive cell record:
      center, size, area, C mass, C density, metric/readback state, flux
      summaries, neighbor faces, lineage.
- [x] Define physical units for C mass versus C density.
- [x] Define face-neighbor topology for equal-size uniform cells.
- [ ] Define face-neighbor topology for unequal-size adaptive cells.
- [x] Make faces first-class objects rather than hidden stencil side effects.
- [x] Define face flux as the discrete constitutive/policy surface:

```text
F_ij = -F_ji
```

      except at declared boundary/source faces.
- [x] Define how fixed-grid initial fields are projected to v1 uniform cells.
- [ ] Define diagnostics that compare fixed-grid pixels to adaptive leaves.
- [ ] Define which v22/v23 concepts are translated, not copied:
      flux, projection, metric update, readback, domain/homeostat, events.
- [ ] Decide whether `chi_i` support state is part of v1 storage or a derived
      classifier:
      inactive, active, boundary, basin-core, saddle, null, exterior.
- [x] Decide whether v1 storage is dense uniform cells, sparse active cells, 2D
      quadtree leaves, or true 3D voxels.
- [ ] Define the full discrete active support complex `Omega_h(t)`:
      active voxels, boundary faces, connected components, holes, adjacency
      graph, and basin partitions.
- [x] Add minimal serialization requirements before running evidence tests:

```text
leaf topology
parent-child lineage
face graph
Q_i and C_i
face fluxes
refinement events
metric/readback summaries
RNG/config/envelope hashes
```

## Step 3 - Transition Prototype Update Skeleton

- [x] Implement a small CPU reference prototype first.
- [x] Compute flux across faces with face length and center-distance scaling.
- [x] Conserve total C mass under one update step.
- [x] Add nonnegative projection only if required, and document it as closure.
- [x] Write unit tests for mass conservation and face-pair antisymmetry.
- [x] Keep this prototype intentionally small; its purpose is to learn the
      update translation, not to claim v22/v23 replacement behavior.
- [x] Implement `metric_lag_mode = previous_step` for v1:

```text
derive K/g from current state;
compute face fluxes;
update Q conservatively;
derive C(t + dt);
update K/g for next step.
```

- [x] Keep sources, projection, clipping, and nonnegative closure declared as
      regime/control surfaces.

## Step 4 - Uniform-Cell Equivalence Smoke

- [x] Run the cell-based code with uniform cell size and refinement disabled.
- [x] Compare against fixed uniform finite-volume expectations on simple fields.
- [x] Check mass conservation, diffusion/flux direction, and stability.
- [x] Record expected mismatch from v22/v23 if the update is not identical.
- [x] Use this as a debugging rung only, not as a requirement that the voxel
      simulator exactly reproduces v22/v23.

Result:

```text
focused pytest:
  tests/test_simulation_voxel_v1.py
  4 passed

smoke run:
  outputs/p31/simulation-voxel-v1-smoke-v1/
  final q_e_rel_error: 1.3609623251044027e-16
```

## Step 5 - Refinement and Coarsening Semantics

- [x] Add v1 refinement trigger candidates:
      C density, gradient pressure, density+gradient, density+gradient+flux
      authority.
- [ ] Add event/split pressure as a refinement trigger source.
- [x] Implement conservative split into four children.
- [x] Start with equal or bilinear mass distribution before interpretive
      child redistribution.
- [x] Keep coarsening disabled until refinement behavior is understood.
- [x] Add v1 refinement telemetry:
      event count, effective support capacity, inherited child mass, child
      area, parent-child lineage, and conservation error.
- [ ] Add full adaptive telemetry:
      max depth, refined physical area by depth, and mass by depth.
- [x] Classify refinement as a substrate operation, not as an observer-supplied
      redistribution probe.
- [x] Record the boundary:

```text
refinement is not learning, abundance, spark, identity, or memory;
refinement only increases local representational capacity.
```

- [x] Add refinement causality checks:

```text
trigger computed from pre-refinement state
child initialization is conservative
post-refinement diagnostics distinguish inherited mass from new flux authority
```

Step 5 implementation result:

```text
implemented:
  refinement_mode=quadtree_overlay
  refinement_trigger=density|gradient|density_gradient|density_gradient_flux
  refinement_child_init=equal
  pre-refinement trigger scoring
  no repeated parent refinement
  serialized parent-child lineage
  refinement_events.jsonl
  refined_parent/refined_child arrays in state_final.npz

not implemented:
  child leaves do not yet participate in unequal-face adaptive transport
  coarsening disabled
  event/split pressure not wired as a trigger source yet
```

Verification:

```text
focused pytest:
  tests/test_simulation_voxel_v1.py
  7 passed

refinement smoke:
  outputs/p31/simulation-voxel-v1-step5-refinement-smoke-v1/
  final q_e_rel_error: 1.3609623251044027e-16
  refinement_event_count: 16
  refinement_q_e_conservation_error_max: 0.0
  support_capacity_total: 1072
```

## Step 6 - General Voxel Simulator Design Review

- [x] Review whether the transition prototype is still too fixed-grid-like.
- [x] Define what must be generalized before P31 evidence is meaningful:

```text
local cell scale in derivative/flux estimates
unequal neighbor faces
adaptive metric/readback support
event pressure over cells
domain/homeostat semantics without global fixed dx assumptions
serialization and replay of adaptive cell topology
```

- [x] Decide whether the next implementation remains 2D quadtree or should
      move toward a more general cell/voxel complex.

Artifact:

```text
experiments/scripts/p31_run_step6_general_voxel_simulator_design_review.py
outputs/p31/step6-general-voxel-simulator-design-review-v1/
```

Verdict/class:

```text
completed_analysis_only_design_review
v1_transition_overlay_insufficient_for_claim_evidence_v2_active_leaf_quadtree_required
```

Decision:

```text
freeze:
  simulation-voxel-v1.py as uniform-grid transition prototype with conservative
  refinement overlay.

next:
  simulation-voxel-v2.py as active-leaf 2D quadtree finite-volume solver.

do not do yet:
  Step 7 matched P30 Step 60E evidence run;
  3D voxel CUDA;
  arbitrary unstructured cell complex.
```

Required v2 state model:

```text
leaf_table:
  leaf_id, parent_id, level, center_x, center_y, dx, dy, area, Q_E, C,
  metric/readback summaries, derived support state.

face_table:
  face_id, left_leaf_id, right_leaf_id or boundary, normal axis, face length,
  center distance, boundary type, F_ij.
```

Minimum gate before Step 7:

```text
active leaves update Q_E through face fluxes
coarse-fine faces conserve flux
Q_E conservation passes uniform and refined smoke tests
refined child leaves can gain or lose flux authority after refinement
Omega_h topology is serialized
```

## Step 6A - simulation-voxel-v2 Active-Leaf Quadtree Skeleton

- [x] Create `simulations/active/simulation-voxel-v2.py`.
- [x] Keep v2 CPU/reference only.
- [x] Implement active leaf table.
- [x] Implement face table with internal and boundary faces.
- [x] Include coarse-fine face segmentation after refinement.
- [x] Apply one `F_ij` per internal face antisymmetrically to active leaves.
- [x] Replace refined parent leaves with four active child leaves.
- [x] Serialize:

```text
leaf_table.jsonl
face_table.jsonl
refinement_events.jsonl
omega_h_components.json
state_final.npz
telemetry.jsonl
metadata.json
```

- [x] Add v2 focused tests.
- [x] Run v2 active-leaf smoke.
- [x] Run Step 6A readiness classifier.

Artifacts:

```text
simulations/active/simulation-voxel-v2.py
tests/test_simulation_voxel_v2.py
outputs/p31/simulation-voxel-v2-step6a-active-leaf-smoke-v1/
experiments/scripts/p31_run_step6a_voxel_v2_step7_readiness.py
outputs/p31/step6a-voxel-v2-step7-readiness-v1/
```

Verification:

```text
focused pytest:
  tests/test_simulation_voxel_v1.py
  tests/test_simulation_voxel_v2.py
  12 passed

py_compile:
  simulation-voxel-v2.py
  p31_run_step6a_voxel_v2_step7_readiness.py
  passed
```

V2 smoke:

```text
q_e_rel_error: 0.0
leaf_count: 1384
face_count: 2872
internal_face_count: 2744
refinement_event_count: 120
refinement_q_e_conservation_error_max: 0.0
refined_child_active_leaf_count: 480
refined_child_flux_authority_total: 2.508108636731295
omega_h_component_count: 1
```

Readiness verdict:

```text
step7_preliminary_matched_comparison_unblocked_for_cpu_reference_v2
ready_for_step7: true
```

Boundary:

```text
Step 7 is unblocked as a CPU/reference matched substrate comparison only.
This does not promote abundance, adaptive carrier success, or CUDA readiness.
```

## Step 7 - P30 Step 60E Matched Blob Test

- [x] Recreate Step 60E controlled single Gaussian initial condition.
- [x] Recreate Step 60E controlled multi Gaussian initial condition.
- [x] Recreate Step 60E legacy blob source-mode projection if possible.
- [x] Run fixed-grid reference and adaptive substrate under matched declared
      envelope where meaningful.
- [x] Classify results as:

```text
adaptive_refined_active_carrier
adaptive_peak_with_passive_ghost
adaptive_mass_conservation_failure
adaptive_numerical_instability
fixed_grid_equivalence_only
```

Artifact:

```text
experiments/scripts/p31_run_step7_matched_blob_substrate_comparison.py
outputs/p31/step7-matched-blob-substrate-comparison-v1/
```

Result:

```text
step7_all_sources_adaptive_refined_active_carrier_candidates_cpu_reference
```

Class counts:

```text
adaptive_refined_active_carrier_candidate_cpu_reference: 3
```

Pair classifications:

```text
controlled_single_gaussian_bg045_ratio010:
  adaptive_refined_active_carrier_candidate_cpu_reference

controlled_multi_gaussian_bg045_ratio010:
  adaptive_refined_active_carrier_candidate_cpu_reference

legacy_blob_config_deterministic_seed2701:
  adaptive_refined_active_carrier_candidate_cpu_reference
```

Key diagnostics:

```text
controlled single:
  refined_child_flux_fraction: 0.269758
  nonpeak_flux_fraction: 0.996696

controlled multi:
  refined_child_flux_fraction: 0.263121
  nonpeak_flux_fraction: 0.997651

legacy blob:
  refined_child_flux_fraction: 0.518858
  nonpeak_flux_fraction: 0.977944
  top_area_q_fraction_delta: -0.004371
```

Boundary:

```text
This is CPU/reference substrate evidence only.
It does not prove abundance, recurrent basin multiplication, CUDA readiness,
or long response-window persistence.
```

## Step 7A - Response-Window and Ghost-Control Classifier

```text
Artifact:
  experiments/scripts/p31_run_step7a_response_window_ghost_control_classifier.py
  outputs/p31/step7a-response-window-ghost-control-classifier-v1/

purpose:
  classify whether the active refined carrier candidate persists through the
  response window and rejects passive-ghost controls.
```

- [x] Load Step 7 matched reference/adaptive pairs.
- [x] Require Step 7 candidate status before strengthening.
- [x] Check post-refinement response-window persistence.
- [x] Check refined-child flux authority is material.
- [x] Check matched reference has no refined-child flux authority.
- [x] Check top-area mass concentration does not explain the adaptive signal.
- [x] Check non-peak flux authority survives by physical area.

Result:

```text
step7a_response_window_candidate_stable_and_passive_ghost_control_rejected
```

Class counts:

```text
response_window_active_refined_carrier_candidate_ghost_control_rejected: 3
```

Key diagnostics:

```text
controlled single:
  post_refinement_window_count: 3
  min_refined_child_flux_authority_total: 0.073858
  refined_child_flux_fraction: 0.269758
  top_area_q_fraction_delta: 0.000000

controlled multi:
  post_refinement_window_count: 3
  min_refined_child_flux_authority_total: 0.053979
  refined_child_flux_fraction: 0.263121
  top_area_q_fraction_delta: 0.000000

legacy blob:
  post_refinement_window_count: 3
  min_refined_child_flux_authority_total: 5.643144
  refined_child_flux_fraction: 0.518858
  top_area_q_fraction_delta: -0.004371
```

Boundary:

```text
CPU/reference response-window classifier only.
No abundance, recurrent multiplication, CUDA readiness, or long-window
persistence claim.
```

Current next step:

```text
Step 8 - Active Carrier Diagnostics

purpose:
  deepen the active-carrier classification now that the short response-window
  passive-ghost control has been rejected.
```

## Step 8 - Active Carrier Diagnostics

- [x] Measure top-mass concentration by physical area, not only leaf count.
- [x] Measure non-peak C mass share.
- [x] Measure non-peak flux authority share.
- [x] Measure metric ghost support over low-C leaves.
- [x] Record that true readback support is not yet implemented in
      `simulation-voxel-v2.py`.
- [x] Measure whether refinement preserves active body authority after the
      concentration turn.
- [x] Require the metric-only `adaptive_refined_active_carrier` candidate to
      pass all available minimum criteria:

```text
local refinement occurred
total Q^E mass conserved
post-refinement flux authority distributed across multiple leaves/faces
non-peak leaves carry nontrivial C/J authority by physical area
metric support is not only passive ghost
pattern persists for declared response window
matched no-refinement reference has no refined-child authority
```

Artifact:

```text
experiments/scripts/p31_run_step8_active_carrier_diagnostics.py
outputs/p31/step8-active-carrier-diagnostics-v1/
```

Result:

```text
step8_active_carrier_diagnostic_pass_metric_only_readback_unimplemented
```

Class counts:

```text
active_refined_carrier_metric_only_pre_turn_candidate: 2
active_refined_carrier_metric_only_post_turn_candidate: 1
```

Key diagnostics:

```text
controlled single:
  concentration_turn_detected: false
  nonpeak_q_fraction: 0.987874
  nonpeak_flux_authority_fraction: 0.996696
  refined_child_flux_authority_fraction: 0.269758
  low_c_metric_excess_fraction: 0.356688
  low_c_flux_authority_fraction: 0.278372

controlled multi:
  concentration_turn_detected: false
  nonpeak_q_fraction: 0.988568
  nonpeak_flux_authority_fraction: 0.997651
  refined_child_flux_authority_fraction: 0.263121
  low_c_metric_excess_fraction: 0.466748
  low_c_flux_authority_fraction: 0.390813

legacy blob:
  concentration_turn_detected: true
  nonpeak_q_fraction: 0.938322
  nonpeak_flux_authority_fraction: 0.977944
  refined_child_flux_authority_fraction: 0.518858
  low_c_metric_excess_fraction: 0.164506
  low_c_flux_authority_fraction: 0.113514
```

Boundary:

```text
This is a metric-only CPU/reference active-carrier diagnostic.
It does not promote a full readback-supported carrier, abundance, recurrent
multiplication, CUDA readiness, or direct v22/v23 evidence.
```

## Step 8A - Voxel-v3 Full RC Loop Structure

Rationale:

```text
Step 9 already deals with splits. Running split topology from voxel-v2 would be
premature because v2 had only metric-only adaptive transport. Splits, sparks,
and Hessian-based support need a fuller RC loop surface first.
```

- [x] Implement `simulation-voxel-v3.py` as a separate voxel lineage version.
- [x] Preserve conservative `Q_E` transport over active leaves.
- [x] Add adaptive gradient, Hessian, Laplacian, and curvature diagnostics.
- [x] Add lagged face-flux readback vector and `rb_term` tensor.
- [x] Add `K_raw` operator tensor and regularized inverse metric.
- [x] Use the inverse metric in face flux.
- [x] Add spark-score and split-pressure diagnostics.
- [x] Add split-pressure-aware refinement trigger options.
- [x] Serialize Hessian, readback, operator, metric, spark, and split-pressure
      fields.
- [x] Validate v3 with Step 7 source families before Step 9.

Artifact:

```text
simulations/active/simulation-voxel-v3.py
experiments/scripts/p31_run_step8a_voxel_v3_rc_loop_smoke.py
outputs/p31/step8a-voxel-v3-rc-loop-smoke-v1/
```

Result:

```text
step8a_voxel_v3_rc_loop_ready_for_step9_cpu_reference
```

Class counts:

```text
voxel_v3_rc_loop_ready_for_split_pressure_topology_tests_cpu_reference: 3
```

Key diagnostics:

```text
controlled single:
  q_e_rel_error: 0.000000e+00
  hessian_norm_p95: 1.620039e-02
  rb_term_trace_p95: 6.000001e-01
  operator_det_k_min: 3.134080e-03
  spark_candidate_count: 22
  split_pressure_candidate_count: 14
  refinement_event_count: 120
  refined_child_flux_authority_total: 8.224179e-01

controlled multi:
  q_e_rel_error: 0.000000e+00
  hessian_norm_p95: 9.215865e-03
  rb_term_trace_p95: 6.000000e-01
  operator_det_k_min: 2.534380e-03
  spark_candidate_count: 21
  split_pressure_candidate_count: 14
  refinement_event_count: 120
  refined_child_flux_authority_total: 4.839145e-01

legacy blob:
  q_e_rel_error: 0.000000e+00
  hessian_norm_p95: 8.681213e-01
  rb_term_trace_p95: 6.000006e-01
  operator_det_k_min: 3.132754e-06
  spark_candidate_count: 21
  split_pressure_candidate_count: 14
  refinement_event_count: 120
  refined_child_flux_authority_total: 1.728795e+01
```

Boundary:

```text
This validates CPU/reference v3 loop structure only.
It does not execute splits, prove abundance, prove recurrent multiplication,
establish CUDA readiness, or prove v22/v23 equivalence.
```

Current next step:

```text
Step 9 - Split Without Manual Redistribution

purpose:
  use simulation-voxel-v3 to test whether event/split pressure can change
  adaptive topology or local carrier relation without explicit post-split
  redistribution.
```

## Step 9 - Split Without Manual Redistribution

- [x] Use `simulation-voxel-v3.py`.
- [x] Add conservative split execution:
      existing leaf ownership partition plus cross-daughter face barriers.
- [x] Add split/event pressure as the execution trigger surface.
- [x] Do not manually redistribute C/Q_E across daughter objects.
- [x] Ask whether the adaptive topology itself creates post-split difference.
- [x] Run paired no-split/split controls over the Step 7 source families.
- [x] Classify:

```text
split_telemetry_only
split_refinement_scar
split_refined_active_pair_barrier_coupled_candidate
split_refined_active_pair_topology_separated_candidate
split_recurrent_refinement_pair
```

Artifact:

```text
experiments/scripts/p31_run_step9_split_without_manual_redistribution.py
outputs/p31/step9-split-without-manual-redistribution-v1/
```

Result:

```text
step9_mixed_conservative_split_pair_candidates
```

Class counts:

```text
split_refined_active_pair_barrier_coupled_candidate: 2
split_refined_active_pair_topology_separated_candidate: 1
```

Key diagnostics:

```text
controlled single:
  split_event_count: 1
  split_barrier_face_count: 1
  split_owned_leaf_count: 9
  omega_h_component_count_control: 1
  omega_h_component_count_split: 1
  daughter_q_balance: 0.812959
  daughter_flux_balance: 0.730350

controlled multi:
  split_event_count: 1
  split_barrier_face_count: 5
  split_owned_leaf_count: 31
  omega_h_component_count_control: 1
  omega_h_component_count_split: 1
  daughter_q_balance: 0.936065
  daughter_flux_balance: 0.868629

legacy blob:
  split_event_count: 1
  split_barrier_face_count: 20
  split_owned_leaf_count: 444
  omega_h_component_count_control: 1
  omega_h_component_count_split: 2
  daughter_q_balance: 0.773979
  daughter_flux_balance: 0.876683
```

Boundary:

```text
CPU/reference conservative split execution only.
No authored pair shaping, no Q_E copy/move between daughters, no reproduction,
no abundance, no recurrent multiplication, no CUDA readiness, and no v22/v23
equivalence claim.
```

## Step 9A - simulation-voxel-v4 v22-Core Parity Readiness

Rationale:

```text
Before asking whether fixed dx is the wrong RC substrate, the voxel line must
avoid comparing different equations. simulation-voxel-v3 proved adaptive
refinement/split topology, but its transport was adaptive diffusion. Step 9A
creates simulation-voxel-v4.py so the first dx comparison can use a bounded
v22-core parity slice.
```

- [x] Create `simulations/active/simulation-voxel-v4.py`.
- [x] Keep v3 frozen as the split-topology reference.
- [x] Add `transport_mode=v22_core`:

```text
phi -> grad(phi) -> C-weighted guarded J -> RK2 update -> projection
```

- [x] Keep `transport_mode=diffusion` available for continuity checks.
- [x] Add v22-like metric update semantics:

```text
K_raw = lam*C*g + xi*grad_outer + zeta*J_outer
regularized inverse
metric_blend update
```

- [x] Add `boundary_mode=periodic|closed`.
- [x] Add `projection_mode=off|q_e|metric_mass`.
- [x] Report both mass measures:

```text
q_e_total / q_e_rel_error
metric_mass_total / metric_mass_rel_error
```

- [x] Add explicit depth telemetry:

```text
leaf_count_by_level
area_by_level
q_e_by_level
metric_mass_by_level
flux_by_level
```

- [x] Add v4 focused tests.
- [x] Run Step 9A parity-readiness smoke over the Step 7 source families.

Artifacts:

```text
simulations/active/simulation-voxel-v4.py
tests/test_simulation_voxel_v4.py
experiments/scripts/p31_run_step9a_voxel_v4_parity_readiness.py
outputs/p31/step9a-voxel-v4-v22-core-parity-readiness-v1/
```

Result:

```text
step9a_voxel_v4_ready_for_bounded_dx_substrate_comparison_cpu_reference
```

Class counts:

```text
voxel_v4_v22_core_parity_ready_cpu_reference: 3
```

Key diagnostics:

```text
controlled single:
  metric_mass_rel_error: 0.000000e+00
  q_e_rel_error: 9.773660e-01
  face_flux_l1: 1.851388e+03
  leaf_count_by_level: {"0": 904, "1": 480}

controlled multi:
  metric_mass_rel_error: 0.000000e+00
  q_e_rel_error: 9.856729e-01
  face_flux_l1: 2.019026e+03
  leaf_count_by_level: {"0": 904, "1": 480}

legacy blob:
  metric_mass_rel_error: 0.000000e+00
  q_e_rel_error: 9.970445e-01
  face_flux_l1: 1.234746e+03
  leaf_count_by_level: {"0": 904, "1": 480}
```

Interpretation:

```text
Step 9A closes the parity-readiness gap for a bounded dx-substrate comparison.
It does not prove v22/v23 equivalence. It exposes a key distinction: in
v22-core parity mode metric mass is projected, while Q_E remains visible as
voxel substrate mass. The large Q_E relative error is therefore a diagnostic
warning, not a failed Step 9A gate.
```

Verification:

```text
focused pytest:
  tests/test_simulation_voxel_v1.py
  tests/test_simulation_voxel_v2.py
  tests/test_simulation_voxel_v3.py
  tests/test_simulation_voxel_v4.py
  19 passed
```

## Step 10 - Claim Review

- [x] Decide whether adaptive spatial capacity is a material axis for RC
      abundance.
- [x] Separate implementation success from theory proof.
- [x] Audit mass semantics exposed by Step 9A:

```text
Is v22 metric-mass projection an implementation error,
or a coherent consequence of expressing RC PDE dynamics on a fixed-dx mesh
that cannot change local support capacity?
```

- [x] Compare both mass readings before any substrate claim:

```text
metric_mass:
  v22-style projected invariant.

Q_E:
  voxel substrate mass stored by adaptive cells.

required classification:
  metric-only preservation;
  substrate-mass active retention;
  metric-volume artifact;
  adaptive-carrier relation change;
  unresolved mass-semantics mismatch.
```

- [x] Answer the operational mass/geometry questions directly:

```text
Did adaptive voxels preserve the v22 metric invariant?

Did adaptive voxels retain substrate mass as distributed cell content?

Did apparent concentration improve because geometry/metric volume changed,
or because actual voxel-cell support stayed active?
```

- [x] Compare against P30 fixed-grid classes:
      peak/body/ghost, active body retention, delayed-turn window, split
      feedback difference.
- [x] Record whether P31 should continue into CUDA implementation or remain a
      CPU/reference substrate study.

Result:

```text
artifact:
  outputs/p31/step10-claim-review-v1/

classification:
  step10_claim_review_material_axis_but_mass_semantics_blocks_substrate_claim

adaptive_capacity:
  adaptive_spatial_capacity_material_axis_cpu_reference_non_promoting

mass_semantics:
  metric_invariant_preserved_with_active_but_nonconserved_substrate_mass

claim_ceiling:
  P31 diagnostic / design readiness only
```

Operational answers:

```text
metric invariant:
  preserved in Step 9A; max metric_mass_rel_error = 0.

substrate mass:
  not retained under v22-core metric projection; Q_E rel error stayed high
  (mean approximately 0.9867), although level-1 cells retained nonzero Q_E and
  flux.

concentration reading:
  mixed. Q_E-conserving v2/v3 rows support active distributed voxel support,
  while v22-core parity rows remain dominated by metric-volume semantics.

v22 metric-mass projection:
  classified as coherent fixed-mesh implementation semantics, not an obvious
  bug and not a proof of RC abundance sufficiency.
```

Next:

```text
Step 11 - Bounded dx-substrate comparison design.

Keep metric mass and Q_E separate. A voxel result that preserves only metric
mass while losing substrate mass must not be promoted.
```

## Step 11 - Bounded Fixed-dx Substrate Comparison

- [x] Implement bounded Step 11 runner.
- [x] Use simulation-voxel-v4 v22-core transport.
- [x] Keep projection lanes separate:
      `metric_mass` and `q_e`.
- [x] Include fixed coarse, adaptive-on, and fixed-fine budget controls.
- [x] Use the three carried source families:
      controlled single, controlled multi, legacy blob.
- [x] Classify by physical-area carrier authority, not leaf count.
- [x] Record refined-child and coarse-fine flux participation.
- [x] Block fixed-dx promotion unless adaptive beats fixed coarse and fixed
      fine while preserving declared mass semantics.

Runner:

```text
experiments/scripts/p31_run_step11_bounded_dx_substrate_comparison.py
```

Artifact:

```text
outputs/p31/step11-bounded-dx-substrate-comparison-v1/
```

Result:

```text
classification:
  step11_invalid_mass_or_parity_failure

class_counts:
  adaptive_refinement_active_but_no_fixed_dx_limiter_signal: 3
  invalid_mass_or_parity_failure: 3

row_count:
  18

claim_ceiling:
  P31 CPU/reference diagnostic only
```

Interpretation:

```text
Metric-mass lane:
  valid parity lane.
  metric invariant preserved.
  refined leaves carried active transport.
  adaptive did not beat fixed coarse or fixed-fine controls on physical-area
  active carrier metrics.

Q_E lane:
  did not provide retained-substrate-mass promotion.
  controlled adaptive rows lost approximately 1.8-2.5 percent Q_E.
  legacy blob rows had large Q_E errors across fixed and adaptive branches.

Step 11 therefore does not support a fixed-dx material-limiter claim.
It shows active adaptive refinement without carrier-authority improvement over
fixed controls, plus an unresolved Q_E mass-semantics boundary.
```

Next:

```text
Step 12 - Step 11 Boundary Reclassification.

Classify whether the limiter is:
  projection semantics;
  fixed-fine resolution equivalence;
  refinement trigger placement;
  Q_E clipping/nonconservation;
  or authority concentration caused by adaptive refinement itself.
```

## Step 12 - Step 11 Boundary Reclassification

- [x] Record corrected Step 11 interpretation.
- [x] Reclassify the primary blocker as Q_E integrator contract failure.
- [x] Demote fixed-fine and authority-concentration readings to secondary
      diagnostics until Q_E conservation is fixed.
- [x] Block fixed-dx substrate claims until the Q_E lane is genuinely
      conservative.

Corrected interpretation:

```text
Step 11 did not falsify the adaptive voxel hypothesis.

Step 11 falsified the current v4 Q_E-conservative v22_core lane as a valid
substrate-comparison instrument.
```

Primary classification:

```text
q_e_clipping_nonconservation_blocks_voxel_substrate_claim
```

Secondary observations:

```text
fixed_fine_equivalence_not_beaten
authority_concentration_from_refinement
projection_semantics_split_between_metric_mass_and_q_e
```

Claim rule:

```text
No fixed-dx substrate claim until the Q_E lane is genuinely conservative.
```

Result:

```text
artifact:
  outputs/p31/step12-boundary-reclassification-v1/

classification:
  step12_boundary_reclassification_qe_integrator_contract_failure
```

## Step 12A - simulation-voxel-v5 Q_E-Conservative Transport

- [x] Copy v4 to `simulations/active/simulation-voxel-v5.py`.
- [x] Preserve v4 unchanged as the Step 9A/10/11 evidence line.
- [x] Replace the ambiguous `projection_mode="q_e"` semantics with an explicit
      Q_E-conservative transport/mass closure.
- [x] Add positivity-preserving conservative face-flux limiting before mass
      update.
- [x] Remove or gate any silent post-update clipping that destroys Q_E.
- [x] Serialize the closure mode in metadata and telemetry.

Preferred semantics:

```text
mass_closure:
  metric_mass_projection
  qe_conservative
  none_diagnostic
```

Core limiter:

```text
For each leaf i:
  outgoing_i = dt * sum(outgoing positive face transfers)

  if outgoing_i > Q_i:
    scale all outgoing transfers from i by Q_i / outgoing_i

Then apply the face update antisymmetrically.
```

Implementation:

```text
simulations/active/simulation-voxel-v5.py

mass_closure:
  qe_conservative
  metric_mass_projection
  none_diagnostic
```

## Step 12B - Q_E Conservation Contract Tests

- [x] Closed-boundary random positive Q conserves Q_E under one v22-core update.
- [x] Periodic-boundary seam faces conserve Q_E.
- [x] Coarse-fine interface flux updates conserve Q_E.
- [x] Overshoot case prevents negative leaves without changing total Q_E.
- [x] Q_E-conservative closure keeps total Q_E within tolerance over a short
      window.
- [x] Tests reject hidden mass injection/deletion after clipping.

Required status before Step 12D:

```text
all v5 Q_E conservation contract tests pass.
```

Verification:

```text
tests/test_simulation_voxel_v4.py
tests/test_simulation_voxel_v5.py
9 passed
```

Artifact:

```text
outputs/p31/step12b-qe-conservation-contract-v1/

classification:
  step12b_qe_conservation_passes_but_instability_boundary_present

class_counts:
  q_e_conserved_without_limiter_activity: 2
  q_e_conserved_with_bounded_limiter_activity: 1
  q_e_conserved_but_flux_limited_instability_boundary: 1
```

## Step 12C - Flux-Limiter Telemetry and Stability Boundary

- [x] Report `max_outflow_fraction`.
- [x] Report `limited_leaf_count`.
- [x] Report `limited_face_count`.
- [x] Report `total_flux_before_limiting`.
- [x] Report `total_flux_after_limiting`.
- [x] Report `flux_limited_fraction`.
- [x] Report `dt_cfl_suggested`.
- [x] Classify heavy limiter dependence separately from clean conservation.

Boundary class:

```text
q_e_conserved_but_flux_limited_instability_boundary
```

This class is non-promoting. It means the integrator preserved Q_E only by
severely suppressing the intended transport.

## Step 12D - Rerun Bounded Step 11 with v5

- [x] Use `simulation-voxel-v5.py`.
- [x] Keep the bounded Step 11 source set:
      controlled single, controlled multi, legacy blob.
- [x] Keep fixed coarse, adaptive-on, and fixed-fine budget controls.
- [x] Run a valid `qe_conservative` lane.
- [x] Include `metric_mass_projection` lane for v22-style comparison.
- [x] Defer `none_diagnostic` lane; the Q_E-conservative lane already exposed
      a limiter-dominated boundary.
- [x] Promote only if adaptive support improves physical-area active carrier
      authority over both fixed controls while the Q_E-conservative lane is
      valid.

Promotion rule:

```text
No fixed-dx material-limiter candidate without:
  valid Q_E conservation;
  refined leaves carrying transport;
  adaptive physical-area carrier improvement over fixed coarse;
  adaptive physical-area carrier improvement over fixed fine;
  passive ghost rejection;
  limiter telemetry not dominated by severe flux suppression.
```

Result:

```text
artifact:
  outputs/p31/step12d-bounded-dx-substrate-comparison-v5-v1/

classification:
  step12d_qe_conserved_but_flux_limited_instability_boundary_non_promoting

class_counts:
  adaptive_refinement_active_but_no_fixed_dx_limiter_signal: 3
  q_e_conserved_but_flux_limited_instability_boundary: 3
```

Interpretation:

```text
v5 fixes the conservation contract.

It does not promote the fixed-dx hypothesis yet. The Q_E-conservative adaptive
rows conserve Q_E, but they are limiter-heavy and still do not beat fixed
coarse/fine controls on physical-area active carrier authority.
```

## Step 12E - CFL/Flux-Limiter Regime Refinement

- [x] Search the older fixed-grid PDE clamping lineage and record the
      applicable solution pattern.
- [x] Classify the v5 Q_E limiter as the voxel analogue of old
      clamp/saturation validity boundaries when limiter activity dominates.
- [x] Do not add new geometry yet.
- [x] Find a v5 Q_E-conservative regime where limiter activity is bounded.
- [x] Sweep only the stability/transport knobs needed to reduce limiter
      dominance:
      `dt`, `core_mobility`, `v_guard_ref_multiplier`, `j_guard_radius_max`,
      refinement threshold/cadence.
- [x] Require Q_E conservation and active refined transport.
- [x] Require `flux_limited_fraction` and `max_outflow_fraction` below declared
      bounds before reopening fixed-dx material-limiter comparison.

Historical clamp lesson:

```text
artifact:
  outputs/p31/step12e-historical-clamp-lesson-v1/

classification:
  historical_clamp_lesson_maps_voxel_limiter_to_saturation_validity_boundary
```

Old solution pattern:

```text
do not accept clamp-heavy rows as winners;
emit clamp/saturation/CFL telemetry;
make saturation a validity boundary;
move the run into a CFL/guarded, non-clamp-dominated envelope;
only then reopen mechanism/substrate claims.
```

P31 translation:

```text
The v5 limiter is allowed as a safety mechanism.
It is disqualifying as claim evidence when it dominates transport.
```

Step 12E should therefore find:

```text
non_limiter_dominated_qe_transport
```

before any new geometry or fixed-dx substrate comparison.

Target class:

```text
qe_conservative_active_transport_non_limiter_dominated_candidate
```

Result:

```text
artifact:
  outputs/p31/step12e-cfl-flux-limiter-regime-refinement-v1/

classification:
  step12e_paired_non_limiter_dominated_qe_transport_candidate

class_counts:
  flux_limiter_saturation_invalid: 7
  flux_limiter_warning_active_transport: 2
  non_limiter_dominated_qe_transport_candidate: 15
```

Reusable envelope:

```text
dt_half:
  dt = 0.025
  core_mobility = 0.20
  refinement_threshold_quantile = 0.99
  refinement_max_events_per_step = 4
  flux_limited_fraction = 0 on both controlled sources
  max_outflow_fraction < 1.25 on both controlled sources
  refined_child_flux_authority_fraction > 0.96 on both controlled sources
```

Interpretation:

```text
Step 12D exposed a CFL/transport envelope failure, not a voxel-RC rejection.
The historical clamp remedy applies: reduce timestep pressure until the
limiter becomes unnecessary while active transport remains.
```

## Step 12F - Clean-Envelope Fixed/Adaptive/Fine Comparison

- [x] Reuse only the Step 12E clean `dt_half` envelope first.
- [x] Keep the controlled single and controlled multi source shapes.
- [x] Rerun fixed coarse, adaptive-on, and fixed-fine budget branches.
- [x] Keep `mass_closure=qe_conservative`.
- [x] Require all compared branches to be non-limiter-dominated.
- [x] Ask whether adaptive support improves active carrier authority over both
      fixed controls under the clean envelope.

Target class:

```text
clean_envelope_fixed_dx_material_limiter_candidate
```

Result:

```text
artifact:
  outputs/p31/step12f-clean-envelope-fixed-adaptive-fine-comparison-v1/

classification:
  step12f_clean_envelope_active_refinement_without_fixed_dx_signal

class_counts:
  clean_envelope_active_refinement_without_fixed_dx_signal: 2
```

Interpretation:

```text
The clean envelope works: Q_E is conserved without limiter dominance and
refined leaves carry transport.

But adaptive support does not beat fixed coarse/fine controls on distributed
active carrier authority.
```

Important observation:

```text
adaptive_on greatly increases face_flux_l1:
  single source: 399.413419 vs fixed coarse 0.259706
  multi source: 1147.792999 vs fixed coarse 0.511140

but it localizes flux authority:
  flux_effective_area_fraction stays low;
  passive_ghost_index is high;
  distributed active carrier score is lower than fixed controls.
```

## Step 12G - Localized Flux Amplification Classifier

- [x] Use Step 12F outputs only; no new simulation first.
- [x] Classify whether clean adaptive refinement is:
      localized flux amplification,
      concentration failure,
      event-locality precursor,
      or distributed carrier authority loss.
- [x] Separate "adaptive did not improve distributed carrier authority" from
      "adaptive produced no useful RC signal."
- [x] Decide whether the next voxel target should be distributed abundance or
      local event/split support.

Target class:

```text
clean_refined_flux_localization_object
```

Result:

```text
artifact:
  outputs/p31/step12g-localized-flux-amplification-classifier-v1/

classification:
  step12g_paired_clean_refined_flux_localization_event_pressure_precursor

class_counts:
  clean_refined_flux_localization_event_pressure_precursor: 2
```

Interpretation:

```text
Clean adaptive voxels do not improve distributed carrier authority in Step 12F.
They do produce localized flux amplification aligned with spark/split pressure
inside refined children.
```

This changes the next target:

```text
not first:
  fixed-dx distributed abundance claim.

next:
  event-locality / split-support capacity under the clean envelope.
```

## Step 12H - Clean-Envelope Split-Support Check

- [x] Keep the Step 12E/12F clean `dt_half` envelope.
- [x] Compare fixed coarse, adaptive-on, and fixed-fine branches under
      split execution.
- [x] Ask whether the adaptive event-locality precursor produces a split event
      or split-local consequence that fixed controls do not.
- [x] Keep `mass_closure=qe_conservative` and require branch cleanliness.
- [x] Treat split execution and post-split consequence as separate rungs.

Target classes:

```text
clean_adaptive_split_execution_advantage
clean_adaptive_post_split_local_consequence
clean_event_locality_without_split_consequence
```

Result:

```text
artifact:
  outputs/p31/step12h-clean-envelope-split-support-check-v1/

classification:
  step12h_mixed_clean_adaptive_split_support_advantage

class_counts:
  clean_adaptive_split_locality_advantage: 1
  clean_event_locality_without_split_advantage: 1
```

Interpretation:

```text
Fixed controls also execute splits, so the split policy is too broad for a
clean adaptive-specific split-execution claim.

Adaptive rows still show stronger split locality:
  split parent refined-leaf fraction = 1.0 in both controlled sources;
  split pressure ratio vs fixed controls = 8.85 for single and 87.24 for multi.
```

## Step 12I - Mixed Split-Support Boundary Classifier

- [x] Use Step 12H outputs first; no new simulation unless classification
      requires it.
- [x] Separate:
      broad split-policy execution,
      adaptive-specific split locality,
      post-split geometric consequence,
      and actual recurrent/reproductive behavior.
- [x] Decide whether the next executable step should tune split policy,
      audit post-split consequence, or return to voxel substrate design.

Target class:

```text
broad_split_policy_with_adaptive_locality_advantage
```

Result:

```text
artifact:
  outputs/p31/step12i-mixed-split-support-boundary-classifier-v1/

classification:
  broad_split_policy_with_adaptive_locality_advantage_non_promoting
```

Interpretation:

```text
Split execution is broad: fixed coarse, adaptive, and fixed-fine branches all
execute splits.

Adaptive locality is still present: adaptive split parents are refined leaves
and adaptive split pressure is much stronger than fixed controls.

Post-split consequence is not yet audited.
```

## Step 12J - Post-Split Consequence Audit

- [x] Use Step 12H split rows and Step 12F no-split rows first.
- [x] Compare adaptive split vs adaptive no-split.
- [x] Compare fixed split vs fixed no-split.
- [x] Ask whether adaptive refined-child split execution produces a distinct
      post-split geometry/consequence beyond broad policy execution.
- [x] Do not tune split policy before this classification.

Target classes:

```text
adaptive_refined_child_split_has_post_split_consequence
broad_split_execution_without_adaptive_consequence
split_policy_too_broad_for_p31_claims
```

Result:

```text
artifact:
  outputs/p31/step12j-post-split-consequence-audit-v1/

classification:
  step12j_paired_adaptive_refined_child_split_consequence_candidate_freeze_coupled

class_counts:
  adaptive_refined_child_split_consequence_candidate_freeze_coupled: 2
```

Interpretation:

```text
Adaptive split execution produces large face-flux rechanneling while fixed
branches remain nearly unchanged.

However, the consequence is coupled to split_freeze_refinement_after_execute.
```

## Step 12K - Split Barrier Versus Refinement-Freeze Ablation

- [x] Rerun the clean split rows with
      `split_freeze_refinement_after_execute=false`.
- [x] Keep the same `dt_half`, Q_E-conservative, v22-core envelope.
- [x] Compare no-freeze split against Step 12H freeze-on split.
- [x] Ask whether adaptive post-split consequence survives without the
      refinement-freeze coupling.
- [x] Keep fixed controls in the comparison.

Target classes:

```text
adaptive_split_barrier_consequence_survives_without_freeze
adaptive_split_consequence_depends_on_refinement_freeze
split_consequence_absent_without_freeze
```

Result:

```text
artifact:
  outputs/p31/step12k-split-freeze-ablation-v1/

classification:
  step12k_adaptive_split_consequence_depends_on_refinement_freeze

class_counts:
  adaptive_split_consequence_depends_on_refinement_freeze: 2
```

Interpretation:

```text
Adaptive split barriers still execute with refined split parents when
refinement freeze is disabled.

The large adaptive post-split face-flux consequence does not survive.
```

Current Step 12 boundary:

```text
clean Q_E transport:
  achieved.

localized event/split pressure:
  achieved.

adaptive-specific split execution:
  not achieved; split policy is broad.

barrier-only post-split consequence:
  not achieved in this slice.

freeze-coupled split consequence:
  achieved but non-promoting.
```

Next:

```text
Stop the current split-consequence branch.
Return to P31 design question:
  what endogenous post-split coupling would make split consequence native
  without policy freeze?
```

Scope correction:

```text
Step 12E-K used blob-like controlled substrate probes.
They were not split-generating geometries.
```

Interpretation:

```text
Blobs are valid for fixed dx vs voxel substrate comparison.
They are not valid as the main split/reproduction geometry.

The split tension observed in Step 12 is therefore a useful surprise
diagnostic, not a failed split-generation experiment.
```

## Step 13 - Split-Preparing Geometry Import From P30 Step 49+

- [x] Review P30 Step 49+ geometry/susceptibility classes and select one
      minimal split-preparing geometry family.
- [x] Do not import probe-only support as proof; use it only to define what
      native geometry should approximate.
- [x] Translate the selected geometry into a voxel-v5 source/regime without
      changing the Q_E conservation contract.
- [x] Compare fixed coarse, adaptive-on, and fixed-fine branches under the
      clean Step 12E envelope.
- [x] Classify split locality and post-split consequence separately.

Candidate source classes from P30:

```text
source-state local C/polarity susceptibility;
bounded single-bipolar difference;
split-local two-center map;
no-probe precondition without post-split difference.
```

Target question:

```text
Does adaptive voxel support change the split-locality or post-split consequence
boundary when the source is actually split-preparing, rather than blob-like?
```

Result:

```text
artifact:
  outputs/p31/step13-split-preparing-geometry-panel-v1/

classification:
  step13_split_preparing_geometry_adaptive_locality_without_barrier_consequence

class_counts:
  split_preparing_geometry_adaptive_locality_without_barrier_consequence: 1
  split_preparing_geometry_broad_split_execution_no_adaptive_specificity: 2
  split_preparing_geometry_limiter_or_conservation_invalid: 1

execution:
  max_workers: 8
  row_count: 24
```

Key observation:

```text
p30_northcap30_like produced adaptive split locality:
  adaptive_split_pressure_ratio_vs_fixed_max: 47.6019
  adaptive_split_parent_refined_leaf_fraction: 1.0

but no barrier-only post-split consequence:
  adaptive_face_flux_l1_rel_delta_vs_no_split: -0.0073
```

## Step 13B - Post-Split Coupling Design Review

- [x] Review Step 13 against Step 12K.
- [x] Determine whether the missing object is source geometry, split pressure,
      or post-split coupling.
- [x] Block further split-geometry sweeps until the coupling semantics are
      specified.

Result:

```text
artifact:
  outputs/p31/step13b-post-split-coupling-design-review-v1/

classification:
  post_split_coupling_missing_after_split_preparing_geometry
```

Interpretation:

```text
The missing object is native post-split coupling.
More split pressure does not automatically become post-split consequence.
```

Next:

```text
Step 14 - simulation-voxel-v6 split-coupling design
```

## Step 14 - simulation-voxel-v6 Split-Coupling Design And Tests

- [x] Copy v5 into a new `simulation-voxel-v6.py` line.
- [x] Keep v5 unchanged.
- [x] Preserve v5 behavior by default with `split_coupling_mode=off`.
- [x] Add opt-in `daughter_local_refinement_v1`.
- [x] Keep Q_E conservative; do not move or copy mass during split coupling.
- [x] Preserve split-owner labels through refinement when coupling is enabled.
- [x] Treat different daughter owners as persistent split-barrier boundaries.
- [x] Allocate post-split refinement budget inside daughter-local contexts.
- [x] Add telemetry for split-coupling mode, activation, owner-local
      refinements, owner count, and owner-boundary barriers.
- [x] Add focused v6 tests.
- [x] Run Step 14A-G split tests and classifiers.

Implementation:

```text
simulator:
  simulations/active/simulation-voxel-v6.py

tests:
  tests/test_simulation_voxel_v6.py

new mode:
  split_coupling_mode = daughter_local_refinement_v1
```

Verification:

```text
./venv/bin/python -m pytest tests/test_simulation_voxel_v6.py

result:
  8 passed
```

### Step 14 Initial Panel

Result:

```text
artifact:
  outputs/p31/step14-v6-split-coupling-panel-v1/

classification:
  step14_v6_split_coupling_limiter_or_conservation_boundary
```

Interpretation:

```text
v6 retained daughter-local topology, but the first max-level-3 envelope was
limiter-dominated and could not be used for split-coupling claims.
```

### Step 14A - Clean Envelope And Activation Audit

Result:

```text
artifact:
  outputs/p31/step14a-v6-clean-envelope-activation-audit-v1/

classification:
  step14a_no_clean_v6_split_coupling_envelope
```

Observation:

```text
level3/dt=0.00625 showed repeated both-owner coupling, but the limiter gate
still rejected the envelope.
```

### Step 14B - CFL-Lowered Split-Coupling Audit

Result:

```text
artifact:
  outputs/p31/step14b-v6-cfl-lowered-split-coupling-audit-v1/

classification:
  step14b_clean_both_owner_split_coupling_envelope_found

class_counts:
  v6_cfl_lowered_clean_both_owner_split_coupling: 3
  v6_cfl_lowered_clean_split_without_coupling: 3
```

Clean rows:

```text
p30_balanced_two_pole_neck / dt=0.00078125
p30_balanced_two_pole_neck / dt=0.0015625
p30_northcap30_like / dt=0.00078125
```

### Step 14C - Clean Coupling Controls

Result:

```text
artifact:
  outputs/p31/step14c-v6-clean-coupling-controls-v1/

classification:
  step14c_clean_daughter_local_topology_consequence_without_material_flux
```

Interpretation:

```text
In matched clean controls, daughter-local coupling creates topology
consequence but not material face-flux consequence.
```

### Step 14D - Owner-Boundary Consequence Classifier

Result:

```text
artifact:
  outputs/p31/step14d-owner-boundary-consequence-classifier-v1/

classification:
  step14d_owner_boundary_barrier_gain_is_transport_relevant_but_submaterial
```

Interpretation:

```text
Ownership retention alone is not transport coupling.
Only rows with extra owner-boundary barriers show nonzero daughter-vs-barrier
transport deltas, and those deltas remain submaterial.
```

### Step 14E - Owner-Boundary Gain Selection

Result:

```text
artifact:
  outputs/p31/step14e-owner-boundary-gain-selection-v1/

classification:
  step14e_owner_boundary_gain_selectable_but_submaterial
```

Observation:

```text
p30_balanced_two_pole_neck selects owner-boundary gain across q075/q085/q095:
  owner_retention_gain: +262
  owner_barrier_gain: +22
  face_flux_l1 delta vs barrier: -0.0165

p30_northcap30_like remains mostly label/topology only:
  owner_retention_gain: +282
  owner_barrier_gain: 0
  face_flux_l1 delta vs barrier: 0
```

### Step 14F - Coupling Duration/Capacity Ladder

Result:

```text
artifact:
  outputs/p31/step14f-coupling-duration-capacity-ladder-v1/

classification:
  step14f_duration_capacity_remains_submaterial_boundary_consequence
```

Strongest topology row:

```text
post30_events8:
  owner_retention_gain: +752
  owner_barrier_gain: +24
  daughter_total_coupling_refinements: 240
  face_flux_l1 delta vs barrier: +0.0169
```

Interpretation:

```text
More post-split duration/capacity grows owner retention but does not make the
transport effect material.
```

### Step 14G - Transport/Readback Consequence Classifier

Result:

```text
artifact:
  outputs/p31/step14g-transport-readback-consequence-classifier-v1/

classification:
  step14g_v6_event_pressure_only_no_material_transport_readback

class_counts:
  event_pressure_diagnostic_consequence_without_material_transport_readback: 3
  topology_label_consequence_without_material_transport_readback: 2
  topology_boundary_consequence_without_material_transport_readback: 1
  no_transport_readback_or_topology_consequence: 1
```

Final Step 14 interpretation:

```text
v6 naturalizes daughter-local topology.
v6 can create event-pressure diagnostic consequence when owner-boundary
barriers increase.
v6 does not yet create material transport/readback consequence.
```

Boundary:

```text
The missing mechanism is coupling from daughter-local topology into
transport/readback state.
Do not keep tuning owner labels or split pressure as if they were enough.
```

## Step 15 - Qualitative v22 Fixed-dx Comparison

- [x] Run analysis-only comparison over existing P31 summaries.
- [x] Do not launch new `simulation-v22-cuda.py` or `simulation-v23-cuda.py`
      examples.
- [x] Compare the current voxel-v6 result qualitatively against the fixed-dx
      implementation boundary.
- [x] Separate topology/support-capacity evidence from material transport or
      readback evidence.

Result:

```text
artifact:
  outputs/p31/step15-qualitative-v22-fixed-dx-comparison-v1/

classification:
  step15_fixed_dx_impact_narrow_topology_capacity_bottleneck_transport_unproven
```

Evidence used:

```text
Step 12F:
  clean adaptive voxels did not beat fixed coarse/fine controls on distributed
  active carrier authority.

Step 12G:
  adaptive advantage reclassified as localized flux/event-pressure precursor.

Step 13:
  split-preparing geometries created adaptive split locality, but not
  barrier-only post-split consequence.

Step 14G:
  v6 daughter-local coupling created topology/event-pressure consequence, but
  no material transport/readback consequence.
```

Step 15 boundary:

```text
supported:
  fixed dx is a credible narrow bottleneck for adaptive topology/support
  capacity, especially around split ownership and daughter-local refinement.

not supported:
  fixed dx alone explains missing distributed carrier authority, material
  transport consequence, or readback-supported post-split geometry.
```

Practical consequence:

```text
The voxel line has shown that local support capacity can become an endogenous
substrate object. It has not yet shown that this topology couples into the RC
transport/readback loop.
```

Next object:

```text
topology_to_transport_readback_coupling
```

## Step 16 - Topology-Coupled Constitutive Transport

Step 16 starts from the Step 15 boundary:

```text
local adaptive topology can become an endogenous substrate object,
but v6 has not shown that topology couples into the RC transport/readback loop.
```

The Step 16 object is:

```text
topology-coupled constitutive transport
```

Meaning:

```text
topology is produced by the dynamics,
then topology feeds back into allowed RC constitutive surfaces.
```

Do not implement this as:

```text
copy Q_E into daughters;
inject Q_E at daughter centers;
force two peaks;
use owner id as a source term;
assign daughter flux by semantic rule.
```

Allowed surfaces:

```text
face permeability / mobility
readback vector / rb_term
K_raw / metric operator tensor
flux limiter or anisotropy as declared transport coefficient
```

### Step 16A - Face Topology State And Tension Telemetry

- [x] Create `simulation-voxel-v7.py` from v6.
- [x] Keep v6 untouched.
- [x] Add `topology_coupling_mode`, default `off`.
- [x] Separate face `topology_state` from `boundary_type`.
- [x] Add face telemetry:

```text
topology_state
topology_permeability
base_face_flux
face_flux
topology_tension = base_face_flux - face_flux
```

- [x] Add boundary-only telemetry so split/owner topology is not confused with
      ordinary coarse-fine faces:

```text
topology_boundary_base_flux_l1
topology_boundary_actual_flux_l1
topology_boundary_tension_l1
```

### Step 16B - Conservative Face-Local Permeability Bridge

- [x] Implement `topology_coupling_mode = permeability_v1`.
- [x] Preserve `Q_E` conservation.
- [x] Preserve antisymmetric face update semantics.
- [x] Preserve v6 hard split-barrier behavior when topology coupling is `off`.
- [x] Allow split/owner topology faces to remain conservative transport faces
      when permeability mode is enabled.
- [x] Add focused tests:

```text
tests/test_simulation_voxel_v7.py
```

- [x] Run focused tests:

```text
./venv/bin/python -m pytest tests/test_simulation_voxel_v7.py
4 passed
```

- [x] Run Step 16A/B smoke:

```text
artifact:
  outputs/p31/step16a-v7-topology-permeability-bridge-smoke-v1/

classification:
  step16a_v7_topology_permeability_bridge_smoke_pass
```

Smoke result:

```text
topology_off:
  q_e_rel_error: 0
  split_barrier_face_count: 2
  topology_boundary_base_flux_l1: 0
  topology_boundary_tension_l1: 0
  face_flux_l1: 14.209640386821173

permeability_p25:
  q_e_rel_error: 0
  split_barrier_face_count: 0
  topology_owner_boundary_face_count: 2
  topology_boundary_base_flux_l1: 0.012950934012511912
  topology_boundary_actual_flux_l1: 0.003237733503127978
  topology_boundary_tension_l1: 0.009713200509383933
  face_flux_l1: 15.891150364957678

permeability_p50:
  q_e_rel_error: 0
  split_barrier_face_count: 0
  topology_owner_boundary_face_count: 2
  topology_boundary_base_flux_l1: 0.013198446687296035
  topology_boundary_actual_flux_l1: 0.006599223343648018
  topology_boundary_tension_l1: 0.006599223343648018
  face_flux_l1: 15.894336112480703
```

Step 16A/B interpretation:

```text
v7 topology can act as a conservative face-local permeability surface.
This supports the first topology-to-transport bridge only.
It does not yet show topology readback or metric/operator coupling.
```

### Step 16C - Topology-Tension Readback Bridge

- [x] Add a default-off readback mode that can include topology tension or
      topology-mediated flux history.
- [x] Keep `Q_E` unchanged by readback.
- [x] Require paired controls:

```text
topology_coupling_off
permeability_only
permeability_plus_tension_readback
```

- [x] Required evidence:

```text
topology_boundary_tension_l1 > 0
rb_vector / rb_term changes relative to permeability-only control
future K/g or transport differs over a response window
Q_E remains conserved
```

Implementation:

```text
topology_readback_mode = tension_v1
topology_readback_tension_weight = explicit gain parameter
```

Result:

```text
artifact:
  outputs/p31/step16c-v7-topology-tension-readback-bridge-v1/

classification:
  step16c_v7_topology_tension_readback_bridge_gain_calibrated_pass
```

Rows:

```text
permeability_only:
  q_e_rel_error: 0
  topology_boundary_tension_l1: 0.009713200509383933
  topology_readback_tension_signal_l1: 0
  rb_vector_norm_p95: 4.847184067764805
  rb_term_trace_p95: 0.0006441831232811221
  face_flux_l1: 15.891150364957678

readback_tension_w1:
  q_e_rel_error: 0
  topology_boundary_tension_l1: 0.009713200509383933
  topology_readback_tension_signal_l1: 0.009713200509383933
  rb_vector_norm_p95 delta: 0
  rb_term_trace_p95 delta: 0
  face_flux_l1 delta: 0

readback_tension_w100:
  q_e_rel_error: 0
  topology_boundary_tension_l1: 0.05412751231849095
  topology_readback_tension_signal_l1: 5.412751231849096
  rb_vector_norm_p95 delta: +20.53%
  rb_term_trace_p95 delta: +18.92%
  face_flux_l1 delta: +2.11%
```

Step 16C interpretation:

```text
Topology boundary tension can enter readback memory without Q_E loss.
At unit gain the effect is submaterial in this fixture.
With explicit high gain it changes readback and later transport.

This supports a readback channel, not native/self-calibrated topology memory.
```

### Step 16D - Topology Tensor Into K/g

- [x] Define a face-local boundary tension tensor:

```text
topo_tensor_i = sum_faces B_ij * n_ij outer n_ij
```

- [x] Add it to `K_raw` only through an explicit coefficient.
- [x] Keep the mode default-off.
- [x] Required evidence:

```text
operator/metric changes localize near topology faces
curvature or transport changes follow the operator difference
Q_E remains conserved
```

Implementation:

```text
topology_metric_mode = tension_tensor_v1
topology_metric_tensor_weight = explicit gain parameter
```

Result:

```text
artifact:
  outputs/p31/step16d-v7-topology-tensor-metric-bridge-v1/

classification:
  step16d_v7_topology_tensor_metric_bridge_gain_calibrated_pass
```

Rows:

```text
permeability_only:
  q_e_rel_error: 0
  topology_boundary_tension_l1: 0.009713200509383933
  topology_tensor_norm_max: 0
  operator_det_k_mean: 0.03224062093744721
  face_flux_l1: 15.891150364957678

metric_tensor_w1:
  q_e_rel_error: 0
  topology_tensor_norm_max: 0.06454403680398407
  operator_det_k_mean delta: +0.106%
  face_flux_l1 delta: -0.0039%

metric_tensor_w100:
  q_e_rel_error: 0
  topology_tensor_norm_max: 6.317311558751563
  operator_det_k_mean delta: +33.91%
  face_flux_l1 delta: +0.136%

combined_readback_w100_metric_w100:
  q_e_rel_error: 0
  topology_tensor_norm_max: 460.6907705299665
  operator_det_k_mean delta: +3352.41%
  rb_vector_norm_p95 delta: +29.62%
  split_pressure_max delta: +734.92%
  face_flux_l1 delta: -1.12%
```

Step 16D interpretation:

```text
Topology boundary tension can enter K_raw/g through an explicit tensor without
Q_E loss.
At unit gain the tensor effect is submaterial in this fixture.
With explicit high gain it creates a material operator change and a smaller
later transport change.

This supports an operator bridge, not native/self-calibrated topology geometry.
```

### Step 16E - Constitutive Bridge Validation

- [x] Validate v7 off-mode equivalence to v6 hard-barrier behavior.
- [x] Validate `Q_E` conservation across all Step 16 topology modes.
- [x] Validate conservative/antisymmetric internal face updates.
- [x] Validate per-face permeability math, not only aggregate L1 telemetry.
- [x] Validate topology-boundary telemetry excludes ordinary coarse-fine faces.
- [x] Audit owner-id code paths for semantic source/boost shortcuts.
- [x] Validate gain boundaries for readback and metric bridges.
- [x] Validate high-gain metric tensor effects localize near topology faces.
- [x] Keep native/self-calibrated memory/geometry claims blocked.

Result:

```text
artifact:
  outputs/p31/step16e-v7-constitutive-bridge-validation-v1/

classification:
  step16e_v7_constitutive_bridge_validation_pass_gain_calibrated
```

Validation correction:

```text
The first 16E pass found that topology tensor localization should be checked
against current topology-adjacent leaves.

During validation, v7 was corrected so refined children do not inherit
topo_tensor_* from the parent. The topology tensor is derived state and is
recomputed from current topology faces, not persisted as readback/history.
```

Passed gates:

```text
v6_off_equivalence: true
q_e_conservation: true
face_antisymmetry: true
per_face_permeability_math: true
boundary_telemetry: true
owner_semantic_shortcut_audit: true
readback_gain_boundary: true
metric_gain_boundary: true
metric_localization: true
high_gain_stability: true
```

Key details:

```text
v6/v7 topology_off equivalence:
  max summary delta: 0
  max face delta: 0
  max shared leaf delta: 0

per-face permeability:
  p25 evaluated topology-boundary faces: 2
  p25 max actual/tension/permeability error: 0
  p50 evaluated topology-boundary faces: 2
  p50 max actual/tension/permeability error: 0

metric localization:
  near topology operator/K delta dominated far-field delta
  tensor-bearing leaves were topology-adjacent
```

Step 16E interpretation:

```text
Step 16E validates the v7 constitutive bridge claim ceiling:
topology coupling preserves Q_E, keeps conservative antisymmetric face
updates, matches v6 when off, applies declared per-face permeability,
separates owner/split topology from coarse-fine topology, and confines
high-gain metric tensor effects to topology-adjacent leaves.

The readback and K/g bridges remain gain-calibrated, not native/self-calibrated
topology memory or geometry.
```

Current Step 16 boundary:

```text
topology-to-transport bridge achieved as a smoke-tested and Step-16E-validated
v7 mechanism.
topology-to-readback bridge achieved as a gain-calibrated smoke-tested v7
mechanism and validated by Step 16E.
native/self-calibrated topology memory remains unsupported.
topology-to-K/g bridge achieved as a gain-calibrated smoke-tested v7 mechanism
and validated by Step 16E.
native/self-calibrated topology geometry remains unsupported.
same-topology response-window participation was not tested by Step 16 and is
taken up directly in Step 17 below.
```

### Step 17 - v7 Same-Topology Response-Window Validation

- [x] Prepare one split/refined v7 topology surface.
- [x] Fork the same leaf complex into matched response windows.
- [x] Disable further refinement during the response window.
- [x] Disable further split execution during the response window.
- [x] Compare hard-barrier, permeability, readback, metric, and combined forks.
- [x] Require unchanged leaf ids across all forks.
- [x] Require unchanged refinement and split event counts across the window.
- [x] Require `Q_E` conservation in all forks.
- [x] Classify material future trajectory deltas relative to hard-barrier
      control.
- [x] Classify whether operator/readback deltas are topology-local.
- [x] Keep native/self-calibrated topology memory/geometry claims blocked.

Result:

```text
artifact:
  outputs/p31/step17-v7-same-topology-response-window-v1/

classification:
  step17_v7_same_topology_response_window_participation_gain_calibrated_pass
```

Prepared topology:

```text
leaf_count: 394
split_event_count: 1
split_barrier_pair_count: 1
topology_boundary_face_count: 2
topology_adjacent_leaf_count: 4
```

Passed gates:

```text
prepared_split_exists: true
prepared_topology_boundary_exists: true
all_clean: true
same_leaf_ids_all_rows: true
response_window_topology_fixed: true
topology_tension_present_in_enabled_rows: true
material_future_qe_response: true
localized_operator_or_readback_response: true
```

Absolute row details:

```text
hard_barrier_control:
  q_e_rel_error: 0
  face_flux_l1: 419.0345964436764
  topology_boundary_tension_l1: 0
  rb_vector_norm_p95: 208.43802662740364
  operator_det_k_mean: 0.04799426841997134

permeability_p25:
  q_e_rel_error: 0
  face_flux_l1: 416.0195144821593
  topology_boundary_tension_l1: 1.2415707817555666
  q_e_l1_total vs hard barrier: 0.010122992554664822
  near_q_e dominance: 24.957420997616104
  near_operator_det dominance: 135.0742989456357
  near_rb dominance: 15.45438914938866

readback_w100_p25:
  topology_readback_tension_signal_l1: 124.15707817555666
  rb_vector_norm_p95: 211.1591233052354
  near_rb dominance: 701.8318515569705

metric_w100_p25:
  topology_boundary_tension_l1: 0.751540514435671
  topology_tensor_norm_max: 518.33817266271
  operator_det_k_mean: 0.6746762311839861
  near_operator_det dominance: 1007297.4782270805

combined_w100_p25:
  topology_readback_tension_signal_l1: 75.1540514435671
  topology_tensor_norm_max: 518.33817266271
  rb_vector_norm_p95: 212.55432890584206
  operator_det_k_mean: 0.6746762311839861
```

Important reading note:

```text
Relative deltas for topology tension/tensor are not meaningful when compared
to the hard-barrier row, because the hard-barrier row has zero topology
tension/tensor. Use absolute values for those fields.
```

Step 17 interpretation:

```text
With the same prepared topology held fixed, topology-enabled forks produce
clean future trajectory differences relative to the hard-barrier control.
Operator/readback deltas are topology-local in at least one bridge row, so
Step 17 supports same-topology response-window participation.

This is still a bounded, gain-calibrated result. Native/self-calibrated
topology memory or geometry remains unsupported.
```

Current Step 17 boundary:

```text
same-topology response-window participation:
  supported under explicit v7 bridge settings.

topology as native memory:
  unsupported.

topology as self-calibrated geometry:
  unsupported.

next rung:
  lower-gain or self-generated topology response selection without promoting
  native claims prematurely.
```

### Step 17A - v7 Lower-Gain Topology Response Selector

- [x] Reuse the Step 17 prepared topology and response-window method.
- [x] Keep the response-window topology fixed.
- [x] Sweep a bounded transport permeability ladder.
- [x] Sweep bounded readback/tension weights.
- [x] Sweep bounded metric/tensor weights.
- [x] Include combined readback+metric rows without changing the simulator.
- [x] Classify channels separately instead of collapsing them into one pass.
- [x] Distinguish local readback signal from future Q/operator/flux consequence.
- [x] Keep native/self-calibrated topology memory claims blocked.

Result:

```text
artifact:
  outputs/p31/step17a-v7-lower-gain-topology-response-selector-v1/

classification:
  step17a_v7_lower_gain_topology_response_selector_transport_low_gain_pass
```

Passed gates:

```text
prepared_split_exists: true
prepared_topology_boundary_exists: true
all_clean: true
same_leaf_ids_all_rows: true
response_window_topology_fixed: true
low_transport_response_available: true
metric_selector_classified: true
readback_local_signal_classified: true
```

Channel classes:

```text
transport:
  first material row: transport_p01
  first material gain/permeability: 0.01
  gain band: low

metric:
  first material row: metric_w0p1_p25
  first material tensor weight: 0.1
  gain band: low

combined:
  first material row: combined_w1_p25
  first material weight: 1.0
  gain band: low

readback-only:
  first local signal row: readback_w0p1_p25
  first local signal weight: 0.1
  first global p95 row: readback_w50_p25
  first global p95 weight: 50
  first future Q/operator/flux consequence: absent in this response window
```

Transport low-gain evidence:

```text
transport_p01 vs hard_barrier_control:
  q_e_l1_total: 0.009523256673665353
  near_q_e_l1_mean: 0.0003190142573469071
  far_q_e_l1_mean: 0.00002114666575455827
  near_q_e dominance: 15.085794661418051
  near_operator_det dominance: 130.54398527260912
  near_rb dominance: 16.198191137168052
```

Metric low-gain evidence:

```text
metric_w0p1_p25 vs transport_p25:
  q_e_l1_total: 0.0008595013750484076
  near_operator_det_l1_mean: 0.07172411268575338
  far_operator_det_l1_mean: 0.00000609202459627024
  near_operator_det dominance: 11773.444370146748
  operator_det_k_mean delta: +0.0007281701826254844
  topology_tensor_norm_max: 0.6214819775631211
```

Readback-only boundary:

```text
readback_w0p1_p25 vs transport_p25:
  near_rb_norm_l1_mean: 0.32371894622457553
  q_e_l1_total: 0
  operator_det_k_mean delta: 0
  face_flux_l1 delta: 0
  rb_vector_norm_p95 delta: 0

readback_w50_p25:
  rb_vector_norm_p95 delta: +2.6905811618149187
  q_e_l1_total: 0
  operator_det_k_mean delta: 0
  face_flux_l1 delta: 0
```

Step 17A interpretation:

```text
Same-topology response-window participation does not require stress readback/K
gain to create a material future trajectory delta. The transport/permeability
bridge is already response-competent at low permeability, and the metric bridge
has a low-gain local future effect.

Readback-only coupling should be classified more narrowly: it creates local
readback signal at low gain, and global readback p95 only at high gain, but it
does not independently move Q/operator/flux in this response window.

The result remains fixture-based and bounded. It is not native topology memory.
```

Current Step 17A boundary:

```text
known prepared topology can affect future transport at low gain:
  supported.

known prepared topology can affect K/g at low gain:
  supported in this fixture.

known prepared topology can produce local readback signal at low gain:
  supported.

readback-only as independent future-trajectory driver:
  unsupported in this window.

self-generated/native topology response:
  still untested.
```

### Step 17B - v7 Topology Coupling Control Ladder

- [x] Add hard-barrier vs first-nonzero permeability control.
- [x] Add ordinary-open-face control on the same leaf complex.
- [x] Add open-topology `p=1.0` control.
- [x] Check whether open topology equals ordinary open face.
- [x] Check owner-permeability ladder from `p=0.001` to `p=1.0`.
- [x] Check tension monotonicity with increasing permeability.
- [x] Audit metric low-gain rows for regularization/floor domination.
- [x] Run longer readback-only fixed-topology window.
- [x] Keep native/self-calibrated topology memory claims blocked.

Result:

```text
artifact:
  outputs/p31/step17b-v7-topology-coupling-control-ladder-v1/

classification:
  step17b_topology_coupling_control_ladder_hard_barrier_opening_with_metric_regularization_audit
```

Passed/failed gates:

```text
all_clean: true
same_leaf_ids_all_compared_rows: true
response_window_topology_fixed: true
first_nonzero_permeability_material: true
tension_monotonic_with_opening: true
open_topology_matches_ordinary_open_face: true
metric_low_gain_material: true
readback_long_no_independent_future_consequence: true
readback_long_signal_present: true
q_delta_monotonic_with_opening: false
```

Open-face equivalence:

```text
ordinary_open_face_control vs open_topology_p100:
  q_e_l1_total: 0
  c_l1_total: 0
  near_operator_det_l1_mean: 0
  near_rb_norm_l1_mean: 0
  same_leaf_ids: 1
```

Owner-permeability ladder:

```text
q_e_l1_total vs hard barrier:
  owner_p001: 0.009531930499276649
  owner_p003: 0.00953000176297884
  owner_p01:  0.009523256673665353
  owner_p03:  0.00953643991432071
  owner_p10:  0.009723874275546416
  owner_p25:  0.010122992554664822
  owner_p50:  0.010782677551653554
  open_topology_p100: 0.012195958946905762

topology_boundary_tension_l1:
  owner_p001: 1.648432037011808
  owner_p003: 1.645170943257232
  owner_p01:  1.6337563742871397
  owner_p03:  1.6011368249628328
  owner_p10:  1.4868870555722924
  owner_p25:  1.2415707817555666
  owner_p50:  0.830831897731372
  open_topology_p100: 0
```

Transport interpretation:

```text
The low-gain transport pass from Step 17A is primarily hard-barrier opening.
The first nonzero owner permeability is already material relative to hard
barrier. At p=1, topology is ordinary-open equivalent.

The material topology-specific transport object is therefore not "owner label"
alone. It is the constitutive permeability/tension surface on an owner/split
boundary.
```

Metric regularization audit:

```text
metric_w0p01_p25:
  near regularization_floor_hit_fraction: 0
  far regularization_floor_hit_fraction: 0
  near operator_det_floor_hit_fraction: 0
  far operator_det_floor_hit_fraction: 0
  near condition_max: 1.5357808018330614
  far condition_max: 2.119137889159906

metric_w0p1_p25:
  near regularization_floor_hit_fraction: 0
  far regularization_floor_hit_fraction: 0
  near condition_max: 4.154320206875205
  far condition_max: 2.1191378893865607
```

Metric interpretation:

```text
The low-gain metric effect is not a regularization-floor artifact in this
fixture. The current class is:

metric_low_gain_material_with_regularization_audit_passed
```

Readback longer-window audit:

```text
readback_long_w0p1_p25:
  topology_readback_tension_signal_l1 delta: +0.10238464075860512
  face_flux_l1 delta: 0
  operator_det_k_mean delta: 0
  rb_vector_norm_p95 delta: 0

readback_long_w50_p25:
  topology_readback_tension_signal_l1 delta: +51.19232037930256
  rb_vector_norm_p95 delta: +3.504981761581348
  face_flux_l1 delta: 0
  operator_det_k_mean delta: 0
  top_1pct_q_e_fraction delta: 0
```

Readback interpretation:

```text
Readback-only coupling remains a signal/local-memory channel in the fixed
topology response window. It does not independently move Q/operator/flux even
over the longer 32-step audit.
```

Current Step 17B boundary:

```text
hard barrier opening:
  supported and identified as the source of the low-gain transport pass.

ordinary open equivalence at p=1:
  supported.

topology labels without tension:
  not material.

owner/split permeability-tension surface:
  material constitutive object.

metric low-gain effect:
  supported with regularization audit passed in this fixture.

readback-only fixed-topology future driver:
  unsupported even in a longer window.

self-generated/native topology response:
  still untested.
```

Additional Step 17B reading:

```text
Non-monotonic Q-response does not invalidate the permeability ladder because
topology-boundary tension is monotonic. Q_E trajectory distance is a downstream
nonlinear response, not a direct permeability observable.
```

Endpoint interpretation:

```text
p=0:
  hard-barrier isolation.

0 < p < 1:
  bounded permeability/tension surface.

p=1:
  ordinary open-face transport.

future controls should track:
  distance_to_hard_barrier(p)
  distance_to_open_face(p)
  topology_boundary_tension(p)
```

Formal conclusion:

```text
Topology labels alone are not material.

Topology becomes material only through declared constitutive surfaces:
  permeability/tension,
  metric tensor coupling,
  or coupled readback+metric pathways.

Readback-only is currently:
  readback_only_signal_channel_not_future_driver
```

Best current Step 17B claim:

```text
Step 17B shows that v7 topology coupling is not a semantic owner-label effect.
The material topology object is the owner/split boundary as a constitutive
permeability/tension surface. At p=1 this surface becomes ordinary open-face
transport; at p=0 it becomes hard barrier; intermediate p creates bounded
topology-mediated transport. Metric low-gain coupling is material and not a
regularization-floor artifact in this fixture. Readback-only remains a topology
signal channel, not an independent future-trajectory driver.
```

### Step 18 - Self-Generated Topology Coupling Response

- [x] Run from pre-split initial state, not fixed prepared topology.
- [x] Allow split/refinement topology to be generated during each row.
- [x] Keep topology coupling restricted to declared v7 constitutive surfaces.
- [x] Include hard-barrier endpoint.
- [x] Include p=1 open-topology endpoint.
- [x] Include owner permeability/tension rows.
- [x] Include metric low-gain row.
- [x] Include readback-only row and classify separately.
- [x] Audit no manual redistribution.
- [x] Audit Q_E conservation.
- [x] Separate broad Q response from topology-local operator/readback response.
- [x] Keep native/self-calibrated topology memory claims blocked.

Result:

```text
artifact:
  outputs/p31/step18-v7-self-generated-topology-coupling-response-v1/

classification:
  self_generated_topology_transport_metric_response_with_readback_policy_effect_fixture_pass
```

Purpose:

```text
Run from pre-split state with topology coupling enabled, allow split/refinement
to occur through the v7 policy, then test whether the generated topology
produces a constitutive response without freezing or hand-selecting the
topology surface.
```

Resolved gates:

```text
all_clean: true
all_rows_generate_split: true
all_rows_use_no_manual_redistribution: true
hard_barrier_endpoint_available: true
open_endpoint_available: true
generated_topology_tension_present: true
self_generated_transport_response: true
self_generated_metric_response: true
self_generated_operator_or_readback_localization: true
metric_regularization_floor_not_dominant: true
readback_policy_loop_effect_present: true
self_generated_q_response_localized: false
```

Key rows:

```text
hard_barrier_control:
  split_event_count: 1
  refinement_event_count: 110
  split_barrier_face_count: 4
  topology_boundary_actual_flux_l1: 0
  face_flux_l1: 932.1354964011631
  rb_vector_norm_p95: 237.20182241115555
  operator_det_k_mean: 0.06148440386949822

owner_p001:
  split_barrier_face_count: 0
  topology_boundary_actual_flux_l1: 0.0011550923206259428
  topology_boundary_tension_l1: 1.1539372283053169
  face_flux_l1: 936.8541530976527
  rb_vector_norm_p95: 225.95425709738953

owner_p25:
  topology_boundary_actual_flux_l1: 0.24370402256721946
  topology_boundary_tension_l1: 0.7311120677016584
  face_flux_l1: 910.2624292057551
  rb_vector_norm_p95: 217.34265947316524

open_topology_p100:
  topology_boundary_actual_flux_l1: 2.9971795477297816
  topology_boundary_tension_l1: 0
  face_flux_l1: 919.4275508907634

metric_w0p01_p25:
  topology_tensor_norm_max: 0.22187051783572423
  operator_det_k_mean: 0.06154860018891703

readback_w50_p25:
  topology_readback_tension_signal_l1: 26.09294980719615
  rb_vector_norm_p95: 217.66413135387663

combined_w1_p25:
  topology_tensor_norm_max: 20.62309855009272
  operator_det_k_mean: 0.11369840400685398
```

Material rows:

```text
transport:
  owner_p001
  owner_p25
  open_topology_p100

metric:
  metric_w0p01_p25
  combined_w1_p25

readback policy-loop effect:
  readback_w50_p25
```

Important boundary:

```text
self_generated_q_response_localized: false
```

Q response is broad:

```text
owner_p25 vs hard_barrier_control:
  q_e_l1_total_common: 0.33806539902124744
  near_q_e dominance: 0.911355992937494
  near_operator_det dominance: 2.998167981505348

owner_p001 vs hard_barrier_control:
  q_e_l1_total_common: 0.4638100257226582
  near_q_e dominance: 1.864332054355268
  near_operator_det dominance: 6.703794306598594
  near_rb dominance: 5.251274627453517
```

Metric local response:

```text
metric_w0p01_p25 vs owner_p25:
  same_geometry_keys: 1
  q_e_l1_total_common: 0.000309659635824501
  near_operator_det_l1_mean: 0.02760070378093426
  far_operator_det_l1_mean: 0.000023470520408579467
  near_operator_det dominance: 1175.9732336759364
  regularization_floor_hit_fraction near/far: 0
  operator_det_floor_hit_fraction near/far: 0
```

Readback policy-loop effect:

```text
readback_w50_p25 vs owner_p25:
  same_geometry_keys: 0
  q_e_l1_total_common: 0.2787516203921799
  near_q_e dominance: 4.012814109105819
  near_rb dominance: 17.561871590651915
  face_flux_l1 delta: +9.646690282614031
  rb_vector_norm_p95 delta: +0.32147188071138544
```

Step 18 interpretation:

```text
When v7 generates split/refinement topology during the run, declared
owner/split permeability-tension surfaces produce material response relative
to the hard-barrier endpoint. The response is not a clean local Q response:
Q changes broadly, while operator/readback signatures localize around generated
topology.

Metric coupling produces a local operator response with regularization-floor
checks passing in this fixture.

Readback-only, which did not drive fixed-topology response in Step 17B, becomes
a policy-loop signal in the self-generated run because it can influence
event/refinement state.

This supports self-generated topology response in this regime. It does not
support native or self-calibrated topology memory.
```

### Step 18 Post-Audit

- [x] Audit geometry-key divergence for readback row.
- [x] Audit event counts and topology boundary counts across rows.
- [x] Audit readback timing relative to split/topology creation.
- [x] Classify Q response as broad/systemic or topology-local.
- [x] Preserve metric row as strongest same-geometry local evidence.

Result:

```text
artifact:
  outputs/p31/step18-post-audit-v1/

classification:
  step18_post_audit_confirms_broad_q_metric_local_readback_policy_loop_boundary
```

Checks:

```text
owner_p25_q_response_broad: true
metric_row_cleanest_local_constitutive_evidence: true
readback_geometry_diverges_vs_owner: true
readback_signal_after_split_or_topology: true
```

Metric purity:

```text
metric_w0p01_p25 vs owner_p25:
  same_geometry_keys: 1
  q_e_l1_total_common: 0.000309659635824501
  near_operator_det dominance: 1175.9732336759364
  near regularization_floor_hit_fraction: 0
  near operator_det_floor_hit_fraction: 0
```

Readback policy-loop audit:

```text
readback_w50_p25 vs owner_p25:
  same_geometry_keys: 0
  q_e_l1_total_common: 0.2787516203921799
  near_q_e dominance: 4.012814109105819
  near_rb dominance: 17.561871590651915
  face_flux_l1 delta: +9.646690282614031

timing:
  first_split_step: 2
  first_topology_tension_step: 2
  first_readback_signal_step: 2
```

Post-audit claim ceiling:

```text
Self-generated topology response is supported in the current multi-gaussian
fixture under declared v7 constitutive surfaces. Metric/operator localization
is cleanest. Transport response is material but Q response is broad.
Readback-only is material only as a policy-loop effect when topology evolves.
Native/self-calibrated topology memory remains unsupported.
```


### Step 18A - Self-Generated Topology Response Fixture Diversification

- [x] Repeat the Step 18 seven-row panel over fixture variants.
- [x] Include the multi-gaussian reference rerun.
- [x] Include single-gaussian fixture.
- [x] Include legacy/blob-like initialized field.
- [x] Include richer bipolar-neck initialized field.
- [x] Preserve hard-barrier and p=1 open endpoints per fixture.
- [x] Preserve owner-permeability, metric, readback-only, and combined rows.
- [x] Require clean Q_E conservation and split generation in all rows.
- [x] Separate full transport+metric+readback policy-loop fixture passes from
      partial transport+metric-only fixtures.
- [x] Keep native/self-calibrated topology memory claims blocked.

Question:

```text
Does the Step 18 class appear outside the current multi-gaussian fixture?
```

Minimum candidates:

```text
single gaussian
legacy/blob-like initialized field
multi-boundary or richer split topology if available
```

Result:

```text
artifact:
  outputs/p31/step18a-v7-self-generated-topology-fixture-diversification-v1/

classification:
  step18a_self_generated_topology_response_diversifies_beyond_multi_fixture
```

Aggregate:

```text
fixture_count: 4
all_fixtures_clean_and_split: true
transport_response_fixture_count: 4
metric_response_fixture_count: 4
readback_policy_loop_fixture_count: 3

full pass fixtures:
  multi_gaussian_reference
  single_gaussian
  legacy_blob_like_field

partial transport+metric fixture:
  bipolar_neck_field
```

Fixture classes:

```text
multi_gaussian_reference:
  self_generated_topology_transport_metric_readback_policy_loop_fixture_pass
  self_generated_q_response_localized: false

single_gaussian:
  self_generated_topology_transport_metric_readback_policy_loop_fixture_pass
  self_generated_q_response_localized: true

legacy_blob_like_field:
  self_generated_topology_transport_metric_readback_policy_loop_fixture_pass
  self_generated_q_response_localized: true

bipolar_neck_field:
  self_generated_topology_transport_metric_fixture_partial_readback_absent
  self_generated_q_response_localized: false
```

Method note:

```text
Step 18A tightened fixture-level classification relative to the raw Step 18
classifier label. A fixture is full only when generated topology expresses
transport response, metric/operator response, and readback policy-loop effect.
This prevents a transport+metric-only fixture from being promoted as the full
Step 18 class.
```

Interpretation:

```text
Step 18A diversifies the self-generated topology response class beyond the
original multi-gaussian fixture. The stable result is generated topology
participation through declared v7 constitutive surfaces, not a universal
localized Q daughter-body claim.

The bipolar-neck field is a useful boundary: generated topology can produce
transport and metric/operator response without producing readback policy-loop
materiality. Readback policy-loop effect is therefore a separate property, not
an automatic consequence of topology transport+metric response.

Native/self-calibrated topology memory remains unsupported.
```

### Step 19 - Topology Response Taxonomy and Claim Review

- [x] Consolidate Steps 16A/C/D/E, 17, 17A, 17B, 18, 18 post-audit, and 18A.
- [x] Audit Step 18A fixture-level split comparability.
- [x] Audit topology boundary and topology-adjacent counts per fixture row.
- [x] Audit owner component counts per fixture row.
- [x] Audit readback timing per full-pass fixture.
- [x] Make the Q-locality criterion explicit.
- [x] Separate endpoint Q-locality from persistent localized daughter-body
      response.
- [x] Name the bipolar-neck partial boundary class.
- [x] State earned v7 claims and blocked claims.

Result:

```text
artifact:
  outputs/p31/step19-topology-response-taxonomy-claim-review-v1/

classification:
  step19_topology_response_taxonomy_constitutive_surface_supported_native_claims_blocked
```

Earned v7 statement:

```text
v7 has shown that adaptive topology can become an endogenous constitutive
surface in PDE-RC voxel dynamics: the topology is generated during the run,
then declared transport and metric/operator surfaces participate in later
dynamics across multiple fixtures.

This is not native topology memory or self-calibrated topology geometry.
```

Step 18A consolidation:

```text
stable across all tested fixtures:
  generated topology can produce transport response;
  generated topology can produce metric/operator response.

not universal:
  readback policy-loop materiality;
  localized Q daughter-body response.

still blocked:
  native topology memory;
  self-calibrated topology geometry;
  abundance/reproduction/identity claims.
```

Step 19 checks:

```text
step18a_reference_and_non_reference_full_pass: true
transport_supported_all_fixtures: true
metric_supported_all_fixtures: true
readback_policy_loop_fixture_sensitive: true
readback_timing_valid_for_full_fixtures: true
persistent_q_locality_not_audited: true
```

Taxonomy statuses:

```text
topology_metadata:
  supported

topology_labels_alone:
  not_material

topology_transport_coupling:
  supported_across_all_step18a_fixtures

topology_metric_operator_coupling:
  supported_across_all_step18a_fixtures

topology_readback_signal:
  supported_as_signal_not_fixed_topology_driver

readback_policy_loop_effect:
  fixture_sensitive

endpoint_localized_q_response:
  fixture_sensitive_endpoint_only

self_generated_topology_participation:
  supported_as_declared_constitutive_surface
```

Named boundary class:

```text
self_generated_topology_transport_metric_without_readback_policy_loop

fixture:
  bipolar_neck_field

meaning:
  generated topology can participate in transport and metric/operator surfaces
  while failing to produce readback policy-loop materiality.

This is a morphology-sensitive boundary, not a weak failure.
```

Q-locality criterion:

```text
endpoint_material_q_delta_threshold: 1e-3
endpoint_near_dominance_threshold: 2.0
required rows: transport rows compared against hard_barrier_control
persistent response-window locality: not audited by current Step 18A artifacts
```

Readback timing audit:

```text
multi_gaussian_reference:
  split/tension/readback: step 2

single_gaussian:
  split/tension/readback: step 2

legacy_blob_like_field:
  split/tension/readback: step 2

bipolar_neck_field:
  split: step 2
  tension/readback: step 9
  readback policy-loop materiality: absent
```

Blocked claims:

```text
native_topology_memory:
  unsupported

self_calibrated_topology_geometry:
  unsupported

abundance_reproduction_identity:
  unsupported

universal_local_q_daughter_body:
  unsupported

readback_policy_loop_universality:
  unsupported
```

### Step 20 - Legacy Paper-14 Readback Reuse Audit

- [x] Inspect Paper-14 readback/experience docs.
- [x] Confirm implementation/tooling contracts exist.
- [x] Extract reusable method pieces for P31 v7 topology/readback.
- [x] Separate reusable method from old fixed-grid runtime/thresholds.
- [x] State what must not be imported into P31.
- [x] Define the next possible topology/readback efficacy boundary.

Result:

```text
artifact:
  outputs/p31/step20-legacy-readback-reuse-audit-v1/

classification:
  step20_paper14_readback_method_reusable_for_p31_topology_efficacy_not_experience_claims
```

Source audit:

```text
all_source_docs_present: true
all_source_code_present: true
reusable_concepts_count: 8
do_not_import_count: 4
p31_gap_count: 4
```

Reusable concepts:

```text
formal_vs_effective_channel
tier_a_operator_sensitivity
tier_b_lagged_trajectory_effect
suite_a_vs_suite_b
cai_attenuation_localization
ali_redundancy_check
active_mask_provenance
negative_control_and_packet_contract
```

P31 current alignment:

```text
Step 17B:
  hard-barrier/open-face controls and label-only neutrality.

Step 18 post-audit:
  readback policy-loop timing and generated-geometry divergence audit.

Step 18A:
  fixture diversification and bipolar-neck partial class.

Step 19:
  topology transport, metric, readback, Q-locality, and native-memory claims
  kept separate.
```

Missing for a stronger topology/readback efficacy packet:

```text
topology_cai:
  no explicit topology attenuation waterfall exists yet.

topology_ali:
  no topology normal/tension alignment or redundancy index exists yet.

lagged_response_windows:
  Step 18A is endpoint-heavy; persistent localized Q/daughter-body response
  remains unaudited.

suite_labels:
  P31 gain/permeability/readback panels are not yet labeled as global-effect
  or local-gain suites.
```

Do not import:

```text
subjective_experience_language
old_fixed_grid_runtime_or_thresholds
readback_score_as_truth
closure_identity_semantics
```

Step 20 handoff into Step 21:

```text
Topology Efficacy Audit Packet

minimal outputs:
  topology_channel_presence
  topology_operator_sensitivity
  topology_transport_sensitivity
  topology_lagged_effect
  topology_cai_attenuation_stage
  topology_ali_redundancy
  suite_label
  negative_control_status

claim ceiling:
  topology/readback efficacy only; not subjective experience, native memory,
  identity, or abundance.
```

### Step 21 - Topology Efficacy Audit Packet

- [x] Keep Step 21 diagnostic, not generative.
- [x] Do not add topology mechanics.
- [x] Do not rerun the simulator.
- [x] Measure whether existing v7 topology/readback channels are doing work.
- [x] Separate formal channel presence from effective channel consequence.
- [x] Audit operator/metric sensitivity.
- [x] Audit transport sensitivity.
- [x] Audit lagged aggregate/operator/flux response.
- [x] Add topology CAI attenuation packet.
- [x] Add topology ALI endpoint alignment/redundancy proxies.
- [x] Label suites rather than mixing gain/permeability/readback panels.
- [x] Record available and missing negative controls.
- [x] Preserve Paper-14 "do not import" constraints.

Result:

```text
artifact:
  outputs/p31/step21-topology-efficacy-audit-packet-v1/

classification:
  topology_local_efficacy_packet_pass_readback_policy_fixture_sensitive
```

Packet checks:

```text
topology_channel_present: true
operator_sensitive_all_fixtures: true
transport_sensitive_all_fixtures: true
lagged_transport_metric_supported_all_fixtures: true
negative_controls_pass_core: true
readback_policy_loop_not_universal: true
mass_parity_clean: true
```

Step 21 classification:

```text
v7 topology/readback efficacy is supported under declared constitutive
surfaces. Generated topology is present, transport and metric/operator
channels are material across Step 18A fixtures, lagged aggregate/operator/flux
response is visible, and core controls do not reproduce the same packet.
```

Important boundary:

```text
readback-only fixed-topology consequence:
  unsupported

readback policy-loop effect:
  fixture-sensitive

Q locality:
  endpoint-only and not universal

wrong-boundary topology mask:
  missing

shuffled owner labels:
  missing
```

Attenuation class:

```text
topology_permeability_metric_effective_readback_fixed_topology_attenuated_policy_loop_fixture_sensitive
```

Claim ceiling:

```text
P31 analysis-only topology/readback efficacy packet over existing v7
CPU/reference evidence. Supports declared topology constitutive-surface
efficacy; does not support subjective experience, native topology memory,
self-calibrated geometry, identity, reproduction, abundance, or a fixed-dx
material-limiter conclusion.
```

### Step 22 - Topology Efficacy Negative-Control Completion

- [x] Keep Step 22 diagnostic and negative-control focused.
- [x] Do not add topology mechanics.
- [x] Use the same fixed prepared topology response window.
- [x] Preserve the same leaf complex across compared rows.
- [x] Add wrong-boundary topology mask control.
- [x] Add shuffled owner-label control.
- [x] Retain hard barrier as endpoint control.
- [x] Use ordinary-open same-leaf complex as relation-specific baseline.
- [x] Check Q_E conservation.
- [x] Check topology remains fixed during the response window.
- [x] Check true topology packet presence.
- [x] Check wrong/shuffled controls do not reproduce true-region packet.
- [x] Check wrong/shuffled effects localize to their own artificial relation or
      attenuate.

Result:

```text
artifact:
  outputs/p31/step22-topology-negative-control-completion-v1/

classification:
  topology_efficacy_relation_specific_negative_controls_pass
```

Rows:

```text
hard_barrier_control:
  true prepared topology with topology coupling disabled.

ordinary_open_face_control:
  same leaf complex, split barriers and owner labels cleared.

true_topology_mask:
  original split/owner topology relation.

wrong_boundary_mask:
  same number of topology boundary pairs moved to flux-matched non-adjacent
  internal faces.

shuffled_owner_labels:
  same daughter-label counts, labels scrambled across owned leaves.
```

Baseline rule:

```text
Relation-specific rows are compared against ordinary_open_face_control.
Hard barrier is retained as an endpoint control.
```

Reason:

```text
Comparing wrong-boundary rows directly to hard_barrier_control mixes opening
the original true boundary with adding a wrong topology relation elsewhere.
The ordinary-open baseline isolates the effect of adding the declared topology
relation.
```

Checks:

```text
all_clean: true
all_q_e_conserved: true
same_leaf_ids_all_compared_rows: true
response_window_topology_fixed: true
true_topology_packet_present: true
ordinary_open_has_no_topology_channel: true
wrong_controls_have_boundary_surfaces: true
wrong_controls_fail_true_region_packet: true
wrong_controls_localize_to_own_or_scrambled_regions: true
```

Interpretation:

```text
The true topology relation produces the transport/operator/readback packet.
The ordinary-open control has no topology channel. Wrong-boundary and
shuffled-owner controls do not reproduce the packet in the true topology
region; their effects either attenuate or localize to their own artificial
relation.
```

Strengthened safe claim:

```text
v7 declared topology constitutive-surface efficacy is relation-specific under
wrong-boundary and shuffled-owner negative controls.
```

Claim ceiling:

```text
Still declared constitutive-surface efficacy only. No native topology memory,
self-calibrated geometry, identity, reproduction, abundance, experience, or
fixed-dx material-limiter conclusion.
```

### Step 23 - v7 Topology-Constitutive Tranche Closure

- [x] Keep Step 23 analysis-only.
- [x] Consolidate the v7 topology tranche across Steps 16-22.
- [x] Separate the original fixed-dx material-limiter question from the result
      actually earned by v7.
- [x] Record that fixed-dx PDE-RC already implements geometry-to-transport
      feedback through `C -> K[C] -> g[K] -> J -> continuity -> C`.
- [x] Avoid framing v7 as a new RC-theory result.
- [x] Avoid framing v7 as proof that fixed dx is the material limiter.
- [x] Freeze v7 as a contract-safe relation-specific implementation pattern.
- [x] Preserve blocked native memory, self-calibrated geometry, identity,
      reproduction, abundance, experience, and fixed-dx claims.

Result:

```text
artifact:
  outputs/p31/step23-v7-topology-tranche-closure-v1/

classification:
  step23_v7_topology_constitutive_tranche_closed_fixed_dx_unresolved
```

Interpretation:

```text
Step 23 freezes the v7 topology tranche as a contract-safe implementation
validation result. P31 did not prove fixed dx is the material limiter, and v7
does not add a new RC-theory claim that geometry affects transport. What it
did show is narrower: generated adaptive topology can be coupled into the
already-existing RC constitutive loop as a relation-specific derived surface
without violating Q_E conservation or relying on manual redistribution.
```

Fixed-dx line:

```text
status:
  unresolved_not_promoted

safe statement:
  P31 does not yet establish fixed dx as the material limiter.
  Quantitative fixed-dx comparison remains future work under matched mass,
  time, boundary, and topology-coupling semantics.
```

Topology tranche:

```text
status:
  closed_as_contract_safe_relation_specific_implementation_pattern

frozen result:
  v7 validates a contract-safe, relation-specific implementation pattern for
  coupling generated adaptive topology into PDE-RC constitutive surfaces.

clean earned statement:
  Generated voxel topology can be coupled into conservative face transport and
  metric/operator terms without manual redistribution, while passing
  relation-specific wrong-boundary and shuffled-owner controls.
```

What this does not mean:

```text
not_new_rc_theory:
  fixed-dx PDE-RC already implements C -> K[C] -> g[K] -> J -> continuity -> C.

not_fixed_dx_disproof:
  v7 does not show fixed dx lacks RC geometry/transport feedback or that fixed
  dx is the material limiter.

not_native_capacity:
  topology coupling coefficients remain declared; no native topology memory or
  self-calibrated geometry is shown.
```

Closure decision:

```text
freeze_v7_topology_tranche_as_substrate_control_result
```

Do not do next:

```text
do not add another v7 mechanism without a declared native-function target;
do not relabel topology efficacy as native memory;
do not relabel relation-specific topology efficacy as fixed-dx proof;
do not claim identity, reproduction, abundance, or experience from this tranche.
```

Claim ceiling:

```text
P31 analysis-only closure over existing evidence. Supports a contract-safe,
relation-specific v7 implementation pattern for coupling generated adaptive
topology into existing RC constitutive surfaces. Does not support fixed-dx
material-limiter conclusions, new RC theory, native topology memory,
self-calibrated geometry, identity, reproduction, abundance, or experience.
```

### Step 24A - v8 Scalable Face-Index Readiness

- [x] Create a separate v8 voxel simulator branch:
      `simulations/active/simulation-voxel-v8.py`.
- [x] Preserve v7 topology-coupled constitutive semantics.
- [x] Replace the all-pairs face construction path with an indexed
      edge/interval sweep.
- [x] Keep Step 24A as implementation readiness only, not as a fixed-dx
      material-limiter result.
- [x] Validate small v7/v8 face semantics parity.
- [x] Validate 128x128, 256x256, and 512x512 periodic face-table construction.
- [x] Add focused v8 tests:
      `tests/test_simulation_voxel_v8.py`.
- [x] Preserve v7 tests:
      `tests/test_simulation_voxel_v7.py`.
- [x] Record that the next scientific step must compare support ecology,
      masks, active nulls, and peak/body/ghost partitions rather than only
      topology mechanisms.

Result:

```text
artifact:
  outputs/p31/step24a-v8-scalable-face-index-readiness-v1/

implementation:
  simulations/active/simulation-voxel-v8.py

script:
  experiments/scripts/p31_run_step24a_v8_scalable_face_index_readiness.py

classification:
  step24a_v8_scalable_face_index_ready_for_512_support_ecology
```

Validation:

```text
v7/v8 parity:
  n: 32
  v7 faces: 2048
  v8 faces: 2048
  signatures match: true
  speedup factor: about 20.4x

v8 high-resolution readiness:
  128x128:
    leaves: 16384
    faces: 32768
    elapsed: about 0.183 s

  256x256:
    leaves: 65536
    faces: 131072
    elapsed: about 0.896 s

  512x512:
    leaves: 262144
    faces: 524288
    elapsed: about 3.640 s
```

Interpretation:

```text
v8 preserves v7 uniform face semantics in the bounded parity check and builds
128/256/512 uniform periodic face graphs with expected counts. This removes the
v7 all-pairs face-construction bottleneck for high-resolution support-ecology
audits.
```

Claim ceiling:

```text
Implementation readiness only. Step 24A does not compare fixed dx and voxels,
does not support a material-limiter claim, and does not add new topology or
readback mechanics.
```

Next step:

```text
Step 24B should run the actual high-resolution support-ecology comparison:
  fixed-grid and voxel support-area masks;
  active-null masks;
  peak/body/ghost partitions;
  relation-specific topology support;
  matched declared regimes.
```

### Step 24B - v8 High-Resolution Support Ecology Comparison

- [x] Keep Step 24B as a support-ecology comparison, not a new mechanism.
- [x] Use v8 after Step 24A face-index readiness.
- [x] Compare fixed base support, adaptive support, and fixed-fine support.
- [x] Use active shifted comparators rather than empty nulls.
- [x] Rasterize outputs onto a common evaluation grid.
- [x] Measure active support, peak, body, ghost, and refined support masks.
- [x] Measure target-minus-active-null support margins.
- [x] Preserve clean mass/limiter gates.
- [x] Record policy boundary: topology/readback policy layers are off.
- [x] Record that ordinary base-loop readback fields still exist.
- [x] Record runtime boundary and future row-parallel execution requirement.

Result:

```text
artifact:
  outputs/p31/step24b-v8-high-res-support-ecology-comparison-v1/

script:
  experiments/scripts/p31_run_step24b_v8_high_res_support_ecology_comparison.py

classification:
  step24b_adaptive_support_ecology_difference_fixed_dx_unresolved
```

Rows:

```text
fixed_128:
  uniform 128x128 support, no refinement

adaptive_128_l1:
  128x128 base support with one quadtree refinement level

fixed_256:
  uniform 256x256 fixed-fine control
```

Policy boundary:

```text
split_mode:
  off

topology_coupling_mode:
  off

topology_metric_mode:
  off

topology_readback_mode:
  off

base-loop readback:
  present as ordinary rb_x/rb_y/rb_term from v8/v22-core transport history
```

Clean gates:

```text
all_branches_clean: true
q_e_rel_error: 0.0 in all rows
global_flux_limited_fraction_max: 0.0 in all rows
```

Mask comparisons:

```text
adaptive_vs_fixed128:
  active_jaccard: 0.833915
  body_jaccard: 0.555087
  peak_jaccard: 0.219331
  ghost_jaccard: 0.999651
  flux_density_l1_mean: 15.370255

adaptive_vs_fixed256:
  active_jaccard: 0.282634
  body_jaccard: 0.143106
  peak_jaccard: 0.113752
  ghost_jaccard: 0.232653
  flux_density_l1_mean: 139.108441
```

Adaptive support object:

```text
adaptive_128_l1:
  refinement_event_count: 1024
  leaf_count: 19456
  refined_area_fraction: 0.0625
  refined_flux_fraction: 0.662176
```

Active-null specificity:

```text
target_minus_max_active_null_flux_fraction: +0.101005
target_minus_max_active_null_q_fraction: +0.000862
target_minus_max_active_null_active_coverage: -0.064380
target_minus_max_active_null_refined_coverage: +0.491071
```

Interpretation:

```text
Adaptive support refined active regions and produced support masks that differ
from fixed coarse and fixed-fine controls, but the difference is not yet
target-specific against active nulls.
```

Runtime boundary:

```text
fixed_128: about 95 s
adaptive_128_l1: about 159 s
fixed_256: about 408 s
artifact size: about 211 MB
```

Future CPU panels:

```text
Run independent rows with up to 8 worker processes when rows are independent.
Do not use this serial Step 24B execution model for larger panels.
```

Claim ceiling:

```text
CPU/reference v8 support-ecology comparison only. Supports mask/support
classification at high resolution. Does not prove fixed dx is the material
limiter, does not compare against v22/v23 CUDA, and does not support abundance,
reproduction, identity, or native topology memory.
```

Follow-up:

```text
Step 24C should run the same support-ecology comparison with the full declared
split/topology/readback/metric policy surface enabled.

Step 24D should classify 24B and 24C together against the P30 evolved-area,
active-null, peak/body/ghost, and support-topology evidence.

Do this before adding new geometry or 512-scale dynamics.
```

### Step 24C - v8 Policy-Enabled Support Ecology Comparison

- [x] Repeat the Step 24B support-ecology comparison with full declared v7/v8
      policy surfaces active.
- [x] Enable execute split, daughter-local split coupling, topology
      permeability, topology tension readback, and topology metric tensor
      coupling.
- [x] Preserve the same fixed/adaptive/fixed-fine row family used by Step 24B.
- [x] Use row-parallel execution with up to eight independent worker processes.
- [x] Verify clean Q_E conservation and limiter gates.
- [x] Verify split execution and topology boundary presence in every branch.
- [x] Verify topology readback and topology metric signals are nonzero.
- [x] Classify whether full readback/topology policy changes the support
      ecology class from Step 24B.
- [x] Keep the claim boundary explicit: policy-enabled topology/readback is not
      native topology memory.

Result:

```text
artifact:
  outputs/p31/step24c-v8-policy-enabled-support-ecology-comparison-v1/

script:
  experiments/scripts/p31_run_step24c_v8_policy_enabled_support_ecology_comparison.py

classification:
  step24c_policy_enabled_support_ecology_difference_fixed_dx_unresolved
```

Policy stack:

```text
split_mode: execute
split_coupling_mode: daughter_local_refinement_v1
topology_coupling_mode: permeability_v1
topology_readback_mode: tension_v1
topology_readback_tension_weight: 50.0
topology_metric_mode: tension_tensor_v1
topology_metric_tensor_weight: 0.01
topology_permeability: 0.25
```

Clean gates:

```text
all_branches_clean: true
all_split_executed: true
all_topology_boundary_present: true
all_topology_readback_signal_present: true
all_topology_metric_signal_present: true
policy_active: true
q_e_rel_error: 0.0 in all rows
global_flux_limited_fraction_max: 0.0 in all rows
```

Policy-enabled adaptive support object:

```text
policy_adaptive_128_l1:
  refinement_event_count: 984
  leaf_count: 19336
  refined_area_fraction: 0.060059
  refined_flux_fraction: 0.555516
  topology_owner_boundary_face_count: 20
  topology_split_boundary_face_count: 14
  topology_readback_tension_signal_l1: 516.706448
  topology_tensor_norm_max: 5.808868
```

Mask comparisons:

```text
adaptive_vs_fixed128:
  active_jaccard: 0.797922
  body_jaccard: 0.501973
  peak_jaccard: 0.206992
  ghost_jaccard: 0.997909
  flux_density_l1_mean: 17.038004

adaptive_vs_fixed256:
  active_jaccard: 0.293786
  body_jaccard: 0.175603
  peak_jaccard: 0.135931
  ghost_jaccard: 0.232509
  flux_density_l1_mean: 136.989065
```

Active-null specificity:

```text
target_minus_max_active_null_flux_fraction: +0.093777
target_minus_max_active_null_q_fraction: +0.000856
target_minus_max_active_null_active_coverage: -0.059680
target_minus_max_active_null_refined_coverage: +0.531955
```

Interpretation:

```text
The full declared policy stack is active and adaptive support differs from
both fixed controls, but the result remains not target-specific against active
nulls. The semantic support-ecology class is the same as Step 24B, with richer
topology/readback observability.
```

Claim ceiling:

```text
CPU/reference v8 policy-enabled support-ecology comparison only. The
topology/readback/metric surface is explicitly declared. This does not prove
native topology memory, fixed-dx material limitation, abundance, reproduction,
identity, or experience.
```

### Step 24D - Support Ecology and P30 Comparative Classifier

- [x] Classify Step 24B and Step 24C together.
- [x] Compare the voxel support-ecology evidence to the P30 evolved-area
      problem.
- [x] Distinguish support-capacity preservation from support-area expansion.
- [x] Distinguish topology-pattern preservation from native topology memory.
- [x] Check whether the readback/topology policy changes the semantic support
      ecology class.
- [x] Keep active-null specificity and fixed-dx material-limiter status
      separate from support observability.

Result:

```text
artifact:
  outputs/p31/step24d-support-ecology-p30-comparative-classifier-v1/

script:
  experiments/scripts/p31_run_step24d_support_ecology_p30_comparative_classifier.py

classification:
  step24d_voxel_support_capacity_observable_topology_preserved_specificity_unresolved
```

Joint classifications:

```text
support_capacity:
  adaptive_refined_flux_material_support_capacity

support_area:
  support_area_preservation_is_capacity_and_flux_concentration_not_area_expansion

topology_pattern:
  topology_pattern_preserved_as_explicit_substrate_relation_under_declared_policy

readback_policy:
  readback_policy_activates_topology_surface_without_changing_joint_class

active_null_specificity:
  active_null_specificity_blocker_persists

fixed_dx:
  fixed_dx_material_limiter_unresolved_resolution_effect_material

p30_evolved_area:
  p30_evolved_area_ambiguity_reduced_not_eliminated_by_voxels
```

Key comparison:

```text
24B adaptive refined support:
  area fraction: 0.062500
  flux fraction: 0.662176

24C adaptive refined support:
  area fraction: 0.060059
  flux fraction: 0.555516
```

Interpretation:

```text
Voxels make support capacity auditable as leaves, levels, refined area, and
refined flux rather than only post-hoc masks. With 24C policy enabled, they
also make topology patterns auditable as owner/split/coarse-fine face
relations. This reduces the P30 evolved-area ambiguity, but does not eliminate
it: active nulls still compete, fixed-fine controls materially change masks,
and topology/readback remains declared policy.
```

Claim ceiling:

```text
Analysis-only classifier over 24B/24C plus P30 document anchors. Supports that
adaptive voxels make support capacity and topology patterns more observable and
can preserve topology relations under a declared policy surface. Does not
support target-specific preservation, fixed-dx material-limiter proof, native
topology memory, abundance, reproduction, identity, or experience.
```

Next boundary:

```text
Ask whether refined support/topology remains active through a longer
concentration window and whether active-null-generic refined support can be
separated from target/local-specific support without turning the branch into
parameter search.
```

### Step 24E - Long-Window Refined Topology Activity

- [x] Treat Step 24E as a horizon ladder, not a parameter search.
- [x] Keep source field, geometry, adaptive mode, split policy, topology
      permeability, topology readback, and topology metric settings fixed.
- [x] Run the adaptive policy row at horizons 16, 32, and 48.
- [x] Use independent row-parallel execution for horizon endpoints.
- [x] Verify clean Q_E conservation and limiter gates.
- [x] Verify topology/readback/metric policy activity at every horizon.
- [x] Measure refined support persistence through the longer window.
- [x] Measure target-vs-active-null flux, active coverage, and refined
      coverage over time.
- [x] Record whether the active-null blocker persists or changes with horizon.

Implementation note:

```text
The first 24E attempt exposed a source-field race: each worker tried to write
and read the same NPZ source file. The script now creates the source field once
in the parent process and passes the path into workers.
```

Result:

```text
artifact:
  outputs/p31/step24e-long-window-refined-topology-activity-v1/

script:
  experiments/scripts/p31_run_step24e_long_window_refined_topology_activity.py

classification:
  step24e_long_window_target_specific_refined_topology_activity_candidate
```

Clean gates:

```text
all_rows_clean: true
all_policy_active: true
refined_material_all_horizons: true
topology_flux_material_late: true
```

Trajectory:

```text
refined_area_fraction:
  step16: 0.060059
  step32: 0.122559
  step48: 0.185059

refined_flux_fraction:
  step16: 0.555516
  step32: 0.310307
  step48: 0.394080

topology_readback_tension_signal_l1:
  step16: 516.706448
  step32: 337.282808
  step48: 440.329954

topology_tensor_norm_max:
  step16: 5.808868
  step32: 3.563570
  step48: 6.019154
```

Target-vs-active-null margins:

```text
target_minus_max_null_flux:
  step16: +0.093777
  step32: +0.016494
  step48: +0.012730

target_minus_max_null_active:
  step16: -0.059680
  step32: +0.064850
  step48: +0.043703

target_minus_max_null_refined:
  step16: +0.531955
  step32: +0.434680
  step48: +0.406955
```

Interpretation:

```text
The refined support/topology object remains materially active through the
longer horizon. The active-null blocker present at step16 flips by step32 and
remains positive at step48 across flux, active coverage, and refined coverage.
This is a single-fixture target-specific refined-topology activity candidate,
not a replicated preservation proof.
```

Caveat:

```text
ghost_flux_fraction rises:
  step16: 0.001986
  step32: 0.161591
  step48: 0.281236

body_flux_fraction drops:
  step16: 0.387772
  step32: 0.183057
  step48: 0.163549
```

Claim ceiling:

```text
CPU/reference v8 horizon-ladder evidence only. Supports persistence of refined
support/topology activity under the declared 24C policy stack and identifies a
single-fixture target-specific candidate. Does not prove fixed-dx material
limitation, native topology memory, replicated target-specific preservation,
abundance, reproduction, identity, or experience.
```

Next boundary:

```text
Step 24F should run matched horizon controls or replication:
  fixed/no-policy or fresh-seed rows should reproduce, weaken, or erase the
  target-specific late relation.

Do not tune the same geometry before this control boundary is classified.
```

### Step 24F - Adaptive Support-Capacity Carrier Relation Control

- [x] Use Step 24F to answer the carrier-relation question directly:
      does adaptive local dx / support capacity change the carrier relation
      compared with matched fixed dx controls?
- [x] Reuse the Step 24E adaptive-policy horizon rows instead of rerunning
      them.
- [x] Reuse available Step 24B/24C fixed and no-policy endpoints where they
      match the 24F contract.
- [x] Run only missing matched controls:
      adaptive no-policy at steps 32/48, fixed128 policy at steps 32/48, and
      fixed256 policy at steps 32/48.
- [x] Keep source field, horizons, support fixture, and policy definitions fixed.
- [x] Compare four branch families:
      adaptive policy, adaptive no-policy, fixed128 policy, and fixed256 policy.
- [x] Classify whether the Step 24E late target-specific relation is adaptive
      support-capacity-specific, policy-only, fixed-resolution-equivalent,
      generic horizon relaxation, or active-null-generic.
- [x] Keep the claim ceiling at matched-control candidate evidence.

Result:

```text
artifact:
  outputs/p31/step24f-adaptive-support-capacity-carrier-relation-control-v1/

script:
  experiments/scripts/p31_run_step24f_adaptive_support_capacity_carrier_relation_control.py

classification:
  step24f_adaptive_policy_support_capacity_changes_carrier_relation_candidate
```

Matrix:

```text
branches:
  adaptive_policy:
    adaptive 128x128 base + one-level quadtree + full 24C policy stack

  adaptive_no_policy:
    adaptive 128x128 base + one-level quadtree, with split/topology/readback
    policy disabled

  fixed128_policy:
    fixed 128x128 dx + full 24C policy stack

  fixed256_policy:
    fixed 256x256 dx + full 24C policy stack

horizons:
  16, 32, 48

new rows run:
  6
```

Clean gates:

```text
complete_matrix: true
all_rows_clean: true
fixed_any_target_specific: false
adaptive_any_target_specific: true
adaptive_policy_only: true
adaptive_support_capacity_specific: true
```

Late step48 comparison:

```text
adaptive_policy:
  target_minus_max_null_flux:   +0.012730
  target_minus_max_null_active: +0.043703
  target_minus_max_null_refined:+0.406955
  refined_area_fraction:         0.185059
  topology_readback_tension_l1:  440.329954
  topology_tensor_norm_max:      6.019154

adaptive_no_policy:
  target_minus_max_null_flux:   +0.009985
  target_minus_max_null_active: +0.051222
  target_minus_max_null_refined:+0.307331
  refined_area_fraction:         0.187500
  topology_readback_tension_l1:  0.000000
  topology_tensor_norm_max:      0.000000

fixed128_policy:
  target_minus_max_null_flux:   -0.005167
  target_minus_max_null_active:  0.000000
  target_minus_max_null_refined: 0.000000
  refined_area_fraction:         0.000000
  topology_readback_tension_l1:  1.493240
  topology_tensor_norm_max:      0.001720

fixed256_policy:
  target_minus_max_null_flux:   +0.000465
  target_minus_max_null_active: -0.043703
  target_minus_max_null_refined: 0.000000
  refined_area_fraction:         0.000000
  topology_readback_tension_l1:  863.446639
  topology_tensor_norm_max:      7.013005
```

Interpretation:

```text
Only the adaptive policy row expresses the full late target-specific carrier
relation under the declared gate: positive target-minus-active-null flux,
positive target-minus-active-null active coverage, and material refined support.

Adaptive no-policy is important but incomplete. It preserves adaptive refined
support and has positive active/refined margins, but it has no topology/readback
policy channel and its late flux margin remains just below the declared full
carrier-relation threshold.

Fixed dx policy controls are also important. They activate split/topology policy
channels, and fixed256 especially has a strong topology readback/tensor signal,
but neither fixed128 nor fixed256 reproduces the target-specific carrier
relation. Higher fixed resolution alone therefore does not reproduce the Step
24E relation in this fixture.

The observed candidate is not "adaptive local dx alone" and not "policy alone."
It is adaptive local support capacity coupled to the declared topology/readback
policy surface.
```

Claim ceiling:

```text
CPU/reference v8 matched-control evidence only.

Supports an adaptive support-capacity plus declared-policy carrier-relation
candidate in this fixture.

Does not prove fixed-dx material limitation broadly, native topology memory,
abundance, reproduction, identity, or experience.
```

Next boundary:

```text
Step 24G should replicate the adaptive_policy winning branch family with fresh
seeds or a second fixture before promoting the relation beyond single-fixture
candidate evidence.

If replication fails, classify 24F as a fixture-local adaptive-policy relation.
If replication passes, the stronger claim becomes adaptive support-capacity
carrier relation replicated under matched fixed-dx controls.
```

### Step 24G - Adaptive-Policy Source-Fixture Replication

- [x] Treat nominal simulator seed changes as insufficient replication for this
      tranche, because `init_mode="field"` makes the source field deterministic
      and v8 does not otherwise use the seed in the field-loaded runtime path.
- [x] Use deterministic source-field variants as the replication axis.
- [x] Keep the branch, late horizon, geometry class, and policy stack fixed.
- [x] Reuse the Step 24F baseline rows for source seed 2701.
- [x] Run fresh source fixtures 2711 and 2712.
- [x] Compare only the winning `adaptive_policy` branch against the strongest
      fixed-resolution policy control, `fixed256_policy`.
- [x] Preserve the 24F gate:
      target-minus-active-null flux > 0.01, active coverage > 0, and refined
      coverage > 0.05.
- [x] Classify whether adaptive policy replicates across fresh source fixtures
      while fixed256 remains negative.

Result:

```text
artifact:
  outputs/p31/step24g-adaptive-policy-source-fixture-replication-v1/

script:
  experiments/scripts/p31_run_step24g_adaptive_policy_source_fixture_replication.py

classification:
  step24g_adaptive_policy_carrier_relation_replicates_across_source_fixtures_candidate
```

Design:

```text
horizon:
  48

source fixtures:
  2701 baseline, reused from Step 24F
  2711 fresh deterministic source-field variant
  2712 fresh deterministic source-field variant

branches:
  adaptive_policy:
    adaptive 128x128 base + one-level quadtree + full 24C policy stack

  fixed256_policy:
    fixed 256x256 dx + full 24C policy stack
```

Clean gates:

```text
complete_matrix: true
all_rows_clean: true
all_topology_active: true

adaptive_policy_target_specific:
  2701: true
  2711: true
  2712: true

fixed256_policy_target_specific:
  2701: false
  2711: false
  2712: false

fresh_adaptive_policy_pass_count: 2 / 2
fresh_fixed256_policy_pass_count: 0 / 2
```

Late step48 margins:

```text
adaptive_policy:
  seed2701:
    target_minus_max_null_flux:   +0.012730
    target_minus_max_null_active: +0.043703
    target_minus_max_null_refined:+0.406955
    refined_area_fraction:         0.185059

  seed2711:
    target_minus_max_null_flux:   +0.012715
    target_minus_max_null_active: +0.048872
    target_minus_max_null_refined:+0.433741
    refined_area_fraction:         0.185364

  seed2712:
    target_minus_max_null_flux:   +0.013480
    target_minus_max_null_active: +0.038064
    target_minus_max_null_refined:+0.438910
    refined_area_fraction:         0.183960

fixed256_policy:
  seed2701:
    target_minus_max_null_flux:   +0.000465
    target_minus_max_null_active: -0.043703
    target_minus_max_null_refined: 0.000000

  seed2711:
    target_minus_max_null_flux:   +0.000264
    target_minus_max_null_active: -0.008459
    target_minus_max_null_refined: 0.000000

  seed2712:
    target_minus_max_null_flux:   +0.000167
    target_minus_max_null_active: -0.045113
    target_minus_max_null_refined: 0.000000
```

Topology/readback activity was present in every row. The fixed256 controls were
not inactive controls:

```text
fixed256 topology_readback_tension_signal_l1:
  seed2701: 863.446639
  seed2711: 975.828362
  seed2712: 995.641888

fixed256 topology_tensor_norm_max:
  seed2701: 7.013005
  seed2711: 7.266178
  seed2712: 4.846497
```

Interpretation:

```text
The adaptive-policy carrier-relation candidate from 24F replicates across both
fresh source-field variants, while fixed256 policy controls remain negative.

This strengthens 24F from a single-fixture candidate to a source-fixture
replication candidate. It does not prove that fixed dx is the broad material
limiter. It does show that, in this support-ecology class, higher fixed
resolution plus the same policy surface did not reproduce the adaptive
support-capacity carrier relation.
```

Claim ceiling:

```text
CPU/reference v8 source-fixture replication evidence only.

Supports an adaptive support-capacity plus declared-policy carrier-relation
candidate replicated across two fresh source-field variants against fixed256
policy controls.

Does not prove fixed-dx material limitation broadly, native topology memory,
abundance, reproduction, identity, or experience.
```

Next boundary:

```text
Step 24H should broaden only if the claim needs broadening:
  either add no-policy/fixed128 replication controls,
  or move to a second qualitatively different support fixture.

Do not convert the replicated 24G result into a broad parameter search. The
next useful question is which generator condition makes adaptive support
capacity plus declared policy produce the carrier relation.
```

### Post-24F/24G Claim Boundary

```text
Earlier P31 boundary:
  P31 had not shown fixed dx was a material limiter.
  It had only shown that adaptive topology can be coupled safely into the RC
  loop.

Updated P31 boundary after 24F/24G:
  In this support-ecology class, adaptive support capacity plus the declared
  topology/readback policy produces a replicated carrier-relation candidate
  that matched fixed256 policy controls do not reproduce.
```

What changed:

```text
Step 24F established:
  adaptive local dx alone is incomplete;
  declared topology/readback policy alone is incomplete;
  adaptive support capacity plus declared policy is the candidate combination.

Step 24G established:
  the adaptive_policy branch passes the late carrier-relation gate across the
  baseline and two fresh deterministic source-field variants;
  the fixed256_policy branch remains negative across the same fixtures;
  fixed256 controls are not inactive, since topology/readback/tensor activity is
  strong.
```

Current strongest safe statement:

```text
P31 now has replicated CPU/reference evidence that adaptive support capacity,
when coupled to the declared topology/readback policy, changes the carrier
relation relative to matched fixed-dx policy controls in the tested
support-ecology class.
```

Still blocked:

```text
broad fixed-dx material-limiter conclusion
native topology memory
self-calibrated geometry
abundance
reproduction
identity
experience
```

### Step 24H - Replicated Full Control-Matrix Completion

- [ ] Treat Step 24H as control completion, not broadening.
- [ ] Reuse Step 24G source fixtures 2701, 2711, and 2712.
- [ ] Reuse existing Step 24F baseline rows for 2701 where possible.
- [ ] Run missing source-fixture controls for 2711 and 2712:
      `adaptive_no_policy`, `fixed128_policy`.
- [ ] Keep horizon fixed at step48.
- [ ] Keep source fixture class, policy stack, support geometry class, and gates
      fixed.
- [ ] Compare the full replicated 24F matrix:
      `adaptive_policy`, `adaptive_no_policy`, `fixed128_policy`,
      `fixed256_policy`.
- [ ] Classify whether the 24G result remains:
      adaptive-support-capacity-plus-policy specific,
      adaptive-local-dx-general,
      policy-only,
      fixed-resolution-equivalent,
      or fixture-local.

Purpose:

```text
24G replicated the winning adaptive_policy branch against fixed256_policy.
24H should close the rest of the 24F controls across the same fresh fixtures
before moving to a second support fixture.
```

Pass condition:

```text
adaptive_policy:
  passes the late carrier-relation gate across source fixtures.

adaptive_no_policy:
  remains incomplete or materially weaker under the same gate.

fixed128_policy and fixed256_policy:
  remain negative under the same gate.

all rows:
  clean Q_E/limiter gates;
  comparable source-fixture contract;
  no geometry/gain search.
```

Claim if passed:

```text
Replicated full-control-matrix evidence supports that, in the tested
support-ecology class, the carrier relation depends on adaptive support capacity
coupled to the declared topology/readback policy surface, not on adaptive dx
alone, policy alone, or higher fixed resolution alone.
```

If 24H fails:

```text
Reclassify the result into the observed branch:
  adaptive-local-dx-general,
  policy-sensitive but not adaptive-specific,
  fixed-resolution-equivalent,
  or source-fixture-local.

Do not broaden to a second fixture until this control relation is named.
```

### Step 25 - Final Claim Review and Substrate Handoff

- [x] Treat Step 25 as closure/handoff, not another voxel mechanism step.
- [x] Preserve the three-substrate role split:
      fixed-dx PDE as baseline field substrate,
      adaptive voxels as substrate-capacity witness / diagnostic bridge,
      LGRC as strongest execution substrate for full RC dynamics.
- [x] State that 24F/24G are enough to justify adaptive support capacity as a
      material substrate axis in the tested support-ecology class.
- [x] State that voxels are not adopted as the main substrate for identity,
      abundance, movement, native topology memory, reproduction, or full RC
      organism behavior.
- [x] Keep 24H as optional control-matrix hardening if the P31 claim needs more
      defensibility, not as a required mechanism-expansion step.
- [x] Define LGRC handoff questions using the voxel lesson:
      substrate capacity matters, topology/readback coupling matters, and fixed
      spatial sampling is not automatically equivalent to adaptive support.

Closure statement:

```text
P31 establishes adaptive support capacity as a material substrate axis for
PDE-RC carrier expression in the tested support-ecology class. Adaptive voxels
are therefore validated as a substrate-control and bridge layer between fixed-dx
PDEs and LGRC. Further full-capacity RC work should proceed in LGRC, not by
expanding the voxel substrate into a second graph/causal runtime.
```

Substrate roles:

```text
fixed-dx PDE:
  baseline field substrate.

adaptive voxels:
  substrate-capacity witness / diagnostic bridge.

LGRC:
  strongest execution substrate for full RC dynamics.
```

What voxels have earned:

```text
adaptive local support capacity is not merely cosmetic;
higher fixed resolution plus the same policy surface did not reproduce the
adaptive carrier relation in the tested support-ecology class;
adaptive capacity can be a material substrate axis.
```

What voxels have not earned:

```text
voxels are the final RC substrate;
voxels solve abundance;
fixed dx always fails;
adaptive topology is native memory;
identity, reproduction, experience, or self-calibrated geometry.
```

Recommended handoff:

```text
Voxels showed why substrate capacity matters.
LGRC is where the full RC organism should be built.
```

Result:

```text
artifact:
  outputs/p31/step25-final-claim-review-substrate-handoff-v1/

script:
  experiments/scripts/p31_run_step25_final_claim_review_substrate_handoff.py

classification:
  step25_p31_substrate_handoff_complete_adaptive_capacity_bridge_to_lgrc
```

Checks:

```text
step23_topology_tranche_closed_or_available: true
step24f_candidate_isolated: true
step24g_candidate_replicated: true
adaptive_policy_positive_across_source_fixtures: true
fixed256_controls_negative_across_source_fixtures: true
claim_ceiling_preserved: true
handoff_declared: true
```

Final Step 25 interpretation:

```text
P31 closes the adaptive-voxel tranche as a substrate-capacity bridge. Steps
24F/24G make the voxel result stronger than a mere implementation smoke:
adaptive support capacity plus declared topology/readback policy changes the
carrier relation relative to matched fixed-dx policy controls in the tested
support-ecology class.

The result remains bounded and does not promote broad fixed-dx
material-limiter, identity, abundance, reproduction, or experience claims.
Full RC-capacity work should move to LGRC.
```

Step 25 next step:

```text
Move full-capacity RC work to LGRC.

Keep voxel Step 24H only as optional control-matrix hardening if the P31 claim
needs additional defensibility.
```
