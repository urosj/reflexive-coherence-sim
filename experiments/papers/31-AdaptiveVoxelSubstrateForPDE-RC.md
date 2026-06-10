# Paper 31 - Adaptive Voxel Substrate for PDE-RC

Status: hypothesis and implementation design.

Paper 31 starts from the Step 60 boundary in P30. P30 did not fail because one
more geometry or source-mode tweak was missing. It exposed a substrate question:
on a fixed Cartesian mesh, concentration tends to become higher authority in
fewer cells. A broad body can remain as metric/readback footprint, but that is
not the same as active C/J transport authority. Split events and split-feedback
can create real PDE differences, but fixed-grid abundance still requires an
explicit redistribution or coupling authority.

The P31 hypothesis is therefore:

```text
Does RC abundance require adaptive spatial capacity?
```

This is not a claim that adaptive voxels solve RC. It is the next testable
implementation family.

## Core Hypothesis

In v22/v23, concentration happens on a fixed dx substrate:

```text
mass concentrates
-> fewer fixed pixels carry more authority
-> body becomes passive footprint or ghost
-> peak dominates the local carrier relation
```

An adaptive finite-volume / voxel substrate asks whether that same concentration
pressure can be interpreted differently:

```text
mass concentrates
-> local cells refine
-> the region gains representational capacity
-> concentration becomes a denser active carrier network
```

The target is not to prevent concentration. The target is to test whether
concentration can become local network formation rather than single-cell
authority collapse.

## Claim Boundary

P31 is a new implementation family. Its results must not be reported as direct
v22/v23 evidence, and the implementation should not be framed as a replacement
for `simulation-v22-cuda.py` or `simulation-v23-cuda.py`. The goal is to build
a general RC simulation substrate whose spatial support is adaptive cells /
voxels rather than a static mesh with fixed `dx`.

Supported starting point:

```text
P30 shows that fixed dx v22/v23 is concentration-prone and that split
redistribution is not native without explicit support.
```

P31 asks:

```text
If spatial capacity adapts, does the same RC pressure produce richer carrier
structure?
```

P31 must not claim:

```text
adaptive voxels prove the 2025-11 RC papers;
adaptive voxels prove v22/v23 abundance;
fixed-grid failures were only numerical artifacts.
```

The correct claim shape is comparative:

```text
fixed-grid substrate expresses X;
adaptive voxel substrate expresses Y under matched declared regime;
therefore substrate capacity is or is not a material axis for RC abundance.
```

## Simulator Lineage Naming

P31 uses its own simulator lineage. It should not continue the fixed-grid
`simulation-vNN-cuda.py` naming sequence.

The naming convention is:

```text
simulation-voxel-v1.py
simulation-voxel-v2.py
simulation-voxel-v3.py
```

for CPU/reference or backend-neutral voxel simulators, and only later:

```text
simulation-voxel-v1-cuda.py
simulation-voxel-v2-cuda.py
```

once the voxel substrate has a CUDA backend.

This makes the implementation boundary visible in filenames:

```text
simulation-v22-cuda.py:
  fixed Cartesian mesh PDE-RC lineage.

simulation-v23-cuda.py:
  fixed Cartesian mesh PDE-RC lineage with scalar-pair/split-feedback probes.

simulation-voxel-v1.py:
  adaptive voxel/cell RC simulator lineage.
```

The voxel line may translate concepts from v22/v23, but it must not present
itself as v24 or as a direct successor to the fixed-grid CUDA lineage.

## Theory Alignment Contract

Before implementation, P31 should preserve the RC loop as a discrete ordering:

```text
C / Q
-> K[C]
-> g[K]
-> face flux J / F
-> conservative update of Q
```

A voxel substrate is acceptable only if it preserves these boundaries:

```text
1. Q/C is primitive.

2. K, g, metric volume, gradients, basin labels, event pressure, and support
   classes are derived.

3. Transport occurs only through explicit face fluxes or declared
   boundary/source terms.

4. Refinement/coarsening changes representational support, not coherence
   content.

5. Topology changes are changes in support/connectivity, not manual semantic
   redistribution.

6. Any source, projection, clipping, or nonnegative closure is declared as a
   regime/control surface.
```

This contract prevents P31 from becoming only adaptive mesh refinement around
the old fixed-grid PDE. The intended test is sharper:

```text
fixed-grid substrate:
  coherence redistributes over fixed representational capacity.

adaptive voxel substrate:
  coherence redistribution can also change local support capacity.
```

The candidate support-capacity variable is:

```text
R_i(t):
  representational capacity allocated to region V_i.
```

In v22/v23, `R_i` is effectively constant because `dx` is fixed. In P31, `R_i`
changes through refinement/coarsening. The P31 question becomes:

```text
Does RC abundance require adaptive support capacity coupled to coherence
pressure?
```

## Implementation Family

The first implementation can be a small 2D adaptive finite-volume prototype,
but only as a learning bridge. It is not the final P31 simulator. Its job is to
make the transition from v22-style fixed-grid PDE updates to cell/voxel-based
transport explicit: what must be conserved, what changes when `dx` is not
global, how neighbor faces replace stencil operations, and how refinement
changes the meaning of concentration.

Implementation pass 1 created that transition prototype:

```text
simulations/active/simulation-voxel-v1.py
```

Current status:

```text
CPU/reference only
2D uniform cells
no refinement yet
closed source mode only
Q^E conserved as implementation mass
C derived from Q^E / area
explicit face fluxes
metric_lag_mode = previous_step
Q^g reported only as diagnostic
```

Smoke artifact:

```text
outputs/p31/simulation-voxel-v1-smoke-v1/
```

Focused tests:

```text
tests/test_simulation_voxel_v1.py
```

This pass establishes V0/V1 implementation scaffolding only. It is not evidence
for adaptive abundance, concentration-as-refinement, or split consequence,
because refinement is not implemented yet.

Implementation pass 2 added Step 5 conservative refinement semantics:

```text
refinement_mode = quadtree_overlay
```

Artifact:

```text
outputs/p31/simulation-voxel-v1-step5-refinement-smoke-v1/
```

Current refinement boundary:

```text
implemented:
  trigger computed from pre-refinement state;
  selected parent cells split into four child records;
  child Q^E and child area are initialized conservatively;
  parent-child lineage is serialized to refinement_events.jsonl;
  state_final.npz records refined parent ids and child mass/area arrays;
  telemetry reports effective support capacity and conservation error.

not implemented:
  unequal-face adaptive transport over refined children;
  child-level metric/readback evolution;
  coarsening;
  split/event-pressure refinement;
  CUDA backend.
```

The important claim boundary is that Step 5 proves refinement can be recorded
as a clean substrate operation. It does not yet prove that refinement changes
the carrier relation, because the refined children are not yet used as active
transport leaves in subsequent updates.

Step 6 then reviewed whether v1 is sufficient for claim-bearing P31 evidence:

```text
experiments/scripts/p31_run_step6_general_voxel_simulator_design_review.py
outputs/p31/step6-general-voxel-simulator-design-review-v1/
```

Verdict/class:

```text
completed_analysis_only_design_review
v1_transition_overlay_insufficient_for_claim_evidence_v2_active_leaf_quadtree_required
```

The answer is no: `simulation-voxel-v1.py` is correct as a transition
prototype, but still too fixed-grid-like for Step 7. Its refinement children
are serialized overlay records. They do not participate in the transport loop;
`compute_face_fluxes` still uses uniform array faces and global `dx/dy`;
`derive_geometry` still uses fixed-grid gradients.

So P31 should not run the P30 Step 60E matched comparison yet. That would only
compare fixed-grid transport against fixed-grid transport with refinement
annotations.

Step 6 freezes the next implementation boundary:

```text
freeze:
  simulation-voxel-v1.py as CPU/reference transition prototype.

next:
  simulation-voxel-v2.py as an active-leaf 2D quadtree finite-volume solver.

not yet:
  3D voxel CUDA,
  arbitrary unstructured cell complex,
  Step 60E evidence comparison.
```

The v2 simulator must introduce a real leaf table and face table:

```text
leaf:
  leaf_id, parent_id, level, center_x/y, dx/dy, area, Q_E, C,
  metric/readback summaries, support classifier.

face:
  face_id, left/right leaf ids or boundary, normal axis, face length,
  center distance, boundary type, F_ij.
```

The gate before Step 7 is:

```text
active leaves update Q_E through face fluxes;
coarse-fine faces conserve flux;
global Q_E conservation passes refined smoke tests;
refined child leaves can gain or lose flux authority after refinement;
Omega_h topology is serialized.
```

Step 6A implemented that active-leaf skeleton:

```text
simulations/active/simulation-voxel-v2.py
tests/test_simulation_voxel_v2.py
outputs/p31/simulation-voxel-v2-step6a-active-leaf-smoke-v1/
```

`simulation-voxel-v2.py` introduces:

```text
active leaf table:
  leaf_id, parent_id, level, x/y bounds, dx/dy, Q_E, C, gradient, metric
  mobility, metric-volume diagnostic.

face table:
  one F_ij per internal face, including coarse-fine faces.

transport:
  F_ij applied antisymmetrically to the two adjacent active leaves.

refinement:
  parent leaf is removed and replaced by four active children.
```

Smoke result:

```text
q_e_rel_error: 0.0
leaf_count: 1384
internal_face_count: 2744
refinement_event_count: 120
refined_child_flux_authority_total: 2.508108636731295
omega_h_component_count: 1
```

Focused tests:

```text
tests/test_simulation_voxel_v1.py
tests/test_simulation_voxel_v2.py
12 passed
```

Step 6A then ran a readiness classifier:

```text
experiments/scripts/p31_run_step6a_voxel_v2_step7_readiness.py
outputs/p31/step6a-voxel-v2-step7-readiness-v1/
```

Verdict/class:

```text
step7_preliminary_matched_comparison_unblocked_for_cpu_reference_v2
ready_for_step7: true
```

This unblocks Step 7 only as a CPU/reference matched substrate comparison. It
does not prove adaptive abundance or carrier success. Step 7 can now ask
whether matched P30 Step 60E-style initial conditions classify as:

```text
adaptive_refined_active_carrier
```

or only:

```text
adaptive_peak_with_passive_ghost
```

Step 7 ran that first matched CPU/reference comparison:

```text
experiments/scripts/p31_run_step7_matched_blob_substrate_comparison.py
outputs/p31/step7-matched-blob-substrate-comparison-v1/
```

Source families:

```text
controlled_single_gaussian_bg045_ratio010
controlled_multi_gaussian_bg045_ratio010
legacy_blob_config_deterministic_seed2701
```

Each source was run as a pair:

```text
reference:
  simulation-voxel-v2.py with refinement_mode=off

adaptive:
  simulation-voxel-v2.py with refinement_mode=quadtree
```

Step 7 result:

```text
step7_all_sources_adaptive_refined_active_carrier_candidates_cpu_reference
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
  top_area_q_fraction_delta: ~0

controlled multi:
  refined_child_flux_fraction: 0.263121
  nonpeak_flux_fraction: 0.997651
  top_area_q_fraction_delta: ~0

legacy blob:
  refined_child_flux_fraction: 0.518858
  nonpeak_flux_fraction: 0.977944
  top_area_q_fraction_delta: -0.004371
```

Interpretation:

```text
Under the v2 active-leaf quadtree substrate, refinement is not only a passive
record. Refined children participate in transport and carry material face-flux
authority across all three matched source families.
```

This is the first positive P31 substrate signal. It supports the hypothesis
that fixed-grid concentration can be reinterpreted as local support-capacity
growth in a voxel/cell substrate.

It is still only a candidate result:

```text
not claimed:
  abundance;
  recurrent basin multiplication;
  CUDA readiness;
  long response-window persistence;
  passive-ghost rejection under dedicated controls.
```

Step 7A then tested the immediate response window and passive-ghost control:

```text
experiments/scripts/p31_run_step7a_response_window_ghost_control_classifier.py
outputs/p31/step7a-response-window-ghost-control-classifier-v1/
```

Step 7A result:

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

Interpretation:

```text
The Step 7 adaptive refined-carrier candidate persists across the short
post-refinement response window in all three source families. The matched
reference rows have no refined-child flux authority, and the top-area mass
delta does not explain the adaptive signal. Under this CPU/reference
classifier, the passive-ghost reading is rejected for the current candidates.
```

This strengthens the first P31 substrate signal, but it remains bounded:

```text
not claimed:
  abundance;
  recurrent basin multiplication;
  CUDA readiness;
  long response-window persistence beyond the current short window.
```

Step 8 then deepened the carrier classification:

```text
experiments/scripts/p31_run_step8_active_carrier_diagnostics.py
outputs/p31/step8-active-carrier-diagnostics-v1/
```

Step 8 result:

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

Interpretation:

```text
The Step 7/7A candidates pass a stricter active-carrier diagnostic as
metric-only CPU/reference candidates. Refined children carry distributed flux
authority, non-peak physical area keeps most Q/J authority, and low-C metric
support is not only passive ghost under the declared threshold.
```

The result is bounded by the current voxel-v2 implementation:

```text
not claimed:
  full readback-supported carrier;
  abundance;
  recurrent basin multiplication;
  CUDA readiness;
  direct v22/v23 evidence.
```

Step 8A therefore changes the next implementation rung before Step 9. It does
not run splits. It implements and validates `simulation-voxel-v3.py`, whose
purpose is to make the voxel substrate carry the RC loop surfaces that v22 uses
for meaningful event/split reasoning:

```text
Q_E / C
-> adaptive gradient + Hessian / curvature diagnostics
-> lagged face-flux readback vector
-> rb_term tensor
-> K_raw operator tensor
-> regularized inverse metric
-> face flux F_ij
-> conservative Q_E update
-> spark_score and split_pressure diagnostics
```

Step 8A artifacts:

```text
simulations/active/simulation-voxel-v3.py
experiments/scripts/p31_run_step8a_voxel_v3_rc_loop_smoke.py
outputs/p31/step8a-voxel-v3-rc-loop-smoke-v1/
```

Step 8A result:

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

Interpretation:

```text
Step 8A removes the Step 8 readback boundary for the voxel line itself:
simulation-voxel-v3 now has a readback tensor term and operator/metric loop.
It does not prove that the v3 readback is equivalent to v22/v23 readback, and
it does not execute splits. It only establishes that Step 9 can ask about
split-pressure topology on a substrate that has Hessian/readback/operator
surfaces instead of metric-only transport.
```

Step 9 then added conservative split execution to `simulation-voxel-v3.py` and
ran paired no-split/split rows over the same three source families:

```text
experiments/scripts/p31_run_step9_split_without_manual_redistribution.py
outputs/p31/step9-split-without-manual-redistribution-v1/
```

Step 9 execution semantics:

```text
detect:
  high split_pressure on the v3 Hessian/readback/operator substrate.

execute:
  select a connected parent support;
  partition existing leaves into daughter ownership sets;
  preserve Q_E in place;
  convert cross-daughter faces into split_barrier faces with zero flux.

not used:
  authored pair shaping;
  copying Q_E into two target objects;
  moving mass between daughters after split.
```

Step 9 result:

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

Interpretation:

```text
Step 9 proves that the voxel-v3 substrate can execute a conservative split:
Q_E remains conserved, daughter ownership is formed from existing leaves, and
cross-daughter faces become zero-flux barriers.

The smooth controlled rows produce active daughter ownership and barriers but
remain one connected active support. The legacy blob row reaches the stronger
topology-separated candidate: active support components increase from one to
two under split execution.
```

The result remains bounded:

```text
not claimed:
  reproduction;
  recurrent multiplication;
  abundance;
  CUDA readiness;
  v22/v23 equivalence.
```

Before answering whether fixed `dx` is the wrong RC substrate, Step 9A adds a
parity-readiness boundary. Step 9 proved conservative voxel split execution, but
v3 still used an adaptive diffusion transport law. That would make a fixed-dx
comparison ambiguous: we would be comparing v22 RC PDE dynamics against a
different voxel PDE. Step 9A therefore creates `simulation-voxel-v4.py` as the
next voxel lineage version:

```text
simulations/active/simulation-voxel-v4.py
experiments/scripts/p31_run_step9a_voxel_v4_parity_readiness.py
outputs/p31/step9a-voxel-v4-v22-core-parity-readiness-v1/
```

Step 9A adds:

```text
transport_mode = v22_core:
  phi -> grad(phi) -> C-weighted guarded J -> RK2 update -> projection.

metric update:
  K_raw = lam*C*g + xi*grad_outer + zeta*J_outer;
  regularized inverse;
  metric_blend update.

boundary parity:
  boundary_mode = periodic or closed.

mass diagnostics:
  Q_E mass and metric mass are both reported.

depth telemetry:
  leaf_count_by_level;
  area_by_level;
  q_e_by_level;
  metric_mass_by_level;
  flux_by_level.
```

Step 9A result:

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

The large `q_e_rel_error` is not a failure of the Step 9A gate. It is the reason
the gate was needed: in v22-core parity mode the projected invariant is metric
mass, while `Q_E` remains an explicit voxel substrate mass diagnostic. Step 9A
therefore does not claim conservation equivalence. It makes the two mass
measures visible before any fixed-dx conclusion is attempted.

The next step should now be:

```text
Step 10 - Claim Review

purpose:
  decide whether adaptive spatial capacity is now a material axis worth testing
  against fixed-dx v22/v23, while separating implementation success,
  parity-readiness, and RC-theory proof.
```

Step 10 should include the mass-semantics audit exposed by Step 9A:

```text
question:
  Is v22 metric-mass projection an implementation error, or is it a coherent
  consequence of expressing RC PDE dynamics on a fixed-dx mesh that cannot
  change local support capacity?

practical reading:
  v22 conserves the metric-weighted invariant;
  voxel v4 can also expose substrate mass Q_E by adaptive cell support;
  disagreement between the two is not automatically a bug, but it is a claim
  boundary.

Step 10 therefore must ask:
  did the run preserve only metric mass;
  did it preserve active distributed substrate mass;
  did apparent improvement come from metric-volume change;
  or did adaptive spatial capacity create a genuinely different carrier
  relation?

Operationally:
  Did adaptive voxels preserve the v22 metric invariant?
  Did adaptive voxels retain substrate mass as distributed cell content?
  Did apparent concentration improve because geometry/metric volume changed,
  or because actual voxel-cell support stayed active?
```

Step 10 result:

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

The direct answers are:

```text
Did adaptive voxels preserve the v22 metric invariant?
  yes. Step 9A rows preserved metric mass with max relative error 0.

Did adaptive voxels retain substrate mass as distributed cell content?
  not in v22-core metric-projection mode. Q_E relative error stayed large,
  even though remaining level-1 cells carried Q_E and flux. Earlier Q_E-
  conserving v2/v3 modes did retain distributed substrate content.

Did apparent concentration improve because geometry/metric volume changed,
or because actual voxel-cell support stayed active?
  mixed. Q_E-conserving voxel runs support active distributed support, while
  v22-core parity rows show metric-volume dominance. Apparent improvement under
  v22-core remains non-promoting until Q_E retention is demonstrated.

Is v22 metric-mass projection an implementation error?
  not obviously. v22 explicitly projects the metric-weighted invariant. Step 10
  classifies this as a coherent fixed-mesh implementation semantics boundary,
  not proof that the semantics are sufficient for RC abundance.
```

Step 10 therefore does not answer "fixed dx is bad" or "voxels solve RC
abundance." It answers that adaptive spatial capacity is a material axis worth
testing, and that the first fixed-dx comparison must keep metric mass and
substrate mass as separate observables.

Step 11 - Bounded Fixed-dx Substrate Comparison

Step 11 uses the Step 10 contract as a gate:

```text
not:
  do voxels work?

but:
  under the closest available v22-core parity semantics, does fixed dx suppress
  active carrier structure relative to adaptive local support capacity, or are
  the differences explained by metric projection, mass semantics, or resolution
  budget?
```

The first executable slice is deliberately bounded:

```text
sources:
  controlled_single_gaussian_bg045_ratio010
  controlled_multi_gaussian_bg045_ratio010
  legacy_blob_config_deterministic_seed2701

transport:
  v22_core

boundary:
  periodic

projection lanes:
  metric_mass
  Q_E

branches:
  fixed_coarse
  adaptive_on
  fixed_fine_budget

promotion guard:
  leaf count is not evidence;
  active authority is evaluated by physical-area C/J flux distribution;
  metric mass and Q_E are separate observables;
  adaptive must beat fixed coarse and fixed fine before fixed-dx language is
  allowed.
```

Step 11 result:

```text
artifact:
  outputs/p31/step11-bounded-dx-substrate-comparison-v1/

classification:
  step11_invalid_mass_or_parity_failure

class_counts:
  adaptive_refinement_active_but_no_fixed_dx_limiter_signal: 3
  invalid_mass_or_parity_failure: 3

claim_ceiling:
  P31 CPU/reference diagnostic only
```

This classification means the bounded comparison ran, but promotion is blocked.
It does not mean the runner failed.

The metric-mass lane preserved the v22-style invariant and showed real adaptive
transport:

```text
metric_mass lane:
  mass_ok: true
  refined_transport_ok: true
  refined_child_flux_fraction: material in all three sources
  coarse_fine_flux_fraction: nonzero in all three sources
```

However, adaptive support did not improve the active carrier metrics over fixed
coarse or fixed-fine controls. In all three metric-mass rows, the fixed-fine
budget control matched or beat adaptive support. Adaptive refinement increased
local transport magnitude, but concentrated active authority into refined
regions rather than producing a broader physical-area carrier relation.

The Q_E lane did not provide a retained-substrate-mass promotion path:

```text
Q_E lane:
  controlled single adaptive Q_E rel error: approximately 0.018
  controlled multi adaptive Q_E rel error: approximately 0.025
  legacy blob Q_E rel errors: large across fixed and adaptive branches
```

This should be read more strongly than a failed comparison metric. For the
voxel-substrate paper contract, Q_E is the primitive conserved support mass.
Therefore the Step 11 Q_E lane is not a valid fixed-dx comparison instrument
yet. It is an implementation-contract failure in the current v4 v22-core Q_E
lane.

The cause is that `projection_mode="q_e"` in v4 does not currently project or
otherwise enforce Q_E conservation. It returns the leaves unchanged, while the
v22-core RK2 update clips negative mass with `max(..., 0.0)`. That clipping can
destroy Q_E. This is acceptable as a diagnostic exposure of the boundary, but
not as a substrate-comparison result.

Therefore Step 11 does not support:

```text
fixed_dx_material_limiter_candidate
adaptive_support_capacity_signal_with_QE_retention
adaptive_support_capacity_signal_candidate
```

The useful result is narrower:

```text
v4 adaptive refinement can create active refined transport under v22-core
parity, but the current Q_E-conservative lane is invalid for voxel-substrate
claims.

The active refined transport is not enough; it must improve physical-area
carrier authority while retaining a declared mass semantics. Step 11 cannot
answer that until the Q_E lane is genuinely conservative.
```

The next step should not add more geometry immediately. It should first
reclassify the Step 11 boundary as an implementation-contract question:

```text
Question:
  Is the limiting factor projection semantics, fixed-fine resolution
  equivalence, refinement trigger placement, Q_E clipping/nonconservation, or
  the fact that adaptive refinement currently concentrates authority rather
  than distributing it?
```

Step 12 - Step 11 Boundary Reclassification

Step 12 should record the corrected interpretation:

```text
Step 11 did not falsify the adaptive voxel hypothesis.

Step 11 falsified the current v4 Q_E-conservative v22_core lane as a valid
substrate-comparison instrument.
```

Step 12 result:

```text
artifact:
  outputs/p31/step12-boundary-reclassification-v1/

classification:
  step12_boundary_reclassification_qe_integrator_contract_failure
```

Primary blocker:

```text
q_e_clipping_nonconservation_blocks_voxel_substrate_claim
```

Secondary observations:

```text
fixed_fine_equivalence_not_beaten
authority_concentration_from_refinement
projection_semantics_split_between_metric_mass_and_q_e
```

The priority is the Q_E blocker. Until that is fixed, the fixed-fine and
authority-concentration readings are useful diagnostics, but they are not
promotion-bearing evidence about fixed dx.

Step 12A - simulation-voxel-v5 Q_E-Conservative Transport

Step 12A should create `simulation-voxel-v5.py` from v4 rather than silently
mutating v4. v4 has already generated Step 9A/10/11 artifacts and should remain
as the evidence line that exposed the mass-semantics failure.

Step 12A implementation:

```text
simulator:
  simulations/active/simulation-voxel-v5.py

key change:
  mass_closure = qe_conservative | metric_mass_projection | none_diagnostic

qe_conservative:
  applies positivity-preserving conservative face-flux limiting before update.
```

The v5 change should make Q_E conservation a transport closure, not a cosmetic
projection label:

```text
old ambiguous language:
  projection_mode = q_e

preferred v5 semantics:
  mass_closure = metric_mass_projection | qe_conservative | none_diagnostic

or:
  transport_closure = qe_conservative
  projection_mode = metric_mass | off
```

The core mechanism should be a positivity-preserving conservative face-flux
limiter:

```text
For each leaf i:
  outgoing_i = dt * sum(outgoing positive face transfers)

  if outgoing_i > Q_i:
    scale all outgoing transfers from i by Q_i / outgoing_i

Then apply the face update antisymmetrically.
```

This preserves the face-flux ontology: conservation is enforced at the
transport surface, before update, rather than repaired after mass has already
been destroyed by clipping.

Step 12B - Q_E Conservation Contract Tests

Before any new Step 11 comparison, v5 should pass focused tests:

```text
closed boundary, random positive Q:
  Q_E conserved under one v22_core update.

periodic boundary:
  Q_E conserved across seam faces.

coarse-fine interface:
  antisymmetric face updates conserve Q_E.

overshoot case:
  positivity limiter prevents negative leaves without changing total Q_E.

qe_conservative closure:
  total Q_E before == total Q_E after within tolerance.
```

The tests should also assert that conservation is not achieved by silent
post-hoc mass injection or deletion.

Step 12B/C result:

```text
artifact:
  outputs/p31/step12b-qe-conservation-contract-v1/

classification:
  step12b_qe_conservation_passes_but_instability_boundary_present

class_counts:
  q_e_conserved_without_limiter_activity: 2
  q_e_conserved_with_bounded_limiter_activity: 1
  q_e_conserved_but_flux_limited_instability_boundary: 1
```

The important distinction:

```text
v5 now has a valid Q_E-conservative instrument.

But Q_E conservation alone is not a promotion condition. A row can conserve Q_E
while still being dominated by the limiter. Such rows are stability-boundary
evidence, not fixed-dx substrate evidence.
```

Step 12C - Flux-Limiter Telemetry and Stability Boundary

The corrected Q_E lane must report whether it is operating cleanly or only
surviving because the limiter is doing heavy work:

```text
max_outflow_fraction
limited_leaf_count
limited_face_count
total_flux_before_limiting
total_flux_after_limiting
flux_limited_fraction
dt_cfl_suggested
```

If Q_E is conserved only with broad severe limiting, classify the row as:

```text
q_e_conserved_but_flux_limited_instability_boundary
```

not as a fixed-dx result.

Step 12D - Rerun Bounded Step 11 with v5

Only after 12A-12C pass should the bounded Step 11 comparison be rerun:

```text
lanes:
  metric_mass_projection
  qe_conservative
  none_diagnostic, if stable for a short window

controls:
  fixed_coarse
  adaptive_on
  fixed_fine_budget

promotion rule:
  no fixed-dx substrate claim unless the Q_E-conservative lane is valid and
  adaptive support improves physical-area active carrier authority over fixed
  coarse and fixed fine controls.
```

Core P31 rule:

```text
No fixed-dx substrate claim until the Q_E lane is genuinely conservative.
```

Step 12D result:

```text
artifact:
  outputs/p31/step12d-bounded-dx-substrate-comparison-v5-v1/

classification:
  step12d_qe_conserved_but_flux_limited_instability_boundary_non_promoting

class_counts:
  adaptive_refinement_active_but_no_fixed_dx_limiter_signal: 3
  q_e_conserved_but_flux_limited_instability_boundary: 3
```

This changes the Step 11 boundary:

```text
before v5:
  Q_E lane invalid because Q_E was not conserved.

after v5:
  Q_E lane conserves Q_E, but adaptive/refined rows are limiter-heavy and still
  do not improve physical-area carrier authority over fixed controls.
```

The metric-mass lane remains consistent with Step 11:

```text
metric_mass_projection:
  metric invariant preserved;
  refined leaves carry active transport;
  adaptive does not beat fixed coarse or fixed-fine controls.
```

The Q_E-conservative lane now provides the missing conservation check:

```text
qe_conservative:
  Q_E rel error: 0 in the Step 12D adaptive rows;
  refined leaves carry transport;
  limiter activity is severe in all three adaptive Q_E rows;
  adaptive does not beat fixed controls by physical-area carrier authority.
```

Therefore the current P31 boundary is not "voxels failed" and not "fixed dx is
not limiting." It is:

```text
The corrected Q_E-conservative voxel solver exposes a CFL/flux-limiter regime
boundary. Under the current v22-core parameters, adaptive refinement creates
large local flux pressure that must be suppressed to preserve Q_E. That is a
clamping-like transport regime and cannot promote a substrate claim.
```

Step 12E - CFL/Flux-Limiter Regime Refinement

Historical clamp lesson:

```text
artifact:
  outputs/p31/step12e-historical-clamp-lesson-v1/

classification:
  historical_clamp_lesson_maps_voxel_limiter_to_saturation_validity_boundary
```

The Step 12D limiter problem is not new. It is the voxel version of the old
fixed-grid clamp/saturation problem.

The older lineage gives a clear solution pattern:

```text
early PDE:
  enforce strict time-step bounds, nonnegative projection, and bounded growth
  terms before interpreting dynamics.

P14/P16/P17/P18:
  make clamp/saturation/CFL activity visible as telemetry;
  treat high saturation as a validity boundary, not as success.

P19/v22:
  replace hard absolute component clips with scale-free/radial guards and
  severity telemetry;
  keep emergency caps only for numerical containment;
  require operator guard stability before claim promotion.
```

So the P31 rule is:

```text
Do not cultivate the limiter.
Cultivate a regime where the limiter becomes mostly unnecessary.
```

In practice, high `flux_limited_fraction` or `max_outflow_fraction >> 1` means
the Q_E-conservative lane is diagnostic only. It conserves mass, but it does so
by suppressing the transport that should have expressed the substrate effect.

The next refinement should not add new geometry. It should find a clean
transport regime where Q_E conservation holds with minimal limiter intervention:

```text
question:
  Can the v5 Q_E-conservative lane operate in a non-limiter-dominated regime
  while retaining active refined transport?

variables:
  dt
  core_mobility
  v_guard_ref_multiplier
  j_guard_radius_max
  refinement threshold / cadence

success condition:
  Q_E rel error near 0;
  refined leaves carry transport;
  flux_limited_fraction below the declared saturation-invalid bound;
  max_outflow_fraction near or below 1;
  active carrier metrics can then be compared against fixed controls.
```

Proposed Step 12E validity classes:

```text
flux_limiter_saturation_invalid:
  limiter activity exceeds threshold; row is diagnostic only.

flux_limiter_warning:
  limiter is present but bounded; analysis may continue, no promotion.

non_limiter_dominated_qe_transport:
  Q_E-conservative transport is active and limiter intervention is small enough
  that substrate comparisons are interpretable.
```

Step 12E result:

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

The important result is not that many parameter rows can be made clean. The
important result is that the historical clamp remedy applies directly:

```text
baseline Step 12D:
  Q_E conserved, but limiter dominated.

dt_half:
  Q_E conserved;
  flux_limited_fraction = 0 on both controlled source shapes;
  max_outflow_fraction remains below the declared 1.25 bound;
  refined children keep strong flux authority.
```

For the controlled single source:

```text
dt_half:
  global_flux_limited_fraction_max: 0
  global_max_outflow_fraction_max: 0.671131
  refined_child_flux_authority_fraction: 0.976767
```

For the controlled multi source:

```text
dt_half:
  global_flux_limited_fraction_max: 0
  global_max_outflow_fraction_max: 0.935746
  refined_child_flux_authority_fraction: 0.961018
```

So the Step 12D failure was not a rejection of voxel RC. It was a CFL/transport
envelope failure. A smaller timestep moves the same Q_E-conservative v22-core
voxel loop out of the limiter-dominated regime without suppressing active
refined transport.

Only after this stability refinement should the fixed-dx material-limiter
question be reopened.

Step 12F should therefore rerun the bounded fixed/adaptive/fine comparison
under the clean `dt_half` envelope before adding geometry.

Step 12F result:

```text
artifact:
  outputs/p31/step12f-clean-envelope-fixed-adaptive-fine-comparison-v1/

classification:
  step12f_clean_envelope_active_refinement_without_fixed_dx_signal

class_counts:
  clean_envelope_active_refinement_without_fixed_dx_signal: 2
```

Both controlled sources satisfied the clean-envelope validity condition:

```text
all_branches_clean: true
Q_E rel error: 0
flux_limited_fraction_global_max: 0 on all fixed/adaptive/fine branches
refined_transport_ok: true on adaptive branches
```

But adaptive support did not improve the active carrier score over fixed coarse
or fixed-fine controls:

```text
single source:
  adaptive_vs_coarse_score_delta: -0.344370
  adaptive_vs_fine_score_delta: -0.338491

multi source:
  adaptive_vs_coarse_score_delta: -0.254026
  adaptive_vs_fine_score_delta: -0.258304
```

The adaptive rows were not inactive. They carried much larger face flux:

```text
single source face_flux_l1:
  fixed_coarse: 0.259706
  adaptive_on: 399.413419
  fixed_fine_budget: 0.315685

multi source face_flux_l1:
  fixed_coarse: 0.511140
  adaptive_on: 1147.792999
  fixed_fine_budget: 0.611354
```

So Step 12F rules out the narrow claim:

```text
clean-envelope adaptive voxels beat fixed dx on distributed active carrier
authority in this bounded slice.
```

But it opens a different object:

```text
clean adaptive refinement produces localized flux amplification with strong
refined-child authority.
```

This is not yet the abundance pattern P31 wants. It is a cleaner description of
what the adaptive substrate is actually doing under RC-compatible transport.
The next step should classify whether this localized flux amplification is a
useful RC object, a concentration failure, or a required precursor for event
locality/split support.

Step 12G result:

```text
artifact:
  outputs/p31/step12g-localized-flux-amplification-classifier-v1/

classification:
  step12g_paired_clean_refined_flux_localization_event_pressure_precursor

class_counts:
  clean_refined_flux_localization_event_pressure_precursor: 2
```

The adaptive clean-envelope rows lost distributed carrier authority, but they
strongly amplified local event pressure:

```text
single source:
  adaptive_vs_coarse_face_flux_ratio: 1537.94
  adaptive_vs_fine_face_flux_ratio: 1265.23
  split_max_vs_coarse: 24.36
  split_max_vs_fine: 23.53
  refined-child split-pressure fraction: 0.942929

multi source:
  adaptive_vs_coarse_face_flux_ratio: 2245.55
  adaptive_vs_fine_face_flux_ratio: 1877.46
  split_max_vs_coarse: 83.16
  split_max_vs_fine: 84.66
  refined-child split-pressure fraction: 0.985126
```

This reclassifies the voxel benefit:

```text
not:
  distributed carrier-authority improvement over fixed dx

but:
  clean localized flux amplification aligned with spark/split pressure in
  refined children
```

That matters because it moves P31 away from asking whether adaptive voxels make
the whole carrier more distributed. The current evidence says the adaptive
substrate makes event locality sharper. The next meaningful question is whether
this clean event-locality object can support split execution/consequence better
than fixed controls.

Step 12H result:

```text
artifact:
  outputs/p31/step12h-clean-envelope-split-support-check-v1/

classification:
  step12h_mixed_clean_adaptive_split_support_advantage

class_counts:
  clean_adaptive_split_locality_advantage: 1
  clean_event_locality_without_split_advantage: 1
```

This is a mixed, non-promoting result. Fixed controls also execute splits, so
there is no clean split-execution advantage. But adaptive rows split through
refined children and carry much stronger local split pressure:

```text
single source:
  fixed controls split: yes
  adaptive split: yes
  adaptive split-parent refined-leaf fraction: 1.0
  adaptive split-pressure ratio vs fixed max: 8.85
  classification: clean_event_locality_without_split_advantage

multi source:
  fixed controls split: yes
  adaptive split: yes
  adaptive split-parent refined-leaf fraction: 1.0
  adaptive split-pressure ratio vs fixed max: 87.24
  classification: clean_adaptive_split_locality_advantage
```

The boundary is now precise:

```text
split execution policy:
  too broad to support adaptive-specific execution claims.

adaptive voxel substrate:
  creates much stronger local split pressure and refined-child split support.

post-split consequence:
  not yet audited.
```

The next step should not claim reproduction or basin formation. It should
separate broad policy-gated split execution from adaptive-specific split
locality and post-split consequence.

Step 12I result:

```text
artifact:
  outputs/p31/step12i-mixed-split-support-boundary-classifier-v1/

classification:
  broad_split_policy_with_adaptive_locality_advantage_non_promoting
```

Step 12I freezes the current boundary:

```text
split execution:
  broad; fixed and adaptive branches both execute.

adaptive locality:
  present; adaptive split parents are refined leaves and split pressure is
  stronger than fixed controls.

post-split consequence:
  not yet audited.
```

Therefore the next step is not split-policy tuning yet. First classify what the
current broad policy actually changes after execution:

```text
Step 12J:
  Post-Split Consequence Audit
```

Step 12J result:

```text
artifact:
  outputs/p31/step12j-post-split-consequence-audit-v1/

classification:
  step12j_paired_adaptive_refined_child_split_consequence_candidate_freeze_coupled

class_counts:
  adaptive_refined_child_split_consequence_candidate_freeze_coupled: 2
```

Adaptive split execution does produce a post-split consequence relative to
adaptive no-split controls:

```text
single source:
  adaptive face_flux_l1 relative delta: -0.675186
  fixed coarse relative delta: +0.016176
  fixed fine relative delta: +0.050547
  adaptive split-barrier face delta: +4
  adaptive leaf-count delta: -120

multi source:
  adaptive face_flux_l1 relative delta: -0.210434
  fixed coarse relative delta: +0.016491
  fixed fine relative delta: +0.017401
  adaptive split-barrier face delta: +3
  adaptive leaf-count delta: -120
```

So the current chain is:

```text
clean Q_E transport
-> localized flux amplification
-> refined-child event pressure
-> broad split execution
-> adaptive post-split flux rechanneling
```

But Step 12J is still non-promoting because the consequence is coupled to:

```text
split_freeze_refinement_after_execute = true
```

The next step must separate split-barrier consequence from refinement-freeze
consequence.

Step 12K result:

```text
artifact:
  outputs/p31/step12k-split-freeze-ablation-v1/

classification:
  step12k_adaptive_split_consequence_depends_on_refinement_freeze

class_counts:
  adaptive_split_consequence_depends_on_refinement_freeze: 2
```

When `split_freeze_refinement_after_execute=false`, the adaptive split barrier
still exists, but the large post-split face-flux consequence disappears:

```text
single source:
  no-freeze adaptive face_flux_l1 relative delta: +0.011029
  freeze-on adaptive face_flux_l1 relative delta: -0.675186
  no-freeze adaptive leaf-count delta: 0
  freeze-on adaptive leaf-count delta: -120

multi source:
  no-freeze adaptive face_flux_l1 relative delta: +0.009739
  freeze-on adaptive face_flux_l1 relative delta: -0.210434
  no-freeze adaptive leaf-count delta: 0
  freeze-on adaptive leaf-count delta: -120
```

This closes the Step 12 split branch for now:

```text
clean adaptive event locality:
  supported.

broad split execution:
  supported but not adaptive-specific.

barrier-only post-split consequence:
  not supported in this slice.

freeze-coupled post-split consequence:
  supported but policy-coupled, not native split evidence.
```

The important P31 lesson is that adaptive voxels can make local event/split
surfaces sharper, but a durable split consequence requires an endogenous
post-split coupling, not merely a policy freeze.

Scope correction:

```text
The Step 12E-K sources were blob-like controlled substrate probes.
They were not split-preparing geometries.
```

Those sources are appropriate for asking:

```text
How does a voxel substrate differ from fixed dx under comparable RC transport?
```

They are not appropriate for concluding:

```text
voxel RC can or cannot generate proper split/reproduction dynamics.
```

The fact that split/event tension appeared at all is useful, but it should be
read as a surprise diagnostic:

```text
adaptive support sharpened local event/split surfaces even from blob-like
sources.
```

For proper split dynamics, P31 should import a split-preparing geometry from
the P30 Step 49+ lineage rather than continue treating blobs as the split test.
The relevant P30 classes include:

```text
local C/polarity probe susceptibility;
bounded single-bipolar difference;
source-specific split-local two-center map;
no-probe precondition without post-split difference;
broad split policy with missing native post-split coupling.
```

So the next P31 branch should ask:

```text
When a geometry is designed to prepare split tension, does adaptive voxel
support change the split-locality / post-split consequence boundary relative
to fixed dx?
```

Step 13 result:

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
  rows: 24
```

Step 13 was a P30 Step 49+ class import, not an exact P30 field replay. It used
analytic split-preparing source families:

```text
p30_balanced_two_pole_neck
p30_wide_two_pole_thin_neck
p30_northcap30_like
p30_single_bipolar_scar_control
```

The important row is the northcap-like family:

```text
p30_northcap30_like:
  clean_all: true
  adaptive_split_success: true
  fixed controls split: true
  adaptive_locality: true
  adaptive_split_pressure_ratio_vs_fixed_max: 47.6019
  adaptive_split_parent_refined_leaf_fraction: 1.0
  adaptive_face_flux_l1_rel_delta_vs_no_split: -0.0073
```

Interpretation:

```text
split-preparing geometry can create adaptive-local split pressure;
barrier-only split execution still does not create a material post-split
consequence.
```

This confirms the Step 12 boundary under a better source family. The missing
object is not split pressure. It is native post-split coupling.

Step 13B result:

```text
artifact:
  outputs/p31/step13b-post-split-coupling-design-review-v1/

classification:
  post_split_coupling_missing_after_split_preparing_geometry
```

Step 13B closes the current split-source sweep and defines the next
implementation question:

```text
What should a split do to the voxel substrate, beyond making a barrier?
```

Candidate mechanisms for the next simulator version:

```text
daughter-local refinement cadence;
daughter-local readback/metric decoupling;
support-capacity redistribution without Q_E redistribution;
topological separation into daughter-local complexes.
```

The intended P31 implementation is broader:

```text
general voxel-based RC simulator:
  adaptive cells / voxels are the spatial substrate;
  cell size is local, not a global fixed dx;
  flux is face-based;
  C is conserved as cell mass;
  density, gradients, curvature, metric/readback, and events are computed over
  the adaptive cell complex;
  refinement/coarsening are substrate operations, not external proof probes.
```

Step 14 implemented `simulation-voxel-v6` to test the first native
post-split coupling object:

```text
split_coupling_mode = daughter_local_refinement_v1
```

The mechanism is deliberately limited:

```text
no Q_E is moved or copied;
split barriers remain topological face barriers;
split-owned leaves retain daughter ownership through refinement;
post-split refinement budget is allocated inside daughter-local contexts;
faces between different daughter owners remain split barriers.
```

This keeps the v5 conservation contract intact while asking a sharper
question:

```text
Does a split become more than a barrier event when the adaptive substrate keeps
daughter-local refinement contexts alive?
```

Step 14A-G result:

```text
artifacts:
  outputs/p31/step14-v6-split-coupling-panel-v1/
  outputs/p31/step14a-v6-clean-envelope-activation-audit-v1/
  outputs/p31/step14b-v6-cfl-lowered-split-coupling-audit-v1/
  outputs/p31/step14c-v6-clean-coupling-controls-v1/
  outputs/p31/step14d-owner-boundary-consequence-classifier-v1/
  outputs/p31/step14e-owner-boundary-gain-selection-v1/
  outputs/p31/step14f-coupling-duration-capacity-ladder-v1/
  outputs/p31/step14g-transport-readback-consequence-classifier-v1/

final classification:
  step14g_v6_event_pressure_only_no_material_transport_readback
```

The arc found a clean v6 envelope only after lowering the CFL pressure:

```text
dt = 0.00078125
refinement_max_level = 3
split_freeze_refinement_after_execute = false
mass_closure = qe_conservative
```

Inside that clean envelope, v6 daughter-local coupling does produce a real
topological consequence:

```text
daughter ownership persists through post-split refinement;
both daughter owners can keep receiving local refinement;
owner-boundary barrier faces can increase relative to barrier-only controls.
```

The strongest clean duration/capacity row reached:

```text
owner_retention_gain: +752 leaves
owner_barrier_gain: +24 faces
daughter_total_coupling_refinements: 240
```

However, the consequence does not become material transport/readback:

```text
face_flux_l1 deltas remain submaterial;
readback, curvature, and operator diagnostics remain submaterial;
material-size deltas appear only in split_pressure_max.
```

Therefore the v6 split ladder is:

```text
barrier event:
  achieved in v5/v6

clean daughter-local topology:
  achieved in v6

event-pressure diagnostic consequence:
  achieved in v6 when owner-boundary barriers increase

material transport/readback consequence:
  not achieved in v6
```

Interpretation:

```text
v6 naturalizes daughter-local topology, not post-split transport/readback
consequence.

The missing mechanism is not more split pressure and not more owner labels.
It is coupling from daughter-local topology into transport/readback state.
```

Step 15 - qualitative fixed-dx comparison:

```text
artifact:
  outputs/p31/step15-qualitative-v22-fixed-dx-comparison-v1/

classification:
  step15_fixed_dx_impact_narrow_topology_capacity_bottleneck_transport_unproven
```

Step 15 did not run new v22/v23 CUDA examples. It asked what the existing P31
evidence can support when compared qualitatively to the v22/v23 fixed-grid
line.

The supported claim is narrow:

```text
fixed dx is a credible bottleneck for adaptive topology/support capacity,
especially around split ownership and daughter-local refinement.
```

The unsupported broader claim is:

```text
fixed dx alone explains the lack of durable distributed carrier authority,
material transport consequence, or readback-supported post-split geometry.
```

This boundary matters. Step 12F already showed that clean adaptive voxels did
not beat fixed coarse/fine controls on distributed active carrier authority.
Step 12G and Step 13 then reclassified the voxel advantage as localized
flux/event-pressure and split-locality capacity. Step 14G showed that v6 can
naturalize daughter-local topology, but not yet transport/readback consequence.

So the current fixed-dx outlook is:

```text
fixed dx is now a supported substrate-capacity suspect,
not a proven universal cause of RC collapse.
```

In practice, this means v6 gives the RC substrate one degree of freedom that
v22/v23 do not have: local support capacity can change. On the fixed mesh,
concentration can only become higher authority in existing pixels, with a
body/ghost footprint left behind. In the voxel line, concentration can also
allocate more local cells. That difference is most relevant to split and
identity questions, because daughter-local topology can become a substrate
object without copying or moving `Q_E`.

But topology alone is not enough. The daughter-local cell complex has not yet
become a material face-flux/readback/curvature/operator object. The next
implementation question is therefore:

```text
how does local adaptive topology couple into transport/readback state?
```

Quantitative v22-v6 comparison remains future work. It requires a matched
bridge with the same source fields, declared time/dt semantics, comparable mass
accounting, comparable boundary conditions, and explicit handling of v22
metric-mass projection versus voxel `Q_E` conservation.

Step 16 - topology-coupled constitutive transport:

Step 15 left the central implementation gap as:

```text
local adaptive topology exists,
but it has not yet become part of the RC transport/readback loop.
```

Step 16 defines that gap as a constitutive bridge problem. The missing object
is not another split trigger and not another geometry search. It is a way for
the adaptive topology produced by split/refinement to feed back into allowed RC
surfaces:

```text
face transport
readback
K_raw / metric operator
curvature / event pressure
```

without violating the voxel contract:

```text
no Q_E copy;
no manual daughter mass injection;
no semantic source term from owner id;
face updates remain conservative and antisymmetric;
topology changes coefficients/history/tensors, not coherence content.
```

The proposed Step 16 ladder is:

```text
Step 16A:
  separate face topology state from transport boundary type.
  record base face flux, actual face flux, permeability, and topology tension.

Step 16B:
  add conservative face-local topology permeability.
  topology may reduce or modulate flux across split/owner faces, but the same
  antisymmetric face update conserves Q_E.

Step 16C:
  add topology-tension readback.
  suppressed or mediated crossing pressure can enter rb_vector/rb_term as
  history, not as mass.

Step 16D:
  add topology tensor into K/g.
  owner-boundary/tension normals can become an anisotropic operator
  contribution.
```

This turns the short v6/v7 distinction into an implementation contract:

```text
v6:
  topology can exist.

v7:
  topology can act.
```

Step 16A/B implementation:

```text
simulator:
  simulations/active/simulation-voxel-v7.py

tests:
  tests/test_simulation_voxel_v7.py

artifact:
  outputs/p31/step16a-v7-topology-permeability-bridge-smoke-v1/

classification:
  step16a_v7_topology_permeability_bridge_smoke_pass
```

The v7 implementation is default-off. With
`topology_coupling_mode = off`, v7 preserves the v6 hard split-barrier
behavior. With `topology_coupling_mode = permeability_v1`, split/owner faces
are recorded as topology faces while remaining conservative transport faces.
The implementation stores:

```text
topology_state
topology_permeability
base_face_flux
actual face_flux
topology_tension = base_face_flux - actual face_flux
```

The Step 16A/B smoke used the same split fixture with topology disabled and
with permeability values 0.25 and 0.50. The key clean result was:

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

Interpretation:

```text
v7 topology can act as a conservative face-local permeability surface.

This supports the first topology-to-transport bridge only.
It does not yet show topology readback or metric/operator coupling.
```

The next Step 16 object is therefore not more permeability tuning. It is the
Step 16C question:

```text
can topology tension enter readback as history without becoming mass injection?
```

Step 16C implementation:

```text
artifact:
  outputs/p31/step16c-v7-topology-tension-readback-bridge-v1/

classification:
  step16c_v7_topology_tension_readback_bridge_gain_calibrated_pass
```

Step 16C added a default-off readback bridge:

```text
topology_readback_mode = tension_v1
```

The implementation does not move or create `Q_E`. It adds topology boundary
tension as an additional readback signal:

```text
readback signal =
  ordinary face flux signal
  + topology_readback_tension_weight * topology_tension signal
```

only on split/owner topology boundary faces. The purpose is to test whether
the tension produced by Step 16B can become history in `rb_vector/rb_term`.

Step 16C compared:

```text
topology_off
permeability_only
readback_tension_w1
readback_tension_w100
```

Result:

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
  rb_vector_norm_p95 delta vs permeability_only: 0
  rb_term_trace_p95 delta vs permeability_only: 0
  face_flux_l1 delta vs permeability_only: 0

readback_tension_w100:
  q_e_rel_error: 0
  topology_boundary_tension_l1: 0.05412751231849095
  topology_readback_tension_signal_l1: 5.412751231849096
  rb_vector_norm_p95 delta vs permeability_only: +20.53%
  rb_term_trace_p95 delta vs permeability_only: +18.92%
  face_flux_l1 delta vs permeability_only: +2.11%
```

Interpretation:

```text
Topology boundary tension can enter v7 readback memory without Q_E loss.

At unit gain, the effect is submaterial in this fixture.
With explicit high gain, it changes readback and later transport.

This supports a readback channel, not a native/self-calibrated coupling yet.
```

This is important because it separates two claims:

```text
implemented channel exists:
  yes, topology tension can be read back as history.

naturalized topology memory:
  not yet, because the observable effect currently requires explicit gain.
```

Step 16D implementation:

```text
artifact:
  outputs/p31/step16d-v7-topology-tensor-metric-bridge-v1/

classification:
  step16d_v7_topology_tensor_metric_bridge_gain_calibrated_pass
```

Step 16D added a default-off operator bridge:

```text
topology_metric_mode = tension_tensor_v1
```

The implementation aggregates split/owner boundary tension along face normals:

```text
topo_tensor_i =
  sum over topology boundary faces B_ij * n_ij outer n_ij
```

and injects it into `K_raw` only through an explicit coefficient:

```text
topology_metric_tensor_weight
```

The same control fixture compared:

```text
topology_off
permeability_only
readback_tension_w100
metric_tensor_w1
metric_tensor_w100
combined_readback_w100_metric_w100
```

Result:

```text
permeability_only:
  q_e_rel_error: 0
  topology_boundary_tension_l1: 0.009713200509383933
  topology_tensor_norm_max: 0
  operator_det_k_mean: 0.03224062093744721
  face_flux_l1: 15.891150364957678

metric_tensor_w1:
  q_e_rel_error: 0
  topology_boundary_tension_l1: 0.00911460730284156
  topology_tensor_norm_max: 0.06454403680398407
  operator_det_k_mean delta vs permeability_only: +0.106%
  face_flux_l1 delta vs permeability_only: -0.0039%

metric_tensor_w100:
  q_e_rel_error: 0
  topology_boundary_tension_l1: 0.014364953939509106
  topology_tensor_norm_max: 6.317311558751563
  operator_det_k_mean delta vs permeability_only: +33.91%
  face_flux_l1 delta vs permeability_only: +0.136%

combined_readback_w100_metric_w100:
  q_e_rel_error: 0
  topology_boundary_tension_l1: 0.17524489931552775
  topology_tensor_norm_max: 460.6907705299665
  operator_det_k_mean delta vs permeability_only: +3352.41%
  rb_vector_norm_p95 delta vs permeability_only: +29.62%
  split_pressure_max delta vs permeability_only: +734.92%
  face_flux_l1 delta vs permeability_only: -1.12%
```

Interpretation:

```text
Topology boundary tension can enter K_raw/g through an explicit tensor without
Q_E loss.

At unit gain, the tensor effect is submaterial in this fixture.
With explicit high gain, it creates a material operator change and a smaller
later transport change.

This supports an operator bridge, not native/self-calibrated topology geometry.
```

Step 16E validation:

```text
artifact:
  outputs/p31/step16e-v7-constitutive-bridge-validation-v1/

classification:
  step16e_v7_constitutive_bridge_validation_pass_gain_calibrated
```

Step 16E did not add a new mechanism. It validated that the Step 16B-D
mechanisms are really constitutive bridges and not artifacts of mass creation,
owner-id semantics, coarse-fine contamination, or hard-barrier bookkeeping.

The validation gates were:

```text
v7 topology_off equals v6 hard-barrier behavior;
Q_E conservation holds across all topology modes;
internal face flux remains conservative/antisymmetric;
per-face permeability math matches the declared coefficient;
topology-boundary telemetry excludes ordinary coarse-fine faces;
owner ids do not act as semantic source/boost shortcuts;
unit-gain readback/tensor modes remain submaterial;
high-gain readback/tensor modes are classified as calibrated/stress;
high-gain topology tensor effects localize to topology-adjacent leaves.
```

All gates passed. The v6/v7 off-mode equivalence was exact over the checked
summary, face, and leaf fields:

```text
max summary delta: 0
max face delta: 0
max shared leaf delta: 0
```

The per-face permeability gate also passed:

```text
v7_permeability_p25:
  evaluated topology-boundary faces: 2
  max actual error: 0
  max tension error: 0
  max permeability error: 0

v7_permeability_p50:
  evaluated topology-boundary faces: 2
  max actual error: 0
  max tension error: 0
  max permeability error: 0
```

The metric localization gate passed after one validation correction:

```text
topology tensor is derived state, not history.
It must not be inherited by refined children.
```

The v7 implementation was corrected so refined children do not inherit
`topo_tensor_*`; the tensor is recomputed from current topology faces. After
that correction, nonzero tensor leaves were restricted to topology-adjacent
leaves, and near-topology operator/K deltas dominated far-field deltas.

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

Step 16 therefore closes the first v7 bridge ladder at a validated but bounded
claim level:

```text
topology -> conservative transport:
  achieved as smoke-tested and Step-16E-validated v7 mechanism.

topology -> readback:
  achieved as gain-calibrated smoke-tested and Step-16E-validated v7 mechanism.

topology -> K/g:
  achieved as gain-calibrated smoke-tested and Step-16E-validated v7 mechanism.

native/self-calibrated topology coupling:
  still unsupported.

same-topology future trajectory participation:
  not tested by Step 16; taken up directly in Step 17 below.
```

Step 17 - same-topology response-window validation:

```text
artifact:
  outputs/p31/step17-v7-same-topology-response-window-v1/

classification:
  step17_v7_same_topology_response_window_participation_gain_calibrated_pass
```

Step 17 keeps the Step 16 claim ceiling intact, but moves one rung higher.
Instead of asking whether the topology bridges are implemented correctly, it
asks whether the exact same prepared topology can participate in a short future
trajectory when the bridges are enabled.

The method was deliberately conservative:

```text
prepare one split/refined v7 topology surface;
fork the same leaf complex into matched response windows;
disable further refinement and split execution during the response window;
compare hard-barrier, permeability, readback, metric, and combined forks;
classify only clean, same-leaf, same-topology future differences.
```

The prepared surface had:

```text
leaf_count: 394
split_event_count: 1
split_barrier_pair_count: 1
topology_boundary_face_count under permeability probe: 2
topology_adjacent_leaf_count: 4
```

All response-window rows remained clean:

```text
Q_E relative error: 0 for all rows
leaf ids: unchanged across all forks
refinement_event_count: unchanged at 46
split_event_count: unchanged at 1
```

The main evidence is that topology-enabled forks changed the future trajectory
relative to the hard-barrier control while the topology itself stayed fixed.
The clearest row-level absolute values were:

```text
hard_barrier_control:
  face_flux_l1: 419.0345964436764
  topology_boundary_tension_l1: 0
  rb_vector_norm_p95: 208.43802662740364
  operator_det_k_mean: 0.04799426841997134

permeability_p25:
  face_flux_l1: 416.0195144821593
  topology_boundary_tension_l1: 1.2415707817555666
  rb_vector_norm_p95: 208.46854214342048
  operator_det_k_mean: 0.04789456840796296

readback_w100_p25:
  topology_boundary_tension_l1: 1.2415707817555666
  topology_readback_tension_signal_l1: 124.15707817555666
  rb_vector_norm_p95: 211.1591233052354

metric_w100_p25:
  topology_boundary_tension_l1: 0.751540514435671
  topology_tensor_norm_max: 518.33817266271
  operator_det_k_mean: 0.6746762311839861

combined_w100_p25:
  topology_readback_tension_signal_l1: 75.1540514435671
  topology_tensor_norm_max: 518.33817266271
  rb_vector_norm_p95: 212.55432890584206
  operator_det_k_mean: 0.6746762311839861
```

The relative-delta table in the artifact should be read carefully: topology
tension and topology tensor are zero in the hard-barrier control, so relative
deltas for those fields are divided by epsilon and look artificially huge. The
absolute values above are the relevant scale.

The locality classifier passed as well. Against the hard-barrier control:

```text
permeability_p25:
  q_e_l1_total: 0.010122992554664822
  near_q_e_l1_mean: 0.000515778841503247
  far_q_e_l1_mean: 0.000020666351765773934
  near_q_e dominance: 24.957420997616104
  near_operator_det dominance: 135.0742989456357
  near_rb dominance: 15.45438914938866

readback_w100_p25:
  near_rb dominance: 701.8318515569705

metric_w100_p25:
  q_e_l1_total: 0.010580901872457853
  near_operator_det_l1_mean: 61.7306905492547
  far_operator_det_l1_mean: 0.00006128347571951175
  near_operator_det dominance: 1007297.4782270805
```

Step 17 interpretation:

```text
With the same prepared topology held fixed, topology-enabled forks produce
clean future trajectory differences relative to the hard-barrier control.
Operator/readback deltas are topology-local in at least one bridge row, so
Step 17 supports same-topology response-window participation.

The result is still gain-calibrated and bounded. It does not show native or
self-calibrated topology memory/geometry, because the surface was prepared by
explicit split/refinement policy and the readback/K/g effects use declared
coupling weights.
```

The ladder after Step 17 is therefore:

```text
topology can exist:
  supported by v6/v7 split/refinement topology.

topology can act as a conservative transport surface:
  supported by Step 16A/B and validated by Step 16E.

topology can enter readback and K/g:
  supported by Step 16C/D and validated by Step 16E.

topology can participate in a matched future response window:
  supported by Step 17.

native/self-calibrated topology memory or geometry:
  still unsupported.
```

Step 17A - lower-gain topology response selector:

```text
artifact:
  outputs/p31/step17a-v7-lower-gain-topology-response-selector-v1/

classification:
  step17a_v7_lower_gain_topology_response_selector_transport_low_gain_pass
```

Step 17A keeps the Step 17 fixture and response-window contract, but replaces
the proof rows with a bounded gain ladder. The methodological question is:

```text
Does same-topology response-window participation require stress readback/K
gain, or is one bridge already response-competent at low gain?
```

The response window remained controlled:

```text
prepared_split_exists: true
prepared_topology_boundary_exists: true
all_clean: true
same_leaf_ids_all_rows: true
response_window_topology_fixed: true
```

The channel classifier separated transport, readback, metric, and combined
effects:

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
  first future Q/operator/flux consequence: absent in this window
```

This matters because Step 17A does not simply say "all channels pass." It
separates three different objects:

```text
transport consequence:
  low-gain available.

metric/K consequence:
  low-gain available in this fixture.

readback-only signal:
  locally available at low gain, but not an independent future-trajectory
  consequence in the eight-step window.
```

The transport low-gain row was already material relative to the hard-barrier
control:

```text
transport_p01 vs hard_barrier_control:
  q_e_l1_total: 0.009523256673665353
  near_q_e_l1_mean: 0.0003190142573469071
  far_q_e_l1_mean: 0.00002114666575455827
  near_q_e dominance: 15.085794661418051
  near_operator_det dominance: 130.54398527260912
  near_rb dominance: 16.198191137168052
```

The metric low-gain row was material relative to the transport-p25 baseline:

```text
metric_w0p1_p25 vs transport_p25:
  q_e_l1_total: 0.0008595013750484076
  near_operator_det_l1_mean: 0.07172411268575338
  far_operator_det_l1_mean: 0.00000609202459627024
  near_operator_det dominance: 11773.444370146748
  operator_det_k_mean delta: +0.0007281701826254844
  topology_tensor_norm_max: 0.6214819775631211
```

The readback-only row shows why the channel distinction matters:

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
Same-topology response-window participation does not require stress
readback/K gain to create a material future trajectory delta. The
transport/permeability bridge is already response-competent at low
permeability, and the metric bridge has a low-gain local future effect.

Readback-only coupling should be classified more narrowly: it creates local
readback signal at low gain, and global readback p95 only at high gain, but it
does not independently move Q/operator/flux in this response window.

The result remains fixture-based and bounded. It is not native topology memory.
```

The ladder after Step 17A is:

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

Step 17B - topology coupling control ladder:

```text
artifact:
  outputs/p31/step17b-v7-topology-coupling-control-ladder-v1/

classification:
  step17b_topology_coupling_control_ladder_hard_barrier_opening_with_metric_regularization_audit
```

Step 17B was added before any Step 18 move because Step 17A had a real
ambiguity: `transport_p01` was compared against a hard barrier. That proves
low permeability is enough to differ from a wall, but not that low topology
coupling is dynamically strong in an already open regime.

The Step 17B controls separated three surfaces:

```text
hard_barrier_control:
  owner/split boundary remains a wall.

ordinary_open_face_control:
  same leaf complex and Q state, but owner/barrier topology is cleared.

open_topology_p100:
  owner topology is retained, but permeability is 1.0.
```

The decisive control passed:

```text
ordinary_open_face_control vs open_topology_p100:
  q_e_l1_total: 0
  c_l1_total: 0
  near_operator_det_l1_mean: 0
  near_rb_norm_l1_mean: 0
  same_leaf_ids: 1
```

So topology metadata alone is neutral when tension is zero. The active object
is not "has owner topology" by itself. It is the constitutive permeability /
tension surface on that topology.

The owner-permeability ladder confirmed that the first nonzero permeability is
already material relative to hard barrier:

```text
owner_p001 q_e_l1_total vs hard barrier: 0.009531930499276649
owner_p003 q_e_l1_total vs hard barrier: 0.00953000176297884
owner_p01  q_e_l1_total vs hard barrier: 0.009523256673665353
owner_p03  q_e_l1_total vs hard barrier: 0.00953643991432071
owner_p10  q_e_l1_total vs hard barrier: 0.009723874275546416
owner_p25  q_e_l1_total vs hard barrier: 0.010122992554664822
owner_p50  q_e_l1_total vs hard barrier: 0.010782677551653554
open_topology_p100 q_e_l1_total vs hard barrier: 0.012195958946905762
```

The topology-tension ladder was monotonic with opening:

```text
owner_p001 tension_l1: 1.648432037011808
owner_p003 tension_l1: 1.645170943257232
owner_p01  tension_l1: 1.6337563742871397
owner_p03  tension_l1: 1.6011368249628328
owner_p10  tension_l1: 1.4868870555722924
owner_p25  tension_l1: 1.2415707817555666
owner_p50  tension_l1: 0.830831897731372
open_topology_p100 tension_l1: 0
```

The Q delta was not strictly monotonic at the smallest permeability values, but
it was already material at `p=0.001` and increased toward the open-face row at
higher permeability. The corrected Step 17B reading is therefore:

```text
low-gain transport pass:
  primarily hard-barrier opening.

p=1 topology:
  ordinary-open equivalent.

topology-specific transport object:
  constitutive permeability/tension on an owner/split boundary,
  not topology labels alone.
```

The non-monotonic `q_e_l1_total` gate should be read carefully. It does not
invalidate the permeability ladder:

```text
topology-boundary tension:
  direct constitutive observable;
  monotonic with permeability opening.

Q_E trajectory distance from hard barrier:
  downstream nonlinear response;
  can be non-monotonic because later transport redistributes through the local
  network.
```

This gives a cleaner endpoint interpretation:

```text
p=0:
  hard-barrier isolation.

0 < p < 1:
  bounded permeability/tension surface.

p=1:
  ordinary open-face transport.
```

The useful quantities for future controls are therefore:

```text
distance_to_hard_barrier(p)
distance_to_open_face(p)
topology_boundary_tension(p)
```

The owner/split boundary should be understood as a bounded interpolation
between isolation and ordinary transport, not as a semantic command attached to
an owner label.

The metric audit also tightened the Step 17A metric result. The first metric
material row moved from `metric_w0p1_p25` to `metric_w0p01_p25`; the
regularization audit did not show floor domination in the low-gain rows:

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

So the class is not `metric_low_gain_regularization_floor_artifact` for this
fixture. It remains:

```text
metric_low_gain_material_with_regularization_audit_passed
```

The longer readback-only audit preserved the Step 17A boundary. Across the
32-step fixed-topology window, readback-only rows produced signal but no
independent Q/operator/flux consequence:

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

Step 17B interpretation:

```text
Step 17B resolves the main Step 17A ambiguity: the low-gain transport pass is
primarily a hard-barrier-opening result. The first nonzero owner permeability
is already material relative to hard barrier, while p=1 topology matches an
ordinary open face on the same leaf complex.

Topology metadata alone is neutral when tension is zero. The active transport
object is the constitutive permeability/tension surface.

The longer readback-only ladder still produces signal without independent
fixed-topology Q/operator/flux consequence. Metric low-gain response remains
supported and is not regularization-floor dominated in this fixture.
```

Formal Step 17B theoretical boundary:

```text
Topology labels alone are not material.

Topology becomes material only through declared constitutive surfaces:
  permeability/tension,
  metric tensor coupling,
  or coupled readback+metric pathways.

This is RC-aligned: topology is not a semantic instruction. It acts only when
it modifies the local field transport or geometry law.
```

The ladder after Step 17B is:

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

The resulting best current claim is:

```text
Step 17B shows that v7 topology coupling is not a semantic owner-label effect.
The material topology object is the owner/split boundary as a constitutive
permeability/tension surface. At p=1 this surface becomes ordinary open-face
transport; at p=0 it becomes hard barrier; intermediate p creates bounded
topology-mediated transport. Metric low-gain coupling is material and not a
regularization-floor artifact in this fixture. Readback-only remains a topology
signal channel, not an independent future-trajectory driver.
```

Step 18 - Self-Generated Topology Coupling Response:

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

Step 18 used the same v7 multi-gaussian regime as Step 17, but did not reuse
the fixed prepared topology. Each row started from the original pre-split state
and generated its own split/refinement topology under its declared topology
coupling policy.

The gates resolved as:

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

The material response rows were:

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

The important boundary is that Q response was broad, not cleanly localized to
topology-adjacent leaves:

```text
self_generated_q_response_localized: false
```

Against the hard-barrier control:

```text
owner_p25:
  q_e_l1_total_common: 0.33806539902124744
  near_q_e dominance: 0.911355992937494
  near_operator_det dominance: 2.998167981505348

owner_p001:
  q_e_l1_total_common: 0.4638100257226582
  near_q_e dominance: 1.864332054355268
  near_operator_det dominance: 6.703794306598594
  near_rb dominance: 5.251274627453517
```

So Step 18 should not be read as "the generated topology produces a clean local
Q boundary effect." It should be read as:

```text
generated topology changes the future transport trajectory broadly;
operator/readback signatures are topology-local;
Q redistribution propagates through the local network.
```

The metric comparison against the `owner_p25` transport baseline stayed local:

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

Readback-only changed class relative to Step 17B. In the fixed-topology window,
readback-only was a signal channel, not an independent future driver. In Step
18, because refinement/event policy remains active during topology generation,
readback can affect the policy loop:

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

Step 18 post-audit:

```text
artifact:
  outputs/p31/step18-post-audit-v1/

classification:
  step18_post_audit_confirms_broad_q_metric_local_readback_policy_loop_boundary
```

The post-audit confirms the bounded reading:

```text
Q response:
  broad/systemic.

cleanest local constitutive evidence:
  metric_w0p01_p25.

readback_w50_p25:
  policy-loop effect with generated-topology geometry divergence,
  not a fixed-topology direct actuator.
```

Post-audit checks:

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

The post-audit claim ceiling is:

```text
Self-generated topology response is supported in the current multi-gaussian
fixture under declared v7 constitutive surfaces. Metric/operator localization
is cleanest. Transport response is material but Q response is broad.
Readback-only is material only as a policy-loop effect when topology evolves.
Native/self-calibrated topology memory remains unsupported.
```

The next check is not more gain tuning. It is fixture diversification:

```text
Step 18A - Self-Generated Topology Response Fixture Diversification

question:
  Does the Step 18 class appear outside the current multi-gaussian fixture?

minimum candidates:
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

Step 18A repeated the Step 18 seven-row panel over four fixtures:

```text
multi_gaussian_reference
single_gaussian
legacy_blob_like_field
bipolar_neck_field
```

All four fixtures were clean and split-generating:

```text
all_fixtures_clean_and_split: true
transport_response_fixture_count: 4
metric_response_fixture_count: 4
readback_policy_loop_fixture_count: 3
```

Full fixture passes:

```text
multi_gaussian_reference
single_gaussian
legacy_blob_like_field
```

Partial fixture:

```text
bipolar_neck_field:
  self_generated_topology_transport_response
  self_generated_topology_metric_response
  readback_policy_loop_effect: absent
```

Method note:

```text
Step 18A uses a stricter fixture-level classification than the raw Step 18
classifier name. A fixture is counted as full only if it expresses transport
response, metric/operator response, and readback policy-loop effect. This keeps
the bipolar-neck row as a useful partial boundary instead of overstating it as
the full Step 18 class.
```

Interpretation:

```text
The self-generated topology response class is not restricted to the original
multi-gaussian fixture. Single-gaussian and blob-like initialized fields also
generate topology that participates through declared v7 constitutive surfaces:
transport, metric/operator localization, and readback policy-loop effect.

The bipolar-neck fixture is important because it separates transport+metric
topology response from readback policy-loop response. That means readback
policy-loop materiality is not automatic whenever generated topology has
transport and metric effects.

Q locality is fixture-dependent. The original multi-gaussian fixture had broad
Q response; single-gaussian and blob-like fields produced localized Q response;
bipolar-neck did not. The stable class is therefore generated topology
participation through constitutive surfaces, not a universal local-Q daughter
body claim.

Native/self-calibrated topology memory remains unsupported.
```

Step 19 - Topology Response Taxonomy and Claim Review:

```text
artifact:
  outputs/p31/step19-topology-response-taxonomy-claim-review-v1/

classification:
  step19_topology_response_taxonomy_constitutive_surface_supported_native_claims_blocked
```

Step 19 is an analysis-only consolidation over Steps 16-18A. It does not add a
new mechanism and does not run a new fixture. Its purpose is to prevent the
Step 18A result from collapsing into a vague "topology works" label.

The earned statement is:

```text
v7 has shown that adaptive topology can become an endogenous constitutive
surface in PDE-RC voxel dynamics: the topology is generated during the run,
then declared transport and metric/operator surfaces participate in later
dynamics across multiple fixtures.

This is not native topology memory or self-calibrated topology geometry.
```

The consolidated Step 18A boundary is:

```text
Step 18A supports self-generated topology participation through declared v7
constitutive surfaces across multiple fixtures.

Stable across all tested fixtures:
  generated topology can produce transport response;
  generated topology can produce metric/operator response.

Not universal:
  readback policy-loop materiality;
  localized Q daughter-body response.

Still blocked:
  native topology memory;
  self-calibrated topology geometry;
  abundance/reproduction/identity claims.
```

Step 19 taxonomy:

```text
topology_metadata:
  supported.

topology_labels_alone:
  not material.

topology_transport_coupling:
  supported across all Step 18A fixtures.

topology_metric_operator_coupling:
  supported across all Step 18A fixtures.

topology_readback_signal:
  supported as signal/history channel, not as an independent fixed-topology
  future driver.

readback_policy_loop_effect:
  fixture-sensitive.

endpoint_localized_q_response:
  fixture-sensitive endpoint-only class.

self_generated_topology_participation:
  supported as declared constitutive surface.
```

The bipolar-neck fixture is now named as a boundary class:

```text
self_generated_topology_transport_metric_without_readback_policy_loop

meaning:
  generated topology can participate in transport and metric/operator surfaces
  while failing to produce readback policy-loop materiality.

This is a morphology-sensitive boundary, not a weak failure.
```

Step 19 also tightened Q-locality language. The current criterion is only an
endpoint criterion:

```text
endpoint_material_q_delta_threshold: 1e-3
endpoint_near_dominance_threshold: 2.0
comparison: transport rows against hard_barrier_control
```

Persistent localized daughter-body response is not audited by the current
Step 18A artifacts. Therefore the supported class is:

```text
endpoint_localized_q_response_fixture_sensitive
```

not:

```text
persistent localized daughter-body response
```

Readback timing passed for full-pass fixtures:

```text
readback_timing_valid_for_full_fixtures: true
```

The full-pass fixtures had readback signal no earlier than split/topology
tension. In the reference, single-gaussian, and blob-like fixtures the
readback/tension signal starts at the split/topology step. In bipolar-neck,
readback/tension appears later, but the policy-loop effect remains
non-material by classifier.

Blocked claims remain:

```text
native_topology_memory:
  unsupported because coupling weights and readback/metric channels are
  declared by policy.

self_calibrated_topology_geometry:
  unsupported because no endogenous calibration of topology coupling weights
  has been shown.

abundance_reproduction_identity:
  unsupported because no recurrence, lineage multiplication, or identity
  persistence audit has been run in v7.

universal_local_q_daughter_body:
  unsupported because Q locality is fixture-sensitive and endpoint-only here.

readback_policy_loop_universality:
  unsupported because bipolar-neck separates transport+metric response from
  readback policy-loop materiality.
```

Step 20 - Legacy Paper-14 Readback Reuse Audit:

```text
artifact:
  outputs/p31/step20-legacy-readback-reuse-audit-v1/

classification:
  step20_paper14_readback_method_reusable_for_p31_topology_efficacy_not_experience_claims
```

Step 20 checks the old Paper-14 experience/readback material without
replicating its runs. The useful result is methodological:

```text
Paper 14 contributes a reusable audit discipline for P31:
  separate formal channel presence from effective causal efficacy;
  label global-effect and local-gain suites separately;
  localize attenuation and redundancy;
  require matched controls.

It should not be imported as old runtime machinery or as
experience/identity claim language.
```

Reusable concepts:

```text
formal_vs_effective_channel:
  A tensor/signal can exist formally while having no causal effect after
  clamps, regularization, metric blending, or projection.

tier_a_operator_sensitivity:
  A fixed-state counterfactual asks whether the channel alters operator,
  transport, or local trajectory now.

tier_b_lagged_trajectory_effect:
  Paired trajectories from the same state test whether small channel effects
  accumulate over lag.

suite_a_vs_suite_b:
  Off/on/amplified tests global effect; local operating-point ladders test gain
  stability. Their ratios and gates are not interchangeable.

cai_attenuation_localization:
  Locate where the channel effect dies in the numerical pipeline.

ali_redundancy_check:
  A channel can be present but redundant if it is aligned with an already
  dominant gradient/flux structure.

active_mask_provenance:
  Active masks must come from the reference branch and be reused across
  counterfactual comparisons.

negative_control_and_packet_contract:
  Required packet structure and matched negative controls prevent scorer drift
  and accidental promotion.
```

P31 translation:

```text
formal topology/readback presence:
  topology_state, topology_tension, topology_readback_tension_signal_l1,
  or topology_tensor_norm_max are not sufficient.

effective topology/readback channel:
  matched interventions must change operator, transport, lagged trajectory,
  or response-window state under declared controls.
```

What P31 already aligns with:

```text
Step 17B:
  hard-barrier/open-face controls and label-only neutrality.

Step 18 post-audit:
  readback policy-loop timing and generated-geometry divergence audit.

Step 18A:
  fixture diversification and bipolar-neck partial boundary.

Step 19:
  topology transport, metric, readback, Q-locality, and native-memory claims
  kept separate.
```

What remains missing if P31 wants a stronger topology/readback efficacy packet:

```text
topology_cai:
  no explicit topology attenuation waterfall yet.

topology_ali:
  no topology normal/tension alignment or redundancy index yet.

lagged_response_windows:
  Step 18A is endpoint-heavy; persistent localized Q/daughter-body response
  remains unaudited.

suite_labels:
  P31 gain/permeability/readback panels are not yet labeled as global-effect
  or local-gain suites.
```

Do not import:

```text
subjective_experience_language:
  use topology/readback efficacy language only.

old_fixed_grid_runtime_or_thresholds:
  do not reuse v12-v16 CUDA wrappers, thresholds, or fixed-dx expectations as
  P31 proof rules.

readback_score_as_truth:
  scores remain ranking/classification aids, not truth labels.

closure_identity_semantics:
  P31 v7 topology response does not inherit closure, identity, agency, or
  abundance semantics from Paper 14.
```

Step 21 - Topology Efficacy Audit Packet:

```text
artifact:
  outputs/p31/step21-topology-efficacy-audit-packet-v1/

classification:
  topology_local_efficacy_packet_pass_readback_policy_fixture_sensitive
```

Step 21 applies the reusable Paper-14 audit discipline to the v7 topology
line. It remains diagnostic, not generative. It does not add topology
mechanics, rerun the simulator, or turn readback into a truth score. Instead,
it asks whether the existing v7 topology/readback channels are actually doing
work.

The packet validates four bounded questions:

```text
1. Is the topology channel present?
2. Does it change operator/metric sensitivity?
3. Does it change transport over a lagged response window?
4. Is the effect localized/redundant/attenuated in a controlled way?
```

Result checks:

```text
topology_channel_present:
  true

operator_sensitive_all_fixtures:
  true

transport_sensitive_all_fixtures:
  true

lagged_transport_metric_supported_all_fixtures:
  true

negative_controls_pass_core:
  true

readback_policy_loop_not_universal:
  true

mass_parity_clean:
  true
```

The useful result is an efficacy packet, not a native-memory result:

```text
v7 topology/readback efficacy is supported under declared constitutive
surfaces:
  generated topology channel is present;
  topology transport response is material across Step 18A fixtures;
  topology metric/operator response is material across Step 18A fixtures;
  lagged aggregate/operator/flux response is visible;
  hard-barrier, ordinary-open, and readback-only controls do not collapse into
  the same packet.
```

The readback result remains bounded:

```text
readback-only fixed-topology consequence:
  unsupported in Step 17B.

readback policy-loop effect:
  supported in some self-generated fixtures, but not universal.

bipolar-neck boundary:
  transport + metric response can appear without readback policy-loop
  materiality.
```

Step 21 also names the current attenuation class:

```text
topology_permeability_metric_effective_readback_fixed_topology_attenuated_policy_loop_fixture_sensitive
```

That means permeability and metric surfaces are effective, while readback is
attenuated in a fixed-topology window and becomes material only through the
self-generated event/policy loop in selected fixtures.

Unsupported or missing after Step 21:

```text
wrong_boundary_topology_mask:
  not available without a new diagnostic run.

shuffled_owner_labels:
  not available without a new diagnostic run.

persistent_leaf_local_q_response_window:
  not available from Step 18A endpoint artifacts.

native_topology_memory:
  unsupported; coupling surfaces and gains remain declared.

self_calibrated_topology_geometry:
  unsupported.

identity, reproduction, abundance:
  unsupported.
```

Claim ceiling:

```text
P31 supports declared topology constitutive-surface efficacy in v7.
It does not support subjective experience, native topology memory,
self-calibrated geometry, identity, reproduction, abundance, or a fixed-dx
material-limiter conclusion.
```

Step 22 - Topology Efficacy Negative-Control Completion:

```text
artifact:
  outputs/p31/step22-topology-negative-control-completion-v1/

classification:
  topology_efficacy_relation_specific_negative_controls_pass
```

Step 21 left two important negative controls incomplete:

```text
wrong_boundary_topology_mask
shuffled_owner_labels
```

Step 22 closes that gap on the fixed prepared topology window. It preserves the
same leaf complex and same declared coupling settings, then compares:

```text
hard_barrier_control:
  true prepared topology, coupling disabled.

ordinary_open_face_control:
  same leaf complex with split barriers and owner labels cleared.

true_topology_mask:
  original split/owner topology relation.

wrong_boundary_mask:
  same number of topology boundary pairs moved to flux-matched non-adjacent
  internal faces.

shuffled_owner_labels:
  same daughter-label counts, but labels scrambled across the owned leaves.
```

The important classifier correction is that relation-specific topology rows
are compared against the `ordinary_open_face_control` baseline, not directly
against `hard_barrier_control`. Comparing wrong-boundary rows to the hard
barrier would mix two effects:

```text
opening the original true boundary
adding a wrong topology relation elsewhere
```

So Step 22 keeps hard barrier as an endpoint control, but asks the
relation-specific question against the ordinary-open same-leaf baseline:

```text
Does adding this topology relation on an otherwise open same-leaf complex
create the efficacy packet in the correct region?
```

Step 22 checks:

```text
all_clean:
  true

all_q_e_conserved:
  true

same_leaf_ids_all_compared_rows:
  true

response_window_topology_fixed:
  true

true_topology_packet_present:
  true

ordinary_open_has_no_topology_channel:
  true

wrong_controls_have_boundary_surfaces:
  true

wrong_controls_fail_true_region_packet:
  true

wrong_controls_localize_to_own_or_scrambled_regions:
  true
```

Result:

```text
The true topology relation produces the transport/operator/readback packet.
The ordinary-open control has no topology channel.
Wrong-boundary and shuffled-owner controls do not reproduce the packet in the
true topology region. Their effects either attenuate or localize to their own
artificial relation.
```

The strengthened safe claim is:

```text
v7 declared topology constitutive-surface efficacy is relation-specific under
wrong-boundary and shuffled-owner negative controls.
```

The ceiling remains unchanged:

```text
This is still declared constitutive-surface efficacy.
It is not native topology memory, self-calibrated geometry, identity,
reproduction, abundance, experience, or a fixed-dx material-limiter conclusion.
```

Step 23 - v7 Topology-Constitutive Tranche Closure:

```text
artifact:
  outputs/p31/step23-v7-topology-tranche-closure-v1/

classification:
  step23_v7_topology_constitutive_tranche_closed_fixed_dx_unresolved
```

Step 23 freezes the v7 topology tranche as a contract-safe implementation
validation result, not as a new RC theory result. The important correction is:

```text
Fixed-dx PDE-RC already has:
  C -> K[C] -> g[K] -> J -> continuity -> C

Therefore "geometry affects future transport" is not new.
```

The v7 question was narrower:

```text
Can generated adaptive topology be admitted into the existing PDE-RC
constitutive loop as a contract-safe derived surface rather than remaining
inert metadata?
```

Step 23 answer:

```text
yes, in this bounded implementation sense.
```

Clean earned statement:

```text
Generated voxel topology can be coupled into conservative face transport and
metric/operator terms without manual redistribution, while passing
relation-specific wrong-boundary and shuffled-owner controls.
```

What this does not mean:

```text
not_new_rc_theory:
  fixed-dx PDE-RC already has geometry-to-transport feedback.

not_fixed_dx_disproof:
  the result does not show fixed dx lacks RC feedback or that fixed dx is the
  material limiter.

not_native_capacity:
  topology coupling coefficients remain declared; no native topology memory
  or self-calibrated geometry is shown.
```

Fixed-dx line status:

```text
status:
  unresolved_not_promoted

safe statement:
  P31 does not yet establish fixed dx as the material limiter.
  Quantitative fixed-dx comparison remains future work under matched mass,
  time, boundary, and topology-coupling semantics.
```

Topology tranche status:

```text
status:
  closed_as_contract_safe_relation_specific_implementation_pattern

frozen result:
  v7 validates a contract-safe, relation-specific implementation pattern for
  coupling generated adaptive topology into PDE-RC constitutive surfaces.
```

Evidence ladder:

```text
formal_topology_bridge:
  Step 16E

fixed_topology_control_ladder:
  Step 17B

self_generated_topology_participation:
  Step 18A

claim_taxonomy:
  Step 19

method_reuse_guard:
  Step 20

efficacy_packet:
  Step 21

relation_specific_negative_controls:
  Step 22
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
P31 supports a contract-safe, relation-specific v7 implementation pattern for
coupling generated adaptive topology into existing RC constitutive surfaces.

P31 does not support fixed-dx material-limiter conclusions, new RC theory,
native topology memory, self-calibrated geometry, identity, reproduction,
abundance, or experience.
```

Step 24A - v8 Scalable Face-Index Readiness:

```text
artifact:
  outputs/p31/step24a-v8-scalable-face-index-readiness-v1/

implementation:
  simulations/active/simulation-voxel-v8.py

classification:
  step24a_v8_scalable_face_index_ready_for_512_support_ecology
```

Step 23 closed the v7 topology tranche. It did not answer whether fixed `dx`
and adaptive voxels produce materially different support ecologies. The next
question requires direct comparison of support areas, peak/body/ghost
partitions, masks, and active nulls. A 32x32 voxel fixture is too weak for that
comparison because it cannot expose enough spatial detail.

The implementation blocker was not the fixed grid side; it was the voxel face
graph. V7 used an all-pairs face construction path. That is fine for small
mechanism fixtures, but it is the wrong substrate for 128/256/512 support
ecology audits. Step 24A therefore creates v8 as a scalability branch that
preserves v7 topology-coupled constitutive semantics while replacing the
all-pairs face builder with an indexed edge/interval sweep:

```text
v7:
  pairwise leaf adjacency scan

v8:
  index vertical/horizontal leaf edges by coordinate
  match overlapping edge intervals
  emit the same face semantics
```

The validation was intentionally narrow:

```text
v7/v8 parity check:
  32x32 periodic uniform grid
  v7 faces: 2048
  v8 faces: 2048
  signatures match: true
  v8 speedup over v7: about 20.4x

v8 readiness rows:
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

All rows passed expected periodic face counts and had no missing right-leaf
periodic faces. This removes the v7 face-construction bottleneck for
high-resolution support-ecology audits.

Claim ceiling:

```text
Implementation readiness only.

Step 24A does not compare fixed dx and voxels, does not support a
material-limiter claim, and does not add new topology/readback mechanics.
```

The actual next scientific step is:

```text
Step 24B:
  compare fixed-grid and voxel support ecology at higher resolution:
    support-area masks;
    active-null masks;
    peak/body/ghost partitions;
    local topology-support masks;
    relation-specific active support;
    matched declared regimes.
```

Step 24B - v8 High-Resolution Support Ecology Comparison:

```text
artifact:
  outputs/p31/step24b-v8-high-res-support-ecology-comparison-v1/

script:
  experiments/scripts/p31_run_step24b_v8_high_res_support_ecology_comparison.py

classification:
  step24b_adaptive_support_ecology_difference_fixed_dx_unresolved
```

Step 24B is the first scientific use of the v8 scalability branch. It does not
add a new mechanism. It compares three rows under the same v8 base loop:

```text
fixed_128:
  uniform 128x128 support, no refinement

adaptive_128_l1:
  128x128 base support with one quadtree refinement level

fixed_256:
  uniform 256x256 fixed-fine control
```

The source field declares a target lobe and active shifted comparator lobes on
the same background:

```text
target_west:
  declared target support

active_null_east:
  active shifted comparator

active_null_north:
  active shifted comparator
```

This is important because Step 24B does not compare the target against empty
nulls. It asks whether adaptive support changes the support ecology and whether
that change is target-specific or active-null-generic.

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
```

The ordinary base-loop readback fields (`rb_x`, `rb_y`, `rb_term`) still exist
because they are part of v8/v22-core transport history. However, the explicit
v7 topology-readback policy layer is not active in Step 24B. Therefore this is
a base-loop support-ecology comparison, not a topology/readback-policy result.

All branches passed the clean mass/limiter gate:

```text
all_branches_clean:
  true

q_e_rel_error:
  0.0 in all rows

global_flux_limited_fraction_max:
  0.0 in all rows
```

The main support-mask comparisons were:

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

fixed256_vs_fixed128:
  active_jaccard: 0.301319
  body_jaccard: 0.169392
  peak_jaccard: 0.180918
  ghost_jaccard: 0.232687
  flux_density_l1_mean: 150.307157
```

Adaptive support did create a real support-capacity object:

```text
adaptive_128_l1:
  refinement_event_count: 1024
  leaf_count: 19456
  refined_area_fraction: 0.0625
  refined_flux_fraction: 0.662176
```

The refined support strongly participated in flux. This is not just passive
refinement metadata.

However, the result is not target-specific against active nulls:

```text
adaptive_128_l1 target margins:
  target_minus_max_active_null_flux_fraction: +0.101005
  target_minus_max_active_null_q_fraction: +0.000862
  target_minus_max_active_null_active_coverage: -0.064380
  target_minus_max_active_null_refined_coverage: +0.491071
```

The target gets a stronger flux and refinement margin, but active coverage is
not target-specific: at least one active null remains more fully active than
the target. Therefore the correct class is:

```text
adaptive support ecology difference:
  supported.

target-specific support ecology:
  unresolved / not promoted.

fixed-dx material-limiter claim:
  unsupported.
```

Runtime boundary:

```text
fixed_128:
  about 95 s

adaptive_128_l1:
  about 159 s

fixed_256:
  about 408 s
```

Future CPU support-ecology panels should run independent rows with up to eight
worker processes. The current serial run is acceptable as the first Step 24B
artifact, but it is not the right execution model for larger panels.

Claim ceiling:

```text
CPU/reference v8 support-ecology comparison only.

Supports mask/support classification at high resolution.
Does not prove fixed dx is the material limiter.
Does not compare against v22/v23 CUDA.
Does not support abundance, reproduction, identity, or native topology memory.
```

Follow-up:

```text
Step 24C:
  rerun the same support-ecology comparison with the full declared
  split/topology/readback/metric policy surface enabled.

Step 24D:
  classify 24B and 24C together against the P30 evolved-area, active-null,
  peak/body/ghost, and support-topology evidence.

Do this before adding new geometry or 512-scale dynamics.
```

Step 24C - v8 Policy-Enabled Support Ecology Comparison:

```text
artifact:
  outputs/p31/step24c-v8-policy-enabled-support-ecology-comparison-v1/

script:
  experiments/scripts/p31_run_step24c_v8_policy_enabled_support_ecology_comparison.py

classification:
  step24c_policy_enabled_support_ecology_difference_fixed_dx_unresolved
```

Step 24C repeats the Step 24B support-ecology comparison with the full declared
v7-derived policy surface enabled:

```text
split_mode:
  execute

split_coupling_mode:
  daughter_local_refinement_v1

topology_coupling_mode:
  permeability_v1

topology_readback_mode:
  tension_v1

topology_metric_mode:
  tension_tensor_v1
```

This is the "full readback" version of the support-ecology comparison in the
bounded v7/v8 sense: topology tension readback and topology metric tensor
coupling are active alongside ordinary base-loop readback. It is still a
declared policy surface, not native topology memory.

All branches passed the clean gates:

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

The policy-enabled adaptive row remained a material refined support object:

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

Mask differences persisted:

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

But the active-null blocker also persisted:

```text
policy_adaptive_128_l1 target margins:
  target_minus_max_active_null_flux_fraction: +0.093777
  target_minus_max_active_null_q_fraction: +0.000856
  target_minus_max_active_null_active_coverage: -0.059680
  target_minus_max_active_null_refined_coverage: +0.531955
```

So Step 24C shows that the declared split/topology/readback/metric surface is
active, but it does not change the main support-ecology class earned by Step
24B. The result remains:

```text
adaptive support ecology difference:
  supported.

topology/readback policy surface:
  active and auditable.

target-specific support ecology:
  unresolved / not promoted.

fixed-dx material-limiter claim:
  unsupported.
```

Claim ceiling:

```text
CPU/reference v8 policy-enabled support-ecology comparison only.

The topology/readback/metric surface is explicitly declared.
This does not prove native topology memory, fixed-dx material limitation,
abundance, reproduction, identity, or experience.
```

Step 24D - Support Ecology and P30 Comparative Classifier:

```text
artifact:
  outputs/p31/step24d-support-ecology-p30-comparative-classifier-v1/

script:
  experiments/scripts/p31_run_step24d_support_ecology_p30_comparative_classifier.py

classification:
  step24d_voxel_support_capacity_observable_topology_preserved_specificity_unresolved
```

Step 24D classifies 24B and 24C together against the P30 support-ecology
boundary. P30 showed that the "evolved area" in fixed-grid runs was not a
single object. Authored masks, evolved pockets, active-null pockets, peak-only
supports, carrier bodies, and passive metric/readback ghosts had to be
separated after observation.

The Step 24D joint result is:

```text
support capacity:
  adaptive_refined_flux_material_support_capacity

support area:
  support_area_preservation_is_capacity_and_flux_concentration_not_area_expansion

topology pattern:
  topology_pattern_preserved_as_explicit_substrate_relation_under_declared_policy

readback policy:
  readback_policy_activates_topology_surface_without_changing_joint_class

active-null specificity:
  active_null_specificity_blocker_persists

fixed dx:
  fixed_dx_material_limiter_unresolved_resolution_effect_material

P30 evolved-area question:
  p30_evolved_area_ambiguity_reduced_not_eliminated_by_voxels
```

The important interpretation is not that voxels preserve a larger support
area. They do not: the adaptive active area fraction is smaller than the
fixed-fine active area fraction in both 24B and 24C. What voxels preserve better
is a first-class support-capacity object:

```text
24B adaptive refined support:
  area fraction: 0.062500
  flux fraction: 0.662176

24C adaptive refined support:
  area fraction: 0.060059
  flux fraction: 0.555516
```

That means concentration is not only a post-hoc high-C mask. It can also be
represented as locally increased substrate capacity carrying material flux. In
24C, that support capacity also has explicit generated topology:

```text
owner-boundary faces: 20
split-boundary faces: 14
topology tension readback: nonzero
topology metric tensor signal: nonzero
```

This directly addresses one P30 difficulty: in fixed-grid runs the evolved area
had to be inferred from masks, active nulls, peak/body partitions, and ghost
diagnostics. In the voxel line, leaves, levels, refined area, refined flux, and
topology faces make part of that object auditable as substrate state.

But this reduces ambiguity; it does not eliminate it. Active nulls still
compete, fixed-fine resolution changes masks materially, and the topology
readback/metric layer remains declared policy. Therefore Step 24D does not
promote target-specific preservation or fixed-dx causality.

Claim ceiling:

```text
Analysis-only classifier over 24B/24C plus P30 document anchors.

Supports that adaptive voxels make support capacity and topology patterns more
observable and can preserve topology relations under a declared policy surface.

Does not support target-specific preservation, fixed-dx material-limiter proof,
native topology memory, abundance, reproduction, identity, or experience.
```

Step 24E - Long-Window Refined Topology Activity:

```text
artifact:
  outputs/p31/step24e-long-window-refined-topology-activity-v1/

script:
  experiments/scripts/p31_run_step24e_long_window_refined_topology_activity.py

classification:
  step24e_long_window_target_specific_refined_topology_activity_candidate
```

Step 24E takes the Step 24C adaptive policy row and varies only the response
horizon:

```text
horizons:
  16, 32, 48 steps

fixed:
  same source field
  same adaptive 128x128 base support
  same one-level quadtree refinement
  same execute split
  same topology permeability
  same topology tension readback
  same topology metric tensor coupling
```

This is not a geometry or gain search. It asks whether the refined
support/topology object survives a longer concentration window, and whether the
active-null blocker stays unresolved or changes with time.

The clean gates passed:

```text
all_rows_clean: true
all_policy_active: true
refined_material_all_horizons: true
topology_flux_material_late: true
```

The refined support/topology object persisted:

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

The region relation also changed. At step 16, active coverage was still not
target-specific:

```text
target_minus_max_null_active:
  step16: -0.059680
```

By steps 32 and 48, the target beat active nulls on flux, active coverage, and
refined coverage:

```text
target_minus_max_null_flux:
  step32: +0.016494
  step48: +0.012730

target_minus_max_null_active:
  step32: +0.064850
  step48: +0.043703

target_minus_max_null_refined:
  step32: +0.434680
  step48: +0.406955
```

This is the first P31 result in this tranche where a previously active-null
blocked adaptive support object becomes a target-specific candidate under a
longer fixed horizon, without changing the geometry or policy gains.

The caveat matters. The late row also shows increasing ghost/systemic
participation:

```text
ghost_flux_fraction:
  step16: 0.001986
  step32: 0.161591
  step48: 0.281236

body_flux_fraction:
  step16: 0.387772
  step32: 0.183057
  step48: 0.163549
```

So Step 24E should be read as a single-fixture target-specific refined-topology
activity candidate, not as proven target-specific preservation. It tells us
that time/horizon can be a material classifier axis. The next boundary should
therefore be matched controls or replication, not tuning the same support
fixture.

Claim ceiling:

```text
CPU/reference v8 horizon-ladder evidence only.

Supports persistence of refined support/topology activity under the declared
24C policy stack and identifies a single-fixture target-specific candidate.

Does not prove fixed-dx material limitation, native topology memory, replicated
target-specific preservation, abundance, reproduction, identity, or experience.
```

Next boundary:

```text
Step 24F should run matched horizon controls or replication:
  fixed/no-policy or fresh-seed rows should reproduce, weaken, or erase the
  target-specific late relation.

Do not tune the same geometry before this control boundary is classified.
```

Step 24F - Adaptive Support-Capacity Carrier Relation Control:

```text
artifact:
  outputs/p31/step24f-adaptive-support-capacity-carrier-relation-control-v1/

script:
  experiments/scripts/p31_run_step24f_adaptive_support_capacity_carrier_relation_control.py

classification:
  step24f_adaptive_policy_support_capacity_changes_carrier_relation_candidate
```

Step 24F answers the sharper question:

```text
Does adaptive local dx / support capacity change the carrier relation compared
with matched fixed dx controls?
```

It treats the Step 24E result as a candidate, not a promotion. The control
packet compares four branch families over the same 16/32/48-step horizons:

```text
adaptive_policy:
  adaptive 128x128 base + one-level quadtree + full 24C policy stack

adaptive_no_policy:
  adaptive 128x128 base + one-level quadtree, but no split/topology/readback
  policy channel

fixed128_policy:
  fixed 128x128 dx + full 24C policy stack

fixed256_policy:
  fixed 256x256 dx + full 24C policy stack
```

The clean comparison passed:

```text
complete_matrix: true
all_rows_clean: true
fixed_any_target_specific: false
adaptive_any_target_specific: true
adaptive_policy_only: true
adaptive_support_capacity_specific: true
```

At the late step48 horizon, only `adaptive_policy` expressed the full declared
target-specific carrier relation:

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

This separates three possibilities that Step 24E could not separate:

```text
adaptive local dx alone:
  incomplete.
  Adaptive no-policy keeps refined support and positive active/refined margins,
  but has no topology/readback policy surface and misses the declared late flux
  gate narrowly.

declared topology/readback policy alone:
  incomplete.
  Fixed128 and fixed256 policy controls activate topology channels, but neither
  reproduces the target-specific carrier relation.

adaptive support capacity plus declared policy surface:
  candidate supported in this fixture.
  Only this branch combines refined support capacity, topology/readback policy
  activity, and late target-vs-active-null flux/active/refined margins.
```

The fixed256 row is especially useful because it prevents a simple resolution
reading. It has strong topology readback/tensor signal, but it does not produce
the target-specific relation. In this fixture, "more fixed pixels" is not the
same as adaptive local support capacity.

The result is therefore not a broad proof that fixed dx is the material limiter.
It is a narrower and cleaner substrate result:

```text
Adaptive local support capacity can change the carrier relation when coupled to
the declared topology/readback policy surface, and the same relation was not
reproduced by matched fixed dx policy controls in this fixture.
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
```

Step 24G - Adaptive-Policy Source-Fixture Replication:

```text
artifact:
  outputs/p31/step24g-adaptive-policy-source-fixture-replication-v1/

script:
  experiments/scripts/p31_run_step24g_adaptive_policy_source_fixture_replication.py

classification:
  step24g_adaptive_policy_carrier_relation_replicates_across_source_fixtures_candidate
```

Step 24G makes the replication boundary explicit. In this tranche, nominal
simulator seed changes are not enough, because the runs use `init_mode="field"`.
The loaded field is deterministic, and v8 does not otherwise use the seed in
the field-loaded runtime path. So Step 24G uses deterministic source-field
variants as the replication axis:

```text
source fixtures:
  2701 baseline, reused from Step 24F
  2711 fresh support-ecology source variant
  2712 fresh support-ecology source variant

horizon:
  step48

branches:
  adaptive_policy:
    adaptive 128x128 base + one-level quadtree + full 24C policy stack

  fixed256_policy:
    fixed 256x256 dx + full 24C policy stack
```

This is still not a parameter search. It asks whether the Step 24F winning
branch family replicates under fresh source fixtures while the strongest fixed
resolution policy control remains negative.

The clean gates passed:

```text
complete_matrix: true
all_rows_clean: true
all_topology_active: true

adaptive_policy_target_specific:
  seed2701: true
  seed2711: true
  seed2712: true

fixed256_policy_target_specific:
  seed2701: false
  seed2711: false
  seed2712: false
```

The late step48 margins show why this matters:

```text
adaptive_policy:
  seed2701:
    target_minus_max_null_flux:   +0.012730
    target_minus_max_null_active: +0.043703
    target_minus_max_null_refined:+0.406955

  seed2711:
    target_minus_max_null_flux:   +0.012715
    target_minus_max_null_active: +0.048872
    target_minus_max_null_refined:+0.433741

  seed2712:
    target_minus_max_null_flux:   +0.013480
    target_minus_max_null_active: +0.038064
    target_minus_max_null_refined:+0.438910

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

The fixed256 controls were not inactive. They had strong topology/readback and
topology tensor signals:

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

So Step 24G strengthens the 24F interpretation:

```text
Adaptive local support capacity coupled to the declared topology/readback
policy surface produced a replicated late target-specific carrier relation
across fresh source fixtures.

The same declared policy surface on fixed 256x256 support did not reproduce the
relation.
```

This still does not prove the broad claim that fixed dx is the material limiter.
It supports a narrower claim:

```text
In this support-ecology class, adaptive support capacity changes the carrier
relation in a way that matched fixed256 policy controls did not reproduce.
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

Do not convert the replicated 24G result into a broad parameter search.
```

Post-24F/24G claim revision:

```text
Earlier, the clean P31 statement was:

  P31 has not shown fixed dx to be a material limiter.
  It has shown that adaptive topology can be coupled safely into the RC loop.

After Steps 24F and 24G, the stronger but still bounded statement is:

  In this support-ecology class, adaptive support capacity plus the declared
  topology/readback policy produces a replicated carrier-relation candidate
  that matched fixed256 policy controls do not reproduce.
```

This changes the situation because the v7 result was mainly a
constitutive-surface result: adaptive topology could be made dynamically
effective in the RC loop without manual redistribution. Steps 24F and 24G add a
matched-control carrier-relation difference. The adaptive substrate is no longer
only "doing the right RC thing"; it is showing a replicated difference against
high-resolution fixed support under the same declared policy surface.

The important decomposition is:

```text
adaptive local dx alone:
  not sufficient.
  Adaptive no-policy preserves refined support, but does not fully express the
  late carrier-relation gate.

policy alone:
  not sufficient.
  Fixed128/fixed256 policy controls activate topology/readback/tensor channels,
  but do not reproduce the target-specific carrier relation.

adaptive support capacity + declared policy:
  supported as the candidate combination.
```

The strongest safe formulation is therefore:

```text
P31 now has replicated CPU/reference evidence that adaptive support capacity,
when coupled to the declared topology/readback policy, changes the carrier
relation relative to matched fixed-dx policy controls in the tested
support-ecology class.
```

The broad fixed-dx material-limiter claim remains unsupported:

```text
Not supported:
  fixed dx always blocks RC;
  adaptive voxels solve abundance;
  adaptive topology is native memory;
  identity, reproduction, experience, or self-calibrated geometry.
```

Step 24H should close the replicated control matrix before broadening. The most
defensible next boundary is:

```text
Option A:
  replicate fixed128 and adaptive_no_policy controls across source fixtures
  2711 and 2712.

Purpose:
  make the full 24F matrix replicated, not only the adaptive_policy vs fixed256
  comparison.

Only after that should Option B test a qualitatively different support fixture.
```

Strategic substrate boundary after 24F/24G:

```text
fixed-dx PDE:
  baseline field substrate

adaptive voxels:
  substrate-capacity witness / diagnostic bridge

LGRC:
  strongest execution substrate for full RC dynamics
```

This is the cleaner architectural split. Voxels should not now be asked to
absorb the whole RC program. They have done the bounded job they were introduced
to do: test whether local adaptive support capacity can matter relative to fixed
dx. Steps 24F and 24G now support that it can matter in the tested
support-ecology class, when coupled to the declared topology/readback policy
surface.

The voxel result is therefore:

```text
adaptive local support capacity is not merely cosmetic;
higher fixed resolution plus the same policy surface did not reproduce the
adaptive carrier relation in the tested support-ecology class;
adaptive capacity can be a material substrate axis.
```

The voxel result is not:

```text
voxels are the final RC substrate;
voxels solve abundance;
fixed dx always fails;
adaptive topology is native memory;
identity, reproduction, experience, or self-calibrated geometry.
```

Trying to keep expanding voxels toward full RC capacity would likely recreate
LGRC awkwardly on top of finite-volume mechanics. The missing full-capacity RC
objects are more naturally graph/event objects:

```text
causal histories
proper time
identity persistence
packet loops
route arbitration
movement
topology-mutating behavior
lineage
event ordering
native graph-level continuation
```

These can be represented more directly in LGRC than in an increasingly complex
voxel runtime. Voxels should remain available for targeted substrate tests:

```text
1. Test whether fixed-dx PDE conclusions are substrate artifacts.
2. Produce field-side evidence about adaptive support capacity.
3. Generate or validate graph abstractions for LGRC.
4. Serve as a finite-volume reference when the jump from field substrate to
   graph/event substrate needs a control.
```

But voxels should not become the main development line for identity, abundance,
movement, native topology memory, or full RC organism behavior.

Step 25 should therefore be a final claim review and substrate handoff:

```text
P31 establishes adaptive support capacity as a material substrate axis for
PDE-RC carrier expression in the tested support-ecology class.

Adaptive voxels are validated as a substrate-control and bridge layer between
fixed-dx PDEs and LGRC.

Further full-capacity RC work should proceed in LGRC, not by expanding the
voxel substrate into a second graph/causal runtime.
```

Useful closure phrase:

```text
Voxels showed why substrate capacity matters.
LGRC is where the full RC organism should be built.
```

Step 25 - Final Claim Review and Substrate Handoff:

```text
artifact:
  outputs/p31/step25-final-claim-review-substrate-handoff-v1/

script:
  experiments/scripts/p31_run_step25_final_claim_review_substrate_handoff.py

classification:
  step25_p31_substrate_handoff_complete_adaptive_capacity_bridge_to_lgrc
```

The analysis-only closure passed:

```text
step23_topology_tranche_closed_or_available: true
step24f_candidate_isolated: true
step24g_candidate_replicated: true
adaptive_policy_positive_across_source_fixtures: true
fixed256_controls_negative_across_source_fixtures: true
claim_ceiling_preserved: true
handoff_declared: true
```

Final P31 closure:

```text
P31 closes the adaptive-voxel tranche as a substrate-capacity bridge.

Steps 24F/24G make the voxel result stronger than a mere implementation smoke:
adaptive support capacity plus declared topology/readback policy changes the
carrier relation relative to matched fixed-dx policy controls in the tested
support-ecology class.

The result remains bounded and does not promote broad fixed-dx
material-limiter, identity, abundance, reproduction, or experience claims.

Full RC-capacity work should move to LGRC.
```

Final earned claims:

```text
v7 constitutive-surface result:
  adaptive topology can be coupled into conservative face transport and
  metric/operator surfaces as a relation-specific declared constitutive surface
  without manual redistribution.

v8 adaptive-capacity result:
  in the tested support-ecology class, adaptive support capacity plus declared
  topology/readback policy produces a replicated target-specific
  carrier-relation candidate that matched fixed256 policy controls do not
  reproduce.

substrate-difference result:
  higher fixed resolution plus the same declared policy surface was not
  equivalent to adaptive local support capacity in the tested support-ecology
  class.
```

Final next step:

```text
Move full-capacity RC work to LGRC.

Keep voxel Step 24H only as optional control-matrix hardening if the P31 claim
needs additional defensibility.
```

The word "voxel" here means adaptive spatial capacity. In the first prototype,
a 2D quadtree is sufficient; later versions may move to a richer cell complex
or 3D voxel implementation if the 2D prototype shows the substrate axis is
material.

## Candidate RC Voxel Definition

The starting candidate definition is:

```text
An RC voxel is a finite, addressable control volume of coherence support.
It stores conserved coherence content, derives local density and geometry from
that content and its neighborhood, and exchanges coherence with neighbors only
through explicit face fluxes.
```

In this definition, the primitive stored quantity is not the sampled field
value `C_ij`. It is integrated coherence mass:

```text
Q_i = integral over V_i of C dV
```

Density is derived:

```text
C_i = Q_i / volume(V_i)
```

This is the core ontology shift:

```text
fixed-grid mesh point:
  stores C at a sampled location.

RC voxel:
  stores conserved coherence content in a finite support cell.
```

Faces become first-class simulation objects:

```text
F_ij = integrated coherence flux across the interface between voxel i and j
```

The conservative update has the form:

```text
Q_i(t + dt) = Q_i(t) - dt * sum_j F_ij(t) + dt * S_i(t)
```

where `S_i = 0` for closed internal dynamics and nonzero source terms are
declared regime controls, not hidden native dynamics.

The candidate voxel record is:

```text
V_i:
  finite support cell

Q_i:
  conserved coherence content

C_i:
  voxel-averaged coherence density

grad_C_i:
  reconstructed local gradient from neighboring voxels

K_i:
  local coherence tensor / curvature estimate

g_i:
  induced metric estimate

faces_i:
  interfaces to neighboring voxels

F_ij:
  face fluxes

chi_i:
  support/viability state such as inactive, active, boundary, basin-core,
  saddle, null, or exterior
```

This definition fits the P30 evidence because it attacks the fixed-grid
failure mode directly. If concentration on fixed `dx` means increasing
authority in fewer pixels, then a voxel substrate can ask whether
concentration should instead allocate more local support cells and produce a
denser active carrier network.

It is still a candidate definition. P31 must evaluate it against two boundary
questions before treating it as the simulator ontology:

```text
metric-volume question:
  If RC volume is induced by g[C], should Q_i be conserved against geometric
  cell volume, induced metric volume, or both as separate measures?

storage/topology question:
  Should v1 begin as dense uniform cells, sparse active cells, 2D quadtree, or
  true 3D voxels?
```

The conservative implementation should start by splitting the mass measures:

```text
Q_i^E:
  Euclidean/control-volume coherence mass.
  This is the primary conserved implementation quantity in v1.

Q_i^g:
  induced-metric coherence mass estimate.
  This is reported as a theory-facing diagnostic/correction layer until
  metric-volume conservation is formally stabilized.
```

So v1 conserves:

```text
sum_i Q_i^E
```

and reports:

```text
sum_i C_i * Vol_g(V_i)
```

as an induced-metric diagnostic. Otherwise a changing `g[C]` could make
conservation ambiguous before the voxel substrate itself is debugged.

Each leaf cell carries:

```text
center position
cell size / area
C mass
C density = C mass / area
metric/readback state
local flux summaries
neighbor face links
refinement lineage
```

Flux is computed across cell faces:

```text
face flux depends on:
  neighboring densities
  face length
  center distance
  local metric/readback state
```

The conserved quantity should be C mass, while many diagnostics use C density.
This matters because refinement must not create or destroy mass.

## Discrete Support and Face Policy Surface

P31 should make support first-class:

```text
Omega_h(t):
  active voxel complex consisting of leaves whose C mass/density/support score
  exceeds declared thresholds or whose faces participate in active flux.

Boundary:
  faces between active and exterior voxels.

Topology:
  connected components, holes, adjacency graph, and basin partitions of
  Omega_h(t).
```

Face flux is the discrete constitutive surface:

```text
F_ij:
  derived from neighboring densities, reconstructed gradients,
  local metric/readback state, and face geometry.

required:
  F_ij = -F_ji
```

except at declared boundary/source faces. This is the voxel equivalent of the
RC policy/actuation surface: not symbolic action, but the local rule that maps
coherence geometry into coherence flow.

The first implementation should use an explicit metric-lag mode:

```text
metric_lag_mode = previous_step

at step t:
  derive K_i and g_i from the current state;
  compute face fluxes from that derived geometry;
  update Q_i conservatively;
  derive C_i(t + dt);
  update K/g for the next step.
```

This keeps "current geometry," "future geometry," and post-closure geometry
separate enough for replay and debugging.

## Refinement and Coarsening

A cell may refine when local concentration pressure becomes high:

```text
refine if:
  C density exceeds local threshold;
  or gradient/curvature pressure is high;
  or event/split pressure is high;
  or active C/J body authority is concentrated near a small support.
```

In 2D refinement splits one cell into four children. The split must conserve C
mass. Initial child values can be distributed by local gradient/metric state,
but the first prototype should include a conservative equal or bilinear option
before using any more interpretive redistribution.

Coarsening should be optional and later:

```text
coarsen quiet sibling cells only when:
  density is low;
  gradients are low;
  metric/readback disagreement is low;
  no recent event or split pressure is present.
```

Refinement is not itself learning, abundance, spark, identity, or memory.
Refinement only increases local representational capacity. The evidence
question is whether RC dynamics then use that capacity through persistent C/J
authority, flux circulation, basin differentiation, or recurrent carrier
formation.

Refinement also needs a causality rule:

```text
refinement trigger:
  computed from the pre-refinement state.

child initialization:
  conservative; no coherence content is created.

post-refinement diagnostics:
  distinguish inherited mass from newly generated flux authority.
```

Without this rule, child cells could look like an active carrier merely because
mass was copied into more bins.

## Evidence Ladder

P31 should use a ladder that separates implementation feasibility from RC
claims:

```text
V0 implementation smoke:
  adaptive finite-volume update runs and conserves C mass.

V1 fixed-grid equivalence:
  with refinement disabled, behavior matches the fixed-grid finite-volume
  approximation closely enough for debugging.

V2 concentration-as-refinement:
  a fixed-grid peak-collapse case triggers local refinement instead of only
  concentrating authority into one cell.

V3 active carrier retention:
  post-turn active C/J body authority improves relative to matched fixed-grid
  v22/v23 runs without explicit redistribution probes.

V4 split topology consequence:
  split pressure changes adaptive cell topology or local carrier relation
  without a manual post-split redistribution layer.

V5 recurrent adaptive abundance:
  multiple independent refined carrier regions form, persist, and regenerate
  under declared regime conditions.
```

Only V5 approaches the abundance question. Earlier levels are implementation
and diagnostic rungs.

## First Experiment

The first matched experiment should reuse the P30 Step 60E logic only after
the prototype has established that the voxel/cell update is coherent as a
simulation in its own right:

```text
fixed-grid reference:
  controlled single Gaussian
  controlled multi Gaussian
  legacy blob source mode

adaptive substrate:
  same initial mass distribution projected onto adaptive cells
  same declared background/source envelope where meaningful
  no explicit split redistribution probe
```

Primary diagnostics:

```text
total C mass conservation
leaf count growth near concentration region
mass distribution over leaves
top-mass concentration by physical area
active non-peak C/J authority
metric/readback ghost fraction
delayed-turn window
post-turn active body retention
```

The question is not whether the adaptive run looks prettier. The question is
whether the fixed-grid peak/body/ghost class becomes a different substrate
class:

```text
adaptive_refined_active_carrier
```

or remains:

```text
adaptive_peak_with_passive_ghost
```

The minimum class contract for `adaptive_refined_active_carrier` is:

```text
1. local refinement occurred;
2. total Q^E mass was conserved;
3. post-refinement flux authority is distributed across multiple leaves/faces;
4. non-peak leaves carry nontrivial C/J authority by physical area;
5. metric/readback support is not only a passive ghost;
6. the pattern persists for a declared response window;
7. matched fixed-grid run remains peak/body/ghost or lower.
```

This separates "adaptive peak with better resolution" from "adaptive substrate
changed the carrier relation."

## Relation to P30

P30 remains the fixed-grid coherence ecology paper. It established that
preservation, target specificity, directed flow, split consequence,
naturalization, and concentration pressure are separate properties.

P31 begins only because P30 reached a boundary:

```text
fixed-grid RC may be too low-capacity a substrate for abundance-like behavior.
```

That boundary is a hypothesis, not a conclusion. P31 is the test, but the test
must be a genuine voxel-based RC simulation branch. Early finite-volume work is
only a prototype for learning how to translate the PDE loop onto adaptive
cells.
