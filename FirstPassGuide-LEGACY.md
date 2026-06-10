# First Pass Guide

This guide is for a new user who wants to answer, quickly and correctly:

- what this repo is trying to do,
- which outputs belong to which analysis stack,
- how to interpret "good/bad" without mixing metrics from different papers.

## 1) Start Here

- Project map and current simulator lane: `README.md`
- Paper/runbook arc: `experiments/README.md`
- Fast runnable path: `QuickStart.md`

## 2) Keep These Layers Separate

The repo has one simulator family and multiple analysis layers on top of it.

- Simulators (the dynamics): `simulations/active/simulation-v12-cuda.py` .. `simulations/active/simulation-v16-cuda.py`
- Paper 13 (persistence/organism scoring): `outputs/p13b-.../organism_scores.json`
- Paper 14 (experience read-back audit): `outputs/readback-baseline/.../scores.json`
- Paper 15 (landscape composition + strict comparison): `outputs/p15-.../...`

Do not compare scores across layers as if they were the same target.

## 3) What "Best" Usually Means Here

"Best" can mean different things:

- "best feature coverage" for a simulator lane (often v16 in README context),
- best persistence score in Paper 13 outputs,
- best strict efficacy in Paper 14/15 read-back outputs.

Always check which metric family is being used before interpreting a claim.

## 4) Output Type Quick Classifier

If you open a JSON and see:

- `schema_name: OrganismPersistenceScore` -> Paper 13 persistence scoring.
- `decision_loose`, `decision_strict`, `paper15_effective` -> Paper 14/15 read-back scoring.
- `decision_gain_stability`, `FRG_ratio_B`, `beta_star` -> Suite-B/Tier-C (Paper 15 path).

## 5) Read-back in One Page

The read-back stack asks:

1. Does changing `beta_rb` causally change dynamics?
2. Do changes accumulate over time (not only at one step)?
3. Are observed effects intrinsic, or mostly produced by clamps/floors/regularization?

Main diagnostics:

- `FRG` = immediate sensitivity of flux to `beta_rb`
- `LCE` = lagged divergence accumulation
- `CAI` = where attenuation happens in the operator pipeline
- `ALI` = whether read-back signal is novel vs redundant with gradient structure
- `detK_used_floor_frac*` = whether behavior is clamp/floor dominated

## 6) Two Common Misreads

1. "v16 is best everywhere."
- Usually false. It often means "most feature rich lane," not "highest score for every paper."

2. "Low FRG ratio means wrong implementation."
- Not necessarily. It can mean nonlinear saturation, clamp-dominated response, or transport-dominated concavity.

## 7) Suggested First 30 Minutes

1. Read `README.md` (entry points + caveats).
2. Read `experiments/README.md` (what Papers 13/14/15 each evaluate).
3. Open one Paper 13 output and one Paper 14 output side-by-side.
4. Verify you can explain why their score fields are not interchangeable.
5. Run one smoke script:
   - `bash experiments/scripts/run_readback_iteration4_tierB.sh`

## 8) If You Get Stuck

Use this order:

1. Identify the layer (simulator vs Paper 13 vs Paper 14/15).
2. Identify the decision field used for claims.
3. Check whether thresholds and run envelope were controlled.
4. Only then compare runs.

## Appendix A) Example Interaction (First-Pass Q&A)

The goal of this appendix is to show the style of questions that quickly disambiguate
concepts in this repo.

1. Q: "Is experience read-back here just whether read-back flux exists in equations?"
A: Not by itself. The audit target is effective causality: does intervening on `beta_rb`
change immediate and lagged dynamics, and can we localize why.

2. Q: "What does Tier B actually implement?"
A: Paired branches (`baseline`, `rb`, `rb2`) plus metrics (`FRG`, `LCE`, `RLI`, `ALI`,
`CAI`, `OCR`) and decisions (`decision_loose`, `decision_strict`, `paper15_effective`).

3. Q: "So the point is future influence and interpretability, not term existence?"
A: Yes. It distinguishes ontology ("term exists") from efficacy ("term changes outcomes")
and mechanism ("where/how effects survive or are suppressed").

4. Q: "What does concave/saturated response with higher beta mean?"
A: Diminishing marginal gain: additional beta increments produce smaller normalized
response. In practice this appears as low FRG ratios.

5. Q: "If the system is nonlinear, is this a tool for behavior exploration rather than
proving RC code correctness?"
A: Yes. Use it for causal behavior diagnostics. Use equation/invariant/unit checks for
implementation correctness.

6. Q: "How do CAI/ALI/FRG/LCE explain failure modes?"
A: `FRG` = immediate controllability, `LCE` = lagged accumulation, `CAI` = suppression
stage locator, `ALI` = novelty vs redundancy of read-back channel.

7. Q: "Why did people say v16 is best?"
A: Usually "best feature coverage" (instrumentation/modes), not universally highest
Paper-13 organism score or universally best strict efficacy.

8. Q: "What is 'operator behavior not dominated by detK clamping'?"
A: It means update behavior is mostly driven by transport/geometry dynamics, not by
regularizer floor hits. Clamp dominance is commonly witnessed by high
`detK_used_floor_frac`.

9. Q: "What is 'the operator' here?"
A: The update map through `K/g` stages (`post_K_raw`, `post_K_regularized`,
`post_g_preblend`, `post_g_postblend`) that shapes flux and next-state evolution.

10. Q: "Does concavity just mean nonlinearity with a sweet spot?"
A: Sometimes yes, but not always benign. It can also indicate clamp-dominated response.
Use clamp witnesses and CAI context before calling it a healthy sweet spot.

11. Q: "So this framework separates intrinsic RC-loop impact from min/max policy impact?"
A: Exactly. That separation is one of the central reasons this audit stack exists.

## Appendix B) Practical Walkthrough (Read One JSON End-to-End)

This appendix is a "do this in 5 minutes" parse flow.

### B1) Paper-13 example (your active type): `organism_scores.json`

Example artifact:
- `outputs/p13b-cell1-single-v15-bestfull-anim-s2000/organism_scores.json`

Read in this order:

1. Confirm schema/layer
- `schema_name = OrganismPersistenceScore` -> this is Paper-13 persistence, not read-back Tier-B.

2. Check final pass signal
- `decision_org`
- `hard_gate_pass`

3. Check composite + components
- `score_org` (composite)
- `score_id` (identity axis)
- `score_field` (field/morphology axis)

4. Check classifier mode context
- `classifier_block.mode`
- `classifier_block.details.fp_failure_detected`
- `classifier_block.details.mode_evidence`

5. Check margins/threshold context
- `margins.*`
- `thresholds.*`

Fast interpretation template:
- "Layer is Paper-13 persistence."
- "Run passes/fails organism gate via `decision_org` and `hard_gate_pass`."
- "Main strength/weakness comes from `score_id` vs `score_field` balance."
- "Mode label explains *why* (for example internal implosion vs undetermined)."

### B2) Paper-14 example (Tier-B): `scores.json`

Example artifact type:
- `outputs/readback-baseline/.../scores.json`

Read in this order:

1. Confirm schema/layer
- `frg_suite`:
  - `"A"` -> Tier-B Suite-A causal audit
  - `"B"` fields are produced through Tier-C wrappers

2. Check claim-grade decision first
- `decision_strict`
- `paper15_effective`
- `strict_failed_thresholds` (if strict is not effective)

3. Check core causal panel
- `OCR_active_median_rb`
- `FRG1_median`, `FRG2_median`, `FRG_saturation_ratio`
- `LCE_C_auc`
- `DeltaRLI_auc`

4. Check mechanism diagnostics
- `flags.Saturation_clamp`
- `flags.Redundant_channel`
- `negative_control_pass` (if present)
- `readback_score` (ranking heuristic only; do not use as a truth label)

5. Check provenance/control
- `thresholds_source`
- `thresholds`
- beta triplet metadata:
  - `beta_rb_baseline`
  - `beta_rb_test`
  - `beta_rb_frg2`

Fast interpretation template:
- "Layer is Tier-B read-back audit (`frg_suite=A`)."
- "Use `decision_strict`/`paper15_effective` as claim-grade status."
- "Use failed thresholds + flags to explain failure mode."
- "Use `readback_score` only as ranking support."

### B3) Minimal cross-layer sanity check before comparing any two runs

Only compare runs directly if all are true:

1. Same layer (Paper-13 vs Paper-14/15 not mixed).
2. Same envelope (grid, steps, key toggles, seed policy).
3. Same threshold source for decisioned metrics.
4. Same meaning of "best" (feature coverage vs persistence score vs strict efficacy).

## Appendix C) Agent-Pointing Examples (Prompt -> Interpretation)

This appendix shows how to point an agent at artifacts and what a useful answer looks like.

Before prompting, pick the matching agent guide:

- Paper-13 persistence and parameter-search context:
  - `experiments/papers/13E-FieldPersistence-AgenticParameterSearchSpaceGuide.md`
- Paper-14 read-back audit context (Tier A/B/C, packet verification):
  - `experiments/papers/14C-ExperienceReadback-AgenticGuide.md`
- Paper-15 landscape/agent-request context (spec/init-field -> analyze/visualize):
  - `experiments/papers/15H-CoherenceLandscape-AgenticGuide.md`

### C1) Example prompt for Paper-13 artifact interpretation

```text
Interpret this run:
outputs/p13b-cell1-single-v15-bestfull-anim-s2000/organism_scores.json

Please report:
1) what analysis layer this belongs to,
2) pass/fail status,
3) top 3 fields that explain the result,
4) one caveat.
```

Good agent response shape:
- Layer identification first (Paper-13 persistence).
- Explicit decision fields cited (`decision_org`, `hard_gate_pass`).
- Driver fields cited with values (`score_org`, `score_id`, `score_field`, classifier mode evidence).
- One caveat about scope (for example: not a Tier-B read-back efficacy claim).

### C2) Example prompt for Paper-14 Tier-B interpretation

```text
Interpret this Tier-B packet:
outputs/readback-baseline/tierB-smoke/simulation-v16-cuda/seed-1/scores.json

Please report:
1) strict claim status,
2) failed thresholds if any,
3) likely failure mechanism,
4) whether readback_score changes your claim.
```

Good agent response shape:
- Claim-grade status from `decision_strict` / `paper15_effective`.
- `strict_failed_thresholds` listed directly (if any).
- Mechanism diagnosis using flags/metrics (`Saturation_clamp`, `Redundant_channel`, FRG/LCE/RLI context).
- Explicit statement that `readback_score` is ranking support, not truth predicate.

### C3) Example prompt when comparing runs

```text
Compare these two outputs:
1) outputs/p13b-cell1-single-v15-bestfull-anim-s2000/organism_scores.json
2) outputs/readback-baseline/tierB-smoke/simulation-v16-cuda/seed-1/scores.json

Tell me which one is better.
```

Good agent response shape:
- First reject direct comparison as cross-layer mismatch (Paper-13 vs Paper-14).
- Ask or infer comparison target:
  - persistence quality, or
  - read-back strict efficacy.
- Then provide layer-appropriate winner under that target.

### C4) Minimal "quality bar" for agent interpretation

A strong interpretation should always include:

1. Layer declaration (what scoring family is this?).
2. Decision field declaration (which key drives claim status?).
3. Mechanism explanation (which metrics/flags explain the decision?).
4. Scope caveat (what this result does not prove).
