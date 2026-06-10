# Paper 29 - Learning as Geometric Aftereffect in PDE-RC

Date: 2026-05-11

Subtitle:

```text
A bounded diagnostic taxonomy for measuring whether prior field engagement leaves geometry-mediated aftereffects that change later PDE response.
```

Companion to:

- `papers/2025-11-ReflexiveCoherence.md`
- `papers/2025-11-RC-IdentityChoiceAbundance.md`
- `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`
- `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md`
- `experiments/papers/27-ReflexiveCoherenceObservabilityAndSeedProtocol.md`
- `experiments/papers/27B-RCExplorersFieldManual.md`
- `experiments/papers/27C-RCAgentOperationsCompanion.md`
- `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`
- `experiments/papers/28-Handoff.md`
- `experiments/papers/29A-LearningAsGeometricAftereffect-ImplementationChecklist.md`
- `experiments/papers/29D-LearningAftereffectRunLogAndAdaptiveMicroPanelMethod.md`

## 1. Role

Paper 29 is the first post-28 learning diagnostic program.

It asks whether a PDE-RC field can show learning-like behavior without an explicit memory module.

The bounded thesis is:

```text
Learning as geometric aftereffect:
prior field engagement leaves a measurable curvature/support/operator aftereffect
that changes later response under the same perturbation.
```

Boundary note:

```text
Paper 29 treats learning as a controlled taxonomy of geometric aftereffects,
not as an assumed reinforcement rule.
```

This is especially important for avoiding accidental import of graph or reinforcement-learning intuition. In this PDE setting, adding scalar mass or "weight" to a region does not by itself imply that a path, geometry, or response policy has been reinforced. Paper 29 must measure which aftereffect class actually occurred.

This paper does not claim cognitive learning, understanding, semantic memory, agency, choice, collapse, or PyGRC-equivalent event semantics.

It defines a diagnostic taxonomy for history-dependent PDE response.

## 2. Theory Motivation

The 2025-11 RC theory treats learning as accumulated geometric deformation from reflexive engagement. In that framing, learning is not a separate memory object attached to the system. It is a history-dependent change in the geometry that shapes future flow.

PDE-RC is especially useful for this question because a PDE field can expose the physical version of the claim:

```text
same perturbation, changed substrate
```

If prior engagement changes the field, curvature, support, or operator tensor, and the same later perturbation produces a measurably different response, then the PDE substrate has exhibited a candidate geometric aftereffect.

That is not cognitive learning. It is a PDE-native learning precursor.

## 3. Relationship to Paper 28

Paper 28 established that flux-curvature phenomena are measurable only as a bounded diagnostic ladder, not as a single scalar metric.

Paper 29 inherits that lesson.

Paper 29 should not attempt a brittle one-shot demonstration that "learning exists." It should build a taxonomy:

```text
which forms of prior engagement leave which kinds of aftereffects,
under which envelopes, regions, perturbations, and controls.
```

The starting point should be the strongest Paper-28 stack:

```text
source family:
  p26h_stage_b_envelope_replicate::cell_4_stable_withtransit

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3

regions:
  east_organelle_pressure_baffle
  east_organelle_moderate_membrane

operator/tensor stage:
  post_K_raw::rb_term
```

Reason:

```text
This stack already carries selected-region L1r, L2t, targeted L3a, and L4rb evidence,
with active-null methodology defined.
```

Paper 29 should use those qualified regions before attempting broader learning claims.

### 3.1 Target Ontology for Paper 29

Paper 29 distinguishes three different target objects.

```text
authored target:
  the designed, source-defined, or P28-qualified region mask.
  This is the original geometric scaffold or diagnostic region.

evolved pocket:
  a field-derived high-C basin-like substructure inside or near an authored
  target. This is extracted from evolved state, not declared by source design.

active-null pocket:
  a comparable high-C or readback-active pocket extracted from active-null
  regions that are flux/readback-supported but fail the relevant target gate.
```

These are not interchangeable.

```text
An authored target can remain geometrically meaningful while its coherence
redistributes into a smaller evolved pocket. In that case, the evolved pocket
may be the behaviorally responsive aftereffect target, while the authored target
remains the scaffold that generated or constrained it.
```

Paper 29 must report which target object is being perturbed, compared, or used as
a null. A positive evolved-pocket result does not automatically promote the full
authored target. A positive authored-target result does not automatically explain
the pocket. An active-null pocket is the correct hard comparator for testing
whether an evolved pocket is specific rather than merely a high-C substructure
in an active field.

### 3.2 Current Evolved-Pocket Boundary Result

As of the Step-20 support run, the strongest Paper-29 empirical boundary is:

```text
evolved-pocket specificity has three-seed support under the fixed-absolute
curvature-strength S3 condition.
```

Observed pattern:

```text
seed 2701:
  evolved S3 pocket beats authored target.

seed 2702:
  evolved S3 pocket beats authored target;
  active-null pockets are responsive but fail G4.

seed 2703:
  evolved S3 pocket emits G3/G4;
  authored target fails G3/G4;
  west/south active-null pockets emit G3 but fail G4.
```

Interpretation:

```text
The behaviorally responsive object is the evolved high-C pocket, not the whole
authored mask. Active-null pockets can be regionally responsive, so G3 alone is
not enough. The important result is that the evolved pocket survives the G4
active-null-replicated margin while authored and active-null-pocket controls do
not.
```

Boundary:

```text
This supports evolved-pocket specificity. It does not yet emit candidate
geometric learning, G5 persistence, G6 functional retuning, or mechanism
closure.
```

### 3.3 Current G5/G6 Boundary Result

Step 21 aggregates the G5/G6 diagnostics over the three G4-positive
evolved-pocket seeds.

Result:

```text
evolved_pocket_G5_G6_support_depth_retuning_replicated_non_promoting
```

Observed pattern:

```text
pressure_baffle:
  G5/G6: 3/3
  persistence proxy minimum: 1.0
  target-active margin minimum: +0.221629

moderate_membrane:
  G5/G6: 3/3
  persistence proxy minimum: 1.0
  target-active margin minimum: +0.350332
```

Allowed interpretation:

```text
G4-positive evolved-pocket rows support bounded G5/G6 diagnostics:
the aftereffect persists under the active-null win-fraction proxy and expresses
as support-depth / active-null-specific retuning.
```

Current best interpretation:

```text
Paper 29 establishes a replicated authored-scaffold-internal geometric
aftereffect/susceptibility: prior field engagement leaves localized subregions
inside the authored scaffold that persistently alter later response under
matched C-initialized replay. Evolved high-C pockets are one positive
localization, but Step 23 shows same-area authored controls can also emit G4, so
unique evolved-pocket superiority, cognitive learning, semantic memory, and
mechanism closure remain blocked.
```

Blocked interpretation:

```text
The result does not establish flux-response retuning, operator-retuning,
mechanism closure, cognitive learning, semantic learning, or an explicit memory
module.
```

### 3.4 Different Pocket-Source Check

Step 20B tests whether the evolved-pocket result is specific to the
pressure-baffle source path.

Result:

```text
different_pocket_source_moderate_membrane_replicates_evolved_pocket_specificity_single_seed
```

Observed pattern on seed 2703:

```text
moderate-membrane evolved pocket:
  G3/G4 emitted.

moderate-membrane authored target:
  G3/G4 failed.

moderate-membrane active-null pockets:
  G3 emitted but G4 failed.
```

Interpretation:

```text
The evolved-pocket specificity pattern is not unique to the pressure-baffle
source path. A moderate-membrane source pocket reproduces the same control
structure in seed 2703.
```

Boundary:

```text
This is single-seed source-path generality, not cross-seed generality for the
moderate-membrane source. Candidate geometric learning and mechanism closure
remain blocked.
```

### 3.5 Pocket Size and Selection-Bias Check

Step 23 tests whether the evolved-pocket result is confounded by comparing a
small selected pocket against a larger authored mask.

Result:

```text
same_area_authored_controls_emit_G4_blocks_unique_evolved_pocket_superiority
```

Observed pattern:

```text
same-area random authored controls:
  can emit G4.

same-area low-C authored controls:
  can emit G4, including one pressure-baffle row stronger than the evolved
  high-C pocket on target-active margin.

active-null pockets:
  remain G3-only / G4-failed.
```

Interpretation:

```text
The active-null result still separates authored-scaffold-internal response from
arbitrary active-pocket response. However, the evolved high-C pocket is not
uniquely sufficient inside the authored scaffold. The stronger current object is
localized authored-scaffold susceptibility, not exclusive evolved-pocket
superiority.
```

Blocked:

```text
unique evolved-pocket superiority
size-neutral pocket superiority
candidate geometric learning
mechanism closure
```

### 3.6 Fingerprint-Compatible Continuation Probe

Step 24 tests a stricter localization question:

```text
Can later responsive subregions be selected by compatibility with the original
authored-region geometric fingerprint, rather than by high-C pocket selection
alone?
```

The probe builds two same-area perturbation masks inside the authored target
region:

```text
fingerprint_geometry_only:
  top-K cells by S0 authored-region geometry affinity

fingerprint_geometry_times_laterC:
  top-K cells by S0 geometry affinity multiplied by later-state C
```

Result:

```text
fingerprint_compatible_authored_scaffold_subregions_emit_G4_non_promoting
```

Observed pattern:

```text
pressure fingerprint masks:
  G4 emitted, target-active margins +0.669611 and +0.745827 for the pressure
  target row.

moderate fingerprint masks:
  G4 emitted, target-active margins +0.155314 and +0.637413 for the moderate
  target row.

geometry-only fingerprint masks:
  zero overlap with the high-C evolved pocket, but still emitted G4.
```

Interpretation:

```text
The high-C evolved pocket is not the only viable localization. Prior engagement
appears to leave a scaffold-internal geometric susceptibility field that can be
exposed by high-C evolved pockets, same-area authored controls, and
fingerprint-compatible subregions.
```

Current boundary:

```text
This supports authored-scaffold-internal localized geometric aftereffect /
susceptibility. It does not prove same-object persistence, unique evolved-pocket
superiority, cognitive learning, semantic memory, or mechanism closure.
```

### 3.7 Cross-Seed Fingerprint-Compatible Replication

Step 25 replicates the primary pressure-fingerprint branch on seeds 2701 and
2702, using the same two fingerprint policies:

```text
fingerprint_geometry_only
fingerprint_geometry_times_laterC
```

Result:

```text
fingerprint_compatible_pressure_branch_replicates_across_seeds_non_promoting
```

Observed Step-25 margins:

```text
pressure target row:
  seed2701 geometry_only +0.706814
  seed2701 geometry_times_laterC +0.634557
  seed2702 geometry_only +0.673272
  seed2702 geometry_times_laterC +0.875440

moderate target row:
  seed2701 geometry_only +0.750351
  seed2701 geometry_times_laterC +0.463432
  seed2702 geometry_only +0.918670
  seed2702 geometry_times_laterC +0.528154
```

Combined with Step 24 seed2703, the pressure-fingerprint branch now has
three-seed support.

Interpretation:

```text
The strongest current Paper-29 branch is pressure-fingerprint-compatible
authored-scaffold susceptibility under active-null controls.
```

Boundary:

```text
This remains a bounded geometric-aftereffect result. It does not establish
same-object persistence, semantic memory, cognitive learning, or mechanism
closure.
```

### 3.8 Delayed-Window / Decay Probe

Step 26 asks whether the pressure-fingerprint susceptibility survives a
no-pulse recovery delay before replay:

```text
S3 source
→ no-pulse recovery for 600 steps
→ replay the same pressure-fingerprint perturbation
```

Result:

```text
delayed_pressure_fingerprint_susceptibility_mixed_or_failed
```

Observed pattern for pressure target rows:

```text
G4 emitted after delay600: 5 / 6
delayed margin min: +0.046065
delayed margin mean: +0.077743
delayed-minus-immediate mean: -0.639843
```

Policy split:

```text
geometry_only:
  pressure target G4 emitted 3 / 3 after delay600

geometry_times_laterC:
  pressure target G4 emitted 2 / 3 after delay600
```

Interpretation:

```text
The fixed-area susceptibility does not vanish immediately under a 600-step
delay, but it is sharply reduced. This is a fixed-area delayed replay
diagnostic, not yet evidence that the same evolved structure persisted or
decayed.
```

Boundary:

```text
No cognitive learning, semantic memory, same-object persistence, or mechanism
closure is emitted.
```

### 3.9 Structure-Stability and Tracking Gate

Step 27 tests whether the fixed masks used by Step 26 remain valid carriers of
the same delayed structure after the 600-step no-pulse recovery window.

Result:

```text
fixed_mask_delay_claim_blocked_tracking_required
```

Aggregate:

```text
rows: 6
fixed-mask delay interpretation allowed: 0
tracked best-match required: 6
trackable under best-match: 6
```

Key observation:

```text
fixed mass retention ratio:
  approximately 0.066 to 0.122 across rows

fixed region mass retention ratio:
  approximately 0.077 to 0.080 across rows
```

Interpretation:

```text
Step 26 should not be read as same-object persistence or same-object decay.
The authored scaffold remains usable as a search domain, and delayed best-match
structures are still trackable, but fixed-mask delayed claims are blocked.
```

Boundary:

```text
Delay-window claims now require tracked best-match masks before G5/G6
persistence or retuning language can be considered.
```

### 3.10 Tracked Best-Match Delayed Replay

Step 28 reruns the delayed replay using tracked best-match masks rather than
the fixed Step-26 masks. Two delayed selectors were tested:

```text
geometry_times_C_best
high_C_best
```

Result:

```text
tracked_delayed_active_null_signal_with_shifted_null_conflict_non_promoting
```

Aggregate:

```text
rows: 6
G4 emitted: 0
active-null margin pass: 3
tracked margin mean: +0.065786
tracked margin min: +0.035815
```

Selector split:

```text
geometry_times_C_best:
  active-null margin pass 3 / 3
  G4 emitted 0 / 3
  tracked margin mean +0.091825
  tracked margin min +0.085912

high_C_best:
  active-null margin pass 0 / 3
  G4 emitted 0 / 3
  tracked margin mean +0.039747
  tracked margin min +0.035815
```

Interpretation:

```text
The delayed structure is recoverable as a geometry-times-C compatible pocket
under active-null comparison, but it does not beat the shifted/local null gate.
Therefore Step 28 supports a non-promoting tracked active-null margin signal,
not a full G3/G4 ladder emission and not G5/G6 persistence or retuning.
```

Boundary:

```text
No same-object persistence, stable memory, G5 persistence, G6 functional
retuning, cognitive learning, semantic memory, or mechanism closure is emitted.
```

### 3.11 Shifted/Local-Null Audit

Step 29 audits whether the Step-28 shifted/local-null failure is a
null-construction artifact or a valid blocker.

Result:

```text
tracked_shifted_local_null_valid_target_margin_insufficient
```

Aggregate:

```text
rows: 6
confounded shifted/local nulls: 0
valid but margin insufficient: 6
valid passing shifted/local nulls: 0
```

Selector split:

```text
geometry_times_C_best:
  valid but margin insufficient 3 / 3

high_C_best:
  valid but margin insufficient 3 / 3
```

Interpretation:

```text
The Step-28 shifted/local nulls are not invalidated by same-pocket overlap,
delayed high-C pocket overlap, or stronger delayed-C context. The target does
not beat the local-null margin, and in two geometry-times-C rows the shifted
null response is stronger than the target response.

Therefore the tracked delayed branch has a real active-null margin signal but
not region-specific G3/G4 evidence under the current local-null gate.
```

Boundary:

```text
No G3/G4 promotion, G5 persistence, G6 functional retuning, stable memory, or
candidate geometric learning claim is emitted from the delayed tracked branch.
```

### 3.12 Structured Aftereffect Target Search

Step 30 changes the target-selection question. Instead of asking whether the
previous delayed pocket beats local nulls, it searches for pockets whose
observed delayed response has more local structure than nearby shifted nulls.

Result:

```text
structured_aftereffect_candidates_found_requires_rerun
```

Aggregate:

```text
candidate rows: 30
structured candidates: 15
active-positive but local-blocked: 15
local-positive but active-blocked: 0
```

Strongest discovery rows:

```text
response_top:
  seed2703 geometry_times_C_best:
    target response +1.747474
    target-minus-shifted +1.593155
    target-minus-active +1.712032

  seed2701 geometry_times_C_best:
    target response +1.697875
    target-minus-shifted +1.541826
    target-minus-active +1.665213

  seed2702 geometry_times_C_best:
    target response +1.630522
    target-minus-shifted +1.478708
    target-minus-active +1.595437
```

Cleaner structure-weighted discovery rows:

```text
response_times_affinity:
  seed2701 geometry_times_C_best:
    target response +1.364377
    target-minus-shifted +1.182289
    target-minus-active +1.331724

  seed2702 geometry_times_C_best:
    target response +1.131974
    target-minus-shifted +0.980326
    target-minus-active +1.096896

  seed2703 geometry_times_C_best:
    target response +1.077565
    target-minus-shifted +0.911907
    target-minus-active +1.042133
```

Interpretation:

```text
Step 30 finds candidate pockets that are much more locally specific than the
Step-28 tracked pockets. However, this is post hoc discovery: the candidate was
selected from the observed response field and was not used as the actual
perturbation mask.

Therefore the result only licenses a rerun target, not G3/G4 promotion.
```

Boundary:

```text
No G3/G4, G5/G6, stable memory, or candidate geometric learning claim is
emitted. The next test must rerun the candidate as the actual perturbation
mask.
```

### 3.13 Structured Candidate Rerun

Step 31 reruns the Step-30 `response_times_affinity` candidates as actual
perturbation masks for seeds 2701, 2702, and 2703.

Result:

```text
structured_candidate_rerun_active_positive_local_null_blocked
```

Aggregate:

```text
rows: 3
G3 emitted: 0
G4 emitted: 0
active-null margin pass: 3
target-minus-shifted min: -1.243193
target-minus-active min: +0.127093
```

Rows:

```text
seed2701:
  target response +0.158783
  target-minus-shifted -1.042290
  target-minus-active +0.129913

seed2702:
  target response +0.156587
  target-minus-shifted -0.932922
  target-minus-active +0.127093

seed2703:
  target response +0.181403
  target-minus-shifted -1.243193
  target-minus-active +0.148832
```

Interpretation:

```text
The Step-30 discovery candidates do not reproduce local specificity when used
prospectively as perturbation masks. They still beat active nulls, but nearby
shifted/local nulls respond much more strongly.

This strengthens the boundary that the current pressure-scaffold delayed branch
is active-null-positive but local-null-blocked.
```

Boundary:

```text
No G3/G4 promotion, G5 persistence, G6 functional retuning, stable memory, or
candidate geometric learning claim is emitted from this branch.
```

## 4. Learning-Aftereffect Ladder

Paper 29 defines a geometric-aftereffect ladder.

The ladder is ordered by claim strength.

### G0 - State Aftereffect

Prior exposure changes the measured state:

```text
C
support occupancy
curvature readback
operator tensor readback
regional flux/alignment summaries
```

Allowed claim:

```text
exposure leaves a measurable state aftereffect
```

Blocked claim:

```text
future behavior changed
```

### G1 - Response Aftereffect

The same perturbation produces a different response after prior exposure:

```text
P@S0 != P@S1
```

where `S0` is the initial substrate and `S1` is the evolved post-exposure substrate.

Allowed claim:

```text
prior exposure changes later PDE response
```

Blocked claim:

```text
the response change is geometry-mediated
```

### G2 - Geometry-Mediated Response

The changed response is tied to support, curvature, Hessian direction, operator tensor, or readback-term changes.

Allowed claim:

```text
response change is associated with measured geometric/operator aftereffect
```

Blocked claim:

```text
the system learned semantically
```

G2 is geometry-mediated only in the diagnostic sense:

```text
the response change co-varies with measured support/curvature/operator aftereffect
and survives the declared controls.
```

It is not causal proof unless a later intervention or ablation gate is added.

### G3 - Region-Specific Aftereffect

The aftereffect localizes to target regions and beats shifted or local null masks.

Allowed claim:

```text
regional candidate aftereffect
```

Blocked claim:

```text
the target beats active competing structures
```

### G4 - Active-Null Replicated Aftereffect

The aftereffect beats active regions that have usable flux/readback support but lack the qualifying geometry or fail the target gate.

Allowed claim:

```text
active-null-replicated candidate geometric learning
```

Blocked claim:

```text
cognitive learning or semantic memory
```

### G5 - Persistent Aftereffect

The changed response survives beyond the immediate recovery window.

Allowed claim:

```text
persistent geometry-mediated aftereffect
```

Blocked claim:

```text
permanent memory
```

### G6 - Functional Retuning

The later response improves, stabilizes, redirects, accelerates, systematically shifts, or systematically worsens in a repeatable way.

Candidate outputs:

```text
return time
basin/support depth
curvature profile
leakage
alignment/tension/persistence
L1r direction alignment
L2t tensor-shape contrast
L3a update correlation
L4rb operator-direction contrast
```

Allowed claim:

```text
prior engagement functionally retunes later PDE response
```

Blocked claim:

```text
the system understands or chooses
```

### G7 - Learning-Profile Dynamics

Repeated exposure shows dose-response, saturation, decay, reversal, erasure, or interference.

Allowed claim:

```text
learning-like geometric aftereffect profile
```

Blocked claim:

```text
general learning theory closure
```

## 5. Three-Axis Taxonomy

Paper 29 separates three axes that must not be conflated.

```text
effect class:
  what kind of aftereffect claim is supported

stimulus shape:
  what kind of perturbation is applied

engagement schedule:
  how exposure is repeated, sustained, or replayed over time
```

This separation is required for correctness. A negative result can mean different things:

```text
the effect class is absent,
the stimulus shape is wrong,
the engagement schedule is too weak,
or the controls erase target specificity.
```

### 5.1 Effect-Class Taxonomy

The G0-G7 ladder is the effect-class taxonomy. It determines what the result is allowed to claim:

```text
G0: state aftereffect
G1: response aftereffect
G2: diagnostic geometry-mediated response
G3: region-specific aftereffect
G4: active-null replicated aftereffect
G5: persistent aftereffect
G6: functional retuning
G7: learning-profile dynamics
```

### 5.2 Stimulus-Shape Taxonomy

The Step-13A through Step-13D ladder is the stimulus-shape taxonomy. It determines what kind of input is applied:

```text
13A uniform_region_load:
  flat delta_C over the source-defined region mask.

13B low-invasiveness shape-compatible load:
  curvature_strength_weighted_load or channel_band_load.

13C directional / signed reinforcement:
  axis_ramp_load or mass_redistribution_dipole.

13D guidance-weakening taxonomy:
  progressively reduce how much the profile is guided by known geometry/readback.
```

The 13A-13D probes classify stimulus shape and immediate diagnostic response. Negative one-shot init-field results do not close the stronger learning direction, because they do not necessarily test sustained engagement.

### 5.3 Engagement-Schedule Taxonomy

The Step-13E family is the engagement-schedule taxonomy. It determines how exposure is repeated or sustained:

```text
13E dynamic engagement family:
  protocol class for repeated or sustained drive through compatible geometry.

13E.1 repeated fixed-profile checkpoint chain:
  S0 --P--> S1
  S1 --P--> S2
  S2 --P--> S3
  fixed S0-derived profile and fixed absolute pulse mass.

13E.2 repeated relative-mass checkpoint chain:
  S0 --P_rel(S0)--> S1
  S1 --P_rel(S1)--> S2
  S2 --P_rel(S2)--> S3
  fixed S0-derived profile shape but pulse mass rescaled to preserve a fixed
  pulse-to-current-target-mass ratio.

future 13E variants:
  runtime pulse trains, sustained source loading windows, inlet-outlet drives,
  operator-aligned drives, or recovery-synchronized pulse trains.
```

The first executable engagement protocol should be 13E.1 because it can use existing checkpoint/reload machinery without changing simulator step semantics.
Step 13E.2 is the corresponding relative-drive control for depletion-driven input amplification.

Paper 29 should interpret G3+ evidence primarily through the combination:

```text
effect class + stimulus shape + engagement schedule
```

For example:

```text
G4 under 13B / 13E.1:
  active-null-replicated aftereffect under low-invasiveness shaped repeated engagement.

G2 under 13A / one-shot:
  diagnostic response association under uniform one-shot support loading.
```

## 6. Minimal PDE Protocol

The minimum experiment is:

```text
1. Start from initial state S0.
2. Apply perturbation/input pulse P.
3. Let the system evolve or recover.
4. Preserve evolved field/operator state S1.
5. Apply the same perturbation P again.
6. Compare P@S0 versus P@S1.
```

The key comparison is:

```text
same perturbation, changed substrate
```

The protocol must not introduce an explicit memory module. Any aftereffect must come from the evolved PDE state, derived geometry, support, curvature, or operator/readback fields.

## 7. Perturbation and State Policy

The perturbation must be declared before the run.

Allowed first perturbation families:

- localized pulse on or near a P28-selected target region,
- directional pressure pulse across a qualified baffle/membrane,
- support-loading pulse that stresses return/recovery,
- flux-affordance pulse that tests route or alignment reuse.

State preservation must be explicit:

```text
S0:
  initial field/operator state before first perturbation

S1:
  evolved state after exposure and recovery

S1_replay:
  state used as the initial condition for the second perturbation
```

If only the scalar field `C` is preserved, then operator-state claims must be downgraded unless operator tensors are reconstructed or regenerated with declared provenance.

State replay authority must be recorded:

```json
{
  "state_replay_mode": {
    "mode": "C_only|C_plus_domain|C_plus_operator_dump|native_snapshot_restore",
    "replay_authority": "exact|reconstructed|diagnostic_only",
    "operator_state_available": true,
    "domain_state_available": true,
    "random_state_available": false,
    "downgraded_claims": []
  }
}
```

The replay authority determines the maximum claim ceiling. A `C_only` replay can still support state/response diagnostics, but operator-mediated claims must remain unavailable unless operator state is reconstructed with explicit provenance.

The same perturbation must also be defined by an equivalence policy:

```text
same amplitude
same duration
same spatial profile
same target-coordinate policy
same boundary/domain interpretation
same runtime envelope
```

If the target region moves or deforms between `S0` and `S1`, the perturbation anchor must be declared:

```text
absolute coordinates
region mask identity
current support centroid
source-defined geometry
```

Without this declaration, `P@S0` and `P@S1` are not audit-equivalent.

Response windows must be locked before analysis:

```text
exposure window
immediate response window
recovery window
aftereffect measurement window
replay response window
```

All G1+ comparisons must declare which window they use.

## 8. Measurements

Paper 29 should measure both response and mechanism.

Response outputs:

- return time,
- basin/support depth,
- support occupancy,
- leakage,
- recovery residual,
- trajectory divergence from reset/replay,
- alignment/tension/persistence.

Geometry/operator outputs:

- Hessian strength and direction,
- neutral Hessian class where stable,
- `L1r` true Hessian-direction alignment in qualified regions,
- `L2t` readback-tensor shape where tensor telemetry exists,
- `L3a` update-correlation where cadence supports it,
- `L4rb` readback-term operator-direction signal,
- `post_K_raw::rb_term` tensor anisotropy, nonflat fraction, and strength.

## 9. Controls

Paper 29 inherits Paper 28's control discipline.

Minimum controls:

```text
no-exposure control:
  same elapsed time, no perturbation

sham perturbation:
  input-like pulse that does not engage the target region

reset/replay control:
  rerun from S0 with the same perturbation to separate aftereffect from determinism/noise

active-null region:
  flux/readback-active but geometry-unqualified region

opposite-region control:
  comparable unexposed or unqualified region

envelope control:
  matched exposure under E0/E1/E2/E4-like regimes where feasible
```

Active nulls are mandatory for any selected-region learning-layer promotion.

The hard learning question is:

```text
did prior engagement of this geometry change future response,
or did the whole field simply drift?
```

Active nulls are the control for that question.

## 10. Candidate Aftereffect Classes

Paper 29 should classify aftereffects rather than seek one binary result.

Candidate classes:

```text
support_deepening_aftereffect:
  support occupancy increases or recovers faster

alignment_retuning_aftereffect:
  later flux aligns more strongly with qualified geometry

tension_reduction_aftereffect:
  later exposure has lower misalignment/tension

leakage_resistance_aftereffect:
  later perturbation leaks less or returns faster

curvature_reinforcement_aftereffect:
  curvature/operator strength increases in engaged region

curvature_erosion_aftereffect:
  repeated engagement weakens or smooths the region

route_formation_aftereffect:
  later flux follows a channel that was weak or absent before

overload_scarring_aftereffect:
  later response worsens; tension or leakage increases

saturation_aftereffect:
  first exposures change geometry, later exposures plateau

decay_aftereffect:
  changed response fades without repeated engagement
```

Negative aftereffects are still useful. Scarring, erosion, overload, and decay map the learning boundary.

## 11. Claim Language

Allowed:

- candidate geometric learning,
- learning-like geometric aftereffect,
- history-dependent response change,
- prior-engagement aftereffect,
- curvature/support/operator retuning,
- active-null-replicated aftereffect,
- geometry-mediated response change.

Blocked:

- cognitive learning,
- semantic learning,
- understanding,
- memory module,
- agency,
- choice,
- collapse proof,
- spark proof,
- PyGRC-equivalent event semantics.

Preferred summary claim:

```text
Prior flux engagement leaves a measurable geometry-mediated aftereffect
that changes later PDE response under the same perturbation.
```

This claim is only available if the relevant G-rung gates pass.

## 12. Proposed Report Shape

The first report should be diagnostic JSON with a human-readable summary.

Minimum fields:

```json
{
  "schema_id": "p29_geometric_aftereffect_report_v1",
  "paper_id": "P29",
  "source_family": "",
  "runtime_envelope": {},
  "target_regions": [],
  "perturbation": {},
  "perturbation_equivalence": {
    "anchor_mode": "",
    "same_amplitude": true,
    "same_duration": true,
    "same_spatial_profile": true,
    "same_envelope": true
  },
  "states": {
    "S0": {},
    "S1": {},
    "S1_replay": {}
  },
  "state_replay_mode": {
    "mode": "C_only|C_plus_domain|C_plus_operator_dump|native_snapshot_restore",
    "replay_authority": "exact|reconstructed|diagnostic_only",
    "operator_state_available": false,
    "domain_state_available": false,
    "random_state_available": false,
    "downgraded_claims": []
  },
  "response_windows": {
    "exposure_window": {},
    "immediate_response_window": {},
    "recovery_window": {},
    "aftereffect_measurement_window": {},
    "replay_response_window": {}
  },
  "controls": {
    "no_exposure": {},
    "sham_perturbation": {},
    "reset_replay": {},
    "active_nulls": []
  },
  "aftereffect_ladder": {
    "G0_state_aftereffect": "emitted|unavailable|blocked",
    "G1_response_aftereffect": "emitted|unavailable|blocked",
    "G2_geometry_mediated_response": "emitted|unavailable|blocked",
    "G3_region_specific_aftereffect": "emitted|unavailable|blocked",
    "G4_active_null_replicated_aftereffect": "emitted|unavailable|blocked",
    "G5_persistent_aftereffect": "emitted|unavailable|blocked",
    "G6_functional_retuning": "emitted|unavailable|blocked",
    "G7_learning_profile_dynamics": "emitted|unavailable|blocked"
  },
  "p28_readback_layers": {
    "L0": "emitted|unavailable",
    "L1d": "emitted|unavailable",
    "L1r": "emitted|unavailable",
    "L2t": "emitted|unavailable",
    "L3a": "emitted|unavailable",
    "L4rb": "emitted|unavailable"
  },
  "claim_ceiling": "diagnostic",
  "blocked_claims": [
    "cognitive_learning",
    "semantic_learning",
    "memory_module",
    "agency",
    "choice",
    "formal_collapse",
    "formal_spark"
  ]
}
```

## 13. Acceptance

Paper 29 succeeds if it produces a bounded taxonomy that can say:

```text
this exposure left no measurable aftereffect,
this exposure changed state but not later response,
this exposure changed later response but not through qualified geometry,
this exposure produced a geometry-mediated aftereffect,
or this exposure produced an active-null-replicated candidate geometric learning effect.
```

It fails usefully if no aftereffect survives active-null controls, if state preservation is insufficient, if perturbation effects are not replayable, or if response changes are only global drift.

Either result improves the PDE-RC boundary map.

## 14. Status

Paper 29 has completed its first narrow diagnostic panel.

The initial panel used:

```text
source:
  p26h_stage_b_envelope_replicate::cell_4_stable_withtransit

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3

seed:
  2701

targets:
  east_organelle_pressure_baffle
  east_organelle_moderate_membrane

replay authority:
  C_initialized_replay_only
```

The panel executed:

```text
P@S0
no-exposure control
sham perturbation
reset P@S0 replay
P@S1
```

The Step-11/12 audited result is:

```text
G0 emitted:
  measured C-state aftereffect.

G1 emitted:
  measured response difference between P@S0 and P@S1.

G2 emitted:
  diagnostic association between response delta and rb-term readback delta.

G3 failed:
  target regions did not beat shifted/local nulls by the declared margin.

G4 failed:
  target regions did not beat max eligible active nulls by the declared margin.

G5/G6 unavailable:
  selected-region persistence and functional-retuning require G4.

G7 unavailable:
  repeated-exposure schedule was not part of the first panel.
```

The current claim ceiling is:

```text
diagnostic_response_only
```

Therefore the first panel supports:

```text
history-dependent diagnostic response under C-initialized replay,
with measured state/response/readback association.
```

It does not support:

```text
candidate geometric learning,
active-null-replicated aftereffect,
persistent aftereffect,
functional retuning,
cognitive learning,
semantic learning,
memory module,
agency,
choice,
formal spark/collapse,
subjective experience,
PyGRC-equivalent event semantics,
exact native replay,
operator-state replay,
domain/homeostat-state replay,
random-state replay,
or identity-tensor replay.
```

The useful negative result is that the first target/perturbation pair is not yet region-specific or active-null-replicated. Future Paper-29 work should first revisit G3/G4 target/null geometry, perturbation strength, or multi-seed replication before attempting G5-G7 expansion.

## 15. Current Boundary Closeout

After the first panel, Paper 29 explored shaped, repeated, pocket, tracked, and
structured delayed branches through Step 31.

The current pressure-scaffold delayed branch is now closed as:

```text
active-null-positive but local-null-blocked
```

What was established:

```text
Machinery:
  C-initialized replay, repeated perturbation chains, checkpoint handoff,
  active-null controls, tracked masks, local-null audits, and candidate reruns
  are operational.

Immediate / scaffold-level susceptibility:
  several branches produce response differences that beat active nulls.

Tracking:
  fixed delayed masks are not valid same-object carriers after delay600;
  delayed structures require tracked best-match masks.

Structured target search:
  post hoc response pockets can be found, but prospective reruns do not
  reproduce local specificity.
```

What was not established:

```text
G3 region-specific delayed aftereffect:
  not emitted for the pressure-scaffold delayed branch.

G4 active-null-replicated delayed aftereffect:
  not emitted because G3 fails, even when active-null margins pass.

G5 persistence:
  blocked.

G6 functional retuning:
  blocked.

candidate geometric learning:
  not emitted.
```

The main negative result is important:

```text
The pressure scaffold supports active-null-positive, neighborhood-level
susceptibility, but not a locally specific retained aftereffect under the
declared shifted/local-null gate.
```

Current claim ceiling:

```text
diagnostic_geometric_susceptibility_only
```

Safe current interpretation:

```text
Paper 29 establishes a working experimental framework for testing geometric
aftereffects in PDE-RC and shows that some pressure-scaffold perturbations
produce active-null-positive susceptibility. It does not establish candidate
geometric learning, stable memory, local G3/G4 delayed aftereffect, G5
persistence, or G6 functional retuning.
```

Recommended next research direction:

```text
Do not continue trying to promote the current pressure-scaffold delayed branch.
Either close Paper 29 as a methods-plus-boundary result, or redirect to a new
target/scaffold class selected by a pre-response structural rule that can pass
local-null specificity before any G5/G6 attempt.
```
