# Paper 29C - Native Replay Checkpoint Implementation Checklist

Date: 2026-05-13

Companion to:

- `experiments/papers/29B-NativeReplayCheckpointGapForP29.md`
- `experiments/papers/29A-LearningAsGeometricAftereffect-ImplementationChecklist.md`
- `experiments/schemas/p29/p29_geometric_aftereffect_report_schema_v1.json`
- `simulations/active/simulation-v22-cuda.py`

## Execution Rule

This checklist implements infrastructure only.

It must not run Paper-29 learning experiments or emit aftereffect claims.

Core rule:

```text
freeze current v22 behavior first,
add default-off native C checkpoint export second,
prove default-off equivalence third,
only then allow Step 7 replay-harness execution.
```

## Non-Breaking Runtime Principle

The implementation must not change solver semantics.

Forbidden:

- changing PDE update equations,
- changing `step_core` semantics,
- changing detector thresholds,
- changing claim gates,
- changing source geometry,
- changing domain/homeostasis policy,
- changing default output payloads,
- adding runtime learning or memory variables,
- adding checkpoint-driven behavior to the solver path.

Allowed:

```text
default-off read-only native C checkpoint export
```

## Step 1 - Freeze Current v22 Behavior

- [x] Record current code hashes:
  - `simulations/active/simulation-v22-cuda.py`;
  - relevant readback/helper files;
  - P29 report schema/contract files if touched.
- [x] Record current default-off environment:
  - new checkpoint flag absent or `0`;
  - existing field-dump behavior unchanged.
- [x] Run focused tests before edits:
  - P29 schema fixture validation;
  - P28/P29 contract tests if available;
  - v22 smoke/runtime tests already used by the project.
- [x] Run a short default-off smoke run if feasible:
  - no checkpoint export flag;
  - ordinary v22 behavior;
  - record output keys and metadata.

Artifact:

- `experiments/configs/p29c_step1_v22_freeze_record_v1.json`
- `outputs/p29/step1-29c-v22-freeze-v1/p29c_step1_v22_freeze_record.md`

Acceptance:
- Freeze artifact records hashes, commands, outputs, and default-off field/checkpoint inventory.
- No checkpoint implementation begins until freeze evidence exists.

## Step 2 - Define Native C Checkpoint Contract

- [x] Add a versioned checkpoint contract artifact.
- [x] Define opt-in flag name.
- [x] Define default:
  - absent or `0` means no native `C` checkpoint is exported.
- [x] Define required checkpoint fields:
  - native-resolution scalar `C`;
  - step id;
  - seed;
  - runtime shape;
  - source landscape ref;
  - envelope id;
  - checkpoint role (`S0`, `S1`, or explicit declared checkpoint role);
  - compatibility marker for `--init-field`.
- [x] Define optional metadata:
  - domain/homeostat config refs;
  - readback field-dump refs;
  - perturbation id if checkpoint follows perturbation;
  - artifact hashes.
- [x] Define unsupported state explicitly:
  - operator runtime state is not restored by this checkpoint;
  - domain/homeostat dynamic state is not restored unless a later contract adds it;
  - random-state snapshot is not restored unless a later contract adds it.

Artifact:

- `experiments/configs/p29c_native_c_checkpoint_contract_v1.json`
- `outputs/p29/step2-29c-native-c-checkpoint-contract-v1/p29c_native_c_checkpoint_contract.md`

Acceptance:
- Contract states that the checkpoint authorizes `C_only` replay unless additional state is explicitly captured.
- Contract states that operator-state and exact domain-state claims remain downgraded.

## Step 3 - Add Default-Off Flag Plumbing

- [x] Add flag parsing without changing defaults.
- [x] Include flag state in run metadata when available.
- [x] Do not alter solver constants, runtime knobs, source geometry, detectors, or claim gates.
- [x] Do not alter return values from `step_core`, metric update functions, or the main loop.

Artifact:

- `experiments/configs/p29c_step3_default_off_flag_plumbing_summary_v1.json`
- `outputs/p29/step3-29c-default-off-flag-plumbing-v1/p29c_step3_default_off_flag_plumbing.md`

Closeout:

```text
29C Step 3 validates checkpoint configuration parsing only.
It does not produce replayable artifacts and does not change replay authority.
```

Acceptance:
- With flag absent/false, no checkpoint artifact is emitted.
- With flag absent/false, existing field dumps and telemetry are unchanged.
- With flag true but no checkpoint step requested, behavior is explicit and non-crashing.

## Step 4 - Add Read-Only Native C Checkpoint Export

- [x] Export native-resolution `C` only at declared checkpoint steps.
- [x] Save in `.npz` form compatible with existing or declared `--init-field` loading.
- [x] Preserve dtype, shape, and coordinate convention.
- [x] Include metadata sidecar or embedded metadata sufficient for audit.
- [x] Do not downsample checkpoint `C`.
- [x] Do not export readback-only `C` and call it native restart state.

Acceptance:
- Default-off emits no checkpoint.
- Default-on emits native-resolution checkpoint at declared step.
- Checkpoint contains enough metadata to identify seed, step, source, envelope, and role.

Artifacts:
- `experiments/configs/p29c_step4_read_only_native_c_export_summary_v1.json`
- `outputs/p29/step4-29c-read-only-native-c-export-v2/p29c_step4_read_only_native_c_export.md`

Closeout:

```text
29C Step 4 adds read-only native C checkpoint export behind the strict
default-off flag. Default-off emits no checkpoint artifacts and preserves the
existing field dump inventory. Default-on emits requested `C0` checkpoints plus
audit-complete JSON sidecars, but does not by itself authorize P@S1 execution.
```

## Step 5 - Add Init-Field Compatibility Check

- [x] Verify exported checkpoint can be consumed as an init field.
- [x] Verify shape and dtype compatibility.
- [x] Verify no source geometry or solver parameters are silently changed during reload.
- [x] Record replay authority as `C_only` unless additional state is captured.

Acceptance:
- A checkpoint exported at a declared step can initialize a subsequent v22 run.
- Reloaded run records provenance pointing to the checkpoint artifact.
- Reload does not claim exact operator/domain/random-state restore.

Artifacts:
- `experiments/configs/p29c_step5_init_field_compatibility_summary_v1.json`
- `outputs/p29/step5-29c-init-field-compatibility-v2/p29c_step5_init_field_compatibility.md`

Closeout:

```text
29C Step 5 validates that a Step-4 native `C0` checkpoint can initialize a
subsequent v22 run through the contracted init-field path. Loaded initial `C`
equals the checkpoint `C0` exactly in the smoke check, and replay authority is
bounded to `C_initialized_replay_only`.
```

## Step 6 - Default-Off Equivalence Audit

- [x] Compare pre-edit default-off smoke inventory against post-edit default-off inventory.
- [x] Confirm no checkpoint files are emitted when flag is absent/false.
- [x] Confirm no new solver branches affect unflagged execution.
- [x] Confirm detector/domain/homeostasis/claim-gate behavior is unchanged.

Acceptance:
- Default-off behavior remains semantically unchanged.
- Any non-semantic metadata addition must be recorded and justified.

Artifacts:
- `experiments/configs/p29c_step6_default_off_equivalence_summary_v1.json`
- `outputs/p29/step6-29c-default-off-equivalence-v1/p29c_step6_default_off_equivalence.md`

Closeout:

```text
29C Step 6 validates that default-off v22 behavior remains semantically
unchanged after adding native C checkpoint infrastructure. The Step-6 smoke
matches Step-1 scalar lines and field dump hash, emits no checkpoint artifacts,
and preserves detector/domain/homeostasis/claim-gate defaults.
```

## Step 7 - Default-On Checkpoint Smoke

- [x] Run a short default-on checkpoint export smoke.
- [x] Confirm native `C` shape matches runtime grid.
- [x] Confirm checkpoint metadata is complete.
- [x] Confirm exported checkpoint can be reloaded as init field.
- [x] Confirm reloaded run starts without changing default solver semantics.

Acceptance:
- Checkpoint export/reload path validates for a small run.
- P29 report fixture can change `native_C_replay_checkpoint_available` from `false` to `true` only when this gate passes.

Artifacts:
- `experiments/configs/p29c_step7_default_on_checkpoint_smoke_summary_v1.json`
- `outputs/p29/step7-29c-default-on-checkpoint-smoke-v1/p29c_step7_default_on_checkpoint_smoke.md`

Closeout:

```text
29C Step 7 validates the default-on export/reload path. Requested `S0` and
`S1` checkpoints are emitted, the emitted `S1` reloads through the contracted
init-field path, and loaded `C` equals checkpoint `C0` exactly. The result is
infrastructure-only with `C_initialized_replay_only` authority.
```

## Step 8 - Paper-29 Handoff Back to 29A Step 7

- [x] Write a 29C closeout artifact.
- [x] State the maximum replay authority:
  - `C_only`;
  - `C_plus_domain`;
  - `native_snapshot_restore`;
  - or other explicitly supported authority.
- [x] State which claims remain downgraded.
- [x] Update 29A Step 7 prerequisite only after validation.

Acceptance:
- Step 7 replay execution remains blocked until this closeout exists.
- Step 7 harness contract design may proceed earlier, but `P@S1` execution may not.

Artifacts:
- `experiments/configs/p29c_step8_handoff_summary_v1.json`
- `outputs/p29/step8-29c-handoff-v1/p29c_step8_handoff.md`

Closeout:

```text
29C validates a default-off native C checkpoint export/reload path that
authorizes C-initialized replay only; it does not emit Paper-29 aftereffect
evidence or upgrade operator/domain/random/native-snapshot replay authority.
```

## Current Status

29C Steps 1-8 are complete. Current v22 default-off behavior is frozen, the
native `C` checkpoint export contract is defined, strict default-off flag
plumbing is present, and read-only native `C` checkpoint export is available
only when explicitly requested. Exported checkpoints have also been validated
as compatible with the v22 init-field loader. Default-off equivalence has been
audited against the Step-1 freeze and remains semantically unchanged. The
default-on export/reload path validates for a small smoke run. The result has
been handed back to 29A Step 7 as C-only replay infrastructure.

Replay authority remains bounded:

```text
maximum current authority: C_initialized_replay_only
P@S1 execution: blocked_until_29A_step7_replay_harness_protocol
claim ceiling: checkpoint_export_reload_infrastructure_only
```

29C is closed. Next Paper-29 action:

```text
29A Step 7 - Build Minimal Runner and Replay Harness
```
