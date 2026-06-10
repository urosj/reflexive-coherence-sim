# Paper 29B - Native C Replay Checkpoint Gap for P29

Date: 2026-05-13

Companion to:

- `experiments/papers/29-LearningAsGeometricAftereffectInPDE-RC.md`
- `experiments/papers/29A-LearningAsGeometricAftereffect-ImplementationChecklist.md`
- `experiments/papers/29C-NativeReplayCheckpointImplementationChecklist.md`
- `experiments/configs/p29_step3_p28_qualified_target_inventory_v1.json`
- `experiments/configs/p29_step4_perturbation_exposure_protocol_v1.json`
- `experiments/configs/p29_step5_control_policy_v1.json`
- `experiments/schemas/p29/p29_geometric_aftereffect_report_schema_v1.json`

## 1. Role

Paper 29B records the native `C` replay-checkpoint gap that blocks Paper 29 execution before 29C.

It is a gap note only.

It does not propose implementation details, change simulator behavior, define a runner, or authorize replay execution.

## 2. Gap

Paper 29 requires the comparison:

```text
same perturbation, changed substrate
```

Operationally, that means:

```text
P@S0:
  apply the declared perturbation to S0 and run the declared envelope

S1:
  preserve the evolved substrate after exposure/recovery

P@S1:
  apply the same perturbation to S1 and rerun the same envelope
```

Current artifacts do not provide an executable native `C` checkpoint for `S1`.

Step 3 records:

```text
native_C_replay_checkpoint_available:
  false

replay_execution_status:
  blocked_until_default_off_native_C_checkpoint_export_exists

state_replay_mode_from_existing_artifacts:
  C_only

replay_authority_from_existing_artifacts:
  diagnostic_only
```

## 3. Why Existing Artifacts Are Insufficient

The existing Paper-28 target artifacts include useful diagnostic readback:

```text
C readback
J readback
gradC readback
operator tensor readback
regional P28 diagnostics
```

But these readback artifacts are not native restart states.

They are:

```text
downsampled readback fields
sampled at declared telemetry cadence
not native 512x512 replay checkpoints
not --init-field compatible S1 state artifacts
not restorable operator/domain/homeostat runtime state
```

Therefore they cannot authorize:

```text
exact S1 replay
C-initialized P@S1 execution
operator-state replay
domain/homeostat-state replay
deterministic replay claims
```

## 4. Claim Consequence

Until a native `C` checkpoint/reload path exists:

```text
P@S1 execution is blocked.
G1 response-aftereffect claims are blocked.
G2 geometry-mediated response claims remain unavailable or diagnostic-only.
G4 active-null replicated aftereffect claims are blocked.
G5-G7 are unavailable.
```

The maximum Paper-29 claim ceiling remains:

```text
design_protocol_only
```

## 5. Boundary

Paper 29B does not say that Paper 29 failed.

It says the current artifact set is not replay-authoritative enough to execute the Paper-29 experiment.

The gap is infrastructural:

```text
native C checkpoint for S1 replay is missing
```

not conceptual:

```text
geometric aftereffect cannot exist
```

## 6. Next Authority Layer

Implementation details belong to:

```text
experiments/papers/29C-NativeReplayCheckpointImplementationChecklist.md
```

Step 7 may design the harness contract, but replay execution remains blocked until the checkpoint path exists and validates.

## 7. Resolution Status After 29C

29C resolves this gap only for `C_initialized_replay_only` authority:

```text
default-off native C checkpoint export/reload: validated
state_replay_mode: C_only
maximum replay authority: C_initialized_replay_only
```

Still unsupported after 29C:

```text
native_snapshot_restore
operator_runtime_state_restore
domain/homeostat_dynamic_state_restore
random_state_restore
identity_tensor_restore
deterministic exact replay claims
```

29C does not emit Paper-29 aftereffect evidence, G-rung evidence, or a candidate geometric learning claim.
