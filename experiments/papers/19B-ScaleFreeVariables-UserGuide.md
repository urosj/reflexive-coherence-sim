# Paper 19B - Scale-Free Variables User Guide (v19 Claim/Explore)

Date: 2026-03-02

Companion to:
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `experiments/papers/19E-ScaleFreeVariables-KnownCornerMemo.md`
- `experiments/papers/19F-ScaleFreeVariables-EvolutionStub.md`
- `experiments/papers/18B-ParameterSweep-UserGuide.md`
- `experiments/papers/18C-ParameterSweep-AgenticGuide.md`

## Purpose

Operator guide for Paper-19 `v19` claim/explore workflow.

Use this guide to:
- run `v19` through canonical Paper-18 campaign plumbing,
- interpret claim outcomes with bucket-valve semantics,
- keep v18/v19 comparability boundaries explicit.

## Family Boundary (18 <-> 19)

- `v18` and `v19` are separate simulator families.
- Do not treat cross-family metric similarity as claim evidence unless compare policy explicitly opts in.
- Nightly/golden selection is family-aware (`sim_family` route in nightly policy).

Normative behavior for `v19` lives in `19*` papers; `18*` papers remain canonical for `v18`.

## Current v19 Defaults (Claim Surface)

- Baseline health default for v19 claim lane:
  - `p19_baseline_health_claim_calibrated_v1`.
- Calibration policy default:
  - `p19_claim_calibration_policy_v3`.
- Calibration bundle:
  - `v19_claim_calibration_bundle_v5`.
- Bucket valve policy:
  - `p19_bucket_valve_v1`.
- Claim-fail allowlist policy:
  - `p19_claim_fail_allowlist_v1`.
- Velocity guard claim gate:
  - telemetry enabled, claim gate remains disabled in current frozen bundle (`enabled=false` for `v_guard_*` thresholds).

## Canonical Run Discipline

1. Use CUDA for v19 claim runs.
2. Use fresh output roots for each run.
3. Keep policy/golden selection on the default nightly policy unless intentionally testing overrides.
4. Keep calibration bundle immutable; use new bundle/policy versions for updates.

## Canonical Commands

Claim wrapper (simulator backend, v19 manifest):

```bash
bash experiments/p18/scripts/run_p18_claim.sh \
  --execution-backend simulator \
  --manifest <V19_MANIFEST_JSON> \
  --policy experiments/p18/manifests/p18_nightly_policy_v1.json \
  --simulator-storage-mode memory \
  --simulator-snapshot-interval 100
```

Explore wrapper (simulator backend, v19 manifest):

```bash
bash experiments/p18/scripts/run_p18_explore.sh \
  --execution-backend simulator \
  --manifest <V19_MANIFEST_JSON> \
  --policy experiments/p18/manifests/p18_nightly_policy_v1.json
```

## Artifact Read Order (Claim)

Read in this order:
1. `campaign/reports/campaign_verdict.json`
2. `campaign/reports/campaign_digest.json`
3. `campaign/reports/promotion_report.json`
4. `campaign/reports/2A.robustness_verdict.json`
5. `campaign/reports/2D.operator_regime_verdict.json`
6. `<run_root>/nightly_digest.json`
7. `<run_root>/nightly_digest_diff.json`

For v19 claim interpretation, verify:
- resolved policy id (`p19_claim_calibration_policy_v3`),
- resolved bundle id (`v19_claim_calibration_bundle_v5`),
- `sim_device=cuda`,
- runtime provenance pins (guard schema and stage pins).

## Validity and Claim Semantics

v19 bucket valve semantics are strict:
- `invalid`: stop claim chain.
- `warning`: continue chain with `claim_eligible=false`.
- `valid`: claim eligibility allowed (subject to downstream phases).

Known matrix classification from Section-5:
- `(nx=512, dx=0.025)` is a confirmed robustness-failing corner under current semantics.
- It is expected to stop at `2A` with stable failure signature; this is not a pipeline defect.

## Nightly Interpretation

- If a v19 run is compared against v18 golden, identity drift is expected.
- Correct v19 nightly lane should resolve `p18_golden_nightly_digest_v2_v19.json`.
- Keep identity drift strict; do not "fix" by widening ignore sets.

## Documentation and Trace Discipline

When adding new v19 evidence:
1. Update `19D` with commands, decisions, reversals, and artifact paths.
2. Update `19A` checklist status with explicit evidence links.
3. If semantics/policy changes, bump policy/bundle ids and update companion docs.

## Related Closeout Memos

- known failing refinement corner summary:
  - `experiments/papers/19E-ScaleFreeVariables-KnownCornerMemo.md`
- evolution/versioning rules for future v19 updates:
  - `experiments/papers/19F-ScaleFreeVariables-EvolutionStub.md`
