# P26 Representation Adequacy Usage Guide

Date: 2026-04-22

Companion runbook:
- `experiments/policies/p26/P26-RepresentationAdequacy-Runbook.md`

## Quick Rule

P26 asks whether a lane is representation-ready before it asks whether stronger collapse or split language is allowed.

If a lane cannot pass the Step-10 failure audit and Step-11 claim-readiness audit, keep it as:
- `representation_development`,
- `artifact_incomplete`,
- `representation_ready_but_claim_unresolved`,
- or `downgrade_required`.

Do not upgrade language from visual plausibility.

## Passing Lane Pattern

A future passing lane must have:
- Step-3 adequacy certificate with all six surfaces passing.
- Step-4 source adequacy contract matching the certificate source surface.
- Step-4A authorability result if richer source semantics are used.
- Step-6 compiled-field adequacy sidecar with matching provenance.
- Step-7 runtime diagnostics package with required diagnostic channels.
- Step-8 event artifact package with review status `ready_for_claim_audit`.
- Step-9 canonical bundle or later versioned bundle declaring matched comparators.
- Step-10 representation failure audit with lane status `pass`.
- Step-11 claim-readiness audit with a claim-ready outcome in declared scope.

A passing lane is still scope-limited.
It does not prove a general collapse/split theorem.

## Current Canonical Bundle

Current bundle:
- `experiments/configs/p26_canonical_lane_bundle_minimum_v1.json`

Current Step-11 audit:
- `experiments/configs/p26_claim_readiness_audit_minimum_v1.json`

Current outcome:
- overall: `downgrade_required`
- control lane: `representation_ready_but_claim_unresolved`
- positive spindle lane: `downgrade_required`
- holdout spindle lane: `downgrade_required`

Interpretation:
- the canonical bundle is useful representation-development infrastructure.
- it is not yet candidate-continuation evidence.
- the spindle landscapes are authored PDE-native analogues with lane-local Step 3/6/7/8 sidecar chains.
- they are not claim-ready rich basin nodes because the attached runtime windows are high-flux relaxation evidence, not reviewed semantic-transfer evidence.

## Insufficient Lane Examples

### Missing Runtime Evidence

Problem:
- a landscape is authored,
- an opt-in exists,
- but no lane-local runtime diagnostics or event artifacts exist.

Correct result:
- `missing_artifact_remediation_required` or `diagnostic_upgrade_required` at Step 10,
- `downgrade_required` at Step 11.

Current example:
- non-canonical authored lanes before Step-7/8 telemetry extraction.

### Review Required After Artifact Review

Problem:
- certificate and diagnostics exist,
- artifact review may be complete,
- but the Step-8 package remains `review_required` because certificate or claim-boundary blockers remain.

Correct result:
- `missing_artifact_remediation_required` at Step 10,
- `representation_ready_but_claim_unresolved` or `downgrade_required` at Step 11.

Current example:
- `p26_cell_1_control_lane`
- `p26_spindle_transfer_mediation_lane`
- `p26_spindle_center_coupling_blocked_lane`

### Expected Region Overread

Problem:
- a source or lowering artifact declares an expected selector or expected region.
- no runtime selector or diagnostic report confirms it.

Correct result:
- expectation remains non-evidence.
- Step 10 blocks claim support through `expectation_surface_not_evidence`.

### Catalog Overread

Problem:
- PyGRC has an accepted, strong-candidate, diagnostic, or superseded catalog entry.
- the PDE lane cites it as claim support.

Correct result:
- Step 10 quarantines it as cross-project reference or analogue target.
- Step 11 allows claim support only for `accepted` evidence that matches PDE scope, runtime code surface, and diagnostic pack.

Current PyGRC references are not PDE evidence.

## Authorability Examples

### Existing Structure Blocks Source Growth

Case:
- proposed field: `center_coupling_bias`
- verdict: `existing_structure_sufficient`

Meaning:
- current basin/ridge/valley geometry plus policy can author the distinction well enough for the current test.
- do not add a new PDE-native source field.

Current fixture:
- `experiments/configs/p26_authorability_check_minimum_v1.json`

### True Source Gap

A true `source_gap_open` would require:
- the distinction is pre-run and geometry-bearing,
- existing structure cannot author it in a matched comparison,
- it is not runtime-trace-only,
- it has a direct translation/lowering path,
- only one semantic difference family changed.

If this happens later:
- add a versioned source extension,
- keep it opt-in,
- update compiler, diagnostics, artifacts, failure audit, and claim audit.

Do not add the field only because a runtime trace looked interesting.

## Rich Basin Representation Boundary

PyGRC achieved expressive phenomenology partly because nodes/basins carried richer structured meaning.

P26 currently enables the path toward that in PDE, but does not yet implement a rich PDE basin ontology.
The current implementation is sidecar/diagnostic enrichment:
- named basins and lanes,
- compatibility hints,
- effective-measure diagnostics,
- curvature or soft-mode proxies,
- readback or flux proxies,
- event artifacts,
- failure and claim audits.

Future richer PDE-native basin representation is defined by:
- `experiments/papers/26B-RichBasinRegionDescriptorsInPDE-RC.md`

Step 14 implements the first sidecar form:
- versioned `basin_descriptor` or `region_role` extension,
- Step-4A gated,
- opt-in,
- default-off for legacy behavior,
- no solved runtime outcomes,
- compiler and diagnostic support required before claim use.

Current implementation status:
- `rich_basin_source_ontology_implemented_as_non_authoritative_opt_in_sidecar_with_runtime_and_audit_links`
- canonical positive and holdout spindle descriptors compile into `rich_region_descriptor_report` sidecars,
- canonical positive and holdout spindle descriptors also emit Step-7 `rich_region_descriptor_proxies`,
- Step-8 lifecycle summaries link descriptor ids to event-window artifacts as source-precondition links,
- Step-10/11 audits explicitly prevent descriptor sidecars from supporting claims while `source_authority=false`,
- the descriptors are not source-authoritative yet because the current authorability gate remains `existing_structure_sufficient`.

Candidate future fields:
- basin role,
- interface roles,
- allowed transport corridors,
- curvature anchors,
- compatibility class,
- non-claims,
- expected diagnostics.

Current spindle envelope boundary:
- `experiments/configs/p26_canonical_spindle_p25_envelope_review_v1.json` records that the existing `simulation-v22-cuda.py` spindle telemetry envelope is suitable for P26 representation-development evidence.
- `experiments/configs/p26_descriptor_supported_paper25_envelope_requirement_v1.json` records the stronger envelope required before descriptor-supported claim language.
- It is not sufficient for Paper-25 commitment/collapse/spark language because the pair is near-matched rather than same-seed matched, has no seed-replicate panel, has Appendix-C event/action/split disabled, has `v_guard` disabled, and defines no closure-functional object.
- Step 18 later ran the stronger same-seed and replicate runtime envelope; see `experiments/configs/p26_canonical_spindle_p25_envelope_review_after_step18_v1.json`.
- That campaign resolves the missing-envelope blocker but produces negative Appendix-C event/action/split evidence, so it still does not support Paper-25 commitment/collapse/spark language.

Next bridge target:
- `experiments/papers/26C-DescriptorAwareEventEvidenceBridgeInPDE-RC.md`

Use P26C when the task is to connect rich descriptor ids to existing Papers 20-24 evidence artifacts.
Do not create new event semantics when a P20-P24 artifact already supplies the relevant measured surface.
The P26C job is descriptor localization, runtime-code matching, comparator-scope matching, retained-negative linkage, and Step-10/11 audit integration.

Current Step-15 implementation status:
- `descriptor_event_bridge_implemented_as_non_promoting_adapter`
- canonical positive and holdout bridge fixtures localize current Step-7/8 descriptor evidence,
- unavailable P20-P24 families are explicit `placeholder_not_yet_available` records,
- after Step 18, the current positive/holdout bridge artifacts are:
- `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_step18_v1.json`
- `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_after_step18_v1.json`
- both canonical bridges remain non-promoting, now blocked by negative Appendix-C event/action/split evidence instead of a missing envelope.

End-to-end verification after Step 18:
- `experiments/configs/p26_e2e_pipeline_canonical_positive_after_step18_v1.json`
- `experiments/configs/p26_e2e_pipeline_canonical_holdout_after_step18_v1.json`

Both current Step-16 verification artifacts report:
- `verification_status = pass_non_promoting`
- `paper25_envelope_status = present_and_aligned_runtime_evidence_negative`

Read this as pipeline coherence, not claim readiness.

Step-17 claim-tier result:
- `experiments/papers/26D-DescriptorLocalizedTopologicalPhenomenologyInPDE-RC.md`
- `experiments/configs/p26_topological_phenomenology_claim_tier_canonical_spindle_v1.json`

Use P26D when the goal is to make the bounded PDE-native statement that authored basin/ridge/valley geometry organizes runtime support, flux, curvature, and transition-window patterns.
Do not read P26D as semantic transfer, collapse, commitment, formal spark, basin birth, or PyGRC-equivalent event semantics.
Read P26D as a positive PDE-native topological/phenomenological classification: measured continuous-field behavior is organized by topology-bearing geometry and localized to declared descriptors.

Current Step-17 implementation status:
- `claim_tier = descriptor_localized_topological_phenomenology_support`
- `claim_status = supported_non_promoting`
- Step 11 may cite this tier as non-promoting wording only,
- claim readiness is no longer blocked merely by a missing Paper-25 envelope after Step 18,
- the replacement blocker is negative Appendix-C event/action/split evidence under the same-seed replicate envelope.

Current Step-18 result:
- `experiments/configs/p26_canonical_spindle_p25_envelope_review_after_step18_v1.json`
- `experiments/configs/p26_canonical_spindle_p25_envelope_campaign_summary_v1.json`
- `envelope_status = present_and_aligned_runtime_evidence_negative`
- the same-seed/replicate CUDA campaign ran `9/9` lanes successfully at `512x512`,
- all runs had `v_guard_claim_gate_enabled=true`,
- all runs enabled Appendix-C event/action/split gates,
- no run observed positive Appendix-C event/action/split evidence.

Practical consequence:
- do not treat the negative Step-18 envelope as weakening Step 17's PDE-native topological/phenomenological result,
- do treat it as blocking stronger Paper-25 commitment/collapse/spark language,
- Step-10, Step-11, and Step-16 have been rerun to replace `paper25_envelope_missing` with the Appendix-C negative-evidence blocker.

Post-Step-18 retrospective:
- compare the P26 PDE stack with Papers 20-25 and PyGRC,
- discuss PDEs as strong diagnostic/field-geometry tools but weak native carriers of semantic event ontology,
- include fixed Euclidean `dx` as a PDE-grid limitation compared with graph-native non-Euclidean adjacency and role structure.

## Downgrade Logic

Use this downgrade map:

| Condition | Step-10 result | Step-11 result |
|---|---|---|
| missing lane-local diagnostics | `diagnostic_upgrade_required` | `downgrade_required` |
| missing event artifacts | `missing_artifact_remediation_required` | `representation_ready_but_claim_unresolved` or `downgrade_required` |
| expected selector used as evidence | `selector_validation_required` | `downgrade_required` |
| visual-only support | `telemetry_artifact_replay_required` | `downgrade_required` |
| PyGRC catalogue overread | `legacy_evidence_quarantine_required` | `downgrade_required` |
| runtime-active mode without opt-in | `explicit_runtime_mode_optin_required` | `downgrade_required` |
| all artifacts and controls pass | `pass` | scoped claim-ready outcome |

## Minimum Command Checks

Run JSON checks:

```bash
jq . experiments/policies/p26/p26_policy_bundle_v1.json >/dev/null
jq . experiments/configs/p26_claim_readiness_audit_minimum_v1.json >/dev/null
```

Run P26 tests:

```bash
./venv/bin/python -m pytest -q \
  tests/test_p26_representation_failure_audit_contract.py \
  tests/test_p26_claim_readiness_audit_contract.py
```

Run the full P26 contract suite before promoting a lane:

```bash
./venv/bin/python -m pytest -q tests/test_p26_*.py
```

## What This Does Not Prove

P26 does not prove:
- PDE collapse,
- PDE split,
- final Hessian semantics,
- final closure functional,
- PyGRC-to-PDE empirical transfer,
- rich basin ontology.

P26 proves only that representation adequacy is being checked in a disciplined, reproducible, opt-in way.
