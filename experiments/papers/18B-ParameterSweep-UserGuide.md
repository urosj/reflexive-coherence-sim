# Paper 18B - Parameter Sweep User Guide (Explore vs Claim)

This guide is for scientists and engineers using the Paper-18 infrastructure to iterate quickly without losing claim integrity.

## Cross-Generation Reference (18 <-> 19*)

This guide is authoritative for v18 user workflow semantics.

If policy/mechanism behavior changes under v19:
- normative specification lives in `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` (and related `19*` docs),
- this guide must include a short pointer note in affected sections stating:
  - what changed,
  - where the v19 normative spec is located,
  - whether impact is on `claim`, `explore`, or artifact comparability/identity.

No implicit carry-over is assumed between v18 and v19 claim semantics.

## What This System Is For

P18 separates two goals that should not be mixed:

- `explore`: learn directionally (what seems to improve behavior) with non-claim outputs.
- `claim`: enforce strict gates (baseline health, robustness, taxonomy, cross-paper, nightly) before treating results as claim candidates.

The separation is intentional: exploration should be fast and informative, while claim runs should be strict and auditable.

## Which Mode Should I Use?

- Use `explore` when you are still tuning envelopes, strict baseline health is not passing, or you are testing directional hypotheses.
- Use `claim` when you are ready to lock a candidate and enforce robustness/taxonomy/cross-paper/nightly claim gates.

## Two Loops

### Explore loop (fast, non-claim)

Core loop (current wrapper default):

- `1C(sim) -> 2C1 -> 2D1 -> (2B --mode explore optional) -> 3B --mode explore -> 3C --mode explore`

Extended loop (candidate deepening):

- `1C(sim) -> 2C1 -> 2D1 -> (2B --mode explore optional) -> 3A -> 3B --mode explore -> 3C --mode explore`

What each step gives you:

- `1C(sim)`: stage execution + promotion spine with simulator backend.
- `2C1`: row-intrinsic analysis (windowed/scalar series) without robustness join.
- `2D1`: operator diagnostics in exploration mode (`claim_eligible=false`).
- `2B --mode explore` (optional): exploration labels/histogram; useful for dashboards and downstream summaries.
- `3B --mode explore`: mapping-only/provisional cross-paper comparability and provenance.
- `3C --mode explore`: nightly integrity for the exploration pipeline (identity + reproducibility drift checks).

Minimal expected artifacts (explore sanity check):

- `reports/1C.done.json`
- `reports/2C1.scalar_series.json`
- `reports/2D1.operator_regime_verdict.json`
- `reports/3B.crosspaper_verdict.json` (`run_mode=explore`)
- `reports/3C.done.json` (nightly run root)

### Claim loop (strict)

- `1C -> 2A -> 2C2 -> 2B --mode claim -> 2D -> 3A -> 3B --mode claim -> 3C --mode claim`

What each step adds beyond exploration:

- `2A`: seed robustness and pack-local baseline pass-rate gates.
- `2C2`: candidate-minus-baseline joined analysis (authoritative claim scalars).
- `2B claim`: strict single-label taxonomy including `claim_candidate` eligibility.
- `2D claim`: operator regime gate in claim path.
- `3A`: local basin-width evidence around finalists.
- `3B claim`: cross-paper verdict under claim semantics.
- `3C claim`: nightly regression stability under claim profile/golden.

Minimal expected artifacts (claim sanity check):

- `reports/2A.seed_matrix.json`
- `reports/2C2.delta_series.json`
- `reports/2B.taxonomy.json`
- `reports/2D.operator_regime_verdict.json`
- `reports/boundary_probe_summary.json`
- `reports/3C.done.json` (nightly run root)

## Baseline Health by Mode

- Explore mode can use runtime-valid baseline policy (`p18_baseline_health_valid_runtime_v1`) to keep learning unblocked while outputs remain non-claim.
- Claim mode uses claim baseline policy (`p18_baseline_health_claim_v1`), and only this path can produce claim-eligible taxonomy outcomes (including `claim_candidate`).

## About 3A in Explore Context

Scientifically, it is useful to probe local basin width around strong exploration candidates.

Current implementation note:

- default explore wrapper does not run `3A`,
- `3A` currently uses `2A` status authority (`reports/2A.seed_matrix.json.rows[].status`) and claim-path prerequisites.

Current limitation + workaround:

- Today, width evidence is collected in claim (or pre-claim with `2A` present); use explore loop for direction, then collect width in claim/pre-claim.

Practical approach today:

- use core explore loop to identify promising regions and maintain reproducibility,
- then either:
  - run `3A` in a pre-claim context where required prerequisites exist, or
  - transition to claim loop and collect `3A` width evidence there.

## Why This Split Matters

- It avoids false confidence from early exploratory wins.
- It prevents accidental promotion of non-claim artifacts.
- It keeps nightly checks useful in both modes:
  - explore nightly catches pipeline drift early,
  - claim nightly protects final claim surfaces.

## How To Run

Explore:

```bash
bash experiments/p18/scripts/run_p18_explore.sh
```

Claim:

```bash
bash experiments/p18/scripts/run_p18_claim.sh
```

Both wrappers create fresh run roots and print authoritative artifact paths.

## How To Interpret Outcomes

- Explore pass means: pipeline integrity and directional evidence are valid for exploration, not claims.
- Claim pass means: strict claim gates passed for that locked campaign identity.

Common expected outcomes:

- explore run passes while `claim_eligible=false`: normal and intended.
- claim path fails on robustness/baseline/operator/crosspaper: this is useful filtering, not pipeline failure.

## Transition: Explore -> Claim

Use this checklist:

1. Exploration shows consistent directional improvement (`2C1`, `2D1`, optional `2B explore`).
2. Reproducibility is stable in `3C --mode explore`.
3. Move candidate manifest/envelope to claim policy surface.
4. Run full claim loop and require `3A/3B/3C` claim to pass.

Only then treat candidates as claim-ready.

## Failure-Code Triage (Quick)

| Failure code | Usually means | Typical next step |
|---|---|---|
| `failed_baseline_health` | Baseline envelope is outside required health policy. | Tune envelope/policy mode first; rerun `1C` before downstream phases. |
| `failed_robustness_pass_rate` | Candidate does not pass required `k/n` seed robustness gate. | Inspect `2A.seed_matrix.json`; increase stability or adjust candidate selection. |
| `failed_operator_regime_shift` | Improvement appears coupled to operator-regime change. | Use `2D/2D1` diagnostics; retune to keep regime stable. |
| `failed_crosspaper_blocked` | Required paper comparability/evaluator gate failed in block mode. | Check `3B.crosspaper_envelope_mapping.json` and per-paper artifacts; fix comparability or evaluator outcome. |
| `failed_nondeterminism_detected` | Replay/rerun produced non-identical deterministic surfaces. | Inspect `1D` evidence; fix seed/runtime/provenance normalization issues. |
| `failed_scalar_inconsistency` | Reported scalar disagrees with authoritative series/policy. | Recompute from authoritative series (`2C1/2C2`), verify scalar policy IDs and conventions. |

## Where To Look Next

- Artifact contract: `experiments/p18/docs/ARTIFACTS.md`
- Nightly/golden policy: `experiments/p18/docs/GOLDENS.md`
- Simulator runtime notes: `experiments/p18/docs/SIM_ENV.md`
- Detailed implementation checklist/evidence: `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`
