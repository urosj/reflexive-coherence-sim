# P26 Representation Adequacy Runbook

Date: 2026-04-22

Policy bundle:
- `experiments/policies/p26/p26_policy_bundle_v1.json`

Primary papers:
- `experiments/papers/26-LandscapeRepresentationInPDE-RC.md`
- `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`

Runtime code surface:
- `simulations/active/simulation-v22-cuda.py`

## Purpose

This runbook describes how to run the Paper-26 representation-adequacy contract without inventing local process.

Paper 26 is not a new default runtime mode.
It is an opt-in adequacy stack around source declarations, compiler lowering, runtime diagnostics, event artifacts, failure-mode audit, and claim-readiness audit.

Default rule:
- absence of P26 opt-in means ordinary Paper-15 landscape compilation and legacy runtime behavior.
- presence of P26 opt-in means requested adequacy sidecars must be emitted and audited, or the lane is downgraded.

## Authority Rules

Use this authority order throughout P26:
1. source declarations are preconditions.
2. compiler/lowering manifests are provenance.
3. expected selectors and expected-region caches are expectations.
4. telemetry, field dumps, checkpoints, selectors, and diagnostics are runtime evidence.
5. visuals are supporting review artifacts.
6. reviewed catalogs summarize evidence but do not replace replay artifacts.

Do not treat any of these as PDE evidence by themselves:
- PyGRC accepted catalogs,
- PyGRC strong candidates,
- expected selectors,
- expected-region caches,
- source motif targets,
- visual plausibility,
- latest-session status.

## Status Meanings

Lane statuses:
- `representation_development`: authored or partially instrumented, not eligible for claim audit.
- `artifact_incomplete`: some required artifact surfaces exist, but claim audit is blocked.
- `representation_ready_for_claim_audit`: all required representation artifacts are present and may enter Step 11.

Certificate statuses:
- `pass`: certificate surfaces pass for the declared lane scope.
- `representation_insufficient`: source/diagnostic/artifact support is too weak.
- `incomplete_artifacts`: required artifacts are missing.
- `claim_downgrade_required`: representation exists but cannot support the requested claim tier.

Step-10 audit statuses:
- `pass`: failure-mode checks pass for the lane.
- `representation_development_only`: the lane remains development-only.
- `missing_artifact_remediation_required`: artifact gaps block promotion.
- `diagnostic_upgrade_required`: diagnostic gaps block promotion.
- `selector_validation_required`: expected selector or expected-region surfaces need runtime validation.
- `telemetry_artifact_replay_required`: replay-backed runtime evidence is missing.
- `legacy_evidence_quarantine_required`: imported or superseded evidence is being overused.
- `explicit_runtime_mode_optin_required`: runtime-active semantics would require explicit opt-in.

Step-11 outcomes:
- `descriptive_only`: descriptive interpretation only.
- `precursor_only`: precursor-level language only.
- `candidate_continuation_support_only`: bounded candidate-continuation language only.
- `representation_ready_but_claim_unresolved`: representation is useful but claim support is unresolved.
- `bounded_claim_ready`: bounded claim can be used in declared scope.
- `downgrade_required`: requested claim tier is blocked.

## Current Canonical Bundle

Canonical bundle:
- `experiments/configs/p26_canonical_lane_bundle_minimum_v1.json`

Lanes:
- control: `configs/landscapes/cell-1.json`
- positive analogue: `configs/landscapes/p26-spindle-transfer-mediation.json`
- retained holdout: `configs/landscapes/p26-spindle-center-coupling-blocked.json`

Current Step-11 result:
- overall: `downgrade_required`
- control: `representation_ready_but_claim_unresolved`
- positive spindle lane: `downgrade_required`
- holdout spindle lane: `downgrade_required`

Reason:
- the control lane has Step 3/6/7/8 sidecars but still has review and retained-negative artifact gaps.
- the spindle lanes now have telemetry-backed and artifact-reviewed Step 7/8 evidence, but Step 8 remains `review_required` because certificate and claim-boundary blockers remain.

## Required Flow

### 1. Source Declaration

Start with a `LandscapeSpec` and a source adequacy contract.

Canonical source contract:
- `experiments/configs/p26_source_adequacy_contract_canonical_bundle_v1.json`

Validator:
- `experiments/scripts/p26_source_adequacy_contract.py`

Rules:
- source must declare lane scope, roles, comparators, and policy/readback condition.
- compact kernel remains basin/ridge/valley-first.
- richer source semantics require Step 4A authorability.
- forbidden source imports include solved gradients, solved Hessians, solved fluxes, solved tensors, event conclusions, runtime caches, and hidden lowering-private blobs.

Step-3 linkage:
- the Step-3 certificate `source_adequacy` surface records:
  - `source_adequacy_contract_ref`,
  - `source_adequacy_contract_schema_id`,
  - `source_adequacy_contract_schema_version`,
  - `source_adequacy_contract_bundle_id`,
  - `source_adequacy_contract_status`.

### 2. Authorability Gate

Use Step 4A before adding richer PDE-native source fields.

Canonical authorability check:
- `experiments/configs/p26_authorability_check_canonical_bundle_v1.json`

Validator:
- `experiments/scripts/p26_authorability_check_contract.py`

Required rule:
- new source fields are allowed only for `source_gap_open`.

Blocked cases:
- existing structure already authors the distinction,
- evidence is runtime-trace-only,
- multiple semantic families changed at once,
- direct translation/lowering path is absent.

### 3. Compile With Explicit P26 Opt-In

Legacy compile remains valid without P26 opt-in.

Compile command shape:

```bash
./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec configs/landscapes/cell-1.json \
  --nx 96 \
  --ny 96 \
  --dx 0.1 \
  --out outputs/p26/example-control-compile \
  --representation-adequacy-config experiments/configs/p26_representation_adequacy_optin_canonical_control_v1.json
```

Expected P26 sidecar when opt-in is present:
- `p26_compiled_field_adequacy_report.json`

Compile-side schemas:
- `experiments/schemas/p26/p26_representation_adequacy_optin_schema_v1.json`
- `experiments/schemas/p26/p26_compiled_field_adequacy_report_schema_v1.json`

Compile-side validators:
- `experiments/scripts/p26_representation_adequacy_contract.py`
- `experiments/scripts/p26_compiled_field_adequacy_report_contract.py`

Fail-closed cases:
- `fail_closed=false`,
- malformed diagnostic-pack version,
- invalid translation/semantic-authority pairing,
- duplicate requested artifacts,
- requested adequacy report cannot be emitted.

Naming note:
- PyGRC docs use `semantic_enrichment`.
- P26 v1 uses `explicit_enrichment`.
- Treat them as the same policy role only when the runbook or schema explicitly maps them. Do not silently treat enrichment as direct translation.

### 4. Runtime Diagnostics

Build or attach a Step-7 runtime geometry diagnostics package.

Schema:
- `experiments/schemas/p26/p26_runtime_geometry_diagnostics_package_schema_v1.json`

Validator:
- `experiments/scripts/p26_runtime_geometry_diagnostics_contract.py`

Builder:
- `experiments/scripts/p26_build_runtime_geometry_diagnostics_package.py`

Minimum diagnostic floor:
- effective measure: thresholded support area plus peak `C_max`.
- basin compatibility: adjacency/corridor/ridge/ambiguous table.
- curvature or soft mode: Laplacian or second-difference proxy.
- readback or flux: runtime hook-stream flux/readback measurement when supplied, otherwise signed-transfer or zeta-style bounded proxy.
- transition window: direct artifact if present, explicit placeholder otherwise.

Diagnostic-pack mismatch policy:
- `diagnostic_pack_version` must match across opt-in, compiled sidecar, runtime package, event package, canonical bundle, failure audit, and claim audit.
- mismatch is a validation error or downgrade blocker.

### 5. Runtime Execution

P26 currently records the active runtime code surface as:
- `simulations/active/simulation-v22-cuda.py`

Any run used for claim audit should record:
- runtime code path,
- runtime script basename,
- command or replay command,
- seed,
- grid size,
- step count,
- telemetry refs,
- checkpoint refs,
- field-dump refs,
- diagnostic report refs.

If a future richer basin mode changes runtime behavior:
- it must be explicit,
- opt-in,
- default-off,
- versioned,
- backed by telemetry and selector diagnostics.

Vocabulary alone cannot activate runtime behavior.

### 6. Event Artifact Package

Attach Step-8 lifecycle and artifact packages.

Schemas:
- `experiments/schemas/p26/p26_event_lifecycle_summary_schema_v1.json`
- `experiments/schemas/p26/p26_event_artifact_package_schema_v1.json`
- `experiments/schemas/p26/p26_event_window_bundle_schema_v1.json`
- `experiments/schemas/p26/p26_time_resolved_field_dump_manifest_schema_v1.json`
- `experiments/schemas/p26/p26_structured_snapshot_sidecar_schema_v1.json`

Validators:
- `experiments/scripts/p26_event_lifecycle_contract.py`
- `experiments/scripts/p26_event_artifact_package_contract.py`

Builder:
- `experiments/scripts/p26_build_event_artifact_package.py`

Artifact review rule:
- `ready_for_claim_audit` requires review completion, non-placeholder lifecycle status, time-resolved dumps, aligned event artifacts, and retained negative/counterexample support.

Placeholder refs:
- strings such as `step8_pending_transition` are placeholder tokens, not broken paths.
- they block claim readiness until replaced by artifact-backed evidence.

### 7. Canonical Bundle

Validate the Step-9 canonical lane bundle.

Schema:
- `experiments/schemas/p26/p26_canonical_lane_bundle_schema_v1.json`

Validator:
- `experiments/scripts/p26_canonical_lane_bundle_contract.py`

Rules:
- v1 bundle has exactly three lanes: control, boundary-positive, holdout.
- all lanes must share policy/readback condition, diagnostic-pack version, translation mode, lowering lane, and semantic authority.
- each lane comparator-links to the other two lanes.
- non-control lanes may remain `artifact_incomplete` after lane-local Step 3/6/7/8 telemetry evidence and artifact review exist if claim audit, certificate pass status, or semantic-transfer boundary checks remain open.

### 8. Failure-Mode Audit

Run Step 10 before claim audit.

Schema:
- `experiments/schemas/p26/p26_representation_failure_audit_schema_v1.json`

Fixture:
- `experiments/configs/p26_representation_failure_audit_minimum_v1.json`

Validator:
- `experiments/scripts/p26_representation_failure_audit_contract.py`

Required checks:
- concentration vs support contraction,
- basin compatibility mapping,
- transition-window observability,
- curvature/soft-mode diagnostics,
- retained negative comparator,
- claim-language gate,
- translation authority boundary,
- authorability before source growth,
- source-result smuggling,
- expectation surface not evidence,
- catalog status authority,
- runtime-mode opt-in boundary,
- parameter-family bridge boundary.

Mandatory downgrades:
- expected selectors or expected regions used as evidence,
- PyGRC catalog status used as PDE evidence,
- visuals used as primary evidence,
- non-accepted catalog status used for claim support,
- runtime-active mode lacks explicit opt-in,
- numeric coefficient transfer is treated as authority.

### 9. Claim-Readiness Audit

Run Step 11 last.

Schema:
- `experiments/schemas/p26/p26_claim_readiness_audit_schema_v1.json`

Fixture:
- `experiments/configs/p26_claim_readiness_audit_minimum_v1.json`

Validator:
- `experiments/scripts/p26_claim_readiness_audit_contract.py`

Claim-ready outcomes require:
- adequacy certificate pass,
- Step-10 lane audit pass,
- artifact review status `ready_for_claim_audit`,
- counterexample retention pass,
- fixed-substrate caution pass,
- Paper-25 claim-language tier pass,
- resolved authorability if richer source semantics are involved,
- telemetry refs,
- checkpoint or field-dump refs,
- selector or diagnostic report refs.

If any of these fail:
- downgrade the lane,
- preserve the artifacts,
- record the remediation route,
- do not strengthen claim language.

### 9A. Paper-25 Envelope Check For Spindle Runs

The current canonical spindle runs are reviewed in:
- `experiments/configs/p26_canonical_spindle_p25_envelope_review_v1.json`

Verdict:
- aligned for P26 representation-development telemetry,
- not aligned for Paper-25 commitment, collapse, spark, split, or semantic-transfer claims.

Reasons:
- positive and holdout lanes used different seeds,
- each lane is a single 600-step run,
- Appendix-C event/action/split layers were disabled,
- `v_guard` claim gate was disabled,
- no 25M closure-functional object was defined or validated.

Before any stronger Paper-25 wording, run a same-seed positive/holdout/control panel with seed replicates and an explicit closure-functional or ambiguity-to-selection test.

## Validation Commands

Schema and fixture syntax:

```bash
jq . experiments/policies/p26/p26_policy_bundle_v1.json >/dev/null
jq . experiments/schemas/p26/p26_claim_readiness_audit_schema_v1.json >/dev/null
jq . experiments/configs/p26_claim_readiness_audit_minimum_v1.json >/dev/null
```

Focused P26 contract suite:

```bash
./venv/bin/python -m pytest -q \
  tests/test_p26_landscape_adequacy_certificate_schema.py \
  tests/test_p26_source_adequacy_contract.py \
  tests/test_p26_authorability_check_contract.py \
  tests/test_p26_representation_adequacy_contract.py \
  tests/test_p26_compiled_field_adequacy_report_contract.py \
  tests/test_p26_runtime_geometry_diagnostics_contract.py \
  tests/test_p26_event_lifecycle_contract.py \
  tests/test_p26_event_artifact_package_contract.py \
  tests/test_p26_canonical_lane_bundle_contract.py \
  tests/test_p26_representation_failure_audit_contract.py \
  tests/test_p26_claim_readiness_audit_contract.py
```

## What Not To Do

Do not:
- reinterpret legacy Paper-15 runs as P26-certified runs.
- treat `explicit_enrichment` as `direct_source`.
- treat expected selectors or expected regions as measured evidence.
- treat PyGRC accepted catalogs as PDE evidence.
- use visuals as primary evidence.
- ignore retained negatives.
- copy numeric PyGRC coefficients into PDE as validated parameter authority.
- add rich basin fields without Step 4A authorability.
- activate runtime behavior through vocabulary alone.

## Step 14 - P26B Rich Basin/Region Descriptors

The current P26 implementation remains a sidecar/diagnostic enrichment layer.
It does not yet implement a rich PDE-native basin ontology.

Paper 26B defines the extension target:
- `experiments/papers/26B-RichBasinRegionDescriptorsInPDE-RC.md`

Step 14 implementation requirements:
- add a versioned `p26_rich_region_descriptor_v1` sidecar schema,
- define `basin_descriptor` and `region_role` records,
- keep descriptor use opt-in and default-off,
- require Step-4A authorability before source authority,
- propagate descriptor ids and non-claims through Step 6,
- link Step-7 diagnostics and Step-8 artifacts by descriptor id,
- keep descriptors as preconditions until telemetry and audits support stronger claims,
- forbid solved gradients, Hessians, fluxes, event counts, and spark/collapse/transfer labels in source.

Current status:
- `rich_basin_source_ontology_implemented_as_non_authoritative_opt_in_sidecar_with_runtime_and_audit_links`

Implemented artifacts:
- `experiments/schemas/p26/p26_rich_region_descriptor_schema_v1.json`
- `experiments/scripts/p26_rich_region_descriptor_contract.py`
- `experiments/configs/p26_rich_region_descriptor_minimum_v1.json`
- `experiments/configs/p26_rich_region_descriptor_canonical_positive_v1.json`
- `experiments/configs/p26_rich_region_descriptor_canonical_holdout_v1.json`
- `experiments/configs/p26_representation_adequacy_optin_canonical_positive_rich_descriptor_v1.json`
- `experiments/configs/p26_representation_adequacy_optin_canonical_holdout_rich_descriptor_v1.json`
- `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_positive_rich_descriptor_v1.json`
- `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_holdout_rich_descriptor_v1.json`
- `experiments/configs/p26_descriptor_supported_paper25_envelope_requirement_v1.json`

Use `rich_region_descriptor_report` in the Step-6 adequacy opt-in to request descriptor-aware compilation.
If the descriptor sidecar is missing or invalid, compilation must fail closed.
Descriptor-aware Step-7/8/10/11 links are precondition links only until `source_authority=true` and the stronger Paper-25 envelope requirement passes.

## Step 15 - P26C Descriptor-Aware Event Evidence Bridge

Step 15 is defined by:
- `experiments/papers/26C-DescriptorAwareEventEvidenceBridgeInPDE-RC.md`

Step 15 is not a new event theory.
It is an adapter from P26 descriptor ids to existing Papers 20-24 event, witness, split, and governed-campaign evidence artifacts.

Required bridge behavior:
- every bridge record must cite P26 descriptor ids,
- every P20-P24 evidence link must cite an artifact path, not only paper-level concepts,
- runtime code surface and comparator scope must match or downgrade,
- retained negative scope must be explicit before stronger event language,
- Paper-25 claim controls remain authoritative,
- Step-10 and Step-11 must audit bridge overread.

Initial expected status:
- `descriptor_event_bridge_defined_not_implemented`

Expected first implementation status:
- `descriptor_event_bridge_implemented_as_non_promoting_adapter`

Current implementation status:
- `descriptor_event_bridge_implemented_as_non_promoting_adapter`

Implemented artifacts:
- `experiments/schemas/p26/p26_descriptor_event_evidence_bridge_schema_v1.json`
- `experiments/scripts/p26_descriptor_event_evidence_bridge_contract.py`
- `experiments/configs/p26_descriptor_event_evidence_bridge_minimum_v1.json`
- `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_v1.json`
- `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_v1.json`

Do not use Step 15 to reinterpret historical P20-P24 outputs automatically.
Historical artifacts become P26-relevant only after an explicit descriptor-localized bridge record is created and audited.

## Step 16 - End-to-End P26 Pipeline Verification

Step 16 verifies the existing canonical P26 artifact chain without launching a new simulation.
It is a replay/contract pass over Steps 3, 6, 7, 8, 9, 10, 11, 14, and 15.

Verifier:
- `experiments/scripts/p26_verify_end_to_end_pipeline.py`

Schema and validator:
- `experiments/schemas/p26/p26_e2e_pipeline_verification_schema_v1.json`
- `experiments/scripts/p26_e2e_pipeline_verification_contract.py`

Canonical commands:

```bash
./venv/bin/python experiments/scripts/p26_verify_end_to_end_pipeline.py --lane positive --out experiments/configs/p26_e2e_pipeline_canonical_positive_v1.json
./venv/bin/python experiments/scripts/p26_verify_end_to_end_pipeline.py --lane holdout --out experiments/configs/p26_e2e_pipeline_canonical_holdout_v1.json
```

Expected canonical output status:
- `verification_status = pass_non_promoting`
- `paper25_envelope_status = missing`
- `final_blocker_summary` includes `paper25_envelope_missing`

Interpretation:
- `pass_non_promoting` means the current artifact chain is coherent and replay-verifiable.
- It does not mean the lane is claim-ready.
- It does not upgrade descriptor sidecars, bridge records, or Step-11 outcomes.
- The final blocker remains the missing stronger Paper-25 envelope.

Fail-closed behavior:
- missing artifacts produce `blocked_missing_artifact`,
- unreadable or schema-invalid artifacts produce `blocked_validation_error`,
- identity or provenance drift produces `blocked_provenance_mismatch`,
- bridge/audit claim overread produces `blocked_claim_overread`.

The verifier records its exact `replay_command` in each verification artifact.
If the command or artifact set changes, emit a new verification artifact rather than mutating historical results silently.

## Step 17 - P26D Descriptor-Localized Topological Phenomenology

Step 17 is defined by:
- `experiments/papers/26D-DescriptorLocalizedTopologicalPhenomenologyInPDE-RC.md`

Implemented artifacts:
- `experiments/schemas/p26/p26_topological_phenomenology_claim_tier_schema_v1.json`
- `experiments/scripts/p26_topological_phenomenology_claim_tier_contract.py`
- `experiments/configs/p26_topological_phenomenology_claim_tier_minimum_v1.json`
- `experiments/configs/p26_topological_phenomenology_claim_tier_canonical_spindle_v1.json`
- `tests/test_p26_topological_phenomenology_claim_tier_contract.py`

Step 17 adds a bounded PDE-native claim tier:
- `descriptor_localized_topological_phenomenology_support`

Interpretation:
- Step 17 is a positive PDE-native topological/phenomenological classification.
- It classifies measured field behavior as organized by authored basin/ridge/valley geometry and localized to declared descriptors.
- It is not a PyGRC-equivalent semantic graph event classification.

Allowed wording:
- authored basin/ridge/valley geometry organizes runtime support, flux, curvature, and transition-window patterns,
- descriptor-localized topological phenomenology is supported,
- positive and holdout lanes differ under retained-negative comparison.

Blocked wording:
- semantic transfer succeeded,
- collapse occurred,
- commitment occurred,
- formal spark occurred,
- basin birth was certified,
- PyGRC-equivalent event semantics were achieved,
- descriptor names prove runtime events.

Current canonical result:
- `claim_status=supported_non_promoting`
- `paper25_boundary.paper25_envelope_status=missing`
- `paper25_boundary.claim_readiness_allowed=false`
- `final_blocker_summary` includes `paper25_envelope_missing`

Validation command:
- `./venv/bin/python -m pytest -q tests/test_p26_topological_phenomenology_claim_tier_contract.py tests/test_p26_claim_readiness_audit_contract.py`

Step-11 integration:
- positive and holdout lanes may cite `topological_phenomenology_claim_tier_audit` as non-promoting support,
- Step 11 rejects `claim_support_allowed=true`,
- Step 11 rejects final allowed wording that uses Step-17 blocked phrases.

Step 17 should not launch a new simulation campaign by default.
It consumes the current Step-14, Step-15, and Step-16 artifacts and refines the allowed language below Paper-25 collapse/commitment thresholds.

## Step 18 - Paper-25 Envelope Upgrade

Step 18 is the next planned execution step.
It is not a new P26 representation contract.
It is an envelope/gate upgrade that tests whether descriptor-supported lanes can clear the stronger Paper-25 claim-language boundary.

Current Step-18 campaign result:
- artifact: `experiments/configs/p26_canonical_spindle_p25_envelope_review_after_step18_v1.json`
- campaign summary: `experiments/configs/p26_canonical_spindle_p25_envelope_campaign_summary_v1.json`
- manifest: `outputs/p26/step18-envelope-campaign-v3/campaign_manifest.json`
- `envelope_status = present_and_aligned_runtime_evidence_negative`
- `simulation_campaign_launched = true`
- `run_count = 9`
- `replicates_per_lane = 3`
- `claim_readiness_allowed = false`

Resolved preflight blocker:
- Step 18 requires `v_guard` claim gate enabled.
- Step 18A added `--v-guard-claim-gate-enabled` as an explicit default-off opt-in.
- Existing commands remain legacy-compatible with `v_guard_claim_gate_enabled=false`.
- Claim-envelope campaign commands can now emit `v_guard_claim_gate_enabled=true`.

Replacement blocker:
- the same-seed control/positive/holdout panel ran successfully,
- all runs emitted `v_guard_claim_gate_enabled=true`,
- all runs enabled Appendix-C event/action/split gates,
- Appendix-C event/action/split surfaces remained negative for promotion,
- dominant reasons: `witness_not_positive`, `fatal_fail_closed`, and `failure_code_not_allowed_nonpersistent_candidate`,
- downstream Step-10, Step-11, and Step-16 artifacts have not yet consumed the negative campaign.

Required envelope surfaces:
- same-seed control/positive/holdout panel,
- minimum 3 seed-replicate runs per lane,
- retained negative in the same declared claim scope,
- closure-functional or ambiguity-to-selection proxy per `25M`,
- `v_guard` enabled,
- Appendix-C event/action/split gates enabled.

Runtime boundary:
- use `simulations/active/simulation-v22-cuda.py`,
- do not add a new solver,
- do not add new P26 descriptor or bridge contracts,
- update only envelope review, Step-10, Step-11, Step-16, and policy-bundle artifacts after evidence exists.

Observed status transition:
- `paper25_envelope_missing` -> `present_and_aligned_runtime_evidence_negative`
- `claim_readiness_allowed=false` remains unchanged
- the missing-envelope blocker is resolved, but replaced by an Appendix-C negative-evidence blocker

If replicate variance exceeds structural signal, record `present_but_insufficient_stability`, `needs_rerun`, or `downgrade_required` rather than promoting the lane.

Campaign command:

```bash
./venv/bin/python experiments/scripts/p26_run_step18_envelope_campaign.py --out-root outputs/p26/step18-envelope-campaign-v3 --lanes control positive holdout --seeds 2701 2702 2703 --steps 600 --max-workers 4 --cuda-devices 0 1 2 3 --allow-overwrite
```

Summary command:

```bash
./venv/bin/python experiments/scripts/p26_summarize_step18_envelope_campaign.py --manifest outputs/p26/step18-envelope-campaign-v3/campaign_manifest.json --out experiments/configs/p26_canonical_spindle_p25_envelope_campaign_summary_v1.json
```

Post-campaign audit result:
- Step-10 artifact: `experiments/configs/p26_representation_failure_audit_after_step18_v1.json`
- Step-11 artifact: `experiments/configs/p26_claim_readiness_audit_after_step18_v1.json`
- Step-16 artifacts: `experiments/configs/p26_e2e_pipeline_canonical_positive_after_step18_v1.json` and `experiments/configs/p26_e2e_pipeline_canonical_holdout_after_step18_v1.json`
- `paper25_envelope_missing` is replaced with `appendix_c_witness_not_positive_on_sampled_steps`,
- the lane remains non-promoting unless a future campaign produces positive Appendix-C evidence under the same envelope.

Post-Step-18 retrospective:
- synthesize P26 against Papers 20-25,
- compare PDE diagnostic/field-geometry strengths with graph-native PyGRC structures,
- discuss the fixed Euclidean `dx` limitation of PDE grids versus graph non-Euclidean adjacency and role structure,
- preserve the bounded positive result from Step 17 while documenting why stronger semantic event ontology is easier in graph-native systems.
