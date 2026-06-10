# Paper 29D - Learning Aftereffect Run Log and Adaptive Micro-Panel Method

Date: 2026-05-14

Companion to:

- `experiments/papers/29-LearningAsGeometricAftereffectInPDE-RC.md`
- `experiments/papers/29A-LearningAsGeometricAftereffect-ImplementationChecklist.md`
- `experiments/papers/29B-NativeReplayCheckpointGapForP29.md`
- `experiments/papers/29C-NativeReplayCheckpointImplementationChecklist.md`
- `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`

## 1. Role

Paper 29D is the live run log and decision record for Paper 29 aftereffect experiments.

It has two purposes:

```text
1. record detailed run results, observations, and failure surfaces;
2. explain why each next run or method change was chosen.
```

It is not a claim-promotion paper. It must preserve the Paper-29 claim boundary:

```text
No cognitive learning.
No semantic learning.
No explicit memory-module claim.
No agency, choice, collapse, spark, or PyGRC-equivalent event semantics.
No candidate geometric learning language unless G4 emits.
```

Reinforcement boundary:

```text
Paper 29 treats learning as a controlled taxonomy of geometric aftereffects,
not as an assumed reinforcement rule.
```

Run interpretation must not assume that adding C mass to a region works like increasing an edge weight in a graph or updating a reinforcement-learning value. A pulse is an intervention on a PDE field. Whether it produces support deepening, curvature retuning, operator change, response acceleration, broad drift, overload, or no target-specific effect must be measured by the G-ladder and active-null controls.

## 2. Proposed Methodology

The current Paper-29 run strategy should be adaptive micro-panel execution, not broad blind sweeps.

The unit of work is:

```text
1. Select one target row:
   region, seed, pulse strength, pulse shape, envelope.

2. Run the one-shot stimulus row:
   13A uniform, 13B shaped, or 13C directional/signed.

3. Run repeated-engagement variants on the same row:
   13E.1 fixed absolute stimulus chain;
   13E.2 relative-mass stimulus chain.

4. Compare G0-G4 across the matched row family.

5. Record observations and choose the next row or method update.
```

The preferred comparison bundle is:

```text
same target region
same seed
same envelope
same pulse family
same response windows
same control policy
different stimulus shape or engagement schedule
```

This preserves comparability while allowing the method to change when evidence shows the current probe is testing the wrong thing.

Target ontology:

```text
authored target:
  the designed, source-defined, or P28-qualified region mask.

evolved pocket:
  a field-derived high-C basin-like substructure inside or near the authored
  target.

active-null pocket:
  a comparable high-C or readback-active pocket extracted from active-null
  regions that are active but fail the relevant target gate.
```

Run logs must state which target object is being perturbed. These objects must
not be collapsed. The current Step-17 interpretation depends on this distinction:
the authored target can remain the scaffold, while the evolved pocket may be the
behaviorally responsive aftereffect target.

## 3. Why Micro-Panels Instead of Full Batches

Paper 28 showed that diagnostic signals appear only after the right region, geometry qualification, active-null control, and tensor stage are chosen. Paper 29 should inherit that lesson.

A full batch over all pulse shapes and schedules is premature because the early question is methodological:

```text
Which kind of perturbation actually tests engagement-mediated aftereffect,
rather than merely adding mass to a region?
```

Micro-panels are preferred because they let the project separate three axes:

```text
effect class:
  G0-G7 aftereffect ladder

stimulus shape:
  13A uniform load
  13B shape-compatible load
  13C directional/signed load
  13D guidance-weakening ladder

engagement schedule:
  13E dynamic engagement
  13E.1 repeated fixed-profile chain
  13E.2 repeated relative-mass chain
```

Negative one-shot results from `13A` through `13D` do not close the learning direction, because they may only show that one-shot initialized mass insertion is not equivalent to repeated field engagement.

## 4. Evidence Discipline

Every entry in this log should classify observations using the Paper-27C/Paper-28 discipline:

```text
measured_outcome:
  directly computed metrics, rung status, margins, pass/fail counts.

recorded_design_intent:
  why the row was chosen and which hypothesis it tests.

inferred_mechanism:
  bounded explanation suggested by the metrics.

unsupported_speculation:
  any tempting interpretation that is not licensed by the gates.
```

Required guardrails:

```text
G0-G2:
  diagnostic state/response/geometry-mediated association only.

G3:
  regional candidate aftereffect only; no active-null replicated claim.

G4:
  active-null replicated candidate geometric learning may be used only if the
  target beats max eligible active null under the locked margin policy.

G5-G7:
  unavailable unless the protocol explicitly includes persistence, functional
  retuning, or repeated-profile dynamics.
```

## 5. Active Nulls Remain Mandatory

Active null controls are essential for Paper 29.

For `G4`, the target must beat active, flux/readback-supported competing regions that fail the target geometry gate. Beating empty or weak shifted regions is insufficient.

The core distinction is:

```text
shifted/local null:
  does the target beat nearby non-target space?

active null:
  does the target beat other active structures in the same runtime environment?
```

If active nulls co-respond strongly, the correct conclusion is not necessarily failure. It may indicate:

```text
broad history-dependent response,
envelope-wide drift,
or a perturbation that is not target-specific enough.
```

But it blocks `G4`.

## 6. Current Working Hypotheses

### H1 - One-Shot Mass Addition May Be the Wrong Reinforcement Model

P28-qualified regions were produced by runtime evolution under flux/operator/domain interaction. A one-shot C insertion into the same region may not recreate the shape-forming process that generated the qualified geometry.

This is only a hypothesis. It should not be treated as proven by early negative rows.

### H2 - Shape-Compatible Loads May Change Response Without Improving Specificity

Curvature-weighted or channel-weighted pulses may increase G0-G2 response magnitudes but still fail G3/G4 if active nulls respond similarly or more strongly.

### H3 - Repeated Engagement Is the More Direct Learning Test

Paper 29's core object is:

```text
same perturbation, changed substrate
```

The most direct next test is therefore not only "which shape pulse wins once," but whether repeated application changes the next response:

```text
S0 -> S1 -> S2 -> S3
```

with comparisons:

```text
S0-S1
S1-S2
S2-S3
S0-S3
```

## 7. Planned Micro-Panel Pattern

The preferred next-row pattern is:

```text
base row:
  target = east_organelle_pressure_baffle
  envelope = E1_p21e_dt_drop_adaptive_homeostat_i3
  seed = 2701
  pulse_fraction = 0.05
  profile = curvature_strength_weighted_load

one-shot probe:
  13B

same-row repeated fixed stimulus:
  13E.1

same-row repeated relative stimulus:
  13E.2

comparison:
  13A vs 13B vs 13E.1 vs 13E.2 on G0-G4
```

Decision rule:

```text
If 13E.1 grows but 13E.2 does not:
  the effect is fixed-absolute-stimulus specific. Competing explanations include
  depletion/input amplification, substrate susceptibility, destabilization or
  scarring, geometry-mediated response shift, and run-specific anomaly.

If both 13E.1 and 13E.2 grow:
  repeated engagement is a stronger candidate mechanism.

If neither grows:
  either the target/pulse is wrong, or the aftereffect is not detectable
  under the current C-initialized replay authority.

If G0-G2 grow but G3/G4 do not:
  response is present but not target-specific enough.
```

## 8. Run Log

### Entry 001 - Step 13A Uniform Support-Loading Matrix, Initial Execution

Date:

```text
2026-05-13 / 2026-05-14
```

Design intent:

```text
Establish the uniform-region-load baseline for G3/G4 search before interpreting
shaped or repeated-engagement pulses.
```

Configuration:

```text
targets:
  east_organelle_pressure_baffle
  east_organelle_moderate_membrane

pulse fractions:
  0.025
  0.05
  0.10

seeds:
  2701
  2702
  2703

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3

row count:
  18
```

Artifact refs:

```text
runner:
  experiments/scripts/p29_run_step13_g3_g4_search_matrix.py

summary:
  experiments/configs/p29_step13_g3_g4_search_matrix_summary_v1.json
```

Current status:

```text
closed
```

Measured outcome:

```text
The first summary pass contained 18 rows, but only 8 rows completed valid
execution. The remaining rows failed because of a transient runner signature
mismatch in shaped-pulse plumbing, not because of Paper-29 evidence gates.

Among valid executed rows available at the interim checkpoint:
  G3 emitted rows: 0
  G4 emitted rows: 0

The corrected rerun completed all 18 rows.

Final Step-13A closeout:
  executed row count: 18
  G3 emitted row count: 0
  G4 emitted row count: 0
  verdict: step13_no_g3_g4_candidates_found
```

Correction:

```text
The runner signature mismatch was fixed and the matrix was relaunched with
skip-completed enabled.
```

Decision:

```text
Step 13A now closes as a clean no-G3/G4 uniform-support-load result.
Step 14 failure decomposition is valid if we need to explain why uniform
support loading fails, but it should not replace the 13E dynamic-engagement
micro-panel branch.
```

### Entry 002 - Step 13B First Shape-Compatible Probe

Date:

```text
2026-05-14
```

Design intent:

```text
Test whether a low-invasiveness shape-compatible pulse improves target-specific
aftereffect margins over the uniform 13A baseline.
```

Configuration:

```text
target:
  east_organelle_pressure_baffle

seed:
  2701

pulse_fraction:
  0.05

pulse_profile:
  curvature_strength_weighted_load

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3
```

Artifact refs:

```text
run root:
  outputs/p29/step13b-shape-compatible-reinforcement-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701

Step 8 summary:
  outputs/p29/step13b-shape-compatible-reinforcement-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701/step8-g0-g2/p29_step8_g0_g2_summary_v1.json

Step 9 summary:
  outputs/p29/step13b-shape-compatible-reinforcement-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701/step9-g3-g4/p29_step9_g3_g4_summary_v1.json

Step 10 summary:
  outputs/p29/step13b-shape-compatible-reinforcement-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701/step10-g5-g6/p29_step10_g5_g6_summary_v1.json

Step 11 summary:
  outputs/p29/step13b-shape-compatible-reinforcement-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step11_initial_aftereffect_panel_summary_v1.json
```

Measured outcome:

```text
G0 emitted: yes
G1 emitted: yes
G2 emitted: yes
G3 emitted: no
G4 emitted: no

claim ceiling:
  diagnostic_response_only

target_minus_shifted:
  -0.14270050141576074

target_minus_max_active_null:
  -0.014418116183460672
```

Pulse-profile audit:

```text
profile:
  curvature_strength_weighted_load

profile_source:
  S0_native_C_hessian_strength

fallback_to_uniform:
  false

delta_nonzero_cells:
  846

delta_max:
  0.39675530791282654

P@S1 profile policy:
  exact S0-derived profile reused
```

Observation:

```text
The shaped pulse was real and profile-specific, but it did not improve G3/G4.
It produced diagnostic response evidence only.
```

Decision:

```text
Do not expand Step 13B into a full matrix yet.
Compare this row against the matched 13A row and then run 13E.1/13E.2 on
the same row before selecting the next shaped row.
```

### Entry 003 - Matched 13A vs 13B Comparison

Date:

```text
2026-05-14
```

Design intent:

```text
Determine whether the first shape-compatible 13B probe improved aftereffect
specificity relative to the same uniform 13A row.
```

Matched row:

```text
target:
  east_organelle_pressure_baffle

seed:
  2701

pulse_fraction:
  0.05

comparison:
  13A uniform_region_load
  13B curvature_strength_weighted_load
```

Artifact refs:

```text
json:
  experiments/configs/p29_step13a_13b_matched_probe_comparison_v1.json

markdown:
  outputs/p29/step13b-shape-compatible-reinforcement-v1/p29_step13a_13b_matched_probe_comparison.md
```

Verdict:

```text
shape_weighted_probe_no_g3_g4_improvement
```

Measured deltas, shaped minus uniform:

```text
G1_C_response_normalized_mean_abs_delta:
  +0.00541079383136478

G2_C_delta_rb_delta_corr:
  +0.0030317427018897725

target_minus_shifted:
  -0.004406922817456804

target_minus_max_active_null:
  -0.00373965466576065
```

Observation:

```text
The shape-compatible one-shot pulse slightly increased some G0-G2 response
metrics, but it worsened G3/G4 margins relative to the matched uniform row.
```

Inferred mechanism:

```text
The shaped one-shot pulse may be altering local response magnitude without
creating a target-specific aftereffect. The stronger Paper-29 test should
therefore focus on repeated engagement rather than only one-shot shape loading.
```

Unsupported speculation:

```text
This does not prove shaped reinforcement is invalid.
It does not prove learning-like aftereffect is absent.
It only says this one-shot shaped row did not improve active-null specificity.
```

Decision:

```text
Run 13E.1 and 13E.2 on the same row before broadening Step 13B or moving to
more invasive 13C pulses.
```

### Entry 004 - Step 13E.1 / 13E.2 Matched Checkpoint-Chain Probe

Date:

```text
2026-05-14
```

Design intent:

```text
Test whether repeated engagement changes G3/G4 outcomes on the same row where
one-shot shaped loading failed to improve active-null specificity.
```

Matched row:

```text
target:
  east_organelle_pressure_baffle

seed:
  2701

pulse_fraction:
  0.05

pulse_profile:
  curvature_strength_weighted_load

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3
```

Schedules:

```text
13E.1_fixed_absolute:
  reuse the same S0-derived profile and same absolute pulse mass at each cycle.

13E.2_relative_mass:
  reuse the same S0-derived profile shape, but rescale pulse mass so that
  pulse_mass / current_target_mass remains 0.05 at each cycle.
```

Artifact refs:

```text
13E.1 runner manifest:
  outputs/p29/step13e1-fixed-absolute-chain-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701_r2/p29_step13e_checkpoint_chain_manifest_v1.json

13E.2 runner manifest:
  outputs/p29/step13e2-relative-mass-chain-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json
```

Infrastructure note:

```text
The first 13E.1 attempt failed because the wrapper tried to write checkpoint
roles S2/S3, while 29C only allows S0, S1, and declared_checkpoint. This was a
runner-contract bug, not experimental evidence. The successful 13E.1 rerun is
the `_r2` output root and uses declared_checkpoint for later chain checkpoints.
```

Measured outcome - 13E.1 fixed absolute:

```text
S0-S1:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted: -0.13904604455224723
  target_minus_max_active_null: -0.009607987651049532

S1-S2:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted: -0.038955846618009105
  target_minus_max_active_null: -0.03895583732182095

S2-S3:
  G3: emitted
  G4: emitted
  target_minus_shifted: +4.029725789515439
  target_minus_max_active_null: +4.029727348712506

S0-S3:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted: +0.0009323781548269405
  target_minus_max_active_null: +0.0008490731272395857
```

Input-ratio audit - 13E.1 fixed absolute:

```text
P@S0:
  pulse_mass / target_mass = 0.05

P@S1:
  pulse_mass / target_mass = 27.202587523190108

P@S2:
  pulse_mass / target_mass = 7.871608942817283

P@S3:
  pulse_mass / target_mass = 260.6728235985027
```

Measured outcome - 13E.2 relative mass:

```text
S0-S1:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted: -0.13843137232876157
  target_minus_max_active_null: -0.009293023989780158

S1-S2:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted: -0.00025588138104681857
  target_minus_max_active_null: -0.00025587306203411764

S2-S3:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted: -0.0027723468868977585
  target_minus_max_active_null: -0.0027711980955108517

S0-S3:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted: +0.00008377423132943651
  target_minus_max_active_null: +0.0000033503865066730754
```

Input-ratio audit - 13E.2 relative mass:

```text
P@S0:
  pulse_mass / target_mass = 0.05

P@S1:
  pulse_mass / target_mass = 0.05

P@S2:
  pulse_mass / target_mass = 0.05

P@S3:
  pulse_mass / target_mass = 0.05
```

Observation:

```text
The fixed-absolute chain produces a strong late S2-S3 G3/G4 emission, but the
matched relative-mass control erases the signal. The fixed-absolute chain also
shows extreme pulse-to-current-target-mass amplification after the first cycle.
```

Mechanism status:

```text
The S2-S3 fixed-absolute G3/G4 emission is currently unclassified. The
relative-mass control blocks learning promotion, but it does not by itself
explain the mechanism. Competing hypotheses include depletion/input
amplification, substrate susceptibility, destabilization or scarring,
geometry-mediated response shift, and run-specific anomaly.
```

Unsupported speculation:

```text
Do not call the fixed-absolute S2-S3 signal learning.
Do not call it active-null-replicated candidate geometric learning.
Do not treat 13E.1 fixed-absolute success as evidence unless it survives
the relative-mass control or a later depletion-controlled variant.
```

Decision:

```text
13E.2 is mandatory for future repeated-engagement claims. 13E.1 remains useful
as a same-absolute-stimulus stress test, but it cannot promote G4-like learning
language when the relative-mass control removes the signal.
```

### Entry 005 - Step 13C.1 Axis-Ramp Directional Micro-Panel

Date:

```text
2026-05-14
```

Design intent:

```text
Test whether a directionally structured positive pulse along the certified
east-organelle axis changes G3/G4 outcomes more effectively than uniform or
curvature-strength-weighted mass addition.
```

Matched row:

```text
target:
  east_organelle_pressure_baffle

seed:
  2701

pulse_fraction:
  0.05

pulse_profile:
  axis_ramp_load

axis:
  source_defined_geometry, inherited from east_organelle_moderate_membrane
  orientation_deg = 12.0

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3
```

Artifact refs:

```text
13C.1 one-shot runner manifest:
  outputs/p29/step13c1-axis-ramp-v1/axis_ramp__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step7_replay_harness_manifest_v1.json

13E.1 axis-ramp fixed-absolute manifest:
  outputs/p29/step13e1-fixed-absolute-chain-v1/axis_ramp__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json

13E.2 axis-ramp relative-mass manifest:
  outputs/p29/step13e2-relative-mass-chain-v1/axis_ramp__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json
```

Measured outcome - 13C.1 one-shot:

```text
G3: failed_margin
G4: failed_margin
target_minus_shifted: -0.14155642584852157
target_minus_max_active_null: -0.011093595249620725
target_C_response_delta: 1.009746506867111
```

Measured outcome - 13E.1 fixed absolute:

```text
S0-S1:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -19.671890044413676
  target_minus_max_active_null_min: -0.017463093294008747

S1-S2:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -0.04409899461372302
  target_minus_max_active_null_min: -0.04409898544853341

S2-S3:
  G3: emitted
  G4: emitted
  target_minus_shifted_min: +1.8519147767004251
  target_minus_max_active_null_min: +1.8519160817540938

S0-S3:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: +0.0007769661489733792
  target_minus_max_active_null_min: +0.0002675108950040972
```

Measured outcome - 13E.2 relative mass:

```text
S0-S1:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -19.631975664832314
  target_minus_max_active_null_min: -0.016078988567604036

S1-S2:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -0.000307209807399178
  target_minus_max_active_null_min: -0.00030719785123733967

S2-S3:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -0.0020757791137713255
  target_minus_max_active_null_min: -0.0020744586431812317

S0-S3:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: +0.00008379954748893859
  target_minus_max_active_null_min: +0.000003298532945561483
```

Input-mass audit:

```text
13E.1 fixed absolute:
  P@S0 net pulse mass: 38.64005661010742
  P@S1 net pulse mass: 38.64005661010742
  P@S2 net pulse mass: 38.64005661010742
  P@S3 net pulse mass: 38.64005661010742

13E.2 relative mass:
  P@S0 net pulse mass: 38.64005661010742
  P@S1 net pulse mass: 0.07171371579170227
  P@S2 net pulse mass: 0.24751904606819153
  P@S3 net pulse mass: 0.0018131856340914965
```

Observation:

```text
The axis-ramp one-shot pulse fails G3/G4. The fixed-absolute repeated chain
again produces a late S2-S3 G3/G4 emission, but the matched relative-mass chain
does not emit G3/G4 at any pair.
```

Mechanism status:

```text
The axis-ramp result repeats the fixed-vs-relative split from the
curvature-weighted row. The late fixed-absolute emission remains unclassified:
it may reflect depletion/input amplification, substrate susceptibility,
destabilization or scarring, geometry-mediated response shift, or a run-specific
anomaly. The relative-mass schedule removes the late G3/G4 signal and therefore
blocks promotion, but it does not close the mechanism question.
```

Unsupported speculation:

```text
Do not call the axis-ramp S2-S3 fixed-absolute emission candidate learning.
Do not claim that aligning the pulse with the certified axis reinforces the
geometry unless the result survives relative-mass or later depletion-controlled
comparison.
```

Decision:

```text
Run the 13C.2 signed/near-zero-net dipole micro-panel next. It is the more
invasive 13C variant and tests whether inlet/outlet-shaped redistribution,
rather than net mass addition, changes the G3/G4 result.
```

### Entry 006 - Step 13C.2 Signed Dipole Micro-Panel

Date:

```text
2026-05-14
```

Design intent:

```text
Test whether an inlet/outlet shaped, near-zero-net redistribution pulse changes
G3/G4 outcomes more effectively than positive mass-loading pulses.
```

Matched row:

```text
target:
  east_organelle_pressure_baffle

seed:
  2701

pulse_fraction:
  0.05

pulse_profile:
  mass_redistribution_dipole

axis:
  source_defined_geometry, inherited from east_organelle_moderate_membrane
  orientation_deg = 12.0

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3
```

Artifact refs:

```text
13C.2 one-shot runner manifest:
  outputs/p29/step13c2-dipole-v1/dipole__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step7_replay_harness_manifest_v1.json

13E.1 dipole fixed-absolute manifest:
  outputs/p29/step13e1-fixed-absolute-chain-v1/dipole__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json

13E.2 dipole relative-mass manifest:
  outputs/p29/step13e2-relative-mass-chain-v1/dipole__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json
```

Measured outcome - 13C.2 one-shot:

```text
G3 emitted count: 0
G4 emitted count: 0

east_organelle_pressure_baffle:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted: -0.13900981464370243
  target_minus_max_active_null: -0.011754679407871782
  target_C_response_delta: 1.0090146172160657

east_organelle_moderate_membrane:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted: -19.712132885833643
  target_minus_max_active_null: -0.017141790604652263
  target_C_response_delta: 1.0036275060192852
```

One-shot dipole audit:

```text
positive mass: +38.64005661010742
negative mass: -38.64005661010742
net mass: -0.000000476837158203125
negative_delta_safety_scale: 1.0
```

Measured outcome - 13E.1 fixed absolute:

```text
S0-S1:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -19.712132885833643
  target_minus_max_active_null_min: -0.017141790604652263

S1-S2:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -0.042385521406868576
  target_minus_max_active_null_min: -0.04238551228712417

S2-S3:
  G3: emitted
  G4: emitted
  target_minus_shifted_min: +1.958108787483759
  target_minus_max_active_null_min: +1.9581104729282126

S0-S3:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: +0.0008596616662097656
  target_minus_max_active_null_min: +0.0007787825845864127
```

Dipole clipping audit - 13E.1 fixed absolute:

```text
P@S0:
  positive mass: +38.64005661010742
  negative mass: -38.64005661010742
  net mass: -0.000000476837158203125
  negative_delta_safety_scale: 1.0

P@S1:
  positive mass: +38.64005661010742
  negative mass: -0.30508702993392944
  net mass: +38.33496856689453
  negative_delta_safety_scale: 0.007895614951848984

P@S2:
  positive mass: +38.64005661010742
  negative mass: -1.059625267982483
  net mass: +37.5804328918457
  negative_delta_safety_scale: 0.02742297388613224

P@S3:
  positive mass: +38.64005661010742
  negative mass: -0.0035785152576863766
  net mass: +38.636478424072266
  negative_delta_safety_scale: 0.0000926115462789312
```

Measured outcome - 13E.2 relative mass:

```text
S0-S1:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -19.67133191853856
  target_minus_max_active_null_min: -0.01570392918577812

S1-S2:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -0.00007909136180195286
  target_minus_max_active_null_min: -0.00007908269745904306

S2-S3:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: -0.0014990946134457728
  target_minus_max_active_null_min: -0.0014965060640146355

S0-S3:
  G3: failed_margin
  G4: failed_margin
  target_minus_shifted_min: +0.00008292366514284222
  target_minus_max_active_null_min: +0.00000410752563195782
```

Dipole audit - 13E.2 relative mass:

```text
P@S0:
  positive mass: +38.64005661010742
  negative mass: -38.64005661010742
  net mass: -0.000000476837158203125
  negative_delta_safety_scale: 1.0

P@S1:
  positive mass: +0.07124710083007812
  negative mass: -0.07124710083007812
  net mass: 0.0
  negative_delta_safety_scale: 1.0

P@S2:
  positive mass: +0.24675068259239197
  negative mass: -0.24675068259239197
  net mass: 0.0
  negative_delta_safety_scale: 1.0

P@S3:
  positive mass: +0.0017797144828364253
  negative mass: -0.0017797145992517471
  net mass: 0.0
  negative_delta_safety_scale: 1.0
```

Observation:

```text
The one-shot dipole fails G3/G4. The fixed-absolute repeated dipole again emits
late S2-S3 G3/G4, while the matched relative-mass dipole emits no G3/G4.

However, the fixed-absolute dipole is only a true near-zero-net dipole at S0.
After S0, negative-lobe safety clipping leaves too little removable C in the
outlet lobe, so the nominal dipole becomes effectively net-positive.
```

Mechanism status:

```text
The dipole result strengthens the need for Step 14. It reproduces the
fixed-absolute late-effect pattern, but also shows that repeated signed pulses
can change effective class as C redistributes. The late S2-S3 fixed-absolute
effect remains unclassified and must be analyzed through field comparison,
C-mass trajectories, geometry/readback persistence, active-null trajectories,
and dipole clipping.
```

Unsupported speculation:

```text
Do not call the fixed-absolute dipole S2-S3 result candidate learning.
Do not call the repeated dipole zero-net after S0.
Do not claim redistribution reinforcement until the clipping and field
trajectory are explained.
```

Decision:

```text
Proceed to Step 14 before broadening P29 runs. Step 14 should compare S0/S1/S2/S3
fields and readbacks across curvature-weighted, axis-ramp, and dipole panels,
with special attention to persistent geometry with depleted coherence and
negative-lobe clipping.
```

### Entry 007 - Step 14 Fixed-Absolute Late-Effect Decomposition

Date:

```text
2026-05-14
```

Design intent:

```text
Decompose the repeated fixed-absolute late G3/G4 emissions before broadening the
Paper-29 experiment matrix.
```

Artifact refs:

```text
Step 14 JSON:
  outputs/p29/step14-late-effect-decomposition-v1/p29_step14_late_effect_decomposition_summary_v1.json

Step 14 markdown:
  outputs/p29/step14-late-effect-decomposition-v1/p29_step14_late_effect_decomposition.md

Analyzer:
  experiments/scripts/p29_build_step14_late_effect_decomposition.py
```

Verdict:

```text
fixed_absolute_late_effect_replicates_relative_mass_blocks_promotion
```

Measured outcome:

```text
Fixed-absolute late S2-S3 G4 chains:
  3 / 3

Relative-mass late S2-S3 G4 chains:
  0 / 3

Candidate geometric learning emitted:
  false
```

Target-mass depletion proxy:

```text
curvature_strength_weighted_load:
  fixed S1/S0 target mass:    0.00183806
  fixed S3/S0 target mass:    0.000191811
  relative S1/S0 target mass: 0.00183806
  relative S3/S0 target mass: 0.0000451558

axis_ramp_load:
  fixed S1/S0 target mass:    0.00185594
  fixed S3/S0 target mass:    0.000242472
  relative S1/S0 target mass: 0.00185594
  relative S3/S0 target mass: 0.0000469250

mass_redistribution_dipole:
  fixed S1/S0 target mass:    0.00184387
  fixed S3/S0 target mass:    0.000274030
  relative S1/S0 target mass: 0.00184387
  relative S3/S0 target mass: 0.0000460588
```

High-C pocket proxy:

```text
In fixed-absolute chains, the fraction of target mass in the fixed S0 top-C
pocket rises by S3:

curvature_strength_weighted_load:
  S3 fixed-pocket fraction: 0.255727

axis_ramp_load:
  S3 fixed-pocket fraction: 0.190046

mass_redistribution_dipole:
  S3 fixed-pocket fraction: 0.185856

In relative-mass chains, S3 fixed-pocket fractions stay near the original
top-pocket fraction:

curvature_strength_weighted_load:
  S3 fixed-pocket fraction: 0.104447

axis_ramp_load:
  S3 fixed-pocket fraction: 0.102917

mass_redistribution_dipole:
  S3 fixed-pocket fraction: 0.103306
```

Dipole clipping:

```text
13E.1 fixed absolute:
  min negative-lobe safety scale after S0: 0.0000926115
  clipping detected: true

13E.2 relative mass:
  min negative-lobe safety scale after S0: 1.0
  clipping detected: false
```

Mechanism status:

```text
unclassified_fixed_absolute_late_effect
```

Interpretation:

```text
Step 14 supports the persistent-geometry / depleted-coherence hypothesis as a
live hypothesis, not a closed mechanism. The target mask loses almost all C mass
after the first exposure across all profiles, while fixed-absolute chains later
show G3/G4 and relative-mass chains do not.

The high-C pocket proxy suggests that fixed-absolute chains can concentrate a
larger fraction of the remaining target C into a small S0-derived high-C pocket
by S3. This is compatible with coherence redistribution or basin-bottom
concentration, but it is not yet proof of geometry-mediated learning.
```

Blocked claims:

```text
candidate_geometric_learning_from_fixed_absolute_late_effect
normalized_dose_aftereffect
zero_net_repeated_dipole_after_S0
mechanism_classification_without_field_readback_followup
cognitive_or_semantic_learning
```

Decision:

```text
Do not broaden the P29 run matrix yet. The next branch should directly compare
field/readback maps and active-null trajectories for the fixed-absolute late
effect, especially target-mask depletion, high-C pocket concentration, rb-term
persistence, and dipole clipping.
```

### Entry 008 - Step 15 Field/Readback Follow-Up

Date:

```text
2026-05-14
```

Design intent:

```text
Test whether the Step-14 fixed-absolute late effect has field/readback support
consistent with fixed-absolute susceptibility and persistent geometry with
depleted coherence.
```

Artifact refs:

```text
Step 15 JSON:
  outputs/p29/step15-field-readback-followup-v1/p29_step15_field_readback_followup_summary_v1.json

Step 15 markdown:
  outputs/p29/step15-field-readback-followup-v1/p29_step15_field_readback_followup.md

Analyzer:
  experiments/scripts/p29_build_step15_field_readback_followup.py
```

Verdict:

```text
fixed_absolute_susceptibility_and_depleted_coherence_supported_non_promoting
```

Measured outcome:

```text
fixed late G4 profiles:
  3 / 3

relative late G4 profiles:
  0 / 3

S1 target depletion below 1% of S0:
  true for all tested profiles

S3 fixed-pocket fraction exceeds matched relative schedule:
  true for all tested profiles
```

Paired fixed-vs-relative summary:

```text
axis_ramp_load:
  fixed late G4: true
  relative late G4: false
  S3 fixed/relative target mass: 5.16723
  S3 fixed pocket fraction: 0.190046
  S3 relative pocket fraction: 0.102917
  late delta fixed-relative: +2.31685

curvature_strength_weighted_load:
  fixed late G4: true
  relative late G4: false
  S3 fixed/relative target mass: 4.24777
  S3 fixed pocket fraction: 0.255727
  S3 relative pocket fraction: 0.104447
  late delta fixed-relative: +2.34307

mass_redistribution_dipole:
  fixed late G4: true
  relative late G4: false
  S3 fixed/relative target mass: 5.94956
  S3 fixed pocket fraction: 0.185856
  S3 relative pocket fraction: 0.103306
  late delta fixed-relative: +4.69331
```

Readback/context result:

```text
At late stages P@S2/P@S3, fixed-absolute schedules retain much larger target
C-field final mean and rb-term final mean than their matched relative schedules.
The rb ratios are very large because relative schedules drive rb-term means close
to zero, so this is evidence for schedule-dependent readback divergence, not a
standalone geometry-learning claim.
```

Dipole class drift:

```text
fixed-absolute dipole:
  clipped after S0
  becomes effectively net-positive under depleted outlet C

relative-mass dipole:
  remains zero-net after S0
  no negative-lobe clipping detected
```

Mechanism support:

```text
fixed_absolute_susceptibility_supported
persistent_geometry_depleted_coherence_supported_as_hypothesis
signed_pulse_class_changes_under_fixed_absolute_depletion
```

Blocked claims:

```text
candidate_geometric_learning
normalized_dose_aftereffect
zero_net_repeated_dipole_after_S0
closed_mechanism_classification
cognitive_or_semantic_learning
```

Decision:

```text
Step 15 supports the next branch:

  basin_pocket_vs_authored_mask_perturbation_or_map_inspection_before_broadening

The immediate question is whether the basin/high-C pocket should be perturbed
separately from the authored/qualified target mask.
```

### Entry 009 - Step 16 Basin-Pocket Map Inspection

Date:

```text
2026-05-14
```

Design intent:

```text
Determine whether the high-C pocket inside the authored target is separable and
strong enough to justify a controlled pocket-vs-authored-mask perturbation.
```

Artifact refs:

```text
Step 16 JSON:
  outputs/p29/step16-basin-pocket-map-inspection-v1/p29_step16_basin_pocket_map_inspection_summary_v1.json

Step 16 markdown:
  outputs/p29/step16-basin-pocket-map-inspection-v1/p29_step16_basin_pocket_map_inspection.md

Pocket masks:
  outputs/p29/step16-basin-pocket-map-inspection-v1/masks/*.npz

Analyzer:
  experiments/scripts/p29_build_step16_basin_pocket_map_inspection.py
```

Verdict:

```text
basin_pocket_target_ready_non_promoting
```

Measured outcome:

```text
axis_ramp_load:
  fixed S3 pocket fraction: 0.212430
  relative S3 pocket fraction: 0.103632
  fixed-relative: +0.108798
  fixed target-minus-active pocket fraction: +0.111489

curvature_strength_weighted_load:
  fixed S3 pocket fraction: 0.370473
  relative S3 pocket fraction: 0.107510
  fixed-relative: +0.262964
  fixed target-minus-active pocket fraction: +0.270361

mass_redistribution_dipole:
  fixed S3 pocket fraction: 0.348954
  relative S3 pocket fraction: 0.110624
  fixed-relative: +0.238330
  fixed target-minus-active pocket fraction: +0.248842
```

Interpretation:

```text
The fixed-absolute S3 high-C pocket is stronger than the matched relative-mass
pocket across all tested profiles, and active-null pockets are not competitive
under the declared pocket-concentration metric. This authorizes a controlled
pocket-vs-authored-mask perturbation, but it does not emit G-rung evidence or a
candidate learning claim.
```

Blocked claims:

```text
candidate_geometric_learning_from_map_inspection
basin_pocket_learning_claim_without_perturbation
mechanism_closure_without_pocket_vs_mask_run
cognitive_or_semantic_learning
```

Decision:

```text
Proceed to Step 17: controlled basin-pocket vs authored-mask micro-panel.
Use the strongest pocket first:

  curvature_strength_weighted_load
  13E.1_fixed_absolute
  S3 dynamic top-10 pocket
  east_organelle_pressure_baffle
```

### Entry 010 - Step 17 Controlled Basin-Pocket vs Authored-Mask Micro-Panel

Date:

```text
2026-05-14
```

Design intent:

```text
Test whether the Step-16 high-C basin pocket behaves differently from the full
authored/qualified target mask under the same source state and same fixed pulse
mass.
```

Artifact refs:

```text
Pocket row manifest:
  outputs/p29/step17-basin-pocket-micro-panel-v1/pocket_curvature_fixedS3_top10__seed2701/p29_step7_replay_harness_manifest_v1.json

Authored-mask row manifest:
  outputs/p29/step17-basin-pocket-micro-panel-v1/authored_mask_curvature_fixedS3__seed2701/p29_step7_replay_harness_manifest_v1.json

Step 17 summary:
  outputs/p29/step17-basin-pocket-micro-panel-v1/p29_step17_basin_pocket_micro_panel_summary_v1.json

Step 17 markdown:
  outputs/p29/step17-basin-pocket-micro-panel-v1/p29_step17_basin_pocket_micro_panel.md

Summary builder:
  experiments/scripts/p29_build_step17_basin_pocket_micro_panel_summary.py
```

Matched source:

```text
source state:
  S3 checkpoint from curvature_strength_weighted_load / 13E.1_fixed_absolute

fixed pulse mass:
  38.64005737304688

perturbation profile:
  uniform_region_load

comparison:
  basin_pocket = Step-16 S3 dynamic top-10 pocket mask
  authored_mask = full east_organelle_pressure_baffle mask
```

Verdict:

```text
basin_pocket_outperforms_authored_mask_non_promoting
```

Measured outcome:

```text
basin_pocket / east_organelle_pressure_baffle:
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.458435
  target_minus_active: +0.221629
  target_minus_shifted: +0.217841

authored_mask / east_organelle_pressure_baffle:
  G3: failed_margin
  G4: failed_margin
  target_C_response_delta: 0.140165
  target_minus_active: -0.359226
  target_minus_shifted: -0.258065

basin_pocket / east_organelle_moderate_membrane:
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.587138
  target_minus_active: +0.350332
  target_minus_shifted: +0.350307

authored_mask / east_organelle_moderate_membrane:
  G3: failed_margin
  G4: failed_margin
  target_C_response_delta: 0.245392
  target_minus_active: -0.254000
  target_minus_shifted: -0.253225
```

Interpretation:

```text
The high-C basin pocket is not just a passive subset of the authored target
mask. From the same S3 substrate and with the same fixed pulse mass, perturbing
the pocket produces G3/G4 emission while perturbing the full authored mask does
not.
```

Paper-level meaning:

```text
The current Paper-29 understanding is that the relevant aftereffect target may
not be the authored region as a whole. The authored region can persist as a
geometric scaffold while coherence becomes concentrated into a smaller basin
pocket. In that case, the basin pocket is the behaviorally responsive structure:
it can emit region-specific and active-null-replicated response under the same
source state and pulse mass where the full authored mask does not.

This is consistent with the observed field phenomenology, but remains a first
observation. It is a hypothesis about where Paper-29 aftereffects live, not a
promoted mechanism or learning claim. It requires replication across another
seed, source pocket, or active-null pocket before candidate geometric learning
language is allowed.
```

Boundary:

```text
This is a single-seed, engineered-pocket, fixed-absolute result. It is strong
enough to justify replication, but not enough to emit candidate geometric
learning or close the mechanism.
```

Blocked claims:

```text
candidate_geometric_learning_from_single_pocket_micro_panel
mechanism_closure_from_single_seed
cognitive_or_semantic_learning
```

Decision:

```text
Replicate Step 17 before broadening claims:
  another seed,
  another source pocket,
  or an active-null pocket control.
```

### Entry 011 - Step 18 Seed-2702 Basin-Pocket Replication

Date:

```text
2026-05-14
```

Design intent:

```text
Replicate the Step-17 basin-pocket vs authored-mask contrast on a second seed
using the same source family, envelope, target, pulse profile, and fixed pulse
mass policy.
```

Artifact refs:

```text
Fixed chain:
  outputs/p29/step18-seed-replication-v1/seed2702/13e1_curvature_fixed/p29_step13e_checkpoint_chain_manifest_v1.json

Pocket map:
  outputs/p29/step18-seed-replication-v1/seed2702/step16-pocket-map/p29_step16_basin_pocket_map_inspection_summary_v1.json

Pocket row manifest:
  outputs/p29/step18-seed-replication-v1/seed2702/pocket_curvature_fixedS3_top10/p29_step7_replay_harness_manifest_v1.json

Authored-mask row manifest:
  outputs/p29/step18-seed-replication-v1/seed2702/authored_mask_curvature_fixedS3/p29_step7_replay_harness_manifest_v1.json

Replication summary:
  outputs/p29/step18-seed-replication-v1/seed2702/p29_step18_seed2702_pocket_vs_authored_summary_v1.json
```

Matched source:

```text
source state:
  seed-2702 S3 checkpoint from curvature_strength_weighted_load /
  13E.1_fixed_absolute

fixed pulse mass:
  38.64005737304688

perturbation profile:
  uniform_region_load

target-object comparison:
  evolved_pocket = Step-16 seed-2702 S3 dynamic top-10 pocket mask
  authored_target = full east_organelle_pressure_baffle source-defined mask
```

Verdict:

```text
basin_pocket_outperforms_authored_mask_non_promoting
```

Measured outcome:

```text
evolved_pocket / east_organelle_pressure_baffle:
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.519118
  target_minus_active: +0.273047
  target_minus_shifted: +0.269295

authored_target / east_organelle_pressure_baffle:
  G3: failed_margin
  G4: failed_margin
  target_C_response_delta: 0.148681
  target_minus_active: -0.360260
  target_minus_shifted: -0.283382

evolved_pocket / east_organelle_moderate_membrane:
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.607572
  target_minus_active: +0.361501
  target_minus_shifted: +0.361476

authored_target / east_organelle_moderate_membrane:
  G3: failed_margin
  G4: failed_margin
  target_C_response_delta: 0.266863
  target_minus_active: -0.242078
  target_minus_shifted: -0.241688
```

Interpretation:

```text
The second-seed replication preserves the Step-17 contrast: the evolved
high-C pocket behaves as the responsive aftereffect target, while the authored
target mask remains active but does not beat active-null controls.
```

Boundary:

```text
This strengthens the pocket-specific aftereffect hypothesis from single-seed to
two-seed support, but it remains non-promoting. Candidate geometric learning is
still blocked until the pocket result is tested against active-null pockets and
broader source/pocket variation.
```

Decision:

```text
Next replication should add active-null pocket controls or a different source
pocket, rather than only repeating authored-target comparisons.
```

### Entry 012 - Step 19 Active-Null Pocket Control

Date:

```text
2026-05-14
```

Design intent:

```text
Test whether the seed-2702 evolved-pocket G4 result is specific to the evolved
east pocket, or whether perturbing comparable active-null pockets can reproduce
the same active-null-replicated aftereffect signal.
```

Artifact refs:

```text
West active-null pocket manifest:
  outputs/p29/step18-seed-replication-v1/seed2702/active_null_pocket_west_pressure/p29_step7_replay_harness_manifest_v1.json

South active-null pocket manifest:
  outputs/p29/step18-seed-replication-v1/seed2702/active_null_pocket_south_pressure/p29_step7_replay_harness_manifest_v1.json

Control summary:
  outputs/p29/step18-seed-replication-v1/seed2702/p29_step19_active_null_pocket_control_summary_v1.json
```

Matched source:

```text
source state:
  seed-2702 S3 checkpoint from curvature_strength_weighted_load /
  13E.1_fixed_absolute

fixed pulse mass:
  38.64005737304688

target objects:
  evolved_pocket:
    east_organelle_pressure_baffle S3 top-10 C pocket

  active_null_pocket_west:
    west_organelle_pressure_baffle S3 top-10 C pocket

  active_null_pocket_south:
    south_organelle_pressure_baffle S3 top-10 C pocket
```

Verdict:

```text
active_null_pocket_controls_block_broad_pocket_promotion_but_support_specificity
```

Measured outcome:

```text
evolved_pocket / east_organelle_pressure_baffle:
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.519118
  target_minus_active: +0.273047

active_null_pocket_west / east_organelle_pressure_baffle:
  G3: emitted
  G4: failed_margin
  target_C_response_delta: 0.671273
  target_minus_active: +0.013368

active_null_pocket_south / east_organelle_pressure_baffle:
  G3: emitted
  G4: failed_margin
  target_C_response_delta: 0.670914
  target_minus_active: -1.005239

evolved_pocket / east_organelle_moderate_membrane:
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.607572
  target_minus_active: +0.361501

active_null_pocket_west / east_organelle_moderate_membrane:
  G3: emitted
  G4: failed_margin
  target_C_response_delta: 0.609315
  target_minus_active: -0.048591

active_null_pocket_south / east_organelle_moderate_membrane:
  G3: emitted
  G4: failed_margin
  target_C_response_delta: 0.611587
  target_minus_active: -1.064566
```

Interpretation:

```text
Active-null pockets are not inert. Perturbing them can produce regional G3
response in the east target regions. However, they do not emit G4 because active
competing regions respond too strongly or the target-active margin is below the
declared threshold.

This separates regional responsiveness from active-null-replicated specificity.
The evolved east pocket remains the only tested pocket object in seed 2702 that
emits G4 under this control set.
```

Boundary:

```text
This supports the evolved-pocket specificity boundary but still does not emit
candidate geometric learning. The result is two-seed plus active-null-pocket
control support, not a broad pocket-learning claim or mechanism closure.
```

Decision:

```text
Next useful branch:
  test a different source pocket or add another seed with the same active-null
  pocket control, rather than broadening to candidate learning language now.
```

### Entry 013 - Handoff After Step 19

Date:

```text
2026-05-14
```

Handoff artifact:

```text
experiments/papers/29E-LearningAftereffectHandoff.md
```

Decision:

```text
Stop expansion here and resume with a seed-2703 support run before attempting
G5/G6.
```

Next start point:

```text
outputs/p29/step20-evolved-pocket-support-v1/seed2703
```

Run order:

```text
1. 13E.1 fixed-absolute chain for seed 2703.
2. S3 top-10 C evolved-pocket extraction.
3. Evolved-pocket replay row.
4. Authored-target replay comparator.
5. West/south active-null-pocket replay controls.
6. Step 8-11 analyzers on every row.
```

Gate before G5/G6:

```text
Do not move to G5/G6 unless the evolved pocket emits G4 under active-null-pocket
controls. G5/G6 should be tested only on G4-positive evolved-pocket rows, not
on authored masks or active-null pockets that fail G4.
```

### Entry 014 - Step 20 Seed-2703 Evolved-Pocket Support

Date:

```text
2026-05-18
```

Artifact refs:

```text
Root:
  outputs/p29/step20-evolved-pocket-support-v1/seed2703

Summary:
  outputs/p29/step20-evolved-pocket-support-v1/seed2703/p29_step20_seed2703_evolved_pocket_support_summary_v1.json
  outputs/p29/step20-evolved-pocket-support-v1/seed2703/p29_step20_seed2703_evolved_pocket_support_summary_v1.md
```

Verdict:

```text
seed2703_evolved_pocket_specificity_replicated_against_authored_and_active_null_pockets
```

Measured outcome:

```text
evolved_pocket / east_organelle_pressure_baffle:
  G3 emitted
  G4 emitted
  target_C_response_delta 0.953090
  target_minus_active +0.699894

evolved_pocket / east_organelle_moderate_membrane:
  G3 emitted
  G4 emitted
  target_C_response_delta 0.846277
  target_minus_active +0.593080

authored_target:
  G3/G4 failed for both target regions.

active_null_pocket_west:
  G3 emitted for both target regions;
  G4 failed for both target regions.

active_null_pocket_south:
  G3 emitted for both target regions;
  G4 failed for both target regions.
```

Interpretation:

```text
Seed 2703 confirms the Step 17/18/19 pattern. The evolved high-C S3 pocket is
not equivalent to the full authored mask and is not reproduced by active-null
pockets. Active-null pockets can be regionally responsive, but they do not pass
the active-null-replicated G4 margin.
```

Boundary:

```text
This is three-seed evolved-pocket specificity support, not candidate geometric
learning closure. G5/G6 remain unclaimed until run on G4-positive evolved-pocket
rows with the declared persistence/retuning gates.
```

Decision:

```text
P29 can now either:
  1. move to G5/G6 only on G4-positive evolved-pocket rows, or
  2. run Step 20B different-pocket-source support, starting with
     east_organelle_moderate_membrane.
```

### Entry 015 - Step 21 Evolved-Pocket G5/G6 Synthesis

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step21-evolved-pocket-g5-g6-synthesis-v1/p29_step21_evolved_pocket_g5_g6_synthesis_summary_v1.json
  outputs/p29/step21-evolved-pocket-g5-g6-synthesis-v1/p29_step21_evolved_pocket_g5_g6_synthesis_summary_v1.md

Builder:
  experiments/scripts/p29_build_step21_evolved_pocket_g5_g6_synthesis.py
```

Verdict:

```text
evolved_pocket_G5_G6_support_depth_retuning_replicated_non_promoting
```

Measured outcome:

```text
pressure_baffle:
  G5/G6: 3/3
  persistence_proxy_min: 1.000000
  target_active_min: +0.221629
  target_active_mean: +0.398190

moderate_membrane:
  G5/G6: 3/3
  persistence_proxy_min: 1.000000
  target_active_min: +0.350332
  target_active_mean: +0.434971
```

Interpretation:

```text
The G4-positive evolved-pocket rows now support bounded G5/G6 diagnostics:
persistence proxy is full and support-depth / active-null-specific retuning is
strong-positive across all three seeds and both east-organelle target regions.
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

Boundary:

```text
This does not close the mechanism. Flux-response and operator-retuning classes
remain mixed_or_neutral, so G6 is specifically support-depth / active-null
specific retuning. Candidate geometric learning language remains blocked unless
the next paper decision explicitly accepts this bounded diagnostic state as
sufficient.
```

### Entry 016 - Step 20B Different Pocket-Source Probe

Date:

```text
2026-05-18
```

Artifact refs:

```text
Root:
  outputs/p29/step20b-different-pocket-source-v1/seed2703

Summary:
  outputs/p29/step20b-different-pocket-source-v1/seed2703/p29_step20b_moderate_membrane_pocket_source_summary_v1.json
  outputs/p29/step20b-different-pocket-source-v1/seed2703/p29_step20b_moderate_membrane_pocket_source_summary_v1.md
```

Verdict:

```text
different_pocket_source_moderate_membrane_replicates_evolved_pocket_specificity_single_seed
```

Measured outcome:

```text
moderate_evolved_pocket / east_organelle_moderate_membrane:
  G3 emitted
  G4 emitted
  target_C_response_delta 0.918466
  target_minus_active +0.686069

moderate_evolved_pocket / east_organelle_pressure_baffle:
  G3 emitted
  G4 emitted
  target_C_response_delta 0.721900
  target_minus_active +0.489504

moderate_authored_target:
  G3/G4 failed for both target regions.

moderate active-null pockets:
  G3 emitted for both target regions;
  G4 failed for both target regions.
```

Interpretation:

```text
The evolved-pocket specificity pattern transfers to a second source-pocket path
in seed 2703. This supports source-path generality within the east-organelle
stack, but only at single-seed strength for the moderate-membrane source.
```

Boundary:

```text
Do not treat Step 20B as cross-seed generality yet. It is a strong
single-seed different-source result. Candidate geometric learning and mechanism
closure remain blocked.
```

### Entry 017 - Step 23 Pocket Size and Selection-Bias Control

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step23-pocket-size-selection-bias-v1/seed2703/p29_step23_pocket_size_selection_bias_summary_v1.json
  outputs/p29/step23-pocket-size-selection-bias-v1/seed2703/p29_step23_pocket_size_selection_bias_summary_v1.md

Mask builder:
  experiments/scripts/p29_build_step23_same_area_control_masks.py
```

Verdict:

```text
same_area_authored_controls_emit_G4_blocks_unique_evolved_pocket_superiority
```

Measured outcome:

```text
same-area random authored controls:
  G4 emitted for all four target rows.

same-area low-C authored controls:
  G4 emitted for three of four target rows.

pressure_lowC_same_area / east_organelle_pressure_baffle:
  target-active margin +0.911443,
  stronger than pressure_evolved +0.699894.
```

Interpretation:

```text
The size/selection-bias concern is real. Same-area authored subregions can emit
G4, so the project must not claim unique evolved-pocket superiority. The
remaining positive boundary is that active-null pockets still fail G4, while
subregions inside the authored scaffold can pass.
```

Decision:

```text
Reframe current P29 result as authored-scaffold-internal localized geometric
aftereffect / susceptibility. Decompose high-C evolved pocket vs low-C
susceptibility vs random authored subregions before stronger learning language.
```

### Entry 018 - Step 24 Fingerprint-Compatible Continuation Probe

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step24-fingerprint-continuation-v1/seed2703/p29_step24_fingerprint_continuation_summary_v1.md

Mask builder:
  experiments/scripts/p29_build_step24_fingerprint_continuation_masks.py

Run roots:
  outputs/p29/step24-fingerprint-continuation-v1/seed2703/pressure_fingerprint_geometry_only
  outputs/p29/step24-fingerprint-continuation-v1/seed2703/pressure_fingerprint_geometry_times_laterC
  outputs/p29/step24-fingerprint-continuation-v1/seed2703/moderate_fingerprint_geometry_only
  outputs/p29/step24-fingerprint-continuation-v1/seed2703/moderate_fingerprint_geometry_times_laterC
```

Verdict:

```text
fingerprint_compatible_authored_scaffold_subregions_emit_G4_non_promoting
```

Measured outcome:

```text
All four fingerprint-compatible replay rows emitted G4.

pressure_fingerprint_geometry_only:
  pressure target-active margin +0.669611
  moderate target-active margin +0.845003

pressure_fingerprint_geometry_times_laterC:
  pressure target-active margin +0.745827
  moderate target-active margin +0.546235

moderate_fingerprint_geometry_only:
  moderate target-active margin +0.155314
  pressure target-active margin +0.382673

moderate_fingerprint_geometry_times_laterC:
  moderate target-active margin +0.637413
  pressure target-active margin +0.384635
```

Mask diagnostic:

```text
Geometry-only fingerprint masks had zero overlap with the high-C evolved pocket
but still emitted G4. Geometry-times-laterC masks partially overlapped the
high-C pocket and also emitted G4.
```

Interpretation:

```text
Step 24 strengthens the scaffold-internal susceptibility interpretation. It
does not restore unique evolved-pocket superiority. The positive object is now
better described as a fingerprint-compatible authored-scaffold susceptibility
field, not as persistence of one high-C pocket object.
```

Decision:

```text
Do not claim same-object persistence or unique evolved-pocket superiority.
Next branch should replicate the fingerprint-compatible result across seeds,
starting with pressure_fingerprint_geometry_only and
pressure_fingerprint_geometry_times_laterC.
```

### Entry 019 - Step 25 Cross-Seed Fingerprint-Compatible Replication

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step25-fingerprint-cross-seed-replication-v1/p29_step25_fingerprint_cross_seed_replication_summary_v1.md

Run roots:
  outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2701/pressure_fingerprint_geometry_only
  outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2701/pressure_fingerprint_geometry_times_laterC
  outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2702/pressure_fingerprint_geometry_only
  outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2702/pressure_fingerprint_geometry_times_laterC
```

Verdict:

```text
fingerprint_compatible_pressure_branch_replicates_across_seeds_non_promoting
```

Measured outcome:

```text
All four Step-25 primary rows emitted G4 for both target-region analyses.

pressure target row:
  seed2701 geometry_only margin +0.706814
  seed2701 geometry_times_laterC margin +0.634557
  seed2702 geometry_only margin +0.673272
  seed2702 geometry_times_laterC margin +0.875440

moderate target row:
  seed2701 geometry_only margin +0.750351
  seed2701 geometry_times_laterC margin +0.463432
  seed2702 geometry_only margin +0.918670
  seed2702 geometry_times_laterC margin +0.528154
```

Interpretation:

```text
The pressure-fingerprint branch now has cross-seed support when combined with
Step 24 seed2703. The result is stronger than the single-seed Step 24 finding,
but remains bounded: it supports authored-scaffold-internal localized geometric
susceptibility under active-null controls, not cognitive learning or
same-object persistence.
```

Decision:

```text
Treat pressure-fingerprint susceptibility as the strongest current P29 branch.
Next choose either moderate-source fingerprint replication or delayed-window /
decay / reversal testing on the pressure-fingerprint branch.
```

### Entry 020 - Step 26 Delayed-Window / Decay Probe

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step26-delayed-window-pressure-fingerprint-v1/p29_step26_delayed_window_probe_summary_v1.md
  outputs/p29/step26-delayed-window-pressure-fingerprint-v1/p29_step26_delayed_window_probe_summary_v1.json

Manifest:
  outputs/p29/step26-delayed-window-pressure-fingerprint-v1/p29_step26_delayed_window_probe_manifest_v1.json
```

Verdict:

```text
delayed_pressure_fingerprint_susceptibility_mixed_or_failed
```

Measured outcome:

```text
pressure target rows:
  G4 emitted 5 / 6 after delay600
  delayed margin min +0.046065
  delayed margin mean +0.077743
  delayed-minus-immediate mean -0.639843

geometry_only:
  pressure target G4 emitted 3 / 3 after delay600

geometry_times_laterC:
  pressure target G4 emitted 2 / 3 after delay600
```

Interpretation:

```text
The delay600 probe shows weak fixed-area survival with strong reduction. This
is useful temporal structure, but it is not enough to say that the same evolved
structure persisted or decayed.
```

Decision:

```text
Do not strengthen to candidate learning. Treat Step 26 as evidence for a
fixed-area delayed diagnostic. Before running a decay curve, test whether the
fixed masks remain valid delayed carriers of the same structure.
```

### Entry 021 - Step 27 Structure-Stability and Tracking Gate

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step27-structure-tracking-gate-v1/p29_step27_structure_tracking_gate_summary_v1.md
  outputs/p29/step27-structure-tracking-gate-v1/p29_step27_structure_tracking_gate_summary_v1.json
```

Verdict:

```text
fixed_mask_delay_claim_blocked_tracking_required
```

Measured outcome:

```text
rows: 6
fixed-mask delay interpretation allowed: 0
tracked best-match required: 6
trackable under best-match: 6
```

Observed stability failure:

```text
fixed mass retention ratio:
  approximately 0.066 to 0.122

fixed region mass retention ratio:
  approximately 0.077 to 0.080
```

Interpretation:

```text
The Step 26 delayed-window rows cannot be interpreted as same-object
persistence or same-object decay. The fixed mask is not a stable enough carrier
after delay600.

The result is not a dead end: every row remains trackable under a delayed
best-match policy. The correct next temporal test is tracked-mask delayed
replay, not another fixed-mask decay curve.
```

Decision:

```text
Downgrade Step 26 to fixed-area delayed replay diagnostic. Add Step 28 as a
tracked best-match delayed replay branch before any G5/G6 claim can be
considered.
```

### Entry 022 - Step 28 Tracked Best-Match Delayed Replay

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step28-tracked-best-match-delayed-replay-v1/p29_step28_tracked_delayed_replay_summary_v1.md
  outputs/p29/step28-tracked-best-match-delayed-replay-v1/p29_step28_tracked_delayed_replay_summary_v1.json

Manifest:
  outputs/p29/step28-tracked-best-match-delayed-replay-v1/p29_step28_tracked_delayed_replay_manifest_v1.json
```

Verdict:

```text
tracked_delayed_active_null_signal_with_shifted_null_conflict_non_promoting
```

Measured outcome:

```text
rows: 6
G4 emitted: 0
active-null margin pass: 3
tracked margin min +0.035815
tracked margin mean +0.065786

geometry_times_C_best:
  active-null margin pass 3 / 3
  tracked margin mean +0.091825

high_C_best:
  active-null margin pass 0 / 3
  tracked margin mean +0.039747
```

Interpretation:

```text
Tracked delayed replay recovers a consistent active-null margin signal for the
geometry-times-C compatible pocket, but the shifted/local null gate fails in
all rows. This blocks full G3/G4 promotion and all G5/G6 language.
```

Decision:

```text
Do not treat the tracked delayed branch as candidate geometric learning.
Investigate the shifted/local-null conflict before any G3/G4 or G5/G6 upgrade.
The next branch should audit whether the shifted null is sampling the same
basin/channel, a neighboring compatible pocket, or a downsampled-mask artifact.
```

### Entry 023 - Step 29 Shifted/Local-Null Audit

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step29-local-null-audit-v1/p29_step29_local_null_audit_summary_v1.md
  outputs/p29/step29-local-null-audit-v1/p29_step29_local_null_audit_summary_v1.json
```

Verdict:

```text
tracked_shifted_local_null_valid_target_margin_insufficient
```

Measured outcome:

```text
rows: 6
confounded shifted/local nulls: 0
valid but margin insufficient: 6
valid passing shifted/local nulls: 0
```

Interpretation:

```text
The Step-28 shifted/local-null conflict is not explained by obvious null
contamination. The shifted masks do not overlap delayed high-C or
geometry-times-C pockets, and their delayed-C context is weaker than the target
context. The target simply does not beat the local-null margin.
```

Decision:

```text
Keep Step 28 non-promoting. The delayed tracked branch is active-null-positive
for geometry-times-C pockets but local-null-blocked. Do not move to G5/G6 from
this branch unless a later target/null family passes both active-null and
shifted/local-null gates.
```

### Entry 024 - Step 30 Structured Aftereffect Target Search

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step30-structured-aftereffect-target-search-v1/p29_step30_structured_aftereffect_target_search_summary_v1.md
  outputs/p29/step30-structured-aftereffect-target-search-v1/p29_step30_structured_aftereffect_target_search_summary_v1.json
```

Verdict:

```text
structured_aftereffect_candidates_found_requires_rerun
```

Measured outcome:

```text
candidate rows: 30
structured candidates: 15
active-positive but local-blocked: 15
local-positive but active-blocked: 0
```

Top response-weighted discovery rows:

```text
seed2703 / geometry_times_C_best / response_top:
  target-minus-shifted +1.593155
  target-minus-active +1.712032

seed2701 / geometry_times_C_best / response_top:
  target-minus-shifted +1.541826
  target-minus-active +1.665213

seed2702 / geometry_times_C_best / response_top:
  target-minus-shifted +1.478708
  target-minus-active +1.595437
```

Preferred rerun family:

```text
response_times_affinity on geometry_times_C_best replay fields:
  seed2701 target-minus-shifted +1.182289, target-minus-active +1.331724
  seed2702 target-minus-shifted +0.980326, target-minus-active +1.096896
  seed2703 target-minus-shifted +0.911907, target-minus-active +1.042133
```

Interpretation:

```text
Step 30 supports the user's hypothesis that a more structured pocket can beat
nearby shifted nulls. The result is still discovery-only because candidates
were selected from the observed response field.
```

Decision:

```text
Do not promote G3/G4 from Step 30. Use Step 30 to choose a rerun target.
Prefer response_times_affinity over pure response_top because it includes a
structure term and is less purely outcome-selected.
```

### Entry 025 - Step 31 Structured Candidate Rerun

Date:

```text
2026-05-18
```

Artifact refs:

```text
Summary:
  outputs/p29/step31-structured-candidate-rerun-v1/p29_step31_structured_candidate_rerun_summary_v1.md
  outputs/p29/step31-structured-candidate-rerun-v1/p29_step31_structured_candidate_rerun_summary_v1.json
```

Verdict:

```text
structured_candidate_rerun_active_positive_local_null_blocked
```

Measured outcome:

```text
rows: 3
G3 emitted: 0
G4 emitted: 0
active-null margin pass: 3
target-minus-shifted min -1.243193
target-minus-active min +0.127093
```

Interpretation:

```text
The response_times_affinity candidate did not reproduce Step-30 local
specificity when used prospectively as the perturbation mask. It preserved
active-null separation but failed the local shifted-null gate in all seeds.
```

Decision:

```text
Do not continue this pressure-scaffold delayed branch toward G5/G6. The current
branch is active-null-positive but local-null-blocked. Any future G5/G6 attempt
should start from a different target class or a target-selection rule that
passes local-null specificity prospectively.
```

### Entry 026 - Step 32 Current Boundary Closeout

Date:

```text
2026-05-18
```

Verdict:

```text
pressure_scaffold_delayed_branch_active_null_positive_local_null_blocked
```

Decision:

```text
Close the current pressure-scaffold delayed branch. Do not continue it toward
G5/G6.
```

Rationale:

```text
The branch repeatedly preserves active-null margin signal, but repeatedly fails
shifted/local-null specificity:

- Step 28: tracked delayed geometry-times-C pockets beat active nulls in 3 / 3
  rows but fail G3.
- Step 29: shifted/local nulls are valid blockers, not obvious null artifacts.
- Step 31: prospective response-times-affinity candidate rerun beats active
  nulls in 3 / 3 rows but strongly fails shifted/local nulls.
```

Scientific boundary:

```text
This is evidence for diagnostic geometric susceptibility, not candidate
geometric learning. The current branch does not emit G3/G4, G5/G6, stable
memory, or functional retuning.
```

Future work rule:

```text
Any future P29 learning-positive attempt should start from a new target/scaffold
class or a pre-response structural selection rule. It should not mine the
current pressure-scaffold delayed branch for more promotion attempts.
```

## 9. Open Decisions

### OD-001 - Close Step 13A Before Treating Uniform Baseline as Evidence

Status:

```text
closed
```

Decision needed:

```text
Step 13A closed as no G3/G4 rows under uniform support loading.
```

### OD-002 - Run 13E.1 / 13E.2 Matched Micro-Panel

Status:

```text
completed
```

Proposed row:

```text
east_organelle_pressure_baffle
seed 2701
pulse_fraction 0.05
curvature_strength_weighted_load
E1 envelope
```

Reason:

```text
It is the first row where a shaped one-shot pulse was audited, compared against
uniform, and found not to improve G3/G4. It is therefore the correct row for
testing whether repeated engagement changes the result.
```

Result:

```text
All three tested fixed-absolute chains so far produced late S2-S3 G3/G4
emission, but their matched 13E.2 relative-mass controls erased the signal. The
result is kept as an unclassified fixed-absolute late effect, not candidate
geometric learning.
```

### OD-003 - Do Not Expand 13B/13C Blindly

Status:

```text
active_policy
```

Policy:

```text
Select the next 13B or 13C row only after the paired 13E.1/13E.2 result
shows whether repeated engagement, fixed stimulus, or relative stimulus control
is more informative.
```

## 10. Current Boundary

Current Paper-29 experimental state:

```text
Machinery:
  checkpoint/reload infrastructure available under C_initialized_replay_only.

Evidence:
  Step 13A closed with no G3/G4 under uniform support loading.
  Step 13B first shaped one-shot probe emitted G0-G2 only.
  Step 13C.1 axis-ramp one-shot probe emitted G0-G2 only.
  Step 13C.2 dipole one-shot probe emitted G0-G2 only.
  Curvature-weighted, axis-ramp, and dipole 13E.1 fixed-absolute chains produced
    late S2-S3 G3/G4 emissions, but matched 13E.2 relative-mass controls erased
    them.
  Repeated fixed-absolute dipole becomes net-positive after S0 due to negative
    lobe clipping under depleted outlet C.
  Step 14 shows fixed-absolute late S2-S3 G4 in 3/3 tested profiles and
    relative-mass late S2-S3 G4 in 0/3 tested profiles.
  Step 14 shows target-mask C mass drops to roughly 0.18% of S0 by S1 across
    the tested chains.
  Step 15 supports fixed-absolute susceptibility and persistent-geometry /
    depleted-coherence as bounded mechanism hypotheses, while preserving the
    non-promoting boundary.
  Step 16 authorizes a controlled basin-pocket perturbation target without
    emitting G-rung evidence or candidate learning.
  Step 17 shows that the selected basin-pocket perturbation emits G3/G4 while
    the matched authored-mask perturbation fails G3/G4 from the same S3 source
    and fixed pulse mass.

Not yet shown:
  replicated pocket-vs-authored-mask perturbation result.
  closed mechanism-classified fixed-absolute late G3/G4 effect.
  relative-mass-controlled G3 region-specific aftereffect.
  relative-mass-controlled G4 active-null replicated aftereffect.
  candidate geometric learning.
```

Current safe sentence:

```text
Paper 29 has the machinery and early diagnostic response probes needed to search
for learning-like geometric aftereffects. Current logged rows show that uniform
and one-shot shaped/directional loading do not emit G3/G4, and that late
fixed-absolute chain G3/G4 signals disappear under relative-mass control. The
current evidence therefore supports an unclassified fixed-absolute late-effect
caution, not candidate geometric learning. Step 14 supports persistent-geometry
with depleted coherence as a live hypothesis, and Step 15 strengthens that
hypothesis as non-promoting mechanism support.
Step 16 identifies a separable basin/high-C pocket target for controlled
follow-up.
Step 17 shows a positive single-seed pocket-vs-authored-mask contrast: the
behaviorally responsive aftereffect target may be the evolved high-C basin
pocket inside the authored scaffold, not the full authored region. This remains
non-promoting pending replication.
```
