# Paper 28B - Operator Tensor Telemetry Gap and Plan for P28 L4

Date: 2026-05-11

Companion to:

- `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`
- `experiments/papers/28A-ExperienceAsFluxCurvatureAlignment-ImplementationChecklist.md`
- `experiments/papers/28C-OperatorTensorTelemetryImplementationChecklistForP28L4.md`
- `experiments/configs/p28_step36_l4_operator_provenance_inventory_v1.json`
- `simulations/active/simulation-v22-cuda.py`

## 1. Role

Paper 28B records the gap that blocks P28 L4 and defines the plan for closing it without changing existing `simulation-v22-cuda.py` behavior.

The gap is not conceptual and not an empirical negative result.

The current runtime contains the operator construction needed for L4 reasoning, but the current persisted artifacts do not retain enough tensor provenance to compute honest flux-induced-geometry alignment.

The current P28 ladder is:

```text
L0:
  reportable flux-gradient use

L1d:
  reportable structure-tensor direction proxy

L1r:
  selected-region, geometry-qualified, active-null-replicated true Hessian direction

L2-neutral:
  stable but non-discriminating; exploratory

L2-indefinite-refined:
  exploratory partial signal

L2-semantic:
  blocked

L3a:
  optional targeted update-correlation layer for cell-4/E1 only

L3b:
  blocked

L4:
  blocked for current artifacts by missing operator tensor provenance
```

Paper 28B does not implement L4 analysis. It defines what must be recorded before L4 analysis can be honest.

## 2. Step-36 Gap

Step 36 concluded:

```text
L4_blocked_current_artifacts_operator_tensor_provenance_missing
```

Existing field dumps store:

```text
post_K_raw__T_grad_trace_field
post_K_raw__T_rb_trace_field
post_g_postblend__G_frob_field
```

These are useful operator-magnitude context fields. They are not tensor-direction fields.

They cannot support:

```text
A_K(x,t) = (J_C^T K J_C) / (|J_C|^2 ||K|| + eps)
```

because they do not preserve:

```text
K_xx, K_xy, K_yy
g_xx, g_xy, g_yy
off-diagonal operator structure
operator orientation
component-level readback / gradient / identity contributions
```

Therefore L4 must remain unavailable for current artifacts.

## 3. Why Trace Fields Are Not Enough

Trace and Frobenius fields answer magnitude questions:

```text
how large is this operator contribution?
how strong is the metric/readback trace?
is the operator regime degenerate or regularized?
```

They do not answer alignment questions:

```text
which direction does the operator prefer?
does flux follow that direction?
does the readback tensor rotate the induced geometry?
does the metric tensor channel or resist flux?
```

An L4 metric is directional. Direction requires tensor components or an equivalent versioned tensor representation.

Using trace-only proxies for L4 would recreate the same mistake P28 avoided with L0: calling a scalar magnitude surface a curvature/geometry alignment surface.

## 4. Non-Breaking Runtime Principle

The plan must preserve the existing v22 execution path.

Required principle:

```text
default v22 behavior remains byte-for-byte semantically unchanged for solver dynamics.
```

This means:

- No change to PDE update equations.
- No change to metric update equations.
- No change to detector gates.
- No change to claim gates.
- No change to default output payloads unless existing hooks are already enabled.
- No change to runtime behavior unless an explicit new telemetry flag is enabled.
- No change to any returned values from core update functions.
- No altered coupling, clamping, projection, homeostasis, Appendix-C gate, or event logic.

Allowed change class:

```text
read-only opt-in telemetry persistence
```

Forbidden change class:

```text
runtime semantics disguised as instrumentation
```

## 5. Proposed Flag

Add a new explicit opt-in flag:

```text
RC_READBACK_OPERATOR_TENSOR_DUMP=1
```

Default:

```text
RC_READBACK_OPERATOR_TENSOR_DUMP=0
```

When disabled, no new tensor fields are persisted and no existing execution path changes.

When enabled, tensor fields may be added to existing hook payloads and persisted by the existing readback field-dump mechanism.

This should be independent of the existing scalar trace fields.

## 6. Minimum Tensor Fields

The minimum L4-enabling telemetry set is:

```text
post_K_raw__K_raw_xx_field
post_K_raw__K_raw_xy_field
post_K_raw__K_raw_yy_field
```

These are enough to test raw operator-direction alignment, but not enough to fully explain component causality.

The preferred L4 telemetry set is:

```text
post_K_raw__K_raw_xx_field
post_K_raw__K_raw_xy_field
post_K_raw__K_raw_yy_field

post_K_raw__grad_term_xx_field
post_K_raw__grad_term_xy_field
post_K_raw__grad_term_yy_field

post_K_raw__rb_term_xx_field
post_K_raw__rb_term_xy_field
post_K_raw__rb_term_yy_field

post_K_raw__id_term_xx_field
post_K_raw__id_term_xy_field
post_K_raw__id_term_yy_field

post_g_postblend__g_xx_field
post_g_postblend__g_xy_field
post_g_postblend__g_yy_field
```

Optional fields:

```text
post_K_regularized__K_eff_xx_field
post_K_regularized__K_eff_xy_field
post_K_regularized__K_eff_yy_field
post_core_pre_closure__I_sum_field
detK_field
detg_field
condK_field
```

The optional fields should not be required for the first contract unless they are needed for the first L4 metric.

The telemetry contract must also record the tensor coordinate convention:

```json
{
  "tensor_coordinate_convention": {
    "basis": "grid_xy",
    "component_order": ["xx", "xy", "yy"],
    "symmetry_assumed": true,
    "units_or_scaling": "runtime_native",
    "downsample_policy": "same_as_field_dump"
  }
}
```

L4 alignment compares `J`, `grad C`, `K`, and `g` fields. Those comparisons are not meaningful unless all tensor and vector components share an explicit basis, component order, symmetry convention, and downsampling policy.

The contract must also record tensor stage semantics:

```text
post_K_raw:
  raw operator tensor before regularization/effective inversion

post_K_regularized:
  regularized or effective operator tensor, if emitted

post_g_postblend:
  metric tensor after blend and regularization
```

These stages must not be treated as interchangeable. `K_raw` alignment, regularized/effective `K` alignment, and postblend `g` alignment answer different questions.

## 7. Touch Boundary

The implementation should avoid touching the main step loop.

Preferred edit locations:

```text
simulations/helpers/readback_hooks.py
simulations/active/simulation-v22-cuda.py telemetry flag parsing / metadata
simulations/active/simulation-v22-cuda.py existing hook payload sites inside update_metric_from_K
```

The reason `update_metric_from_K` is allowed is that the tensors already exist there. Adding read-only hook payload fields under an explicit flag does not alter the function's computation or outputs.

Forbidden edit locations unless separately justified:

```text
step_core return contract
main step function control flow
detector/event gate logic
Appendix-C gate logic
domain/homeostasis update logic
source geometry compiler logic
```

## 8. Freeze Requirement

Before adding telemetry fields, freeze the current v22 behavior.

Minimum freeze evidence:

```text
current simulation-v22-cuda.py hash
current readback_hooks.py hash
current focused test suite result
one default-off smoke run result
one default-off field-dump key inventory
```

After the implementation, repeat the same default-off checks.

Acceptance condition:

```text
default-off field dump keys and relevant telemetry behavior remain unchanged.
```

The only allowed new behavior is under:

```text
RC_READBACK_OPERATOR_TENSOR_DUMP=1
```

## 9. How This Helps P28

If implemented safely, operator tensor telemetry can support:

```text
L1:
  compare L1r Hessian direction against actual runtime operator direction

L2:
  build operator-native neutral/refined classes from tensor anisotropy,
  eigenvalue ratio, component dominance, and regularization pressure

L3:
  test whether flux engagement predicts later K/g tensor change,
  not only Hessian scalar change

L4:
  compute flux-induced-geometry alignment directly from stored operator tensors
```

It does not automatically promote any layer. It only provides missing provenance.

## 10. Claim Boundary

Paper 28B does not authorize:

- subjective experience claims,
- agency claims,
- formal spark claims,
- formal collapse claims,
- semantic transfer claims,
- basin/ridge/saddle semantic curvature labels,
- PyGRC-equivalent event semantics,
- reportable L4 from trace-only proxies.

Allowed claim:

```text
P28 L4 is blocked by current artifact provenance, and an opt-in tensor telemetry contract is the required next infrastructure step.
```

## 11. Next Document

Implementation is governed by:

```text
experiments/papers/28C-OperatorTensorTelemetryImplementationChecklistForP28L4.md
```

28A should not be reopened for L4 analysis until a tensor telemetry run exists and validates.

## 12. Implementation Outcome

28C closed successfully as an infrastructure branch:

```text
operator_tensor_telemetry_ready_for_L4_analysis
```

Final artifacts:

```text
experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json
experiments/configs/p28c_default_off_regression_v1.json
experiments/configs/p28c_operator_tensor_dump_smoke_v1.json
experiments/configs/p28c_l4_reopen_criteria_v1.json
experiments/configs/p28c_closure_summary_v1.json
```

Implementation result:

```text
RC_READBACK_OPERATOR_TENSOR_DUMP=1
```

now emits read-only operator tensor payloads through the existing field-dump mechanism. Default-off behavior remains unchanged.

Minimum L4-enabling fields validated:

```text
post_K_raw__K_raw_xx_field
post_K_raw__K_raw_xy_field
post_K_raw__K_raw_yy_field
```

Preferred component fields are also present:

```text
post_K_raw__grad_term_*_field
post_K_raw__rb_term_*_field
post_K_raw__id_term_*_field
post_g_postblend__g_*_field
```

Tensor convention is explicit:

```text
basis = grid_xy
component_order = [xx, xy, yy]
tensor_form = [[xx, xy], [xy, yy]]
symmetry_assumed = true
```

Important boundary:

```text
28C enables L4 analyzer-prototype work.
28C does not emit L4 metrics.
28C does not promote experience, agency, spark, collapse, transfer, or semantic event claims.
```
