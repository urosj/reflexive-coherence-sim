# P18 Release Snapshot (2026-02-26)

This snapshot marks the Paper-18 framework as complete for current scope.

## Scope Closed

- claim/explore split with explicit mode semantics,
- deterministic manifest/policy/lineage/hash gating,
- staged runner + reproducibility gates,
- robustness/taxonomy/analysis/operator contracts,
- boundary/crosspaper/nightly closure,
- simulator seam binding at execution adapter,
- delivery wrappers + packaged manifests/goldens/docs.

## Canonical Entry Points

- claim wrapper:
  - `bash experiments/p18/scripts/run_p18_claim.sh`
- explore wrapper:
  - `bash experiments/p18/scripts/run_p18_explore.sh`

## Canonical Paper-18 Docs

- architecture/plan: `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- implementation/evidence: `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`
- scientist/engineer guide: `experiments/papers/18B-ParameterSweep-UserGuide.md`
- agentic operations guide: `experiments/papers/18C-ParameterSweep-AgenticGuide.md`

## Operational Notes

- Use fresh run roots for every run.
- Do not switch baseline policy inside a campaign root.
- Explore and claim artifacts are intentionally non-interchangeable.
- Optional explore taxonomy is consumed by `3B/3C` only when present and valid; partial/mismatched pairs fail.

## Known Deliberate Constraints

- `3A` is not in default explore wrapper path and is currently claim/pre-claim oriented (`2A` status authority).
- Explore mode is non-claim by design (`claim_eligible=false`).

## Hand-off Intent

From this point, primary effort should shift from framework plumbing to science loops:

1. explore directional gains and candidate regions,
2. promote stable candidates into claim surface,
3. close claim evidence with `3A/3B/3C` in claim mode.

