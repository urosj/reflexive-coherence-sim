# 25G - Conserved Identity Fixed-Substrate Projection Boundary

Date: 2026-04-16

Companion to:
- `experiments/papers/25-ConservedIdentity-Collapse-SparkFormation.md`
- `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`
- `experiments/papers/25D-ConservedIdentity-AuthorityOrderAndClaimPrecedence.md`
- `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`
- `experiments/papers/25F-ConservedIdentity-ProgramVocabularyAndHistoricalAnnotations.md`

## 1. Role and Non-Role

Role:
- make fixed-substrate projection a stable program-level interpretation boundary;
- define when fixed-grid PDE observations may be used directly;
- define when a representation caution is mandatory.

Non-role:
- does not invalidate prior empirical results;
- does not replace empirical authority with conceptual wording.

## 2. Compact Definitions

- `fixed-substrate projection`: interpreting current PDE outputs as a projection of RC dynamics onto a fixed lattice (`dx` fixed, externally given evaluation sites), not as a final ontological representation of self-constituting RC space.
- `amplitude aggregation on a static lattice`: observed increase/concentration of field amplitude at fixed coordinates in grid-based output.
- `effective-space concentration`: RC-side interpretation where support contracts or densifies in effective space rather than merely piling up over a static substrate.
- `local support contraction`: narrowing/compaction of support organization that can appear numerically as stronger fixed-coordinate intensity.

## 3. Direct-Use vs Caution-Attached Use

Use fixed-grid observations directly when:
1. claims are operational/descriptive (for example row-level execute class, rerun stability, comparator deltas);
2. no inference is made from concentration alone to identity/closure/collapse;
3. interpretation remains inside declared empirical scope.
4. concentration wording remains descriptive (for example "is concentrated at X"), not interpretive (for example "suggests closure/spark/commitment").

Boundary clarification:
1. describing a concentration pattern is allowed;
2. inferring what kind of organization that concentration represents is interpretive and requires the representation-boundary check.

Attach the fixed-substrate projection caution when:
1. concentration at basin bottoms is interpreted as identity-bearing accumulation;
2. local pile-up is interpreted as direct evidence of closure;
3. PDE intensity increase is treated as unambiguous spatial aggregation rather than possible effective-space concentration/support contraction;
4. concentration is used as evidence of spark onset or commitment-sensitive collapse behavior.

## 4. Mandatory Trigger Rule

The warning is mandatory whenever a document makes any of the four interpretations above.

No silent upgrade rule:
1. do not silently reinterpret fixed-grid concentration language as effective-space concentration;
2. if such reinterpretation is attempted, attach the caution and keep the inference explicitly bounded.

Required wording template:
- `Representation caution: this inference is made on fixed-grid PDE outputs and may reflect fixed-substrate projection effects (amplitude aggregation on static coordinates) rather than direct evidence of effective-space aggregation; interpretation is therefore bounded.`

Short wording template (summary/sidebar use):
- `Representation caution (fixed-substrate projection): concentration on the fixed grid is not, by itself, evidence of closure/spark/commitment or effective-space aggregation.`

## 5. Theory-Facing Summary Block

When writing theory-facing PDE summaries, include:
1. one line that current PDE outputs are fixed-substrate projections;
2. one line that concentration alone does not certify continuation/closure;
3. one line preserving empirical authority scope.

Control-layer alignment:
1. this boundary is equivalent to the representation-boundary requirement in `25C` Section 7;
2. in evidence tagging, this warning is `EC4 representation_caution` per `25E`.

## 6. Current Inheritance Surface

This boundary is inherited by:
- `experiments/papers/24H-CoherenceLoops-DiscoveryGuide.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `README.md`
- `experiments/README.md`

## 7. Wording Softening Audit (Current)

Active docs with potential concentration-language risk were reviewed and bounded:
1. `README.md` scope/caveat section now carries explicit fixed-substrate projection note;
2. `experiments/README.md` Paper-25 summary now carries a representation-caution block;
3. `24H` and `24C` now route stronger interpretation through this boundary note.

No historical papers were retrofitted; historical wording remains intact and is handled by annotation discipline (`25F`).

## 8. Boundary Test Examples (Classification Check)

Allowed direct-use example (descriptive):
- `Across reruns, this lane remains 2/2 execute-competent and shows higher fixed-grid concentration near the basin floor than its comparator.`
- Why allowed: execute class/rerun statement is empirical; concentration is descriptive only and does not infer identity/closure/spark/commitment.

Mandatory-caution example (interpretive):
- `The basin-bottom concentration suggests spark onset and commitment-sensitive collapse behavior in this lane.`
- Why caution is mandatory: concentration is being used as evidence for stronger interpretive claims (spark/commitment); attach the fixed-substrate projection warning and keep inference bounded.
