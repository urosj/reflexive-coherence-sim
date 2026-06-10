# 25O - Conserved Identity Counterexample Preservation Lock

Date: 2026-04-16

Companion to:
- `experiments/papers/25-ConservedIdentity-Collapse-SparkFormation.md`
- `experiments/papers/25A-ConservedIdentity-Collapse-SparkFormation-ImplementationChecklist.md`
- `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`
- `experiments/papers/25D-ConservedIdentity-AuthorityOrderAndClaimPrecedence.md`
- `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`
- `experiments/papers/25H-ConservedIdentity-WorkedExampleSet.md`
- `experiments/papers/25J-ConservedIdentity-CollapseAsCommitment-FormalizationNote.md`
- `experiments/papers/25K-ConservedIdentity-SparkHierarchyReferenceCard.md`
- `experiments/papers/25N-ConservedIdentity-TheoryDeepeningBridge.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24H-CoherenceLoops-DiscoveryGuide.md`

## 1. Purpose and Boundary

Purpose:
1. close Step 26 by making retained negatives/holdouts mandatory in Paper-25-style interpretation work;
2. prevent success-only summaries from silently inflating closure/spark/commitment language;
3. preserve non-conversion evidence as first-class theory constraints.

Boundary:
1. this is a governance/interpretation lock (`EC2/EC3`) and not a new empirical authority source;
2. empirical source authority remains in `24D/24F` (`EC1`);
3. claim thresholds and authority order remain governed by `25C/25D/25E`.

## 2. Counterexample Preservation Rule (Mandatory)

For any Paper-25-style interpretation note:
1. include at least one explicit retained counterexample;
2. identify why that counterexample constrains the interpretation;
3. keep counterexample status empirical-first (`EC1`) before bounded interpretation (`EC2/EC3`).
4. use a counterexample that is claim-relevant to the same declared interpretation scope.

Counterexample means:
1. persistent holdout;
2. non-convertible near-neighbor;
3. retained dark/null comparator that blocks universal unlock interpretation.

Declared-scope matching rule:
1. `same declared scope` means the counterexample constrains the same interpretation claim under matched or near-matched context (family/anchor/tuple/policy or explicitly justified close comparator).
2. pairing a positive from one scope with an unrelated negative from distant scope does not satisfy this lock.

Near-neighbor rule:
1. a `non-convertible near-neighbor` must be near with respect to the active discriminant and declared scope;
2. any dark case that is merely nearby in the full panel but irrelevant to the claim is not valid as Step-26 counterexample coverage.

## 3. Mandatory Companion Set for Stronger Language

When stronger language is used (`closure`, `identity spark`, `commitment`, `split-capable`, or strong `continuation class` usage beyond descriptive persistence):
1. include at least one positive/converted case and at least one retained counterexample in the same declared scope;
2. show why the counterexample remains non-converted under matched or near-matched conditions;
3. do not present stronger-language claims from success-only case packs.

Minimum form:
1. `positive case` + `counterexample case` + `scope statement`.
2. `counterexample role`:
   - explicit statement of which stronger inference this counterexample blocks.

## 4. Canonical Counterexample Anchors

Prefer canonical anchors before adding ad hoc negatives:
1. `s6@anchora` persistent holdout (`25H`, `24D S195/S198/S201`, `24F 18.16/19.12/20.13`);
2. retained dark comparators paired with `z2c@anchorb` conversion boundaries (`24D S198/S201`, `24F 19.12/20.13`);
3. any declared-scope negative from canonical set where conversion does not occur.

Use rule:
1. if canonical anchors are not used, provide one-line reason why they are insufficient for the declared discriminant.
2. if canonical anchors are used but do not constrain the same claim, add claim-relevant negatives for that discriminant.

## 5. Success-Only Presentation Prohibition

Do not write:
1. summaries that include only robust positives and recovered boundaries while omitting retained negatives;
2. closure/spark/commitment claims from positive-only examples;
3. language implying that non-conversion cases are "uninformative failures."
4. main interpretive claims that are argued only from positives while counterexamples appear only elsewhere in the same file.

Required replacement:
1. include at least one retained counterexample and interpret it as a theory constraint.
2. keep the counterexample coupled to the same claim it is intended to constrain.

## 6. Reuse Template (Counterexample-Aware)

Use this pattern:
1. `Observed (EC1): <positive/conversion case + source>.`
2. `Observed (EC1): <retained counterexample + source>.`
3. `Interpreted (EC2/EC3 bounded): <what this pair allows>.`
4. `Counterexample role: <which stronger inference is blocked>.`
5. `Boundary: <what this pair does not allow>.`

## 7. Quick Validation Checklist

Before publishing any theory-facing summary:
1. is at least one retained counterexample explicitly present?
2. is the counterexample interpreted as a constraint, not a discarded residual?
3. if stronger language is used, is there a paired positive+counterexample structure?
4. is the counterexample claim-relevant to the same declared scope?
5. does the note avoid success-only selection at claim level (not only document level)?
6. are claim thresholds/authority rules still aligned (`25C/25D/25E`)?

If any item fails:
1. downgrade wording and add counterexample coverage before release.

## 8. False-Compliance Guard Example

Invalid compliance example:
1. positive: `z2c@anchorb` recovered boundary;
2. negative: unrelated persistent dark `s6` case from a different claim scope;
3. issue:
   - this does not constrain the same interpretation claim and fails declared-scope matching.

Valid compliance shape:
1. positive and retained counterexample are matched or near-matched for the same discriminant;
2. counterexample role explicitly states which stronger inference it blocks.

## 9. Non-Claims

This lock does not claim:
1. that any one holdout proves global impossibility;
2. that counterexamples alone settle closure-functional object choice;
3. that counterexample retention replaces discriminating positive tests.
