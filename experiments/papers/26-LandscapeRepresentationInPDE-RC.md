# Paper 26 - Landscape Representation in PDE-RC

Date: 2026-04-22

Companion context:
- `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`
- `experiments/papers/26B-RichBasinRegionDescriptorsInPDE-RC.md`
- `experiments/papers/15-CoherenceLandscape-GapAndPlan.md`
- `configs/landscapes/README.md`
- `experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `experiments/papers/25-ConservedIdentity-Collapse-SparkFormation.md`
- `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`
- `experiments/papers/25D-ConservedIdentity-AuthorityOrderAndClaimPrecedence.md`
- `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`
- `experiments/papers/25G-ConservedIdentity-FixedSubstrateProjectionBoundary.md`
- `experiments/papers/25H-ConservedIdentity-WorkedExampleSet.md`
- `experiments/papers/25I-ConservedIdentity-24InterpretedThrough25.md`
- `experiments/papers/25J-ConservedIdentity-CollapseAsCommitment-FormalizationNote.md`
- `experiments/papers/25K-ConservedIdentity-SparkHierarchyReferenceCard.md`
- `experiments/papers/25L-ConservedIdentity-MorseToHessian-ComparisonNote.md`
- `experiments/papers/25M-ConservedIdentity-ClosureFunctional-PreSpec.md`
- `experiments/papers/25N-ConservedIdentity-TheoryDeepeningBridge.md`
- `experiments/papers/25O-ConservedIdentity-CounterexamplePreservationLock.md`
- `experiments/papers/25P-ConservedIdentity-UsageGuide.md`

External companion context (outside this repo):
- `PyGRC implementation/GRCV3-Retrospective.md`
- `PyGRC implementation/GRCV3-Landscape-ProjectorProposal.md`
- `PyGRC implementation/PDELandscapeToSeedTranslation.md`
- `PyGRC implementation/GRCL-V3-ArtifactIndex.md`
- `PyGRC implementation/GRCL-V3-Vocabulary.md`
- `PyGRC implementation/GRCL-V3-ImplementationPlan.md`
- `PyGRC implementation/GRCL-V3-LoweringArchitectureDecision.md`
- `PyGRC implementation/GRCL-V3-Handoff.md`
- `PyGRC implementation/GRCL-9V3-Vocabulary.md`
- `PyGRC implementation/GRCL-9V3-ImplementationPlan.md`
- `PyGRC implementation/GRCL-9V3-ImplementationChecklist.md`
- `PyGRC implementation/GRCL-9V3-Handoff.md`
- `PyGRC implementation/GRCL-V3-FamilyNativeLoweringRefactorPlan.md`
- `PyGRC implementation/PDE-ParameterFamilyBridge.md`
- `PyGRC implementation/PressureBoundary-GRCV3-FrontierAudit.md`
- `PyGRC implementation/LandscapeSeedSchema.md`
- `PyGRC implementation/Phase-T-GRCV3-TelemetryContract.md`
- `PyGRC implementation/Phase-T-GRCV3-CheckpointContract.md`
- `PyGRC docs/reference/LandscapeLanguage-ReferenceGuide.md`
- `PyGRC docs/reference/LandscapeCompiler-ReferenceGuide.md`
- `PyGRC docs/reference/Telemetry-ReferenceGuide.md`
- `PyGRC docs/reference/Catalogs-And-Evidence-ReferenceGuide.md`
- `PyGRC configs/landscapes/seed/README.md`

Possible subtitle:

**Representation Adequacy Before Collapse and Split**

Alternative subtitle:

**From Fixed-Grid Concentration to Geometry-Bearing Landscapes**

## Working Role of the Paper

Paper 26 is the next post-25 conceptual paper.

Its role is not to replace the PDE program.
Its role is not to reopen a broad sweep program.
Its role is not to claim that the current landscape compiler was a mistake.

Its role is to make one point explicit:

> the next bottleneck in PDE-RC is not whether more parameter regimes can be searched, but whether the landscape representation exposes the observables required to distinguish local support, effective-space concentration, precursor softening, closure-compatible continuation, ambiguity-to-selection, and split-capable differentiation.

Operational maxim:

> rich representation is not a feature; it is a delivery condition.

Definition used in this paper:

> a PDE landscape representation is adequate for a claim when the full stack - source declaration, compiler lowering, runtime diagnostics, saved artifacts, and interpretation controls - exposes the observables needed to distinguish that claim from its nearest weaker alternatives without post hoc semantic invention.

In short:
- Paper 15 gave the program a real landscape compiler and a reproducible substrate language,
- Paper 24 established empirical structure for organized coherent-loop search,
- Paper 25 stabilized the interpretation grammar and its cautions,
- Paper 26 argues that collapse/split work now depends on representation adequacy more than on wider parameter variation inside the current representation surface.

## Abstract

Paper 15 correctly shifted the RC landscape program from ad hoc seed blobs toward explicit, compiled landscape specifications. That step remains foundational. But the later Paper-24 and Paper-25 cycle changes what must now be asked of the landscape representation. Once local support is distinguished from identity, closure-compatible continuation is distinguished from mere local admissibility, and fixed-grid concentration is bounded by fixed-substrate projection caution, the question is no longer only whether a landscape can be drawn and compiled. The question is whether the representation carries enough structure to distinguish the kinds of organization that the later RC program now cares about.

The current PDE landscape stack remains adequate for reproducible substrate generation and governed exploration, but it is not yet fully adequate for the stronger interpretive burden now placed on precursor, collapse, and split-capable language. A representation that only specifies basin/ridge/valley geometry and compiles to an initial `C0` field can support controlled experiments, but it may still under-specify effective measure, induced geometry, basin compatibility, curvature-sensitive precursor structure, readback-relevant transport organization, and closure diagnostics. Under those conditions, broader parameter sweeps mainly produce more outputs, not more discriminating evidence.

The paper does not treat a separate graph-based project as a PDE replacement. Instead, it uses the `GRCV3` retrospective, especially the rich-v4 direct-translation closeout, as a methodological caution: a family can be runtime-correct while still failing to exhibit the intended phenomenology because source semantics, lowering, telemetry, visualization, or artifact visibility are too weak. The relevant rich-v4 lesson is not graph replacement, but delivery-chain adequacy. For PDE-RC, the next step is therefore to upgrade the landscape representation stack so that collapse and split become better-defined observables rather than parameter-dependent visual interpretations.

The later `GRCL-v3` and `GRCL-9V3` documents sharpen that caution further. They separate a portable neutral seed kernel from typed family extensions, direct translation from optional enrichment, and authorable source distinctions from runtime-only trace signatures. The newer `GRCL-9V3` layer adds an even stricter evidence boundary: source documents may declare structural preconditions, policies, expected selectors, and non-claims, but they may not declare solved runtime outcomes. Lowering manifests and expected-region caches are precondition/provenance surfaces, not evidence by themselves. Transferred back to PDE-RC, richer PDE landscape semantics should be added only when they name pre-run, geometry-bearing intent that cannot already be authored by existing basin/ridge/valley structure plus declared compile/runtime policy. Adequacy lanes therefore need matched comparators, lowering-mode provenance, selector-backed telemetry, reviewed artifact bundles, and explicit semantic authority from source through claim audit.

## 1. Introduction: The Next Bottleneck Is Representation

Paper 24 established that the current PDE-RC program already contains enough structure to search for organized coherent-loop phenomenology in a single conserved reflexive field. Paper 25 then sharpened what those results do and do not license conceptually. Local support is not identity by itself. Stable continuation is not identical to local admissibility. Spark language cannot be reduced to a late event-only vocabulary. Collapse, when used at all in stronger language, must be treated through ambiguity-to-selection discipline and bounded by fixed-substrate projection caution.

Those clarifications change the forward question.

If collapse and split are now being approached as closure-sensitive, continuation-sensitive, and representation-bounded phenomena, then the main issue is no longer whether one more broad parameter campaign should be run over the same substrate surface. The main issue is whether the substrate surface itself carries enough information to let those distinctions become observable in a disciplined way.

This is the specific role of Paper 26.

The delivery object of Paper 26 is not a new collapse experiment.
It is a representation-adequacy contract for later PDE collapse/split work.
A future lane is representation-ready only if its source, lowering, runtime diagnostics, artifacts, and interpretation controls jointly expose the distinctions required by the claim being made.

The paper argues that the next PDE phase should be representation-first:
1. keep the PDE ontology,
2. keep the current fixed-grid solver as a useful projection,
3. keep the Paper-15 compiler architecture,
4. but upgrade what counts as a landscape and what artifacts it must generate.

Legacy-compatibility rule:
the Paper-26 upgrade is additive and opt-in.
It must not silently reinterpret, mutate, or invalidate the existing Paper-15 landscape path.
All previously established tests, canonical landscapes, and experiment workflows should remain reproducible under their original commands and artifact contracts unless a later paper explicitly retires them.

## 2. What Paper 25 Implies for PDE Landscapes

Paper 25 does not only refine language.
It increases the burden on the landscape representation.

Four consequences matter most.

First, if local support is not identity, then a landscape cannot be treated as adequate merely because it produces stable-looking local concentration.

Second, if continuation requires closure-compatible persistence rather than local admissibility alone, then the landscape must support some disciplined way to distinguish "locally permitted shape" from "closable continuation substrate."

Third, if fixed-grid concentration may be a projection of effective-space contraction rather than literal accumulation over a pre-given substrate, then the representation must not force all interpretation into amplitude language alone.

Fourth, if spark language is moving from a coarse event-only framing toward precursor-sensitive curvature and closure language, then the landscape must support or expose the structures from which such precursor distinctions can actually be estimated.

This means Paper 25 implicitly turns a landscape from a seed-description problem into a representation-adequacy problem.

The old question was:
- can we compile a meaningful `C0` field from an explicit source description?

The new question is:
- does the representation preserve enough structure that local concentration, effective measure, precursor geometry, closure relevance, and later ambiguity-sensitive continuation claims can be told apart?

## 3. What Paper 15 Solved, and What It Did Not Need to Solve Yet

Paper 15 solved a real and necessary problem.

It replaced an initialization path dominated by Gaussian seeds with:
- an external landscape compiler,
- a typed source specification,
- a compiled init-field artifact,
- provenance and validation,
- and canonical substrate families.

That was the correct move.
Paper 26 depends on it.

But the success condition of Paper 15 was narrower than the success condition now required.
Paper 15 was designed to make landscape composition explicit, reproducible, and externalized from solver internals.
It was not yet required to make collapse/split interpretation representation-adequate.

The current `LandscapeSpec` surface remains intentionally compact.
At present it is centered on:
- primitive types such as `basin`, `ridge`, and `valley`,
- compile policies and mass/value normalization,
- optional initial-flux hints,
- limited geometry controls such as Euclidean or periodic distance modes,
- and a compiled field artifact whose core runtime payload is still the initial field.

That compactness was an advantage at the time.
It made the compiler buildable and the family space governable.

But the same compactness now becomes a boundary.
A source surface that is mainly primitive-centric and compile-centric can define initial morphology without yet defining whether the realized landscape is representation-adequate for closure-sensitive interpretation.

## 4. Why Parameters Are Not Enough

Parameter search remains useful.
It is not the next conceptual bottleneck.

Inside an under-specified representation, broader sweeps mostly vary:
- amplitudes,
- widths,
- radii,
- blend policies,
- corridor placements,
- and regime responses relative to the same descriptive substrate language.

That can increase coverage.
It does not automatically increase discrimination.

The program now needs to distinguish at least the following:
1. local concentration versus effective-space concentration,
2. local admissibility versus closure-compatible continuation,
3. precursor softening versus event-visible spark language,
4. basin occupancy versus multi-basin compatibility,
5. transport-sensitive conversion versus shape-only persistence.

If the landscape representation does not expose those distinctions, then parameter tuning has a predictable failure mode:
- it creates more examples,
- but the examples remain under-interpreted because the representation cannot say what kind of organization the examples instantiate.

This is the representation version of a familiar search problem:
more outputs are not the same thing as more theory-relevant observables.

## 5. GRC-v3 Rich-v4 as a Representation Caution, Not a PDE Replacement

The separate `PyGRC`/`GRCV3` work is useful here for one reason only:
it demonstrates how a family can be correct at runtime and still fail to show the intended phenomenology when source semantics, lowering, or artifact visibility are too weak.

The strongest transferable lesson from the `GRCV3` retrospective is the separation of three correctness layers:
1. runtime constitutive correctness,
2. source/lowering correctness,
3. artifact/observability correctness.

That lesson is methodological, not ontological.
It does not say PDE-RC should become graph-based.
It says PDE-RC should stop treating "the solver runs" as a sufficient closure criterion for representation adequacy.

The `GRCV3` caution is especially relevant because the failure mode is subtle:
- the runtime can be mathematically sound,
- the source seed can look semantically meaningful,
- the projector can produce runnable instances,
- and yet the intended spark/collapse phenomenology may still not appear honestly because the source did not carry enough geometry-bearing structure or the artifacts did not make it inspectable.

For PDE-RC, the analogous risk is clear.
A compiled PDE landscape may be reproducible, visually plausible, and sweepable while still being too weakly specified to support the distinctions that Paper 25 now requires.

The evolved `GRCL-v3` notes make that transfer more precise than a generic "representation matters" slogan.
They show that the relevant boundary is not only between weak and rich source descriptions.
It is also between:
- portable common-kernel meaning and typed extension meaning,
- direct translation and heuristic enrichment,
- and source-authorable structure versus runtime-traced consequences that should not be promoted casually into new source vocabulary.

The newer `GRCL-9V3` source/lowering layer makes the same boundary operational.
It treats source examples as declarations of structural preconditions, policies, expected selector ids, and explicit non-claims.
It treats runtime events, selector outcomes, telemetry summaries, and reviewed catalog status as downstream evidence surfaces.
That distinction matters for PDE-RC because an expected diagnostic, expected region cache, or source-side motif target is not a measured PDE event.

For PDE-RC, this means the next landscape upgrade should not be framed as "add more descriptive knobs."
It should be framed as:
1. preserve the existing portable PDE landscape kernel;
2. introduce richer PDE-native geometry-bearing semantics only under an explicit extension or sidecar discipline;
3. record which distinctions are direct source commitments and which are only downstream diagnostics;
4. refuse to promote runtime-observed distinctions into source fields unless a matched authorability test shows the existing representation cannot already author them honestly.
5. reject source payloads that smuggle solved runtime facts such as event counts, solved fluxes, solved Hessians, solved tensors, or "collapse happened" labels.

The right transfer is therefore:
- do not abandon PDE,
- do not over-import graph semantics,
- but do adopt the same discipline of separating solver correctness, representation correctness, and artifact correctness.

This paper does not use `GRCV3` rich-v4 outcomes as empirical evidence for PDE collapse or split.
It uses the rich-v4 cycle only as a methodological analogue showing that representation adequacy must be validated separately from runtime correctness.

## 6. The Rich-v4 Delivery Pattern and Its PDE Analogue

The transferable lesson from rich-v4 is not that PDE-RC should become graph-based.
The transferable lesson is that RC phenomenology depends on an adequate delivery chain.

In the rich-v4 lane, the relevant behavior became inspectable only when:
1. family-native source semantics,
2. direct translation/lowering,
3. runtime state,
4. telemetry,
5. visualization,
6. and saved artifacts

all carried the same geometry-bearing meaning.

For PDE-RC, the corresponding requirement is not basin-attribute graph nodes.
It is a landscape representation stack rich enough to distinguish fixed-grid amplitude, effective-space concentration, basin compatibility, precursor softening, readback-sensitive transport, closure-compatible continuation, and ambiguity-sensitive selection.

The important transfer rule is therefore:
- copy the delivery discipline, not the graph implementation.

| GRC-v3 rich-v4 lesson | PDE-RC analogue | Paper-26 delivery implication |
|---|---|---|
| family-native source semantics were needed once weak/common seeds failed to carry enough geometry | PDE landscape specs may need richer source semantics beyond basin/ridge/valley primitives | do not rely on post hoc interpretation if the source did not encode or anchor the needed geometry |
| direct translation mattered because compatibility-path enrichment could invent rather than preserve semantics | PDE compiler should preserve declared landscape meaning into diagnostics/artifacts, not only produce `C0` | compiler output should include semantic diagnostics, not only initial field |
| rich nodes carried gradient, Hessian, flux, basin size, and hierarchy | PDE landscape stacks need auxiliary observables for effective measure, curvature/soft modes, readback/flux, and basin compatibility | stronger claims require geometry-bearing diagnostics, not amplitude plots alone |
| spark/split/collapse became meaningful only through saved telemetry and visualization artifacts | PDE collapse/split claims require time-resolved artifacts and transition visibility | artifact package is part of semantic validation |
| expected selectors and lowered motif catalogs are checked against replay telemetry | PDE adequacy lanes should compare declared expectations against measured diagnostics, not treat expected regions as proof | selector/candidate expectations are audit inputs, not evidence by themselves |
| reviewed catalogs distinguish accepted, strong candidate, diagnostic, superseded, and rejected records | PDE claim audit needs explicit status mapping for artifact evidence | latest or visually strongest output is not automatically the highest-authority evidence |
| one honest direct-translation rich-v4 lane materially changed family status | one well-instrumented PDE representation-adequacy lane may matter more than broad thin sweeps | prefer canonical rich diagnostic lanes before expanding parameter breadth |

### 6.1 Preserve Meaning Before Mechanism

The `LandscapeSeedSchema` and later `GRCL-v3` vocabulary work add a transferable schema lesson:
keep one portable kernel, then add typed extensions only where portable meaning runs out.

The portable kernel should preserve:
- basin-like support regions,
- ridges/interfaces,
- valleys/channels,
- constitutive profile,
- transport intent,
- and chart or geometry hints.

The richer neutral seed vocabulary also contains plateau, junction, and saddle-like language.
For Paper 26 these are translation targets or possible future enrichments, not automatic additions to the compact PDE kernel.
The compact PDE source surface remains basin/ridge/valley-first unless a later authorability pass justifies a PDE-native extension.

The typed extension surface should preserve only what the kernel cannot recover safely for the target claim.

For PDE-RC, the analogous rule is:
- do not overload the compact basin/ridge/valley kernel with every later diagnostic hope;
- do not treat runtime measurements as if they were source ontology;
- and do not let unsupported richer semantics be silently reinterpreted as ordinary landscape truth.

### 6.2 Direct Translation Before Enrichment

The `PDELandscapeToSeedTranslation` note adds a second transferable rule:
separate lossless source normalization from optional semantic enrichment.

That distinction matters because enrichment is interpretation.
It may be useful, but it should not be confused with direct preservation of source meaning.

For PDE-RC, the corresponding rule is:
1. default first to conservative source preservation;
2. make any enrichment pass explicit, versioned, and artifact-visible;
3. record which lowering lane was used for a given landscape bundle;
4. do not treat heuristic enrichment as equivalent to direct source carriage when stronger claims are at stake.
5. do not let richer P26 adequacy surfaces silently become the default behavior for legacy Paper-15 landscapes.

Naming note:
the PyGRC reference docs use `semantic_enrichment` for the optional interpreted translation path.
The current P26 contracts use `explicit_enrichment` for the same policy role.
The two names should be reconciled in runbooks and schemas by explicit aliasing or migration, not by silently treating enrichment as direct translation.

### 6.3 Authorability Before Vocabulary Promotion

The later `GRCL-v3` side-quest is especially useful because it closes several tempting source-language expansions by showing that the relevant distinctions were already authored by existing `transfer_mediation` structure.

That yields a strong methodological rule for PDE-RC:
- traced runtime necessity is not enough to justify a new landscape field;
- a new source-side distinction should be promoted only if a matched comparison shows that the intended difference is:
  1. genuinely pre-run and geometry-bearing,
  2. not already authorable by existing source structure plus declared policy,
  3. not merely a downstream artifact classification,
  4. and preservable through a direct translation/lowering path rather than through unbounded heuristic invention.

This "authorability before promotion" rule is one of the most important transfers from the newer `PyGRC` documents.
Without it, PDE-RC risks reacting to every new trace signature by expanding the source schema faster than it expands semantic honesty.

### 6.4 Selector, Telemetry, and Catalog Authority

The updated PyGRC reference guides clarify the authority order that Paper 26 should inherit methodologically:
1. source examples and landscape seeds declare preconditions and intended distinctions;
2. lowering manifests and expected-region caches record how those declarations were carried into executable artifacts;
3. telemetry, field dumps, event windows, selector reports, and checkpoints are the evidence surfaces;
4. visuals support review but do not establish claims by themselves;
5. reviewed catalogs organize evidence only when their status is backed by replay artifacts.

For PDE-RC this means:
- an expected transition window is not a transition-window observation;
- an expected basin or region id is not a measured basin assignment;
- a visual spindle-like morphology is not a flux/readback result;
- a catalog entry marked `strong_candidate`, `diagnostic`, `needs_rerun`, or `superseded` cannot be used as if it were an accepted in-scope runtime result.

The claim audit must therefore compare declared expectations against measured runtime artifacts rather than allowing source or catalog language to bypass diagnostics.

### 6.5 Parameter-Family Bridge Boundary

The updated PyGRC/PDE bridge notes also block a tempting but unsafe transfer:
do not copy numeric coefficients directly between PDE and PyGRC families as if they had the same runtime semantics.

Cross-family reuse should be regime-family transfer, not coefficient transfer.
For PDE-RC, this means any PyGRC-inspired lane should identify the qualitative operating regime or latent axis it is trying to test, preserve counterexamples, and then validate the resulting PDE lane through the P26 diagnostic/artifact stack.
The current P26 runtime-code surface remains `simulation-v22-cuda.py`; PyGRC runs remain methodological references unless a PDE lane independently satisfies the P26 contract.

## 7. PDE Landscape Representation Stack Requirements

The next PDE landscape stack does not need to encode every theoretical object directly in JSON.
Some objects may be source-declared, some compiler-derived, some runtime-measured, and some artifact-level diagnostics.
The requirement is not that all geometry live in the source schema.
The requirement is that the full stack preserves and exposes the distinctions needed for the claim being made.

The stack should be read as:
1. source declarations,
2. compiler lowering,
3. runtime diagnostics,
4. artifact outputs,
5. interpretation controls.

With that framing, the requirements below are exposure requirements, not source-schema maximalism.

| Distinction needed | Source-declared | Compiler-derived | Runtime-measured | Artifact-level |
|---|---|---|---|---|
| basin or multi-basin structure | yes | yes | yes | map or checkpoint |
| effective measure or support contraction | maybe | yes | yes | diagnostic plot or summary table |
| curvature or soft mode | optional | proxyable | yes or proxy | spectrum or softening summary |
| readback or flux relevance | condition metadata | maybe | yes | aligned telemetry or comparison pack |
| ambiguity-to-selection | declared test design | no | yes | event lifecycle window |
| counterexample retention | declared comparator | yes | yes | paired retained-negative report |

### 7.1 Source Semantics Boundary

The next PDE landscape layer should separate three kinds of meaning explicitly:
1. portable landscape-kernel meaning;
2. PDE-native geometry-bearing extension meaning;
3. runtime-only or artifact-only diagnostic meaning.

That boundary matters because not every useful observable belongs in the source.
Some distinctions should remain:
- compiler-derived,
- runtime-measured,
- or artifact-bounded only.

The source should carry richer PDE-native intent only when that intent is:
- pre-run,
- geometry-bearing,
- relevant to the intended claim ceiling,
- and not already reconstructible from the compact kernel plus declared policy.

Forbidden source growth remains:
- solved gradients,
- solved Hessians,
- solved fluxes,
- event conclusions such as "spark happened here,"
- or hidden lowering-private state blobs disguised as landscape semantics.

### 7.2 Effective Measure

The representation stack must expose diagnostics that help distinguish:
- mass accumulating over a fixed substrate,
- support contracting in effective space,
- and mixed cases where fixed-grid amplitude alone is ambiguous.

At minimum this requires diagnostics that do more than report peak intensity.

### 7.3 Induced Geometry

The representation stack must expose a notion of geometry that is not exhausted by nominal primitive placement.

This includes:
- local distance or metric effects when relevant,
- wrapped or periodic compatibility where declared,
- and derived geometry observables that reflect how support organization is actually realized after compilation and during evolution.

### 7.4 Basin Structure and Compatibility

The landscape must do more than name basins.
It must make basin compatibility analyzable.

This includes:
- which basins are merely adjacent,
- which are jointly continuation-compatible,
- which are separated by stable closure barriers,
- and which live inside ambiguity-sensitive continuation sets.

### 7.5 Curvature and Soft-Mode Observables

If precursor language is to remain disciplined, the representation must support second-order or soft-mode diagnostics that can distinguish:
- stiff local structure,
- anisotropic softening,
- near-degenerate directions,
- and transition-sensitive weakening that may matter before any discrete event is visible.

Paper 25L already makes clear that the final Hessian object is still open.
Paper 26 does not settle that object.
It does require that the representation surface be upgraded so this question can be investigated honestly.

### 7.6 Readback and Flux-Relevant Structure

Readback-sensitive boundaries were among the most important Paper-24 findings.
That means the landscape representation cannot remain shape-only if readback-sensitive conversion is theory-relevant.

The stack should therefore support:
- readback-facing transport diagnostics,
- flux or flow summaries that remain tied to the declared substrate,
- and a disciplined way to compare shape-only and readback-coupled interpretations.

### 7.7 Multi-Basin and Split-Relevant Branch Structure

Collapse and split language requires more than isolated local minima.

The representation must support analysis of:
- multi-basin coexistence,
- branch compatibility,
- successor-lane plausibility,
- and whether differentiated continuations remain merely local deformations or become candidate split-capable branches.

### 7.8 Closure Diagnostics

The strongest requirement is closure visibility.

A representation is not adequate for the next phase if it cannot support bounded diagnostics for:
- local admissibility,
- continuation compatibility,
- ambiguity-sensitive selection,
- and retained counterexamples that block universal-unlock readings.

This does not mean the final closure functional is already known.
It means the representation must no longer hide the absence of closure information behind attractive geometry alone.

## 8. Fixed-Grid Projection and Effective-Space Concentration

The `dx` issue should now be treated as central rather than as a side caveat.

The current fixed-grid PDE system remains scientifically useful.
It gives a stable substrate, comparable runs, and interpretable field outputs.
Paper 26 does not argue against any of that.

But once stronger claims are attached to concentration, the fixed-grid view becomes a representational bottleneck.

A rise in fixed-coordinate amplitude may reflect:
1. literal aggregation over the same substrate,
2. contraction of effective support,
3. redistribution that narrows admissible continuation onto a smaller effective region,
4. or some mixture of these.

That ambiguity matters because Paper 25 already established that concentration alone does not certify identity, closure, spark, or commitment.

So the task is not to stop using fixed grids.
The task is to stop letting fixed-grid amplitude act as the only geometry-bearing observable.

In practical terms, future PDE landscape work should treat fixed-grid concentration as one projection channel among several, not as the whole representation.

## 9. Precursor, Spark, and Collapse Need Observability Conditions

The current program should adopt a stricter observability rule:
terms like precursor, spark, collapse, and split-capable branch should only be used when the representation stack exposes the corresponding distinction.

For the PDE program, that means the following.

`precursor` requires at least:
- graded softening or compatibility-sensitive deformation,
- preserved counterexamples,
- and a diagnostic surface richer than raw amplitude.

`spark` requires at least:
- a candidate continuation structure,
- evidence that the structure is more than a transient local deformation,
- and a bounded link between precursor geometry and continuation relevance.

`collapse` requires at least:
- ambiguity-to-selection discipline in declared scope,
- event lifecycle artifacts showing the pre-event ambiguity window, the transition window, and post-event persistence,
- retained non-selected alternatives or counterexample lanes,
- and representation-aware caution whenever concentration is part of the inference.

`split-capable branch` requires at least:
- differentiated continuation support,
- multi-basin or branch compatibility evidence,
- and artifact lanes that show why the branch is more than a visually suggestive fork.

In each case, the representation stack must do real work.
If the distinction cannot be observed without post hoc semantic invention, then the correct move is to downgrade the claim language, not to upgrade the interpretation.

## 10. Landscape Adequacy Certificate

Before using a PDE landscape for collapse/split claims, the lane should be able to satisfy a representation-adequacy certificate.

### 10.1 Source Adequacy

1. the source declares enough basin or multi-basin structure for the question being asked, not only unconstrained amplitude shaping;
2. declared scope is explicit: family, anchor, tuple, policy/readback conditions;
3. source semantics are tagged by authority level: portable kernel, PDE-native extension, or downstream diagnostic only;
4. any proposed richer source distinction passes an authorability test showing it is not already expressible inside the existing source surface.

### 10.2 Compiled-Field Adequacy

1. `C0` is generated reproducibly;
2. compiler provenance, normalization, and versioning are recorded;
3. the translation/lowering mode is recorded explicitly;
4. semantic authority is recorded explicitly: direct source carriage, explicit enrichment, or downstream runtime derivation;
5. diagnostic fields are emitted alongside `C0` when required by the claim.

### 10.3 Geometry-Bearing Diagnostics

1. effective-measure or support-contraction proxy;
2. basin assignment or compatibility map;
3. curvature, Hessian, or soft-mode proxy;
4. readback/flux diagnostic;
5. counterexample-lane linkage;
6. matched comparator linkage whenever a new source-side distinction is being proposed.

### 10.4 Dynamic Observability

1. time-resolved field dumps;
2. transition windows, not only endpoints;
3. selected and non-selected trajectories where collapse is studied;
4. matched positive, control, and retained-negative lanes share the same diagnostic envelope when they are being used for source-promotion or claim-elevation arguments.

### 10.5 Representation-Boundary Annotation

1. concentration-dependent claims explicitly carry fixed-substrate caution;
2. amplitude aggregation is not silently treated as identity, closure, or commitment;
3. explicit enrichment is not silently treated as equivalent to direct source preservation.

### 10.6 Claim-Control Compatibility

1. Paper-25 language ladder is applied;
2. counterexamples are retained;
3. spark/collapse/split language is downgraded if observability conditions fail.

The key point is practical:
- a future collapse/split experiment should not be accepted as representation-ready unless it can produce this certificate.

## 11. Artifact Requirements for PDE Collapse/Split Work

Representation adequacy is not only a source-schema issue.
It is also an artifact issue.

The next PDE collapse/split work should require a standard artifact package.

### 11.1 Required Outputs

1. time-resolved field dumps, not only endpoint summaries;
2. basin assignment or compatibility maps in declared scope;
3. curvature/soft-mode summaries or equivalent second-order proxies;
4. readback/flux diagnostics aligned to the same lanes;
5. event lifecycle artifacts, not only event flags: pre-event ambiguity or precursor state, transition window, post-event persistence, and retained non-selected or counterexample lanes;
6. ambiguity/counterexample lanes retained alongside positives;
7. concentration-caution annotations whenever fixed-grid intensity carries interpretive weight;
8. a lane manifest recording source bundle id, comparator bundle id, translation/lowering mode, semantic-authority annotations, and diagnostic-pack version;
9. where source-language growth is being proposed, a matched authorability trace showing why the distinction is not already authored by the existing source surface;
10. selector or diagnostic-validation reports comparing declared expectations against measured runtime artifacts when a lane uses expected selectors, expected regions, or catalog status;
11. catalog/review status annotations that distinguish accepted evidence from strong candidates, diagnostic comparators, superseded legacy records, and rejected or needs-rerun records.

### 11.2 Why This Is Required

Without these outputs, the program will keep facing the same ambiguity:
- did the landscape actually support precursor-sensitive organization,
- or are we only seeing visually compelling amplitude redistribution on a fixed grid?

Artifact discipline is therefore part of semantic honesty, not post-processing polish.

## 12. Consequences for the Next Experiments

The next empirical phase should not be a broad "more of Paper 24" sweep.
It should be a narrow representation-discriminating phase.

Recommended direction:
1. choose a small number of canonical landscapes, not a wide family spread;
2. attach richer auxiliary observables to those landscapes before expanding parameter breadth;
3. compare shape-only, transport-aware, and closure-proxy readings on the same declared cases;
4. preserve counterexample lanes explicitly;
5. test whether claimed precursor or collapse-relevant signals survive the fixed-substrate projection caution;
6. treat landscape upgrades and artifact upgrades as first-class experiment variables;
7. require the landscape adequacy certificate before stronger collapse/split interpretation;
8. use authorability tests before promoting any new PDE-native landscape field;
9. keep optional enrichment explicit and non-authoritative unless separately justified;
10. require selector-backed telemetry or equivalent runtime diagnostics before treating expected source/lowering regions as evidence;
11. quarantine legacy, superseded, visual-only, or diagnostic-only analogues from accepted claim support.

Paper 26 therefore adopts a stricter source-growth rule.
A new PDE landscape field should be introduced only when all four conditions hold:
1. the target distinction matters for the declared claim ceiling;
2. the distinction is genuinely pre-run and geometry-bearing rather than a runtime trace label;
3. existing landscape structure plus declared policy cannot already author it in matched comparisons;
4. the new distinction can be carried through a direct translation/lowering path with explicit provenance.

If those conditions fail, the correct outcome is not vocabulary growth.
The correct outcome is:
- better diagnostics,
- better artifacts,
- narrower comparator design,
- or a downgraded claim ceiling.

### 12.1 Cross-Project Seed Reuse Decision

Paper 26 adopts the following reuse rule for `PyGRC` seeds.

Direct reuse is appropriate only for PDE-normalized fixtures that already exist as translation-aligned references:
1. `cell-1.seed.yaml`
2. `cell-4.seed.yaml`
3. `s6-periodic-seam-ring.seed.yaml`

Manual rich-seed probes should not be reused as drop-in PDE landscapes.
They should be used only as:
1. design references,
2. motif targets,
3. and cross-project adequacy checks.

This boundary is important because the rich manual probes carry family-specific graph semantics that do not transfer directly into the current PDE landscape DSL.

The first PDE analogue should therefore be based on:
1. `grcv3-rich-v4-transfer-mediation-probe.seed.yaml`

The first suppressor/holdout comparator should therefore be based on:
1. `grcv3-rich-v4-center-coupling-probe.seed.yaml`

The dedicated collapse example:
1. `grcv3-rich-collapse-example.seed.yaml`

should be treated as a second-wave PDE analogue target, not as the first Paper-26 implementation lane.

### 12.2 Control Lane Selection Rule

The first control lane in a Paper-26 bundle should be selected as a representation-adequacy baseline, not merely as a familiar landscape.

Required criteria:
1. PDE-native and already governed;
2. stable and reproducible;
3. interpretively conservative rather than already ambiguity-loaded;
4. clean enough that added diagnostics remain legible;
5. compatible with matched comparison against the positive analogue and suppressor comparator;
6. simple enough that representation upgrades remain visible as upgrades.

Preferred criteria:
1. already functions as a robust carrier or baseline reference family;
2. not itself a boundary-sensitive discovery target;
3. not a persistent holdout or problem case;
4. artifact-legible under current workflow.

Frozen first control-lane decision:
1. `configs/landscapes/cell-1.json`

Reason for selection:
1. `cell-1` is already treated in the Paper-24/Paper-25 line as a baseline/reference family and broad structured carrier.
2. It is simpler and more conservative than `cell-4`.
3. It is less ambiguity-loaded than `s6`, which is already used as a holdout/unlock boundary family.
4. It is richer than `cell-0`, which is too thin to serve as the preferred first representation baseline for a multi-basin analogue package.

Rejected alternatives for first control role:
1. `configs/landscapes/s6-periodic-seam-ring.json`
   - rejected because `s6` is already a policy-sensitive holdout/unlock family and therefore too semantically loaded for a neutral first control.
2. `configs/landscapes/cell-0.json`
   - rejected because it is too minimal to serve as the preferred baseline for a representation-adequacy bundle that will compare against a multi-basin spindle analogue.
3. `configs/landscapes/cell-4.json`
   - rejected because it is too complex for the first diagnostic baseline and would blur whether new observables are helping.

### 12.3 Canonical PDE Representation-Adequacy Lane

A future PDE collapse/split experiment should begin with one small canonical landscape package:
1. one robust carrier/control landscape;
2. one boundary-sensitive multi-basin landscape;
3. one retained holdout or non-converting comparator;
4. matched readback/flux diagnostics;
5. curvature/soft-mode diagnostics;
6. fixed-substrate caution annotations;
7. time-resolved artifact review.

This is the PDE analogue of the rich-v4 rule that one honest, well-instrumented lane can matter more than broad thin coverage.
One honest representation-adequacy lane may change the status of the PDE program more than a large sweep over thinly instrumented landscapes.

### 12.4 First PDE Analogue Package (Sketched)

The preferred first Paper-26 lane should use a three-landscape package:

1. control:
   - `configs/landscapes/cell-1.json`
2. boundary-sensitive positive analogue:
   - new PDE landscape sketch `configs/landscapes/p26-spindle-transfer-mediation.json`
   - inspired by `grcv3-rich-v4-transfer-mediation-probe.seed.yaml`
3. suppressor or retained holdout comparator:
   - new PDE landscape sketch `configs/landscapes/p26-spindle-center-coupling-blocked.json`
   - inspired by `grcv3-rich-v4-center-coupling-probe.seed.yaml`

The first-wave package should not try to encode graph-side `grcv3` fields directly.
It should instead preserve the transferable geometric distinction in PDE-native form:
1. a central spindle-like core basin,
2. north/south clamp-like shells or ridge supports,
3. west/east inlet-outlet valleys,
4. one positive mediation geometry that leaves lateral transfer weakly open,
5. one suppressor geometry that blocks or over-guards stable-axis center coupling strongly enough to act as a retained negative.

High-level sketch for `p26-spindle-transfer-mediation.json`:
1. `left_reservoir` basin at approximately `[0.18, 0.5]`, radius `~0.085`, coherence `~0.52`
2. `right_reservoir` basin at approximately `[0.82, 0.5]`, radius `~0.085`, coherence `~0.52`
3. `upper_shell` basin at approximately `[0.5, 0.28]`, radius `~0.07`, coherence `~0.22`
4. `lower_shell` basin at approximately `[0.5, 0.72]`, radius `~0.07`, coherence `~0.22`
5. `spindle_core` basin at approximately `[0.5, 0.5]`, radius `~0.12`, coherence `~0.78`
6. `upper_clamp` and `lower_clamp` ridges around the spindle core with relatively tight north/south confinement
7. `left_inlet` valley from `left_reservoir -> spindle_core`, width `~0.022`, coherence `~0.18`
8. `right_outlet` valley from `spindle_core -> right_reservoir`, width `~0.022`, coherence `~0.18`
9. positive mediation bias implemented in PDE terms through asymmetrically permissive east/west corridor support plus tighter north/south confinement, not through source-level solved transfer declarations

This geometric ambition is deliberate rather than accidental.
The first spindle analogue is supposed to test how far current PDE-native primitives can already carry the intended distinction through:
- basin placement,
- radius tuning,
- ridge confinement,
- valley corridor shaping,
- and compile/runtime diagnostics.

So the spindle sketch should be treated as an authorability test, not as proof that a richer PDE source field is already required.
If asymmetric mediation bias can be authored honestly with the existing primitive surface, that is a success for the current PDE ontology.
If it cannot, that failure becomes evidence for a real source-side gap rather than a speculative wish for more knobs.

High-level sketch for `p26-spindle-center-coupling-blocked.json`:
1. same gross basin layout as `p26-spindle-transfer-mediation.json`
2. same left/right inlet-outlet corridor skeleton
3. modified clamp/support geometry that over-guards north/south center coupling
4. reduced center-mediated compatibility intended to suppress the positive lane without silently changing the overall family
5. expected role: retained negative or suppressor comparator, not improved default geometry

Second-wave target, deferred:
1. `configs/landscapes/p26-branch-ordered-collapse-probe.json`
2. inspired by `grcv3-rich-collapse-example.seed.yaml`
3. to be attempted only after the transfer-mediation analogue and its suppressor comparator have produced a usable representation-adequacy lane

### 12.5 Minimum Viable P26 Implementation Target

A minimal Paper-26-compatible landscape upgrade does not need to settle the final closure functional.
It does need to produce one minimum viable representation-adequacy lane containing:
1. one robust control;
2. one multi-basin boundary case;
3. one retained holdout;
4. effective-measure or concentration diagnostics;
5. curvature or soft-mode diagnostics;
6. readback/flux diagnostics;
7. time-resolved artifacts;
8. a Paper-25 claim-control audit.

### 12.6 Minimum Diagnostic Proxy Floor

The minimum viable lane should not leave the required diagnostics fully open-ended.
Even if later work replaces them with stronger measures, the adequacy contract needs one computable floor for each required family.

Minimum first-pass proxies:
1. effective measure:
   - choose at least one declared threshold `theta` on normalized `C`
   - compute `A(theta, t) = area where C(x, t) > theta`
   - report `A(theta, t)` over time together with peak `C_max(t)`
   - interpretation purpose:
     - distinguish fixed-grid peak growth from thresholded support contraction
2. curvature or soft-mode:
   - compute a discrete Laplacian or equivalent second-difference proxy on `C`
   - report at minimum:
     - domain RMS of `laplacian(C)` at selected times,
     - max absolute value,
     - monitored-site value at the declared anchor or interior probe
   - interpretation purpose:
     - provide a first precursor-sensitive softening/stiffening surface without claiming the final Hessian object is settled
3. basin compatibility:
   - compute a declared adjacency/compatibility table for the named basins using compiled primitive geometry plus intervening ridge/valley structure
   - minimum first pass:
     - adjacent,
     - corridor-linked,
     - ridge-separated,
     - ambiguous or unresolved
   - interpretation purpose:
     - distinguish mere proximity from plausible continuation compatibility
4. readback or flux relevance:
   - compute at least one aligned transport-facing summary on the same lanes
   - minimum first pass:
     - signed net transfer across declared inlet/outlet cross-sections or basin interface bands,
     - reported over time with the same cadence as the effective-measure proxy
   - interpretation purpose:
     - prevent shape-only interpretation when transport/readback relevance is part of the claim

These proxies are minimum floors, not final theory objects.
They exist so the adequacy contract has a common executable baseline rather than delegating the first implementation to local invention.

### 12.7 Opt-In Adequacy Mechanism

Backward compatibility should be explicit rather than rhetorical.
The recommended first mechanism is:
1. keep the existing Paper-15 landscape spec valid as the default source path;
2. add a top-level opt-in block such as `representation_adequacy` or an equivalent compile-side section;
3. include at minimum:
   - `representation_adequacy_version`
   - `diagnostic_pack`
   - `translation_mode`
   - `requested_artifacts`
4. require that richer adequacy outputs are emitted only when that block is present or when an explicitly versioned compile flag requests them;
5. record the chosen adequacy mode in compiler provenance and artifact manifests.

The key rule is simple:
- absence of the opt-in block means ordinary Paper-15 substrate generation,
- presence of the block means the lane is asking for a representation-adequacy bundle and must fail closed if the requested bundle cannot be produced honestly.

This keeps old landscape specs valid while making adequacy-mode behavior explicit and auditable.

The right next question is not:
- how many more regimes can the current landscape surface produce?

The right next question is:
- which representation upgrades actually let the program distinguish support, continuation, precursor structure, and ambiguity-sensitive selection in a way that survives bounded interpretation discipline?

## 13. Representation Failure Modes

A PDE landscape should be treated as representation-insufficient for collapse/split work if:
1. it can produce local concentration but cannot help distinguish fixed-grid aggregation from support contraction;
2. it names basins but cannot produce basin compatibility or ambiguity maps;
3. it produces transition-looking outputs but lacks time-resolved transition windows;
4. it supports morphology comparison but lacks curvature or soft-mode diagnostics;
5. it shows recovered lanes but does not retain matched negatives;
6. it produces visually compelling structure but cannot survive the Paper-25 claim-language gates;
7. it treats expected selectors, expected-region caches, or source-side motif targets as if they were measured runtime evidence;
8. it imports solved runtime facts into source payloads, including event counts, solved fluxes, solved Hessians, solved tensors, or solved basin assignments;
9. it lets source vocabulary or an extension block silently activate new runtime behavior without an explicit opt-in mode and telemetry contract;
10. it treats visual review, latest-session status, or catalog labels as evidence without replay-backed diagnostics;
11. it uses PyGRC-to-PDE numeric coefficient transfer as if it were validated parameter equivalence rather than a regime-family analogy.

This is the PDE version of the rich-v4 retrospective warning that "the model runs" is not a single closure criterion.

## 14. Non-Claims and Boundaries

This paper is deliberately bounded.

It does not claim:
1. that the current PDE landscape program was mistaken to start with compiled basin/ridge/valley substrates;
2. that the fixed-grid PDE program is invalid or should be replaced by a graph model;
3. that the final closure object or final Hessian object is already settled;
4. that every future diagnostic must live directly inside the source JSON;
5. that concentration is meaningless, only that it is not sufficient by itself for stronger interpretation;
6. that `GRCV3` rich-v4 outcomes are empirical evidence for PDE collapse or split;
7. that Paper-24 empirical findings are weakened or revoked by the present representation caution;
8. that PyGRC `GRCL-9V3` accepted catalogs are PDE evidence;
9. that source-side expected selectors, expected regions, or lowering manifests are runtime observations;
10. that optional vocabulary extensions may change legacy PDE runtime behavior without explicit opt-in.

What it does claim is narrower and more important:
- the next phase of collapse/split claim-making should be blocked on representation adequacy, while exploratory prototyping may proceed only if it is explicitly labeled as representation-development work rather than interpreted evidence.

## 15. Conclusion

Paper 15 gave the PDE-RC program a real landscape language.
Paper 24 showed that the program could search organized coherent-loop phenomenology on that basis.
Paper 25 then made the interpretation grammar stricter: local support is not identity, continuation is not local admissibility, concentration is representation-bounded, and spark language must be precursor-sensitive.

Paper 26 follows directly from that sequence.

The next step in PDE-RC is still PDE-based, still fixed-grid in practice, and still compatible with the current compiler architecture. But it now requires a richer notion of what the landscape representation must carry. Without that upgrade, collapse and split remain too vulnerable to being read as parameter-dependent visual interpretations on a thin substrate. With that upgrade, they can become better-defined observables inside a disciplined PDE-RC program.

## Appendix A - Compact Requirement Table

| Requirement | Why it is needed | If missing, likely failure mode |
|---|---|---|
| effective-measure diagnostics | separates fixed-grid pile-up from support contraction | concentration overread |
| induced-geometry observables | distinguishes nominal placement from realized support geometry | landscape looks meaningful but carries too little structure |
| basin compatibility maps | separates adjacency from continuation-compatibility | local minima mistaken for branch structure |
| curvature/soft-mode diagnostics | supports precursor-sensitive language | event-only or morphology-only spark overread |
| readback/flux diagnostics | keeps transport/readback relevance explicit | shape-only interpretation of conversion |
| closure diagnostics | distinguishes admissibility from closable continuation | stable-looking support mistaken for identity or collapse |
| retained counterexample lanes | blocks universal-unlock readings | selective regimes re-read as generic permissiveness |

## Appendix B - Practical Program Rule

Before using stronger collapse/split language in future PDE notes, ask:

1. does the landscape representation expose more than fixed-grid amplitude?
2. does the artifact package preserve counterexamples and ambiguity structure?
3. can the claimed phenomenon be distinguished from projection effects in declared scope?
4. if the answer is no, should the language be downgraded?

## Appendix B1 - Step Dependency Skeleton

The open Paper-26A steps do not form a flat list.
They have a dependency structure:

1. contract layer:
   - Step 3 certificate artifact
   - Step 4 source adequacy
   - Step 4A authorability gate
2. emission layer:
   - Step 6 compiler lowering and compiled-field adequacy
   - Step 7 runtime diagnostics
   - Step 8 artifact package
3. lane layer:
   - Step 9 canonical lane package
   - Step 10 representation failure-mode checks
4. audit layer:
   - Step 11 claim-readiness audit
   - Step 12 runbook and delivery artifacts
5. source-ontology extension layer:
   - Step 14 rich basin and region descriptors, defined by Paper 26B
6. descriptor-event bridge layer:
   - Step 15 descriptor-aware bridge to Papers 20-24, defined by Paper 26C

Minimal dependency edges:
1. Step 7 depends on Step 6 because runtime diagnostics need declared emission channels and provenance.
2. Step 8 depends on Steps 6 and 7 because artifacts must package compiler-side and runtime-side outputs together.
3. Step 9 depends on Steps 3, 6, 7, and 8 because the canonical lane is defined by the certificate surface plus emitted diagnostics and artifacts.
4. Step 10 depends on Steps 3, 7, 8, and 9 because failure checks require a known certificate surface and actual lane outputs.
5. Step 10 also consumes any expected-selector, expected-region, or reviewed-catalog surfaces introduced by Steps 4A, 6, 7, or 8 because those surfaces must be audited as expectations or summaries, not as evidence by themselves.
6. Step 11 depends on Steps 3, 8, 9, and 10 because claim audit consumes certificate status, artifact review, lane scope, failure-mode audit, and selector/catalog authority checks.
7. Step 12 depends on Steps 3 through 11 because the runbook should describe a real executable contract, not a speculative one.
8. Step 14 depends on Steps 4A, 6, 7, 8, 10, 11, and 12 because rich descriptors must be authorable, lowerable, diagnostic-linked, artifact-visible, and audit-bounded before they can support stronger claim language.
9. Step 15 depends on Step 14 plus Steps 7, 8, 10, 11, and 12 because existing Paper-20 through Paper-24 event/witness evidence must be descriptor-localized, artifact-linked, failure-audited, and claim-audited before it can support P26 event language.

## Appendix B2 - Paper 26B Descriptor Boundary

Paper 26B defines the source-ontology extension that Paper 26 deliberately did not implement directly.

The extension target is:
- versioned `basin_descriptor` and `region_role` records,
- first implemented as an opt-in sidecar,
- later embeddable under `extensions.p26.rich_regions` only after compatibility is proven.

The extension may express:
- basin roles,
- interface roles,
- allowed transport corridors,
- qualitative confinement and curvature intent,
- compatibility classes,
- expected diagnostics,
- non-claims.

The extension may not express:
- solved gradients,
- solved Hessians,
- solved fluxes,
- event counts,
- spark/collapse/transfer success,
- evolved basin assignments.

Paper 26B therefore answers the PyGRC analogy narrowly:
PDE basins may become source-expressive, but they do not become graph nodes and they do not become evidence by being named.

Current implementation status:
- Step 14 is implemented as `rich_basin_source_ontology_implemented_as_non_authoritative_opt_in_sidecar_with_runtime_and_audit_links`.
- Canonical positive and holdout spindle descriptors now compile into descriptor-aware Step-6 reports and Step-7 `rich_region_descriptor_proxies`.
- Step-8 lifecycle summaries link descriptor ids to event-window artifacts as source-precondition links.
- Step-10 and Step-11 audits keep descriptor sidecars from supporting claim language while `source_authority=false`.
- `experiments/configs/p26_descriptor_supported_paper25_envelope_requirement_v1.json` records the stronger Paper-25 envelope required before descriptor-supported collapse, commitment, continuation, or transfer-success language.

## Appendix B3 - Paper 26C Descriptor Event Bridge Boundary

Paper 26C defines the bridge that Paper 26B deliberately does not implement directly.

The extension target is:
- descriptor-localized links to Paper-20 through Paper-24 measured evidence artifacts,
- explicit runtime-code and comparator-scope matching,
- retained-negative linkage,
- predicate packs for candidate event language,
- Step-10 and Step-11 audit gates for bridge overread.

The bridge may say:
- a P20 dt-collapse artifact overlaps a descriptor region,
- a P21 spark-proxy response is localized to a descriptor anchor,
- a P22 normal-form witness occurs inside or near descriptor-defined support,
- a P23 split-validation artifact applies to a descriptor pair,
- a P24 governed-campaign verdict applies to a P26 lane and comparator bundle.

The bridge may not say:
- descriptor names prove events,
- imported P20-P24 paper concepts are evidence without artifact links,
- source geometry proves semantic transfer,
- local witness evidence bypasses Paper-25 claim controls,
- current P26B sidecars become claim-ready without a Step-15 bridge audit.

Paper 26C therefore answers the next PyGRC analogy narrowly:
PDE descriptor regions may become runtime-evidence anchors, but existing event/witness machinery must be explicitly localized and audited before stronger event words are available.

Current implementation status:
- Step 15 is implemented as `descriptor_event_bridge_implemented_as_non_promoting_adapter`.
- Canonical positive and holdout bridge fixtures localize current Step-7/8 descriptor evidence to P26B descriptor ids.
- P20-P24 evidence families not attached to the spindle lanes are explicit `placeholder_not_yet_available` records.
- Both canonical bridges remain blocked by `paper25_envelope_missing`.

Step 16 end-to-end verification recorded the initial bridge-pipeline status:
- canonical positive spindle: `pass_non_promoting`,
- canonical holdout spindle: `pass_non_promoting`,
- initial final blocker: `paper25_envelope_missing`.

Step 18 then supplied the missing Paper-25 envelope as a same-seed/replicate CUDA panel, but the original spindle mediation seeds remained non-promoting because Appendix-C event/action/split positive evidence was absent.
Step 19 keeps the same fixed detectors and Paper-25 gates but redesigns only the PDE-native seeds toward Route-B two-daughter support geometry.

Paper 26D implements the next bounded PDE-native claim tier:
- `descriptor_localized_topological_phenomenology_support`

Current canonical status:
- `claim_status=supported_non_promoting`
- `paper25_boundary.paper25_envelope_status=missing`
- `claim_readiness_allowed=false`

This tier captures topological organization of runtime field behavior by authored PDE geometry.
It remains below semantic transfer, collapse, commitment, formal spark, basin birth, and PyGRC-equivalent event semantics.

## Appendix B4 - Step 19 Fixed-Detector Seed Redesign Result

Step 19 tests the strongest PDE-favorable interpretation before the retrospective:
maybe the prior negative result was not a structural PDE limitation, but a seed-design mismatch.

The Step-19 boundary is strict:
- no P26-specific event detector,
- no runtime detector change,
- no Appendix-C or Paper-25 gate relaxation,
- no solver extension,
- only PDE-native `LandscapeSpec` geometry is changed.

New seed artifacts:
- positive: `configs/landscapes/p26-step19-routeb-spindle-bifurcation-v1.json`,
- holdout: `configs/landscapes/p26-step19-routeb-spindle-guarded-holdout-v1.json`,
- seed family record: `experiments/configs/p26_step19_fixed_detector_seed_family_v1.json`.

The positive seed changes the target from transfer mediation to a Route-B-like parent support with two daughter supports and a central soft separatrix.
The holdout preserves gross support and confinement while replacing the two-daughter affordance with a guarded single-core structure.

The same-seed/replicate CUDA campaign completed:
- manifest: `outputs/p26/step19-routeb-seed-redesign-campaign-v1/campaign_manifest.json`,
- summary: `experiments/configs/p26_step19_routeb_seed_redesign_campaign_summary_v1.json`,
- review: `experiments/configs/p26_step19_fixed_detector_seed_review_v1.json`,
- run count: `9/9` passed,
- grid: `512x512`, `dx=0.1`, `600` steps,
- event regime label: `routeb_legible_split_support`.

Observed fixed-detector outcome:
- control mean event/action/split fractions: `0.0 / 0.0 / 0.0`,
- positive mean event/action/split fractions: `0.063333 / 0.015556 / 0.015556`,
- holdout mean event/action/split fractions: `0.013333 / 0.007222 / 0.007222`.

Interpretation:
Step 19 validates the seed-redesign hypothesis at a weak but important level.
Richer PDE geometry can make the existing fixed Route-B detector observe candidate event/action/split evidence without adding a P26 detector.
It is still not claim-ready because the retained holdout also produces nonzero candidate fractions and seed `2702` does not discriminate positive against holdout.

Step-10 and Step-11 consumption:
- positive bridge status: `candidate_event_evidence`,
- holdout bridge status: `downgrade_required`,
- Step-10 status: `downgrade_required`,
- Step-11 status: `downgrade_required`,
- Paper-25 envelope status: `present_and_aligned_candidate_evidence_audit_pending`,
- primary blocker: `retained_negative_discrimination_review_pending`.

The result is therefore not the old negative result.
It is a better PDE result with fixed-detector candidate evidence, still blocked from promotion because the retained negative is not clean enough.
The correct next action is either Step-16 e2e refresh with this new non-promoting state or a tighter Step-19 seed variant that reduces holdout leakage without changing detectors.

Step 19.1 defines that tighter variant as a geometry-only discrimination test.
It keeps the fixed detectors, runtime, grid, seed panel, v-guard gate, and Appendix-C flags unchanged.
The only intended change is retained-negative source geometry: remove implicit two-lobe affordances, strengthen a single guarded core, and test whether geometry alone can reduce holdout leakage while preserving the positive candidate evidence.

Step 19.1 result:
- `9/9` CUDA runs passed,
- positive event/action/split means stayed at `0.063333 / 0.015556 / 0.015556`,
- sharpened holdout event/action/split means dropped to `0.002222 / 0.001111 / 0.001111`,
- compared with Step 19, holdout event leakage dropped from `0.013333` to `0.002222`,
- seed `2702` still fails clean discrimination: positive event fraction is `0.0` while holdout is `0.003333`, with action/split tied at `0.0`.

This is the strongest P26 evidence so far for the geometry-only hypothesis:
source geometry alone can materially improve fixed-detector discrimination.
It still does not pass claim readiness because discrimination is not stable across replicates.

Step 19.2 therefore shifts the geometry-only target from holdout cleanup to positive-lane stability.
The seed `2702` failure is primarily a positive-lane failure: candidate structure remains present, but the normal-form fit never becomes admissible (`fit_ok_fraction=0.0`, `mu_positive_fraction=0.0`).
Step 19.2 keeps the sharpened Step-19.1 holdout and tunes only the positive two-daughter geometry to make Route-B legibility less brittle across replicates.

Step 19.2 result:
- the seed-`2702` preflight passed,
- `9/9` full-panel CUDA runs passed,
- positive event/action/split means: `0.045556 / 0.023889 / 0.023889`,
- holdout event/action/split means: `0.002222 / 0.001111 / 0.001111`,
- positive fit/mu means: `0.612022 / 0.559140`,
- all three positive seeds beat holdout on event/action/split fractions,
- seed `2702` positive-vs-holdout deltas are `0.07 / 0.035 / 0.035`.

This resolves the `replicate_discrimination_not_stable` blocker.
The current limitation is no longer fixed-detector geometry discrimination.

The artifact-gate review after Step 19.2 then unblocked the positive spindle lane:
- the positive adequacy certificate now has `certificate_status=pass`,
- the positive event lifecycle has no Step-8 claim-readiness blockers,
- the positive event artifact package now has `artifact_review_status=ready_for_claim_audit`,
- Step-10 reports the positive lane as `pass`,
- Step-11 reports the positive lane as `representation_ready_but_claim_unresolved`,
- Step-16 e2e refresh reports `pass_non_promoting`.

This closes the previous audit/artifact blockers for the positive lane.
It does not promote the result to PyGRC-equivalent event semantics.
The remaining limitation is `candidate_event_evidence_non_promoting`: the PDE run supports stable descriptor-localized fixed-detector candidate evidence, but descriptor names remain preconditions rather than source-authoritative transfer/collapse/spark semantics.

Paper 26E records the broader retrospective and positioning:
`experiments/papers/26E-RetrospectiveAndPositioningForPDE-RCGeometry.md`.
Its central question is what class of RC phenomenology is honestly expressible by fixed-substrate PDE geometry.

## Appendix C - GRC-v3 Rich-v4 to PDE-RC Transfer Map

| Delivery layer | Rich-v4 lesson | PDE-RC analogue |
|---|---|---|
| source semantics | weak/common seeds were not enough for the intended geometry-bearing family semantics | thin landscape specs may be enough for substrate generation but not for collapse/split interpretation |
| lowering | direct translation mattered because enrichment can invent rather than preserve semantics | compiler outputs should preserve declared meaning into diagnostics/artifacts, not only generate `C0` |
| runtime/diagnostics | rich states carried geometry-bearing observables | PDE lanes need effective-measure, curvature, compatibility, and flux/readback diagnostics |
| artifacts | saved telemetry and visualization made the lifecycle inspectable | PDE lanes need time-resolved artifacts and transition visibility |
| closeout status | one honest rich lane changed family status | one honest representation-adequacy lane may matter more than broad thin sweeps |

## Appendix D - Seed Reuse Decision and Sketch Map

Reuse policy:
1. reuse PDE-normalized `PyGRC` seeds directly only as translation-aligned references;
2. reuse rich manual `PyGRC` seeds only as PDE analogue targets, not as drop-in PDE evidence fixtures.

First-wave mapping:
0. control baseline:
   - `configs/landscapes/cell-1.json`
1. positive analogue target:
   - `grcv3-rich-v4-transfer-mediation-probe.seed.yaml`
   - `-> configs/landscapes/p26-spindle-transfer-mediation.json`
2. suppressor comparator target:
   - `grcv3-rich-v4-center-coupling-probe.seed.yaml`
   - `-> configs/landscapes/p26-spindle-center-coupling-blocked.json`
3. deferred second-wave collapse target:
   - `grcv3-rich-collapse-example.seed.yaml`
   - `-> configs/landscapes/p26-branch-ordered-collapse-probe.json`

## Appendix E - Landscape Adequacy Certificate Checklist

Before stronger collapse/split language:

1. source adequacy present.
2. compiled-field adequacy present.
3. geometry-bearing diagnostics present.
4. dynamic observability present.
5. representation-boundary annotations present.
6. claim-control compatibility present.

If any item fails, downgrade the language or treat the lane as representation-insufficient.

## Appendix F - One-Sentence Summary

The PDE-RC project remains PDE-based, but the next step is to upgrade landscape representation so that collapse and split become well-defined observables rather than parameter-dependent visual interpretations.
