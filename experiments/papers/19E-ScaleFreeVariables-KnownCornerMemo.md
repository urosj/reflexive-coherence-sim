# Paper 19E - Known Corner Memo (`nx=512`, `dx=0.025`)

Date: 2026-03-02

Companion to:
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

## Purpose

Capture the known refinement corner that consistently fails robustness in Section-5 claim matrix runs, so future work does not repeatedly re-triage the same behavior.

## Corner Definition

- Cell: `nx=512`, `ny=512`, `dx=0.025`
- Matrix lane: fixed-L refinement axis
- Current claim defaults:
  - `p19_claim_calibration_policy_v3`
  - `v19_claim_calibration_bundle_v5`

## Stable Failure Signature

Observed in S5A, S5B-focus, and S5B-full:

- `2A.failure_code = failed_robustness_pass_rate`
- sweep rows:
  - `status_reason_code = robustness_core_gate_fail`
  - `readback_guard_pass = false`
  - `operator_shift_flag = true`
  - `dt_adv_fallback_fraction = 1.0`
  - `C_emergency_fallback_frac = 0.0`

Authoritative evidence:
- `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`
- `outputs/v19-validation-matrix-s5b-full/known_fail_signature_check_v1.json`

## Interpretation

This is a confirmed robustness-failing corner under current claim-core semantics, not a pipeline wiring failure:

- claim chain behavior is correct (`2A` blocks before `2D`),
- failure is stable across seeds and repeated runs,
- failure signature is regression-guarded.

## Why It Is Expected Today

- Refinement cell enters a regime where advective dt fallback is active every step (`dt_adv_fallback_fraction=1.0`).
- Robustness core gate then consistently fails due readback/operator criteria.
- No emergency fallback activity is required to produce this failure.

## What Scope Is Needed To Attempt Recovery

Recovery is out of Section-5 execution scope and requires reopening Section-4/operator semantics:

1. dt/CFL semantics review for refinement axis.
2. Refinement-aware stability policy review (if introduced, this is a semantic change).
3. Possible guard/operator interplay changes (only with explicit policy/schema governance).

Any recovery attempt must include:

- new calibration dataset(s),
- new bundle/policy ids,
- updated acceptance evidence,
- explicit trace entry in `19D`.

## Governance Rule

Until a scoped recovery program is executed and recalibrated, this corner remains:

- `cell_classification = confirmed_robustness_fail_corner`
- expected to fail in `2A` under current defaults.
