# Paper 28C - Operator Tensor Telemetry Implementation Checklist for P28 L4

Date: 2026-05-11

Companion to:

- `experiments/papers/28B-OperatorTensorTelemetryGapAndPlanForP28L4.md`
- `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`
- `experiments/papers/28A-ExperienceAsFluxCurvatureAlignment-ImplementationChecklist.md`
- `experiments/configs/p28_step36_l4_operator_provenance_inventory_v1.json`
- `simulations/active/simulation-v22-cuda.py`

## Execution Rule

This checklist implements infrastructure only.

It must not resume P28 L4 analysis. 28A remains the L4 analysis checklist and should be reopened only after a tensor telemetry artifact validates.

Core rule:

```text
freeze v22 first, add opt-in telemetry second, prove default-off equivalence third.
```

## Step 1 - Freeze Current v22 Behavior

- [x] Record current code hashes:
  - `simulations/active/simulation-v22-cuda.py`;
  - `simulations/helpers/readback_hooks.py`;
  - relevant P28 analyzer/contract files if touched.
- [x] Record current default-off environment:
  - `RC_READBACK_OPERATOR_TENSOR_DUMP` absent or `0`;
  - existing `RC_READBACK_FIELD_DUMP` behavior unchanged.
- [x] Run focused tests before edits:
  - P28 report contract tests;
  - P28 analyzer tests;
  - any v22 smoke/runtime tests already available in the repo.
- [x] Run a short default-off smoke run if feasible:
  - field dumps enabled as before;
  - new operator tensor flag disabled;
  - record existing field-dump keys.

Acceptance:
- Freeze artifact records hashes, commands, outputs, and field key inventory.
- No telemetry implementation begins until freeze evidence exists.

Implementation details:
- Freeze builder:
  - `experiments/scripts/p28c_build_step1_v22_freeze_record.py`.
- Freeze artifact:
  - `experiments/configs/p28c_step1_v22_freeze_record_v1.json`.
- Freeze report:
  - `outputs/p28c/step1-v22-freeze-v1/p28c_step1_v22_freeze_record.md`.
- Pre-edit focused tests:
  - `41 passed`.
- Default-off CUDA smoke:
  - `simulations/active/simulation-v22-cuda.py`;
  - `--headless-steps 2 --nx 64 --ny 64 --seed 2801`;
  - `RC_READBACK_OPERATOR_TENSOR_DUMP` absent/unset;
  - `RC_READBACK_FIELD_DUMP=1`;
  - `RC_READBACK_FIELD_DOWNSAMPLE=4`;
  - `RC_READBACK_FIELD_INTERVAL=1`.
- Default-off field key result:
  - `12` field keys;
  - expected existing field keys present;
  - no operator tensor component fields present.
- Verdict:
  - `v22_default_off_freeze_recorded`.

## Step 2 - Define Tensor Telemetry Contract

- [x] Add a versioned telemetry contract artifact:
  - suggested path: `experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json`.
- [x] Define the opt-in flag:
  - `RC_READBACK_OPERATOR_TENSOR_DUMP=1`.
- [x] Define default:
  - absent or `0` means no new tensor fields are emitted.
- [x] Define minimum required L4 tensor fields:
  - `post_K_raw__K_raw_xx_field`;
  - `post_K_raw__K_raw_xy_field`;
  - `post_K_raw__K_raw_yy_field`.
- [x] Define preferred component fields:
  - gradient tensor components;
  - readback tensor components;
  - identity tensor components;
  - postblend metric tensor components.
- [x] Define provenance metadata:
  - coefficient names;
  - policy ids;
  - regularization policy;
  - readback null mode;
  - downsample;
  - dump cadence;
  - stage names;
  - runtime script hash.
- [x] Define tensor coordinate convention:
  - `basis = grid_xy`;
  - `component_order = ["xx", "xy", "yy"]`;
  - `symmetry_assumed = true`;
  - `units_or_scaling = runtime_native`;
  - `downsample_policy = same_as_field_dump`.
- [x] Define tensor stage semantics:
  - `post_K_raw`: raw operator tensor before regularization/effective inversion;
  - `post_K_regularized`: regularized/effective operator tensor if emitted;
  - `post_g_postblend`: metric tensor after blend and regularization;
  - analyzers must not compare stages as equivalent without an explicit stage mapping.

Acceptance:
- Contract distinguishes required, preferred, and optional fields.
- Contract states that trace-only fields cannot emit L4.
- Contract states that missing tensor fields make L4 unavailable, not failed.
- Contract records tensor coordinate convention and tensor stage semantics before any L4 analyzer consumes the fields.

Implementation details:
- Contract builder:
  - `experiments/scripts/p28c_build_step2_tensor_telemetry_contract.py`.
- Contract artifact:
  - `experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json`.
- Step summary:
  - `experiments/configs/p28c_step2_tensor_telemetry_contract_summary_v1.json`.
- Markdown report:
  - `outputs/p28c/step2-tensor-telemetry-contract-v1/p28c_step2_tensor_telemetry_contract.md`.
- Verdict:
  - `operator_tensor_telemetry_contract_defined`.
- No runtime code was changed.

## Step 3 - Add Default-Off Flag Plumbing

- [x] Add flag parsing without changing defaults:
  - `OPERATOR_TENSOR_DUMP_ENABLED = os.environ.get("RC_READBACK_OPERATOR_TENSOR_DUMP", "0") == "1"`.
- [x] Include flag state in telemetry metadata when hooks are enabled.
- [x] Do not alter solver constants, runtime knobs, source geometry, detectors, or claim gates.
- [x] Do not alter return values from `update_metric_from_K`, `step_core`, or the main step function.

Acceptance:
- With flag absent/false, no new field keys are emitted.
- With flag present/true, field persistence is still governed by existing field-dump settings.

Implementation details:
- Runtime metadata-only edit:
  - `simulations/active/simulation-v22-cuda.py`.
- Added metadata constants:
  - `OPERATOR_TENSOR_TELEMETRY_CONTRACT_ID`;
  - `OPERATOR_TENSOR_DUMP_ENV`;
  - `OPERATOR_TENSOR_DUMP_ENABLED`;
  - `OPERATOR_TENSOR_COORDINATE_CONVENTION`;
  - `OPERATOR_TENSOR_STAGE_SEMANTICS`.
- Added telemetry metadata fields:
  - `operator_tensor_telemetry_contract_id`;
  - `operator_tensor_dump_env`;
  - `operator_tensor_dump_enabled`;
  - `operator_tensor_dump_step=p28c_step3_metadata_only_no_tensor_payloads`;
  - `operator_tensor_coordinate_convention`;
  - `operator_tensor_stage_semantics`.
- Step-3 summary builder:
  - `experiments/scripts/p28c_build_step3_flag_plumbing_summary.py`.
- Step-3 summary artifact:
  - `experiments/configs/p28c_step3_default_off_flag_plumbing_summary_v1.json`.
- Step-3 report:
  - `outputs/p28c/step3-default-off-flag-plumbing-v1/p28c_step3_default_off_flag_plumbing_summary.md`.
- CUDA smoke results:
  - default-off metadata records `operator_tensor_dump_enabled=false`;
  - default-on metadata records `operator_tensor_dump_enabled=true`;
  - both runs preserve the Step-1 field key inventory;
  - both runs emit no tensor payload fields.
- Verdict:
  - `default_off_flag_plumbing_complete_metadata_only`.

## Step 4 - Add Read-Only Tensor Hook Payloads

- [x] Add tensor payloads only where tensors already exist.
- [x] Preferred location:
  - existing `_hook("post_K_raw", ...)` inside `update_metric_from_K`.
- [x] Add required raw K fields under the flag:
  - `K_raw_xx_field`;
  - `K_raw_xy_field`;
  - `K_raw_yy_field`.
- [x] Add preferred component fields under the flag if available without recomputation:
  - `grad_term_xx_field`, `grad_term_xy_field`, `grad_term_yy_field`;
  - `rb_term_xx_field`, `rb_term_xy_field`, `rb_term_yy_field`;
  - `id_term_xx_field`, `id_term_xy_field`, `id_term_yy_field`.
- [x] Add postblend metric tensor fields under the flag:
  - `g_xx_field`;
  - `g_xy_field`;
  - `g_yy_field`.

Acceptance:
- Added fields are read-only hook payloads.
- No computation used by the solver is changed.
- No hook payload is added outside the explicit flag.

Implementation details:
- Runtime payload edit:
  - `simulations/active/simulation-v22-cuda.py`.
- Added helper:
  - `_operator_tensor_payload(...)`, returning `{}` unless `RC_READBACK_OPERATOR_TENSOR_DUMP=1`.
- Step-4 summary builder:
  - `experiments/scripts/p28c_build_step4_tensor_payload_summary.py`.
- Step-4 summary artifact:
  - `experiments/configs/p28c_step4_read_only_tensor_payload_summary_v1.json`.
- Step-4 report:
  - `outputs/p28c/step4-read-only-tensor-payloads-v1/p28c_step4_read_only_tensor_payload_summary.md`.
- Pre-Step-5 audit:
  - `experiments/scripts/p28c_audit_step4_tensor_payload_readiness.py`;
  - `experiments/configs/p28c_step4_tensor_payload_audit_readiness_v1.json`;
  - `outputs/p28c/step4-tensor-payload-audit-readiness-v1/p28c_step4_tensor_payload_audit_readiness.md`.
- CUDA smoke results:
  - default-off preserves the Step-1 field key inventory and emits no operator tensor fields;
  - default-on emits all required raw `K` fields and preferred component/metric tensor fields;
  - tensor field spatial shapes match the existing downsampled field-dump grid.
- Audit gate answers:
  - default-off field keys match the freeze inventory exactly;
  - default-on adds only expected tensor fields under the existing field-dump mechanism;
  - tensor payloads use existing in-scope values and do not add dump-specific recomputation;
  - the operator tensor flag alone does not create persisted field dumps when `RC_READBACK_FIELD_DUMP=0`.
- Verdict:
  - `read_only_tensor_payloads_flag_gated`.
  - Pre-Step-5 audit verdict:
    - `step4_read_only_tensor_payloads_step5_allowed`.

## Step 5 - Preserve Existing Field-Dump Behavior

- [x] Keep existing field-dump stage list unchanged unless the new flag is enabled.
- [x] Ensure existing field keys remain unchanged under default-off.
- [x] Ensure new tensor fields follow the existing `stage__key` naming convention.
- [x] Ensure downsampling still uses existing `RC_READBACK_FIELD_DOWNSAMPLE`.
- [x] Ensure cadence still uses existing `RC_READBACK_FIELD_INTERVAL`.

Acceptance:
- Default-off field key inventory matches Step 1.
- Tensor-on field dumps add only expected tensor keys.
- Tensor fields obey existing cadence/downsample controls.

Implementation details:
- Step-5 summary builder:
  - `experiments/scripts/p28c_build_step5_field_dump_behavior_summary.py`.
- Step-5 summary artifact:
  - `experiments/configs/p28c_step5_field_dump_behavior_regression_v1.json`.
- Step-5 report:
  - `outputs/p28c/step5-field-dump-behavior-regression-v1/p28c_step5_field_dump_behavior_regression.md`.
- CUDA regression results:
  - default-off with `RC_READBACK_FIELD_DOWNSAMPLE=8` and `RC_READBACK_FIELD_INTERVAL=2` preserves the Step-1 field key inventory;
  - default-on with the same dump controls preserves all existing field keys and adds only the expected tensor keys;
  - tensor fields persist at sampled steps `[2, 4]`;
  - tensor field spatial shape is `[8, 8]`, matching the existing downsampled field-dump grid.
- Verdict:
  - `field_dump_behavior_preserved`.
- Default-on field key inventory contains only the expected additional tensor fields.

## Step 6 - Add Contract Tests

- [x] Add a default-off unit/fixture test:
  - new tensor keys absent when `RC_READBACK_OPERATOR_TENSOR_DUMP` is disabled.
- [x] Add a default-on unit/fixture test:
  - new tensor keys present when enabled.
- [x] Add a metadata test:
  - flag state and tensor contract id recorded.
- [x] Add a no-semantic-change test where feasible:
  - scalar output or short-run telemetry matches default behavior when disabled.

Acceptance:
- Tests fail if tensor fields leak into default-off runs.
- Tests fail if required fields are absent in default-on runs.

Implementation details:
- Contract tests:
  - `tests/test_p28_l1r_example_report.py`;
  - `tests/test_v22_normal_form_runtime_wiring.py`.
- Step-6 summary builder:
  - `experiments/scripts/p28c_build_step6_contract_test_summary.py`.
- Step-6 summary artifact:
  - `experiments/configs/p28c_step6_contract_test_summary_v1.json`.
- Step-6 report:
  - `outputs/p28c/step6-contract-test-summary-v1/p28c_step6_contract_test_summary.md`.
- Locked checks:
  - default-off tensor fields absent;
  - default-on required and preferred tensor fields present;
  - metadata records flag and contract state;
  - field-dump controls remain locked;
  - default-off scalar lines match before and after Step 4.
- Verdict:
  - `contract_tests_locked`.

## Step 7 - Run Default-Off Regression

- [x] Run focused test suite after edits.
- [x] Run default-off smoke run after edits.
- [x] Compare default-off field keys to Step 1 freeze inventory.
- [x] Record default-off result artifact:
  - `experiments/configs/p28c_default_off_regression_v1.json`.

Acceptance:
- Default-off behavior is unchanged.
- Any difference must be documented and must not affect solver dynamics or existing reports.

Implementation details:
- Step-7 summary builder:
  - `experiments/scripts/p28c_build_step7_default_off_regression.py`.
- Step-7 summary artifact:
  - `experiments/configs/p28c_default_off_regression_v1.json`.
- Step-7 report:
  - `outputs/p28c/step7-default-off-regression-v1/p28c_default_off_regression.md`.
- Results:
  - focused suite passed;
  - default-off field keys match Step-1 freeze;
  - default-off emits no tensor fields;
  - default-off scalar telemetry matches the Step-3 default-off baseline;
  - metadata explicitly marks L4 unavailable when the tensor flag is disabled.
- Verdict:
  - `default_off_regression_passed`.

## Step 8 - Run Default-On Tensor Telemetry Smoke

- [x] Run short smoke with:
  - `RC_READBACK_OPERATOR_TENSOR_DUMP=1`;
  - `RC_READBACK_FIELD_DUMP=1`;
  - existing downsample/cadence controls.
- [x] Verify required tensor fields are present.
- [x] Verify shapes align with existing `J`, `gradC`, and `C` fields.
- [x] Verify no non-finite tensor fields dominate the smoke output.
- [x] Record default-on result artifact:
  - `experiments/configs/p28c_operator_tensor_dump_smoke_v1.json`.

Acceptance:
- Tensor telemetry is present only in default-on run.
- Tensor fields are shape-compatible with P28 analyzers.
- No L4 metric is emitted yet.

Implementation details:
- Step-8 summary builder:
  - `experiments/scripts/p28c_build_step8_default_on_tensor_smoke.py`.
- Step-8 summary artifact:
  - `experiments/configs/p28c_operator_tensor_dump_smoke_v1.json`.
- Step-8 report:
  - `outputs/p28c/step8-default-on-tensor-telemetry-smoke-v1/p28c_operator_tensor_dump_smoke.md`.
- Results:
  - default-on tensor telemetry emits 15 tensor fields;
  - required raw `K` fields are present;
  - preferred component and postblend metric fields are present;
  - tensor fields are spatially compatible with `C`, `J`, and `gradC` field dumps;
  - tensor fields persist at sampled steps `[1, 2, 3, 4]`;
  - tensor fields are finite-dominant and nonzero in the smoke;
  - metadata keeps L4 as provenance-only: analyzer not yet enabled.
- Verdict:
  - `operator_tensor_telemetry_present_for_l4_provenance`.

## Step 9 - Define P28 L4 Reopen Criteria

- [x] Record criteria for returning to 28A:
  - at least one valid tensor telemetry field dump exists;
  - required tensor fields are present;
  - runtime/provenance metadata is complete;
  - default-off regression passed;
  - report contract still marks L4 unavailable until analyzer support is added.
- [x] Update `28-Handoff.md` with resume instructions.

Acceptance:
- 28A remains paused until criteria pass.
- Step 37 can decide whether to build an L4 analyzer prototype or close L4 as blocked.

Implementation details:
- Step-9 summary builder:
  - `experiments/scripts/p28c_build_step9_l4_reopen_criteria.py`.
- Step-9 summary artifact:
  - `experiments/configs/p28c_l4_reopen_criteria_v1.json`.
- Step-9 report:
  - `outputs/p28c/step9-l4-reopen-criteria-v1/p28c_l4_reopen_criteria.md`.
- Handoff update:
  - `experiments/papers/28-Handoff.md`.
- Verdict:
  - `l4_reopen_criteria_defined`.
- Reopen status:
  - `p28_l4_reopen_ready_for_analyzer_prototype`.

## Step 10 - Documentation Closure

- [x] Update Paper 28B with implementation outcome.
- [x] Update this checklist current status.
- [x] If successful, update `experiments/README.md` to list the tensor telemetry plan as the active P28 infrastructure branch.
- [x] If blocked, record the exact blocker:
  - code-touch risk;
  - missing safe hook point;
  - unacceptable default-off drift;
  - excessive storage cost;
  - tensor fields not shape-compatible.

Acceptance:
- The branch ends with either:
  - `operator_tensor_telemetry_ready_for_L4_analysis`, or
  - `operator_tensor_telemetry_blocked_with_reason`.

Implementation details:
- Updated:
  - `experiments/papers/28B-OperatorTensorTelemetryGapAndPlanForP28L4.md`;
  - `experiments/papers/28C-OperatorTensorTelemetryImplementationChecklistForP28L4.md`;
  - `experiments/papers/28-Handoff.md`;
  - `experiments/README.md`.
- Closure artifact:
  - `experiments/configs/p28c_closure_summary_v1.json`.
- Verdict:
  - `operator_tensor_telemetry_ready_for_L4_analysis`.

## Current Status

Paper 28C is drafted.

Steps 1-10 are complete. Current v22 default-off behavior is frozen, the tensor telemetry contract is defined, default-off flag plumbing is implemented, read-only tensor payloads are emitted only under the explicit opt-in flag, existing field-dump behavior is preserved, contract tests lock the default-off/default-on behavior, post-edit default-off regression passed, default-on tensor telemetry is present for L4 provenance, L4 reopen criteria are defined, and the 28C infrastructure branch is closed.

Pre-Step-3 audit is complete:

```text
steps1_2_audit_complete_step3_allowed
```

Audit artifacts:

- `experiments/scripts/p28c_audit_steps1_2_readiness.py`;
- `experiments/configs/p28c_steps1_2_audit_readiness_v1.json`;
- `outputs/p28c/steps1-2-audit-readiness-v1/p28c_steps1_2_audit_readiness.md`.

Audit gate answers:

- A future reviewer can compare pre-edit and post-edit default-off field dumps using the Step-1 artifact.
- A future L4 analyzer can identify required fields, optional fields, and why trace-only proxies are invalid.

Runtime/readback/analyzer hashes still match the Step-1 freeze. 28B/28C documentation hashes differ from the freeze because checklist/status text was updated after the freeze; those doc hashes are not the Step-3 runtime gate.

Next valid action:

```text
28C closure complete
```

Next P28 action is outside 28C: build a non-promoting L4 analyzer prototype or close L4 if operator-alignment validation fails.

Pre-Step-4 audit is complete:

```text
step3_pure_flag_plumbing_step4_allowed
```

Audit artifacts:

- `experiments/scripts/p28c_audit_step3_flag_plumbing_readiness.py`;
- `experiments/configs/p28c_step3_flag_plumbing_audit_readiness_v1.json`;
- `outputs/p28c/step3-flag-plumbing-audit-readiness-v1/p28c_step3_flag_plumbing_audit_readiness.md`.

Audit gate answers:

- The flag is exact opt-in: only `RC_READBACK_OPERATOR_TENSOR_DUMP=1` enables it.
- The flag is metadata-only so far.
- Default-off field inventory still matches the Step-1 freeze exactly.
- Default-on is harmless before payloads: it records metadata but emits no tensor fields.

Pre-Step-5 audit is complete:

```text
step4_read_only_tensor_payloads_step5_allowed
```

Audit artifacts:

- `experiments/scripts/p28c_audit_step4_tensor_payload_readiness.py`;
- `experiments/configs/p28c_step4_tensor_payload_audit_readiness_v1.json`;
- `outputs/p28c/step4-tensor-payload-audit-readiness-v1/p28c_step4_tensor_payload_audit_readiness.md`.

Audit gate answers:

- Default-off field keys match the freeze inventory exactly.
- Default-on adds only the expected tensor fields under the existing field-dump mechanism.
- Payloads are read-only existing in-scope values.
- Existing dump controls are preserved, including no persisted field dump when `RC_READBACK_FIELD_DUMP=0`.
