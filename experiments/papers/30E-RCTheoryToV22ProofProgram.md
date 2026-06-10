# P30 Extension: RC Theory to v22 Proof Program

Date: 2026-05-23

Status: P30 extension branch, lightweight proof-design artifact, no run
dispatched, non-promoting

Depends on:

```text
experiments/papers/30B-CrossPaperRCPropertyAudit.md
experiments/papers/30C-P24P30TransitionSidecar.md
experiments/papers/30D-AbundanceChamberProbeSketch.md
```

## Purpose

This artifact is part of P30. It extends the P30 coherence-ecology and
landscape-survivability frame from carrier preservation into a bounded proof
program for identity-lineage, abundance-capacity, persistence, and
commitment-proxy claims in v22.

It asks a stronger question than the retrospective audit:

```text
How could the current v22 PDE simulator operationally prove bounded versions
of the 2025-11 RC claims about identity, abundance, persistence, and collapse,
and of the 2026-01 phenomenological interpretation?
```

It does not claim the proof has been run.

It also does not require full protocol import. It uses the protocol idea only
as a lightweight multi-axis inspection surface: theory object, implementation
surface, evidence history, controls, and claim boundary.

## Core Answer

The missing object is not a better scalar score. It is a staged operational
object:

```text
identity lineage:
  a regime-scoped carrier continuation class that can be discovered from the
  field, survive bounded perturbation, retain role-specific flux/geometry/
  readback relations, and beat valid same-regime comparators.

abundance:
  the capacity of one conserved field to host multiple such lineages with
  surplus integration bandwidth, selective permeability, interaction, and
  non-collapse under bounded probes.

collapse:
  an ambiguity-to-selection transition where several live continuation paths
  are measurable before a window, one continuation becomes enacted afterward,
  and alternatives lose co-realizability under conserved-field accounting.
```

This reframes the next experiment:

```text
Do not prove "many stable basins" by counting peaks.
Prove identity first as carrier-lineage continuation.
Then prove abundance as multi-lineage capacity.
Only then test collapse as commitment among live continuations.
```

## Theory Claims That Must Be Translated

From `papers/2025-11-RC-IdentityChoiceAbundance.md`:

```text
identity:
  stable attractor basin, attractivity, invariance, reflexive closure,
  coherence compatibility; identity is return/re-entry/reinforcement across
  reflexive cycles.

collapse:
  transition from multiple compatible attractors to one selected attractor,
  with flux reorientation and geometry update.

abundance:
  non-uniform conserved coherence tends toward differentiated attractor
  multiplicity rather than global flattening.
```

Relevant anchors:

```text
papers/2025-11-RC-IdentityChoiceAbundance.md:76
papers/2025-11-RC-IdentityChoiceAbundance.md:115
papers/2025-11-RC-IdentityChoiceAbundance.md:209
papers/2025-11-RC-IdentityChoiceAbundance.md:253
```

From `papers/2025-11-ReflexiveCoherence.md`:

```text
coherence:
  C is conserved; J_C is coherence flux; K is induced geometry.

basins:
  basin is not just a visible support component. It requires local extremum,
  attraction by coherence flux, geometric stability through K, and maximal
  connectedness.

topology update:
  split/merge/extinction events are jumps in C that preserve global coherence
  while changing support or basin count.
```

Relevant anchors:

```text
papers/2025-11-ReflexiveCoherence.md:34
papers/2025-11-ReflexiveCoherence.md:66
papers/2025-11-ReflexiveCoherence.md:346
papers/2025-11-ReflexiveCoherence.md:374
```

From `papers/2026-01-LanguageOfBecoming.md`:

```text
phenomenological stability:
  deep coherence is flux within bounds, not stasis.

collapse clarity:
  collapse is resolution from multi-basin ambiguity into selected occupation.

abundance joy:
  surplus coherence capacity, not merely favorable external conditions.
```

Relevant anchors:

```text
papers/2026-01-LanguageOfBecoming.md:253
papers/2026-01-LanguageOfBecoming.md:327
papers/2026-01-LanguageOfBecoming.md:351
```

From `papers/2026-01-LoB-Reinforcement.md`:

```text
reinforcement:
  bounded perturbation enters, resolves, and deepens basin structure.
  It is not repair, not generic mass addition, and not forced completion.

abundance regime:
  adequate boundary conditions permit surplus, bounded exploration, temporal
  spaciousness, and cooperation/resonance.
```

Relevant anchors:

```text
papers/2026-01-LoB-Reinforcement.md:21
papers/2026-01-LoB-Reinforcement.md:323
papers/2026-01-LoB-Reinforcement.md:363
papers/2026-01-LoB-Reinforcement.md:403
papers/2026-01-LoB-Reinforcement.md:569
```

## v22 Observable Surface

The proof must use what `simulations/active/simulation-v22-cuda.py` actually
does.

Directly usable surfaces:

```text
C field:
  snapshots and hook field dumps; conserved-mass telemetry.

J / flux:
  post_J_postclamp hook fields Jx/Jy/J_mag.

K / geometry:
  post_K_raw, post_K_regularized, post_g_postblend stages.

readback term:
  post_K_raw::rb_term fields and rb/update norms.

identity proxies:
  continuous identity substrate and closure-mode identity tensors.

homeostat/domain:
  explicit regime state and guard telemetry.

normal-form / Appendix-C:
  diagnostic witness, event/action/instrumentation, policy-gated split
  execution, and split-feedback coupling.

replay:
  native C checkpoint export/reload only as C_initialized_replay_only.
```

Important implementation anchors:

```text
simulation-v22-cuda.py:119
simulation-v22-cuda.py:603
simulation-v22-cuda.py:6799
simulation-v22-cuda.py:7044
simulation-v22-cuda.py:3983
simulation-v22-cuda.py:4209
simulation-v22-cuda.py:4264
simulation-v22-cuda.py:7612
simulation-v22-cuda.py:8219
```

Native implementation boundaries:

```text
spark:
  v22 declares SPARK_SEMANTICS = proxy_instability.

split:
  native/core SPLIT_SEMANTICS = none.
  Appendix-C split execution/feedback exists, but it is policy-gated and does
  not by itself settle basin/daughter ontology.

checkpoint/replay:
  C-initialized replay can be validated; full native runtime restore, operator
  restore, homeostat/domain restore, random-state restore, and exact replay are
  unsupported.

geometry:
  post_K_raw::rb_term is a specific injected readback tensor surface, not the
  full semantic geometry of theory.

fixed substrate:
  v22 is a fixed-grid projection. Concentration alone cannot prove closure,
  spark, commitment, or effective-space contraction.
```

## Operational Theorem Boundary

The strongest result available from v22 is a bounded operational theorem inside
a declared substrate, not a direct proof of the full theory ontology.

```text
Can prove, if gates pass:
  a fixed-substrate PDE regime supports discovered carrier lineages with
  persistence, specificity, interaction, and bounded commitment-like
  transitions.

Cannot prove directly:
  full semantic identity, subjective phenomenology, agency, formal free choice,
  exact Morse-basin ontology, or PyGRC equivalence.
```

Hard implementation facts that shape every claim:

```text
C conservation:
  v22 conserves C through numerical projection and telemetry. That is valid
  for bounded simulation accounting, but it is not independent physical proof
  of RC conservation.

identity tensors:
  identity tensors, masses, births, prunes, and collapse scores are real
  observables, but not automatically theory-level identities.

Appendix-C ids:
  split/daughter bookkeeping can label executed support operations. It does
  not by itself establish persistent identity-basin lineage.

basin classifier:
  no native formal basin classifier exists. Basin claims must be reconstructed
  from extrema/support discovery, flux, K/g/readback, persistence, and nulls.

homeostat:
  domain/H1 behavior exists as a regime surface. H2 dynamic restore is not a
  validated runtime restore surface.

replay:
  C-initialized replay supports replay-response evidence only. It does not
  establish deterministic exact replay or same-runtime-object persistence.

sign convention:
  every basin statement must declare whether it is reading high-C carrier
  peaks, potential minima, or another derived surface.
```

## What We Misunderstood

### 1. Basin Is Not A Region

The project often searched for a visible basin-like shape. The theory requires
attraction, invariance, reflexive closure, and compatibility. v22 can only
approach that by combining:

```text
field-derived object discovery
flux attraction/readout
geometry/readback alignment
perturbation return
null specificity
lineage reconstruction
```

Therefore a v22 basin candidate should be called an identity lineage only after
passing a ladder. Before that it is a carrier, pocket, support, body, or
candidate continuation.

### 2. Stability Is Not Stillness

The 2026-01 framing says stable identity can continue while flux redistributes.
P30 shows the same lesson empirically: preservation, specificity, and directed
flow are separate. A stable RC-like object may change endpoint class while
preserving a role relation.

So the proof should not reward maximal same-mask overlap. It should reward:

```text
same continuation role
bounded endpoint semantics
reconstructable activity history
specificity against active/local supports
future returnability
```

### 3. Reinforcement Is Not Mass Addition

The reinforcement target is not `more C at the authored mask`.

In v22 terms, reinforcement-like evidence must show that bounded compatible
perturbation changes future eligibility or returnability of the same carrier
lineage, without being reproducible by:

```text
same-shape local null
active-null body
mass-matched random or uniform load
readback-shuffle/delay controls
```

### 4. Abundance Is Not Many Bright Spots

Many peaks can be dead islands, shared-body takeover, or local-null-equivalent
support. Abundance requires capacity:

```text
multiple discovered carriers
distinguishable peak/body/support histories
selective permeability to bounded probes
surplus margin after perturbation
interaction without global takeover
survivable differentiation
```

### 5. Collapse Is Not Any Transition

Collapse language requires a pre-collapse ambiguity regime. If the experiment
does not first show several live continuation candidates, then a later endpoint
change is only a transition, depletion, drift, or support takeover.

## Existing Evidence Status

The retrospective record is strong enough to motivate the proof program, but
not strong enough to promote the theory claims.

```text
identity / stability:
  P24-P25 established selective conserved-field continuation as the right
  object. P30 Step 35/37 showed scoped peak/body preservation candidates.
  These are identity-lineage precursors, not full identities.

abundance:
  P30 operating maps showed carrier pockets, transitions, suppression, and
  concentration. They did not yet show multi-lineage abundance capacity.

collapse:
  P25 built the audit gates for ambiguity, selection, non-globality, retained
  negatives, and authority discipline. No existing artifact proves collapse.

persistence / aftereffect:
  P29 supports evolved-pocket and scaffold-internal susceptibility under
  C_initialized_replay_only. It does not support cognitive learning or exact
  runtime memory.

carrier / basin:
  P30 is the strongest carrier-ecology evidence. Step 37D shows why local
  nulls have veto power: preservation can pass while target specificity fails.

directed flow:
  Step 38A is incomplete and partially suggests one-path outward relaxation,
  not a full directed-flow scaffold.
```

## Proposed Experiment Family

Working name:

```text
P30 Step 39B/40 - Identity, Abundance, and Commitment Chamber
```

This should be a staged experiment family, not a one-shot campaign.

### Stage 0 - Chamber Declaration

Declare a chamber that can produce both scarcity and abundance regimes:

```text
base regime:
  E4 adaptive_slow_design, bg=0.45, ratio=0.10, pulse_fraction=0.01
  as the first comparable P30 operating point.

initial runtime:
  nx=512, ny=512, headless_steps=600, seeds=2701/2702/2703.
  closure-mode soft, nonlocal-mode on, domain-mode adaptive,
  domain-adapt-strength 0.30, domain-adapt-interval 50,
  homeostat-mode domain.

hook surface:
  RC_READBACK_HOOKS=1.
  RC_READBACK_FIELD_DUMP=1.
  RC_READBACK_OPERATOR_TENSOR_DUMP=1.

support geometry:
  one shared body/background support.
  three to five comparable carrier proposal sites.
  weak shoulders/reservoirs between selected sites.
  asymmetries small enough to avoid exact clone ambiguity.
  reserved same-shape local null placements.
  reserved active-null body placements.

regime controls:
  low-background scarcity condition.
  high-background shared-body takeover condition.
  fixed/adaptive envelope separation.
```

Do not dispatch perturbation rows until the no-pulse discovery pass exists.

No-pulse discovery pass threshold:

```text
N0-G1 at least three field-derived active carriers appear in at least two of
      three seeds.
N0-G2 no single carrier/body absorbs more than 70 percent of structured
      carrier mass.
N0-G3 at least two carriers have stable peak/body lineage:
      peak_lineage >= 0.55 and body_lineage >= 0.60.
N0-G4 same-run active null bodies are genuinely active, not empty zones.
```

### Stage 1 - Identity Lineage Discovery

Purpose:

```text
Discover what carriers v22 forms before deciding what a basin is.
```

Run no-pulse rows and emit a carrier-lineage sidecar:

```text
carrier_id
carrier_type: peak | body | peak_body_relation | pocket | shoulder | reservoir | local_null | active_null_body
birth_or_occupation_step
peak centroid and trajectory
body support and trajectory
support entropy / area / mass
peak/body mass partition
flux attraction path summaries
readback tensor summaries at post_K_raw::rb_term
K/g stage summaries with stage labels
endpoint class
lineage continuity score
activity-history events
```

Bounded identity gate:

```text
I-G1 field-derived object exists before pulse.
I-G2 carrier has a reconstructable lineage across the no-pulse window.
I-G3 flux paths show attraction, return, reflux, or declared relaxation toward
     the carrier role.
I-G4 K/readback surfaces are non-null and stage-provenanced.
I-G5 same-run active supports are identified.
I-G6 same-shape local comparators are identified.
I-G7 fixed-substrate caution is attached to concentration-dependent inference.
```

Pass result:

```text
identity_lineage_candidate
```

Fail result:

```text
carrier_only or support_regime_family
```

Initial quantitative gate:

```text
I-Q1 lineage score target minus max local-null score >= 0.05 when making a
     target-specific claim.
I-Q2 lineage score target minus max active-null score >= 0.05 when making a
     target-specific claim.
I-Q3 >= 0.15 margin is treated as strong; 0.05..0.15 is usable but fragile.
I-Q4 if local null matches or beats target, demote to support-regime family.
```

### Stage 2 - Persistence and Reinforcement Probe

Purpose:

```text
Test whether the carrier lineage survives bounded perturbation and whether a
compatible probe changes future returnability rather than merely adding mass.
```

Perturbation ladder:

```text
carrier_peak_load
carrier_body_load
carrier_peak_body_union_load
density_preserving_carrier_load
same_shape_local_null_load
active_null_body_load
mass_matched_uniform_load
readback_shuffle_or_delay_control
```

Persistence gate:

```text
P-G1 carrier relation remains reconstructable after pulse.
P-G2 endpoint semantics are declared, not hidden in a scalar.
P-G3 perturbation does not merely create global background takeover.
P-G4 local/null and active/null comparators do not match or beat the claimed
     lineage property when target-specificity is claimed.
P-G5 total mass and compensatory redistribution are recorded.
P-G6 guard/homeostat/domain severities are not the primary explanation.
```

Reinforcement-like gate:

```text
R-G1 a bounded compatible probe is allowed to enter the carrier body/peak
     relation rather than only hitting the boundary.
R-G2 a later compatible probe has higher carrier-specific returnability,
     response selectivity, or integration bandwidth.
R-G3 the effect is absent or significantly weaker in same-shape local nulls
     and active-null bodies.
R-G4 readback shuffle/delay weakens the effect if the claim depends on
     readback-mediated geometry.
R-G5 the claim is phrased as geometric aftereffect or eligibility reshaping,
     not cognitive learning.
```

### Stage 3 - Abundance Capacity

Purpose:

```text
Test whether the chamber supports multiple lineages, not just one survivor.
```

Abundance gate:

```text
A-G1 at least three field-derived carriers are discovered before pulse.
A-G2 at least two carriers pass identity-lineage candidate gates.
A-G3 carriers remain distinguishable by peak/body/support history or endpoint
     class after bounded probes.
A-G4 perturbing one carrier measurably affects another carrier's support,
     depletion, eligibility, or flow without forcing global takeover.
A-G5 active/local nulls do not reproduce the same multi-carrier relation when
     target-specific abundance is claimed.
A-G6 support capacity remains above a declared post-probe margin.
A-G7 scarcity-control and shared-body-takeover controls fail differently.
A-G8 the event sidecar reconstructs interaction history, not just final scores.
```

Initial quantitative abundance gate:

```text
A-Q1 at least three carriers discovered in the no-pulse chamber.
A-Q2 at least two carriers pass identity-lineage candidate gates.
A-Q3 neighbor-carrier perturbation changes another carrier's flow, depletion,
     support, or response by >= 0.05 versus no-pulse.
A-Q4 at least one interaction path has flow_alignment_ratio >= 0.70.
A-Q5 post_K_raw::rb_term binding delta is positive for the claimed interaction.
A-Q6 active/local nulls do not reproduce the whole multi-carrier pattern.
```

Operational abundance metric should be a vector:

```text
lineage_count
lineage_individuation
support_capacity_margin
cross_carrier_effect_strength
specificity_margin
post_probe_survivability
interaction_without_takeover
readback/flux participation
```

Do not reduce abundance to one scalar.

### Stage 4 - Collapse / Commitment

Purpose:

```text
Only after identity and abundance are measurable, test whether v22 can show a
bounded commitment event.
```

Two lanes should be kept separate.

#### Lane C1 - Passive PDE Commitment

No Appendix-C execution. Use normal v22 PDE evolution with controlled chamber
asymmetry.

Commitment gate:

```text
C-G1 ambiguity evidence:
  at least two live continuation candidates exist before the selection window.

C-G2 selection evidence:
  after the window, one continuation becomes enacted and persistent while
  alternatives lose co-realizability in the same context.

C-G3 non-globality evidence:
  retained negative/chamber controls prevent universal unlock interpretation.

C-G4 conserved-field accounting:
  selected path persistence is accompanied by compensatory support withdrawal,
  depletion, or reallocation elsewhere.

C-G5 stability/control evidence:
  result is replayable under C_initialized_replay_only authority and survives
  comparator pressure inside declared limits.

C-G6 representation caution:
  concentration is not used alone as closure/commitment proof.

C-G7 local observer limitation:
  local subregion readouts before the window are insufficient to classify the
  eventual selected continuation without full-field evolution.
```

Initial quantitative commitment gate:

```text
C-Q1 ambiguity window has at least two live carriers active for >= 100 steps.
C-Q2 during ambiguity, no single candidate has share > 0.60.
C-Q3 after the selection window, one continuation has share > 0.70 for
     >= 100 steps.
C-Q4 alternatives fall below 0.20 share or are explicitly classified as
     subordinate continuations.
C-Q5 retained negatives prevent global-unlock or trivial-mask explanations.
```

Allowed verdict:

```text
bounded_commitment_candidate_in_v22
```

Blocked verdict:

```text
formal collapse, agency, human choice, semantic decision
```

#### Lane C2 - Appendix-C Executed Commitment Proxy

Use Appendix-C split execution only if the policy gates pass:

```text
normal-form witness sampled
event positive
action seedable
instrumentation acceptance eligible
packet id allowed
prepare hash matched for execute_split
split feedback active with documented coefficient-map coupling
```

This lane can show:

```text
v22 can execute a policy-gated, non-overriding split/feedback intervention and
measure its downstream effect on lineage/commitment proxies.
```

It cannot by itself show:

```text
the executed support partition is a theory-level identity-basin daughter.
```

The practical value of C2 is to test whether policy-gated split feedback can
act as a controlled commitment intervention after C1 has established natural
ambiguity and lineage observability.

## Proof Ladders

### Bounded Identity Proof

```text
Proven in v22 if:
  a field-derived carrier lineage passes I-G1..I-G7 and P-G1..P-G6 across a
  declared regime, with active/local null specificity where target-specificity
  is claimed.

Not proven if:
  only authored mask persistence, peak brightness, visual basin shape, or mass
  accumulation is shown.
```

### Bounded Reinforcement / Persistence Proof

```text
Proven in v22 if:
  compatible bounded probes increase future carrier-specific returnability or
  eligibility, and controls show the effect is not generic mass, local support,
  or readback-null artifact.

Not proven if:
  one pulse increases C locally or changes endpoint class without future
  selectivity.
```

### Bounded Abundance Proof

```text
Proven in v22 if:
  several carrier lineages coexist, remain individuated, interact, survive
  bounded probes, and do not collapse into local-null-equivalent shared-body
  behavior.

Not proven if:
  many peaks appear but no lineage/history/specificity/interactions are shown.
```

### Bounded Collapse / Commitment Proof

```text
Proven in v22 if:
  a pre-window ambiguity set of live continuations is measured, a post-window
  selected continuation persists, alternatives lose co-realizability, and the
  transition is bounded by conserved-field accounting, retained negatives,
  replay authority, and fixed-substrate caution.

Not proven if:
  a run merely changes endpoint, depletes a region, or executes Appendix-C
  split feedback without proving pre-existing live alternatives.
```

## Required Controls

## Hard Veto Rules

These rules override attractive scalar results.

```text
local-null veto:
  if a same-shape local null matches or beats the target, target-specific
  identity, reinforcement, abundance, or commitment claims are blocked.

active-null floor:
  active nulls are mandatory comparators, but beating only empty or inactive
  zones is not evidence.

readback nulls:
  readback-mediated geometry claims require shuffle and/or delay controls. If
  the effect survives unchanged, do not claim spatial/timing-specific readback
  causality.

endpoint semantics:
  every row needs an endpoint label such as same-mask, target-body persistent,
  background-body preserved, target-body-to-background relaxation, migrated,
  depleted, takeover, or branch/remerge.

margin discipline:
  default promotion margin is target minus max comparator >= 0.05. Margins
  >= 0.15 are strong. Negative or near-zero margins are non-promoting.

fixed-substrate caution:
  concentration, peak sharpening, or body growth alone cannot prove closure,
  identity, commitment, or effective-space contraction.

replay authority:
  C_initialized_replay_only must remain explicit. Do not write exact replay,
  native restore, identity restore, or operator restore unless implemented.

Appendix-C separation:
  policy-gated split execution is a controlled intervention lane, not proof
  that the split object is a theory-level daughter basin.
```

Minimum control matrix:

```text
no_pulse_baseline:
  discover carriers and spontaneous lineage dynamics.

same_shape_local_null:
  tests whether target behavior is just support-regime family behavior.

active_null_body:
  tests against same-run flux/readback-active non-target ecology.

mass_matched_uniform:
  tests generic mass-addition interpretations.

density_preserving_carrier:
  tests whether carrier-compatible profile matters.

readback_shuffle:
  tests whether readback geometry is spatially specific.

readback_delay:
  tests whether timing/readback causality matters.

scarcity_regime:
  lower support/background capacity; should show completion/depletion.

shared_body_takeover_regime:
  higher/swallowing background; should reduce individuation.

fixed_vs_adaptive_envelope:
  prevents envelope mixing.

C_initialized_replay_only:
  preserves P29 replay authority and avoids exact-replay claims.
```

## Event Sidecar Schema

Every run family should emit or be summarized into an activity-history sidecar:

```text
run_id
regime_id
source_geometry_id
v22_script_hash
init_field_hash
checkpoint_authority
carrier_events:
  - event_id
  - step_window
  - event_type
  - carrier_id
  - evidence_surface
  - comparator_status
  - claim_effect
claim_state:
  identity_lineage: pass | mixed | fail | not_tested
  persistence: pass | mixed | fail | not_tested
  reinforcement_like_aftereffect: pass | mixed | fail | not_tested
  abundance_capacity: pass | mixed | fail | not_tested
  commitment_candidate: pass | mixed | fail | not_tested
  formal_claims_blocked: [...]
```

Event types:

```text
chamber_initialized
no_pulse_carrier_discovery
carrier_object_classified
identity_lineage_candidate_declared
bounded_probe_applied
local_null_competition
active_null_competition
readback_null_competition
cross_carrier_effect
endpoint_transition
support_withdrawal_or_reallocation
ambiguity_set_declared
selection_window_entered
selected_continuation_persisted
alternative_lost_corealizability
claim_demoted_or_promoted
```

## LoB Structural Audit

The 2026-01 phenomenological papers can be used as structural interpretation
only. The following translations are allowed if the underlying gates pass:

```text
identity uncertainty:
  distributed multi-carrier flux without durable dominance.

identity commitment:
  bounded transition from live alternatives to one stable continuation.

abundance joy:
  surplus capacity proxy: multiple carriers, margin, selective permeability,
  and interaction without takeover.

completion / compression:
  fast closure, depletion, swallowing background, or local-null-equivalent
  takeover.

skill / reinforcement:
  repeated compatible probes improve returnability or eligibility of the same
  carrier lineage under null pressure.

anxiety / fragmentation / leakage:
  only as geometric proxies: unstable distribution, failed closure, carrier
  loss, support churn, or uncontrolled flux leakage.
```

Blocked language remains:

```text
felt experience, subjective joy, anxiety as lived state, agency, human choice,
semantic decision, consciousness.
```

## Expected Outcomes And Interpretations

### O1 - Carrier Only

```text
Field-derived carrier appears, but lineage/return/null gates fail.
```

Interpretation:

```text
visible carrier, not identity proof.
```

### O2 - Identity Lineage Candidate

```text
One carrier survives bounded probes and beats controls.
```

Interpretation:

```text
bounded v22 identity-lineage candidate, not full theory identity.
```

### O3 - Support-Regime Family

```text
Target and same-shape local null express the same property.
```

Interpretation:

```text
not target-specific, but still theory-relevant as regime/ecology behavior.
```

### O4 - Abundance Candidate

```text
Multiple carrier lineages coexist, interact, and survive without takeover.
```

Interpretation:

```text
first bounded v22 abundance-environment candidate.
```

### O5 - Completion/Scarcity Regime

```text
Perturbations force early closure, depletion, or one-body takeover.
```

Interpretation:

```text
useful negative proving regime dependence; not abundance.
```

### O6 - Commitment Candidate

```text
Pre-window ambiguity, post-window selection, and support withdrawal pass gates.
```

Interpretation:

```text
bounded commitment candidate in v22.
Still not agency, human deliberation, or semantic collapse.
```

## Why This Would Be A Real Advance

This proof program would test the theory at the correct level for v22:

```text
identity:
  not mask, but carrier-lineage continuation.

persistence:
  not stasis, but flux-within-bounds and returnability.

reinforcement:
  not added C, but future eligibility/return reshaping.

abundance:
  not many peaks, but multi-lineage capacity with surplus margin.

collapse:
  not endpoint change, but ambiguity-to-selection under conservation.
```

It also directly uses the major P24-P30 lessons:

```text
P24:
  conserved-field loop behavior is layered and selective.

P25:
  identity is conserved continuation; collapse is commitment with strict gates.

P26:
  representation adequacy and field loading are delivery conditions.

P27:
  the experiment must be an auditable observability trace.

P28:
  active-null controls and stage-specific tensor provenance are mandatory.

P29:
  replay authority is C_initialized_replay_only and evolved pockets matter.

P30:
  regime-scoped structure, carrier ecology, local-null specificity, and
  endpoint semantics determine what can be claimed.
```

## Immediate Next Design Contract

Do not run this as a broad sweep.

The next implementable artifact should be a Step 39B/40 design contract with:

```text
1. chamber source geometry proposal;
2. declared regimes and scarcity/abundance controls;
3. no-pulse carrier discovery analyzer;
4. identity-lineage sidecar schema;
5. perturbation ladder;
6. abundance vector metrics;
7. commitment-gate matrix;
8. blocked claim language;
9. exact output paths and manifest schema.
```

Only after that should a runner be written.
