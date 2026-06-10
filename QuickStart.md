# Quick Start (Current 30/31 Workflow)

This guide replaces the old v16 read-back-first quickstart.
For historical context, see `QuickStart-LEGACY.md`.

## 1) Use This Entry Path

1. Read `experiments/README.md` for the full paper arc.
2. Read `experiments/papers/27-ReflexiveCoherenceObservabilityAndSeedProtocol.md` for the current methodological checkpoint.
3. Read `experiments/papers/27B-RCExplorersFieldManual.md` before designing or interpreting a new experiment.
4. Read `experiments/papers/27C-RCAgentOperationsCompanion.md` when using an AI agent to answer, reproduce, audit, or hand off work.
5. Read `experiments/papers/30-CoherenceEcologyAndLandscapeSurvivabilityInPDE-RC.md` and `experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md` for the current PDE-RC coherence-ecology method.
6. Read `experiments/papers/30I-NaturalizationOfProbedCapacityInPDE-RC.md` before treating a probe-supported effect as native.
7. Read `experiments/papers/31-AdaptiveVoxelSubstrateForPDE-RC.md` and `experiments/papers/31A-AdaptiveVoxelSubstrateForPDE-RC-ImplementationChecklist.md` for the adaptive voxel substrate bridge and closure.
8. Read `experiments/papers/26E-RetrospectiveAndPositioningForPDE-RCGeometry.md` for the PDE-RC positioning that underlies the later arcs.
9. Read `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md` and `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md` for the mature PDE geometry results.
10. Use `experiments/papers/25P-ConservedIdentity-UsageGuide.md` before writing stronger claim language.
11. Read `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md` and `experiments/papers/29-LearningAsGeometricAftereffectInPDE-RC.md` for the first post-27 diagnostic ladders.

## 2) Know the Stack You Are Running

- Paper 22: witness-import baseline and lineage lock.
- Paper 23: observer ladder (`P1`..`P1f`) and topology/morphology audit.
- Paper 24 family: governed discovery, system-properties mapping, predictors, and explorer guide.
- Paper 25 family: conceptual paper + control layer + realization companions.
- Paper 26 family: PDE-RC representation adequacy, descriptor-localized diagnostics, functional geometry engineering, stable cell aliases, and envelope comparison.
- Paper 27 family: observability protocol, human explorer field manual, and AI-agent operations companion.
- Paper 28 family: diagnostic experience proxy as flux-curvature alignment in PDE-RC.
- Paper 29 family: learning as geometric aftereffect, C-initialized replay, and replay-boundary discipline.
- Paper 30 family: coherence ecology, observation-driven classification, split/polarity ladders, naturalization/proxy-trap lessons, and the v23 scalar-pair feedback extension.
- Paper 31 family: adaptive voxel substrate bridge, support-capacity comparisons, and handoff from voxel diagnostics to LGRC for full-capacity RC dynamics.

Current orientation:

- Use `27` to understand the project as an observability and seed-construction method.
- Use `27B` to design bounded experiments.
- Use `27C` to keep AI-agent help provenance-safe and claim-bounded.
- Use `26G/26H` as the current mature PDE-RC example.
- Use `28` when the question is whether a geometry was actually used by the field.
- Use `29` when the question is whether prior engagement leaves a geometric aftereffect, not cognitive learning.
- Use `30/30G/30I` when the system should be observed and classified before prediction, or when a probed capacity might be mistaken for native expression.
- Use `31/31A` when the question is whether adaptive local support capacity changes carrier relations relative to matched fixed-dx controls.
- Use `25*` as the claim-governance layer.

Current substrate boundary:

- `simulation-v22-cuda.py` is frozen for existing P24-P30 evidence.
- `simulation-v23-cuda.py` is a backward-compatible v22 fork for opt-in scalar-pair feedback diagnostics.
- `simulation-voxel-v1.py` through `simulation-voxel-v8.py` are Paper-31 CPU/reference finite-volume substrate-capacity prototypes, not CUDA lanes and not the final RC runtime.
- Fixed-dx PDE remains the baseline field substrate; adaptive voxels are a substrate-capacity witness/diagnostic bridge; LGRC is the intended line for full RC organism dynamics.

Paper-25 companion index (current):
1. `experiments/papers/25-ConservedIdentity-Collapse-SparkFormation.md`
2. `experiments/papers/25A-ConservedIdentity-Collapse-SparkFormation-ImplementationChecklist.md`
3. `experiments/papers/25B-ConservedIdentity-WhyRCsimMatters.md`
4. `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`
5. `experiments/papers/25D-ConservedIdentity-AuthorityOrderAndClaimPrecedence.md`
6. `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`
7. `experiments/papers/25F-ConservedIdentity-ProgramVocabularyAndHistoricalAnnotations.md`
8. `experiments/papers/25G-ConservedIdentity-FixedSubstrateProjectionBoundary.md`
9. `experiments/papers/25H-ConservedIdentity-WorkedExampleSet.md`
10. `experiments/papers/25I-ConservedIdentity-24InterpretedThrough25.md`
11. `experiments/papers/25J-ConservedIdentity-CollapseAsCommitment-FormalizationNote.md`
12. `experiments/papers/25K-ConservedIdentity-SparkHierarchyReferenceCard.md`
13. `experiments/papers/25L-ConservedIdentity-MorseToHessian-ComparisonNote.md`
14. `experiments/papers/25M-ConservedIdentity-ClosureFunctional-PreSpec.md`
15. `experiments/papers/25N-ConservedIdentity-TheoryDeepeningBridge.md`
16. `experiments/papers/25O-ConservedIdentity-CounterexamplePreservationLock.md`
17. `experiments/papers/25P-ConservedIdentity-UsageGuide.md`

If you skip this stack context, interpretation drift is likely.

## 3) Authoritative vs Exploratory Runs

- Exploratory/probe runs are useful for diagnostics.
- Authoritative interpretation requires governed campaign-mode outputs.
- Paper-26/Paper-27 interpretation additionally requires a declared substrate, detector surface, retained negative, runtime envelope, claim ceiling, and downgrade rule.
- Stable PDE-RC functional geometry is real evidence, but it is not PyGRC-equivalent semantic transfer, collapse, commitment, or formal spark.
- Paper-30 interpretation starts from observed properties and classes, not from fitting a predicted endpoint.
- Paper-31 interpretation is substrate-capacity evidence only: adaptive support capacity plus declared topology/readback policy mattered in one tested support-ecology class, but voxels are not promoted as the final RC substrate.

Default execution entry point:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --help
```

## 4) Minimal Session Checklist

1. Start from one explicit question: robustness, boundary, comparator, recovery, holdout, prediction, functional geometry, reproduction, or audit.
2. Declare the 27B minimum viable fields before running:
   - target phenomenon,
   - substrate,
   - runtime envelope,
   - detector surface,
   - retained negative/control,
   - seeds/loading scope,
   - expected useful failure,
   - claim ceiling,
   - promotion/downgrade rule.
3. Keep prepare and execute interpretation separate.
4. Keep lineage/gates explicit in artifacts.
5. For PDE-RC geometry explanations, separate measured outcome, recorded design intent, inferred mechanism, and unsupported speculation.
6. For experience language, keep Paper-28 scope diagnostic: flux-curvature alignment is not subjective experience, agency, semantic transfer, collapse, or spark.
7. For learning language, keep Paper-29 scope diagnostic: geometric aftereffect is not cognitive learning, semantic learning, agency, choice, collapse, spark, or explicit memory.
8. For coherence-ecology work, classify what appeared before predicting the next rung.
9. For naturalization work, do not cultivate the proxy; check whether the system supplies the function with less external support.
10. For voxel work, separate adaptive support capacity, declared topology/readback policy, and LGRC handoff.
11. For theory-facing upgrades, do not broaden by default (`25N`); run the smallest discriminating test first.
12. For stronger language, include claim-relevant positive+counterexample pairing in the same declared scope (`25O`).

Paper-25 language rule:
1. if you use stronger terms such as `continuation class`, `precursor`, `identity spark`, or `commitment`, check:
   - `experiments/papers/25P-ConservedIdentity-UsageGuide.md`,
   - `experiments/papers/24H-CoherenceLoops-DiscoveryGuide.md` Section `11.1`,
   - `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`,
   - `experiments/papers/25D-ConservedIdentity-AuthorityOrderAndClaimPrecedence.md`,
   - `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`,
   - `experiments/papers/25N-ConservedIdentity-TheoryDeepeningBridge.md`,
   - `experiments/papers/25O-ConservedIdentity-CounterexamplePreservationLock.md`.
2. local concentration is not automatically identity, and fixed-grid pile-up may require the fixed-substrate projection caution.
3. for canonical forward vocabulary and historical-usage annotations, use:
   - `experiments/papers/25F-ConservedIdentity-ProgramVocabularyAndHistoricalAnnotations.md`.
4. for canonical worked examples and reuse order, use:
   - `experiments/papers/25H-ConservedIdentity-WorkedExampleSet.md`.
5. discouraged shortcuts in active docs:
   - do not use `identity` when only local support is shown,
   - do not use `spark` for generic instability,
   - do not use `split` for unresolved branch-like deformation,
   - do not use `agency` unless commitment language is explicitly justified and bounded.

## 5) Using This Repo With an LLM

When attaching this project to an LLM, provide:

1. the question type (content answer, artifact navigation, experiment design, reproduction, claim audit, handoff),
2. target scope (paper/step/family/config/output path),
3. artifact roots (exact files or output paths),
4. declared substrate, detector surface, retained negative/control, and claim ceiling when relevant,
5. expected output style (summary, mechanism explanation, reproduction report, audit finding, intervention plan, or handoff).

Prompt templates:

1. “Using 27C, explain why the A10 family achieved stability. Separate measured outcome, recorded design intent, inferred mechanism, and unsupported speculation.”
2. “Using 27B, draft a minimum viable experiment for a new PDE-RC functional geometry seed.”
3. “Using 26G and 26H, summarize the stable cell aliases and their envelope robustness limits.”
4. “Using 25P, state the strongest claim language allowed for this result and which gates remain unmet.”
5. “Reproduce this step without changing detector, envelope, seeds, grid, or retained negative; write outputs under a new run directory.”
6. “Using 28A, inventory whether existing 26G/26H artifacts can support flux-curvature alignment analysis.”
7. “Using 30G, classify what this run expressed before proposing the next transition test.”
8. “Using 30I, decide whether this effect is probe-dependent, partially naturalized, native, or still a proxy-optimization branch.”
9. “Using 31/31A, state whether this result compares fixed-dx support capacity against adaptive voxel support capacity, or only tests a voxel mechanism.”

Boundaries to enforce in prompts:

1. keep prepare and execute interpretations separate,
2. do not pool across families/anchors before tranche-level interpretation,
3. treat proxy readback evidence as quasi-causal prioritization, not causal proof,
4. preserve null/negative/`NA-context` outcomes.
5. for stronger language, pair positives with claim-relevant same-scope counterexamples (`25O`) and keep the counterexample role explicit.
6. do not upgrade diagnostic PDE signals into formal graph-like semantics.
7. do not treat v23 scalar-pair feedback probes as evidence that rewrites frozen v22 results.
8. do not treat adaptive voxels as proof that fixed dx always fails, or as the final RC runtime.
9. do not cite line numbers unless the file and line were inspected.

## 6) First Commands You Likely Need

```bash
# Read project arc and paper map
sed -n '1,140p' experiments/README.md

# Inspect current Paper-26 and Paper-27 docs
ls -1 experiments/papers/26*.md
ls -1 experiments/papers/27*.md
ls -1 experiments/papers/28*.md
ls -1 experiments/papers/29*.md
ls -1 experiments/papers/30*.md
ls -1 experiments/papers/31*.md

# Inspect current PDE and voxel runtime help
./venv/bin/python simulations/active/simulation-v22-cuda.py --help
./venv/bin/python simulations/active/simulation-v23-cuda.py --help
./venv/bin/python simulations/active/simulation-voxel-v8.py --help

# Validate legacy governed-campaign workflow options if working in the 24-family lane
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --help
```

## 7) Where to Go Next

- Current methodological checkpoint: `experiments/papers/27-ReflexiveCoherenceObservabilityAndSeedProtocol.md`
- Human explorer manual: `experiments/papers/27B-RCExplorersFieldManual.md`
- AI-agent operations companion: `experiments/papers/27C-RCAgentOperationsCompanion.md`
- Experience proxy diagnostic program: `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`
- Learning-aftereffect diagnostic program: `experiments/papers/29-LearningAsGeometricAftereffectInPDE-RC.md`
- Coherence ecology and landscape survivability: `experiments/papers/30-CoherenceEcologyAndLandscapeSurvivabilityInPDE-RC.md`
- Observation-driven classifications log: `experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md`
- Naturalization of probed capacity: `experiments/papers/30I-NaturalizationOfProbedCapacityInPDE-RC.md`
- Adaptive voxel substrate bridge: `experiments/papers/31-AdaptiveVoxelSubstrateForPDE-RC.md`
- Adaptive voxel implementation checklist: `experiments/papers/31A-AdaptiveVoxelSubstrateForPDE-RC-ImplementationChecklist.md`
- PDE-RC retrospective and positioning: `experiments/papers/26E-RetrospectiveAndPositioningForPDE-RCGeometry.md`
- Functional geometry tutorial: `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`
- Domain/homeostasis envelope comparison: `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md`
- Theory-deepening routing: `experiments/papers/25N-ConservedIdentity-TheoryDeepeningBridge.md`
- Counterexample lock: `experiments/papers/25O-ConservedIdentity-CounterexamplePreservationLock.md`
- Paper-25 usage router: `experiments/papers/25P-ConservedIdentity-UsageGuide.md`
- Historical governed discovery guide: `experiments/papers/24H-CoherenceLoops-DiscoveryGuide.md`
- Historical operator execution details: `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- Full Paper-25 suite index: `experiments/README.md` (`Paper-25 companion docs` section)
