# Paper 19F - v19 Evolution Stub (Versioning and Promotion Rules)

Date: 2026-03-02

Companion to:
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `experiments/papers/19E-ScaleFreeVariables-KnownCornerMemo.md`

## Purpose

Define what kinds of future changes are considered:

- in-family v19 updates,
- policy-only promotions,
- schema-level bumps,
- generation-level (`v20`) changes.

This is a planning stub, not an activation of new semantics.

## Current Frozen Baseline

- Simulator family: `v19`
- Claim defaults:
  - `p19_claim_calibration_policy_v3`
  - `v19_claim_calibration_bundle_v5`
- Guard schema: `v19_guard_v1`
- Velocity guard claim gate: disabled (`enabled=false` in bundle v5 thresholds)

## Change Classes

1. Policy-only change (same telemetry/schema semantics):
- Examples:
  - threshold retuning from new data with identical semantic pins.
- Requirements:
  - new bundle id,
  - new policy id (preferred),
  - no simulator semantic claim of equivalence beyond pinned fields.

2. Schema-compatible runtime parameter change (same operator definitions):
- Examples:
  - changing sweep ranges or non-semantic run controls.
- Requirements:
  - no schema bump if semantic pins remain identical,
  - still requires trace evidence and acceptance re-check where relevant.

3. Schema-level semantic change inside v19 family:
- Examples:
  - enabling a previously disallowed guard mode under claim,
  - changing required provenance pins or severity definitions.
- Requirements:
  - new guard schema version (for example `v19_guard_v2`),
  - recalibration and new bundle/policy ids,
  - semantic mismatch gates updated to enforce new pins.

4. Generation-level change (`v20` candidate):
- Examples:
  - major operator semantics shift not representable as guarded v19 schema evolution.
- Requirements:
  - new simulator family identity,
  - fresh lineage freeze chain,
  - separate calibration and nightly golden lane.

## Planned Candidate Changes (Not Active)

1. Velocity guard claim gate enablement:
- first candidate mode should be warn-only.
- requires new bundle/policy version and explicit sectioned evidence.

2. Rational saturation A/B for J guard:
- requires explicit A/B evidence against hard-radial baseline,
- guard provenance and schema/policy update before claim activation.

## Mandatory Promotion Checklist For Any Evolution

1. Trace entry added in `19D` with decisions, reversals, and artifact evidence.
2. Acceptance matrix rerun (`validate_v19_acceptance_criteria.py`) and archived result.
3. Updated docs in:
- `19A` checklist status,
- `19B`/`19C` operator and agent guidance,
- comparability boundary notes if identity semantics changed.
4. No overwrite of prior golden/bundle versions used for historical claims.
