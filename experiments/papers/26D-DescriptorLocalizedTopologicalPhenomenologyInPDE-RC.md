# Paper 26D - Descriptor-Localized Topological Phenomenology in PDE-RC

Date: 2026-05-04

Companion to:
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/21-Sparks-GapAndPlan.md`
- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/23-BasinSplitValidation-GapAndPlan.md`
- `experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`
- `experiments/papers/25D-ConservedIdentity-AuthorityOrderAndClaimPrecedence.md`
- `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`
- `experiments/papers/25G-ConservedIdentity-FixedSubstrateProjectionBoundary.md`
- `experiments/papers/25J-ConservedIdentity-CollapseAsCommitment-FormalizationNote.md`
- `experiments/papers/25M-ConservedIdentity-ClosureFunctional-PreSpec.md`
- `experiments/papers/25O-ConservedIdentity-CounterexamplePreservationLock.md`
- `experiments/papers/26-LandscapeRepresentationInPDE-RC.md`
- `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`
- `experiments/papers/26B-RichBasinRegionDescriptorsInPDE-RC.md`
- `experiments/papers/26C-DescriptorAwareEventEvidenceBridgeInPDE-RC.md`

Possible subtitle:

**A PDE-Native Claim Tier Below PyGRC-Style Semantic Events**

## Working Role of the Paper

Paper 26D defines an intermediate claim tier for PDE-RC:

```text
descriptor_localized_topological_phenomenology_support
```

This tier is stronger than descriptor-localized observation.
It is weaker than semantic transfer, collapse, commitment, spark, or PyGRC-equivalent event semantics.

The paper exists because the P26 stack now has enough structure to say something meaningful about PDE-native topology:
- P26B defines rich source descriptors for basins, ridges, valleys, corridors, guards, clamps, reservoirs, shells, and routing cores.
- P26C binds those descriptor ids to measured runtime artifacts and makes unavailable P20-P24 evidence explicit.
- Step 16 verifies the current canonical spindle pipeline end to end as `pass_non_promoting`.

The correct next question is not whether PDE-RC has reached PyGRC event semantics.
It has not.

The correct next question is:

> Can the current P26 stack support a bounded claim that authored PDE geometry organizes runtime field behavior into descriptor-localized topological phenomenology?

## 1. Motivation

PyGRC can compose semantic nodes and transitions directly.
PDE-RC composes fields, gradients, curvature, support, flux, ridges, valleys, and boundary effects.

That difference matters.
It would be overclaiming to say the current PDE spindle lanes prove:
- semantic transfer,
- collapse,
- commitment,
- spark,
- PyGRC-equivalent node events.

But it is too weak to say they are only arbitrary field motion.

The P26 spindle lanes now carry:
- authored multi-basin geometry,
- rich descriptor sidecars,
- descriptor-aware compiled-field reports,
- descriptor-aware runtime diagnostics,
- event-window and field-dump artifacts,
- retained-negative comparison,
- Step-10/11 audit gates,
- Step-15 descriptor event bridges,
- Step-16 e2e verification.

That supports a PDE-native middle claim:

```text
runtime support, flux, curvature, and transition-window patterns are organized by authored topological geometry and are localized to declared descriptor regions.
```

This is a positive PDE-native topological/phenomenological classification.
It says that the PDE field behavior is organized by topology-bearing geometry and that the observed organization can be localized to declared basin, ridge, valley, corridor, clamp, guard, and reservoir descriptors.

It is not a PyGRC-equivalent classification.
PyGRC classifies explicit semantic graph events over rich node/edge objects.
PDE-RC Step 17 classifies continuous-field phenomenology organized by authored geometry.
The result is therefore topological and phenomenological in the PDE-native sense, but not topological as discrete semantic graph event semantics.

## 2. Claim Tier

New tier:

```text
descriptor_localized_topological_phenomenology_support
```

Allowed language:

```text
The P26 spindle lanes exhibit descriptor-localized topological phenomenology: runtime support, flux, curvature, and transition-window patterns are organized by authored basin/ridge/valley geometry and differ under retained-negative comparison.
```

Shorter allowed wording:

```text
descriptor-localized topological phenomenology is supported in the current P26 spindle lanes.
```

Forbidden wording:
- semantic transfer succeeded,
- collapse occurred,
- commitment occurred,
- formal spark occurred,
- basin birth was certified,
- PyGRC-equivalent graph event semantics were achieved,
- descriptor names prove runtime events.

## 3. Position in the Claim Ladder

The tier sits above:
- `descriptor_localized_observation`,
- `descriptor_localization_only`,
- `candidate_event_evidence` when missing topology/contrast predicates.

The tier sits below:
- `candidate_continuation_support`,
- `bounded_claim_ready`,
- collapse or commitment language,
- semantic-transfer success,
- PyGRC-equivalent event semantics.

Paper-25 controls remain authoritative.
`descriptor_localized_topological_phenomenology_support` does not satisfy the Paper-25 envelope required for collapse, commitment, or semantic transfer.

The important distinction is:
- Step 17 supports the PDE-native classification that topology-bearing geometry organizes measured field behavior.
- Step 17 does not support the stronger claim that a semantic transfer, collapse, commitment, formal spark, basin birth, or PyGRC-equivalent event occurred.

## 4. Required Evidence

Minimum evidence for the tier:
- Step-14 descriptor sidecar exists and validates,
- Step-15 bridge exists and validates,
- Step-16 e2e verification is `pass_non_promoting`,
- Step-7 descriptor-aware runtime diagnostics include descriptor-region proxies,
- Step-8 event-window or field-dump artifacts resolve,
- retained-negative comparison is attached in the same canonical comparator bundle,
- unavailable P20-P24 evidence families are explicit placeholders or out of scope,
- Step-10 and Step-11 block stronger claim overread,
- final blocker summary includes `paper25_envelope_missing`.

Recommended topology-bearing predicates:
- descriptor-region support is measurable,
- inlet/outlet or corridor flux/readback is measurable or explicitly bounded,
- clamp/guard/ridge support is measurable,
- transition window exists,
- positive and holdout lanes differ in descriptor-localized geometry or runtime pattern,
- no source-result smuggling is present,
- no descriptor expectation failure is hidden.

## 5. Implemented Artifact

The implementation adds:

```text
p26_topological_phenomenology_claim_tier_v1
```

The canonical artifact is bundle-scoped because the claim depends on positive/holdout retained-negative contrast.

Implemented files:
- `experiments/schemas/p26/p26_topological_phenomenology_claim_tier_schema_v1.json`
- `experiments/scripts/p26_topological_phenomenology_claim_tier_contract.py`
- `experiments/configs/p26_topological_phenomenology_claim_tier_minimum_v1.json`
- `experiments/configs/p26_topological_phenomenology_claim_tier_canonical_spindle_v1.json`
- `tests/test_p26_topological_phenomenology_claim_tier_contract.py`

Required fields:
- `schema_id`
- `schema_version`
- `paper_id`
- `claim_tier_id`
- `generated_at_utc`
- `bundle_id`
- `source_bundle_id`
- `matched_comparator_bundle_id`
- `runtime_code_surface`
- `diagnostic_pack_version`
- `claim_tier`
- `claim_status`
- `allowed_claim_wording`
- `blocked_claim_wording`
- `lane_evidence`
- `topology_bearing_predicates`
- `retained_negative_ref`
- `paper25_boundary`
- `final_blocker_summary`
- `interpretation_boundary`

Recommended `claim_status` enum:
- `supported_non_promoting`
- `blocked_missing_descriptor_localization`
- `blocked_missing_runtime_diagnostics`
- `blocked_missing_retained_negative`
- `blocked_descriptor_expectation_not_met`
- `blocked_claim_overread`

Expected first canonical status:

```text
supported_non_promoting
```

Current canonical status:

```text
claim_status=supported_non_promoting
paper25_boundary.paper25_envelope_status=missing
paper25_boundary.claim_readiness_allowed=false
```

## 6. Audit Rules

Step 17 should not weaken Step-10 or Step-11.
It should add a bounded allowed-claim tier that Step-11 can reference without crossing into Paper-25 collapse/commitment language.

Audit rule:

```text
descriptor_localized_topological_phenomenology_support is allowed only when Step-16 is pass_non_promoting and Paper-25 stronger envelope remains explicitly blocking stronger language.
```

If a record tries to use this tier to claim semantic transfer, collapse, commitment, or PyGRC-equivalent events, the audit must fail with `blocked_claim_overread`.

## 7. Relationship to PyGRC

Paper 26D does not claim PDE-RC has caught up to PyGRC.

PyGRC has semantic graph objects.
PDE-RC has continuous field topology.

The PDE-native endpoint for the current P26 stack is therefore:

```text
descriptor-localized topological organization of field behavior
```

not:

```text
discrete semantic graph event equivalence
```

That is a meaningful result for PDEs.
It should be evaluated on PDE-native terms.

## 8. Acceptance Criteria

Paper 26D is implemented only when:
- the claim-tier schema exists,
- the validator blocks overclaiming,
- the canonical positive/holdout spindle bundle has a claim-tier fixture,
- Step-11 can consume or reference the tier without making the lane claim-ready,
- the policy bundle records the current status,
- the runbook explains the allowed and blocked wording.

Expected implementation status:

```text
descriptor_localized_topological_phenomenology_supported_non_promoting
```

## 9. Non-Claims

Paper 26D does not claim:
- semantic transfer,
- collapse,
- commitment,
- formal spark,
- basin birth,
- PyGRC-equivalent event semantics,
- claim-readiness under Paper-25 commitment gates.

It claims only that the current P26 stack can support a bounded PDE-native topological phenomenology tier when descriptor-localized runtime evidence and retained-negative comparison are present.

## 10. Next Step and Retrospective Target

The next operational step is not another descriptor extension.
It is a Paper-25 envelope upgrade for descriptor-supported lanes.

The first Step-18 preflight result was:

```text
envelope_status=blocked_runtime_gate_unavailable
```

The same-seed/replicate CUDA campaign was not launched because `simulation-v22-cuda.py` currently hard-codes `V_GUARD_CLAIM_GATE_ENABLED = False` and exposes no command-line or environment opt-in for that claim gate.
Since Step 18 forbids adding a runtime extension, launching the campaign now would produce exploratory data but not a passable Paper-25 envelope.

Step 18A then added a default-off runtime opt-in:

```text
--v-guard-claim-gate-enabled
```

Step 18A resolved the preflight blocker, and Step 18 then ran the same-seed/replicate CUDA campaign:

```text
outputs/p26/step18-envelope-campaign-v3/campaign_manifest.json
```

The post-campaign Step-18 status is:

```text
envelope_status=present_and_aligned_runtime_evidence_negative
```

The campaign ran `9/9` lane/seed runs successfully at `512x512`, with `v_guard_claim_gate_enabled=true` and Appendix-C event/action/split gates enabled for all runs.
However, the Appendix-C surfaces remained negative for promotion:

```text
event: witness_not_positive on sampled steps
action: fatal_fail_closed
split: failure_code_not_allowed_nonpersistent_candidate
```

This is a useful PDE result.
It says the Step-17 descriptor-localized topological/phenomenological classification survives as bounded, non-promoting PDE-native language, but the stronger Paper-25 commitment/collapse/spark envelope does not pass on the current spindle seeds.

Step-10, Step-11, and Step-16 should now be regenerated with the envelope gap resolved but replaced by the negative Appendix-C evidence blocker.
The correct outcome is still non-promoting, not semantic overclaiming.

After that result, Paper 26 should close with a retrospective across Papers 20-25.
That retrospective should compare PDE-RC as a diagnostic and field-geometry substrate with graph-native PyGRC structures.
It should explicitly discuss the fixed Euclidean `dx` limitation of PDE grids and the comparative advantage of graph-native non-Euclidean adjacency, role, and transport relations.
