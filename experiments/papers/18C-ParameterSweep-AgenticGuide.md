# Paper 18C - Parameter Sweep Agentic Guide

Date: 2026-02-26

Companion to:
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`
- `experiments/papers/18B-ParameterSweep-UserGuide.md`

## Cross-Generation Reference (18 <-> 19*)

This guide is authoritative for v18 agentic execution semantics.

If policy/mechanism behavior changes under v19:
- normative specification lives in `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` (and related `19*` docs),
- this guide must include a short pointer note in each affected execution/policy section stating:
  - what changed,
  - where the v19 normative spec is located,
  - whether impact is on `claim`, `explore`, or artifact comparability/identity.

No implicit carry-over is assumed between v18 and v19 claim semantics.

## Purpose

This document is an operator guide for agentic runs and automated sweeps.
It is written as execution instructions for the agent itself:

- how to choose the next experiment,
- how to run it safely,
- how to interpret artifacts,
- how to decide the next step without drifting semantics.

---

## 1) Operating Principles (Non-Negotiable)

1. Never mix exploration and claim semantics.
2. Treat lock identity as immutable truth:
   - `manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`, `row_plan_hash`, `bundle_hashes`.
3. Consume authoritative JSON only (never markdown/log text for decisions).
4. Use fresh output roots for every run.
5. Promote changes via policy/manifest bundle updates, not ad-hoc runtime behavior.
6. Never switch baseline health policy inside the same campaign root; policy switch requires:
   - new locked manifest,
   - fresh run root.

## 1.1 Hard Stop Conditions (Do Not Continue)

If any condition below is observed, stop the pipeline and resolve before continuing:

1. Identity mismatch across authoritative artifacts:
   - `manifest_hash`,
   - `row_plan_hash`,
   - `bundle_hashes`.
2. `failed_nondeterminism_detected`.
3. `failed_scalar_inconsistency`.

Do not continue to downstream phases in the same cycle after these failures.

---

## 2) Two Execution Tracks

## 2.1 Explore track (direction-finding, non-claim)

Default loop:

- `1C(sim) -> 2C1 -> 2D1 -> (2B --mode explore optional) -> 3B --mode explore -> 3C --mode explore`

Use when:

- strict baseline claim policy is not passing,
- envelope is still being tuned,
- objective is mechanism discovery, not claim closure.

Expected mode markers:

- `claim_eligible=false`
- taxonomy mode (if used): `exploration_non_claim`
- run `3A` in explore only when `2A` exists; otherwise skip width and treat width evidence as claim/pre-claim only.

## 2.2 Claim track (strict closure)

Loop:

- `1C -> 2A -> 2C2 -> 2B --mode claim -> 2D -> 3A -> 3B --mode claim -> 3C --mode claim`

Use when:

- baseline is claim-policy healthy,
- robustness is expected to hold,
- candidate is being prepared for claim-ready evidence.

Expected mode markers:

- `claim_eligible=true`
- taxonomy may emit `claim_candidate` only in this track.

---

## 3) Canonical Artifacts to Read

Read these first for every run:

1. `reports/campaign_verdict.json`
2. `reports/campaign_digest.json`
3. `reports/promotion_report.json`

Then read mode-specific artifacts:

- Explore:
  - `reports/2C1.scalar_series.json`
  - `reports/2D1.operator_regime_verdict.json`
  - `reports/2B.explore_taxonomy.json` (if present)
  - `reports/3B.crosspaper_verdict.json`
  - nightly `<run_root>/nightly_digest.json`

- Claim:
  - `reports/2A.seed_matrix.json`
  - `reports/2A.robustness_verdict.json`
  - `reports/2C2.delta_series.json`
  - `reports/2B.taxonomy.json`
  - `reports/2D.operator_regime_verdict.json`
  - `reports/boundary_probe_summary.json`
  - nightly `<run_root>/nightly_digest.json`

---

## 4) Agentic Sweep Planning Algorithm

For each sweep cycle:

1. Pick one mechanism lens (do not mix multiple new lenses in one cycle).
2. Select 1 knob (2 max) and small grid:
   - scout: 3-5 values,
   - fixed seed first (`42`), then seed replay if promising.
3. Keep horizon small in exploration (`stage1-focused`) unless testing long-tail behavior.
4. Run selected loop.
5. Rank outcomes by policy-consistent signals.
6. Decide next step from decision table (Section 7).

Default scout grid templates:

- scale knobs: `{0.5, 0.75, 1.0, 1.5, 2.0}`
- eps/regularization knobs: `{0.5, 1.0, 2.0}`

---

## 5) Run Procedure (Agent Checklist)

Before run:

1. Confirm mode (`explore` or `claim`).
2. Confirm manifest lock identity and baseline policy ID match intended mode.
3. Allocate fresh `out_root/run_id`.
4. Ensure backend is explicit (`synthetic` or `simulator`).

Run:

- Explore wrapper:
  - `bash experiments/p18/scripts/run_p18_explore.sh ...`
- Claim wrapper:
  - `bash experiments/p18/scripts/run_p18_claim.sh ...`

After run:

1. Verify terminal done marker:
   - `reports/3C.done.json` for wrapper-driven end-to-end runs.
2. If failed, read `reports/<phase>.failure.json` and `failure_code.txt`.
3. Record decision rationale from authoritative artifacts only.

---

## 6) Interpretation Rules

## 6.1 Explore interpretation

Primary question:

- Is direction improving without obvious operator/mechanism invalidation?

Read in this order:

1. `2C1`: trajectory/scalar direction.
2. `2D1`: operator anchors (`stable` vs `shifted`).
3. `3B explore`: comparability/provenance state.
4. `3C explore`: reproducibility/integrity drift.

Do not call any explore result claim-ready.

## 6.2 Claim interpretation

Primary question:

- Does candidate satisfy full strict chain and remain stable/reproducible?

Read in this order:

1. `2A`: robustness pass-rate and missing-baseline status.
2. `2C2`: candidate-minus-baseline scalars.
3. `2B claim`: strict label and evidence pointers.
4. `2D claim`: operator regime gate.
5. `3A`: basin width around finalists.
6. `3B claim`: cross-paper gate.
7. `3C claim`: nightly stability.

---

## 7) Decision Table for Next Step

| Observed outcome | Interpretation | Next step |
|---|---|---|
| `failed_baseline_health` in explore | Envelope not yet viable under selected baseline policy/horizon. | Retune envelope or policy mode; rerun `1C` before downstream phases. |
| `failed_robustness_pass_rate` in claim | Candidate not robust across required seeds. | Narrow/shift candidate region; inspect failing row/seed pairs in `2A.seed_matrix.json`. |
| `failed_operator_regime_shift` | Improvement tied to operator regime change. | Reject for claim; retune toward regime stability, re-evaluate in `2D/2D1`. |
| `failed_scalar_inconsistency` | Scalar/report derivation mismatch vs policy. | Fix scalar pipeline consistency; rerun affected analysis phases. |
| `failed_crosspaper_blocked` | Required comparability/evaluator gate failed. | Resolve envelope comparability or paper evaluator conditions before retry. |
| `failed_nondeterminism_detected` | Determinism contract broken. | Resolve reproducibility before accepting any ranking/scoring signal. |

---

## 8) Promotion of Explore Candidate to Claim Candidate

Only promote when all are true:

1. Explore nightly (`3C explore`) stable across reruns.
2. Directional gains repeat across at least one seed replay.
3. Operator diagnostics remain stable (`2D1` not shifted).
4. Candidate can run under claim baseline policy surface.

Then:

1. switch to claim manifest/policy surface,
2. run full claim chain,
3. require `3A/3B/3C` claim completion before any claim statement.

---

## 9) Where to Base Decisions

Use these evidence surfaces for decisions:

- Identity and mode truth:
  - `campaign_verdict.json`, `campaign_digest.json`
- Ranking/provenance truth:
  - `promotion_report.json`
- Scalar/operator truth:
  - `2C1/2C2` + `2D1/2D`
- Closure truth:
  - `3A`, `3B`, `3C` artifacts

Avoid decision bases:

- markdown narrative,
- raw logs as primary evidence,
- path names/timestamps.

---

## 10) Minimal Agent Output for Each Cycle

Every cycle summary should include:

1. run identity (`campaign_id`, `manifest_hash`, `run_mode`, backend),
2. phase outcomes (`done`/`failure_code`),
3. top candidate(s) and why (artifact-backed),
4. explicit next action from Section 7 table.

This keeps iterations auditable and machine-comparable.

Canonical cycle summary schema (recommended):

```json
{
  "schema_id": "p18_agent_cycle_summary_v1",
  "campaign_id": "<string>",
  "run_mode": "explore|claim",
  "execution_backend": "synthetic|simulator",
  "manifest_hash": "<hex>",
  "analysis_bundle_lineage_id": "<hex>",
  "row_plan_hash": "<hex>",
  "phase_outcomes": [
    {"phase": "1C", "status": "done|failed", "failure_code": "<string-or-empty>"}
  ],
  "top_candidates": [
    {"row_id": "<string>", "reason": "<artifact-backed short rationale>"}
  ],
  "next_action": {
    "decision_rule": "<Section 7 row key>",
    "command_hint": "<next command>"
  }
}
```
