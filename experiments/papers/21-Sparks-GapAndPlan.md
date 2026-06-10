# 21 — Sparks: From Proxy Instability to Effective Split

## Status

Draft v1 — implementation handoff paper for the next simulator iteration.

## Purpose

This paper defines the next implementation branch after Paper-20 phenomenology closeout. Its role is to make explicit:

1. what the current `simulation-v19-cuda.py` spark machinery actually implements,
2. where it diverges from the formal spark semantics in the RC paper,
3. what kinds of phenomenology smooth reflexive PDE-like systems should and should not be expected to realize,
4. how to classify the next implementation goals into levels and targets,
5. how to migrate safely from `v19-cuda` to `v21-cuda` without bloating the surrounding Paper-20 machinery,
6. and how to stage implementation so that new work remains scientifically useful, technically disciplined, and semantically honest.

This document is intended to be self-sufficient for a future implementer taking over the simulator and experiment-lane work.

---

## 1. Why a new paper is needed

Paper-20 established a strong phenomenology branch around adaptive timestep collapse, anchor-phase sensitivity, and collapse-adjacent regimes. That branch is now closed as a Paper-20 evidence package: deterministic, robust where applicable, control-tested, and integrated into consumers as context-only with non-promotion semantics.

The next problem is no longer Paper-20 analysis plumbing. The next problem is the simulator itself.

The core issue is that `simulation-v19-cuda.py` contains a spark-related implementation that is useful phenomenologically, but only partially aligned with the formal theory:

* it does detect and route a real instability proxy,
* it does feed that proxy back into the reflexive loop,
* it does grow continuous identity and gate discrete identity births,
* but it does **not** implement the paper’s formal spark event,
* and it contains at least one direct same-step heuristic forcing term that is not paper-derived.

So the next iteration must move from:

* “use the current spark machinery as a useful proxy surface”

toward:

* “make explicit what the current simulator really is, what it is not, and how to evolve it toward stronger effective split behavior without overclaiming formal spark.”

This is the purpose of Paper-21.

---

## 2. Current state of `v19-cuda`: what is implemented

### 2.1 Spark detection in code

In `simulation-v19-cuda.py`, spark detection is not implemented as a theorem-level bifurcation event. It is implemented as a local instability proxy.

Operationally, the code:

1. smooths the coherence field `C`,
2. computes a finite-difference Hessian on the smoothed field,
3. forms a determinant-based degeneracy proxy,
4. computes a metric-weighted gradient norm,
5. normalizes both relative to framewise maxima,
6. and marks spark-like regions where curvature is near-degenerate while the gradient is large.

The hard thresholding logic is approximately:

* low relative determinant (`rel_det < threshold`),
* high relative gradient (`rel_grad > threshold`).

This yields:

* `spark_hard`,
* `spark_soft`,
* and downstream `spark_mask` / score summaries.

The implementation therefore detects **steep near-degenerate fronts**, not formal degenerate critical points.

### 2.2 Spark routing and observables

The spark proxy is then routed through the runtime via `step_events()` and related logic. In practice, the simulator exposes:

* `spark_mask` for runtime routing,
* score summaries such as mean/max spark score,
* thresholded spark extent such as spark-pixel counts,
* visual spark fields in live, snapshot, and replay rendering.

This means spark in `v19` is primarily a **spatial field** and secondarily a set of scalar summaries. It is **not** a first-class discrete event object with formal provenance such as “spark #k created a new basin here.”

### 2.3 Identity channels in code

`v19` contains two identity channels.

#### Continuous identity

A continuous identity field (`I_cont`) evolves every step from a PDE-like update with a spark-weighted source term. This channel exists even when closure mode disables discrete identities.

#### Discrete identities

Discrete identities live in a tensor-like structure (`I_tensor`) and are updated through:

* evolution of existing identities,
* pruning by mass or support conditions,
* birth gating by spark activity, free slots, and birth interval,
* spark-weighted sampling of birth locations,
* Gaussian seeding of new identity slots,
* increment of active identity count (`n_active`).

The code therefore supports:

* continuous identity mass accumulation,
* discrete identity births and counts,
* and later feedback from both channels into coherence and geometry.

### 2.4 Feedback paths back into coherence

The spark proxy returns into the coherence dynamics through two paths.

#### Direct same-step path

A spark mask directly shifts the potential derivative through a term of the form:

`dV -= const * spark_mask`

This affects the same-step core dynamics through:

* `dV`,
* then `phi`,
* then velocity/flux,
* then `dC/dt`.

This is an immediate constitutive forcing path.

#### Indirect next-step path

Spark-soft also seeds the identity channels, which later feed back into:

* the coherence source term,
* the potential tilt,
* curvature-like terms,
* and ultimately the next-step evolution of `C`.

This is a mediated loop path, not an immediate constitutive rewrite.

### 2.5 What `v19` does not implement

`v19` does **not** contain:

* an explicit basin split operator,
* an attractor-count change detector,
* a support-topology surgery step,
* a certification that a new minimum appeared in `C`,
* or any direct proof that the basin count changed from `N` to `N+1`.

So if one asks whether `v19` explicitly implements a basin split, the answer is: **no explicit split implementation exists in `v19-cuda`.**

---

## 3. Where `v19` differs from the paper

### 3.1 Formal spark in the paper

In the paper, spark is a bifurcation event in the coherence landscape. In its strongest local form, spark is tied to a degenerate critical point satisfying:

$$
\nabla C = 0, \qquad \det(\mathrm{Hess},C)=0.
$$

This is not merely a local instability score. It is part of the paper’s stronger claim that a new basin can be born: an event-level change in attractor structure.

### 3.2 Spark semantics mismatch in `v19`

`v19` instead requires:

* near-degenerate curvature,
* **plus large gradient**.

That means the current detector is explicitly not looking for the theorem’s critical-point condition. It is detecting a halo around the putative spark center — usually a steep front or interface zone — rather than the degenerate critical point itself.

So the mismatch is not cosmetic. It changes both:

* **where** spark is said to be,
* and **what evidence** counts as a spark.

### 3.3 The weakest part of the implementation: direct same-step deepening

The term of the form:

`dV -= 0.05 * spark_mask`

is the weakest point in the current implementation.

Reasons:

1. It is inherited and heuristic.
2. It is not paper-derived.
3. It is not small relative to the scale of the base potential term.
4. It directly rewrites the constitutive law in the same step.
5. It turns spark from “detected instability” into “immediate local forcing.”

This is not simply an imperfect approximation of the paper. It is an ad hoc forcing term that semantically breaks the strongest paper interpretation.

### 3.4 What remains aligned

Even with these mismatches, `v19` is not arbitrary. It remains aligned with the theory in the broader loop sense:

* coherence builds geometry-like structure,
* geometry shapes transport/flux,
* flux updates coherence,
* instability feeds back into the loop,
* identity can accumulate and later reshape the dynamics.

So the correct judgment is:

> `v19` implements a **spark-proxy instability channel coupled into the reflexive loop**, but not the paper’s formal spark event.

---

## 4. Why the fields differ: operator regime explanation

The difference between the current simulator fields and the paper’s strongest spark semantics is not only an implementation bug. It reflects a deeper distinction in operator regimes.

### 4.1 Three operator regimes

The relevant theory now distinguishes:

#### Level 0 — fixed operators

* operators are fixed,
* no intrinsic identity selection,
* no true reflexive restructuring.

#### Level 1 — continuously state-dependent operators

* coefficients depend on state,
* smooth reflexivity exists,
* instability can be diagnosed,
* curvature-dependent phenomenology can appear,
* but operator structure itself is not reconfigured.

#### Level 2 — structurally state-dependent operators

* state can change operator structure,
* identity selection becomes intrinsic,
* smooth evolution can fail to be sufficient,
* new basin-creating dynamics become possible in principle.

### 4.2 Where `v19` sits

`v19` is not Level 0. It is clearly beyond fixed-operator dynamics because it contains state-dependent geometry and identity feedback.

But it also does not reach Level 2 in the strong sense. It does not perform explicit operator-topology reconfiguration or basin-certifying split operations.

So the current spark-related fields in `v19` should be understood as **Level-1 instability fields**:

* meaningful,
* dynamical,
* reflexive,
* but not formal structural spark evidence.

This explains why the code can honestly produce:

* spark-proxy fields,
* dt-collapse bands,
* identity births,
* effective interface stress,

without yet implementing the theory’s strongest spark meaning.

---

## 5. How much phenomenology should PDE-like systems be expected to realize?

This question must be answered carefully.

### 5.1 What smooth reflexive PDE-like systems should plausibly realize

A smooth state-dependent coherence PDE, especially when augmented by identity channels, can plausibly realize:

* stiff-transition bands,
* near-degenerate curvature regions,
* front sharpening and interface formation,
* identity-mass accumulation,
* spark-proxy fields,
* path dependence and history dependence,
* phase-sensitive perturb response,
* apparent basin competition,
* and sometimes even split-like behavior in observables.

This is real and already supported by the existing Paper-20 branch.

### 5.2 What they should not automatically be expected to realize

A smooth PDE with fixed operator class, even with state-dependent coefficients, should **not** automatically be expected to realize the strongest theory target:

* certified new-attractor birth,
* basin-count change,
* formal spark semantics,
* intrinsic identity selection in the strongest operator-level sense.

This is especially important if there is already a proof that PDE-only dynamics are insufficient for the strongest RC collapse semantics.

### 5.3 Why the current hybrid system is still worth pushing

The implemented system is not PDE-only anymore. It already contains:

* a PDE-like coherence core,
* continuous identity,
* discrete identities,
* identity feedback into coherence and geometry,
* global coherence restoration.

So even if smooth PDE alone is insufficient, the **implemented hybrid** may still be sufficient for:

* effective split behavior,
* identity-mediated stabilization,
* persistent internal division,
* collapse-adjacent phenomenology stronger than mere front instability.

This is exactly the implementation bridge worth pursuing.

---

## 6. Levels and targets: the implementation classification

The next implementation work should be structured by **levels** and **targets**.

### 6.1 Levels

#### Level A — collapse-adjacent phenomenology

This includes:

* dt-collapse,
* spark-proxy fields,
* interface stress,
* identity growth,
* regime dependence,
* perturb asymmetry,
* collapse-adjacent diagnostics.

This is already where the strongest Paper-20 evidence sits.

#### Level B — effective split behavior

This is the natural next simulator target. It means:

* quasi-separated lobes,
* persistent internal division,
* different perturb responses on different sides,
* identity-mediated stabilization of the division,
* split-like organization that is dynamically real even if not formally certified.

This is the likely envelope of what the hybrid `v21` simulator may be able to realize before full theorem-level machinery exists.

#### Level C — formal spark / true basin birth

This is the strongest theory target:

* degenerate critical-point semantics,
* attractor-count change,
* explicit basin-birth certification,
* structural operator-level identity selection.

This should remain the strictest claim level.

### 6.2 Targets

#### Target 1 — simulator as phenomenology engine

Under this target, success means:

* strong collapse-adjacent regimes,
* effective split signatures,
* stable qualitative transitions,
* high-quality diagnostics,
* identity differentiation,
* clear controls and falsification behavior.

This is the correct near-term target for `v21-cuda`.

#### Target 2 — simulator as theorem-faithful bridge

Under this target, success means:

* formal spark-like semantics are approached,
* explicit split certification becomes possible,
* operator-level identity selection is better approximated,
* the gap to the formal RC theory is narrowed intentionally.

This is not the immediate blocking target for useful work, but it should inform design choices.

### 6.3 The key planning matrix

Every proposed simulator change should be classified by:

1. **which level it targets** (`A`, `B`, or `C`),
2. **which target it serves** (`1` or `2`).

Examples:

* exposing spark deepening scale:

  * level: A/B hygiene,
  * target: 1 first, with some help for 2.

* adding diagnostics for persistent two-lobe organization:

  * level: B,
  * target: 1.

* adding explicit basin-count or split-certification logic:

  * level: C,
  * target: 2.

This matrix should govern implementation prioritization.

---

## 7. Immediate simulator judgment and implementation stance

### 7.1 What to do with direct spark deepening

The direct same-step spark deepening term should no longer remain hidden.

Recommended implementation stance:

* expose it as an explicit parameter, e.g. `spark_deepening_scale`,
* preserve `0.05` as the default initially if continuity with prior `v19` results is required,
* but make ablation mandatory and easy,
* and treat any nonzero use as an intentional experimental choice rather than an invisible constitutive assumption.

The important thing is not only changing the default. The important thing is making the term visible, resolved, and ablatable.

### 7.2 Naming discipline

The current detector/output surfaces should not be left semantically ambiguous.

Implementation-facing semantics should distinguish:

* formal paper spark,
* simulator spark proxy,
* phenomenological spark-adjacent diagnostics.

This distinction should appear in:

* code comments,
* resolved metadata,
* outputs where practical,
* and implementation docs.

### 7.3 What `v21-cuda` should initially try to improve

The near-term task is **not** to leap straight to Level C. The near-term task is to make `v21` a stronger Level-A/Level-B engine by:

* removing hidden same-step semantic forcing,
* improving observability of spark/identity fields,
* improving split-relevant diagnostics,
* preserving or strengthening effective split behavior where it exists,
* and keeping all semantics honest.

---

## 8. Migration strategy: from `v19-cuda` to `v21-cuda`

The correct migration strategy is:

> fork the simulator first, preserve the `v19` artifact contract for as long as possible, and treat the existing Paper-20 machinery as a consumer layer.

This avoids unnecessary code bloat and lets the simulator evolve without prematurely rebuilding the claim/governance infrastructure.

### 8.1 Migration principle

Create:

* `simulations/active/simulation-v21-cuda.py`

as a fork of `simulation-v19-cuda.py`, while preserving the telemetry/stage schema needed by the existing Paper-20 scripts.

### 8.2 Compatibility contract

`v21-cuda` should initially preserve the `v19` artifact contract at least for the explore lane.

Required stage surfaces should remain present, including:

* `post_core_pre_closure`
* `post_g_postblend`
* `post_K_raw`
* `run_summary`

Required run-summary keys should remain available if current consumers depend on them, including fields such as:

* `rb_term_metric_update_norm_tail200_mean`
* `rb_term_metric_update_norm_early200_mean`
* `rb_injection_norm_tail200_mean`
* `sim_device`
* `guard_schema_version`
* `metric_reg_mode`
* `K_reg_mode`

This compatibility should be explicit and testable.

### 8.3 What likely works unchanged if the contract is preserved

The following classes of consumer scripts should work largely unchanged if `v21` preserves the `v19` stage/key contract:

* persistence/control runners already parameterized by `--sim-script`,
* stage-driven analysis consumers,
* dt-collapse lenses,
* perturb scaffold consumers that read stage snapshots,
* manifest/hygiene tools that already support arbitrary simulation lanes.

The shared property here is that they consume **artifact contract**, not simulator filename identity.

### 8.4 What needs patching soon

Some scripts still hardcode `simulation-v19-cuda.py` or otherwise assume the simulator path directly. These are the immediate blockers.

Highest-priority patch:

* parameterize `v20_section6c_perturb_tranche.py` to accept `--sim-script`.

This is the clearest direct blocker to using the current Paper-20 perturb machinery with `v21-cuda`.

### 8.5 What should remain deliberately separate

A true `sim_family="v21"` claim lane should **not** be treated as drop-in.

The following remain distinct and should only be built when `v21` semantics are more stable:

* new policy IDs,
* new threshold bundles,
* new calibration bundles,
* new lineage freezes,
* new nightly mappings,
* new claim-lane campaign validation.

So the initial `v21` lane should be **explore-only, v19-contract-compatible**.

### 8.6 Recommended migration order

1. Define the compatibility contract explicitly.
2. Fork `simulation-v19-cuda.py` to `simulation-v21-cuda.py`.
3. Preserve the `v19` telemetry/stage schema in `v21` initially.
4. Patch `v20_section6c_perturb_tranche.py` to accept `--sim-script`.
5. Reuse the current producer runners with `--sim-script simulations/active/simulation-v21-cuda.py`.
6. Run a small compatibility smoke suite.
7. Only later decide whether `v21` remains explore-only or grows its own claim/governance infrastructure.

### 8.7 Provenance and naming discipline

Even when `v21` is contract-compatible with `v19`, outputs must clearly say:

* `sim_family = "v21"`
* `sim_script = simulation-v21-cuda.py`

Compatibility must not create identity ambiguity.

---

## 9. Immediate implementation plan for `v21-cuda`

This section defines the first implementation wave.

### 9.1 Wave 1 — controlled fork and compatibility

#### Goals

* create `simulation-v21-cuda.py`,
* preserve v19 artifact compatibility,
* avoid any claim-lane expansion,
* make simulator-family identity explicit.

#### Required changes

1. fork simulator file,
2. preserve stage/hook/run-summary schema,
3. add explicit resolved metadata indicating `sim_family = v21`,
4. patch direct runner blockers to accept `--sim-script`,
5. add a short compatibility note into the Paper-20 docs.

#### Acceptance

* existing Paper-20 explore tools can consume `v21` outputs with minimal changes,
* no v21 run can be mistaken for v19 claim evidence,
* no claim/governance infrastructure is silently widened.

### 9.2 Wave 2 — spark-forcing hygiene and observability

#### Goals

* expose direct spark deepening as a parameter,
* preserve backward continuity while enabling ablation,
* improve semantic visibility of spark-proxy behavior.

#### Required changes

1. replace hardcoded same-step deepening scale with a resolved parameter such as `spark_deepening_scale`,
2. keep default equal to current `v19` value initially if continuity is required,
3. echo resolved value into telemetry/run metadata,
4. clarify spark semantics in code/comments/metadata,
5. add minimal regression coverage for `0.0` vs current-default resolution.

#### Acceptance

* same-step forcing is no longer hidden,
* ablation is easy to perform,
* old behavior is reproducible explicitly,
* outputs preserve simulator-proxy semantics.

### 9.3 Wave 3 — Level-A diagnostics cleanup

#### Goals

Strengthen the simulator as a phenomenology engine.

#### Candidate work

* improve spark extent/count persistence if useful analytically,
* expose identity-channel diagnostics more clearly,
* make direct vs indirect spark feedback easier to separate in outputs,
* add split-relevant fields without overclaiming formal split.

#### Acceptance

* better observability of spark-proxy and identity-mediated dynamics,
* no promotion drift in naming or outputs.

### 9.4 Wave 4 — Level-B effective split diagnostics

#### Goals

Push the hybrid simulator toward effective split characterization.

#### Candidate diagnostics

* persistent two-lobe organization metrics,
* neck/pinch persistence metrics,
* opposite-side perturb asymmetry,
* interface-localized spark/identity concentration,
* post-trigger persistence of division,
* identity-mediated stabilization signatures.

#### Acceptance

* effective split behavior can be distinguished from simple front instability,
* the simulator can support stable split-like phenomenology claims at Level B.

### 9.5 Wave 5 — Target-2 bridge work (optional, later)

#### Goals

Narrow the gap to formal spark semantics.

#### Candidate work

* explicit split-certification logic,
* basin-count approximations,
* operator-structure change proxies,
* stronger critical-point diagnostics,
* support-topology transition diagnostics.

#### Acceptance

* the simulator moves closer to Level C,
* but still without overclaiming theorem completion unless those mechanisms are actually present.

---

## 10. How to judge future changes

Every future simulator change should answer four questions.

### 10.1 What level does it target?

* A: better collapse-adjacent phenomenology
* B: stronger effective split behavior
* C: closer formal spark semantics

### 10.2 What target does it serve?

* 1: better phenomenology engine
* 2: better theorem-faithful bridge

### 10.3 Does it reduce or increase semantic debt?

Examples of reducing semantic debt:

* exposing hidden forcing terms,
* improving naming clarity,
* separating proxy fields from event claims,
* preserving explicit provenance.

Examples of increasing semantic debt:

* adding new hidden forcing terms,
* reusing “spark” without qualifiers,
* allowing consumers to treat proxy fields as formal evidence.

### 10.4 Does it preserve explore-lane discipline?

For the initial `v21` branch:

* preserve compatibility with existing explore machinery,
* avoid accidental claim-lane expansion,
* keep provenance explicit,
* preserve non-promotion where formal evidence is absent.

---

## 11. Concrete near-term recommendations

### Recommendation 1

Fork `simulation-v19-cuda.py` to `simulation-v21-cuda.py` immediately, preserving the artifact contract.

### Recommendation 2

Patch direct runner blockers, especially the perturb tranche runner, to accept `--sim-script`.

### Recommendation 3

Make direct spark deepening explicit and ablatable.

### Recommendation 4

Retain current default deepening scale initially only if needed for continuity, but never again as a hidden constant.

### Recommendation 5

Treat current spark semantics everywhere as **simulator spark proxy**, not formal spark.

### Recommendation 6

Use `v21` first as a Target-1 simulator for Level-A and Level-B work, not as a premature Level-C claim simulator.

### Recommendation 7

Only build dedicated `v21` claim/governance infrastructure once `v21` semantics have stabilized enough to justify new policy IDs, calibration, thresholds, lineage freezes, and nightly mappings.

---

## 12. Final implementation stance

The current simulator is not a failed version of the theory. It is a useful but semantically mixed bridge.

Its strongest honest reading is:

* it implements meaningful collapse-adjacent and spark-proxy phenomenology,
* it already contains identity-bearing auxiliary fields that feed back into coherence,
* it may therefore be able to realize **effective split behavior** even though PDE-only systems are insufficient,
* but it does not yet implement the paper’s formal spark or explicit basin birth.

Therefore the correct next move is not to discard the simulator, and not to overclaim it. The correct next move is to:

1. fork it cleanly into `v21-cuda`,
2. preserve compatibility with the existing Paper-20 machinery,
3. reduce semantic debt,
4. strengthen it as a Level-A/Level-B phenomenology engine,
5. and only later decide what additional machinery is minimally required to approach Level C.

This is the implementation program defined by Paper-21.

---

## 13. Handoff summary

For a new implementer, the immediate practical sequence is:

1. Create `simulation-v21-cuda.py` as a disciplined fork of `v19`.
2. Preserve the `v19` explore-lane artifact contract.
3. Patch `v20_section6c_perturb_tranche.py` to accept `--sim-script`.
4. Reuse existing Paper-20 explore machinery against `v21` outputs.
5. Expose `spark_deepening_scale` and make same-step forcing ablatable.
6. Keep current spark outputs explicitly labeled as simulator-proxy semantics.
7. Build Level-A cleanup and Level-B effective-split diagnostics before attempting any Level-C claims.
8. Delay all true `v21` claim/calibration/governance infrastructure until `v21` semantics are intentionally frozen.

That is the shortest path that is technically safe, scientifically useful, and semantically honest.
