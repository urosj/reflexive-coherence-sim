# Paper 27B - RC Explorer's Field Manual

Date: 2026-05-10

Version: 27B v1.0

Subtitle:

```text
How to start exploring Reflexive Coherence systems without overclaiming.
```

Companion to:

- `experiments/papers/27-ReflexiveCoherenceObservabilityAndSeedProtocol.md`
- `experiments/papers/27A-ReflexiveCoherenceObservabilityAndSeedProtocol-ImplementationChecklist.md`
- `experiments/README.md`
- `experiments/papers/1A-TheoreticalConstruction.md`
- `experiments/papers/6-ReflexiveGap.md`
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`
- `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`
- `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`
- `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md`

## 1. Role

Paper 27 is the condensed checkpoint.

Paper 27B is the field manual.

It answers the practical newcomer question:

```text
How do I begin exploring an RC system in a way that is rigorous, observable, and honest?
```

The answer is not "look for a spectacular spark" or "make something cell-like."

The answer is:

```text
Build an auditable exploration loop that connects theory, substrate, authored structure, runtime pressure, detector surfaces, retained negatives, failure diagnosis, and bounded claims.
```

## 2. Theory-to-Practice Translation

Theoretical RC concepts are not automatically observable in a simulator. They must be translated into operational probes.

| Theoretical Concept | Practical Meaning | PDE-RC Manifestation | Observable Signature | Experimental Probe |
|---|---|---|---|---|
| Identity basin | A region that persists as a coherent state+geometry regime | Localized support with stable curvature and return behavior | Converging flux, stable support, perturb recovery | Basin card, perturb/return, runtime diagnostics |
| Collapse / choice | Ambiguity resolves into one realized continuation | Multi-attractor pressure resolves into a single dominant trajectory | Flux reorientation, support selection, lost alternatives | Normal-form witness, loop trace, retained alternative |
| Spark | Instability that opens new local structure | Hessian/curvature degeneracy or topology-sensitive support change | dt-drop, new support, split-like detector signal | Spark proxy, normal-form witness, split validation |
| Computational irreducibility | Outcome cannot be shortcut locally | Seed-sensitive divergence and envelope-dependent failure | Different seeds occupy different affordances | Same-seed panels, replicate panels, failure audit |
| Abundance | Coherence does not merely flatten; it proliferates structured possibilities | Gradient/support amplification under conservation constraints | More basins, richer support, no trivial diffusion-only result | Parameter sweeps, envelope pressure tests |
| Reflexive loop | Field and geometry shape each other | Geometry influences field evolution; field occupation validates or rejects geometry | Geometry-looking source may fail if field loading misses it | Source diagnostics plus runtime readback |
| Retained negative | Proof that effect is not substrate noise | Control/holdout designed to remain inactive | Positive behaves differently from retained negative | Same-seed control/positive/holdout panel |

This table is a translation layer, not a claim ladder. A PDE signature may be diagnostic without being a formal RC event.

Terminology note:

Shared RC terms are substrate-specific at the operational level. A PDE-RC `spark` refers to Hessian/curvature degeneracy, topology-sensitive support change, or a dt-drop/spark-proxy signature under a declared runtime envelope. A PyGRC spark may be graph-native event composition. Always declare substrate, detector surface, and claim ceiling when using words such as `identity`, `collapse`, `choice`, `spark`, or `transfer`.

## 3. Minimal Glossary

`Reflexive gap`

The mismatch between what the theoretical RC system requires and what a concrete simulator actually implements. In PDE-RC, the main gap is that the simulation lives on a fixed Euclidean substrate while RC theory requires an evolving coherence-defined geometry/operator structure.

`Runtime envelope`

The pressure regime applied during observation. It includes solver version, grid, run length, closure mode, domain mode, homeostasis, adaptive interval, detector flags, and policy gates.

`Detector surface`

The measurement lens used to classify behavior. Examples: basin card, perturb/return, spark proxy, normal-form witness, split validation, readback/flux summary.

`Retained negative`

A control or holdout that should not show the target phenomenon. It asks: "what if this was just diffusion, numerical artifact, or generic substrate behavior?"

`Functional geometry`

PDE geometry engineered for what it does under pressure, not what it resembles visually. A stable cell-like PDE object needs pressure absorption, buffers, membranes, damping pockets, and subthreshold affordances, not just a shape that looks like a cell.

`Claim ceiling`

The strongest language allowed by the evidence. A result may be real but still only diagnostic or candidate-level.

`Useful failure`

A failed or negative run that narrows the boundary map. It is useful when it identifies whether the failure came from seed initialization, loading, geometry, detector mismatch, runtime envelope, or comparator design.

Operational rule:

Do not borrow claim language across substrates without restating the operational definition. PDE-RC results can support continuous-field candidate phenomenology; PyGRC results can support graph-native composition. They are comparable only after the substrate and detector surface are declared.

## 4. Four-Phase Exploration Roadmap

### Phase 1 - Substrate Calibration

Goal:

```text
Verify that the substrate is stable enough to observe anything.
```

Do:

- run simple baseline seeds,
- check coherence conservation and numerical validity,
- confirm uniform or zero-gradient seeds do not invent target structure,
- record solver, grid, runtime flags, and detector flags,
- establish what "nothing interesting" looks like.

Resource and compute reality:

Exploration requires traces, not only final screenshots or final scalar summaries. Plan for seed panels, retained negatives, envelope stress tests, and reruns when failures expose a boundary. Shortcuts reduce auditability; allocate compute for the trace you need to defend.

Do not:

- claim phenomenology from a single interesting run,
- tune detectors after seeing the result,
- skip controls because the target run looks obvious.

Output:

```text
calibrated substrate + baseline artifact + no-spurious-structure note
```

### Phase 2 - Phenomenology Mapping

Goal:

```text
Find what the substrate can express under low-complexity authored structure.
```

Do:

- introduce one authored source structure at a time,
- track basin support, curvature, flux, and readback,
- run perturb/return if identity-like persistence is suspected,
- use detector surfaces as probes, not proof,
- preserve early failures.

Do not:

- equate visual structure with identity,
- call a split/collapse/spark before claim gates allow it,
- treat one seed as representative.

Output:

```text
phenomenology map + detector sensitivity notes + retained negative
```

### Phase 3 - Boundary and Pressure Testing

Goal:

```text
Find whether the observed structure survives pressure.
```

Pressure can mean:

- seed changes,
- loading perturbations,
- adaptive domain,
- homeostasis,
- longer runs,
- comparator/holdout changes,
- retained-negative stress.

Do:

- run same-seed panels,
- run replicate seed panels,
- test runtime envelopes,
- record where structures absorb, deform, fracture, leak, or disappear,
- treat dt-drop/spark as instability diagnostics when the target is stable structure.

Output:

```text
boundary map + robustness envelope + failure taxonomy
```

### Phase 4 - Claim Governance and Iteration

Goal:

```text
Classify the evidence and decide the next revision.
```

Do:

- classify evidence as diagnostic, candidate, strong candidate, accepted, rejected, or needs rerun,
- enforce claim ceilings,
- preserve retained negatives and counterexamples,
- revise source structure based on a mechanism hypothesis,
- rerun without changing detectors unless explicitly versioned.

Pause or stop exploring when:

- the declared claim ceiling has been reached,
- the relevant failure surfaces have been mapped across seeds and envelopes,
- retained negatives or controls keep leaking after mechanism-guided revisions,
- the substrate limitation is the result,
- further tuning would only optimize a detector rather than clarify the mechanism.

Output:

```text
evidence class + claim ceiling + next mechanism hypothesis
```

## 5. Claim Promotion Flow

Use this ladder conservatively.

```text
diagnostic -> candidate -> strong_candidate -> accepted
```

`diagnostic`

Allowed when:

- a detector surface changes,
- a plausible structure appears,
- runtime telemetry is valid,
- but controls, seed panels, or retained negatives are incomplete.

`candidate`

Allowed when:

- target behavior appears in a declared detector,
- the detector was fixed before the run,
- at least one retained negative is present,
- the result is reproducible enough to reject obvious artifact.

`strong_candidate`

Allowed when:

- at least three seeds or declared replicates support the pattern,
- retained negatives remain clean,
- perturbation or pressure tests do not destroy the interpretation,
- failure surfaces are documented.

`accepted`

Allowed only when:

- the relevant Paper-25/Paper-27 claim gate is satisfied,
- counterexamples are preserved and bounded,
- evidence families are attached,
- the claim wording is no stronger than the evidence class.

Default rule:

```text
If in doubt, downgrade the claim and keep the artifact.
```

## 6. Observation Record Template

Use this before running an experiment.

```text
Observation ID:

Target phenomenon:

Substrate:
  PDE-RC / PyGRC / comparison / other

Authored source:
  geometry / graph / descriptor / initialization / runtime envelope

Runtime envelope:
  solver:
  grid:
  steps:
  domain mode:
  homeostasis:
  detector flags:
  claim gates:

Detector surface:
  basin card / perturb-return / spark proxy / normal-form witness / split validation / readback / other

Retained negative:

Seeds:

Loading or perturbation scope:

Expected useful failure:

Claim ceiling before run:

Promotion rule:

Downgrade rule:
```

Filled minimal example:

```text
Observation ID: EXP-27B-001

Target phenomenon:
  stable identity-like basin under mild adaptive pressure

Substrate:
  PDE-RC, fixed Euclidean grid, conservative solver

Authored source:
  single smooth Gaussian basin plus soft boundary

Runtime envelope:
  solver: simulation-v22-cuda
  grid: 128x128
  steps: 5000
  domain mode: fixed baseline, adaptive-domain pressure rerun
  homeostasis: off
  detector flags: basin card + perturb/return
  claim gates: Paper-25/Paper-27 candidate ceiling

Detector surface:
  basin card + perturb-return + readback/flux summary

Retained negative:
  uniform field under same runtime envelope

Seeds:
  3

Loading or perturbation scope:
  same authored geometry, same seed panel, mild perturb/return only

Expected useful failure:
  basin leaks under adaptive pressure or retained negative activates

Claim ceiling before run:
  candidate

Promotion rule:
  all seeds preserve basin support and retained negative remains clean

Downgrade rule:
  retained-negative activation, detector-only signal, or seed-specific instability
```

## 7. Minimum Viable Experiment Checklist

Before claiming any phenomenon:

- [ ] Declare the target phenomenon before the run.
- [ ] Declare substrate and runtime envelope.
- [ ] Fix detectors and claim ceiling before inspecting results.
- [ ] Include at least one retained negative or control.
- [ ] Use same-seed comparison when possible.
- [ ] Record failure surfaces if the target dissolves or leaks.
- [ ] Classify evidence; do not jump directly from visual behavior to claim language.

Minimum viable result:

```text
valid run + fixed detector + retained negative + explicit claim ceiling + useful interpretation
```

## 8. Failure Taxonomy

`seed_initialization_failure`

The target appears or disappears depending on random seed.

Revision strategy:

- run replicate panel,
- inspect which support/curvature surface differs,
- avoid one-seed repairs.

`loading_mismatch`

The source geometry is plausible, but the initialized field does not occupy it correctly.

Revision strategy:

- adjust mass/loading,
- inspect support occupancy,
- do not change geometry first unless loading is ruled out.

`geometry_functional_misalignment`

The geometry looks semantically right but performs the wrong pressure role.

Revision strategy:

- translate semantic parts into pressure roles,
- add buffers, damping pockets, compliance, or subthreshold affordances.

`detector_insensitivity`

The phenomenon may exist but the detector does not see it.

Revision strategy:

- do not retune detector post hoc,
- add diagnostic-only sidecar,
- version a new detector only as a new experiment.

`runtime_envelope_overload`

The structure collapses, leaks, or fractures only under pressure.

Revision strategy:

- distinguish useful pressure response from failure,
- compare fixed/adaptive/homeostatic envelopes,
- record robustness envelope.

`retained_negative_leakage`

Control or holdout shows the target signature.

Revision strategy:

- downgrade immediately,
- redesign retained negative or target geometry,
- do not promote from positive-only evidence.

## 9. Computational Irreducibility as Experimental Discipline

If collapse/continuation outcomes are computationally irreducible, exploration cannot rely on shortcut reasoning.

Practical rules:

- no shortcut runs for claim evidence,
- reduced-order proxies are diagnostic only,
- seed panels are mandatory for structural claims,
- failures are data,
- retained negatives are mandatory for discrimination,
- claim ceilings protect the project from overreading local evidence as global proof.

This is why the project records long traces instead of only final results.

The path matters because the path is the evidence.

## 10. Worked First Experiment

This example is intentionally modest.

Target:

```text
Observe a stable identity-like basin under mild runtime pressure.
```

Step 1: Declare intention.

```text
I want to observe whether a simple authored support can remain stable under mild adaptive-domain pressure.
```

Step 2: Choose substrate.

```text
PDE-RC, fixed Euclidean grid, conservative runtime, no graph semantics.
```

Step 3: Author source.

```text
Single smooth basin with soft boundary.
No explicit split, no spark target, no semantic transfer.
```

Step 4: Declare detector.

```text
basin card + perturb/return + readback/flux summary
```

Step 5: Declare retained negative.

```text
uniform field or structurally mismatched basin with same runtime envelope
```

Step 6: Run baseline.

```text
fixed domain, three seeds, same grid and steps
```

Step 7: Run pressure envelope.

```text
adaptive domain or homeostasis, same seeds
```

Step 8: Interpret.

Possible outcomes:

- stable in baseline and pressure:
  - candidate stable structure,
- stable in baseline but leaks under pressure:
  - envelope boundary discovered,
- target and retained negative both activate:
  - downgrade; detector or retained negative is insufficient,
- dt-drop/spark appears:
  - instability observed, not stable-cell success.

Step 9: Claim boundary.

Allowed:

```text
candidate identity-like basin under declared envelope
```

Not allowed:

```text
formal identity, collapse, spark, semantic transfer, graph-equivalent event
```

Step 10: Next revision.

If unstable:

```text
diagnose whether the failure is loading, geometry role, detector, or runtime envelope.
```

Do not revise by visual plausibility alone.

## 11. How This Mirrors 26G and 26H

Paper 26G showed that abstract cell sketches were not enough. They had to be translated into pressure-functional geometry.

Paper 26H showed that promoted stable cells survive fast adaptive-domain and homeostatic pressure across seeds.

The first-experiment pattern above is the small version of that mature trace:

```text
author -> pressure -> observe -> retain negative -> classify -> revise
```

That is how to explore RC systems without confusing exploration with proof.

## 12. Status

Paper 27B is a guide, not a new claim surface.

It should be used before starting Papers 28+ or any new RC experiment family. A future Paper-28 proposal is well formed only if it can pass the Paper-27B Minimum Viable Experiment Checklist or explicitly explains why a different checklist is needed.

If future work needs machine-readable observation records, the next step is to create a `27B` template artifact. Until then, this manual is documentation-only.

Implementation note:

Paper 27A tracks whether this manual remains documentation-only or becomes a versioned template/schema/policy artifact. Real filled observation records should be archived with the experiment family that produced them, not retroactively inserted into this manual.
