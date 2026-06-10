# Paper 26F - P20-P24 Evidence Attachment for Descriptor-Localized PDE Events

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
- `experiments/papers/25O-ConservedIdentity-CounterexamplePreservationLock.md`
- `experiments/papers/26-LandscapeRepresentationInPDE-RC.md`
- `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`
- `experiments/papers/26C-DescriptorAwareEventEvidenceBridgeInPDE-RC.md`
- `experiments/papers/26E-RetrospectiveAndPositioningForPDE-RCGeometry.md`

Possible subtitle:

**Replacing Placeholder Bridge Families With Scoped Evidence Records**

## Working Role of the Paper

Paper 26F is the first concrete Phase-2 paper after the Paper-26 retrospective.

It exists because Step 19.2 produced stable, descriptor-localized, retained-negative-discriminated PDE candidate evidence, but the Step-15 bridge still carries `placeholder_p20_p24_evidence_families`.

The goal is not to invent a new event detector.
The goal is to attach or generate scoped evidence-family artifacts from Papers 20 through 24 for the Step-19.2 positive spindle lane.

The immediate target is:

```text
replace placeholder bridge status with explicit evidence-family status.
```

The expected first outcome is still non-promoting.
That is acceptable.

## 1. Starting State

The post-Step19.2 positive lane has:

- stable event/action/split evidence under the fixed Appendix-C detector,
- all three positive seeds beating the retained holdout,
- positive adequacy certificate status `pass`,
- positive event artifact package status `ready_for_claim_audit`,
- Step-10 positive lane audit status `pass`,
- Step-11 positive lane status `representation_ready_but_claim_unresolved`,
- Step-16 e2e status `pass_non_promoting`.

The remaining bridge-level blocker is:

```text
placeholder_p20_p24_evidence_families
```

This blocker does not mean that Step-19.2 failed.
It means the current Step-19.2 evidence has not yet been represented as native P20-P24 evidence-family artifacts.

## 2. Why the Placeholder Gap Exists

The current bridge can represent P20-P24 links, but most links are placeholders because the attached artifacts are P26 campaign/review records rather than native family records.

The gap by family:

| Family | Current state | Required 26F work |
|---|---|---|
| Paper 20 perturb/return | not attached | run or build a scoped perturb/return packet for Step-19.2 geometry |
| Paper 21 spark-proxy sensitivity | not attached | run or build a scoped sensitivity packet, explicitly non-promoting |
| Paper 22 normal-form witness | indirectly represented by Step-19.2 fixed-detector summary | create a native witness-style attachment or declare why unavailable |
| Paper 23 basin/split validation | indirectly represented by event/action/split fractions | create a native split-validation attachment or declare scope mismatch |
| Paper 24 governed campaign/comparator control | partially represented by Step-19.2 same-seed panel | normalize the campaign summary as a Paper-24-style governed evidence artifact if legitimate |

The bridge schema is not the main blocker.
The main blocker is producing or attaching artifacts with matching:

- lane id,
- runtime code surface,
- diagnostic pack version,
- descriptor scope,
- comparator bundle,
- seed/replicate scope,
- retained-negative scope,
- claim boundary.

## 3. Non-Goals

Paper 26F does not:

- add a P26-specific event detector,
- change Appendix-C thresholds,
- change `simulation-v22-cuda.py`,
- relax Paper-25 gates,
- promote descriptor names into event semantics,
- claim semantic transfer, collapse, commitment, formal spark, or PyGRC-equivalent graph events.

Paper 26F is an evidence attachment paper.
It is not a claim promotion paper.

## 4. Evidence Attachment Policy

An artifact can be attached only if it satisfies all required scope fields:

- `lane_id=p26_spindle_transfer_mediation_lane`,
- `runtime_code_surface=simulations/active/simulation-v22-cuda.py`,
- `diagnostic_pack_version=p26_diag_pack_v1`,
- `source_bundle_id=p26_canonical_source_bundle_v1`,
- `matched_comparator_bundle_id=p26_canonical_bundle_v1`,
- descriptor ids are localized to the positive spindle descriptor sidecar,
- retained-negative comparison is preserved when the artifact supports candidate wording.

If an artifact comes from older P20-P24 machinery but does not match these surfaces, it must not be attached as claim-supporting evidence.
It may be attached only as methodological or analogue context.

## 5. Phase 1 - Inventory Existing Attachments

First, inspect existing Step-19.2 and P20-P24 outputs.

Deliverable:

```text
experiments/configs/p26f_p20_p24_attachment_inventory_v1.json
```

Minimum inputs to inspect:

- Step-19.2 campaign summary:
  - `experiments/configs/p26_step19_2_positive_stability_campaign_summary_v1.json`
- Step-19.2 seed review:
  - `experiments/configs/p26_step19_2_positive_stability_seed_review_v1.json`
- Step-19.2 positive/holdout bridge records:
  - `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_step19_2_artifact_unblocked_v1.json`
  - `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_after_step19_2_v1.json`
- positive Step-7/8 artifacts:
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_positive_v1.json`
  - `experiments/configs/p26_event_artifact_package_canonical_positive_after_step19_2_v1.json`
- existing P20-P24 paper-family outputs under:
  - `outputs/p20/`,
  - `outputs/p21/`,
  - `outputs/p22/`,
  - `outputs/p23/`,
  - `outputs/p24/`,
  - plus relevant `experiments/configs/*p20*`, `*p21*`, `*p22*`, `*p23*`, `*p24*` records.

The inventory should classify each evidence family as:

- `attachable_without_rerun`,
- `requires_adapter_record`,
- `requires_new_minimal_run`,
- `scope_mismatch`,
- `not_available`.

P25* is applied only after the P20-P24 family status is known.
It does not discover, generate, or replace P20-P24 evidence.
It supplies the governance layer:

- `25E` classifies the family attachment as `accepted`, `strong_candidate`, `candidate`, `diagnostic`, `superseded`, `rejected`, `needs_rerun`, `not_available`, or `scope_mismatch`;
- `25C` records the maximum allowed claim wording;
- `25D` records authority precedence when family evidence conflicts with claim gates or other families;
- `25O` records same-scope retained-negative linkage;
- `25G` applies fixed-substrate caution for PDE geometry projections;
- `25J` blocks overreading candidate fractions as formal collapse or commitment;
- `25M` identifies missing closure-functional support for stronger claims.

Decision rules:

- `attachable_without_rerun`:
  - artifact already exists,
  - artifact has matching runtime surface or can prove same `simulation-v22-cuda.py` surface,
  - artifact has matching lane/source/comparator scope,
  - artifact has matching or explicitly compatible seed/replicate scope,
  - artifact already declares non-promotion or can inherit it without changing meaning.
- `requires_adapter_record`:
  - artifact source data exists,
  - source data was produced by the Step-19.2 campaign or exact matching runtime scope,
  - native P20-P24 shape is missing,
  - adapter can record provenance without changing detector semantics.
- `requires_new_minimal_run`:
  - no existing source data exists for the family,
  - the family is relevant to current bridge status,
  - the run can be bounded by the Phase-3 minimal panel.
- `scope_mismatch`:
  - artifact exists but mismatches lane id, runtime code, diagnostic pack, comparator bundle, seed scope, or descriptor localization,
  - artifact may still be cited as methodological context but not as attached evidence.
- `not_available`:
  - no artifact and no minimal run is planned in 26F scope,
  - reason code must say whether this is due to missing machinery, out-of-scope family, or deferred campaign cost.

Required inventory record shape:

```json
{
  "family": "p22_normal_form_witness",
  "classification": "requires_adapter_record",
  "candidate_artifact_refs": [],
  "source_data_refs": [
    "experiments/configs/p26_step19_2_positive_stability_campaign_summary_v1.json"
  ],
  "scope_checks": {
    "lane_id_match": true,
    "runtime_code_surface_match": true,
    "diagnostic_pack_match": true,
    "comparator_bundle_match": true,
    "descriptor_scope_match": true,
    "retained_negative_scope_match": true,
    "seed_replicate_scope_match": true
  },
  "p25_evidence_classification": "candidate",
  "p25_evidence_class_basis": "Step-19.2 source data exists but native P22 attachment shape is missing.",
  "p25_claim_ceiling": "candidate_continuation_support_only",
  "fixed_substrate_caution": true,
  "counterexample_ref": "experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_after_step19_2_v1.json",
  "holdout_evidence_classification": "diagnostic",
  "reason_codes": [
    "native_family_shape_missing"
  ],
  "next_action": "build_adapter_record"
}
```

Acceptance:

- every P20-P24 bridge placeholder is accounted for,
- every candidate attachment has explicit scope compatibility,
- every mismatch has a reason code,
- every family has a P25* evidence classification and claim ceiling,
- P25* is recorded as classification/authority governance only, not as evidence generation.

## 6. Phase 2 - Build Adapter Records Where Legitimate

Some Step-19.2 outputs may be legitimately re-expressed as native family evidence.

Likely first adapter records:

- P22-style fixed-detector normal-form witness attachment,
- P23-style split-validation attachment,
- P24-style governed comparator-control attachment.

Deliverables:

```text
experiments/configs/p26f_p22_witness_attachment_step19_2_positive_v1.json
experiments/configs/p26f_p23_split_validation_attachment_step19_2_positive_v1.json
experiments/configs/p26f_p24_governed_campaign_attachment_step19_2_positive_v1.json
```

Shared contract:

```text
experiments/schemas/p26/p26f_evidence_attachment_schema_v1.json
experiments/scripts/p26f_evidence_attachment_contract.py
tests/test_p26f_evidence_attachment_contract.py
```

Acceptance:

- each attachment records exact source artifacts,
- each attachment declares whether it is direct evidence or an adapter record,
- each attachment records `25E` evidence classification,
- each attachment records `25C` allowed claim ceiling,
- each attachment records `25G` fixed-substrate caution,
- each attachment records `25O` retained-negative/counterexample linkage,
- each attachment preserves non-promotion boundaries,
- each attachment validates under a lightweight local contract or documented shape.

Minimum adapter record shape:

```json
{
  "schema_id": "p26f_evidence_attachment_v1",
  "schema_version": "1.0.0",
  "attachment_id": "p26f_p22_witness_attachment_step19_2_positive_v1",
  "evidence_family": "p22_normal_form_witness",
  "attachment_mode": "adapter_record",
  "lane_id": "p26_spindle_transfer_mediation_lane",
  "source_bundle_id": "p26_canonical_source_bundle_v1",
  "matched_comparator_bundle_id": "p26_canonical_bundle_v1",
  "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
  "diagnostic_pack_version": "p26_diag_pack_v1",
  "descriptor_refs": [
    "experiments/configs/p26_rich_region_descriptor_canonical_positive_v1.json"
  ],
  "source_artifact_refs": [
    "experiments/configs/p26_step19_2_positive_stability_campaign_summary_v1.json"
  ],
  "retained_negative_refs": [
    "experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_after_step19_2_v1.json"
  ],
  "evidence_summary": {
    "status": "candidate_support",
    "event_fraction_mean": 0.045556,
    "action_fraction_mean": 0.023889,
    "split_fraction_mean": 0.023889,
    "all_positive_seeds_beat_holdout": true
  },
  "claim_boundary": {
    "claim_support_allowed": false,
    "non_promoting": true,
    "blocked_stronger_terms": [
      "semantic_transfer",
      "collapse",
      "commitment",
      "formal_spark",
      "pygrc_equivalent_graph_event"
    ]
  },
  "scope_compatibility": {
    "all_required_scope_checks_pass": true,
    "reason_codes": []
  }
}
```

Required adapter fields:

- `schema_id`,
- `schema_version`,
- `attachment_id`,
- `evidence_family`,
- `attachment_mode`,
- `lane_id`,
- `source_bundle_id`,
- `matched_comparator_bundle_id`,
- `runtime_code_surface`,
- `diagnostic_pack_version`,
- `descriptor_refs`,
- `source_artifact_refs`,
- `retained_negative_refs`,
- `evidence_summary`,
- `claim_boundary`,
- `scope_compatibility`.

Allowed `attachment_mode` values:

- `direct_family_artifact`,
- `adapter_record`,
- `methodological_context_only`,
- `negative_evidence_record`,
- `scope_mismatch_record`.

Allowed `evidence_summary.status` values:

- `candidate_support`,
- `partial_support`,
- `negative`,
- `scope_mismatch`,
- `not_available`.

## 7. Phase 3 - Minimal New Runs Where Needed

If P20 perturb/return or P21 spark-proxy sensitivity cannot be built from existing Step-19.2 outputs, run minimal targeted panels.

The runs should use:

- the Step-19.2 positive stabilized geometry,
- the Step-19.1 sharpened holdout,
- the same control lane where required,
- `512x512`, `dx=0.1`,
- `simulation-v22-cuda.py`,
- the same detector and Appendix-C gates,
- no runtime semantic extensions.

Minimal panel bounds:

- seeds: `2701`, `2702`, `2703`,
- lanes: control, positive stabilized spindle, sharpened holdout,
- grid: `512x512`,
- `dx=0.1`,
- steps: `600`,
- snapshot interval: same as Step 19.2 unless the family requires a stricter interval,
- CUDA runtime: `simulations/active/simulation-v22-cuda.py`,
- Appendix-C event/action/split flags: same as Step 19.2,
- `v_guard` claim gate: enabled when campaign tooling supports it,
- perturbation magnitudes for P20:
  - `-0.05`, `+0.05` multiplicative perturbation to declared initial support amplitudes,
  - optional `0.0` unperturbed replay control if not already covered by Step 19.2,
  - no geometry topology changes.
- spark-proxy sensitivity magnitudes for P21:
  - threshold/proxy sensitivity sweep at `0.95x`, `1.00x`, `1.05x` around the Step-19.2 detector setting where supported,
  - if detector thresholds are locked and cannot be varied without invalidating scope, record `requires_adapter_record` or `not_available` instead of changing them.

Minimal success/failure thresholds:

- P20 perturb/return candidate support:
  - positive lane remains above holdout on event/action/split fractions for at least `2/3` seeds under both perturbation signs,
  - no control lane develops matching event/action/split fractions,
  - failures are preserved as `p20_p24_evidence_negative` or `p20_p24_attachment_partial`.
- P21 spark-proxy candidate support:
  - sensitivity trend is localized to positive descriptor regions,
  - positive remains discriminated from holdout for at least `2/3` seeds,
  - no formal spark wording is allowed.
- Any result with seed `2702` failing again must be recorded explicitly because Step 19.2 originally targeted that instability.

Expected deliverables:

```text
outputs/p26/p26f-p20-perturb-return-step19-2-v1/campaign_manifest.json
outputs/p26/p26f-p21-spark-proxy-step19-2-v1/campaign_manifest.json
experiments/configs/p26f_p20_perturb_return_attachment_step19_2_positive_v1.json
experiments/configs/p26f_p21_spark_proxy_attachment_step19_2_positive_v1.json
```

Acceptance:

- perturb/sensitivity panels are scoped to Step-19.2 geometry,
- retained-negative or comparator scope is explicit,
- negative or weak results are preserved,
- non-promotion language remains attached.

## 8. Phase 4 - Update the Step-15 Bridge

After attachments exist, update the positive Step-15 bridge.

Expected artifact:

```text
experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_26f_v1.json
```

The bridge should replace placeholder links with:

- `available`,
- `blocked_scope_mismatch`,
- `blocked_artifact_missing`,
- or `out_of_scope`.

Do not leave a generic placeholder if a concrete diagnosis exists.

Expected bridge statuses:

- `candidate_event_evidence`,
- or `descriptor_expectation_mismatch_present`,
- or `downgrade_required`.

`claim_audit_ready` is not expected unless Paper-25 claim gates also pass.

## 9. Phase 5 - Rerun Audits and E2E

After bridge update, rerun:

- Step-10 representation failure audit,
- Step-11 claim-readiness audit,
- Step-16 e2e verification.

Expected artifacts:

```text
experiments/configs/p26_representation_failure_audit_after_26f_v1.json
experiments/configs/p26_claim_readiness_audit_after_26f_v1.json
experiments/configs/p26_e2e_pipeline_canonical_positive_after_26f_v1.json
```

Expected first outcome:

```text
pass_non_promoting
```

The important improvement is not claim promotion.
The important improvement is replacing `placeholder_p20_p24_evidence_families` with explicit evidence-family outcomes.

## 10. Outcome Vocabulary

Paper 26F should use these outcome labels:

- `p20_p24_evidence_attached_non_promoting`
- `p20_p24_attachment_partial`
- `p20_p24_scope_mismatch`
- `p20_p24_evidence_negative`
- `p20_p24_evidence_not_available`
- `claim_language_still_unresolved`

Avoid:

- `collapse_confirmed`,
- `spark_confirmed`,
- `semantic_transfer_confirmed`,
- `graph_event_equivalent`.

## 11. Success Criteria

Paper 26F succeeds if:

- every current P20-P24 placeholder is replaced by a concrete attachment or concrete blocker,
- the positive bridge records exact evidence-family status,
- retained-negative scope remains attached,
- Step-10/Step-11/Step-16 rerun cleanly,
- the final blocker is more specific than `placeholder_p20_p24_evidence_families`.

Paper 26F fails usefully if:

- the artifacts cannot be attached because of scope mismatch,
- the evidence is negative,
- the evidence is too weak,
- or the bridge cannot preserve claim boundaries.

These are still useful outcomes because they sharpen the boundary map.

## 12. Interpretation Boundary

The best expected result is:

```text
The Step-19.2 positive PDE lane has descriptor-localized candidate evidence supported by explicit P20-P24-family attachments, but remains non-promoting for semantic event language.
```

That would be a strong Phase-2 result.
It would not make PDE-RC equivalent to PyGRC.

The purpose of 26F is to answer a narrower question:

```text
How much of the existing P20-P24 evidence stack can honestly attach to the current P26 descriptor-localized PDE event?
```

That is the right next step.
