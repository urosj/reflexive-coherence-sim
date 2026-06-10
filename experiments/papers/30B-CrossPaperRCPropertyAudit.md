# Cross-Paper RC Property Audit

Date: 2026-05-23

Status: lightweight method start, non-promoting

Scope:

```text
P16 through P30 evidence, read through PH-3 orthogonal structural pressure and
the GRC/LGRC activity-sidecar idea.
```

This artifact is not a new paper and not a full imported agentic-protocols
basin. It is a first decision surface for the question:

```text
Given limited success identifying stable RC properties in the PDE simulator,
what property of RC are we misunderstanding, and how should we inspect the
system if the goal is an abundant RC environment with many evolving basins?
```

## 1. Working Proposition

The current evidence suggests that PDE-RC has not been failing mainly because
we have not found the right universal stabilizing parameters.

It has been failing because several target concepts were framed as static
object properties when the simulator is showing regime-scoped carrier ecology.

The core correction is:

```text
stability is not persistence of an authored shape.
reinforcement is not adding coherence mass.
shape is not the authored mask.
an evolving basin is not simply a basin that remains visible over time.
and the observed RC object changes when the method changes what is observable.
```

More accurate working definitions:

```text
stability:
  preservation of a continuation class under a declared regime, substrate
  ecology, perturbation family, and comparator policy.

reinforcement:
  a redistribution/closure change that increases future carrier-specific
  returnability or responsiveness without being reproduced by local or active
  carrier-null supports.

shape:
  the observed carrier relation formed by the PDE under a regime, including
  peak, body, support ecology, flux/readback surfaces, and lineage.

evolving basin:
  a support-regime lineage whose boundary, carrier object, flow channels,
  phase behavior, scale behavior, and perturbation response change while
  remaining reconstructable as one continuation history.
```

Claim ceiling:

```text
methodological hypothesis only.
No P29 learning claim.
No P28 experience claim.
No agency, semantic, spark, collapse, or PyGRC-equivalent event claim.
```

## 1.1 Theory And Implementation Grounding

This audit must stay grounded in two authorities:

```text
theory authority:
  papers/2025-11*
  papers/2026-*

implementation authority:
  simulations/active/simulation-v22-cuda.py
```

Relevant theory surfaces:

```text
papers/2025-11-Coherence.md
papers/2025-11-FractalReflexiveCoherence.md
papers/2025-11-RC-IdentityChoiceAbundance.md
papers/2025-11-ReflexiveCoherence.md
papers/2025-11-SeedsOfLife.md
papers/2026-01-LanguageOfBecoming.md
papers/2026-01-LoB-Reinforcement.md
papers/2026-02-ComposingCells.md
```

Grounding rule:

```text
Use the theory papers to define the intended RC property.
Use simulation-v22-cuda.py to define what the current PDE implementation can
actually observe, replay, perturb, and claim.
```

This matters because the theory defines RC in terms of conserved coherence,
self-generated geometry, flux, identity basins, collapse, sparks, abundance,
and becoming. The v22 implementation is a fixed-substrate CUDA projection with
specific runtime semantics:

```text
SPARK_SEMANTICS = proxy_instability
native/core SPLIT_SEMANTICS = none
Appendix-C split execution exists as policy-gated, non-overriding machinery
shadow split semantics are non-gating
P29 native checkpoints have C_initialized_replay_only authority
post_J_postclamp and post_K_raw tensor/readback fields are observable through
readback hooks/field dumps when enabled
post_K_raw::rb_term is an injected readback-term tensor surface, not the final
semantic geometry of the theory
homeostat/domain behavior is explicit runtime regime state, not background
philosophy
```

Therefore, the audit's new language is a translation layer:

```text
theory property
  -> v22-observable proxy/surface
  -> experiment-side comparator policy
  -> bounded claim ceiling.
```

It must not treat theory vocabulary as already implemented semantics.

Split-boundary clarification:

```text
v22 can run Appendix-C split execution/feedback under explicit policy gates.
The open question is not whether split machinery exists. It is what the
executed object means: what counts as a basin, what counts as a daughter, and
whether a fixed-grid support partition corresponds to the theory's identity
basin rather than to a policy-pinned diagnostic object.
```

## 2. Cross-Paper Evidence Compression

### P16-P19: Instrumentation Before Interpretation

P16-P19 moved the simulator toward rotation, homeostasis, parameter sweeps, and
scale-free validity surfaces. The important lesson is not that these controls
solved stability. They showed that stability language is fragile unless the
measurement surface, branch identity, guard severity, and runtime envelope are
explicit.

Carry-forward correction:

```text
Do not interpret endpoint morphology without runtime/provenance/guard context.
```

### P20-P24: Phenomenology Is Conditional and Guarded

P20 made readback a causal geometry-loop ablation, but only as
basin-conditional reinforcement, not as a global monotone gain. P21-P23 then
showed that spark/split-looking behavior must be separated from formal spark,
formal basin birth, and topology-certified daughter separation. P24 reframed
organized loops as internal redistribution in a conserved field, not exchange
with an outside environment.

Carry-forward correction:

```text
Visible organization is not enough.
The claim depends on detector authority, topology policy, persistence,
comparator structure, and conserved-field redistribution.
```

### P25-P27: Local Identity Is Continuation Under Conservation

P25 gave the conceptual correction: local identity is not isolated local
accumulation. It is a globally admissible continuation sustained by closure
among support, transport, readback, and induced structure. P26 turned that into
representation adequacy: if the landscape does not expose the observables
needed to distinguish local support from closure-compatible continuation, wider
parameter search mostly creates more under-interpretable outputs. P27
summarized the project as observability rather than final RC equivalence.

Carry-forward correction:

```text
The PDE program is a fixed-substrate projection. Apparent accumulation may
project effective-space contraction or carrier selection into amplitude on a
static grid.
```

### P28-P30: Carrier Ecology Replaces Authored-Target Assumptions

P28 established reportable flux-curvature layers only after regional scoping,
geometry qualification, tensor provenance, and active-null controls. P29 found
evolved-pocket specificity but not paper-level learning closure. P30 then made
the key methodological shift: declare a regime and property, discover the
carrier the PDE forms, and test that carrier against valid local and active
comparators.

Carry-forward correction:

```text
authored proposal != observed carrier.
local support-regime behavior != authored-target specificity.
preservation, specificity, and directed flow are separate properties.
```

## 3. What We Are Probably Missing

### Missing Object 1: Support-Regime Lineage

Most current records still summarize rows as if the primary object were a
target, profile, or geometry variant. P30 shows that the real object is often a
lineage:

```text
background body
  -> target-associated peak
  -> peak/body relation
  -> local support-regime response
  -> endpoint class
```

We need to track this as a causal object, not only as row metadata.

### Missing Object 2: Activity History

The GRC activity-representation basin adds the missing representational idea:
a read-only sidecar can reconstruct how a state became current without
replacing the authoritative graph or semantic artifacts.

For RC-sim, the equivalent is:

```text
not only "what endpoint did this run reach?"
but "which carrier events, null competitions, support migrations, repairs,
depletions, and endpoint transitions produced the current interpretation?"
```

Without this, cross-paper reconstruction requires reading every experiment in
order, and many decisions remain implicit in execution order.

### Missing Object 3: Abundance/Capacity as a First-Class Property

The desired abundant RC environment is not just a high-C background or many
authored basins. P30 already showed that ratio alone is insufficient and that
absolute background, foreground delta, total mass, resolution, support size,
and envelope all matter.

Abundance should be treated as:

```text
capacity for multiple carrier lineages to coexist, interact, repair, and
differentiate without the foreground being swallowed by background mass or
reduced to local-null-equivalent support.
```

### Missing Object 4: Basin Evolution as Eventful Continuation

An evolving basin should not mean a region whose area or peak value persists.
It should mean a continuation history with inspectable events:

```text
birth / initialization:
  support becomes distinguishable from background.

occupation:
  authored proposal catches or fails to catch a carrier.

carrier formation:
  peak, body, pocket, shoulder, reservoir, or active-null object emerges.

boundary negotiation:
  local nulls and active supports test whether the object is specific.

flow organization:
  flux/readback paths show relaxation, reflux, circulation, or no directional
  scaffold.

perturbation response:
  bounded probe preserves, redirects, depletes, spills, or flips endpoint
  semantics.

lineage continuation:
  the same relation class survives across seed, variant, or regime pressure.

branching/remerge:
  support differentiates, competes, or collapses back under explicit topology
  and lineage rules.
```

That is much closer to the RC meaning of evolving basin than endpoint
persistence.

## 4. PH-3 Axis Translation for RC-Sim

Use these axes for the next lightweight decision pass.

```text
boundary:
  What is the claimed object?
  authored mask, evolved pocket, peak, body, peak/body relation, active-null
  body, local support regime, or whole lineage?

flow:
  What movement/transfer is claimed?
  outward relaxation, reflux, circulation, directed scaffold, depletion,
  migration, or no structured flow?

phase:
  Which runtime/envelope regime makes the object exist?
  fixed, adaptive-slow, adaptive-fast, E1/E4, homeostat/domain policy, cadence.

scale:
  What background, ratio, total mass, resolution, and support size are required?
  Does the object survive cross-resolution or constant-total-mass pressure?

stability:
  What does the object survive?
  seed, perturbation, local null, active null, geometry micro-edit, replay, or
  endpoint-class pressure?

activity-history:
  Can we reconstruct how the interpretation became current?
  source state, carrier discovery, null competition, repair, rejection,
  endpoint shift, and decision boundary.
```

The sixth axis is the addition imported from the GRC/LGRC activity-sidecar
branch. It is not a replacement for PH-3. It is the cross-paper replay layer
needed for this project.

## 4.1 Method Evolution as Evidence

The answer is not contained only in the result tables. It is also contained in
the changing method that made different RC properties visible.

Across P16-P30, each methodological upgrade changed the system property under
inspection:

```text
instrumentation/provenance:
  changed the object from endpoint morphology to auditable runtime lineage.

readback ablation:
  changed the object from "field persists" to "geometry-coupled feedback can
  conditionally alter identity-regime behavior."

topology/split observers:
  changed the object from split-like visual morphology to support components,
  basin regions, persistence, remerge, and detector-valid separation.

claim governance:
  changed the object from attractive dynamics to evidence-classed claims with
  explicit ceilings and retained negatives.

representation adequacy:
  changed the object from compiled shape to source/lowering/runtime/artifact
  delivery chain.

active-null methodology:
  changed the object from target-vs-empty-space advantage to target-vs-active
  ecology specificity.

native checkpoint/replay discipline:
  changed the object from replay intuition to C-initialized replay-only
  authority with explicit missing restore semantics.

carrier discovery:
  changed the object from authored target to evolved pocket, peak/body carrier,
  active-null body, and local support-regime family.

regime-scoped structure method:
  changed the object from universal parameter search to declared
  property-under-regime.

activity sidecar / causal replay:
  changes the object from paper sequence to recoverable research activity
  history: why this branch moved, why another stopped, and which unresolved
  tension remained load-bearing.
```

This means a cross-paper RC audit must ask two linked questions:

```text
1. What property did the PDE system show?
2. Which method made that property visible, and what previous object did that
   method replace or demote?
```

The methodological sequence itself is evidence. For example, P30's local-null
failure is not just a negative result about a -5% micro-edit. It shows that
when the method changed from active-null comparison to same-shape local-null
comparison, the candidate object changed from "target-specific geometry" to
"local support-regime family." That is a real RC property discovery.

Working addition:

```text
method-induced observability:
  In a self-defining system, the property we can responsibly name depends on
  the observer/intervention method. Better methods do not merely confirm or
  reject old claims; they often reveal that the old claimed object was the
  wrong object.
```

## 5. Proposed Lightweight Method

Before new broad campaigns, create a small cross-paper sidecar for each major
decision. It should be source-backed and diagnostic only.

Minimum sidecar fields:

```text
decision_id:
source_papers:
source_outputs:
proposition:
object_under_claim:
axis_under_pressure:
method_shift:
previous_object:
new_object:
property_changed_or_revealed:
evidence_for:
evidence_against:
nearest weaker interpretation:
blocked stronger interpretation:
next discriminating experiment:
claim_ceiling:
```

The first sidecar family should cover the current P28-P30 transition because
that is where the misunderstanding is now clearest:

```text
P28:
  active-null-qualified diagnostics, not experience.

P29:
  evolved-pocket specificity, not learning closure.

P30:
  regime-scoped carrier ecology, not universal reinforcement/stability.
```

## 6. Implication for Creating an Abundant RC Environment

Do not start by asking:

```text
Which landscape makes many stable basins?
```

Start by asking:

```text
Which regime/ecology lets multiple carrier lineages remain distinguishable,
locally responsive, and non-null-equivalent while still interacting through
flow and readback?
```

A candidate abundant environment should therefore be evaluated by a ladder:

```text
A0 support capacity:
  multiple active supports exist without dead empty-grid artifacts.

A1 carrier individuation:
  carriers can be separated into peak/body/pocket/reservoir objects.

A2 local specificity:
  carriers beat same-shape local nulls where target-specificity is claimed.

A3 active ecology:
  carriers beat active non-target supports where target-specificity is claimed,
  or the result is explicitly support-regime-family behavior.

A4 interaction:
  carriers exchange, relax, reflux, or redirect through declared flow paths
  without collapsing into one scalar mass story.

A5 lineage survivability:
  carrier relations persist or transform through bounded perturbation with
  explicit endpoint semantics.

A6 evolutionary branching:
  support-regime lineages split, remerge, or differentiate under topology and
  lineage observers without being overcalled as formal semantic split.
```

This turns "abundance" into a measurable ecology property rather than a visual
impression of many bright regions.

## 7. Near-Term Research Consequence

The next useful branch is not simply another P30 geometry tweak.

The next useful branch is a cross-paper proposition audit plus a small
discriminating experiment family.

Suggested first proposition:

```text
PDE-RC basin stability is regime-scoped carrier-lineage survivability, not
authored-shape persistence or mass-added reinforcement.
```

Companion method proposition:

```text
PDE-RC property discovery advances when the method changes the observable
object: from endpoint, to topology, to active ecology, to replay authority, to
carrier lineage, to activity history.
```

Suggested first discriminating experiment:

```text
Construct a small "abundance chamber" under one declared envelope:

1. choose background and total-mass regime from P30 operating-map evidence;
2. author 3-5 comparable basin/support proposals with separated but interacting
   reservoirs/shoulders;
3. run no-pulse carrier discovery first;
4. classify observed carriers before perturbing anything;
5. apply bounded probes to peak, body, peak/body union, local null, and active
   non-target body;
6. score not by one scalar but by the A0-A6 ecology ladder;
7. emit a sidecar replay of carrier events and decision boundaries.
```

This should be small, not broad. The goal is to learn what an evolving basin
means operationally before trying to optimize for many of them.

The experiment should also record the method transition explicitly:

```text
what old object would this have measured?
what new object does this method measure?
what property becomes visible only because of that method?
what claim is demoted because the method exposed a better object?
```

## 8. Current Decision

The working answer is:

```text
We misunderstand RC stability when we treat it as static retention of a shape.
The PDE evidence points toward stability as eventful, regime-scoped,
conserved-field continuation of carrier lineages.

We also misunderstand the evidence if we treat method as neutral bookkeeping.
In this program, method changes have repeatedly changed the RC property under
inspection by revealing that the previous target object was too coarse.
```

The next methodological move is:

```text
add cross-paper activity-history sidecars for key research decisions,
then design experiments around carrier-lineage ecology rather than universal
parameter search or authored-target reinforcement.
```

The strongest allowed statement right now:

```text
Across P16-P30, the PDE program increasingly supports a regime-scoped
carrier-ecology view of RC observability. This does not yet prove learning,
agency, formal spark/collapse, or self-defining RC space, but it gives a more
accurate object for the next empirical phase: evolving basin lineages under
declared ecology.
```
