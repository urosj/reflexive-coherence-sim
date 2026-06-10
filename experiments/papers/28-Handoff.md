# Paper 28 Handoff - Final Closeout After Step 46

Date: 2026-05-11

Companion to:

- `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`
- `experiments/papers/28A-ExperienceAsFluxCurvatureAlignment-ImplementationChecklist.md`
- `experiments/papers/28B-OperatorTensorTelemetryGapAndPlanForP28L4.md`
- `experiments/papers/28C-OperatorTensorTelemetryImplementationChecklistForP28L4.md`
- `experiments/papers/27B-RCExplorersFieldManual.md`
- `experiments/papers/27C-RCAgentOperationsCompanion.md`
- `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`
- `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md`

## Current State

Paper 28 is closed after Step 46.

Final verdict:

```text
P28_flux_curvature_diagnostic_ladder_final_closeout
```

Central result:

```text
PDE-RC artifacts contain measurable flux-curvature phenomena,
but they only become visible under geometry qualification, regional scoping,
active-null controls, and stage-specific tensor provenance.
```

The paper does not prove subjective experience, agency, spark, collapse, semantic transfer, or PyGRC-equivalent event semantics.

Active-null controls are essential to the final result. Paper 28 does not treat shifted, empty, or inert nulls as sufficient for report-layer promotion. The selected region must beat active comparison regions that still contain meaningful flux/readback activity but lack the geometry qualification or fail the target gate.

In practical terms:

```text
without active nulls:
  Step-22 remains local-null feasibility only
  L1r is not formalized
  L2t remains an unpromoted tensor-shape hint
  L4rb remains a weaker operator-alignment prototype

with active nulls:
  selected-region direction, tensor-shape, update-correlation, and operator-direction signals become bounded report-layer candidates
```

## Active Null Controls

Active nulls should be treated as essential P28 methodology, not as a secondary validation detail.

Definition:

```text
An active null is a same-run, non-overlapping, flux/readback-active control region
that lacks the target's qualifying geometry or fails the relevant target gate.
```

Construction requirements:

- same run, seed, source family, runtime envelope, field state, and snapshot cadence;
- usable flux/readback support;
- no target overlap;
- comparable area or recorded area difference;
- failed geometry qualification or failed target-layer gate;
- same analyzer, thresholds, tensor stage, and active-null policy as the target.

Why this matters:

```text
shifted or empty null:
  tests whether a target beats dead or displaced space

active null:
  tests whether a target beats other active structures in the same environment
```

Step 24 made this distinction decisive. The Step-22 local-null result was strong, but some nulls were weak or inert. Step 24 replaced those with active nulls:

```text
mean real flux-Hessian alignment:        0.7930
mean active-null flux-Hessian alignment: 0.6449
mean flux-Hessian delta:                +0.1481

wins at 0.05 margin: 19 / 24
wins at 0.15 margin: 14 / 24
wins at 0.20 margin: 11 / 24
```

The signal was reduced but survived. That is why `L1r` is formalized as active-null-replicated rather than merely local-null-positive.

Step 44 reused the same principle for `L2t`: selected east-organelle targets had to beat active organelle/null competitors on `post_K_raw::rb_term` tensor-shape features. This is what makes `L2t` a narrow selected-region tensor-shape layer instead of an unpromoted shape hint.

Operational rule:

```text
No selected-region P28 layer should be treated as reportable unless the active-null policy is present,
the active null is actually active, and the target beats it under the declared gate.
```

## Final Diagnostic Ladder

```text
L0:
  reportable flux-gradient geometry-use diagnostic

L1d:
  reportable structure-tensor direction proxy

L1r:
  optional selected-region true Hessian-direction layer,
  geometry-qualified and active-null-replicated

L2t:
  optional selected-region readback-tensor shape layer over post_K_raw::rb_term

L3a:
  optional targeted update-correlation layer for cell_4_stable_withtransit / E1 only

L4rb:
  optional selected-region readback-term operator-direction layer
```

Active-null dependency by layer:

```text
L1r:
  active-null-replicated true Hessian-direction alignment

L2t:
  active-null readback-tensor shape contrast

L3a:
  targeted real-vs-active-null update-correlation advantage

L4rb:
  selected-region readback-term operator-direction contrast against active/null comparators
```

Blocked or exploratory layers:

```text
semantic L2 basin/ridge/saddle classes:
  blocked

L3b reinforcement/erosion/no-change classes:
  blocked

broad L4 induced-geometry alignment:
  blocked

post_g_postblend alignment:
  blocked

global true L1:
  blocked
```

## What Changed During Closure

Step 36 found that current artifacts could not emit L4 from scalar/trace operator proxies because tensor orientation and off-diagonal structure were missing.

Paper 28B/28C added default-off, read-only tensor telemetry to `simulation-v22-cuda.py` without changing solver semantics, detector thresholds, source geometry, claim gates, or default field-dump behavior.

The validated tensor convention is:

```text
basis = grid_xy
component_order = [xx, xy, yy]
tensor_form = [[xx, xy], [xy, yy]]
stage semantics:
  post_K_raw != post_K_regularized != post_g_postblend
```

Steps 38-42 showed that `post_K_raw::rb_term` carries a selected-region operator-direction signal, while `post_g_postblend` does not. This became:

```text
L4rb_readback_term_direction_selected_region
```

Steps 44-45 returned to L2 using the new tensor telemetry and found a narrow tensor-shape result:

```text
L2t_readback_tensor_shape_selected_region
```

This is not semantic L2. It is a selected-region `post_K_raw::rb_term` tensor-shape layer using anisotropy, nonflat fraction, and strength contrasts against active nulls.

## Key Artifacts

Core closeout:

```text
experiments/configs/p28_step46_final_flux_curvature_ladder_closeout_v1.json
experiments/scripts/p28_build_step46_final_ladder_closeout.py
```

L2t:

```text
experiments/configs/p28_step44_l2_tensor_refinement_candidate_summary_v1.json
experiments/configs/p28_step45_l2t_report_layer_decision_v1.json
experiments/configs/p28_flux_curvature_experience_report_l2t_example_v1.json
experiments/scripts/p28_build_step45_l2t_report_layer_decision.py
```

L4rb:

```text
experiments/configs/p28_step40_l4_targeted_tensor_rerun_summary_v1.json
experiments/configs/p28_step42_l4rb_report_layer_decision_v1.json
experiments/configs/p28_flux_curvature_experience_report_l4rb_example_v1.json
```

L3a:

```text
experiments/configs/p28_step35_l3a_report_layer_decision_v1.json
```

Tensor telemetry branch:

```text
experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json
experiments/configs/p28c_operator_tensor_dump_smoke_v1.json
experiments/configs/p28c_l4_reopen_criteria_v1.json
experiments/configs/p28c_closure_summary_v1.json
```

## Allowed Language

Allowed:

- measurable flux-curvature phenomena in PDE-RC artifacts,
- bounded flux-curvature diagnostic ladder,
- selected-region true Hessian-direction readback,
- selected-region readback-tensor shape signal,
- selected-region readback-term operator-direction signal,
- diagnostic experience-adjacent measurement surface.

Blocked:

- subjective experience,
- consciousness,
- agency,
- semantic transfer,
- formal spark,
- formal collapse,
- PyGRC-equivalent event semantics,
- global true L1,
- semantic L2 basin/ridge/saddle classes,
- broad L3 reinforcement/erosion/no-change classes,
- broad induced-geometry L4,
- final induced metric alignment from `post_g_postblend`.

## Validation

Last focused validation:

```text
./venv/bin/python -m pytest -q \
  tests/test_v22_normal_form_runtime_wiring.py \
  tests/test_p28_l1r_example_report.py \
  tests/test_p28_compute_flux_curvature_experience.py \
  tests/test_p28_flux_curvature_experience_report_contract.py
```

Result:

```text
71 passed in 8.40s
```

## If Resuming Later

Do not reopen P28 as a search paper unless a new evidence family is explicitly scoped.

Valid future continuations:

- write the Paper-28 retrospective/narrative synthesis using the Step-46 ladder,
- design a separate future paper for semantic L2 if a C/energy convention and stronger class gate are available,
- design a separate future paper for broad L4 if `post_g_postblend` or another induced-geometry stage becomes non-null-competitive,
- run deferred higher-cadence L3 telemetry only as a new scoped evidence-quality upgrade.

Default next action:

```text
Treat Paper 28 as closed and use its ladder as the starting point for Papers 29+.
```
