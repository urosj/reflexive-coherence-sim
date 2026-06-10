# Paper 26C - Descriptor-Aware Event Evidence Bridge in PDE-RC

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

Possible subtitle:

**Binding P26 Rich Descriptors to the Existing P20-P24 Event and Witness Stack**

## Working Role of the Paper

Paper 26B made PDE basins and regions source-expressive through opt-in rich descriptor sidecars.

Paper 26C defines the next bridge:

> a descriptor-aware evidence layer that maps P26 descriptor ids to the measured event, witness, split, and governed-campaign machinery already developed in Papers 20 through 24.

This paper should not duplicate the P20-P24 event stack.
It should reuse it with stronger localization, provenance, and claim-boundary rules.

The key correction is:

```text
P26 does not need a new event theory from scratch.
P26 needs a descriptor-to-evidence adapter.
```

## 1. Motivation

Papers 20 through 24 already define measured runtime evidence surfaces:
- Paper 20 defines telemetry-native basin phenomenology, perturb/return evidence, dt-collapse diagnostics, and spark-adjacent non-promotion rules.
- Paper 21 defines spark-proxy sensitivity, Level-A and Level-B support, and separation from formal spark proof.
- Paper 22 defines normal-form and critical-spark witness machinery, daughter prediction ideas, and local witness semantics.
- Paper 23 defines basin-split validation and split claim discipline.
- Paper 24 defines governed campaign contracts, comparator controls, insufficient-evidence gates, replay discipline, and campaign verdicts.

P26B adds source descriptors such as:
- `routing_core`,
- `reservoir`,
- `inlet`,
- `outlet`,
- `upper_clamp`,
- `lower_clamp`,
- `retained_negative_boundary`.

The missing link is not event detection in general.
The missing link is a machine-readable record that says:

```text
this P20-P24 event/witness/campaign artifact applies to this P26 lane,
this descriptor region,
this runtime code surface,
this comparator bundle,
and this claim boundary.
```

## 2. Boundary Rule

P26C bridges evidence.
It does not promote source descriptors into evidence.

Allowed P26C statements:
- a Paper-20 dt-collapse or perturb/return artifact overlaps a descriptor region,
- a Paper-21 spark-proxy response is localized to a descriptor anchor,
- a Paper-22 critical-spark witness is inside or adjacent to a descriptor-defined region,
- a Paper-23 split-validation artifact applies to a descriptor pair or boundary,
- a Paper-24 governed-campaign verdict applies to a P26 lane and comparator bundle,
- a retained negative is scoped to the same descriptor family and claim boundary.

Forbidden P26C statements:
- a descriptor name proves an event,
- source geometry proves semantic transfer,
- a local witness proves formal collapse by itself,
- dt-collapse proves spark by itself,
- campaign success overrides missing descriptor localization,
- imported PyGRC evidence supports PDE claims without same-scope PDE runtime artifacts.

## 3. Proposed Core Artifact

The minimal bridge artifact should be:

```text
p26_descriptor_event_evidence_bridge_v1
```

It should be lane-scoped and descriptor-aware.

Required top-level fields:
- `schema_id`
- `schema_version`
- `paper_id`
- `bridge_id`
- `generated_at_utc`
- `lane_id`
- `source_bundle_id`
- `matched_comparator_bundle_id`
- `runtime_code_surface`
- `diagnostic_pack_version`
- `rich_region_descriptor_ref`
- `compiled_field_adequacy_report_ref`
- `runtime_geometry_diagnostics_package_ref`
- `event_artifact_package_ref`
- `paper20_24_evidence_links`
- `descriptor_event_evidence_records`
- `retained_negative_scope`
- `paper25_claim_boundary`
- `bridge_status`

Recommended `bridge_status` enum:
- `descriptor_localization_only`
- `candidate_event_evidence`
- `descriptor_expectation_mismatch_present`
- `retained_negative_incomplete`
- `paper25_envelope_missing`
- `claim_audit_ready`
- `downgrade_required`

`descriptor_expectation_mismatch_present` means at least one descriptor-declared expected diagnostic was checked and not satisfied by the available runtime/artifact evidence.
This does not invalidate the source descriptor by itself.
It downgrades the bridge record because an authorable expectation failed in this runtime lane.

## 4. Evidence Link Model

Each `paper20_24_evidence_link` should record:
- `source_paper`
- `artifact_ref`
- `artifact_schema_or_contract`
- `evidence_family`
- `availability_status`
- `availability_reason_code`
- `runtime_code_surface`
- `scope_match`
- `descriptor_localization_available`
- `comparator_scope_match`
- `claim_support_allowed`
- `non_claims`

Recommended `evidence_family` enum:
- `p20_dt_collapse`
- `p20_perturb_return`
- `p20_spark_adjacent`
- `p21_spark_proxy_sensitivity`
- `p22_normal_form_witness`
- `p22_daughter_prediction`
- `p23_basin_split_validation`
- `p24_governed_campaign_verdict`
- `p24_comparator_control`
- `p24_insufficient_evidence_gate`

Recommended `availability_status` enum:
- `available`
- `placeholder_not_yet_available`
- `out_of_scope`
- `blocked_scope_mismatch`
- `blocked_runtime_surface_mismatch`
- `blocked_artifact_missing`

Recommended `availability_reason_code` enum:
- `current_spindle_step7_8_only`
- `paper20_artifact_not_attached`
- `paper21_artifact_not_attached`
- `paper22_witness_not_attached`
- `paper23_split_validation_not_attached`
- `paper24_campaign_not_attached`
- `runtime_surface_mismatch`
- `comparator_scope_mismatch`
- `artifact_path_missing`
- `not_required_for_current_bridge_status`

Claim support should default to false.
It may become true only when descriptor localization, runtime surface, comparator scope, retained negative, and Paper-25 envelope gates all pass.

For the current canonical spindle lanes, the first implementation should not imply that all P20-P24 evidence families are available.
The expected first bridge should attach the existing Step-7 descriptor diagnostics, Step-8 lifecycle/artifact packages, retained-negative comparison, and Paper-25 envelope review/requirement.
P20 perturb/return, P21 spark-proxy, P22 normal-form witness, P23 split-validation, and P24 governed-campaign evidence should be marked `placeholder_not_yet_available` unless a concrete artifact path is supplied.

## 5. Descriptor Event Evidence Record

Each `descriptor_event_evidence_record` should bind one candidate event to descriptor ids.

Minimum fields:
- `record_id`
- `candidate_event_type`
- `descriptor_ids`
- `descriptor_roles`
- `event_window_ref`
- `field_dump_refs`
- `telemetry_refs`
- `supporting_evidence_links`
- `required_predicates`
- `failed_or_missing_predicates`
- `retained_negative_ref`
- `claim_ceiling`
- `record_status`
- `interpretation_boundary`

Recommended `candidate_event_type` enum:
- `candidate_spark`
- `candidate_collapse_adjacent`
- `candidate_commitment`
- `candidate_transfer_window`
- `candidate_blocked_transfer`
- `candidate_basin_split`
- `candidate_continuation_support`

Recommended `record_status` enum:
- `localized_observation`
- `candidate_event`
- `blocked_missing_descriptor_localization`
- `blocked_descriptor_expectation_not_met`
- `blocked_missing_retained_negative`
- `blocked_missing_paper25_envelope`
- `blocked_conflicting_evidence`
- `claim_audit_ready`

Recommended descriptor expectation mismatch reason codes:
- `expected_channel_missing`
- `expected_artifact_missing`
- `descriptor_region_not_activated`
- `support_below_threshold`
- `runtime_window_absent`
- `diagnostic_placeholder_only`
- `descriptor_runtime_scope_mismatch`

`blocked_descriptor_expectation_not_met` should be used when a descriptor declares an expected diagnostic, such as `effective_support_by_region`, but the runtime diagnostics or Step-8 artifacts do not satisfy the declared expectation.
This status is bridge-local.
It says the current lane failed to realize the descriptor expectation; it does not say the descriptor was invalid source.

## 6. Predicate Pack

P26C should not use single-scalar promotion.

Each candidate event should be represented as a predicate pack:
- `pre_event_ambiguity_or_instability`
- `descriptor_region_activation`
- `transition_window_detected`
- `post_event_persistence_or_relaxation`
- `matched_holdout_contrast`
- `same_seed_or_replicate_scope`
- `paper25_boundary_pass`

A candidate event may be recorded with missing predicates.
It may not be claim-audit-ready with missing required predicates.

Descriptor expectation checks should be represented as predicate inputs, not silent side conditions.
If a descriptor expectation is checked and fails, the record should carry:
- `record_status = blocked_descriptor_expectation_not_met`,
- one or more descriptor expectation mismatch reason codes,
- the descriptor ids whose expectations failed,
- the diagnostic or artifact refs that were checked,
- an interpretation boundary stating that the failure is runtime-lane evidence, not source invalidation.

## 7. Reuse of Papers 20-24

Paper 20 reuse:
- dt-collapse can be attached as stiffness or collapse-adjacent context only;
- perturb/return can support basin-conditional closure evidence when descriptor-localized;
- spark/tension language still requires switch-edge or stronger witness support.

Paper 21 reuse:
- spark-proxy sensitivity can support spark-sensitive phenomenology;
- it does not certify formal spark or basin birth.

Paper 22 reuse:
- critical-spark witness outputs can support stronger local structural witness records;
- daughter predictions must be tracked against later support separation or split-validation artifacts.

Paper 23 reuse:
- split-validation records can support descriptor-pair or boundary-specific split candidates;
- split claims require the Paper-23 truth gate, not descriptor naming.

Paper 24 reuse:
- governed campaign verdicts can provide comparator and replay discipline;
- insufficient-evidence and rollback decisions must remain first-class negative evidence.

Current spindle availability note:
- The current P26 canonical spindle lanes have Step-7 diagnostics, Step-8 event/lifecycle artifacts, retained-negative comparison, and Paper-25 envelope review/requirement.
- They do not automatically have P20 perturb/return, P21 spark-proxy, P22 critical-spark witness, P23 split-validation, or P24 governed-campaign artifacts.
- Missing families must be represented as `placeholder_not_yet_available` or `out_of_scope`, not omitted in a way that makes the bridge look more complete than it is.

## 8. Step-10 and Step-11 Integration

Step 10 should audit P26C bridge records for:
- source-result smuggling,
- descriptor-overread,
- mismatched runtime code surface,
- missing comparator scope,
- missing retained negative,
- imported evidence overreach,
- Paper-20/21/22/23/24 artifact-status mismatch.

Step 11 should distinguish:
- rich geometry only,
- descriptor-localized observation,
- candidate event evidence,
- claim-audit-ready event evidence,
- claim-ready event language.

No Step-11 claim-ready outcome may cite a P26C record unless:
- all required predicates pass,
- retained negative scope passes,
- Paper-25 envelope passes,
- runtime artifact references are replayable,
- Step-10 bridge audit passes.

## 8.1 Paper-25 Envelope Transition Policy

The bridge must operationalize the transition period where descriptor-localized evidence exists but the stronger Paper-25 envelope is missing.

Recommended `paper25_envelope_status` enum:
- `not_required_for_descriptive_record`
- `missing`
- `partial`
- `pass`
- `failed`

Allowed while `paper25_envelope_status` is `missing` or `partial`:
- attach descriptor-localized observations,
- attach candidate event evidence with `claim_support_allowed=false`,
- attach unavailable P20-P24 families as placeholders,
- emit `paper25_envelope_missing` or `blocked_missing_paper25_envelope`.

Blocked while `paper25_envelope_status` is `missing` or `partial`:
- `claim_audit_ready`,
- claim-ready collapse language,
- claim-ready commitment language,
- claim-ready semantic-transfer language,
- descriptor-supported candidate-continuation support.

Upgrade path when a stronger envelope becomes available:
1. produce same-seed control/positive/holdout runs in the declared P26 scope,
2. attach a seed-replicate or stability panel,
3. attach an explicit closure-functional or ambiguity-to-selection proxy when stronger commitment/collapse language is requested,
4. rebuild Step-7 and Step-8 artifacts where runtime evidence changed,
5. create a new Step-15 bridge artifact rather than mutating historical bridge records,
6. rerun Step-10 bridge audit,
7. rerun Step-11 claim-readiness audit.

Historical bridge records are immutable evidence about their own envelope.
They must not silently upgrade when a later Paper-25 envelope passes.

## 9. Minimum Viable Step 15

The first implementation should be conservative.

Minimum deliverables:
- schema for `p26_descriptor_event_evidence_bridge_v1`,
- validator with fail-closed source/evidence boundary checks,
- one minimum fixture with `descriptor_localization_only`,
- one canonical positive spindle bridge fixture,
- one canonical holdout bridge fixture,
- bridge records linking existing Step-7/8 rich descriptor packages to current P20-P24-compatible evidence families where available,
- placeholder evidence links for unavailable P20-P24 families with explicit reason codes,
- descriptor expectation mismatch handling with `blocked_descriptor_expectation_not_met`,
- Paper-25 envelope transition handling with `paper25_envelope_status`,
- Step-10 audit extension for P26C bridge overread,
- Step-11 audit extension for P26C bridge claim ceilings,
- policy-bundle registration.

The first implementation does not need to make any spindle lane claim-ready.
It should probably remain `paper25_envelope_missing` or `downgrade_required` until same-seed/replicate evidence is available.

## 10. Acceptance Criteria

Paper 26C is implemented only when:
- every bridge record is descriptor-id localized,
- every imported P20-P24 artifact declares scope and runtime-code compatibility,
- unavailable P20-P24 evidence families are explicit placeholders or explicitly out of scope,
- descriptor expectation failures are represented as bridge statuses and reason codes,
- every claim-supporting bridge record has retained-negative scope,
- every stronger event word is gated by Paper-25 controls,
- Step-10 and Step-11 can distinguish descriptor-localized evidence from descriptor-authored expectation.

Correct initial status:

```text
descriptor_event_bridge_defined_not_implemented
```

Expected first implementation status:

```text
descriptor_event_bridge_implemented_as_non_promoting_adapter
```

Current implementation status:

```text
descriptor_event_bridge_implemented_as_non_promoting_adapter
```

The initial implementation provides the schema, validator, minimum fixture, canonical positive/holdout spindle bridge fixtures, Step-10 bridge audit linkage, Step-11 bridge claim-readiness linkage, and policy-bundle registration.
It is intentionally non-promoting: current canonical bridge records are `paper25_envelope_missing`, and unavailable P20-P24 families are explicit `placeholder_not_yet_available` records.

## 11. Non-Claims

Paper 26C does not claim:
- the current spindle runs prove collapse,
- the current spindle runs prove semantic transfer,
- rich descriptors are equivalent to PyGRC nodes,
- P20-P24 evidence automatically transfers to P26 lanes,
- descriptor-localized spark-adjacent behavior is formal spark proof.

The purpose is narrower:

> connect the existing PDE event/witness evidence stack to P26 descriptor-defined regions without losing provenance, comparator scope, or claim boundaries.
