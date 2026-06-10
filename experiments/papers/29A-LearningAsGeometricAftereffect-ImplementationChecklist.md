# Paper 29A - Learning as Geometric Aftereffect Implementation Checklist

Date: 2026-05-11

Companion to:

- `experiments/papers/29-LearningAsGeometricAftereffectInPDE-RC.md`
- `experiments/papers/29B-NativeReplayCheckpointGapForP29.md`
- `experiments/papers/29C-NativeReplayCheckpointImplementationChecklist.md`
- `experiments/papers/29D-LearningAftereffectRunLogAndAdaptiveMicroPanelMethod.md`
- `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`
- `experiments/papers/28-Handoff.md`
- `experiments/papers/27-ReflexiveCoherenceObservabilityAndSeedProtocol.md`
- `experiments/papers/27B-RCExplorersFieldManual.md`
- `experiments/papers/27C-RCAgentOperationsCompanion.md`
- `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`
- `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md`

## Execution Order

The checklist is numbered by contract surface, not by file-edit order.

Initial implementation should proceed in this order:

1. Step 3 - inventory P28-qualified targets and determine state-replay feasibility.
2. Step 4 - define perturbation and exposure/recovery protocol.
3. Step 5 - lock controls, especially active-null construction.
4. Step 6 - define report contract and aftereffect schema before analyzer code.
5. Step 7 - build minimal runner/replay harness without changing solver semantics.
6. Step 8 - build analyzer for G0-G2 first.
7. Step 9 - add region-specific and active-null gates for G3-G4.
8. Step 10 - add persistence/functional-retuning checks for G5-G6.
9. Step 11 - run first narrow cell-4/E1 panel.
10. Step 12 - write evidence labels and boundary summary.
11. Step 13 - run G3/G4 aftereffect search matrix.
12. Step 14 - run G3/G4 failure decomposition only if Step 13 closes with no G3/G4-emitting rows.

Dependency note:

```text
Step 3 -> Step 4 -> Step 5 -> Step 6 -> Step 7 -> Step 8 -> Step 9 -> Step 10 -> Step 11 -> Step 12 -> Step 13
Step 13 no-G3/G4 closeout -> Step 14
```

No new simulation campaign should run until Steps 3-6 are locked.

## Step 1 - Define Scope and Claim Boundary

- [x] Add Paper 29:
  - `experiments/papers/29-LearningAsGeometricAftereffectInPDE-RC.md`.
- [x] Define the central concept:
  - learning as geometric aftereffect,
  - prior field engagement changes later response through support/curvature/operator state,
  - no explicit memory module.
- [x] Define Paper 29 as diagnostic-only:
  - no cognitive learning claim,
  - no semantic learning claim,
  - no memory-module claim,
  - no understanding claim,
  - no agency claim,
  - no choice/collapse proof,
  - no spark proof,
  - no PyGRC-equivalent event claim.
- [x] Tie Paper 29 to the 2025-11 theory:
  - learning as accumulated geometric deformation from reflexive engagement.
- [x] Tie Paper 29 to Paper 28:
  - use the P28 ladder and active-null discipline as the starting methodology.

Acceptance:
- Paper 29 must not change runtime semantics, solver behavior, detector thresholds, or claim gates for the initial protocol.
- Paper 29 must start with the strongest P28-qualified target stack before broadening.

## Step 2 - Define Geometric Aftereffect Ladder

- [x] Define the G-ladder:
  - `G0`: state aftereffect,
  - `G1`: response aftereffect,
  - `G2`: geometry-mediated response,
  - `G3`: region-specific aftereffect,
  - `G4`: active-null replicated aftereffect,
  - `G5`: persistent aftereffect,
  - `G6`: functional retuning,
  - `G7`: learning-profile dynamics.
- [x] Define allowed and blocked language for each rung.
- [x] State that higher rungs are unavailable unless lower-rung evidence and controls pass.
- [x] State that missing higher rungs downgrade to unavailable, not failed.
- [x] Add G2 causal-caution rule:
  - geometry-mediated means diagnostic co-variation with measured support/curvature/operator aftereffect and controls,
  - not causal proof unless a later intervention/ablation gate is added.
- [x] Add negative retuning to G6:
  - repeatable worsening, scarring, erosion, or overload are valid functional-retuning outcomes.

Acceptance:
- Each rung must emit independently.
- No rung may imply cognitive learning.
- `G4+` requires active-null controls.

## Step 3 - Inventory P28-Qualified Targets

- [x] Inventory starting target stack:
  - `p26h_stage_b_envelope_replicate::cell_4_stable_withtransit`,
  - `E1_p21e_dt_drop_adaptive_homeostat_i3`,
  - `east_organelle_pressure_baffle`,
  - `east_organelle_moderate_membrane`,
  - `post_K_raw::rb_term`.
- [x] Record existing P28 layer support for each target:
  - `L1r`,
  - `L2t`,
  - targeted `L3a`,
  - `L4rb`.
- [x] Identify source landscape aliases and config paths.
- [x] Identify seeds used in the P28-qualified runs.
- [x] Determine whether existing artifacts preserve enough state for S0/S1 replay:
  - scalar field `C`,
  - source geometry,
  - runtime envelope,
  - operator tensor dumps,
  - random seed/state if needed,
  - dump cadence,
  - boundary/domain state.
- [x] Record state replay authority:
  - `C_only`,
  - `C_plus_domain`,
  - `C_plus_operator_dump`,
  - `native_snapshot_restore`.
- [x] Record replay authority:
  - `exact`,
  - `reconstructed`,
  - `diagnostic_only`.
- [x] Record claim downgrades implied by missing state:
  - missing operator state blocks operator-mediated aftereffect claims,
  - missing domain state blocks domain-sensitive replay claims,
  - missing random state blocks deterministic replay claims where stochasticity matters.
- [x] Determine whether new runs are required to preserve replayable `S1`.

Acceptance:
- Step 3 emits an inventory artifact with target ids, artifact refs, available readback layers, and replay feasibility.
- If `S1` replay is not possible from existing artifacts, Step 3 must recommend a minimal new-run capture policy.
- Step 3 must not treat partial replay as exact replay.

Artifacts:
- `experiments/configs/p29_step3_p28_qualified_target_inventory_v1.json`
- `outputs/p29/step3-p28-qualified-target-inventory-v1/p29_step3_p28_qualified_target_inventory.md`

Verdict:

```text
p28_targets_inventory_complete_new_capture_required_for_replay
```

Key result:

```text
The P28 cell4/E1 targets are the correct starting stack and have L1r, L2t,
targeted L3a, and L4rb support. Existing artifacts are sufficient for diagnostic
readback, but not for exact S1 replay. A minimal new capture/replay policy is
required before perturbation execution.
```

## Step 4 - Define Perturbation and Exposure Protocol

- [x] Define perturbation family `P`:
  - localized pulse,
  - directional pressure pulse,
  - support-loading pulse,
  - or flux-affordance pulse.
- [x] Declare perturbation parameters:
  - region,
  - amplitude,
  - duration,
  - spatial profile,
  - timing,
  - whether it modifies `C`, source loading, or boundary condition.
- [x] Define exposure/recovery schedule:
  - `S0`,
  - `P@S0`,
  - recovery window,
  - `S1`,
  - `P@S1`,
  - second recovery window.
- [x] Define same-perturbation equivalence:
  - same amplitude,
  - same duration,
  - same spatial profile,
  - same target coordinate policy,
  - same boundary/domain interpretation,
  - same runtime envelope.
- [x] Define perturbation anchor mode:
  - absolute coordinates,
  - region mask identity,
  - current support centroid,
  - source-defined geometry.
- [x] Define response-window policy:
  - exposure window,
  - immediate response window,
  - recovery window,
  - aftereffect measurement window,
  - replay response window.
- [x] Define state preservation policy:
  - what must be persisted at `S0`,
  - what must be persisted at `S1`,
  - how replay starts from `S1`.
- [x] Define no-explicit-memory rule:
  - no added state variable,
  - no new memory module,
  - no detector-driven runtime adaptation.

Acceptance:
- The same perturbation must be applicable to both `S0` and `S1`.
- The only allowed history carrier is the evolved PDE state or derived geometry/operator state.
- If the target moves or deforms and anchor mode is undeclared, G1+ claims are blocked.
- If response windows differ across comparisons, G1+ claims are blocked.

Artifacts:
- `experiments/configs/p29_step4_perturbation_exposure_protocol_v1.json`
- `outputs/p29/step4-perturbation-exposure-protocol-v1/p29_step4_perturbation_exposure_protocol.md`

Verdict:

```text
perturbation_exposure_protocol_defined_no_execution
```

Key result:

```text
The first P29 perturbation is a source-anchored fixed-mass support-loading pulse
on east_organelle_pressure_baffle. It modifies only the initial C field before
the run, keeps the pulse identical for S0 and S1, locks 1-120 and 121-600
response/recovery windows, and leaves P@S1 execution blocked until Step 7
provides default-off native C checkpoint replay support.
```

## Step 5 - Lock Controls

- [x] Define no-exposure control:
  - same elapsed runtime,
  - no perturbation.
- [x] Define sham perturbation:
  - input-like pulse that avoids target engagement.
- [x] Define reset/replay control:
  - rerun from `S0` with the same perturbation.
- [x] Define active-null region control:
  - same run/envelope/seed,
  - flux/readback-active,
  - non-overlapping,
  - comparable area,
  - failed geometry qualification or failed target gate.
- [x] Define opposite-region control where available.
- [x] Define optional envelope control:
  - E0/E1/E2/E4-like matched conditions.

Acceptance:
- `G4+` is unavailable without active-null policy and provenance.
- Active nulls must be active enough to make a win meaningful.
- Shifted or empty nulls may support `G3`, but not `G4`.

Artifacts:
- `experiments/configs/p29_step5_control_policy_v1.json`
- `outputs/p29/step5-control-policy-v1/p29_step5_control_policy.md`

Verdict:

```text
control_policy_locked_no_execution
```

Key result:

```text
Step 5 locks no-exposure, sham, reset/replay, active-null, opposite-region,
and optional envelope controls. Active nulls are required for G4+ and must be
same-run/envelope/seed, flux/readback-active, non-overlapping, comparable, and
geometry-unqualified or target-gate-failed. Empty or shifted nulls may support
G3 only.
```

## Step 6 - Define Report Contract

- [x] Add report schema or JSON contract:
  - `experiments/schemas/p29/p29_geometric_aftereffect_report_schema_v1.json` or equivalent config contract.
- [x] Include metadata:
  - source family,
  - envelope,
  - seed,
  - target region,
  - perturbation id,
  - perturbation equivalence policy,
  - perturbation anchor mode,
  - state ids `S0`, `S1`, `S1_replay`,
  - state replay mode,
  - replay authority,
  - response windows,
  - control ids,
  - analyzer version,
  - artifact hashes.
- [x] Include G-ladder status:
  - `G0` through `G7`.
- [x] Include P28 readback layer availability:
  - `L0`,
  - `L1d`,
  - `L1r`,
  - `L2t`,
  - `L3a`,
  - `L4rb`.
- [x] Include blocked claims:
  - cognitive learning,
  - semantic learning,
  - memory module,
  - agency,
  - choice,
  - formal collapse,
  - formal spark.
- [x] Include claim downgrades:
  - missing operator state,
  - missing domain state,
  - partial replay,
  - non-equivalent perturbation,
  - non-comparable response windows.

Acceptance:
- Analyzer coding should not begin until the minimum report contract is defined.
- Missing higher G-rungs must be represented as `unavailable`, not silently omitted.

Artifacts:
- `experiments/schemas/p29/p29_geometric_aftereffect_report_schema_v1.json`
- `experiments/configs/p29_step6_report_contract_summary_v1.json`
- `experiments/fixtures/p29/p29_geometric_aftereffect_report_pre_execution_fixture_v1.json`
- `outputs/p29/step6-report-contract-v1/p29_step6_report_contract.md`

Verdict:

```text
report_contract_defined_unavailable_states_first_class
```

Key result:

```text
Step 6 defines the P29 report schema with explicit replay downgrades,
perturbation equivalence, control execution status, G-rung unavailable/blocked
states, active-null eligibility and margins, P28 readback availability, hard
blocked claims, closed reason-code enums, concrete active-null margin fields,
a valid pre-execution fixture, and mechanically derived claim ceiling. The
current pre-execution ceiling is design_protocol_only.
```

## Step 7 - Build Minimal Runner and Replay Harness

Prerequisite:
- [x] A default-off native `C` replay checkpoint export must exist before Step 7 execution can proceed.
- [x] The checkpoint must save native-resolution `C` at declared steps in an `--init-field` compatible `.npz` form.
- [x] The checkpoint path must be default-off and must not alter solver semantics, detector thresholds, claim gates, source geometry, or the step function.
- [x] If this requires simulator work, add a short `29B` replay-checkpoint gap note and `29C` implementation checklist before modifying `simulation-v22-cuda.py`.
- [x] Until this exists, Step 7 may only design the harness contract; it may not execute `P@S1` replay.

Prerequisite docs:
- `experiments/papers/29B-NativeReplayCheckpointGapForP29.md`
- `experiments/papers/29C-NativeReplayCheckpointImplementationChecklist.md`

29C handoff:
- `experiments/configs/p29c_step8_handoff_summary_v1.json`

Execution authority:

```text
minimal C-initialized replay harness execution is now allowed;
exact native snapshot replay remains blocked.
```

Allowed:
- `P@S1` may be attempted as `C_initialized_replay_only`.
- `state_replay_mode` is `C_only`.
- Paper-29 report fixtures may set `native_C_replay_checkpoint_available: true`.

Still blocked:
- native snapshot restore,
- operator runtime state restore,
- domain/homeostat dynamic state restore,
- random-state restore,
- identity tensor restore,
- deterministic exact replay claims.

G-rung authority remains conditional:
- `G1` requires actual `P@S0`/`P@S1` execution and reset/replay controls.
- `G2` requires measured geometry/readback association.
- `G4` requires active-null execution.
- `G5/G6` selected-region claims require `G4`.
- `G7` requires repeated exposure schedule.

- [x] Before runner changes, freeze default behavior:
  - command,
  - environment,
  - code hash,
  - default-off smoke output.
- [x] Implement or select a runner that can execute:
  - `P@S0`,
  - recovery,
  - `S1` persistence,
  - `P@S1`,
  - recovery.
- [x] Preserve default simulator behavior when P29 mode is not enabled.
- [x] Avoid step-function changes unless explicitly justified and reviewed.
- [x] Prefer config/runner-level perturbation where possible.
- [x] Persist field/operator readback needed by the report contract.
- [x] Record exact command lines and environment variables.
- [x] After runner changes, prove default-off behavior is unchanged.

Acceptance:
- Default-off behavior must be unchanged.
- The runner must produce reconstructable `S0`, `S1`, and `P@S1` artifacts.
- Runner/replay support must not silently change the normal simulation path.

Artifacts:
- `experiments/scripts/p29_run_step7_replay_harness.py`
- `experiments/configs/p29_step7_replay_harness_summary_v1.json`
- `outputs/p29/step7-replay-harness-v1/p29_step7_replay_harness.md`
- `outputs/p29/step7-replay-harness-smoke-v2/p29_step7_replay_harness_manifest_v1.json`

Verdict:

```text
minimal_C_initialized_replay_harness_validated
```

Key result:

```text
Step 7 adds a runner-level C-initialized replay harness without changing v22
solver semantics. A 2-step smoke validated P@S0 execution, S1 native C
checkpoint persistence, P@S1 init-field preparation from that checkpoint, P@S1
execution, and field/operator readback persistence. The result remains
infrastructure only: no aftereffect evidence, no G-rung evidence, and no
candidate geometric learning claim emitted.
```

## Step 8 - Implement G0-G2 Analyzer

- [x] Compute G0 state aftereffect:
  - `C`,
  - support occupancy,
  - curvature profile,
  - operator/tensor profile where available.
- [x] Compute G1 response aftereffect:
  - response difference between `P@S0` and `P@S1`.
- [x] Compute G2 geometry-mediated response:
  - tie response difference to support/curvature/operator changes.
- [x] Include reset/replay comparison.
- [x] Include no-exposure and sham controls where available.

Acceptance:
- G0-G2 may emit without active nulls, but must not imply selected-region learning.
- Response difference without geometric mediation must stop at G1.
- Window-limited smoke runs may validate analyzer wiring but must not emit G-rung evidence.

Artifacts:
- `experiments/scripts/p29_analyze_step8_g0_g2.py`
- `experiments/configs/p29_step8_g0_g2_analyzer_summary_v1.json`
- `outputs/p29/step8-g0-g2-analyzer-v1/p29_step8_g0_g2_analyzer.md`
- `outputs/p29/step8-g0-g2-analyzer-v1/p29_step8_g0_g2_report_seed2701_v1.json`

Verdict:

```text
G0_G2_analyzer_validated_window_limited_no_claim_emission
```

Key result:

```text
Step 8 adds a G0-G2 analyzer that reads Step-7 replay-harness artifacts,
computes state/response/operator diagnostics, and enforces declared response
windows before emitting G-rung evidence. Against the 2-step Step-7 smoke, the
analyzer computed raw diagnostic deltas but emitted no G0/G1/G2 evidence because
the 120/600-step windows were not satisfied. No aftereffect or candidate
geometric learning claim is emitted.
```

## Step 9 - Implement G3-G4 Region and Active-Null Gates

- [x] Add target-region comparison.
- [x] Add shifted/local null comparison for G3.
- [x] Add active-null comparison for G4.
- [x] Require active-null activity checks:
  - usable flux,
  - usable readback,
  - comparable support.
- [x] Require active-null failed-geometry or failed-target provenance.
- [x] Emit paired target-vs-active-null deltas.

Acceptance:
- `G4_active_null_replicated_aftereffect` emits only if the target beats active nulls under declared margins.
- Active-null failures must block `G4+`, not weaken the wording silently.
- Window-limited smoke runs may validate G3/G4 gate computation but must not emit selected-region aftereffect evidence.

Artifacts:
- `experiments/scripts/p29_analyze_step9_g3_g4_region_gates.py`
- `experiments/configs/p29_step9_g3_g4_region_gate_summary_v1.json`
- `outputs/p29/step9-g3-g4-region-gates-v1/p29_step9_g3_g4_region_gates.md`
- `outputs/p29/step9-g3-g4-region-gates-v1/p29_step9_g3_g4_region_gate_summary_v1.json`

Verdict:

```text
G3_G4_region_active_null_gates_validated_window_limited_no_claim_emission
```

Key result:

```text
Step 9 adds target-region, shifted/local-null, and active-null gate analysis.
Against the 2-step Step-7 smoke, the analyzer produced two target-region rows
and eight eligible active-null smoke rows, but emitted no G3/G4 evidence because
the declared response window was not satisfied. Active-null comparisons are now
implemented as a gate, not a wording downgrade.
```

## Step 10 - Implement G5-G6 Persistence and Functional Retuning

- [x] Compute persistence:
  - aftereffect survival beyond immediate recovery.
- [x] Compute functional retuning:
  - return time,
  - leakage,
  - support depth,
  - alignment/tension/persistence,
  - route/channel use where available.
- [x] Distinguish improvement from systematic worsening:
  - support deepening,
  - tension reduction,
  - leakage resistance,
  - curvature reinforcement,
  - curvature erosion,
  - overload/scarring.

Acceptance:
- Functional retuning can be positive, negative, or mixed.
- Negative aftereffects are valid boundary-map evidence.
- G5/G6 must remain unavailable until full recovery windows and G4 active-null replication are available.

Artifacts:
- `experiments/scripts/p29_analyze_step10_g5_g6_persistence_retuning.py`
- `experiments/configs/p29_step10_g5_g6_persistence_retuning_summary_v1.json`
- `outputs/p29/step10-g5-g6-persistence-retuning-v1/p29_step10_g5_g6_persistence_retuning.md`
- `outputs/p29/step10-g5-g6-persistence-retuning-v1/p29_step10_g5_g6_persistence_retuning_summary_v1.json`

Verdict:

```text
G5_G6_persistence_retuning_gates_validated_unavailable_until_full_window_G4
```

Key result:

```text
Step 10 defines persistence and functional-retuning metrics, including positive,
negative, mixed, and unavailable retuning classes. Against the 2-step smoke it
computes provisional metric classes, but emits no G5/G6 evidence because the
full recovery window and G4 active-null replication are not available.
```

## Step 11 - Run First Narrow Panel

- [x] Run the first panel only after Steps 3-10 are ready enough to avoid rework.
- [x] Recommended starting target:
  - `cell_4_stable_withtransit`,
  - E1 adaptive/homeostatic envelope,
  - `east_organelle_pressure_baffle`,
  - `east_organelle_moderate_membrane`.
- [x] Use at least the seeds already represented in the strongest P28 layer where feasible.
- [x] Include no-exposure, sham, reset/replay, and active-null controls.
- [x] Emit a summary artifact:
  - `experiments/configs/p29_step11_initial_aftereffect_panel_summary_v1.json`.

Acceptance:
- The first panel should answer whether `G0-G4` are feasible before attempting G5-G7 expansion.

Artifacts:
- `outputs/p29/step11-initial-aftereffect-panel-v1/p29_step7_replay_harness_manifest_v1.json`
- `outputs/p29/step11-initial-aftereffect-panel-v1/step8-g0-g2/p29_step8_g0_g2_summary_v1.json`
- `outputs/p29/step11-initial-aftereffect-panel-v1/step9-g3-g4/p29_step9_g3_g4_summary_v1.json`
- `outputs/p29/step11-initial-aftereffect-panel-v1/step10-g5-g6/p29_step10_g5_g6_summary_v1.json`
- `outputs/p29/step11-initial-aftereffect-panel-v1/p29_step11_initial_aftereffect_panel_summary.md`
- `experiments/configs/p29_step11_initial_aftereffect_panel_summary_v1.json`

Verdict:

```text
step11_initial_panel_audit_passed_non_promoting
```

Key result:

```text
The full single-seed cell-4/E1 panel executed under C_initialized_replay_only
authority and passed the machine acceptance audit. G0, G1, and G2 emitted as
diagnostic state/response/readback-association evidence. G3 and G4 failed under
the declared shifted/local-null and active-null max-null gates, so G5/G6 remain
unavailable and G7 is not applicable for the first panel.
```

Claim ceiling:

```text
diagnostic_response_only
```

Boundary:

```text
No candidate geometric learning claim is emitted by Step 11.
No cognitive/semantic learning, memory-module, agency, spark/collapse, exact
native replay, operator-state replay, domain/homeostat-state replay, or
random-state replay claim is emitted.
```

## Step 12 - Evidence Labels and Boundary Summary

- [x] Apply Paper-27C labels:
  - `measured_outcome`,
  - `recorded_design_intent`,
  - `inferred_mechanism`,
  - `unsupported_speculation`.
- [x] Write a current-state summary:
  - what emitted,
  - what remained unavailable,
  - what failed usefully,
  - which claim ceiling applies.
- [x] Preserve blocked language.

Acceptance:
- No summary may say "learning" without the qualifier `candidate geometric`, `learning-like`, or `history-dependent`.
- Cognitive/semantic learning remains blocked unless a future paper defines a separate authority layer.

Artifacts:
- `experiments/configs/p29_step12_evidence_boundary_summary_v1.json`
- `outputs/p29/step12-evidence-boundary-summary-v1/p29_step12_evidence_boundary_summary.md`
- `outputs/p29/step12-evidence-boundary-summary-v1/p29_step12_evidence_boundary_summary_v1.json`

Verdict:

```text
step12_boundary_summary_complete_diagnostic_response_only
```

Current state:

```text
G0 emitted:
  measured C-state aftereffect under C-initialized replay authority.

G1 emitted:
  measured P@S0 versus P@S1 response difference with matched response windows.

G2 emitted:
  diagnostic association between response delta and rb-term readback delta.

G3 failed:
  target regions did not beat shifted/local nulls by the declared margin.

G4 failed:
  target regions did not beat max eligible active nulls by the declared margin.

G5/G6 unavailable:
  selected-region persistence and functional retuning require G4.

G7 unavailable:
  repeated-exposure schedule was not part of the first panel.
```

Claim ceiling:

```text
diagnostic_response_only
```

Boundary:

```text
No candidate geometric learning claim is emitted.
No cognitive/semantic learning, memory-module, agency, choice, spark/collapse,
subjective-experience, PyGRC-equivalent event, exact native replay,
operator-state replay, domain/homeostat-state replay, random-state replay, or
identity-tensor replay claim is emitted.
```

## Step 13A - Uniform Support-Loading G3/G4 Search Matrix

- [ ] Define a bounded search matrix over target region, pulse strength, and seed.
- [ ] Scope the search to G0-G4 only.
- [ ] Declare the perturbation as the uniform support-loading baseline:
  - source-defined region mask,
  - fixed absolute pulse mass,
  - uniform `delta_C` per cell inside the target mask,
  - no internal channel, ramp, curvature weighting, or flow-shaped profile.
- [ ] Preserve the Step-12 boundary:
  - no G5 persistence interpretation,
  - no G6 functional-retuning interpretation,
  - no G7 learning-profile interpretation,
  - no candidate geometric learning language unless G4 emits.
- [ ] Use primary ranking:
  - G4 target-minus-max-eligible-active-null margin.
- [ ] Use secondary ranking:
  - G3 target-minus-shifted/local-null margin.
- [ ] Keep diagnostic context:
  - G0 state aftereffect,
  - G1 response aftereffect,
  - G2 diagnostic readback association,
  - reset/replay variance,
  - sham/no-exposure drift.

Initial matrix:

```text
targets:
  east_organelle_pressure_baffle
  east_organelle_moderate_membrane

pulse strengths:
  0.025
  0.05
  0.10

seeds:
  2701
  2702
  2703

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3

perturbation:
  uniform_region_load
```

Acceptance:
- Step 13 may classify rows as:
  - `G0-only state aftereffect`,
  - `G1 response aftereffect`,
  - `G2 diagnostic geometry/readback association`,
  - `G3 region-specific aftereffect`,
  - `G4 active-null-replicated aftereffect`.
- Step 13 may not classify:
  - persistent aftereffect,
  - functional retuning,
  - learning-profile dynamics.
- Only G4-emitting rows may use:
  - `active-null-replicated aftereffect`,
  - `candidate geometric learning`.
- Rows with strong G1/G2 but broad active-null co-response must be labeled as global/history-dependent diagnostic response, not selected-region geometric aftereffect.
- Negative G3/G4 results from Step 13A do not falsify geometric learning:
  they only show that uniform mass/support loading is insufficient under the declared gates.

Planned artifacts:
- `experiments/scripts/p29_run_step13_g3_g4_search_matrix.py`
- `experiments/configs/p29_step13_g3_g4_search_matrix_summary_v1.json`
- `outputs/p29/step13-g3-g4-search-matrix-v1/p29_step13_g3_g4_search_matrix_summary.md`

Interpretation boundary:

```text
Step 13A tests simple region-shaped mass/support addition.
It does not test whether formed, flow-compatible, curvature-compatible, or
operator-compatible reinforcement leaves a stronger aftereffect.
```

Interim execution record, 2026-05-13:

```text
Step 13 matrix execution was intentionally stopped after row 7 completed.

Completed rows with Step-11 summaries:
  east_organelle_pressure_baffle__pulse0p025__seed2701
  east_organelle_pressure_baffle__pulse0p025__seed2702
  east_organelle_pressure_baffle__pulse0p025__seed2703
  east_organelle_pressure_baffle__pulse0p050__seed2701
  east_organelle_pressure_baffle__pulse0p050__seed2703
  east_organelle_pressure_baffle__pulse0p100__seed2701

Partial / failed rows:
  east_organelle_pressure_baffle__pulse0p050__seed2702
    status: harness failed after simulation outputs due animation finalization
    note: likely post-run artifact failure, not PDE failure; rerun or recover separately.

  east_organelle_pressure_baffle__pulse0p100__seed2702
    status: partial row-8 first-wave launch terminated intentionally
    note: do not treat as evidence; rerun from scratch.

Stop condition:
  user requested pause after row 7 completion.
  parent matrix runner and row-8 CUDA child processes were terminated.
  no active CUDA compute processes remained after stop verification.

Resume rule:
  do not rerun completed row 7:
    east_organelle_pressure_baffle__pulse0p100__seed2701

  resume from:
    east_organelle_pressure_baffle__pulse0p050__seed2702 recovery/rerun decision
    east_organelle_pressure_baffle__pulse0p100__seed2702 fresh rerun
    then remaining planned matrix rows.
```

Current run-log authority:

```text
Paper 29D is now the live source for Step-13 run status, interim observations,
and next-row decisions. The 2026-05-13 execution record above remains historical;
the Step-13A rerun/closeout status is tracked in 29D.
```

## Step 13B - Low-Invasiveness Shape-Compatible Reinforcement Design

Prerequisite:

```text
Step 13B is contract/design work until Step 13A closes.
It may be implemented after Step 13A, but Step 13A evidence and Step 13B
evidence must remain separated because they test different perturbation classes.
```

Interim execution note, 2026-05-14:

```text
One Step-13B micro-panel row was executed before full Step-13B matrix expansion:

  east_organelle_pressure_baffle
  seed 2701
  pulse_fraction 0.05
  curvature_strength_weighted_load

This row is recorded in Paper 29D as an interim probe, not as Step-13B closeout.
It emitted G0-G2 diagnostic response only and did not improve G3/G4 margins over
the matched 13A row. The current decision is to avoid broad Step-13B expansion
until the same row is tested through 13E.1 and 13E.2 repeated-engagement variants.
```

Purpose:

```text
Define low-invasiveness perturbations that reinforce compatible local shape/flow
structure rather than merely adding uniform mass inside a target mask.
```

Rationale:

```text
Paper 29 should not assume that geometric learning-like aftereffects are produced
by scalar mass addition alone. If reinforcement is shape-formed, the perturbation
must be compatible with existing curvature, channel, Hessian, or readback-term
structure.
```

Reinforcement boundary:

```text
Paper 29 treats learning as a controlled taxonomy of geometric aftereffects,
not as an assumed reinforcement rule.
```

This blocks graph/RL-style shorthand where "reinforcement" means increasing a
weight and expecting a preferred path to follow. In PDE-RC, a pulse can deepen
support, alter curvature, disrupt geometry, induce broad drift, overload a
region, or do nothing target-specific. Step 13B must measure the actual
aftereffect class rather than assuming reinforcement occurred.

Hypothesis / interpretive risk:

```text
It is only a hypothesis that a one-shot compatible shaped C pulse should reinforce
the same structure that was identified by P28 diagnostics. The P28-qualified
shape may depend on runtime flux/operator/domain interaction rather than isolated
local C insertion. Therefore Step 13B tests shaped init-field reinforcement, not
the full class of engagement-mediated reinforcement mechanisms.
```

Perturbation classes:

```text
uniform_region_load:
  current Step-13A baseline; add flat delta_C over the source-defined mask.

curvature_strength_weighted_load:
  add more C where the target has stronger qualified curvature/readback structure.

channel_band_load:
  concentrate C along the stable L1d/L4rb channel instead of the full mask.
```

- [ ] Define profile construction for each non-uniform perturbation:
  - required input readbacks,
  - normalization,
  - finite-value handling,
  - smoothing or band-width policy,
  - mass conservation or fixed-mass policy,
  - clipping/positivity policy.
- [ ] Define profile provenance:
  - source readback layer (`L1r`, `L1d`, `L4rb`, `post_K_raw::rb_term`, Hessian direction),
  - readback step/window,
  - target region mask hash,
  - profile hash,
  - pulse mass and signed-mass accounting.
- [ ] Define active-null fairness:
  - active nulls must receive the same profile-generation algorithm applied to
    their own local geometry/readback,
  - do not copy the target's profile into a null region unless the comparison is
    explicitly labeled as a copied-profile control,
  - active nulls remain same-run, flux/readback-active, non-overlapping, comparable
    area, and target-gate-failed.
- [ ] Define safety gates:
  - no solver semantic changes,
  - init-field construction only,
  - no detector-driven adaptation,
  - no post-hoc profile retuning based on outcome,
  - no candidate geometric learning language without G4.
- [ ] Define the first small Step-13B matrix:
  - strongest target first,
  - `curvature_strength_weighted_load`,
  - `channel_band_load`,
  - two pulse strengths,
  - two seeds,
  - E1 envelope only.
- [ ] Label Step-13B claims as guided shape-compatible reinforcement:
  - do not call them spontaneous learning,
  - do not imply the field selected the profile by itself,
  - distinguish profile-derived intervention from observed aftereffect.

Acceptance:
- Step 13B must not merge results with Step 13A uniform-load rows.
- Every shaped perturbation must preserve same-perturbation equivalence between
  `P@S0` and `P@S1`.
- A shaped perturbation may emit G3/G4 only under the existing Step-9 gates and
  active-null max policy.
- If a shaped perturbation changes total mass, the mass policy must be explicit.
- If a shaped perturbation is zero-net, the negative component must not create
  invalid or clipped-away artifacts without being recorded.

Planned artifacts:
- `experiments/configs/p29_step13b_shape_compatible_reinforcement_protocol_v1.json`
- `experiments/scripts/p29_run_step13b_shape_compatible_reinforcement_probe.py`
- `outputs/p29/step13b-shape-compatible-reinforcement-v1/p29_step13b_shape_compatible_reinforcement_summary.md`

## Step 13C - Directional and Signed Reinforcement Perturbation Design

Prerequisite:

```text
Step 13C follows Step 13B because it introduces more engineered perturbations.
It should not be used to replace the lower-invasiveness 13B result.
```

Purpose:

```text
Test whether explicitly directional or signed reinforcement produces stronger
aftereffect evidence than low-invasiveness shape-compatible loading.
```

Perturbation classes:

```text
axis_ramp_load:
  add a signed or monotone gradient across the target along the certified
  L1r/Hessian direction.

mass_redistribution_dipole:
  add at a compatible inlet/leading side and remove or reduce at the outlet/trailing
  side, preferably zero-net or near-zero-net if numerically safe.
```

- [ ] Define signed/gradient profile construction:
  - direction source (`L1r`, Hessian axis, L4rb operator axis),
  - polarity convention,
  - whether profile is signed or monotone-positive,
  - mass addition/removal accounting,
  - positivity/clipping handling.
- [ ] Define stronger controls:
  - reversed-axis control,
  - orthogonal-axis control,
  - copied-profile active-null control,
  - same-algorithm active-null control.
- [ ] Define interpretation tiers:
  - direction-sensitive aftereffect,
  - polarity-sensitive aftereffect,
  - signed-redistribution aftereffect,
  - overload/scarring if response worsens.

Acceptance:
- Step 13C evidence must be labeled as invasive guided reinforcement.
- A positive Step 13C result cannot retroactively promote Step 13A or Step 13B.
- Signed profiles must record net mass and clipped mass.
- Directional claims require reversed/orthogonal controls before promotion beyond exploratory.

Planned artifacts:
- `experiments/configs/p29_step13c_directional_signed_reinforcement_protocol_v1.json`
- `experiments/scripts/p29_run_step13c_directional_signed_reinforcement_probe.py`
- `outputs/p29/step13c-directional-signed-reinforcement-v1/p29_step13c_directional_signed_reinforcement_summary.md`

## Step 13D - Guidance-Weakening and Aftereffect Taxonomy

Prerequisite:

```text
Step 13D follows a positive or partially positive Step 13B/13C result.
It asks how much profile guidance is required before the aftereffect disappears.
```

Purpose:

```text
Build a taxonomy of aftereffect signals by progressively weakening the guided
profile and checking which G-rungs survive.
```

Guidance ladder:

```text
Gd0 uniform:
  region mask only, flat load. This is Step 13A.

Gd1 weak geometry weighting:
  smooth curvature/readback strength weighting with low contrast.

Gd2 channel weighting:
  L1d/L4rb channel-band load with moderate contrast.

Gd3 directional ramp:
  L1r/Hessian-axis ramp with fixed polarity.

Gd4 signed dipole:
  explicit inlet/outlet redistribution.

Gd5 copied target profile:
  diagnostic upper bound only; high risk of profile leakage into the claim.
```

- [ ] For each guidance tier, record:
  - profile source,
  - guidance strength,
  - mass policy,
  - controls used,
  - highest emitted G-rung,
  - active-null margin,
  - whether response is target-specific or global.
- [ ] Classify outcomes:
  - no aftereffect,
  - global response aftereffect,
  - geometry-associated response,
  - region-specific aftereffect,
  - active-null replicated aftereffect,
  - overload/scarring,
  - guidance-dependent artificial response.
- [ ] Identify the weakest guidance tier that emits G4, if any.
- [ ] Preserve blocked language:
  - no cognitive learning,
  - no spontaneous learning claim from guided profiles,
  - no agency,
  - no semantic transfer,
  - no spark/collapse proof.

Acceptance:
- Step 13D must report the weakest successful guidance tier, not only the strongest signal.
- If only high-guidance copied-profile controls pass, the result is classified as intervention sensitivity, not candidate geometric learning.
- If low-guidance profiles pass active-null controls, Paper 29 may promote a stronger bounded claim about shape-compatible geometric aftereffect.

Planned artifacts:
- `experiments/configs/p29_step13d_guidance_weakening_taxonomy_v1.json`
- `experiments/scripts/p29_build_step13d_guidance_weakening_taxonomy.py`
- `outputs/p29/step13d-guidance-weakening-taxonomy-v1/p29_step13d_guidance_weakening_taxonomy.md`

## Step 13E - Dynamic Engagement Reinforcement Protocol

Prerequisite:

```text
Step 13E is the first protocol branch intended to test engagement-mediated
reinforcement directly. Steps 13A-13D remain important stimulus-shape probes,
but negative one-shot init-field results do not close the G3+ learning direction.
```

Purpose:

```text
Test whether sustained or repeated flux engagement through compatible geometry
leaves a region-specific aftereffect, rather than asking whether one-shot
initial C loading is sufficient.
```

Core correction:

```text
13A-13D classify perturbation shape and immediate diagnostic response.
13E tests dynamic engagement as the candidate route to G3+ aftereffect evidence.
```

Hypothesis:

```text
If geometric learning-like aftereffects require runtime engagement, then repeated
or sustained compatible drive through a target should produce stronger regional
and active-null-replicated aftereffect evidence than one-shot init-field loading.
```

Candidate engagement drives:

```text
repeated_small_pulse_train:
  apply several low-mass pulses across an exposure window, separated by recovery gaps.

sustained_source_loading_window:
  add target-compatible source loading over steps 1-N instead of only at step 0.

inlet_outlet_drive:
  drive flux through the target with paired inlet/outlet loading or pressure-like
  source/sink structure.

operator_aligned_drive:
  drive along L4rb/readback-term direction where provenance allows.

recovery_synchronized_pulse_train:
  apply pulses at fixed recovery phases, without detector-driven adaptation.
```

- [ ] Define engagement drive without changing solver semantics:
  - use existing source/loading or init-field mechanisms where possible,
  - if runtime pulse scheduling requires simulator support, create a separate
    default-off implementation checklist before editing v22,
  - no detector-driven or outcome-conditioned pulse timing.
- [ ] Preserve same-drive equivalence between `P@S0` and `P@S1`:
  - same schedule,
  - same mass budget,
  - same spatial profile policy,
  - same envelope,
  - same target anchor.
- [ ] Define exposure schedule:
  - drive window,
  - within-drive sampling,
  - recovery window,
  - S1 checkpoint,
  - replay drive window,
  - replay recovery window.
- [ ] Define controls:
  - no-drive elapsed-time control,
  - sham drive,
  - reset/replay drive,
  - active-null same-algorithm drive,
  - optional reversed/orthogonal drive for directional variants.
- [ ] Define metrics:
  - G0 state aftereffect,
  - G1 response aftereffect,
  - G2 readback/operator association,
  - G3 shifted/local-null regional specificity,
  - G4 active-null replication,
  - optional later G5/G6 only after G4.
- [ ] Separate 13E claims from 13A-D claims:
  - do not reinterpret one-shot failures as engagement failures,
  - do not promote 13E from 13A-D results alone,
  - label positive 13E results as engagement-mediated aftereffect candidates.

Acceptance:
- Step 13E is the first valid branch for testing the stronger engagement-mediated
  G3+ hypothesis.
- A positive 13E result still requires active-null replication before candidate
  geometric learning language.
- If Step 13E requires new runtime scheduling support, it must follow the P28C/29C
  pattern: freeze, default-off flag, no solver semantic change when disabled,
  and default-off equivalence audit.
- Negative Step 13E evidence is stronger than negative 13A-D evidence because it
  tests dynamic engagement, but it still remains bounded by `C_initialized_replay_only`
  replay authority unless stronger replay infrastructure exists.

Planned artifacts:
- `experiments/configs/p29_step13e_dynamic_engagement_reinforcement_protocol_v1.json`
- `experiments/scripts/p29_run_step13e_dynamic_engagement_probe.py`
- `outputs/p29/step13e-dynamic-engagement-reinforcement-v1/p29_step13e_dynamic_engagement_reinforcement_summary.md`

## Step 13E.1 - Repeated Fixed-Profile Checkpoint-Chain Probe

Prerequisite:

```text
Step 13E.1 is the first executable member of the Step-13E dynamic engagement
family. It requires no new v22 runtime scheduler because each engagement cycle
is built by checkpoint export, init-field perturbation, and replay.
```

Purpose:

```text
Test whether repeating the same fixed shaped drive through actual evolved states
produces a stronger aftereffect trend than one-shot init-field loading.
```

Protocol:

```text
S0 --P_fixed--> S1
S1 --P_fixed--> S2
S2 --P_fixed--> S3
```

First probe:

```text
target:
  east_organelle_pressure_baffle

profile:
  curvature_strength_weighted_load

profile source:
  S0-derived and fixed for all cycles

pulse mass:
  fixed from S0 target mass

pulse fraction:
  0.05

seed:
  2701

cycles:
  3

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3
```

Required comparisons:

```text
incremental state aftereffects:
  S0 -> S1
  S1 -> S2
  S2 -> S3

cumulative state aftereffect:
  S0 -> S3

response comparisons:
  P@S0 vs P@S1
  P@S0 vs P@S2
  P@S1 vs P@S2

trend:
  response metric slope across exposure index 0, 1, 2
```

- [ ] Preserve the same-drive rule:
  - same S0-derived profile,
  - same fixed pulse mass,
  - same target anchor,
  - same envelope,
  - same response windows.
- [ ] Record relative input strength per cycle:
  - `pulse_mass / target_mass_at_Si`,
  - target support fraction at each `Si`,
  - clipped mass if any,
  - profile hash reused at each cycle.
- [ ] Add controls before any G4 claim:
  - no-drive checkpoint chain,
  - repeated sham-drive chain,
  - reset/replay first-cycle variance,
  - active-null same-profile-algorithm chain.
- [ ] Emit only bounded statuses:
  - G0/G1/G2 can emit from target chain diagnostics,
  - G3 requires shifted/local chain comparison,
  - G4 requires active-null chain comparison,
  - G5/G6 remain unavailable unless G4 is available and windows support them.

Acceptance:
- Step 13E.1 must not recompute the target profile from S1 or S2 in the first probe.
- Step 13E.1 must distinguish increased response from increased relative input strength.
- A positive trend without active-null replication is a repeated-engagement diagnostic response, not candidate geometric learning.
- If this probe succeeds only after target mass is depleted, the result must be labeled input-amplification-confounded until controlled.

Planned artifacts:
- `experiments/configs/p29_step13e1_repeated_fixed_profile_chain_protocol_v1.json`
- `experiments/scripts/p29_run_step13e1_repeated_fixed_profile_chain.py`
- `experiments/scripts/p29_analyze_step13e1_repeated_chain.py`
- `outputs/p29/step13e1-repeated-fixed-profile-chain-v1/p29_step13e1_repeated_fixed_profile_chain_summary.md`

## Step 13E.2 - Repeated Relative-Mass Checkpoint-Chain Probe

Prerequisite:

```text
Step 13E.2 follows Step 13E.1 as the input-amplification control. It uses the
same checkpoint-chain structure but rescales pulse mass each cycle to preserve
a fixed pulse-to-current-target-mass ratio.
```

Purpose:

```text
Test repeated engagement while controlling for depletion-driven input amplification.
```

Protocol:

```text
S0 --P_rel(S0)--> S1
S1 --P_rel(S1)--> S2
S2 --P_rel(S2)--> S3
```

Mass policy:

```text
pulse_mass_i = pulse_fraction * target_mass_at_Si
```

For example:

```text
S0 target mass = 1000, pulse_fraction = 0.05 -> pulse mass = 50
S1 target mass = 100,  pulse_fraction = 0.05 -> pulse mass = 5
S2 target mass = 80,   pulse_fraction = 0.05 -> pulse mass = 4
```

First probe:

```text
target:
  east_organelle_pressure_baffle

profile:
  curvature_strength_weighted_load

profile source:
  S0-derived and fixed for all cycles

pulse fraction:
  0.05 of current target mass at each Si

seed:
  2701

cycles:
  3

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3
```

Required comparisons:

```text
same as Step 13E.1:
  S0 -> S1
  S1 -> S2
  S2 -> S3
  S0 -> S3
  P@S0 vs P@S1
  P@S0 vs P@S2
  P@S1 vs P@S2
  response metric slope across exposure index 0, 1, 2
```

- [ ] Preserve same relative-drive policy:
  - same S0-derived profile shape,
  - same pulse fraction,
  - same target anchor,
  - same envelope,
  - same response windows.
- [ ] Record mass policy per cycle:
  - target mass at `Si`,
  - pulse mass at cycle `i`,
  - pulse fraction at cycle `i`,
  - profile hash reused at each cycle.
- [ ] Compare directly against Step 13E.1:
  - if 13E.1 response grows but 13E.2 does not, input amplification is likely dominant,
  - if both show target-specific aftereffect, repeated engagement is more plausible,
  - if neither shows G3/G4, repeated checkpoint-boundary loading remains insufficient.
- [ ] Preserve claim language:
  - this is same relative-drive policy, not same absolute perturbation,
  - no candidate geometric learning without G4,
  - no exact replay claim beyond `C_initialized_replay_only`.

Acceptance:
- Step 13E.2 requires no v22 solver change if implemented through checkpoint export,
  target-mass measurement, init-field perturbation, and replay.
- Step 13E.2 must not be merged with 13E.1 because their perturbation equivalence
  policies differ.
- If 13E.2 recomputes pulse mass from `Si`, reports must label this as relative
  drive policy, not fixed perturbation.
- G3/G4 gates and active-null controls remain unchanged.

Planned artifacts:
- `experiments/configs/p29_step13e2_repeated_relative_mass_chain_protocol_v1.json`
- `experiments/scripts/p29_run_step13e2_repeated_relative_mass_chain.py`
- `experiments/scripts/p29_analyze_step13e2_repeated_chain.py`
- `outputs/p29/step13e2-repeated-relative-mass-chain-v1/p29_step13e2_repeated_relative_mass_chain_summary.md`

## Step 14 - Conditional G3/G4 Failure / Late-Effect Decomposition

Prerequisite:

```text
Step 14 is activated if either:
  A. Step 13A closes with G3_emitted_count = 0 and G4_emitted_count = 0
     across all valid completed search-matrix rows; or
  B. Step 13E fixed-absolute chains emit late G3/G4 while matched
     relative-mass controls do not emit G3/G4.
```

Purpose:

```text
Determine why Paper-29 aftereffect evidence stops at G0-G2 instead of
regionalizing to G3 or surviving active-null competition at G4.

If Step 13E produces fixed-absolute late G3/G4 emissions, determine whether the
late effect is depletion/input amplification, substrate susceptibility,
destabilization/scarring, geometry-mediated response shift, persistent-geometry
with depleted coherence, broad active-null co-response, or run-specific anomaly.
```

- [ ] Verify Step 13 is fully closed before activation:
  - completed rows are separated from partial/failed rows,
  - failed infrastructure rows are rerun or excluded with reason codes,
  - no G3/G4-emitting row exists among valid rows, or any G3/G4-emitting row is
    explicitly identified as a Step-13E fixed-absolute late-effect candidate.
- [ ] Classify each valid Step-13 row by highest emitted rung:
  - G0-only state aftereffect,
  - G1 response aftereffect,
  - G2 diagnostic geometry/readback association,
  - G3 region-specific aftereffect,
  - G4 active-null-replicated aftereffect.
- [ ] For rows that stop below G3, classify the failure mode:
  - `F1_global_or_envelope_wide_aftereffect`,
  - `F2_shifted_or_local_null_also_changes`,
  - `F3_active_null_too_competitive`,
  - `F4_response_change_not_geometry_mediated`,
  - `F5_metric_channel_mismatch`,
  - `F6_C_only_replay_ceiling`,
  - `F7_infrastructure_or_artifact_failure`.
- [ ] For Step-13E fixed-absolute late-effect candidates, classify competing
  mechanism hypotheses without promotion:
  - `L1_depletion_or_input_amplification_candidate`,
  - `L2_substrate_susceptibility_candidate`,
  - `L3_destabilization_or_scarring_candidate`,
  - `L4_geometry_mediated_response_shift_candidate`,
  - `L5_persistent_geometry_depleted_coherence_candidate`,
  - `L6_global_or_active_null_co_response_candidate`,
  - `L7_run_specific_or_unresolved_candidate`.
- [ ] Test the persistent-geometry / depleted-coherence hypothesis:
  - compute C mass trajectories for target masks across S0/S1/S2/S3,
  - compute C mass trajectories for active-null masks across S0/S1/S2/S3,
  - identify basin-bottom or high-C pocket subregions inside or near the target,
  - compare C mass in target mask vs basin-bottom/high-C pocket subregions,
  - compare structure/readback persistence even when target C mass is depleted,
  - check whether L1d/L1r/L2t/L4rb proxies remain present while C redistributes,
  - track whether lost target-mask C appears in nearby pockets, active nulls, or
    whole-field drift.
- [ ] Add a fixed-vs-relative stimulus audit:
  - fixed absolute pulse mass vs current target C mass,
  - fixed absolute pulse mass vs basin-bottom/high-C pocket mass,
  - relative-mass pulse magnitude over chain transitions,
  - dipole negative-lobe clipping and resulting net-mass drift,
  - whether late G3/G4 tracks pulse/current-mass ratio or persistent
    geometry/readback strength.
- [ ] Emit a gate-failure table with:
  - row id,
  - target region,
  - pulse strength,
  - seed,
  - highest rung,
  - failed gate,
  - target metric,
  - shifted/local-null metric,
  - max eligible active-null metric,
  - target-minus-null margins,
  - failure class.
- [ ] Emit a late-effect table where applicable with:
  - pulse profile and schedule,
  - transition pair,
  - target C mass,
  - active-null C mass,
  - basin-bottom/high-C pocket mass,
  - structure/readback persistence metrics,
  - fixed/relative pulse normalization metrics,
  - dipole clipping metrics,
  - G3/G4 margins,
  - unresolved mechanism labels.
- [ ] Separate scientific failures from infrastructure failures:
  - post-run animation/finalization failures,
  - missing checkpoint artifacts,
  - missing analyzer summaries,
  - invalid or partial rows.
- [ ] Preserve the Step-12 and Step-13 claim boundary:
  - no candidate geometric learning claim without G4,
  - no G5 persistence interpretation,
  - no G6 functional-retuning interpretation,
  - no G7 learning-profile interpretation.
- [ ] Recommend the next experimental branch based on dominant failure class:
  - refine masks / geometry qualification,
  - adjust perturbation locality or amplitude,
  - test alternate metric channels such as support depth, leakage, return time, L4rb, or curvature-update deltas,
  - strengthen replay authority only if C-only replay ceiling dominates,
  - stop or redesign if active nulls erase all target specificity.
  - if persistent geometry with depleted coherence is supported, define a
    follow-up protocol that perturbs basin-bottom/high-C pockets separately
    from the authored/qualified target mask,
  - if fixed-absolute susceptibility is supported, classify it separately from
    normalized-dose aftereffects and require replication across pulse profiles,
    seeds, or regions before any candidate-learning language.

Acceptance:
- Step 14 must not be run while Step 13 is still incomplete unless explicitly labeled as an interim diagnostic.
- Step 14 must not reinterpret absent G3/G4 evidence as weak positive evidence.
- Step 14 must not promote fixed-absolute late G3/G4 to candidate geometric
  learning unless matched controls and mechanism evidence justify it under the
  Paper-29 claim boundary.
- Step 14 must emit a concrete next-branch recommendation tied to the observed failure classes.
- If any valid non-13E row emits G3 or G4, Step 14 is skipped or re-scoped as a
  positive-candidate analysis instead of failure decomposition.

Planned artifacts:
- `experiments/scripts/p29_build_step14_late_effect_decomposition.py`
- `outputs/p29/step14-late-effect-decomposition-v1/p29_step14_late_effect_decomposition_summary_v1.json`
- `outputs/p29/step14-late-effect-decomposition-v1/p29_step14_late_effect_decomposition.md`

Execution record, 2026-05-14:

```text
Step 14 executed on the completed curvature-weighted, axis-ramp, and dipole
13E.1/13E.2 matched chains.

Verdict:
  fixed_absolute_late_effect_replicates_relative_mass_blocks_promotion

Measured outcome:
  fixed-absolute late S2-S3 G4 chains: 3 / 3
  relative-mass late S2-S3 G4 chains: 0 / 3
  candidate geometric learning emitted: false

Main evidence:
  target-mask C mass drops to roughly 0.18% of S0 by S1 across tested chains;
  fixed-absolute chains can concentrate remaining target C into a smaller high-C
  pocket by S3;
  fixed-absolute repeated dipole becomes net-positive after S0 due to negative
  lobe clipping;
  relative-mass chains erase late G3/G4 emissions.

Boundary:
  the fixed-absolute late effect remains unclassified;
  persistent geometry with depleted coherence remains a live hypothesis;
  no candidate learning, normalized-dose aftereffect, or mechanism-classified
  claim is emitted.
```

## Step 15 - Fixed-Absolute Late-Effect Field/Readback Follow-Up

Prerequisite:

```text
Step 14 has emitted:
  fixed_absolute_late_effect_replicates_relative_mass_blocks_promotion

and Step 14 did not emit:
  candidate geometric learning
  normalized-dose aftereffect
  mechanism-classified fixed-absolute effect
```

Purpose:

```text
Compare field and readback trajectories behind the fixed-absolute late effect
before any broader Paper-29 run expansion.
```

Primary hypothesis under test:

```text
persistent_geometry_depleted_coherence:
  the qualified target geometry/readback structure may persist while C coherence
  is redistributed away from the authored target mask and/or concentrated into
  small basin-bottom/high-C pockets.
```

Competing hypotheses:

```text
depletion_or_input_amplification
substrate_susceptibility
destabilization_or_scarring
geometry_mediated_response_shift
global_or_active_null_co_response
run_specific_or_unresolved
```

- [ ] Pair each fixed-absolute chain with its matched relative-mass chain by:
  - pulse profile,
  - target region,
  - seed,
  - envelope,
  - response windows.
- [ ] Compare native C trajectories:
  - target mask C mass,
  - companion target C mass,
  - active-null C mass,
  - target/active-null mass ratios,
  - whole-field C mass context.
- [ ] Compare high-C pocket trajectories:
  - S0-defined top-C pocket fraction inside the target,
  - dynamic top-C pocket fraction inside the target,
  - pocket concentration changes across S0/S1/S2/S3/S4.
- [ ] Compare readback trajectories:
  - target rb-term final mean,
  - active-null rb-term final mean,
  - target/active-null rb ratios,
  - whether rb-term persists when target C mass is depleted.
- [ ] Compare transition gates:
  - fixed vs relative S0-S1,
  - fixed vs relative S1-S2,
  - fixed vs relative S2-S3,
  - fixed vs relative S0-S3,
  - target-minus-active-null margins.
- [ ] Include pulse-shape diagnostics:
  - fixed/relative pulse mass,
  - pulse/current-target-mass ratio,
  - dipole negative-lobe clipping,
  - net-mass drift for nominally signed pulses.
- [ ] Classify only mechanism-support status:
  - `supports_persistent_geometry_depleted_coherence_hypothesis`,
  - `supports_fixed_absolute_susceptibility_hypothesis`,
  - `supports_global_or_active_null_co_response`,
  - `unresolved_requires_map_inspection_or_new_run`.
- [ ] Preserve blocked claims:
  - no candidate geometric learning,
  - no normalized-dose aftereffect,
  - no cognitive or semantic learning,
  - no mechanism closure without follow-up evidence.

Acceptance:
- Step 15 may strengthen or weaken mechanism hypotheses.
- Step 15 must not promote a Paper-29 learning claim.
- Step 15 must emit paired fixed-vs-relative tables, not only prose.
- Step 15 must recommend the next branch:
  - map inspection,
  - basin-pocket perturbation,
  - active-null replicated rerun,
  - or broader micro-panel expansion.

Planned artifacts:
- `experiments/scripts/p29_build_step15_field_readback_followup.py`
- `outputs/p29/step15-field-readback-followup-v1/p29_step15_field_readback_followup_summary_v1.json`
- `outputs/p29/step15-field-readback-followup-v1/p29_step15_field_readback_followup.md`

Execution record, 2026-05-14:

```text
Step 15 executed over the same three matched fixed/relative profile pairs used
by Step 14.

Verdict:
  fixed_absolute_susceptibility_and_depleted_coherence_supported_non_promoting

Mechanism support:
  fixed_absolute_susceptibility_supported
  persistent_geometry_depleted_coherence_supported_as_hypothesis
  signed_pulse_class_changes_under_fixed_absolute_depletion

Measured outcome:
  fixed late G4 profiles: 3 / 3
  relative late G4 profiles: 0 / 3
  S1 target depletion below 1% of S0: true for all tested profiles
  S3 fixed-pocket fraction exceeds matched relative schedule: true for all
    tested profiles

Boundary:
  candidate geometric learning emitted: false
  normalized-dose aftereffect emitted: false
  closed mechanism classification emitted: false

Recommended next branch:
  basin_pocket_vs_authored_mask_perturbation_or_map_inspection_before_broadening
```

## Current Status

Steps 1-12 are complete.
The 29C native `C` checkpoint prerequisite is satisfied for
`C_initialized_replay_only` execution.

Next valid action:

```text
Replicate Step 17 across at least another seed, source pocket, or active-null
pocket before considering candidate geometric learning language.
```

## Step 16 - Basin-Pocket vs Authored-Mask Map Inspection

Prerequisite:

```text
Step 15 recommends:
  basin_pocket_vs_authored_mask_perturbation_or_map_inspection_before_broadening
```

Purpose:

```text
Determine whether the fixed-absolute late effect localizes to a compact high-C
pocket inside the authored/qualified target mask, and whether that pocket is
separable enough to become a controlled perturbation target.
```

Rationale:

```text
Step 15 suggests that the authored target mask loses most C coherence while
fixed-absolute schedules retain or concentrate a larger fraction of remaining C
in a smaller high-C pocket. Before perturbing that pocket, Paper 29 must check
whether it is a stable, localized target or just a threshold artifact.
```

- [ ] Build target and active-null masks at native resolution.
- [ ] For each matched fixed/relative profile pair:
  - compute S0, S1, S2, S3, S4 high-C pocket masks inside the authored target,
  - compute pocket area, mass fraction, centroid, compactness proxy, and overlap
    with S0 pocket,
  - compute the same pocket metrics for active-null regions where available.
- [ ] Compare fixed vs relative schedules:
  - S3/S4 pocket concentration,
  - fixed-vs-relative pocket centroid shift,
  - fixed-vs-relative pocket overlap with S0 pocket,
  - target pocket concentration vs active-null pocket concentration.
- [ ] Emit pocket-mask artifacts for possible follow-up perturbation:
  - fixed S3 dynamic high-C pocket mask,
  - fixed S4 dynamic high-C pocket mask,
  - matched relative dynamic pocket masks,
  - mask metadata and hashes.
- [ ] Classify targetability:
  - `basin_pocket_target_ready`,
  - `basin_pocket_present_but_unstable`,
  - `active_null_pockets_equally_strong`,
  - `pocket_not_separable_from_authored_mask`.
- [ ] Preserve boundary:
  - no candidate learning,
  - no perturbation result from map inspection alone,
  - no mechanism closure without a controlled pocket-vs-mask perturbation.

Acceptance:
- Step 16 must emit map-derived pocket metrics and mask artifacts.
- Step 16 must say whether a Step-17 pocket-vs-authored-mask perturbation is
  justified.
- Step 16 must not broaden the P29 matrix or emit G-rung evidence.

Planned artifacts:
- `experiments/scripts/p29_build_step16_basin_pocket_map_inspection.py`
- `outputs/p29/step16-basin-pocket-map-inspection-v1/p29_step16_basin_pocket_map_inspection_summary_v1.json`
- `outputs/p29/step16-basin-pocket-map-inspection-v1/p29_step16_basin_pocket_map_inspection.md`
- `outputs/p29/step16-basin-pocket-map-inspection-v1/masks/*.npz`

Execution record, 2026-05-14:

```text
Step 16 executed on the completed fixed/relative chain artifacts.

Verdict:
  basin_pocket_target_ready_non_promoting

Measured outcome:
  fixed S3 pocket fraction exceeds relative S3 pocket fraction in all tested
  profiles;
  active-null pockets are not competitive under the declared pocket metric;
  pocket mask artifacts were emitted for fixed and relative S3/S4 states.

Profile deltas:
  axis_ramp_load:
    fixed S3 pocket fraction: 0.212430
    relative S3 pocket fraction: 0.103632
    fixed-relative: +0.108798

  curvature_strength_weighted_load:
    fixed S3 pocket fraction: 0.370473
    relative S3 pocket fraction: 0.107510
    fixed-relative: +0.262964

  mass_redistribution_dipole:
    fixed S3 pocket fraction: 0.348954
    relative S3 pocket fraction: 0.110624
    fixed-relative: +0.238330

Boundary:
  map inspection emits no G-rung evidence and no candidate learning claim.

Recommended next branch:
  run_controlled_basin_pocket_vs_authored_mask_micro_panel
```

## Step 17 - Controlled Basin-Pocket vs Authored-Mask Micro-Panel

Prerequisite:

```text
Step 16 emitted:
  basin_pocket_target_ready_non_promoting
```

Purpose:

```text
Test whether perturbing the localized high-C basin pocket produces a different
aftereffect trajectory than perturbing the full authored/qualified target mask.
```

Design:

```text
Use the strongest Step-16 pocket target first:
  pulse_profile source = curvature_strength_weighted_load
  schedule source = 13E.1_fixed_absolute
  state = S3
  mask = dynamic top-10 C pocket inside east_organelle_pressure_baffle

Compare against:
  authored full target mask perturbation,
  matched relative-mass control,
  active-null pocket control if available.
```

- [ ] Define a mask-backed perturbation mode that consumes a Step-16 pocket mask
  without changing solver semantics.
- [ ] Run a minimal C-initialized replay micro-panel:
  - pocket mask perturbation,
  - authored-mask perturbation,
  - optional active-null pocket perturbation,
  - fixed absolute and relative-mass schedules where applicable.
- [ ] Preserve pulse equivalence:
  - same total positive mass unless explicitly testing relative dose,
  - same source state,
  - same envelope,
  - same response windows.
- [ ] Analyze with Steps 8-11 and compare with Step-15/16 metrics.
- [ ] Block claims:
  - no candidate learning unless G4 survives active-null control,
  - no mechanism closure from a single pocket row,
  - no semantic or cognitive learning.
- [ ] Record target-object type for every row:
  - `authored_target`,
  - `evolved_pocket`,
  - `active_null_pocket`.
- [ ] Keep authored-target, evolved-pocket, and active-null-pocket evidence
  separate:
  - an evolved-pocket G3/G4 result does not automatically promote the authored
    target,
  - an authored-target result does not explain the pocket without pocket
    readback,
  - active-null pockets are the hard comparator for evolved-pocket specificity.

Acceptance:
- Step 17 must say whether the basin pocket behaves differently from the full
  authored target mask under the same pulse mass policy.
- Step 17 must keep pocket perturbation evidence separate from map-inspection
  evidence.
- Step 17 may recommend a broader micro-panel only if the pocket-vs-mask
  contrast is informative.

Planned artifacts:
- `experiments/configs/p29_step17_basin_pocket_micro_panel_protocol_v1.json`
- `experiments/scripts/p29_build_step17_basin_pocket_micro_panel_summary.py`
- `outputs/p29/step17-basin-pocket-micro-panel-v1/p29_step17_basin_pocket_micro_panel_summary_v1.json`
- `outputs/p29/step17-basin-pocket-micro-panel-v1/p29_step17_basin_pocket_micro_panel.md`

Execution record, 2026-05-14:

```text
Step 17 executed the minimal controlled comparison from the same S3 source state.

Source:
  curvature_strength_weighted_load / 13E.1_fixed_absolute / S3 checkpoint

Fixed pulse mass:
  38.64005737304688

Rows:
  basin_pocket:
    Step-16 S3 dynamic top-10 pocket mask

  authored_mask:
    full east_organelle_pressure_baffle source-defined mask

Verdict:
  basin_pocket_outperforms_authored_mask_non_promoting

Primary region outcome:
  basin_pocket:
    G3: emitted
    G4: emitted
    target_C_response_delta: 0.458435
    target_minus_active: +0.221629
    target_minus_shifted: +0.217841

  authored_mask:
    G3: failed_margin
    G4: failed_margin
    target_C_response_delta: 0.140165
    target_minus_active: -0.359226
    target_minus_shifted: -0.258065

Companion target outcome:
  basin_pocket also emitted G3/G4 for east_organelle_moderate_membrane;
  authored_mask failed G3/G4 for east_organelle_moderate_membrane.

Boundary:
  candidate geometric learning emitted: false
  mechanism closure emitted: false
  single-seed pocket-specific result only

Paper-level meaning:
  The current P29 interpretation is that the behaviorally responsive aftereffect
  target may be the evolved high-C basin pocket inside the authored scaffold,
  not the full authored region. This matches current field-phenomenology
  observations but remains a first-observation hypothesis requiring replication
  before candidate geometric learning language is allowed.
```

## Step 18 - Seed Replication of Evolved-Pocket vs Authored-Target Contrast

Prerequisite:

```text
Step 17 emitted:
  basin_pocket_outperforms_authored_mask_non_promoting
```

Purpose:

```text
Test whether the evolved-pocket vs authored-target contrast survives at least
one additional seed before considering broader pocket-specific aftereffect
language.
```

Execution record, 2026-05-14:

```text
Seed:
  2702

Source:
  curvature_strength_weighted_load / 13E.1_fixed_absolute / S3 checkpoint

Fixed pulse mass:
  38.64005737304688

Target-object comparison:
  evolved_pocket:
    seed-2702 Step-16 S3 dynamic top-10 pocket mask

  authored_target:
    full east_organelle_pressure_baffle source-defined mask

Verdict:
  basin_pocket_outperforms_authored_mask_non_promoting

Primary region outcome:
  evolved_pocket:
    G3: emitted
    G4: emitted
    target_C_response_delta: 0.519118
    target_minus_active: +0.273047
    target_minus_shifted: +0.269295

  authored_target:
    G3: failed_margin
    G4: failed_margin
    target_C_response_delta: 0.148681
    target_minus_active: -0.360260
    target_minus_shifted: -0.283382

Companion target outcome:
  evolved_pocket also emitted G3/G4 for east_organelle_moderate_membrane;
  authored_target failed G3/G4 for east_organelle_moderate_membrane.

Boundary:
  candidate geometric learning emitted: false
  mechanism closure emitted: false
  two-seed pocket-specific support only

Next control need:
  active-null pocket controls or a different source pocket before broadening
  candidate geometric learning language.
```

## Step 19 - Active-Null Pocket Control

Prerequisite:

```text
Step 18 preserved the evolved-pocket vs authored-target contrast on seed 2702.
```

Purpose:

```text
Test whether comparable active-null pockets can reproduce the evolved-pocket
G4 signal, or whether they remain regional-only controls.
```

Execution record, 2026-05-14:

```text
Seed:
  2702

Source:
  curvature_strength_weighted_load / 13E.1_fixed_absolute / S3 checkpoint

Fixed pulse mass:
  38.64005737304688

Target-object controls:
  evolved_pocket:
    east_organelle_pressure_baffle S3 top-10 C pocket

  active_null_pocket_west:
    west_organelle_pressure_baffle S3 top-10 C pocket

  active_null_pocket_south:
    south_organelle_pressure_baffle S3 top-10 C pocket

Verdict:
  active_null_pocket_controls_block_broad_pocket_promotion_but_support_specificity

Primary region outcome:
  evolved_pocket:
    G3: emitted
    G4: emitted
    target_C_response_delta: 0.519118
    target_minus_active: +0.273047

  active_null_pocket_west:
    G3: emitted
    G4: failed_margin
    target_C_response_delta: 0.671273
    target_minus_active: +0.013368

  active_null_pocket_south:
    G3: emitted
    G4: failed_margin
    target_C_response_delta: 0.670914
    target_minus_active: -1.005239

Companion target outcome:
  evolved_pocket emitted G3/G4 for east_organelle_moderate_membrane;
  both active-null pockets emitted G3 but failed G4 for
  east_organelle_moderate_membrane.

Boundary:
  candidate geometric learning emitted: false
  mechanism closure emitted: false
  broad pocket-learning claim emitted: false

Interpretation:
  active-null pockets are responsive but not active-null-replicated specific.
  This supports the evolved-pocket specificity boundary without promoting a
  candidate learning claim.
```

## Step 20 - Evolved-Pocket Support Handoff

Status:

```text
completed_seed2703_evolved_pocket_support
```

Handoff artifact:

```text
experiments/papers/29E-LearningAftereffectHandoff.md
```

Purpose:

```text
Freeze the exact next run sequence needed to support the evolved-pocket result
against authored-target and active-null-pocket comparators, and define the
minimum gate before moving to G5/G6.
```

Next run root:

```text
outputs/p29/step20-evolved-pocket-support-v1/seed2703
```

Next run sequence:

```text
1. seed-2703 13E.1 fixed-absolute checkpoint chain,
2. seed-2703 S3 top-10 C evolved-pocket extraction,
3. seed-2703 evolved-pocket replay row,
4. seed-2703 authored-target replay comparator,
5. seed-2703 west/south active-null-pocket replay controls,
6. Step 8-11 analyzers for every row,
7. only then decide whether G5/G6 persistence/retuning is reachable.
```

Promotion boundary:

```text
If seed 2703 repeats the pattern, P29 may freeze replicated evolved-pocket
specificity. Candidate geometric learning, G5 persistence, and G6 functional
retuning remain blocked until the G5/G6 gate is run on G4-positive pocket rows.
```

Execution record, 2026-05-18:

```text
Root:
  outputs/p29/step20-evolved-pocket-support-v1/seed2703

Summary:
  outputs/p29/step20-evolved-pocket-support-v1/seed2703/p29_step20_seed2703_evolved_pocket_support_summary_v1.json
  outputs/p29/step20-evolved-pocket-support-v1/seed2703/p29_step20_seed2703_evolved_pocket_support_summary_v1.md

Verdict:
  seed2703_evolved_pocket_specificity_replicated_against_authored_and_active_null_pockets
```

Measured outcome:

```text
evolved_pocket / east_organelle_pressure_baffle:
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.953090
  target_minus_shifted: +0.699288
  target_minus_active: +0.699894

evolved_pocket / east_organelle_moderate_membrane:
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.846277
  target_minus_shifted: +0.593062
  target_minus_active: +0.593080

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
Seed 2703 replicates the evolved-pocket specificity pattern. Across seeds
2701, 2702, and 2703, the behaviorally responsive object is the evolved S3
high-C pocket rather than the full authored target mask. Active-null pockets can
produce regional G3 response, but they do not reproduce the G4 active-null
replicated margin.
```

Boundary:

```text
candidate_geometric_learning_emitted: false
G5_persistence_claim_emitted: false
G6_functional_retuning_claim_emitted: false

Safe current claim:
  three-seed support for evolved-pocket specificity under the fixed-absolute
  curvature-strength S3 condition.
```

Implementation note:

```text
Step 16 now persists active-null pocket masks for S3/S4 in addition to target
pocket masks. This removes the prior ad hoc active-null pocket reconstruction
step.
```

Handoff correction:

```text
Step 16 consumes the Step-13E chain manifest, not the individual pair manifests.
The Step-7 harness rejects --stage-parallel combined with --max-workers > 1.
```

## Step 21 - Evolved-Pocket G5/G6 Persistence and Functional-Retuning Synthesis

Status:

```text
completed
```

Purpose:

```text
Aggregate G5/G6 diagnostics across the three G4-positive evolved-pocket seeds
and determine whether persistence/retuning language is now supported for the
evolved-pocket rows.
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
east_organelle_pressure_baffle:
  seeds: 3
  G5: 3/3
  G6: 3/3
  persistence_proxy_min: 1.000000
  target_active_min: +0.221629
  target_active_mean: +0.398190
  support_depth_mean: 0.643548

east_organelle_moderate_membrane:
  seeds: 3
  G5: 3/3
  G6: 3/3
  persistence_proxy_min: 1.000000
  target_active_min: +0.350332
  target_active_mean: +0.434971
  support_depth_mean: 0.680329
```

Interpretation:

```text
Across the three G4-positive evolved-pocket seeds, the persistence proxy is full
and support-depth / active-null-specific retuning is strong-positive. This
supports a bounded G5/G6 diagnostic state for evolved-pocket rows.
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
G5/G6 promoted only for evolved-pocket rows.
G6 means support-depth / active-null-specific retuning.
Flux-response retuning remains mixed_or_neutral.
Operator-retuning remains mixed_or_neutral.
Candidate geometric learning claim emitted: false.
Mechanism closure emitted: false.
```

Next valid actions:

```text
1. Step 20B - different pocket-source support probe.
2. Step 22 - stricter delayed-window / decay / reversal probe for G5/G6.
```

## Step 20B - Different Pocket-Source Support Probe

Status:

```text
completed_seed2703_moderate_membrane_source
```

Purpose:

```text
Test whether evolved-pocket specificity is unique to the pressure-baffle source
path, or whether a different pocket source can reproduce the authored/active-null
control pattern.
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
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.918466
  target_minus_shifted: +0.686050
  target_minus_active: +0.686069

moderate_evolved_pocket / east_organelle_pressure_baffle:
  G3: emitted
  G4: emitted
  target_C_response_delta: 0.721900
  target_minus_shifted: +0.487822
  target_minus_active: +0.489504

moderate_authored_target:
  G3/G4 failed for both target regions.

moderate_active_null_pocket_west:
  G3 emitted for both target regions;
  G4 failed for both target regions.

moderate_active_null_pocket_south:
  G3 emitted for both target regions;
  G4 failed for both target regions.
```

Interpretation:

```text
The evolved-pocket specificity pattern is not unique to the pressure-baffle
source path. In seed 2703, a moderate-membrane source pocket reproduces the same
core structure: evolved pocket passes G4, authored target fails, and active-null
pockets remain G3-only.
```

Boundary:

```text
This is single-seed different-source support, not cross-seed generality for the
moderate-membrane source. Candidate geometric learning and mechanism closure
remain blocked.
```

Next valid actions:

```text
1. Replicate Step 20B on seeds 2701 and 2702.
2. Or run Step 22 delayed-window / decay / reversal probe on the already
   three-seed pressure-baffle source.
```

## Step 23 - Pocket Size and Selection-Bias Control

Status:

```text
completed_seed2703_same_area_controls
```

Purpose:

```text
Test whether evolved-pocket wins are due to geometry-specific aftereffect, or
whether same-area selected subregions inside the authored scaffold can also
produce G3/G4.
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
pressure_random_same_area:
  G4 emitted for both target regions.

pressure_lowC_same_area:
  G4 emitted for east_organelle_pressure_baffle;
  target-active margin +0.911443, stronger than pressure_evolved +0.699894.

moderate_random_same_area:
  G4 emitted for both target regions.

moderate_lowC_same_area:
  G4 emitted for both target regions.
```

Interpretation:

```text
Step 23 blocks unique evolved-pocket superiority. The active-null pocket
controls still show that arbitrary active pockets fail G4, but same-area
subregions inside the authored scaffold can also emit G4. The current best
object is authored-scaffold-internal localized susceptibility / geometric
aftereffect, not exclusive high-C evolved-pocket learning.
```

Boundary:

```text
unique_evolved_pocket_superiority_claim_emitted: false
size_neutrality_claim_emitted: false
candidate_geometric_learning_claim_emitted: false
mechanism_closure_emitted: false
```

Next valid action:

```text
Step 24 - fingerprint-compatible continuation probe before stronger learning
language.
```

## Step 24 - Fingerprint-Compatible Continuation Probe

Status:

```text
completed_seed2703
```

Purpose:

```text
Test whether later responsive subregions can be selected by compatibility with
the original authored-region geometric fingerprint, rather than by high-C pocket
selection alone.
```

Artifacts:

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

Interpretation:

```text
Step 24 strengthens the authored-scaffold-internal susceptibility interpretation.
Geometry-only fingerprint masks had zero overlap with the high-C evolved pocket
but still emitted G4. Geometry-times-laterC masks overlapped the high-C pocket
partially and also emitted G4.

Therefore the high-C evolved pocket is not the only viable localization.
Prior engagement appears to leave a scaffold-internal geometric susceptibility
field that can be exposed by fingerprint-compatible subregions inside the
authored scaffold.
```

Boundary:

```text
same_object_persisted_claim_emitted: false
unique_evolved_pocket_superiority_claim_emitted: false
size_neutrality_claim_emitted: false
candidate_geometric_learning_claim_emitted: false
mechanism_closure_emitted: false
```

Next valid action:

```text
Step 25 - cross-seed fingerprint-compatible susceptibility replication.
```

## Step 25 - Cross-Seed Fingerprint-Compatible Susceptibility Replication

Status:

```text
completed_primary_pressure_branch
```

Purpose:

```text
Replicate the Step 24 fingerprint-compatible authored-scaffold susceptibility
result across additional seeds, using the primary pressure-baffle branch.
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
seed2701 / pressure_fingerprint_geometry_only:
  pressure target-active margin +0.706814
  moderate target-active margin +0.750351

seed2701 / pressure_fingerprint_geometry_times_laterC:
  pressure target-active margin +0.634557
  moderate target-active margin +0.463432

seed2702 / pressure_fingerprint_geometry_only:
  pressure target-active margin +0.673272
  moderate target-active margin +0.918670

seed2702 / pressure_fingerprint_geometry_times_laterC:
  pressure target-active margin +0.875440
  moderate target-active margin +0.528154
```

Aggregate:

```text
east_organelle_pressure_baffle:
  4 / 4 Step-25 rows emitted G4
  min target-active margin +0.634557

east_organelle_moderate_membrane:
  4 / 4 Step-25 rows emitted G4
  min target-active margin +0.463432
```

Interpretation:

```text
Combined with Step 24 seed2703, the pressure-fingerprint result now has
three-seed support. This strengthens authored-scaffold-internal localized
geometric susceptibility, not same-object persistence or cognitive learning.
```

Boundary:

```text
candidate_geometric_learning_claim_emitted: false
same_object_persistence_claim_emitted: false
unique_evolved_pocket_superiority_claim_emitted: false
mechanism_closure_emitted: false
```

Next valid action:

```text
Step 26 - choose between moderate-source fingerprint replication and
delayed-window / decay / reversal testing for the pressure-fingerprint branch.
```

## Step 26 - Delayed-Window / Decay Probe for Pressure-Fingerprint Susceptibility

Status:

```text
completed_delay600_primary_pressure_branch
```

Purpose:

```text
Test whether the pressure-fingerprint G4 susceptibility survives a no-pulse
600-step recovery delay before the same fingerprint perturbation is replayed.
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
```

Policy split:

```text
geometry_only:
  pressure target G4 emitted 3 / 3 after delay600
  margins +0.088717, +0.117958, +0.095817

geometry_times_laterC:
  pressure target G4 emitted 2 / 3 after delay600
  margins +0.050046, +0.067857, +0.046065
```

Interpretation:

```text
The delayed-window probe does not erase the fixed-area signal completely, but
it sharply reduces it. The immediate pressure-fingerprint margins around +0.63
to +0.88 fall to weak delayed margins around +0.05 to +0.12, with one pressure
row falling below the G4 threshold.

This is a fixed-area delayed replay diagnostic. It does not by itself establish
decay of the same evolved structure, because the delayed structure may shrink,
shift, or reorganize inside the authored scaffold.
```

Boundary:

```text
candidate_geometric_learning_claim_emitted: false
same_object_persistence_claim_emitted: false
mechanism_closure_emitted: false
semantic_memory_claim_emitted: false
```

Next valid action:

```text
Step 27 - structure-stability and tracking gate before any stronger delay,
persistence, or decay interpretation.
```

## Step 27 - Structure-Stability and Tracking Gate

Status:

```text
completed_tracking_required
```

Purpose:

```text
Determine whether the fixed masks used by Step 26 remain valid delayed
carriers of the same structure, or whether delayed interpretation must use
tracked best-match masks.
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

Fixed-mask stability outcome:

```text
fixed mass retention ratio:
  min approximately 0.066
  max approximately 0.122

fixed region mass retention ratio:
  approximately 0.077 to 0.080 across seeds
```

Interpretation:

```text
Step 27 blocks same-object delay claims from Step 26 fixed masks. The Step 26
results remain useful as fixed-area delayed diagnostics, but they cannot support
same-object persistence, same-object decay, or G5/G6 temporal-aftereffect
language.

The positive part is that every row remains trackable under a delayed
best-match policy. The authored scaffold can still be used as the search domain,
but delayed claims must be made on tracked structures rather than fixed masks.
```

Boundary:

```text
candidate_geometric_learning_claim_emitted: false
same_object_persistence_claim_emitted: false
G5_persistence_claim_emitted: false
G6_functional_retuning_claim_emitted: false
```

Next valid action:

```text
Step 28 - tracked best-match delayed replay:
  use delayed best-match masks inside the authored scaffold;
  compare immediate vs delay600 on tracked structures;
  preserve active-null controls;
  only then reconsider G5/G6 persistence or retuning language.
```

## Step 28 - Tracked Best-Match Delayed Replay

Status:

```text
completed_non_promoting_active_null_signal
```

Purpose:

```text
Redo the Step-26 delayed branch under the Step-27 tracking result by applying
the replay perturbation to delayed best-match masks instead of fixed masks.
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
```

Selector split:

```text
geometry_times_C_best:
  active-null margin pass 3 / 3
  G4 emitted 0 / 3
  tracked margin min +0.085912
  tracked margin mean +0.091825

high_C_best:
  active-null margin pass 0 / 3
  G4 emitted 0 / 3
  tracked margin min +0.035815
  tracked margin mean +0.039747
```

Interpretation:

```text
Tracking materially changes the Step-26 interpretation. The delayed
geometry-times-C compatible pocket beats tracked active-null pockets in all
three seeds, but the shifted/local null remains stronger than the target in
the declared G3 comparison. Therefore this is not a full G3/G4 emission.

The delayed branch now supports a non-promoting active-null margin signal for
geometry-times-C compatible pockets. It does not support same-object
persistence, stable memory, G5 persistence, or G6 functional retuning.
```

Boundary:

```text
candidate_geometric_learning_claim_emitted: false
same_object_persistence_claim_emitted: false
G3_region_specific_aftereffect_emitted: false
G4_active_null_replicated_aftereffect_emitted: false
G5_persistence_claim_emitted: false
G6_functional_retuning_claim_emitted: false
```

Next valid action:

```text
Step 29 - shifted/local-null audit for tracked delayed pockets:
  determine whether the shifted/local null is sampling the same basin/channel,
  a neighboring compatible pocket, or a construction artifact from tiny
  downsampled masks. Do not promote G3/G4 until this conflict is resolved.
```

## Step 29 - Shifted/Local-Null Audit for Tracked Delayed Pockets

Status:

```text
completed_valid_local_null_blocker
```

Purpose:

```text
Audit whether the Step-28 shifted/local-null failure is caused by invalid null
construction or by a real lack of local regional specificity.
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

Selector split:

```text
geometry_times_C_best:
  valid but margin insufficient 3 / 3

high_C_best:
  valid but margin insufficient 3 / 3
```

Important row details:

```text
seed2701 geometry_times_C_best:
  target-minus-shifted -0.211974
  shifted mean C / target mean C 0.124247

seed2702 geometry_times_C_best:
  target-minus-shifted +0.037009
  shifted mean C / target mean C 0.107953

seed2703 geometry_times_C_best:
  target-minus-shifted -0.093246
  shifted mean C / target mean C 0.124163
```

Interpretation:

```text
The shifted/local nulls are not invalidated by same-pocket overlap, delayed
high-C pocket overlap, or stronger delayed-C context. In other words, the local
null conflict is a valid blocker under the current gate.

The tracked geometry-times-C delayed branch still shows active-null margin
signal, but it is not locally region-specific enough for G3/G4 promotion.
```

Boundary:

```text
G3_region_specific_aftereffect_emitted: false
G4_active_null_replicated_aftereffect_emitted: false
G5_persistence_claim_emitted: false
G6_functional_retuning_claim_emitted: false
candidate_geometric_learning_claim_emitted: false
```

Next valid action:

```text
Step 30 - decide whether to close the delay600 temporal branch as
active-null-positive but local-null-blocked, or search for a different target
or null family where tracked delayed pockets are both active-null-positive and
local-null-specific.
```

## Step 30 - Structured Aftereffect Target Search

Status:

```text
completed_candidates_found_requires_rerun
```

Purpose:

```text
Search existing Step-28 delayed replay fields for pockets that are more
locally specific than shifted nulls and still beat active nulls.
```

Artifact refs:

```text
Summary:
  outputs/p29/step30-structured-aftereffect-target-search-v1/p29_step30_structured_aftereffect_target_search_summary_v1.md
  outputs/p29/step30-structured-aftereffect-target-search-v1/p29_step30_structured_aftereffect_target_search_summary_v1.json

Candidate masks:
  outputs/p29/step30-structured-aftereffect-target-search-v1/candidate_masks/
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

Best response-top candidates:

```text
seed2703 / geometry_times_C_best / response_top:
  target C response +1.747474
  target-minus-shifted +1.593155
  target-minus-active +1.712032

seed2701 / geometry_times_C_best / response_top:
  target C response +1.697875
  target-minus-shifted +1.541826
  target-minus-active +1.665213

seed2702 / geometry_times_C_best / response_top:
  target C response +1.630522
  target-minus-shifted +1.478708
  target-minus-active +1.595437
```

Preferred structure-weighted rerun candidates:

```text
seed2701 / geometry_times_C_best / response_times_affinity:
  target C response +1.364377
  target-minus-shifted +1.182289
  target-minus-active +1.331724

seed2702 / geometry_times_C_best / response_times_affinity:
  target C response +1.131974
  target-minus-shifted +0.980326
  target-minus-active +1.096896

seed2703 / geometry_times_C_best / response_times_affinity:
  target C response +1.077565
  target-minus-shifted +0.911907
  target-minus-active +1.042133
```

Interpretation:

```text
The pressure scaffold contains sub-pockets with much stronger local specificity
than the Step-28 tracked masks. This supports the hypothesis that the earlier
failure was target-selection related rather than absence of structured
aftereffect.

However, Step 30 is post hoc discovery. The candidate masks were selected from
the observed response field, so they cannot emit G3/G4 until rerun as the
actual perturbation masks.
```

Boundary:

```text
G3_region_specific_aftereffect_emitted: false
G4_active_null_replicated_aftereffect_emitted: false
G5_persistence_claim_emitted: false
G6_functional_retuning_claim_emitted: false
candidate_geometric_learning_claim_emitted: false
```

Next valid action:

```text
Step 31 - candidate rerun:
  use the Step-30 response_times_affinity candidate masks as actual
  perturbation masks for seeds 2701, 2702, and 2703;
  preserve active-null and shifted/local-null gates;
  only promote if the rerun, not the discovery analysis, passes both gates.
```

## Step 31 - Structured Candidate Rerun

Status:

```text
completed_active_positive_local_null_blocked
```

Purpose:

```text
Test whether the Step-30 response_times_affinity discovery candidates remain
locally specific when used prospectively as actual perturbation masks.
```

Artifact refs:

```text
Summary:
  outputs/p29/step31-structured-candidate-rerun-v1/p29_step31_structured_candidate_rerun_summary_v1.md
  outputs/p29/step31-structured-candidate-rerun-v1/p29_step31_structured_candidate_rerun_summary_v1.json

Manifest:
  outputs/p29/step31-structured-candidate-rerun-v1/p29_step31_structured_candidate_rerun_manifest_v1.json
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

Rows:

```text
seed2701:
  target C response +0.158783
  target-minus-shifted -1.042290
  target-minus-active +0.129913

seed2702:
  target C response +0.156587
  target-minus-shifted -0.932922
  target-minus-active +0.127093

seed2703:
  target C response +0.181403
  target-minus-shifted -1.243193
  target-minus-active +0.148832
```

Interpretation:

```text
Step 31 removes the post hoc selection objection from Step 30. The result is
negative for local specificity: the prospective candidate still beats active
nulls, but shifted/local nulls respond much more strongly in all three seeds.

Therefore the pressure-scaffold delayed branch remains active-null-positive but
local-null-blocked. The current evidence does not support G3/G4 promotion and
cannot be used for G5/G6.
```

Boundary:

```text
G3_region_specific_aftereffect_emitted: false
G4_active_null_replicated_aftereffect_emitted: false
G5_persistence_claim_emitted: false
G6_functional_retuning_claim_emitted: false
candidate_geometric_learning_claim_emitted: false
```

Next valid action:

```text
Step 32 - close or redirect the pressure-scaffold delayed branch:
  either freeze it as active-null-positive/local-null-blocked,
  or search for a different scaffold/target class with local-null specificity
  before attempting G5/G6 again.
```

## Step 32 - Current Boundary Closeout

Status:

```text
completed_current_boundary_closeout
```

Purpose:

```text
Freeze the current Paper-29 result after Steps 1-31 and prevent further
promotion attempts on the pressure-scaffold delayed branch unless a new target
class or pre-response selection rule is introduced.
```

Verdict:

```text
pressure_scaffold_delayed_branch_active_null_positive_local_null_blocked
```

Established:

```text
1. The P29 replay/control/analyzer machinery works.
2. Active-null-positive geometric susceptibility exists in the pressure branch.
3. Fixed delayed masks are invalid for same-object persistence claims.
4. Tracked delayed geometry-times-C pockets preserve active-null margin signal.
5. Local shifted/null specificity does not survive.
6. Post hoc structured target discovery does not become predictive under rerun.
```

Blocked:

```text
G3 region-specific delayed aftereffect
G4 active-null-replicated delayed aftereffect
G5 persistence
G6 functional retuning
G7 learning-profile dynamics
candidate geometric learning
stable memory
cognitive or semantic learning
```

Current claim ceiling:

```text
diagnostic_geometric_susceptibility_only
```

Closeout interpretation:

```text
The pressure-scaffold delayed branch is not a candidate-geometric-learning
result. It is a useful boundary result: the field can show active-null-positive
susceptibility, but the effect is not locally specific enough under the
declared shifted/local-null gate.
```

Next valid action:

```text
Do not continue this pressure-scaffold delayed branch toward G5/G6.

Choose one:
  1. close Paper 29 as a methods-plus-boundary paper;
  2. start a new P29 branch with a different target/scaffold class selected by
     a pre-response structural rule that can plausibly pass local-null
     specificity before delay/persistence tests.
```
