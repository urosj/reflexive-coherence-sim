# Abundance Chamber Probe Sketch

Date: 2026-05-23

Status: forward-looking investigation sketch, no run dispatched

Depends on:

```text
experiments/papers/30B-CrossPaperRCPropertyAudit.md
experiments/papers/30C-P24P30TransitionSidecar.md
```

## Purpose

Move beyond retrospective replay.

The P24-P30 sidecar compresses how the research object changed. This sketch
turns that compression into new hypotheses and a small discriminating probe.

Central question:

```text
If PDE-RC stability is not static authored-shape persistence, what should we
expect an abundant RC environment to look like, and what would count as an
evolving basin inside the current fixed-substrate PDE implementation?
```

This is a design/investigation artifact only. It does not launch a simulation.

## Theory And v22 Grounding

The probe must be designed as a translation from theory into the current v22
PDE implementation.

Theory sources:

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

Implementation source:

```text
simulations/active/simulation-v22-cuda.py
```

Design rule:

```text
Do not design the abundance chamber from P30 outcomes alone.
Start from the theory object, then ask what v22 can actually expose.
```

Minimal translation table:

```text
theory conserved coherence:
  v22 C field plus metric-weighted/conserved-mass telemetry and C0/checkpoint
  limits.

theory coherence flux:
  v22 J/post_J_postclamp field dumps and path-alignment diagnostics.

theory self-generated geometry:
  v22 K/g/operator telemetry surfaces, with strict stage distinction.

theory readback/reinforcement:
  v22 readback term surfaces such as post_K_raw::rb_term, plus null policies;
  not a direct memory or learning claim.

theory spark:
  v22 proxy_instability only; not formal spark.

theory split/collapse:
  v22 has no native/core split semantics, but Appendix-C split execution and
  feedback machinery exists under policy gates. Topology/lineage observers
  remain necessary because the unresolved question is what counts as a basin
  or daughter in the fixed-substrate PDE projection.

theory abundance:
  v22-observable capacity for multiple carrier lineages, not a direct proof of
  open-ended becoming.
```

The abundance probe should therefore keep two columns in every decision:

```text
theory-intended property
v22-observable proxy
```

## Retrospective Limit

The current audit has mostly answered:

```text
What did the project already learn?
Which method shifts changed the observable object?
Which claims remain blocked?
```

That is necessary, but not enough.

The next layer must answer:

```text
What new property should we try to see that was not directly targeted before?
What would surprise or correct the current carrier-ecology interpretation?
What minimum experiment would distinguish abundance from more mass, more
targets, or more stable-looking shapes?
```

## Generative Hypotheses

### H1 - Stability Is Tension-Bearing Continuation, Not Stillness

The current evidence suggests that stable RC-PDE structure may not be a region
that stays still. It may be a relation that keeps enough identity through
redistribution, perturbation, depletion, and endpoint shifts to remain
reconstructable as one lineage.

Prediction:

```text
The most RC-like stable object may show controlled change, not maximal
endpoint similarity.
```

Risk:

```text
If we only reward same-mask or same-endpoint preservation, we may select for
dead stability or rigid traps rather than evolving basins.
```

### H2 - Reinforcement Is Eligibility Reshaping, Not Added Mass

Prior failures make sense if reinforcement is not simply adding C. A pulse may
matter only when it changes which carrier can receive, retain, or redirect
future support.

Prediction:

```text
A successful reinforcement-like probe should change future carrier eligibility
or responsiveness, not just increase local mass or lineage score.
```

Operational sign:

```text
After bounded stimulation, the carrier should become more selectively
responsive to compatible probes while not becoming equally reproducible by
local or active-null supports.
```

### H3 - Shape Is a Dynamic Equivalence Class

The authored shape is a proposal. The observed shape is a carrier relation.
The RC-relevant "shape" may be the equivalence class of field-derived objects
that preserve a continuation role.

Prediction:

```text
Different local placements can express the same support-regime property while
not being the same authored target.
```

This turns the Step 37D local-null failure into a clue:

```text
same-shape local null competitiveness may reveal a support-regime family, not
only target-specificity failure.
```

### H4 - Abundance Is Capacity for Coexisting Lineages

Abundance is not high background C, many peaks, or many authored basins.

Working definition:

```text
abundance:
  a regime/ecology condition in which multiple carrier lineages can form,
  remain distinguishable, interact, and survive bounded probes without
  collapsing into one shared body or becoming local-null-equivalent.
```

Prediction:

```text
Too little background produces dead or depleted supports.
Too much background swallows foreground specificity.
Useful abundance lies in a capacity band where carriers can borrow from shared
support while retaining separate lineages.
```

### H5 - Evolving Basin Means Eventful Lineage

An evolving basin should not be defined by final area, peak C, or persistence
alone.

Working definition:

```text
evolving basin:
  a carrier lineage with recorded events of formation, boundary negotiation,
  perturbation response, interaction, and continuation or transformation.
```

Minimum event classes:

```text
carrier_birth_or_occupation
peak_body_differentiation
local_null_competition
active_null_competition
flow_or_relaxation_path
endpoint_transition
lineage_preservation_or_transformation
depletion_or_takeover
remerge_or_branch
```

### H6 - Fixed-Substrate Projection Hides Effective-Space Behavior

In a self-defining system, "space" should partly emerge from coherence support.
The PDE simulator still evaluates on a fixed grid, so effective-space changes
may appear as amplitude/body/peak changes.

Prediction:

```text
Some apparent peak concentration may be a projection of effective support
contraction; some apparent broad body persistence may be a projection of shared
carrier space.
```

Needed proxy:

```text
track support measure, peak/body mass partition, support entropy, local
accessibility, and flow paths together rather than interpreting C amplitude
alone.
```

## What Would Broaden Understanding

The next probe should be designed to make at least one of these outcomes
possible:

```text
1. A carrier becomes more stable by changing endpoint class.
2. A local null reveals support-regime family behavior rather than failure.
3. Multiple carriers share a body but retain distinct peaks and perturbation
   histories.
4. A pulse to one carrier changes another carrier's eligibility or depletion.
5. Abundance improves interaction but weakens target-specific claims.
6. A visually weaker carrier has stronger lineage survivability than a brighter
   peak.
7. Flow remains one-path outward relaxation, falsifying directed-scaffold
   expectations in an abundance setting.
```

These would all teach more than another scalar preservation ranking.

## Probe Concept: Abundance Chamber v0

Working name:

```text
P30 Step 39A - Abundance Chamber Design Probe
```

Primary purpose:

```text
Create a small, declared environment where multiple carrier lineages can form
and be inspected before perturbation.
```

Do not start with a learning or aftereffect question.

Start with:

```text
Can the PDE substrate support several distinguishable evolving carrier
lineages in one coherent field?
```

## Candidate Regime

Conservative first regime:

```text
envelope:
  E4_p21e_adaptive_homeostat_i50_counterexample

regime label:
  adaptive_slow_design

background:
  0.45

foreground/background ratio:
  0.10

resolution:
  start with the current P30 default for comparability;
  defer cross-resolution pressure until the chamber object is defined.
```

Reason:

```text
This is not claimed as optimal. It is the best currently grounded regime for
peak/body carrier preservation and background-body split behavior.
```

Immediate caveat:

```text
Using the P30 regime may bias the probe toward peak/body preservation rather
than broader abundance. That is acceptable for v0 because the first goal is to
define observability, not optimize abundance.
```

## Candidate Environment

Author a chamber with:

```text
1. one broad coherent background/body support;
2. three to five comparable carrier proposal sites;
3. small asymmetries so the sites are not exact clones;
4. weak shoulders or reservoirs between selected sites;
5. at least one same-shape local-null placement;
6. at least one active-null body expected to form outside the intended sites;
7. enough spacing to allow interaction without immediate overlap.
```

Design principle:

```text
Do not author isolated islands.
Author a coherent ecology where carrier formation, sharing, and competition
can be observed.
```

## Required No-Pulse First Pass

Before any perturbation:

```text
run no-pulse evolution;
derive observed carrier objects;
classify each carrier as peak, body, peak/body relation, pocket, shoulder,
reservoir, active-null body, local-null support, or dead support;
emit carrier lineage sidecar events.
```

No perturbation row should be interpreted until this discovery pass exists.

Reason:

```text
P29/P30 repeatedly showed that the object being perturbed is often not the
object the PDE forms.
```

## Perturbation Families

After carrier discovery, use a small ladder:

```text
carrier_peak_load:
  perturb the sharp peak of one observed carrier.

carrier_body_load:
  perturb the body without the peak.

carrier_peak_body_union_load:
  perturb the detected relation.

neighbor_carrier_load:
  perturb a nearby carrier and evaluate the original carrier response.

same_shape_local_null_load:
  perturb a same-shape local placement.

active_null_body_load:
  perturb active non-target support.

density_preserving_carrier_load:
  replay the no-pulse carrier density profile as a carrier-compatible stimulus.
```

The neighbor-carrier row is important because abundance is not only local
survivability. It asks whether one lineage can affect another without collapse
or global takeover.

## A0-A6 Ecology Ladder

Score by ladder, not by one scalar.

```text
A0 support capacity:
  multiple active supports exist without dead-grid artifacts.

A1 carrier discovery:
  no-pulse rows identify field-derived carriers before perturbation.

A2 individuation:
  carriers differ by support, peak/body partition, endpoint class, or lineage.

A3 specificity:
  target-specific claims beat local and active comparators, or are downgraded
  to support-regime-family behavior.

A4 interaction:
  one carrier's perturbation measurably changes another carrier's flow,
  depletion, support, endpoint, or responsiveness.

A5 survivability:
  carrier lineage survives bounded probes with explicit preservation or
  transformation semantics.

A6 evolution:
  carrier lineages branch, remerge, or differentiate under topology/lineage
  observers without being overcalled as formal split.
```

Each rung can be:

```text
pass
mixed
fail
unavailable
not_tested
```

## Event Sidecar Requirements

Each run family should emit or be summarized into a sidecar with events:

```text
E01 chamber_initialized
E02 no_pulse_carrier_discovery
E03 carrier_object_classified
E04 perturbation_applied
E05 local_null_competition
E06 active_null_competition
E07 cross_carrier_effect
E08 endpoint_transition
E09 flow_path_classified
E10 claim_demoted_or_promoted_with_boundary
```

This is where the GRC/LGRC activity-representation lesson becomes useful. The
sidecar is not authority. It is a replay surface that prevents the experiment
from collapsing into endpoint tables.

## Decision Outcomes

### Outcome O1 - Dead Abundance

```text
Many authored sites exist, but carriers do not form or remain distinguishable.
```

Interpretation:

```text
More authored structure did not create abundance.
Representation or regime is wrong.
```

### Outcome O2 - Shared-Body Takeover

```text
Peaks form, but one broad body dominates and local/null perturbations reproduce
the same effects.
```

Interpretation:

```text
This is support-regime family behavior, not distinguishable evolving basins.
Useful for ecology, not target-specific stability.
```

### Outcome O3 - Isolated Rigid Islands

```text
Carriers remain separate but do not interact.
```

Interpretation:

```text
This may be persistence, not abundance. Interaction/flow property is absent.
```

### Outcome O4 - Carrier-Lineage Abundance Candidate

```text
Multiple carriers form, remain distinguishable, interact under bounded probes,
and retain reconstructable lineages without local/active null collapse.
```

Interpretation:

```text
This is the first real abundance-environment candidate, still P30 diagnostic
only.
```

### Outcome O5 - Evolution Without Specificity

```text
Lineages transform and interact, but local or active nulls are competitive.
```

Interpretation:

```text
This may reveal support-regime evolution rather than authored-target evolution.
Do not discard it; classify it honestly.
```

## What This Would Add Beyond Retrospective

The probe asks a new question:

```text
Can we intentionally create conditions where multiple carrier histories coexist
and interact, rather than searching for one target that survives?
```

It broadens the understanding because it can show:

```text
whether abundance conflicts with specificity;
whether evolving basins require shared bodies;
whether stable lineages must transform endpoint class;
whether local-null competitiveness is a failure or a family signal;
whether one-path relaxation remains dominant even in multi-carrier ecologies;
whether reinforcement-like behavior is eligibility reshaping rather than
mass addition.
```

## Current Recommendation

Do not run Step 38A completion just to close the old flow probe if the research
question has moved.

Next local action:

```text
turn this sketch into a Step 39A design contract:
  source geometry proposal;
  no-pulse carrier-discovery analyzer requirements;
  A0-A6 ecology report schema;
  event sidecar schema;
  blocked claim language.
```

Only after that should a simulation runner be written.
