# **Landscape Representation in PDE-RC Implementation Checklist (Paper-26A)**

Date: 2026-04-22

Companion to:
- `experiments/papers/26-LandscapeRepresentationInPDE-RC.md`
- `experiments/papers/26B-RichBasinRegionDescriptorsInPDE-RC.md`
- `experiments/papers/25-ConservedIdentity-Collapse-SparkFormation.md`
- `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`
- `experiments/papers/25D-ConservedIdentity-AuthorityOrderAndClaimPrecedence.md`
- `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`
- `experiments/papers/25G-ConservedIdentity-FixedSubstrateProjectionBoundary.md`
- `experiments/papers/25J-ConservedIdentity-CollapseAsCommitment-FormalizationNote.md`
- `experiments/papers/25L-ConservedIdentity-MorseToHessian-ComparisonNote.md`
- `experiments/papers/25M-ConservedIdentity-ClosureFunctional-PreSpec.md`
- `experiments/papers/25O-ConservedIdentity-CounterexamplePreservationLock.md`
- `experiments/papers/15-CoherenceLandscape-GapAndPlan.md`
- `experiments/papers/15A-CoherenceLandscape-ImplementationChecklist.md`

External design references:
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
- `PyGRC configs/landscapes/seed/grcv3-rich-v4-transfer-mediation-probe.seed.yaml`
- `PyGRC configs/landscapes/seed/grcv3-rich-v4-center-coupling-probe.seed.yaml`
- `PyGRC configs/landscapes/seed/grcv3-rich-collapse-example.seed.yaml`

Program scope:
- Operationalize Paper 26 as a representation-adequacy contract for future PDE collapse/split claim-making.
- Keep PDE-RC PDE-based while upgrading the representation stack around source declarations, compiler lowering, runtime diagnostics, artifact outputs, and interpretation controls.
- Allow exploratory prototyping to continue only when it is explicitly labeled as representation-development work rather than interpreted collapse/split evidence.

Program note:
- representation adequacy is claim-specific.
- a lane adequate for precursor-sensitive interpretation may still be inadequate for bounded collapse or split-capable language.
- P26 implementation must remain additive and opt-in relative to the existing Paper-15 landscape/compiler path.
- Legacy landscape specs, tests, and experiment workflows must remain reproducible unless an explicit later retirement decision is recorded.
- Updated PyGRC `GRCL-9V3` documents sharpen the source/evidence boundary:
  - source and lowering artifacts may declare preconditions, expected selectors, expected regions, and non-claims,
  - runtime telemetry, selector reports, checkpoints, and reviewed artifact packages carry evidence,
  - expected-region caches, visuals, and source examples must not be treated as solved PDE outcomes.

---

## **Step 1 - Paper-26 Role Lock (Delivery Object + Non-Role)**

- [x] State explicitly that Paper 26A does not launch a new collapse closeout by itself.
- [x] State explicitly that Paper 26A is the implementation companion to the Paper-26 representation-adequacy contract.
- [x] Lock the delivery object:
  - representation-adequacy contract,
  - adequacy certificate,
  - minimum viable representation-adequacy lane.
- [x] Lock the non-role:
  - not a graph migration plan,
  - not a new broad parameter-sweep plan,
  - not an authority override for `24*`,
  - not empirical evidence for collapse/split on its own.
- [x] Carry forward the Paper-26 maxim:
  - rich representation is not a feature; it is a delivery condition.

Acceptance:
- `26A` reads as a precondition and delivery checklist for later claim-making, not as an already-completed experiment paper.

Status note:
- closed at the document/policy layer in:
  - `experiments/papers/26-LandscapeRepresentationInPDE-RC.md`
  - `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`
- role lock recorded as:
  - Paper 26 = representation-adequacy contract,
  - Paper 26A = implementation companion and precondition checklist,
  - no graph migration,
  - no direct collapse closeout,
  - no authority override of `24*`.

---

## **Step 2 - Authority, Claim-Control, and Labeling Lock**

- [x] Pin authority ordering for all `26A` follow-on work:
  - empirical authority remains `24*` or later declared empirical closeout,
  - Paper 25 remains claim-language and interpretation grammar,
  - Paper 26 remains representation-adequacy contract,
  - predictors remain non-authoritative.
- [x] Require dual-citation discipline whenever stronger Paper-25 language is used.
- [x] Require `25G` fixed-substrate caution whenever concentration bears interpretive load.
- [x] Require `25O` counterexample preservation discipline in all representation-adequacy lanes.
- [x] Add explicit status labels for new work:
  - `representation_development`,
  - `artifact_incomplete`,
  - `representation_ready_for_claim_audit`,
  - `claim_ready_in_declared_scope`.
- [x] Make the lane-status layer distinct from the certificate-status layer:
  - lane status describes overall program state,
  - certificate status describes adequacy-surface pass/fail results.
- [x] Add lane metadata field:
  - `intended_claim_ceiling = descriptive | precursor | candidate_continuation_support | bounded_collapse_probe`.
- [x] Prohibit stronger collapse/split claim-making from lanes that do not pass the adequacy certificate.

Acceptance:
- Representation-development work can proceed, but claim escalation remains gated by explicit Paper-25 and Paper-26 controls.

Status note:
- closed at the document/policy layer in:
  - `experiments/papers/26-LandscapeRepresentationInPDE-RC.md`
  - `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`
- authority and labeling decisions recorded:
  - adequacy is claim-specific,
  - stronger claim-making is blocked on adequacy,
  - exploratory work may remain `representation_development` or `artifact_incomplete`,
  - claim ceiling must be declared up front,
  - Paper-25 controls remain mandatory for escalation.

---

## **Step 2A - Legacy Compatibility Lock**

- [x] State explicitly that P26 contracts are additive and opt-in, not silent replacements for Paper-15 landscape/compiler behavior.
- [x] State explicitly that current `LandscapeSpec` validation and compile/load defaults remain authoritative for legacy runs unless an adequacy-mode opt-in is present.
- [x] Require that legacy commands, canonical landscapes, and previously closed experiment workflows remain reproducible without P26-only fields or artifacts.
- [x] Prohibit silent reinterpretation of legacy outputs as if they were adequacy-certified outputs.
- [x] Require any future migration from legacy to P26 mode to be:
  - versioned,
  - explicit in provenance,
  - and reversible at the workflow level.

Acceptance:
- P26 adds new capability surfaces without overriding the historical experiment and validation baseline.

Status note:
- locked at the document/policy layer in:
  - `experiments/papers/26-LandscapeRepresentationInPDE-RC.md`
  - `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`
- current implementation status:
  - Step 3 and Step 4 artifacts are sidecar P26 contracts only,
  - they do not modify `experiments/scripts/landscape_schema.py`,
  - they do not alter existing compiler or simulator defaults,
  - they therefore preserve current reproducibility by construction.

---

## **Step 3 - Landscape Adequacy Certificate Artifact**

- [x] Create a machine-readable `p26_landscape_adequacy_certificate_v1` contract artifact.
- [x] Encode the six Paper-26 certificate surfaces:
  - source adequacy,
  - compiled-field adequacy,
  - geometry-bearing diagnostics,
  - dynamic observability,
  - representation-boundary annotation,
  - claim-control compatibility.
- [x] Define required fields, pass predicates, fail predicates, and reason codes for each surface.
- [x] Add required certificate provenance fields:
  - `source_semantics_mode = compact_kernel | kernel_plus_pde_extension`,
  - `translation_mode = lossless_source_normalization | direct_translation | explicit_enrichment`,
  - `lowering_lane = pde_native | compatibility | mixed`,
  - `semantic_authority = direct_source | explicit_enrichment | runtime_only`,
  - `authorability_status = not_tested | existing_structure_sufficient | source_gap_open`,
  - `matched_comparator_bundle_id`.
- [x] Make the six certificate surfaces explicitly non-overlapping in meaning:
  - source adequacy:
    - does the declared source bundle contain enough structured intent for the target claim?
  - compiled-field adequacy:
    - were the required compiled outputs and provenance emitted correctly?
  - geometry-bearing diagnostics:
    - are the required distinction-bearing diagnostics present?
  - dynamic observability:
    - are the relevant transition windows and lifecycle surfaces actually observable?
  - representation-boundary annotation:
    - are fixed-substrate cautions attached where interpretively required?
  - claim-control compatibility:
    - are Paper-25/26 claim gates satisfied for the intended claim ceiling?
- [x] Require certificate emission per canonical lane, not only per family.
- [x] Define certificate statuses:
  - `pass`,
  - `representation_insufficient`,
  - `incomplete_artifacts`,
  - `claim_downgrade_required`.
- [x] Define authorability outcomes separately from pass/fail:
  - `existing_structure_sufficient`,
  - `new_source_distinction_justified`,
  - `runtime_trace_only_not_source_authorable`,
  - `authorability_not_yet_tested`.
- [x] Add explicit downgrade behavior:
  - if certificate fails, lane may remain usable for representation-development work,
  - lane may not support stronger collapse/split language.

Acceptance:
- Any future PDE lane can pass or fail the adequacy certificate in a reproducible, non-informal way.

Implementation details:
- Added machine-readable schema artifact:
  - `experiments/schemas/p26/p26_landscape_adequacy_certificate_schema_v1.json`
- Added minimum valid example fixture:
  - `experiments/configs/p26_landscape_adequacy_certificate_minimum_v1.json`
- Added lightweight no-dependency validator helper so contract checks do not depend on external `jsonschema` availability:
  - `experiments/scripts/p26_adequacy_certificate_contract.py`
- Added contract tests:
  - `tests/test_p26_landscape_adequacy_certificate_schema.py`
- Locked root contract surface:
  - lane-scoped certificate, not family-global certificate,
  - explicit scope block,
  - explicit provenance block,
  - explicit six-surface split under `surfaces`
  - no mutation of legacy Paper-15 artifacts or schema required
- Locked status layer:
  - certificate status remains distinct from authorability status,
  - surface status remains distinct from certificate status.
- Added explicit schema-version marker:
  - `schema_version = 1.0.0`
  - `schema_id` remains the contract family identifier,
  - `schema_version` is now available for future multi-version coexistence.
- Added lightweight cross-surface consistency checks in the repo-local validator:
  - `certificate_status=pass` now requires all six surface statuses to be `pass`,
  - `authorability_status=source_gap_open` now requires the source authorability check to be both required and completed,
  - `translation_mode=direct_translation` is now rejected when paired with `semantic_authority=explicit_enrichment`.
- Added explicit Step-3 to Step-4 linkage on the source surface:
  - `source_adequacy_contract_ref`,
  - `source_adequacy_contract_schema_id`,
  - `source_adequacy_contract_schema_version`,
  - `source_adequacy_contract_bundle_id`,
  - `source_adequacy_contract_status`,
  - so the certificate records which Step-4 source contract populated the `source_adequacy` surface rather than relying on runbook convention alone.
- Added repo-local Step-3 to Step-4 cross-reference checks:
  - when `source_adequacy_contract_ref` resolves to a local JSON artifact,
  - schema id/version, source bundle id, and source adequacy status are now cross-checked against the referenced Step-4 contract rather than trusted blindly.
- Added surface-scoped reason-code validation in the repo-local validator:
  - the schema already carried per-surface enums,
  - the lightweight Python validator now enforces those enums too.
- Clarified the fixture semantics for authorability:
  - the minimum control-lane fixture now records `authorability_check_required=false`,
  - so a `pass` certificate with `authorability_check_completed=false` is no longer ambiguous for a compact-kernel descriptive lane.
- Locked fail-closed rule at the artifact layer:
  - missing required surface or invalid status values are schema/contract errors,
  - representation-development reuse after failure remains a higher-level policy outcome, not a reason to loosen the artifact contract.
- Implementation note:
  - local `./venv` does not currently provide `jsonschema`,
  - Step 3 therefore uses:
    - JSON Schema as the machine-readable contract artifact,
    - plus a repo-local validator helper and contract tests for executable validation without new environment assumptions.

Verification:
- `jq . experiments/schemas/p26/p26_landscape_adequacy_certificate_schema_v1.json >/dev/null`
- `./venv/bin/python -m pytest -q tests/test_p26_landscape_adequacy_certificate_schema.py`
- `./venv/bin/python -m py_compile experiments/scripts/p26_adequacy_certificate_contract.py tests/test_p26_landscape_adequacy_certificate_schema.py`

Status note:
- closed at schema/fixture/test layer in:
  - `experiments/schemas/p26/p26_landscape_adequacy_certificate_schema_v1.json`
  - `experiments/configs/p26_landscape_adequacy_certificate_minimum_v1.json`
  - `experiments/scripts/p26_adequacy_certificate_contract.py`
  - `tests/test_p26_landscape_adequacy_certificate_schema.py`
- Step 3 result:
  - the P26 adequacy certificate is now a concrete machine-readable lane artifact,
  - the six surfaces are explicit and non-overlapping,
  - provenance/status/authorability fields are version-locked,
  - schema-version and cross-surface consistency rules are now partially executable rather than runbook-only,
  - minimum validation is executable in the current repo environment.

---

## **Step 4 - Source Adequacy Contract**

- [x] Define minimum source requirements for a representation-adequacy lane:
  - declared family,
  - declared anchor or equivalent local context,
  - declared comparator set,
  - declared policy/readback conditions,
  - declared role of each landscape (`control`, `boundary`, `holdout`).
- [x] Require enough basin or multi-basin structure for the question being asked.
- [x] Define when existing `basin/ridge/valley` specs are sufficient and when richer source semantics are required.
- [x] Require declared scope to be attached to every source or source bundle.
- [x] Separate source meaning explicitly into:
  - portable kernel meaning,
  - PDE-native extension meaning,
  - runtime-only diagnostic meaning that must not be promoted into source truth.
- [x] Require every proposed richer PDE field to state:
  - why the distinction is pre-run and geometry-bearing,
  - why existing source structure cannot already author it,
  - what direct translation/lowering path will preserve it.
- [x] Add explicit non-goal:
  - do not require every later diagnostic to be encoded directly in the source schema.
- [x] Add explicit forbidden-source imports:
  - solved gradients,
  - solved Hessians,
  - solved fluxes,
  - event conclusions or runtime state caches,
  - hidden lowering-private blobs presented as landscape semantics.
- [x] Add source-side reason codes for insufficiency:
  - `no_multi_basin_context`,
  - `no_declared_holdout`,
  - `no_declared_comparator`,
  - `claim_scope_underspecified`,
  - `geometry_semantics_too_thin`,
  - `no_precursor_observable_anchor`,
  - `runtime_trace_only_not_source_authorable`,
  - `existing_structure_already_authors_condition`,
  - `unsupported_extension_reinterpreted`,
  - `no_direct_translation_path`.

Acceptance:
- Source-side adequacy can be judged without confusing source semantics with the full downstream delivery stack.

Implementation details:
- Added machine-readable source adequacy schema artifact:
  - `experiments/schemas/p26/p26_source_adequacy_contract_schema_v1.json`
- Added minimum valid source bundle fixture:
  - `experiments/configs/p26_source_adequacy_contract_minimum_v1.json`
- Added lightweight validator helper:
  - `experiments/scripts/p26_source_adequacy_contract.py`
- Added contract tests:
  - `tests/test_p26_source_adequacy_contract.py`
- Locked contract boundary:
  - Step 4 validates a lane-scoped source adequacy artifact,
  - it does **not** mutate the existing Paper-15 `LandscapeSpec` schema or validator,
  - it evaluates declared source sufficiency on top of the current `LandscapeSpec` surface,
  - it preserves legacy reproducibility by remaining a sidecar contract rather than a new required source schema.
- Locked minimum source bundle surface:
  - top-level source bundle id,
  - intended claim ceiling,
  - declared scope,
  - claim requirements,
  - landscape entries with role, source semantics mode, declared scope attachment, and primitive counts,
  - comparator set,
  - source semantics boundary,
  - richer field proposals,
  - forbidden-source import surface,
  - source adequacy reason codes.
- Locked sufficiency rules in the repo-local validator:
  - source bundles must declare at least one control landscape,
  - declared comparator sets may not be control-only,
  - candidate-continuation and bounded-collapse source bundles must require:
    - declared comparator,
    - declared holdout,
    - multi-basin context,
  - candidate-continuation and bounded-collapse source bundles must use a comparator set that includes at least one `boundary` or `holdout` landscape,
  - multi-basin requirement is satisfied only if at least one non-holdout control/boundary landscape has `basin >= 2`,
  - all landscapes must carry declared scope attachment for a passing contract.
- Locked source-semantics boundary rules:
  - `compact_kernel` entries may not declare PDE extension field names,
  - runtime-only diagnostics must remain excluded from source truth,
  - `existing_basin_ridge_valley_sufficient=true` is incompatible with `richer_source_semantics_required=true`,
  - if richer source semantics are required, every proposed field must be:
    - pre-run and geometry-bearing,
    - not already authorable by existing structure,
    - and backed by a declared direct translation path.
- Locked forbidden-import rule:
  - any presence of solved gradients, solved Hessians, solved fluxes, event conclusions, runtime caches, or hidden lowering-private blobs fails the source contract.
- Fixture choice:
  - the minimum pass fixture uses current real landscapes only:
    - `cell-1` as control,
    - `cell-3` as boundary multi-basin case,
    - `cell-0` as holdout,
  - so Step 4 is executable before Step 9 lands the dedicated P26 spindle landscapes.
- Authorability boundary note:
  - Step 4 intentionally does **not** record `authorability_check_completed`,
  - source adequacy can therefore pass before Step 4A runs,
  - richer-PDE source growth is still blocked until Step 4A and Step 3 carry the corresponding authorability result.

Verification:
- `jq . experiments/schemas/p26/p26_source_adequacy_contract_schema_v1.json >/dev/null`
- `./venv/bin/python -m py_compile experiments/scripts/p26_source_adequacy_contract.py tests/test_p26_source_adequacy_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_source_adequacy_contract.py`

Status note:
- closed at schema/fixture/test layer in:
  - `experiments/schemas/p26/p26_source_adequacy_contract_schema_v1.json`
  - `experiments/configs/p26_source_adequacy_contract_minimum_v1.json`
  - `experiments/scripts/p26_source_adequacy_contract.py`
  - `tests/test_p26_source_adequacy_contract.py`
- Step 4 result:
  - source adequacy is now a concrete machine-readable lane contract,
  - current `LandscapeSpec` kernel sufficiency versus richer-source-needed cases are explicitly representable,
  - forbidden source imports and richer-field promotion requirements are executable,
  - the contract is usable now without waiting for later canonical P26 spindle source files.

---

## **Step 4A - Authorability Gate Before Source-Surface Growth**

- [x] Define a mandatory `authorability_check` for any proposal to add richer PDE-native landscape semantics.
- [x] Require the authorability check to use a matched comparison bundle containing:
  - positive lane,
  - direct control or suppressor lane,
  - retained negative where relevant.
- [x] Require the check to answer four questions explicitly:
  - is the target distinction genuinely pre-run and geometry-bearing?
  - is it already authored by existing source structure plus declared policy?
  - is the evidence only a runtime trace classification?
  - can the distinction be carried by direct translation/lowering rather than heuristic enrichment?
- [x] Require explicit comparator-difference accounting:
  - which source families differ,
  - which remain fixed,
  - which differences are semantically authoritative.
- [x] Define authorability outcomes:
  - `existing_structure_sufficient`,
  - `source_gap_open`,
  - `runtime_only_trace`,
  - `comparison_invalid_multiple_semantic_deltas`.
- [x] Prohibit new source-field promotion when the outcome is anything other than `source_gap_open`.

Acceptance:
- New PDE-native landscape fields are introduced only after a matched authorability argument, not in reaction to interesting runtime traces alone.

Implementation details:
- Added machine-readable authorability-check schema artifact:
  - `experiments/schemas/p26/p26_authorability_check_schema_v1.json`
- Added minimum valid authorability fixture:
  - `experiments/configs/p26_authorability_check_minimum_v1.json`
- Added lightweight validator helper:
  - `experiments/scripts/p26_authorability_check_contract.py`
- Added contract tests:
  - `tests/test_p26_authorability_check_contract.py`
- Locked artifact linkage:
  - Step 4A now links back to the Step-4 source adequacy contract through:
    - `source_adequacy_contract_ref`,
    - `source_adequacy_contract_schema_id`,
    - `source_adequacy_contract_schema_version`,
    - `source_bundle_id`,
  - so authorability verdicts stay attached to the exact source bundle whose richer-field promotion is under review.
- Locked matched-comparison rules in the repo-local validator:
  - every authorability check must declare a positive lane and a direct control or suppressor lane,
  - retained negative is mandatory whenever `retained_negative_required=true`,
  - retained negative may be omitted only when `retained_negative_required=false`,
  - comparison bundle lane ids must be distinct,
  - policy/readback conditions must be matched rather than inferred informally.
- Locked authorability-question rules:
  - the four authorability questions are explicit booleans, not prose-only notes,
  - `proposal_evaluation_scope=shared_distinction_bundle` now makes those questions explicitly collective across a multi-field proposal bundle rather than ambiguously per-field,
  - `source_gap_open` is allowed only when the distinction is:
    - pre-run and geometry-bearing,
    - not already authored by existing structure,
    - not runtime-trace-only,
    - and backed by a direct translation path.
- Locked comparator-difference accounting rules:
  - semantic differences under test, held-fixed conditions, and semantically authoritative difference families are all declared explicitly,
  - `source_gap_open` requires exactly one semantically authoritative difference family,
  - multiple authoritative semantic deltas force the `comparison_invalid_multiple_semantic_deltas` outcome rather than permitting source promotion.
- Locked promotion gate:
  - `promotion_decision.promotion_allowed=true` is valid only for `authorability_outcome=source_gap_open`,
  - all other outcomes are promotion-blocking by contract,
  - outcome-specific reason codes are required for:
    - `existing_structure_sufficient`,
    - `runtime_only_trace`,
    - `comparison_invalid_multiple_semantic_deltas`.
- Fixture choice:
  - the minimum valid fixture is intentionally conservative,
  - it tests a proposed `center_coupling_bias` source field and concludes `existing_structure_sufficient`,
  - it also marks its lane identifiers as `reference_resolution_mode=conceptual_fixture`,
  - so the current fixture cannot be misread as already binding to real Step-9 landscape files,
  - so the default demonstration of Step 4A blocks source growth rather than manufacturing a new PDE-native field.
- Legacy boundary note:
  - Step 4A is a sidecar adequacy artifact only,
  - it does not mutate `LandscapeSpec`,
  - it does not make richer source fields mandatory,
  - it only governs whether new source semantics may be promoted.

Verification:
- `jq . experiments/schemas/p26/p26_authorability_check_schema_v1.json >/dev/null`
- `./venv/bin/python -m py_compile experiments/scripts/p26_authorability_check_contract.py tests/test_p26_authorability_check_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_authorability_check_contract.py`

Status note:
- closed at schema/fixture/test layer in:
  - `experiments/schemas/p26/p26_authorability_check_schema_v1.json`
  - `experiments/configs/p26_authorability_check_minimum_v1.json`
  - `experiments/scripts/p26_authorability_check_contract.py`
  - `tests/test_p26_authorability_check_contract.py`
- Step 4A result:
  - richer source-field promotion is now gated by a concrete machine-readable authorability contract,
  - matched-comparison discipline is executable rather than advisory,
  - source growth is blocked by default unless a narrowly defined `source_gap_open` verdict is earned.

---

## **Step 5 - Cross-Project Seed Reuse Decision Lock**

- [x] Record the Paper-26 reuse policy explicitly:
  - PDE-normalized `PyGRC` seeds may be reused directly as translation-aligned references,
  - rich manual `PyGRC` seeds may be reused only as PDE analogue targets, not as drop-in PDE landscapes.
- [x] Define reuse classes explicitly in the contract or runbook:
  - `translation_aligned_reference`,
  - `analogue_target`,
  - `forbidden_semantic_import`.
- [x] Pin direct-reference fixtures:
  - `cell-1.seed.yaml`,
  - `cell-4.seed.yaml`,
  - `s6-periodic-seam-ring.seed.yaml`.
- [x] Pin the first positive analogue target:
  - `grcv3-rich-v4-transfer-mediation-probe.seed.yaml`.
- [x] Pin the first suppressor/holdout comparator target:
  - `grcv3-rich-v4-center-coupling-probe.seed.yaml`.
- [x] Pin the deferred second-wave collapse target:
  - `grcv3-rich-collapse-example.seed.yaml`.
- [x] State explicitly that graph-side spark/collapse outcomes are not PDE evidence.
- [x] State explicitly that graph-side vocabulary or event labels must not be imported verbatim into PDE lane summaries unless the PDE lane independently satisfies the relevant Paper-25 and Paper-26 controls.

Acceptance:
- Cross-project reuse is explicit, bounded, and does not silently import graph-family semantics into PDE claim-making.

Status note:
- closed at the document/policy layer in:
  - `experiments/papers/26-LandscapeRepresentationInPDE-RC.md`
  - `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`
- reuse decision frozen as:
  - direct reference reuse only for PDE-normalized seeds,
  - analogue-target reuse for rich manual seeds,
  - no evidence transfer from graph-family outcomes,
  - no verbatim semantic import of graph-side labels into PDE summaries.

---

## **Step 6 - Compiler Lowering and Compiled-Field Adequacy**

- [x] Extend compiler outputs so representation-relevant diagnostics can be emitted alongside `C0` when requested.
- [x] Keep the representation-bearing rule explicit:
  - the implementation must expose the required distinctions,
  - it is not required to encode every future theoretical object directly in the source schema.
- [x] Preserve existing provenance fields and add representation-specific provenance:
  - adequacy schema version,
  - diagnostic pack version,
  - declared lane role,
  - comparator bundle id,
  - source semantics mode,
  - translation mode,
  - lowering lane,
  - semantic authority.
- [x] Define compiler-emitted diagnostic channels or sidecar reports for:
  - basin assignment seeds,
  - compatibility hints,
  - effective-measure proxies where available,
  - geometry summaries tied to declared source structure.
- [x] Require compiler outputs to preserve declared landscape meaning into artifact form, not only to generate `C0`.
- [x] Make translation/lowering mode explicit and auditable:
  - `lossless_source_normalization`,
  - `direct_translation`,
  - `explicit_enrichment`.
- [x] Define the explicit opt-in mechanism for adequacy-mode compilation:
  - top-level `representation_adequacy` block or compile-side equivalent,
  - required `representation_adequacy_version`,
  - required `diagnostic_pack`,
  - required `translation_mode`,
  - required `requested_artifacts`.
- [x] Lock default behavior:
  - absent adequacy opt-in -> ordinary Paper-15 substrate generation,
  - present adequacy opt-in -> requested adequacy bundle must be emitted or fail closed.
- [x] Add explicit backward-compatibility acceptance gate:
  - current canonical landscape specs remain schema-valid without P26 additions,
  - current compiler outputs remain reproducible when adequacy opt-in is absent,
  - current simulator/load paths remain behavior-identical when adequacy opt-in is absent.
- [x] Require fail-closed behavior if a lane declared as `direct_translation` would fall back to heuristic or mixed semantic lowering.
- [x] Prohibit silent promotion of `explicit_enrichment` outputs into the same evidence class as direct source carriage.
- [x] Add fail-closed behavior when a requested adequacy artifact cannot be emitted.
- [x] Keep backward compatibility:
  - current Paper-15 compiler use remains valid for substrate generation,
  - richer adequacy outputs are opt-in or explicitly versioned.

Acceptance:
- Compiler lowering becomes representation-bearing without turning the source schema into the sole storage location for every future diagnostic.

Implementation details:
- Added machine-readable compile-side opt-in schema artifact:
  - `experiments/schemas/p26/p26_representation_adequacy_optin_schema_v1.json`
- Added machine-readable compiled-field adequacy sidecar schema artifact:
  - `experiments/schemas/p26/p26_compiled_field_adequacy_report_schema_v1.json`
- Added minimum valid opt-in fixture:
  - `experiments/configs/p26_representation_adequacy_optin_minimum_v1.json`
- Added lightweight validator helper:
  - `experiments/scripts/p26_representation_adequacy_contract.py`
- Added lightweight sidecar validator helper:
  - `experiments/scripts/p26_compiled_field_adequacy_report_contract.py`
- Extended compiler artifact emission in:
  - `experiments/scripts/landscape_compiler_core.py`
  - `experiments/scripts/build_coherence_landscape.py`
- Extended compiler contract tests:
  - `tests/test_p26_representation_adequacy_contract.py`
  - `tests/test_p26_compiled_field_adequacy_report_contract.py`
  - `tests/test_landscape_compiler_contract.py`
- Locked the compatibility boundary in code:
  - no changes to `LandscapeSpec` validation were required,
  - adequacy opt-in is compile-side only,
  - absent opt-in preserves the legacy `init_field.npz` plus `meta.json` path unchanged.
- Locked the opt-in contract:
  - required:
    - `representation_adequacy_version`,
    - `diagnostic_pack_version`,
    - `declared_lane_role`,
    - `matched_comparator_bundle_id`,
    - `source_bundle_id`,
    - `source_adequacy_contract_ref`,
    - `source_semantics_mode`,
    - `translation_mode`,
    - `lowering_lane`,
    - `semantic_authority`,
    - `requested_artifacts`,
    - `fail_closed=true`,
  - `diagnostic_pack_version` is now syntax-checked as `p26_diag_pack_vN`,
  - invalid translation/authority combinations now fail before artifact emission.
- Added compiler-emitted P26 sidecar report:
  - `p26_compiled_field_adequacy_report.json`
  - emitted only when adequacy opt-in is present,
  - records:
    - translation/lowering provenance,
    - semantic authority,
    - source bundle and comparator bundle linkage,
    - requested vs emitted adequacy artifacts,
    - interpretation cautions for non-direct-source modes.
- Added first-wave compile-side adequacy reports:
  - `basin_assignment_seed_report`,
  - `compatibility_hints_report`,
  - `effective_measure_proxy_report`,
  - `geometry_summary_report`.
- Locked fail-closed behavior:
  - invalid adequacy requests now raise before sidecar emission,
  - requested adequacy reports are emitted together inside the sidecar or compilation fails,
  - the tested compiler error catalog now covers:
    - `fail_closed=false`,
    - invalid translation/authority combinations,
    - duplicate requested artifacts,
    - malformed diagnostic-pack version.
- Representation-bearing rule in implementation:
  - Step 6 does not invent runtime semantics,
  - it preserves declared source structure into auditable compile artifacts so later Steps 7-11 can build on a stable lowering/provenance surface.

Verification:
- `jq . experiments/schemas/p26/p26_representation_adequacy_optin_schema_v1.json >/dev/null`
- `./venv/bin/python -m py_compile experiments/scripts/p26_representation_adequacy_contract.py experiments/scripts/landscape_compiler_core.py experiments/scripts/build_coherence_landscape.py tests/test_p26_representation_adequacy_contract.py tests/test_landscape_compiler_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_representation_adequacy_contract.py tests/test_landscape_compiler_contract.py`

Status note:
- closed at schema/fixture/compiler/test layer in:
  - `experiments/schemas/p26/p26_representation_adequacy_optin_schema_v1.json`
  - `experiments/configs/p26_representation_adequacy_optin_minimum_v1.json`
  - `experiments/scripts/p26_representation_adequacy_contract.py`
  - `experiments/scripts/landscape_compiler_core.py`
  - `experiments/scripts/build_coherence_landscape.py`
  - `tests/test_p26_representation_adequacy_contract.py`
  - `tests/test_landscape_compiler_contract.py`
- Step 6 result:
  - the compiler now has a versioned, opt-in adequacy lowering surface,
  - default Paper-15 compile behavior remains unchanged,
  - compile-side provenance and first-wave representation-bearing sidecars are now auditable and executable.

---

## **Step 7 - Runtime Geometry-Bearing Diagnostics Package**

- [x] Define the minimum runtime diagnostics family for `26A` lanes:
  - effective-measure or support-contraction proxy,
  - basin assignment or compatibility map,
  - curvature/Hessian/soft-mode proxy,
  - readback/flux-aligned diagnostic,
  - transition-window summaries.
- [x] Separate diagnostics into:
  - direct runtime measurements,
  - bounded proxies,
  - open-formal-target placeholders.
- [x] Require each diagnostic to declare its evidence class and interpretation boundary.
- [x] Require each diagnostic to declare its diagnostic type explicitly:
  - `direct_measurement`,
  - `bounded_proxy`,
  - `open_target_placeholder`.
- [x] Require direct linkage from diagnostics back to declared scope:
  - family,
  - anchor,
  - tuple,
  - comparator condition.
- [x] Define a minimum diagnostic-proxy floor so the first adequacy lane does not invent local proxy choices ad hoc:
  - effective measure:
    - thresholded support area `A(theta, t) = area where C(x, t) > theta`,
    - reported with peak `C_max(t)`,
  - curvature or soft-mode:
    - discrete Laplacian or second-difference proxy on `C`,
    - reported as RMS, max absolute value, and anchor-site value,
  - basin compatibility:
    - declared adjacency/compatibility table with statuses
      `adjacent | corridor_linked | ridge_separated | ambiguous`,
  - readback or flux:
    - signed net transfer across declared inlet/outlet sections or basin-interface bands.
- [x] Require each canonical lane to declare:
  - threshold choice for effective-measure proxy,
  - spatial support used for flux/readback summaries,
  - anchor selection rule for monitored-site curvature reporting.
- [x] Add explicit diagnostic-anchor metadata when measurements are tied to a monitored interior or basin-local site:
  - declared primitive or basin id,
  - derived monitoring site id,
  - realization method for that site.
- [x] Define missing-diagnostic reason codes and downgrade rules.
- [x] Keep the final closure functional and final Hessian object explicitly open.

Acceptance:
- Future lanes expose geometry-bearing distinctions without pretending that open formal targets are already resolved objects.

Implementation details:
- Added machine-readable runtime diagnostics package schema artifact:
  - `experiments/schemas/p26/p26_runtime_geometry_diagnostics_package_schema_v1.json`
- Added minimum valid runtime diagnostics fixture:
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_minimum_v1.json`
- Added lightweight validator helper:
  - `experiments/scripts/p26_runtime_geometry_diagnostics_contract.py`
- Added runtime diagnostics package builder:
  - `experiments/scripts/p26_build_runtime_geometry_diagnostics_package.py`
- Added contract tests:
  - `tests/test_p26_runtime_geometry_diagnostics_contract.py`
- Locked the runtime package boundary:
  - Step 7 is a sidecar diagnostics contract, not a mutation of simulator core semantics,
  - it links back to the Step-6 compiled-field adequacy report rather than re-declaring compile provenance locally,
  - it can validate placeholder diagnostics explicitly where Step 8 artifacts are not yet attached.
- Locked required package surface:
  - one required entry each for:
    - effective measure,
    - basin compatibility,
    - curvature/soft-mode,
    - readback/flux,
    - transition-window summary,
  - each entry must declare:
    - diagnostic type,
    - evidence class,
    - interpretation boundary,
    - artifact reference,
    - scope/comparator linkage,
    - anchor metadata,
    - status and typed summary surface.
- Locked evidence-class discipline:
  - effective measure and basin compatibility may be compile-attached proxies,
  - curvature/soft-mode may be an offline proxy,
  - readback/flux may be a runtime hook-stream measurement or an explicit placeholder,
  - transition windows may be explicit `open_target_placeholder` entries until Step 8 lands,
  - placeholders are now valid only when both evidence class and status are marked as placeholders.
- Added executable package assembly path:
  - the builder consumes:
    - a Step-6 `p26_compiled_field_adequacy_report.json`,
    - a `k_terms_summary.json`,
    - an optional transition-window summary,
    - and an optional runtime telemetry evidence summary for readback/flux,
  - then emits a contract-valid runtime diagnostics package.
- Locked Step-6 to Step-7 cross-validation:
  - when the compiled-field adequacy report ref resolves locally,
  - diagnostic-pack version and provenance fields are cross-checked against the Step-6 sidecar,
  - `required_diagnostic_channels_emitted=true` is now required on the referenced Step-6 sidecar,
  - Step 7 now also requires the referenced Step-6 sidecar to actually contain the compile-side reports it consumes,
  - so runtime-package provenance drift is caught instead of trusted.
- Locked stricter contract validation:
  - numeric ranges are now checked for effective-measure fractions, thresholds, RMS values, and overlap fractions,
  - local JSON artifact refs are now syntax-checked and JSON-pointer-validated when they resolve to repo-local files,
  - placeholder diagnostics now require matching claim-readiness blocker language instead of leaving blocker coverage implicit.
- Current minimum executable behavior:
  - effective measure is sourced from the Step-6 effective-support proxy,
  - basin compatibility is sourced from the Step-6 compatibility-hints report,
  - curvature/soft-mode is sourced from the existing K-term xi proxy,
  - readback/flux uses runtime `simulation-v22-cuda.py` hook-stream telemetry when supplied,
  - otherwise readback/flux falls back to the K-term zeta proxy when available or an explicit placeholder,
  - transition-window summary becomes an explicit placeholder unless a runtime window artifact is supplied.
- Locked fail-closed builder inputs:
  - malformed or drifted K-term summaries now fail instead of silently defaulting missing values to zero,
  - malformed transition-window summaries now fail instead of being embedded loosely,
  - missing compile-side proxy reports now fail before a Step-7 package is emitted.
- Interpretation boundary note:
  - Step 7 still does **not** pretend that xi/zeta proxies are final Hessian or event-resolved flux objects,
  - it records them as bounded proxies so later claim language remains gated correctly.

Verification:
- `jq . experiments/schemas/p26/p26_runtime_geometry_diagnostics_package_schema_v1.json >/dev/null`
- `./venv/bin/python -m py_compile experiments/scripts/p26_runtime_geometry_diagnostics_contract.py experiments/scripts/p26_build_runtime_geometry_diagnostics_package.py tests/test_p26_runtime_geometry_diagnostics_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_runtime_geometry_diagnostics_contract.py`

Status note:
- closed at schema/fixture/builder/test layer in:
  - `experiments/schemas/p26/p26_runtime_geometry_diagnostics_package_schema_v1.json`
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_minimum_v1.json`
  - `experiments/scripts/p26_runtime_geometry_diagnostics_contract.py`
  - `experiments/scripts/p26_build_runtime_geometry_diagnostics_package.py`
  - `tests/test_p26_runtime_geometry_diagnostics_contract.py`
- Step 7 result:
  - the runtime geometry-bearing diagnostics surface is now a concrete machine-readable package,
  - Step 6 compile-side artifacts can now be carried forward into a typed Step 7 package,
  - open targets remain explicit placeholders instead of being silently treated as resolved diagnostics.
- Canonical spindle telemetry update:
  - the positive and holdout spindle lanes were run through `simulations/active/simulation-v22-cuda.py` with compiled P26 init fields,
  - positive run: seed `2601`, 600 headless steps, runtime high-flux relaxation window `1..38`,
  - holdout run: seed `2602`, 600 headless steps, runtime high-flux relaxation window `1..46`,
  - the Step-7 packages now use direct runtime readback/flux telemetry and direct transition-window summaries,
  - this clears the Step-7 placeholder diagnostics for those two spindle lanes without upgrading them into semantic-transfer claims.

---

## **Step 8 - Event Lifecycle and Artifact Package Contract**

- [x] Define a standard artifact pack for representation-adequacy lanes.
- [x] Require:
  - time-resolved field dumps,
  - basin/compatibility artifacts,
  - aligned diagnostic summaries,
  - event lifecycle artifacts,
  - retained negative/counterexample artifacts.
- [x] Define event lifecycle outputs to include:
  - pre-event ambiguity or precursor state,
  - transition window,
  - post-event persistence window,
  - retained non-selected or counterexample lanes.
- [x] Operationalize pre-event ambiguity tightly enough for later collapse interpretation:
  - ambiguity must be declared relative to matched alternatives in scope,
  - not merely inferred from visually unstable dynamics.
- [x] Require artifact-rooted manifests and reconstruction metadata.
- [x] Require concentration-caution annotations where fixed-grid intensity bears interpretive weight.
- [x] Require artifact review pass before any lane is promoted from representation-development to claim-ready audit.
- [x] Require the artifact manifest to record:
  - source bundle id,
  - matched comparator bundle id,
  - translation/lowering mode,
  - semantic authority,
  - diagnostic pack version,
  - certificate version,
  - runtime code surface (`simulation-v22-cuda.py` for the current P26 implementation lane).
- [x] Add structured snapshot-sidecar support when scalar summaries are insufficient to reconstruct the relevant state transition honestly.

Acceptance:
- A lane cannot appear “collapse-capable” or “split-capable” from endpoint snapshots alone.

Implementation details:
- Added machine-readable event lifecycle summary schema artifact:
  - `experiments/schemas/p26/p26_event_lifecycle_summary_schema_v1.json`
- Added machine-readable manifest-backed event artifact package schema artifact:
  - `experiments/schemas/p26/p26_event_artifact_package_schema_v1.json`
- Added supporting schema artifacts for the concrete Step-8 fixture surfaces:
  - `experiments/schemas/p26/p26_event_window_bundle_schema_v1.json`
  - `experiments/schemas/p26/p26_time_resolved_field_dump_manifest_schema_v1.json`
  - `experiments/schemas/p26/p26_structured_snapshot_sidecar_schema_v1.json`
- Added minimum valid fixtures:
  - `experiments/configs/p26_event_lifecycle_summary_minimum_v1.json`
  - `experiments/configs/p26_event_artifact_package_minimum_v1.json`
- Added supporting repo-local fixture artifacts so Step 8 refs resolve concretely:
  - `experiments/configs/p26_event_window_bundle_minimum_v1.json`
  - `experiments/configs/p26_time_resolved_field_dump_manifest_minimum_v1.json`
  - `experiments/configs/p26_structured_snapshot_sidecar_minimum_v1.json`
- Added lightweight validator helpers:
  - `experiments/scripts/p26_event_lifecycle_contract.py`
  - `experiments/scripts/p26_event_artifact_package_contract.py`
- Added manifest builder:
  - `experiments/scripts/p26_build_event_artifact_package.py`
- Added contract tests:
  - `tests/test_p26_event_lifecycle_contract.py`
  - `tests/test_p26_event_artifact_package_contract.py`
- Locked the Step-8 evidence style to the stronger `24D/20` pattern:
  - Step 8 artifacts are manifest-backed lineage/reference evidence surfaces,
  - they use:
    - `declared_artifacts`,
    - `artifact_hashes`,
    - proof-role indexing,
    - and evidence-index coverage,
  - they do **not** silently become the sole interpretation authority.
- Locked event-lifecycle structure:
  - `pre_event_ambiguity`,
  - `transition_window`,
  - `post_event_persistence`,
  - and `retained_negative`
  are now explicit typed surfaces rather than narrative-only notes.
- Locked event-lifecycle lineage:
  - the Step-8 lifecycle summary now records both:
    - the Step-7 runtime diagnostics package reference,
    - and the Step-3 adequacy certificate reference,
  - so runtime/package/certificate provenance cannot drift silently.
- Locked pre-event ambiguity discipline:
  - available ambiguity windows must be declared relative to matched alternatives,
  - matched alternative ids are required,
  - placeholder ambiguity must remain explicit and blocker-tagged.
- Locked artifact-package provenance:
  - Step 8 cross-validates against:
    - the Step-7 runtime diagnostics package,
    - the Step-8 event lifecycle summary,
    - and the Step-3 adequacy certificate,
  - so source bundle, comparator bundle, translation/lowering mode, semantic authority, and diagnostic-pack version must stay aligned.
- Locked runtime-code provenance:
  - the artifact package now records the runtime code surface explicitly under `runtime_code`,
  - current implementation defaults that field to:
    - `simulations/active/simulation-v22-cuda.py`
    - with matching `sim_script_name=simulation-v22-cuda.py`.
- Locked review gating:
  - `artifact_review_status=ready_for_claim_audit` now requires:
    - review completion,
    - non-placeholder lifecycle status,
    - time-resolved field dumps,
    - and aligned/event artifacts present,
    - no remaining lifecycle claim-readiness blockers,
    - `certificate_status=pass` on the referenced Step-3 certificate,
    - `claim_control_compatibility.surface_status=pass` on the referenced Step-3 certificate,
  - otherwise the package remains `exploratory_only` or `review_required`.
- Locked lifecycle/certificate fail-closed validation:
  - standalone Step-8 package validation now runs full validation on referenced lifecycle and certificate JSONs when those refs resolve locally,
  - artifact review can no longer erase lifecycle blockers such as relaxation-window-not-transfer boundaries,
  - a reviewed artifact package can no longer become claim-audit-ready while its Step-3 certificate still records downgrade or incomplete-artifact status.
- Locked structured reconstruction support:
  - reconstruction metadata is now explicit,
  - concentration cautions are attached to declared artifacts,
  - structured snapshot sidecars are first-class declared artifacts when scalar summaries are insufficient.
- Locked placeholder-reference interpretation:
  - unresolved strings such as `step8_pending_transition` and `step8_pending_persistence`
  are explicit placeholder tokens for not-yet-attached artifacts,
  - they are not to be read as broken local-path refs.
- Implementation note:
  - Step 8 stays additive and sidecar-only,
  - no simulator default behavior was changed,
  - the manifest simply records and audits the event/evidence surface around the current `simulation-v22-cuda.py` lane.

Verification:
- `jq . experiments/schemas/p26/p26_event_lifecycle_summary_schema_v1.json >/dev/null`
- `jq . experiments/schemas/p26/p26_event_artifact_package_schema_v1.json >/dev/null`
- `./venv/bin/python -m py_compile experiments/scripts/p26_event_lifecycle_contract.py experiments/scripts/p26_event_artifact_package_contract.py experiments/scripts/p26_build_event_artifact_package.py tests/test_p26_event_lifecycle_contract.py tests/test_p26_event_artifact_package_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_event_lifecycle_contract.py tests/test_p26_event_artifact_package_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_*.py`

Status note:
- closed at schema/fixture/builder/test layer in:
  - `experiments/schemas/p26/p26_event_lifecycle_summary_schema_v1.json`
  - `experiments/schemas/p26/p26_event_artifact_package_schema_v1.json`
  - `experiments/configs/p26_event_lifecycle_summary_minimum_v1.json`
  - `experiments/configs/p26_event_artifact_package_minimum_v1.json`
  - `experiments/scripts/p26_event_lifecycle_contract.py`
  - `experiments/scripts/p26_event_artifact_package_contract.py`
  - `experiments/scripts/p26_build_event_artifact_package.py`
  - `tests/test_p26_event_lifecycle_contract.py`
  - `tests/test_p26_event_artifact_package_contract.py`
- Step 8 result:
  - P26 now has a typed event-lifecycle summary and a manifest-backed evidence package,
  - the package follows the stronger lineage/hash/proof-role discipline used in `24D`-adjacent evidence workflows,
  - runtime event evidence is now auditable without silently upgrading endpoint snapshots into claim-ready authority.
- Canonical spindle telemetry update:
  - positive and holdout spindle lanes now have lane-local time-resolved field-dump manifests, event-window bundles, structured snapshot sidecars, and retained-negative comparison evidence,
  - lifecycle status for both spindle lanes is now `windowed_measurement`,
  - event artifact packages remain `review_required` after artifact review because certificate and claim-boundary blockers remain,
  - the event windows are explicitly interpreted as high-flux relaxation windows, not semantic transfer/continuation witnesses.
- Paper-25 envelope review:
  - recorded in `experiments/configs/p26_canonical_spindle_p25_envelope_review_v1.json`,
  - the `simulation-v22-cuda.py` envelope is aligned for bounded P26 representation-development telemetry,
  - it is not aligned for Paper-25 commitment, collapse, spark, split, or semantic-transfer claims,
  - main blockers are different positive/holdout seeds, single-run 600-step lanes, Appendix-C event/action/split disabled, `v_guard` claim gate disabled, and no 25M closure-functional object.

---

## **Step 9 - Canonical P26 Lane Package**

- [x] Define one canonical minimum viable representation-adequacy lane bundle containing:
  - one robust control,
  - one multi-basin boundary case,
  - one retained holdout.
- [x] Define and freeze a control-lane selection rule:
  - PDE-native and already governed,
  - stable and reproducible,
  - interpretively conservative,
  - clean diagnostic baseline,
  - comparator-compatible,
  - simple enough that upgrades remain visible.
- [x] Require matched policy/readback conditions across the bundle.
- [x] Require matched diagnostic pack across the bundle.
- [x] Require explicit comparator linkage and retained-negative reporting.
- [x] Require matched semantic-authority annotations across the bundle:
  - same translation mode unless the discriminant question is explicitly about translation mode,
  - same lowering lane unless the discriminant question is explicitly about lowering policy,
  - same diagnostic pack version.
- [x] Require one declared discriminant question per canonical bundle:
  - what distinction is this bundle trying to expose?
- [x] Require one explicit counterexample-role field per bundle:
  - which lane is positive,
  - which lane is retained negative,
  - what stronger inference the retained negative is meant to block.
- [x] Define the bundle as the preferred first implementation target before any wider expansion.
- [x] State explicitly that one honest representation-adequacy lane matters more than a broad thin sweep.
- [x] Record the preferred first-wave bundle:
  - control/reference lane:
    - `configs/landscapes/cell-1.json`,
  - positive analogue target:
    - `configs/landscapes/p26-spindle-transfer-mediation.json`
    - inspired by `grcv3-rich-v4-transfer-mediation-probe.seed.yaml`,
  - suppressor/holdout comparator:
    - `configs/landscapes/p26-spindle-center-coupling-blocked.json`
    - inspired by `grcv3-rich-v4-center-coupling-probe.seed.yaml`.
- [x] Record the deferred second-wave target:
  - `configs/landscapes/p26-branch-ordered-collapse-probe.json`
  - inspired by `grcv3-rich-collapse-example.seed.yaml`.
- [x] Attach first-pass sketch requirements for `p26-spindle-transfer-mediation.json`:
  - left/right reservoir basins,
  - upper/lower shell basins,
  - central spindle core basin,
  - north/south clamp ridges,
  - west/east inlet-outlet valleys,
  - PDE-native positive mediation bias through asymmetric confinement/support rather than explicit solved transfer declarations.
- [x] Record the intended interpretation boundary for the first spindle analogue:
  - this sketch is an authorability test inside current PDE-native primitives first,
  - if the asymmetry can be authored through placement, radius, ridge confinement, and valley shaping, no new source field is justified,
  - if it cannot, that failure becomes evidence for a real source-side gap rather than a reason to import graph semantics directly.
- [x] Attach first-pass sketch requirements for `p26-spindle-center-coupling-blocked.json`:
  - same gross layout as positive analogue,
  - stronger north/south center guarding,
  - reduced center-mediated compatibility,
  - expected role: retained negative rather than improved default.
- [x] Record first-control rejection notes:
  - reject `configs/landscapes/s6-periodic-seam-ring.json` as first control because it is already a holdout/unlock boundary family and too semantically loaded,
  - reject `configs/landscapes/cell-0.json` as first control because it is too thin for the preferred multi-basin analogue package,
  - reject `configs/landscapes/cell-4.json` as first control because it is too complex for the first diagnostic baseline.

Acceptance:
- The program has one clear, bounded first target for Paper-26 implementation rather than an open-ended landscape expansion.

Implementation details:
- Added concrete first-wave canonical spindle landscape configs:
  - `configs/landscapes/p26-spindle-transfer-mediation.json`
  - `configs/landscapes/p26-spindle-center-coupling-blocked.json`
- Added canonical bundle-scoped Step-4/4A sidecar fixtures:
  - `experiments/configs/p26_source_adequacy_contract_canonical_bundle_v1.json`
  - `experiments/configs/p26_authorability_check_canonical_bundle_v1.json`
- Added per-lane adequacy opt-in declarations so the three canonical lanes carry matched:
  - policy/readback condition,
  - diagnostic pack version,
  - translation mode,
  - lowering lane,
  - semantic authority
  under explicit machine-readable provenance:
  - `experiments/configs/p26_representation_adequacy_optin_canonical_control_v1.json`
  - `experiments/configs/p26_representation_adequacy_optin_canonical_positive_v1.json`
  - `experiments/configs/p26_representation_adequacy_optin_canonical_holdout_v1.json`
- Added an anchored control-lane Step-3/6/7/8 sidecar chain for the canonical bundle:
  - `experiments/configs/p26_landscape_adequacy_certificate_canonical_control_v1.json`
  - `experiments/configs/p26_compiled_field_adequacy_report_canonical_control_v1.json`
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_control_v1.json`
  - `experiments/configs/p26_event_lifecycle_summary_canonical_control_v1.json`
  - `experiments/configs/p26_event_artifact_package_canonical_control_v1.json`
- Added lane-local Step-3/6/7/8 sidecar chains for the two PDE-native spindle lanes:
  - positive spindle:
    - `experiments/configs/p26_landscape_adequacy_certificate_canonical_positive_v1.json`
    - `experiments/configs/p26_compiled_field_adequacy_report_canonical_positive_v1.json`
    - `experiments/configs/p26_k_terms_summary_canonical_positive_v1.json`
    - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_positive_v1.json`
    - `experiments/configs/p26_event_lifecycle_summary_canonical_positive_v1.json`
    - `experiments/configs/p26_event_artifact_package_canonical_positive_v1.json`
  - retained holdout:
    - `experiments/configs/p26_landscape_adequacy_certificate_canonical_holdout_v1.json`
    - `experiments/configs/p26_compiled_field_adequacy_report_canonical_holdout_v1.json`
    - `experiments/configs/p26_k_terms_summary_canonical_holdout_v1.json`
    - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_holdout_v1.json`
    - `experiments/configs/p26_event_lifecycle_summary_canonical_holdout_v1.json`
    - `experiments/configs/p26_event_artifact_package_canonical_holdout_v1.json`
- Added the machine-readable Step-9 canonical bundle contract:
  - schema:
    - `experiments/schemas/p26/p26_canonical_lane_bundle_schema_v1.json`
  - validator:
    - `experiments/scripts/p26_canonical_lane_bundle_contract.py`
  - minimum canonical fixture:
    - `experiments/configs/p26_canonical_lane_bundle_minimum_v1.json`
  - tests:
    - `tests/test_p26_canonical_lane_bundle_contract.py`
- Locked executable Step-9 bundle rules:
  - exactly one control, one boundary-positive analogue, and one holdout lane,
  - matched policy/readback condition across all three lanes,
  - matched diagnostic pack version across all three lanes,
  - matched translation/lowering/semantic-authority annotations across all three lanes,
  - explicit comparator linkage from every lane to the other two lanes,
  - explicit retained-negative reporting at bundle level,
  - source-adequacy and authorability refs cross-validated against the canonical lane ids,
  - control lane must carry an attached Step-3/6/7/8 sidecar chain so the bundle is not paper-only.
- Cardinality note:
  - the Step-9 schema intentionally freezes a three-lane canonical bundle in `v1`,
  - wider bundles such as dual-holdout or expanded comparator bundles are deferred to a later schema/version decision rather than silently stretching the canonical contract.
- Implementation note:
  - the canonical bundle is intentionally honest about maturity:
  - `cell-1` is attached through Step 8 as the governed baseline,
  - the two spindle lanes are authored concretely, opt-in declared, and now have lane-local Step-3/6/7/8 sidecar chains,
  - CUDA runtime telemetry, flux/readback evidence, and event windows are now attached for both spindle lanes,
  - but they remain `artifact_incomplete` until Step-3 certificate/claim-control blockers and later claim audit are resolved.

Verification:
- `jq . experiments/schemas/p26/p26_canonical_lane_bundle_schema_v1.json >/dev/null`
- `./venv/bin/python -m py_compile experiments/scripts/p26_canonical_lane_bundle_contract.py tests/test_p26_canonical_lane_bundle_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_canonical_lane_bundle_contract.py`

Status note:
- closed at schema/config/fixture/test layer in:
  - `configs/landscapes/p26-spindle-transfer-mediation.json`
  - `configs/landscapes/p26-spindle-center-coupling-blocked.json`
  - `experiments/configs/p26_source_adequacy_contract_canonical_bundle_v1.json`
  - `experiments/configs/p26_authorability_check_canonical_bundle_v1.json`
  - `experiments/configs/p26_representation_adequacy_optin_canonical_control_v1.json`
  - `experiments/configs/p26_representation_adequacy_optin_canonical_positive_v1.json`
  - `experiments/configs/p26_representation_adequacy_optin_canonical_holdout_v1.json`
  - `experiments/configs/p26_landscape_adequacy_certificate_canonical_control_v1.json`
  - `experiments/configs/p26_compiled_field_adequacy_report_canonical_control_v1.json`
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_control_v1.json`
  - `experiments/configs/p26_event_lifecycle_summary_canonical_control_v1.json`
  - `experiments/configs/p26_event_artifact_package_canonical_control_v1.json`
  - `experiments/configs/p26_landscape_adequacy_certificate_canonical_positive_v1.json`
  - `experiments/configs/p26_compiled_field_adequacy_report_canonical_positive_v1.json`
  - `experiments/configs/p26_k_terms_summary_canonical_positive_v1.json`
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_positive_v1.json`
  - `experiments/configs/p26_event_lifecycle_summary_canonical_positive_v1.json`
  - `experiments/configs/p26_event_artifact_package_canonical_positive_v1.json`
  - `experiments/configs/p26_landscape_adequacy_certificate_canonical_holdout_v1.json`
  - `experiments/configs/p26_compiled_field_adequacy_report_canonical_holdout_v1.json`
  - `experiments/configs/p26_k_terms_summary_canonical_holdout_v1.json`
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_holdout_v1.json`
  - `experiments/configs/p26_event_lifecycle_summary_canonical_holdout_v1.json`
  - `experiments/configs/p26_event_artifact_package_canonical_holdout_v1.json`
  - `experiments/schemas/p26/p26_canonical_lane_bundle_schema_v1.json`
  - `experiments/scripts/p26_canonical_lane_bundle_contract.py`
  - `experiments/configs/p26_canonical_lane_bundle_minimum_v1.json`
  - `tests/test_p26_canonical_lane_bundle_contract.py`
- first-wave bundle is now machine-readable and executable as:
  - control: `cell-1`
  - positive analogue: `p26-spindle-transfer-mediation`
  - retained negative: `p26-spindle-center-coupling-blocked`
- control-lane decision remains frozen with rejection notes for:
  - `s6-periodic-seam-ring`
  - `cell-0`
  - `cell-4`

---

## **Step 10 - Representation Failure-Mode Checks**

- [x] Encode Paper-26 failure modes as explicit audit checks:
  - concentration without aggregation-vs-contraction discrimination,
  - named basins without compatibility mapping,
  - transition-like outputs without time-resolved windows,
  - morphology-only comparison without curvature/soft-mode diagnostics,
  - recovered positives without matched negatives,
  - visually compelling outputs that fail claim-language gates,
  - diagnostics present but not comparator-linked to declared scope,
  - explicit enrichment silently treated as direct translation,
  - unsupported extension blocks reinterpreted as neutral truth,
  - new source vocabulary promoted from runtime traces without an authorability pass,
  - comparator bundles invalid because multiple semantic families changed at once,
  - source/lowering payloads smuggle solved runtime facts such as event counts, solved fluxes, solved Hessians, solved tensors, solved basin assignments, or "collapse happened" labels,
  - expected selectors, expected-region caches, or source-side motif targets treated as runtime evidence,
  - visuals or reviewed-catalog summaries treated as evidence without replay-backed telemetry or selector diagnostics,
  - latest-session or strongest-looking session treated as highest-authority evidence without catalog status review,
  - legacy or superseded analogue evidence reused as accepted current evidence,
  - source vocabulary or extension fields silently activate new runtime behavior without an explicit opt-in mode,
  - PyGRC-to-PDE numeric coefficient transfer treated as validated parameter equivalence rather than regime-family analogy.
- [x] Require at least one explicit failure-mode audit per canonical lane.
- [x] Add explicit authority-status mapping for imported or analogue evidence:
  - `accepted`,
  - `strong_candidate`,
  - `candidate`,
  - `diagnostic`,
  - `diagnostic_comparator`,
  - `superseded`,
  - `rejected`,
  - `needs_rerun`.
- [x] Require `strong_candidate`, `candidate`, `diagnostic`, `diagnostic_comparator`, `superseded`, `rejected`, and `needs_rerun` records to remain downgrade/blocker inputs rather than accepted claim support.
- [x] Require source/lowering expectation checks to distinguish:
  - declared expected selector,
  - lowered expected-region cache,
  - emitted diagnostic channel,
  - measured runtime/telemetry result,
  - reviewed evidence status.
- [x] Emit representation-failure rows and reason codes in summaries.
- [x] Route failure outcomes into:
  - downgrade,
  - missing-artifact remediation,
  - source upgrade required,
  - diagnostic upgrade required,
  - selector validation required,
  - telemetry/artifact replay required,
  - legacy-evidence quarantine required,
  - explicit runtime-mode opt-in required.

Acceptance:
- “The model runs” is no longer sufficient to treat a PDE lane as representation-ready.

Implementation details:
- Added machine-readable representation failure-mode audit schema artifact:
  - `experiments/schemas/p26/p26_representation_failure_audit_schema_v1.json`
- Added minimum canonical failure-audit fixture:
  - `experiments/configs/p26_representation_failure_audit_minimum_v1.json`
- Added lightweight validator helper:
  - `experiments/scripts/p26_representation_failure_audit_contract.py`
- Added contract tests:
  - `tests/test_p26_representation_failure_audit_contract.py`
- Locked Step-10 audit boundary:
  - Step 10 consumes the Step-9 canonical lane bundle,
  - it does not mutate simulator behavior,
  - it does not decide final claim readiness,
  - it emits downgrade/remediation status so Step 11 can perform the claim-readiness audit.
- Locked required lane-check surface:
  - every lane audit must cover the required failure checks:
    - `concentration_vs_support_contraction`,
    - `basin_compatibility_mapping`,
    - `transition_window_observability`,
    - `curvature_soft_mode_diagnostics`,
    - `retained_negative_comparator`,
    - `claim_language_gate`,
    - `translation_authority_boundary`,
    - `authorability_before_source_growth`,
    - `source_result_smuggling`,
    - `expectation_surface_not_evidence`,
    - `catalog_status_authority`,
    - `runtime_mode_optin_boundary`,
    - `parameter_family_bridge_boundary`.
- Locked cross-artifact linkage:
  - the audit references `experiments/configs/p26_canonical_lane_bundle_minimum_v1.json`,
  - validator cross-checks bundle id, source bundle id, comparator bundle id, diagnostic-pack version, canonical lane ids, and lane statuses,
  - a lane cannot pass Step 10 before its Step-9 lane status is `representation_ready_for_claim_audit`.
- Locked failure-row semantics:
  - each check records:
    - check id,
    - category,
    - status,
    - severity,
    - reason codes,
    - evidence refs,
    - remediation route,
    - notes.
  - failing or artifact-blocked checks must carry reason codes and a non-`none` remediation route.
- Locked PyGRC-updated evidence-authority rules:
  - expected selectors, expected-region caches, lowering manifests, and source motif targets cannot be marked as claim-support evidence,
  - visuals cannot be primary evidence,
  - reviewed catalogs summarize evidence but do not replace replay artifacts,
  - `accepted` is the only catalog status that can ever be claim-support eligible,
  - `strong_candidate`, `candidate`, `diagnostic`, `diagnostic_comparator`, `superseded`, `rejected`, and `needs_rerun` remain downgrade/blocker statuses.
- Locked source-result smuggling guard:
  - source payload audits fail if runtime-result keys or hidden lowering-private blobs are present,
  - this covers PyGRC-style forbidden imports such as event counts, solved fluxes, solved Hessians, solved tensors, solved basin assignments, and solved event conclusions.
- Locked legacy/runtime-mode compatibility:
  - `runtime_code_surface_match_required=true`,
  - current fixture records `simulations/active/simulation-v22-cuda.py`,
  - any runtime-active future P26 mode must be explicit, opt-in, and default-off,
  - absent such opt-in, P26 sidecars remain non-mutating.
- Locked cross-family transfer boundary:
  - PyGRC entries may be recorded as methodological references or analogue targets,
  - they cannot be used as PDE claim support unless scope, runtime code surface, and diagnostic-pack version match,
  - numeric coefficient transfer is explicitly rejected in favor of regime-family or motif-target transfer.
- Current minimum audit result:
  - control lane:
    - `missing_artifact_remediation_required`,
    - because event-window/claim gate evidence is still incomplete,
  - positive spindle lane:
    - `missing_artifact_remediation_required`,
    - because its lane-local Step 3/6/7/8 chain now has telemetry evidence and artifact review but Step-8 remains `review_required` on certificate/claim-boundary blockers,
  - holdout spindle lane:
    - `missing_artifact_remediation_required`,
    - because its lane-local Step 3/6/7/8 chain now has telemetry evidence and artifact review but Step-8 remains `review_required` on certificate/claim-boundary blockers.

Verification:
- `jq . experiments/schemas/p26/p26_representation_failure_audit_schema_v1.json >/dev/null`
- `jq . experiments/configs/p26_representation_failure_audit_minimum_v1.json >/dev/null`
- `./venv/bin/python -m py_compile experiments/scripts/p26_representation_failure_audit_contract.py tests/test_p26_representation_failure_audit_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_representation_failure_audit_contract.py`

Status note:
- closed at schema/fixture/validator/test layer in:
  - `experiments/schemas/p26/p26_representation_failure_audit_schema_v1.json`
  - `experiments/configs/p26_representation_failure_audit_minimum_v1.json`
  - `experiments/scripts/p26_representation_failure_audit_contract.py`
  - `tests/test_p26_representation_failure_audit_contract.py`
- Step 10 result:
  - P26 now has a machine-readable failure-mode audit,
  - expected-source/lowering surfaces are blocked from being treated as evidence,
  - PyGRC catalog/analogue evidence is quarantined unless future PDE-local evidence satisfies the contract,
  - current canonical spindle lanes remain honest representation-development lanes rather than premature claim-ready lanes.

---

## **Step 11 - Claim-Readiness Audit**

- [x] Define a final `claim_readiness_audit` for any lane proposed for stronger collapse/split language.
- [x] Require audit inputs:
  - adequacy certificate,
  - representation-failure audit,
  - artifact review pass,
  - runtime code surface and run identity record,
  - telemetry rows or run summaries relevant to the claimed event/window,
  - checkpoint or field-dump manifest,
  - selector/diagnostic validation report when the lane declares expected selectors or expected regions,
  - reviewed catalog or review-summary status if catalog language is cited,
  - counterexample retention check,
  - fixed-substrate caution audit,
  - Paper-25 claim-language tier check,
  - authorability result if the lane depends on richer PDE-native source semantics.
- [x] Define audit outcomes:
  - `descriptive_only`,
  - `precursor_only`,
  - `candidate_continuation_support_only`,
  - `representation_ready_but_claim_unresolved`,
  - `bounded_claim_ready`,
  - `downgrade_required`.
- [x] Prohibit silent promotion from representation-development outputs into stronger claim language.
- [x] Require explicit declared-scope wording in every successful audit result.
- [x] Require explicit evidence-authority wording in every successful audit result:
  - source declarations are preconditions,
  - lowering manifests are provenance,
  - expected selectors and expected-region caches are expectations,
  - telemetry/field dumps/checkpoints/selector reports are runtime evidence,
  - visuals are supporting review artifacts,
  - reviewed catalogs summarize evidence but do not replace the underlying replay artifacts.
- [x] Require catalog-status downgrades:
  - `accepted` may support the declared claim only if scope, runtime code surface, and diagnostic pack match,
  - `strong_candidate` and `candidate` remain claim-unresolved,
  - `diagnostic` and `diagnostic_comparator` remain method evidence only,
  - `superseded` and `needs_rerun` block claim support,
  - `rejected` blocks claim support.
- [x] Require cross-family parameter-transfer wording when PyGRC analogues are cited:
  - transfer is regime-family or motif-target transfer,
  - not direct numeric coefficient authority for PDE.

Acceptance:
- Stronger language is gated by an auditable pass condition rather than by narrative confidence.

Implementation details:
- Added machine-readable claim-readiness audit schema artifact:
  - `experiments/schemas/p26/p26_claim_readiness_audit_schema_v1.json`
- Added minimum canonical claim-readiness fixture:
  - `experiments/configs/p26_claim_readiness_audit_minimum_v1.json`
- Added lightweight validator helper:
  - `experiments/scripts/p26_claim_readiness_audit_contract.py`
- Added contract tests:
  - `tests/test_p26_claim_readiness_audit_contract.py`
- Locked Step-11 audit boundary:
  - Step 11 consumes the Step-9 canonical lane bundle,
  - Step 11 consumes the Step-10 representation failure audit,
  - Step 11 may cross-validate lane-local Step-3 adequacy certificates and Step-8 artifact packages when present,
  - Step 11 does not create new evidence or mutate runtime behavior,
  - Step 11 decides the allowed claim wording or required downgrade for each lane.
- Locked evidence-authority wording:
  - source declarations are preconditions,
  - lowering manifests are provenance,
  - expected selectors and expected-region caches are expectations,
  - telemetry, field dumps, checkpoints, selector reports, and diagnostic reports are runtime evidence,
  - visuals are supporting review artifacts,
  - reviewed catalogs are review summaries, not replacements for replay artifacts.
- Locked claim-ready gate:
  - claim-ready outcomes require:
    - `adequacy_certificate_status=pass`,
    - `representation_failure_audit_status=pass`,
    - `artifact_review_status=ready_for_claim_audit`,
    - counterexample retention pass,
    - fixed-substrate caution pass,
    - Paper-25 claim-language tier pass,
    - resolved authorability if richer source semantics are involved,
    - telemetry refs,
    - checkpoint or field-dump refs,
    - selector or diagnostic report refs.
  - if Step 10 is not `pass`, Step 11 cannot return a claim-ready outcome for that lane.
- Locked catalog and analogue evidence rules:
  - non-`accepted` catalog statuses cannot allow claim support,
  - `accepted` catalog evidence can support claims only when scope, runtime code surface, and diagnostic pack match,
  - current PyGRC accepted/strong-candidate/diagnostic-comparator references remain non-claim-supporting because they are cross-project analogues, not PDE-local evidence.
- Locked cross-validation rules:
  - the audit cross-checks bundle id, source bundle id, comparator bundle id, diagnostic-pack version, canonical lane ids, and Step-10 lane statuses,
  - lane-local adequacy certificate status must match the referenced Step-3 certificate when present,
  - lane-local artifact review status must match the referenced Step-8 artifact package when present,
  - artifact runtime code must match the audit runtime code surface.
- Current minimum audit result:
  - overall audit:
    - `downgrade_required`,
  - control lane:
    - `representation_ready_but_claim_unresolved`,
    - because Step 10 requires missing-artifact remediation and Step 8 remains `review_required`,
  - positive spindle lane:
    - `downgrade_required`,
    - because Step 10 still requires certificate/claim-boundary remediation after telemetry-backed and artifact-reviewed Step 7/8 generation,
  - holdout spindle lane:
    - `downgrade_required`,
    - because Step 10 still requires certificate/claim-boundary remediation after telemetry-backed and artifact-reviewed Step 7/8 generation.

Verification:
- `jq . experiments/schemas/p26/p26_claim_readiness_audit_schema_v1.json >/dev/null`
- `jq . experiments/configs/p26_claim_readiness_audit_minimum_v1.json >/dev/null`
- `./venv/bin/python -m py_compile experiments/scripts/p26_claim_readiness_audit_contract.py tests/test_p26_claim_readiness_audit_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_claim_readiness_audit_contract.py`

Status note:
- closed at schema/fixture/validator/test layer in:
  - `experiments/schemas/p26/p26_claim_readiness_audit_schema_v1.json`
  - `experiments/configs/p26_claim_readiness_audit_minimum_v1.json`
  - `experiments/scripts/p26_claim_readiness_audit_contract.py`
  - `tests/test_p26_claim_readiness_audit_contract.py`
- Step 11 result:
  - P26 now has a final machine-readable claim-readiness gate,
  - stronger candidate-continuation language is blocked for the current canonical bundle,
  - the existing sidecar/diagnostic enrichment layer remains valid as representation-development infrastructure,
  - no rich-basin source ontology is introduced by Step 11.

---

## **Step 12 - Delivery Artifacts and Runbook**

- [x] Publish the Paper-26 adequacy contract artifacts and schemas under a stable `p26` policy location.
- [x] Publish one runbook for:
  - source declaration,
  - compile,
  - diagnostic emission,
  - runtime execution,
  - artifact review,
  - claim-readiness audit.
- [x] Require the runbook to cover not only mechanics but also interpretation checkpoints:
  - what each status means,
  - what each certificate surface means,
  - how the Step-4 source adequacy contract populates the Step-3 `source_adequacy` surface and which linkage fields must match,
  - which cross-surface consistency rules are enforced in code versus documented only in the runbook,
  - what schema governs `p26_compiled_field_adequacy_report.json` and its nested reports,
  - how diagnostic-pack version mismatch is handled,
  - how `semantic_enrichment` in PyGRC references maps to the P26 `explicit_enrichment` policy role, or how the naming is migrated,
  - how compile-time opt-in provenance is reconciled against the Step-3 certificate record if lowering behavior diverges,
  - how source/lowering expected selectors and expected-region caches are reconciled against runtime telemetry and selector reports,
  - how reviewed-catalog statuses are mapped to claim-audit outcomes,
  - how legacy, superseded, visual-only, and diagnostic-only evidence is quarantined,
  - how run identity, runtime code surface, replay command, telemetry rows, checkpoint indexes, and field-dump manifests are recorded,
  - how default-off runtime-mode semantics are preserved so new vocabulary cannot silently change legacy execution,
  - how PyGRC-inspired examples are used as regime/motif references rather than PDE evidence or coefficient-transfer authority,
  - one compiler-side error catalog covering fail-closed opt-in errors and unresolved artifact references,
  - where downgrade is mandatory,
  - where exploratory prototyping must stop short of claim-making.
- [x] Publish one comparison note or usage guide showing:
  - a passing adequacy lane,
  - an insufficient lane,
  - how the downgrade logic works,
  - one case where `existing_structure_already_authors_condition` blocks source-surface growth,
  - one case where a true `source_gap_open` would justify a richer PDE-native field,
  - one case where an expected selector or expected region is correctly blocked from claim support until telemetry/selector evidence is attached,
  - one case where a visually plausible or cataloged analogue remains downgraded because its evidence status is `strong_candidate`, `diagnostic`, `superseded`, or `needs_rerun`.
- [x] Keep educational notes explicit:
  - why this contract exists,
  - what it does not prove,
  - what not to do with rich-looking outputs.

Acceptance:
- Another engineer or agent can run the full Paper-26 contract without inventing local process.

Implementation details:
- Added stable P26 policy bundle:
  - `experiments/policies/p26/p26_policy_bundle_v1.json`
- Added operational runbook:
  - `experiments/policies/p26/P26-RepresentationAdequacy-Runbook.md`
- Added comparison and usage guide:
  - `experiments/policies/p26/P26-RepresentationAdequacy-UsageGuide.md`
- Locked policy bundle contents:
  - schema file index for Steps 3, 4, 4A, 6, 7, 8, 9, 10, and 11,
  - minimum fixture file index,
  - canonical fixture file index,
  - canonical landscape file index,
  - validator file index,
  - guide file index,
  - runtime code surface:
    - `simulations/active/simulation-v22-cuda.py`,
  - current known outcome:
    - canonical claim-readiness audit is `downgrade_required`,
    - rich-basin source ontology is not yet present.
- Locked runbook mechanics:
  - source declaration,
  - Step-4 to Step-3 linkage,
  - authorability gate,
  - compile command shape with `--representation-adequacy-config`,
  - diagnostic emission,
  - runtime code and run identity recording,
  - event artifact review,
  - canonical bundle validation,
  - Step-10 failure-mode audit,
  - Step-11 claim-readiness audit.
- Locked runbook interpretation checkpoints:
  - status meanings,
  - certificate surface meanings,
  - `semantic_enrichment` PyGRC naming versus P26 `explicit_enrichment`,
  - diagnostic-pack mismatch policy,
  - compile-time opt-in provenance reconciliation,
  - expected selector and expected-region cache reconciliation,
  - reviewed-catalog status mapping,
  - legacy/superseded/visual-only/diagnostic-only evidence quarantine,
  - run identity and replay artifact expectations,
  - default-off runtime-mode semantics,
  - PyGRC regime/motif transfer versus PDE evidence.
- Locked usage-guide examples:
  - passing lane pattern,
  - current insufficient canonical bundle,
  - missing runtime evidence downgrade,
  - missing artifact review downgrade,
  - expected-region overread block,
  - catalog overread block,
  - existing-structure-sufficient authorability block,
  - true `source_gap_open` requirements,
  - rich basin representation boundary and future Step-14 placeholder.
- Legacy compatibility note:
  - Step 12 publishes operational guidance only,
  - it does not modify compiler or simulator defaults,
  - it explicitly preserves the Paper-15 default path when P26 opt-in is absent.

Verification:
- `jq . experiments/policies/p26/p26_policy_bundle_v1.json >/dev/null`
- `./venv/bin/python -m pytest -q tests/test_p26_*.py`

Status note:
- closed at policy/runbook/usage-guide layer in:
  - `experiments/policies/p26/p26_policy_bundle_v1.json`
  - `experiments/policies/p26/P26-RepresentationAdequacy-Runbook.md`
  - `experiments/policies/p26/P26-RepresentationAdequacy-UsageGuide.md`
- Step 12 result:
  - P26 now has a stable operational entry point,
  - another engineer can locate the schemas, fixtures, validators, canonical bundle, current audit result, and interpretation rules without reading the full paper first,
  - the current canonical bundle remains downgraded rather than claim-ready.
- Paper-25 envelope synchronization:
  - `experiments/policies/p26/p26_policy_bundle_v1.json` now indexes `experiments/configs/p26_canonical_spindle_p25_envelope_review_v1.json`,
  - the policy bundle records that the spindle runtime envelope is adequate for P26 representation development but not for Paper-25 commitment/collapse claim language,
  - the recommended next envelope is a same-seed positive/holdout/control panel plus seed-replicate stability and explicit closure-functional or ambiguity-to-selection evidence.

---

## **Step 13 - Suggested Delivery Order**

1. Paper-26 role lock
2. Authority, claim-control, and labeling lock
2A. Legacy compatibility lock
3. Landscape adequacy certificate artifact
4. Source adequacy contract
4A. Authorability gate before source-surface growth
5. Cross-project seed reuse decision lock
6. Compiler lowering and compiled-field adequacy
7. Runtime geometry-bearing diagnostics package
8. Event lifecycle and artifact package contract
9. Canonical P26 lane package
10. Representation failure-mode checks
11. Claim-readiness audit
12. Delivery artifacts and runbook
14. P26B rich basin and region descriptor extension
15. P26C descriptor-aware event evidence bridge to Papers 20-24
16. End-to-end P26 pipeline verification
17. P26D descriptor-localized topological phenomenology claim tier

Phased delivery order:

1. Contract phase:
   - Steps 3, 4, 4A
   - output:
     - certificate schema,
     - source adequacy rules,
     - authorability gate
2. Emission phase:
   - Steps 6, 7, 8
   - output:
     - adequacy opt-in contract,
     - compiler emission channels,
     - minimum diagnostic proxies,
     - artifact manifest contract
3. Canonical-lane phase:
   - Step 9
   - output:
     - one bounded first-wave lane using the contract and emission surfaces above
4. Audit phase:
   - Steps 10, 11
   - output:
     - failure-mode audit,
     - selector/catalog authority checks,
     - claim-readiness audit
5. Operationalization phase:
   - Step 12
   - output:
     - runbook,
     - comparison note,
     - stable delivery artifacts
6. Source-ontology extension phase:
   - Step 14
   - output:
     - rich basin/region descriptor schema,
     - descriptor fixtures for the canonical spindle pair,
     - descriptor-aware compiler, diagnostic, artifact, and audit linkage
7. Descriptor-event bridge phase:
   - Step 15
   - output:
     - descriptor-aware event evidence bridge schema,
     - explicit P20-P24 evidence-link records,
     - descriptor-localized event predicate packs,
     - Step-10/11 bridge audit gates
8. End-to-end verification phase:
   - Step 16
   - output:
     - replay/verification report schema,
     - canonical positive and holdout e2e verification artifacts,
     - pipeline verifier,
     - explicit final blocker summary
9. PDE-native claim-tier phase:
   - Step 17
   - output:
     - descriptor-localized topological phenomenology claim-tier schema,
     - canonical positive/holdout bundle claim-tier fixture,
     - Step-11 non-promoting wording integration,
     - explicit allowed/blocked claim language

Minimal dependency graph:

1. Step 7 depends on Step 6.
2. Step 8 depends on Steps 6 and 7.
3. Step 9 depends on Steps 3, 6, 7, and 8.
4. Step 10 depends on Steps 3, 7, 8, and 9.
5. Step 10 also consumes any source/lowering expectation surfaces from Steps 4A and 6 when expected selectors, expected regions, or catalog evidence are cited.
6. Step 11 depends on Steps 3, 8, 9, and 10.
7. Step 11 additionally depends on selector/telemetry/catalog status inputs whenever the lane uses expected selectors, expected-region caches, reviewed catalog language, or cross-family analogue evidence.
8. Step 12 depends on Steps 3 through 11.
9. Step 14 depends on Steps 4A, 6, 7, 8, 10, 11, and 12.
10. Descriptor-supported claim lanes created after Step 14 must rerun descriptor-aware compile/runtime/artifact/audit chains; Step 14 cannot retrospectively upgrade legacy or pre-descriptor runs.
11. Step 15 depends on Steps 7, 8, 10, 11, 12, and 14, plus the relevant Paper-20 through Paper-24 evidence artifacts it cites.
12. Step 15 must reuse the P20-P24 event/witness stack rather than redefining it; its new responsibility is descriptor localization, scope matching, retained-negative linkage, and P26 claim-boundary auditing.
13. Step 16 depends on Steps 1-15 and should replay/verify the existing canonical artifact chain before any new Paper-25 envelope campaign is attempted.
14. Step 16 does not upgrade claim readiness; it records whether the complete current P26 pipeline is coherent and where the non-promoting blocker remains.
15. Step 17 depends on Steps 14, 15, and 16 because topological phenomenology support requires descriptor localization, bridge records, and end-to-end non-promoting verification.
16. Step 17 does not depend on a stronger Paper-25 envelope because it defines a lower PDE-native claim tier that remains below collapse, commitment, and semantic-transfer language.

---

## **Step 14 - P26B Rich Basin and Region Descriptor Extension**

- [x] Add a versioned `p26_rich_region_descriptor_v1` schema.
- [x] Keep the first implementation as a sidecar that references an existing `LandscapeSpec` by path, id, and hash.
- [x] Keep embedded placement under `extensions.p26.rich_regions` as a later optional migration path, not the first compatibility move.
- [x] Define source-side descriptor records:
  - `basin_descriptor`,
  - `region_role`,
  - optional `transport_corridor_descriptor`,
  - optional `compatibility_descriptor`.
- [x] Require every descriptor to carry:
  - stable descriptor id,
  - landscape primitive ref,
  - role or relation type,
  - expected diagnostics,
  - explicit non-claims.
- [x] Define basin roles:
  - `control_reference`,
  - `reservoir`,
  - `routing_core`,
  - `support_shell`,
  - `guarded_sink`,
  - `candidate_target`,
  - `retained_negative_target`,
  - `branch_candidate`,
  - `boundary_context`.
- [x] Define region roles:
  - `inlet`,
  - `outlet`,
  - `upper_clamp`,
  - `lower_clamp`,
  - `guarded_corridor`,
  - `weak_bridge`,
  - `separatrix`,
  - `pressure_boundary`,
  - `readback_anchor`,
  - `retained_negative_boundary`.
- [x] Define allowed qualitative geometry intent:
  - axis roles,
  - open and constrained axes,
  - support or barrier bias,
  - qualitative confinement strength,
  - weak/stable axis roles,
  - qualitative curvature ordering.
- [x] Forbid solved source payloads:
  - solved gradients,
  - solved Hessians,
  - solved fluxes,
  - event counts,
  - basin assignments after evolution,
  - spark/collapse/transfer success labels.
- [x] Require a Step-4A authorability record before a descriptor family can be treated as source-authoritative.
- [x] Add descriptor-aware Step-6 compiler behavior:
  - descriptors are ignored unless representation adequacy opt-in requests them,
  - direct-translation descriptor failures fail closed,
  - explicit-enrichment descriptor outputs are marked as lower-authority enrichment,
  - descriptor ids and non-claims propagate into compiled-field adequacy reports.
- [x] Add descriptor-aware Step-7 diagnostic anchors:
  - effective support by descriptor region,
  - flux/readback by corridor or interface role,
  - curvature proxy by declared weak/stable axes,
  - basin compatibility by declared pair.
- [x] Add full descriptor-aware Step-7 proxy computation.
- [x] Add descriptor-aware Step-8 artifact linkage:
  - event windows may reference descriptor ids,
  - field dumps and structured snapshots should carry descriptor-region anchors,
  - artifacts remain evidence only when measured telemetry supports them.
- [x] Add descriptor-aware Step-10/11 audit checks:
  - descriptors are preconditions, not evidence,
  - expected diagnostics are expectations, not observations,
  - claim language remains downgraded unless Paper-25 and P26 audit gates pass.
- [x] Define canonical descriptor fixtures for:
  - `p26-spindle-transfer-mediation`,
  - `p26-spindle-center-coupling-blocked`,
  - optional conservative `cell-1` control descriptor.
- [x] Require a stronger Paper-25 runtime envelope before descriptor-supported collapse/commitment language:
  - same-seed control/positive/holdout panel,
  - seed-replicate panel,
  - retained negative in the same declared claim scope,
  - explicit closure-functional or ambiguity-to-selection proxy.

Acceptance:
- PDE basins and regions become source-expressive without importing PyGRC graph semantics or invalidating legacy Paper-15 landscapes.

Implementation boundary:
- Step 14 is defined by Paper 26B:
  - `experiments/papers/26B-RichBasinRegionDescriptorsInPDE-RC.md`
- Current status:
  - `rich_basin_source_ontology_implemented_as_non_authoritative_opt_in_sidecar_with_runtime_and_audit_links`
- The existing P26 spindle telemetry remains representation-development evidence only.
- The extension must be implemented as opt-in, default-off, and fail-closed when requested but unsupported.

Implementation details:
- Added machine-readable rich region descriptor schema:
  - `experiments/schemas/p26/p26_rich_region_descriptor_schema_v1.json`
- Added descriptor validator:
  - `experiments/scripts/p26_rich_region_descriptor_contract.py`
- Added descriptor fixtures:
  - `experiments/configs/p26_rich_region_descriptor_minimum_v1.json`
  - `experiments/configs/p26_rich_region_descriptor_canonical_control_v1.json`
  - `experiments/configs/p26_rich_region_descriptor_canonical_positive_v1.json`
  - `experiments/configs/p26_rich_region_descriptor_canonical_holdout_v1.json`
- Added rich descriptor opt-in fixtures:
  - `experiments/configs/p26_representation_adequacy_optin_rich_descriptor_minimum_v1.json`
  - `experiments/configs/p26_representation_adequacy_optin_canonical_positive_rich_descriptor_v1.json`
  - `experiments/configs/p26_representation_adequacy_optin_canonical_holdout_rich_descriptor_v1.json`
- Extended Step-6 opt-in and compiled-field contracts with:
  - `rich_region_descriptor_report`,
  - `rich_region_descriptor_ref`,
  - descriptor schema id/version linkage,
  - fail-closed descriptor loading and validation.
- Extended compiler sidecar emission:
  - absent rich descriptor request preserves legacy behavior,
  - requested rich descriptor sidecar must validate or compilation fails,
  - emitted `rich_region_descriptor_report` records descriptor ids, expected diagnostics, non-claims, descriptor status, source-authority status, lowering status, and compile-derived primitive-support proxies.
- Compiled descriptor-aware canonical spindle artifacts:
  - `outputs/p26/rich-descriptor-positive/p26_compiled_field_adequacy_report.json`
  - `outputs/p26/rich-descriptor-holdout/p26_compiled_field_adequacy_report.json`
- Copied stable descriptor-aware compiled-field reports:
  - `experiments/configs/p26_compiled_field_adequacy_report_canonical_positive_rich_descriptor_v1.json`
  - `experiments/configs/p26_compiled_field_adequacy_report_canonical_holdout_rich_descriptor_v1.json`
- Added descriptor-aware Step-7 runtime diagnostic packages:
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_positive_rich_descriptor_v1.json`
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_holdout_rich_descriptor_v1.json`
- Added descriptor-aware Step-8 artifact linkage:
  - `descriptor_artifact_links` in `experiments/configs/p26_event_lifecycle_summary_canonical_positive_v1.json`
  - `descriptor_artifact_links` in `experiments/configs/p26_event_lifecycle_summary_canonical_holdout_v1.json`
- Added descriptor-aware Step-10 and Step-11 audit gates:
  - `rich_descriptor_surface_audits` in `experiments/configs/p26_representation_failure_audit_minimum_v1.json`
  - `descriptor_authority_audit` in `experiments/configs/p26_claim_readiness_audit_minimum_v1.json`
- Added Paper-25 descriptor-supported claim envelope requirement:
  - `experiments/configs/p26_descriptor_supported_paper25_envelope_requirement_v1.json`
- Descriptor-authority boundary:
  - canonical descriptor fixtures are currently `defined_not_authoritative`,
  - their authorability gate records `existing_structure_sufficient`,
  - compiler lowering therefore emits `descriptor_attached_precondition_only`,
  - descriptors enrich authoring and compiled sidecars but do not upgrade current runtime evidence or claim readiness.
- Descriptor-sidecar summary:
  - positive spindle descriptor package has 11 descriptors and 9 compile-derived region-support proxies,
  - holdout spindle descriptor package has 8 descriptors and 6 compile-derived region-support proxies,
  - both Step-7 packages carry a claim blocker stating that rich descriptors are non-authoritative source preconditions, not runtime evidence.

Verification:
- `jq . experiments/schemas/p26/p26_rich_region_descriptor_schema_v1.json >/dev/null`
- `jq . experiments/configs/p26_rich_region_descriptor_minimum_v1.json experiments/configs/p26_rich_region_descriptor_canonical_positive_v1.json experiments/configs/p26_rich_region_descriptor_canonical_holdout_v1.json experiments/configs/p26_rich_region_descriptor_canonical_control_v1.json >/dev/null`
- `./venv/bin/python -m pytest -q tests/test_p26_rich_region_descriptor_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_representation_adequacy_contract.py tests/test_p26_compiled_field_adequacy_report_contract.py tests/test_landscape_compiler_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_runtime_geometry_diagnostics_contract.py tests/test_p26_event_lifecycle_contract.py tests/test_p26_representation_failure_audit_contract.py tests/test_p26_claim_readiness_audit_contract.py`

Dependency note:
- Step 14 depends on Steps 4A, 6, 7, 8, 10, 11, and 12.
- Step 14 should not be allowed to revise the meaning of already completed legacy runs.
- Step 14 may define richer source preconditions for future P26B/P26C lanes, but it cannot upgrade the current spindle lanes without a new descriptor-aware compile/runtime/audit chain.

---

## **Step 15 - P26C Descriptor-Aware Event Evidence Bridge**

- [x] Define Paper 26C:
  - `experiments/papers/26C-DescriptorAwareEventEvidenceBridgeInPDE-RC.md`
- [x] Add a versioned `p26_descriptor_event_evidence_bridge_v1` schema.
- [x] Keep Step 15 as an adapter to Papers 20-24, not a new event theory.
- [x] Define `paper20_24_evidence_link` records with:
  - source paper,
  - artifact reference,
  - evidence family,
  - runtime code surface,
  - scope match,
  - descriptor localization status,
  - comparator scope match,
  - claim-support flag,
  - explicit non-claims.
- [x] Define `descriptor_event_evidence_record` records with:
  - candidate event type,
  - descriptor ids,
  - descriptor roles,
  - event-window refs,
  - field-dump refs,
  - telemetry refs,
  - supporting P20-P24 evidence links,
  - required predicates,
  - failed or missing predicates,
  - retained-negative ref,
  - claim ceiling,
  - interpretation boundary.
- [x] Define candidate event type enum:
  - `candidate_spark`,
  - `candidate_collapse_adjacent`,
  - `candidate_commitment`,
  - `candidate_transfer_window`,
  - `candidate_blocked_transfer`,
  - `candidate_basin_split`,
  - `candidate_continuation_support`.
- [x] Define predicate pack:
  - pre-event ambiguity or instability,
  - descriptor-region activation,
  - transition-window detection,
  - post-event persistence or relaxation,
  - matched holdout contrast,
  - same-seed or replicate scope,
  - Paper-25 boundary pass.
- [x] Reuse Paper-20 evidence as telemetry-native phenomenology:
  - dt-collapse remains stiffness or collapse-adjacent context,
  - perturb/return remains basin-conditional evidence,
  - spark/tension language still requires switch-edge or stronger witness support.
- [x] Reuse Paper-21 evidence as spark-proxy sensitivity:
  - allow spark-sensitive phenomenology,
  - forbid formal spark or basin-birth certification from proxy response alone.
- [x] Reuse Paper-22 evidence as normal-form or critical-spark witness:
  - local structural witness is allowed,
  - daughter predictions require later support-separation or split-validation tracking.
- [x] Reuse Paper-23 evidence as basin-split validation:
  - split claims require Paper-23 truth gates,
  - descriptor pair names do not certify split.
- [x] Reuse Paper-24 evidence as governed campaign and comparator discipline:
  - campaign verdicts must carry replay and comparator roots,
  - insufficient-evidence and rollback outcomes remain retained negative evidence.
- [x] Add Step-10 bridge audit checks:
  - source-result smuggling,
  - descriptor-overread,
  - runtime-code mismatch,
  - missing comparator scope,
  - missing retained negative,
  - imported evidence overreach,
  - P20-P24 artifact status mismatch.
- [x] Add Step-11 bridge claim-readiness checks:
  - rich geometry only,
  - descriptor-localized observation,
  - candidate event evidence,
  - claim-audit-ready event evidence,
  - claim-ready event language.
- [x] Add minimum and canonical fixtures:
  - minimum `descriptor_localization_only`,
  - canonical positive spindle bridge,
  - canonical holdout spindle bridge.
- [x] Register Step-15 schema, fixtures, validator, and guide entry in the P26 policy bundle.
- [x] Preserve legacy compatibility:
  - absent P26C bridge sidecar means no behavior change,
  - P26C cannot reinterpret historical P20-P24 artifacts without explicit bridge records,
  - P26C cannot upgrade current P26B descriptor sidecars without descriptor-localized evidence and audit pass.

Acceptance:
- P26C bridge records connect P26 descriptor ids to existing P20-P24 measured evidence without duplicating the P20-P24 event stack.
- Stronger event words remain blocked unless descriptor localization, retained negative scope, Paper-25 envelope, Step-10 audit, and Step-11 claim-readiness gates pass.

Initial correct status:
- `descriptor_event_bridge_defined_not_implemented`

Expected first implementation status:
- `descriptor_event_bridge_implemented_as_non_promoting_adapter`

Implementation details:
- Added descriptor event evidence bridge schema:
  - `experiments/schemas/p26/p26_descriptor_event_evidence_bridge_schema_v1.json`
- Added bridge validator:
  - `experiments/scripts/p26_descriptor_event_evidence_bridge_contract.py`
- Added bridge fixtures:
  - `experiments/configs/p26_descriptor_event_evidence_bridge_minimum_v1.json`
  - `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_v1.json`
  - `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_v1.json`
- Added Step-10 bridge audit linkage:
  - `descriptor_event_bridge_audits` in `experiments/configs/p26_representation_failure_audit_minimum_v1.json`
- Added Step-11 bridge claim-readiness linkage:
  - `descriptor_event_bridge_claim_audit` in `experiments/configs/p26_claim_readiness_audit_minimum_v1.json`
- Registered Step-15 artifacts in:
  - `experiments/policies/p26/p26_policy_bundle_v1.json`
- Current canonical bridge status:
  - positive spindle bridge: `paper25_envelope_missing`
  - holdout spindle bridge: `paper25_envelope_missing`
  - unavailable P20-P24 evidence families are explicit `placeholder_not_yet_available` records.
  - bridge records localize current Step-7/8 descriptor evidence but remain non-promoting.

Verification:
- `jq . experiments/schemas/p26/p26_descriptor_event_evidence_bridge_schema_v1.json >/dev/null`
- `jq . experiments/configs/p26_descriptor_event_evidence_bridge_minimum_v1.json experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_v1.json experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_v1.json >/dev/null`
- `./venv/bin/python -m pytest -q tests/test_p26_descriptor_event_evidence_bridge_contract.py`
- `./venv/bin/python -m pytest -q tests/test_p26_*.py tests/test_landscape_compiler_contract.py`

Implementation boundary:
- Step 15 is defined by Paper 26C:
  - `experiments/papers/26C-DescriptorAwareEventEvidenceBridgeInPDE-RC.md`
- Step 15 should initially be non-promoting.
- The first useful outcome is not a collapse claim; it is a replayable, descriptor-localized bridge record that explains exactly which existing P20-P24 evidence can and cannot apply to a P26 lane.

Dependency note:
- Step 15 depends on Step 14 because descriptors provide the localization ids.
- Step 15 depends on Steps 7 and 8 because bridge records need runtime diagnostics, event windows, field dumps, and artifact packages.
- Step 15 depends on Steps 10 and 11 because bridge evidence must be failure-audited and claim-audited.
- Step 15 depends on Papers 20-24 only through explicit artifact links; paper-level concepts alone are not evidence.

---

## **Step 16 - End-to-End P26 Pipeline Verification**

- [x] Add a versioned `p26_e2e_pipeline_verification_v1` schema.
- [x] Define required e2e schema fields:
  - `schema_id`,
  - `schema_version`,
  - `verification_id`,
  - `generated_at_utc`,
  - `lane_id`,
  - `source_bundle_id`,
  - `matched_comparator_bundle_id`,
  - `runtime_code_surface`,
  - `diagnostic_pack_version`,
  - `step_chain_refs`,
  - `provenance_match`,
  - `provenance_mismatch_reason_codes`,
  - `descriptor_localization_pass`,
  - `paper25_envelope_status`,
  - `final_blocker_summary`,
  - `verification_status`,
  - `replay_command`.
- [x] Add a lightweight verification contract/validator:
  - `experiments/scripts/p26_e2e_pipeline_verification_contract.py`
- [x] Add an end-to-end replay verifier:
  - `experiments/scripts/p26_verify_end_to_end_pipeline.py`
- [x] Add dedicated contract test:
  - `tests/test_p26_e2e_pipeline_verification_contract.py`
- [x] Verify canonical positive spindle lane:
  - Step-3 adequacy certificate,
  - Step-6 descriptor-aware compiled-field report,
  - Step-7 descriptor-aware runtime diagnostics package,
  - Step-8 lifecycle and artifact package,
  - Step-9 canonical lane bundle membership,
  - Step-10 representation failure audit,
  - Step-11 claim-readiness audit,
  - Step-14 rich descriptor sidecar,
  - Step-15 descriptor event bridge.
- [x] Verify canonical holdout spindle lane:
  - Step-3 adequacy certificate,
  - Step-6 descriptor-aware compiled-field report,
  - Step-7 descriptor-aware runtime diagnostics package,
  - Step-8 lifecycle and artifact package,
  - Step-9 canonical lane bundle membership,
  - Step-10 representation failure audit,
  - Step-11 claim-readiness audit,
  - Step-14 rich descriptor sidecar,
  - Step-15 descriptor event bridge.
- [x] Emit canonical verification artifacts:
  - `experiments/configs/p26_e2e_pipeline_canonical_positive_v1.json`
  - `experiments/configs/p26_e2e_pipeline_canonical_holdout_v1.json`
- [x] Verify all referenced artifacts exist and validate.
- [x] Verify identity fields agree across the chain:
  - lane id,
  - source bundle id,
  - matched comparator bundle id,
  - runtime code surface,
  - diagnostic pack version.
- [x] Verify Step-15 descriptor ids exist in Step-14 descriptor sidecars.
- [x] Verify Step-15 Step-7/8 refs resolve:
  - runtime diagnostics refs,
  - event-window refs,
  - field-dump refs,
  - telemetry refs,
  - retained-negative refs.
- [x] Verify unavailable P20-P24 families are explicit placeholders or explicitly out of scope.
- [x] Verify no bridge record or audit surface allows claim support while `paper25_envelope_status` is `missing`, `partial`, or `failed`.
- [x] Verify stronger event words are blocked by Paper-25 controls.
- [x] Verify Step-10 and Step-11 distinguish descriptor-localized evidence from descriptor-authored expectation.
- [x] Verify Step-10/Step-11 outcome consistency with `final_blocker_summary`:
  - if Step-11 returns `downgrade_required` or `representation_ready_but_claim_unresolved`, `final_blocker_summary` must contain at least one matching blocker reason code,
  - if Step-10 flags `source_result_smuggling` or `translation_authority_boundary` failures, the e2e verifier must confirm those failures are reflected in `final_blocker_summary`.
- [x] Enforce fail-closed verifier behavior:
  - missing artifacts emit `blocked_missing_artifact`,
  - unreadable or schema-invalid artifacts emit `blocked_validation_error`,
  - provenance drift emits `blocked_provenance_mismatch`,
  - bridge/audit claim overread emits `blocked_claim_overread`,
  - no partial pass is allowed per lane.
- [x] Capture exact replay command in verification artifacts:
  - `replay_command` must record the command used to produce the verification artifact.
- [x] Emit final blocker summary:
  - `paper25_envelope_missing`,
  - missing same-seed control/positive/holdout panel,
  - missing seed-replicate panel,
  - missing closure-functional or ambiguity-to-selection proxy,
  - placeholder P20-P24 evidence families.
- [x] Register Step-16 schema, verifier, fixtures, and known outcome in the P26 policy bundle.
- [x] Update `experiments/policies/p26/P26-RepresentationAdequacy-Runbook.md`:
  - Step-16 verification command,
  - expected output structure,
  - verification status interpretation,
  - downgrade/blocker interpretation rules.
- [x] Update `experiments/policies/p26/p26_policy_bundle_v1.json` known outcome:
  - expected status: `pass_non_promoting`,
  - expected final blocker: `paper25_envelope_missing`,
  - register verification command used for canonical replay.

Recommended verification status enum:
- `pass_non_promoting`
- `blocked_missing_artifact`
- `blocked_validation_error`
- `blocked_provenance_mismatch`
- `blocked_paper25_envelope_missing`
- `blocked_claim_overread`

Acceptance:
- The full current P26 artifact chain verifies end-to-end on the canonical positive and holdout spindle lanes.
- The result is machine-readable and replayable.
- All bridge records are descriptor-localized and non-promoting.
- The Paper-25 envelope gap is explicit in the end-to-end result rather than hidden in individual sidecars.
- No claim readiness is upgraded by Step 16.

Implementation details:
- Added e2e verification schema:
  - `experiments/schemas/p26/p26_e2e_pipeline_verification_schema_v1.json`
- Added e2e verification validator:
  - `experiments/scripts/p26_e2e_pipeline_verification_contract.py`
- Added replay verifier:
  - `experiments/scripts/p26_verify_end_to_end_pipeline.py`
- Added canonical verification artifacts:
  - `experiments/configs/p26_e2e_pipeline_canonical_positive_v1.json`
  - `experiments/configs/p26_e2e_pipeline_canonical_holdout_v1.json`
- Added contract tests:
  - `tests/test_p26_e2e_pipeline_verification_contract.py`
- Registered Step-16 schema, verifier, artifacts, commands, and known outcome in:
  - `experiments/policies/p26/p26_policy_bundle_v1.json`
- Added Step-16 runbook instructions:
  - `experiments/policies/p26/P26-RepresentationAdequacy-Runbook.md`
- Current canonical verification status:
  - positive spindle: `pass_non_promoting`
  - holdout spindle: `pass_non_promoting`
  - final blocker: `paper25_envelope_missing`

Verification:
- `jq . experiments/schemas/p26/p26_e2e_pipeline_verification_schema_v1.json experiments/configs/p26_e2e_pipeline_canonical_positive_v1.json experiments/configs/p26_e2e_pipeline_canonical_holdout_v1.json >/dev/null`
- `./venv/bin/python -m pytest -q tests/test_p26_e2e_pipeline_verification_contract.py`

Implementation boundary:
- Step 16 is a replay/verification step over existing canonical artifacts.
- Step 16 may add a verification schema, validator, verifier, and verification artifacts.
- Step 16 should not change core P26 adequacy, descriptor, bridge, Step-10, or Step-11 semantics unless the verification exposes a bug.
- Step 16 should not launch a new CUDA campaign by default.
- A later step should handle the stronger Paper-25 envelope campaign if the verified pipeline is coherent.

Dependency note:
- Step 16 depends on Steps 1-15 being complete.
- Step 16 depends on the current canonical positive and holdout spindle artifacts.
- Step 16 does not depend on Paper-25 envelope changes.
- Step 16 should make the Paper-25 envelope gap auditable, not solve it.

---

## **Step 17 - P26D Descriptor-Localized Topological Phenomenology Claim Tier**

- [x] Define Paper 26D:
  - `experiments/papers/26D-DescriptorLocalizedTopologicalPhenomenologyInPDE-RC.md`
- [x] Add a versioned `p26_topological_phenomenology_claim_tier_v1` schema:
  - `experiments/schemas/p26/p26_topological_phenomenology_claim_tier_schema_v1.json`
- [x] Define the new non-promoting claim tier:
  - `descriptor_localized_topological_phenomenology_support`
- [x] Define allowed claim wording:
  - runtime support, flux, curvature, and transition-window patterns are organized by authored basin/ridge/valley geometry,
  - descriptor-localized topological phenomenology is supported,
  - positive and holdout lanes differ under retained-negative comparison.
- [x] Define the PDE-native interpretation:
  - Step 17 is a positive topological/phenomenological classification for PDE field behavior,
  - the classification is descriptor-localized and geometry-bearing,
  - the classification is not a PyGRC-equivalent semantic graph event classification.
- [x] Define blocked claim wording:
  - semantic transfer succeeded,
  - collapse occurred,
  - commitment occurred,
  - formal spark occurred,
  - basin birth was certified,
  - PyGRC-equivalent graph event semantics were achieved,
  - descriptor names prove runtime events.
- [x] Define required claim-tier evidence:
  - Step-14 descriptor sidecar validates,
  - Step-15 bridge validates,
  - Step-16 e2e verification is `pass_non_promoting`,
  - Step-7 descriptor-aware runtime diagnostics include descriptor-region proxies,
  - Step-8 event-window or field-dump artifacts resolve,
  - retained-negative comparison is attached in the same canonical comparator bundle,
  - unavailable P20-P24 evidence families are explicit placeholders or out of scope,
  - Step-10 and Step-11 block stronger claim overread,
  - final blocker summary includes `paper25_envelope_missing`.
- [x] Define topology-bearing predicates:
  - descriptor-region support measurable,
  - inlet/outlet or corridor flux/readback measurable or explicitly bounded,
  - clamp/guard/ridge support measurable,
  - transition window present,
  - positive/holdout contrast present,
  - no source-result smuggling,
  - no hidden descriptor expectation failure.
- [x] Add claim-tier validator:
  - `experiments/scripts/p26_topological_phenomenology_claim_tier_contract.py`
- [x] Add canonical claim-tier fixture:
  - `experiments/configs/p26_topological_phenomenology_claim_tier_canonical_spindle_v1.json`
- [x] Add minimum fixture:
  - `experiments/configs/p26_topological_phenomenology_claim_tier_minimum_v1.json`
- [x] Add contract tests:
  - `tests/test_p26_topological_phenomenology_claim_tier_contract.py`
- [x] Integrate Step-17 tier into Step-11 as non-promoting allowed wording:
  - Step-11 may cite the tier without making a lane claim-ready,
  - Step-11 must fail if the tier is used for collapse, commitment, or semantic-transfer language.
- [x] Register Step-17 schema, validator, fixtures, and known outcome in the P26 policy bundle.
- [x] Update runbook and usage guide with:
  - allowed wording,
  - blocked wording,
  - interpretation as PDE-native topological phenomenology, not PyGRC-equivalent semantics.

Recommended `claim_status` enum:
- `supported_non_promoting`
- `blocked_missing_descriptor_localization`
- `blocked_missing_runtime_diagnostics`
- `blocked_missing_retained_negative`
- `blocked_descriptor_expectation_not_met`
- `blocked_claim_overread`

Acceptance:
- The canonical spindle bundle has a machine-readable claim-tier artifact.
- The tier is supported only as `supported_non_promoting`.
- The tier allows descriptor-localized topological phenomenology wording.
- The tier blocks collapse, commitment, semantic-transfer, formal-spark, basin-birth, and PyGRC-equivalent event wording.
- The tier does not change Step-16 `pass_non_promoting` into claim readiness.

Expected implementation status:
- `descriptor_localized_topological_phenomenology_supported_non_promoting`

Implementation details:
- Schema:
  - `experiments/schemas/p26/p26_topological_phenomenology_claim_tier_schema_v1.json`
- Validator:
  - `experiments/scripts/p26_topological_phenomenology_claim_tier_contract.py`
- Fixtures:
  - `experiments/configs/p26_topological_phenomenology_claim_tier_minimum_v1.json`
  - `experiments/configs/p26_topological_phenomenology_claim_tier_canonical_spindle_v1.json`
- Step-11 integration:
  - `topological_phenomenology_claim_tier_audit` is optional per lane.
  - The positive and holdout lanes cite the canonical spindle claim-tier artifact as `supported_non_promoting`.
  - `claim_support_allowed=true` is rejected.
  - final allowed wording containing Step-17 blocked phrases is rejected.
- Current canonical result:
  - `claim_tier=descriptor_localized_topological_phenomenology_support`
  - `claim_status=supported_non_promoting`
  - the PDE-native topological/phenomenological classification is supported,
  - the supported classification is localized to authored basin/ridge/valley descriptors and measured Step-7/8 runtime artifacts,
  - the classification remains below PyGRC-equivalent semantic event semantics,
  - `paper25_boundary.paper25_envelope_status=missing`
  - `paper25_boundary.claim_readiness_allowed=false`
  - `final_blocker_summary` includes `paper25_envelope_missing`.

Verification:
- `jq . experiments/schemas/p26/p26_topological_phenomenology_claim_tier_schema_v1.json experiments/configs/p26_topological_phenomenology_claim_tier_minimum_v1.json experiments/configs/p26_topological_phenomenology_claim_tier_canonical_spindle_v1.json experiments/schemas/p26/p26_claim_readiness_audit_schema_v1.json experiments/configs/p26_claim_readiness_audit_minimum_v1.json experiments/policies/p26/p26_policy_bundle_v1.json >/dev/null`
- `./venv/bin/python -m pytest -q tests/test_p26_topological_phenomenology_claim_tier_contract.py tests/test_p26_claim_readiness_audit_contract.py`

Implementation boundary:
- Step 17 is defined by Paper 26D:
  - `experiments/papers/26D-DescriptorLocalizedTopologicalPhenomenologyInPDE-RC.md`
- Step 17 stays inside the P26 series because it refines what P26 landscape representation can legitimately support.
- Step 17 should not launch a new simulation campaign by default.
- Step 17 should not introduce a graph-like runtime ontology.
- Step 17 should not weaken Paper-25 controls.

Dependency note:
- Step 17 depends on Steps 14, 15, and 16.
- Step 17 does not require a stronger Paper-25 envelope because it remains below Paper-25 collapse, commitment, and semantic-transfer language.
- A later stronger envelope step may still be needed for candidate continuation, collapse, or commitment claims.

---

## **Step 18A - Paper-25 Runtime Claim-Gate Opt-In Lock**

- [x] Add an explicit default-off `v_guard` claim-gate opt-in to `simulation-v22-cuda.py`:
  - flag: `--v-guard-claim-gate-enabled`,
  - default: disabled,
  - emitted metadata when absent remains `v_guard_claim_gate_enabled=false`,
  - emitted metadata when present becomes `v_guard_claim_gate_enabled=true`.
- [x] Add explicit claim-gate policy id option:
  - flag: `--v-guard-claim-gate-policy-id`,
  - default: `p25_v_guard_claim_gate_explicit_optin_v1`,
  - policy id must be non-empty when the gate is enabled.
- [x] Preserve runtime mechanics:
  - no PDE equation change,
  - no v-guard algorithm change,
  - no solver extension,
  - no descriptor, compiler, schema, bridge, or audit contract change.
- [x] Preserve legacy compatibility:
  - existing commands without `--v-guard-claim-gate-enabled` remain diagnostic/exploratory with claim gate disabled.
- [x] Add lightweight wiring test:
  - `tests/test_v22_normal_form_runtime_wiring.py`
  - verifies source tokens and `--help` exposure.

Acceptance:
- Legacy v22 runs remain claim-gate disabled by default.
- Step-18 campaign commands can explicitly opt into `v_guard_claim_gate_enabled=true`.
- The opt-in is metadata/claim-envelope only and does not alter field evolution.

Implementation details:
- Runtime:
  - `simulations/active/simulation-v22-cuda.py`
- Test:
  - `tests/test_v22_normal_form_runtime_wiring.py`

Verification:
- `./venv/bin/python -m pytest -q tests/test_v22_normal_form_runtime_wiring.py`

Dependency note:
- Step 18A exists only to unblock Step 18's runtime-gate preflight.
- Step 18A does not itself promote any P26 lane or Paper-25 claim.

---

## **Step 18 - Paper-25 Envelope Upgrade for Descriptor-Supported Lanes**

- [x] Define the upgraded envelope requirements explicitly:
  - same-seed control/positive/holdout panel with identical initial conditions,
  - divergent random seeds allowed only when explicitly declared as replicate scope,
  - seed-replicate stability runs with minimum 3 replicates per lane to quantify variance vs. structural signal,
  - retained negative in the same declared claim scope,
  - explicit closure-functional or ambiguity-to-selection proxy per `25M` pre-spec,
  - `v_guard` claim gate enabled,
  - Appendix-C event/action/split gates enabled.
- [x] Run Step-18 envelope preflight:
  - artifact: `experiments/configs/p26_canonical_spindle_p25_envelope_upgrade_review_v1.json`,
  - result: `blocked_runtime_gate_unavailable`,
  - blocker: `simulation-v22-cuda.py` hard-codes `V_GUARD_CLAIM_GATE_ENABLED = False`,
  - no CLI or environment opt-in for the claim gate is exposed.
- [x] Rerun Step-18 gate preflight after Step 18A:
  - artifact: `experiments/configs/p26_canonical_spindle_p25_envelope_upgrade_preflight_after_18a_v1.json`,
  - result: `runtime_gate_available_campaign_pending`,
  - prior blocker resolved by default-off `--v-guard-claim-gate-enabled`,
  - simulation campaign remains pending.
- [x] Add post-campaign Step-18 envelope review after the preflight blocker is resolved:
  - artifact: `experiments/configs/p26_canonical_spindle_p25_envelope_review_after_step18_v1.json`,
  - campaign summary: `experiments/configs/p26_canonical_spindle_p25_envelope_campaign_summary_v1.json`,
  - result: `present_and_aligned_runtime_evidence_negative`,
  - the prior `paper25_envelope_missing` blocker is resolved, but the replacement blocker is negative Appendix-C event/action/split evidence,
  - record panel IDs, replicate counts, and proxy types,
  - attach runtime code surface and diagnostic pack version,
  - record `claim_ceiling` and `declared_scope`.
- [x] Launch same-seed and replicate simulation campaign:
  - use `--v-guard-claim-gate-enabled`,
  - use Appendix-C event/action/split flags,
  - keep `simulation-v22-cuda.py` runtime and existing solver behavior.
  - output: `outputs/p26/step18-envelope-campaign-v3/campaign_manifest.json`,
  - panel: control/positive/holdout lanes at seeds `2701`, `2702`, `2703`,
  - grid: `512x512`, `dx=0.1`, `600` steps,
  - CUDA placement: four workers pinned across devices `0 1 2 3`,
  - run result: `9/9` passed.
- [x] Summarize campaign evidence:
  - script: `experiments/scripts/p26_summarize_step18_envelope_campaign.py`,
  - artifact: `experiments/configs/p26_canonical_spindle_p25_envelope_campaign_summary_v1.json`,
  - all runs have `v_guard_claim_gate_enabled=true`,
  - all runs have Appendix-C event/action/split gates enabled,
  - all runs have normal-form witness enabled,
  - Appendix-C event/action/split positive evidence was not observed.
- [x] Re-run Step-10 representation failure audit with updated envelope status:
  - artifact: `experiments/configs/p26_representation_failure_audit_after_step18_v1.json`,
  - replace `paper25_envelope_missing` with `appendix_c_witness_not_positive_on_sampled_steps`,
  - confirm no new smuggling or overread failures are introduced by replicate or panel data,
  - expected outcome remains non-promoting because the runtime evidence is negative.
- [x] Re-run Step-11 claim-readiness audit:
  - artifact: `experiments/configs/p26_claim_readiness_audit_after_step18_v1.json`,
  - update audit inputs to include the post-campaign envelope artifact,
  - evaluate outcomes against updated Paper-25 gates,
  - outcome remains `downgrade_required`, not `candidate_continuation_support_only`, because the campaign produced negative Appendix-C evidence.
- [x] Update Step-16 e2e verification artifacts:
  - artifacts: `experiments/configs/p26_e2e_pipeline_canonical_positive_after_step18_v1.json` and `experiments/configs/p26_e2e_pipeline_canonical_holdout_after_step18_v1.json`,
  - change `paper25_envelope_status` from `paper25_envelope_missing` to `present_and_aligned_runtime_evidence_negative`,
  - update `final_blocker_summary` to replace the missing-envelope blocker with Appendix-C negative-evidence blockers,
  - keep `verification_status=pass_non_promoting`,
  - capture new replay commands for replicate and panel runs.
- [x] Register updated envelope review artifact and campaign summary in `p26_policy_bundle_v1.json`.
- [x] Register current blocked Step-18 preflight outcome in `p26_policy_bundle_v1.json`.
- [x] Update `P26-RepresentationAdequacy-Runbook.md` and `P26-RepresentationAdequacy-UsageGuide.md`:
  - document envelope upgrade workflow,
  - explain how replicate/panel data changes claim-readiness outcomes,
  - clarify that the runtime/compiler contracts remain unchanged, while Step-15/16/11 status enums were extended to record the negative-envelope outcome.

Current Step-18 result:
- `envelope_status=present_and_aligned_runtime_evidence_negative`
- `simulation_campaign_launched=true`
- `campaign_run_count=9`
- `replicates_per_lane=3`
- `v_guard_claim_gate_enabled=true` for all runs
- Appendix-C event/action/split gates enabled for all runs
- `claim_readiness_allowed=false`
- replacement blocker: `appendix_c_witness_not_positive_on_sampled_steps`
- downstream Step-10, Step-11, and Step-16 updates have consumed the negative same-seed/replicate campaign and remain non-promoting.

Resolved preflight blocker:
- Step 18 requires `v_guard` claim gate enabled.
- Step 18A added a default-off `--v-guard-claim-gate-enabled` opt-in.
- The runtime still emits v-guard diagnostics by default while claim-gate metadata remains disabled unless explicitly requested.

Recommended next action:
- Add the Paper-26 retrospective tied to Papers 20-25.
- Treat Step 18 as a retained same-seed negative result: the envelope is present, but the measured Appendix-C event/action/split surfaces do not support promotion.

Acceptance:
- Envelope status upgrades from `paper25_envelope_missing` to `present_and_aligned_runtime_evidence_negative`.
- Step-10 and Step-11 audits reflect the new envelope without introducing new failure modes or promotion.
- Step-16 e2e verification passes with the missing-envelope blocker resolved and replaced by the Appendix-C negative-evidence blocker.
- No compiler or runtime behavior is modified by Step 18.
- The only contract evolution is status-enum support for `present_and_aligned_runtime_evidence_negative` in the bridge, claim-audit, and e2e validators.
- Claim readiness does not escalate on the current evidence and remains bounded by the P26 representation-adequacy contract.

Implementation boundary:
- Step 18 is strictly an envelope/gate upgrade.
- Step 18 does not add P26 source semantics, descriptor families, or bridge records.
- Simulation campaign must use the existing `simulations/active/simulation-v22-cuda.py` runtime.
- Step 18 must not introduce a new solver or PDE extension.
- If replicate variance exceeds structural signal, the envelope may remain `present_but_insufficient_stability`, triggering `needs_rerun` or `downgrade_required` rather than claim escalation.

Dependency note:
- Step 18 depends on Step 16 being complete and coherent.
- Step 18 depends on the Paper-25 envelope requirements documented in `25M`, `25J`, and `25D`.
- Step 18 does not depend on new P26 contracts; it consumes existing P26 artifacts and upgrades the claim-language gate.
- Step 18 follows Step 17 because Step 17 establishes the lower PDE-native topological/phenomenological classification that the stronger Paper-25 envelope may or may not promote.

Post-Step-18 retrospective target:
- After Step 18 results are known, add a Paper-26 retrospective tied to Papers 20-25.
- The retrospective should compare PDE-RC as a disciplined diagnostic and field-geometry substrate against graph-native PyGRC structures.
- It should discuss why PDEs support continuous-field topological/phenomenological classification but struggle to carry semantic event ontology directly.
- It should include the fixed Euclidean `dx` limitation of PDE grids compared with graph structures that can represent non-Euclidean adjacency, role, and transport relations more directly.
- It should preserve the positive P26 result: PDE geometry can organize measurable field phenomenology, even when stronger PyGRC-like semantic event claims remain out of scope or require graph-like overlays.

---

## **Step 19 - Fixed-Detector Seed Redesign Under the Step-18 Envelope**

- [x] Lock the Step-19 boundary:
  - no P26-specific event detector,
  - no runtime detector change,
  - no Appendix-C or Paper-25 gate relaxation,
  - no solver extension,
  - only PDE-native source geometry and existing policy wrapper packet IDs may change.
- [x] Record the Step-18 discrepancy that Step 19 targets:
  - Step 18 produced a coherent same-seed/replicate run,
  - the run remained non-promoting because Appendix-C event/action/split positive evidence was absent,
  - the prior spindle mediation landscape was closer to continuous transfer mediation than to the fixed Route-B split-support detector,
  - Step 18 also exposed a runner-level detector-alignment gap: the campaign did not declare `--appendix-c-event-regime-label routeb_legible_split_support`.
- [x] Add Step-19 fixed-detector seed family artifact:
  - artifact: `experiments/configs/p26_step19_fixed_detector_seed_family_v1.json`,
  - purpose: redesign the PDE source seeds toward the existing Route-B detector while preserving the P26/P25 gate boundary.
- [x] Add Route-B-shaped positive seed:
  - artifact: `configs/landscapes/p26-step19-routeb-spindle-bifurcation-v1.json`,
  - design: parent spindle shell with two daughter supports, central soft separatrix, and no initial flux,
  - interpretation: a PDE-native two-daughter support geometry, not a new event ontology.
- [x] Add matched guarded holdout seed:
  - artifact: `configs/landscapes/p26-step19-routeb-spindle-guarded-holdout-v1.json`,
  - design: same gross carrier/support scale with a guarded single-core structure instead of two daughter supports,
  - interpretation: retained negative for distinguishing two-daughter geometry from generic high-support mass.
- [x] Add Step-19 Appendix-C policy wrappers:
  - action policy: `experiments/policies/p26/appendix_c/p26_appendix_c_action_policy_step19_routeb_seed_redesign_v1.json`,
  - instrumentation policy: `experiments/policies/p26/appendix_c/p26_appendix_c_instrumentation_policy_step19_routeb_seed_redesign_v1.json`,
  - split policy: `experiments/policies/p26/appendix_c/p26_appendix_c_split_execution_policy_step19_routeb_seed_redesign_v1.json`,
  - wrapper reason: allow Step-19 packet IDs without changing Appendix-C gate semantics.
- [x] Update the Step-18 campaign runner so Step 19 can reuse it without editing runtime code:
  - configurable field root,
  - configurable packet prefix and lane packet slugs,
  - configurable P26 Appendix-C policy wrapper IDs and paths,
  - explicit `--appendix-c-event-regime-label` emission.
- [x] Build 512x512 compiled fields:
  - control: `outputs/p26/step19-fields-512/control/init_field.npz`,
  - positive: `outputs/p26/step19-fields-512/positive/init_field.npz`,
  - holdout: `outputs/p26/step19-fields-512/holdout/init_field.npz`.
- [x] Dry-run the fixed-detector campaign command:
  - artifact: `outputs/p26/step19-routeb-seed-redesign-dryrun-v1/campaign_manifest.json`,
  - verified packet IDs: `p26_step19::*`,
  - verified event regime label: `routeb_legible_split_support`,
  - verified field root: `outputs/p26/step19-fields-512`.
- [x] Run the same-seed/replicate CUDA campaign:
  - command template recorded in `experiments/configs/p26_step19_fixed_detector_seed_family_v1.json`,
  - use seeds `2701`, `2702`, `2703`,
  - use `512x512`, `dx=0.1`, `600` steps,
  - use four CUDA workers when VRAM is available,
  - output: `outputs/p26/step19-routeb-seed-redesign-campaign-v1/campaign_manifest.json`,
  - result: `9/9` runs passed.
- [x] Summarize Step-19 campaign evidence:
  - artifact: `experiments/configs/p26_step19_routeb_seed_redesign_campaign_summary_v1.json`,
  - review: `experiments/configs/p26_step19_fixed_detector_seed_review_v1.json`,
  - compare positive vs. control vs. holdout Appendix-C event/action/split fractions,
  - compare Route-B normal-form positive fraction against the `0.99` gate,
  - compare spark-proxy support without treating it as sufficient event evidence,
  - result: fixed-detector candidate evidence was observed in the redesigned positive lane while control remained zero,
  - retained-negative caution: the holdout also produced nonzero candidate fractions and seed `2702` did not discriminate positive against holdout.
- [x] Re-run Step-10 and Step-11 after fixed-detector candidate evidence:
  - Step-19 campaign now satisfies this condition,
  - Step-15 bridge artifacts after Step 19:
    - positive: `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_step19_v1.json`,
    - holdout: `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_after_step19_v1.json`,
  - Step-10 audit: `experiments/configs/p26_representation_failure_audit_after_step19_v1.json`,
  - Step-11 audit: `experiments/configs/p26_claim_readiness_audit_after_step19_v1.json`,
  - result: positive bridge is `candidate_event_evidence`, but Step-10/Step-11 remain non-promoting because retained-negative discrimination does not pass,
  - if a future Step-19 variant remains negative, record it as a retained seed-design negative without changing schemas,
  - if a future Step-19 variant produces discriminative positive evidence with a clean retained negative, consume it through the same audit and bridge contracts.
- [ ] Re-run Step-16 e2e verification after Step-19 audit consumption:
  - update Step-16 refs to Step-10/Step-11 after-Step19 artifacts,
  - expected status remains `pass_non_promoting`,
  - expected envelope status is `present_and_aligned_candidate_evidence_audit_pending`.

Current Step-19 result:
- `campaign_status=pass`
- `run_count=9`
- `replicates_per_lane=3`
- `appendix_c_event_regime_label=routeb_legible_split_support`
- `fixed_detector_candidate_evidence_observed=true`
- positive bridge status: `candidate_event_evidence`
- holdout bridge status: `downgrade_required`
- control mean event/action/split fractions: `0.0 / 0.0 / 0.0`
- positive mean event/action/split fractions: `0.063333 / 0.015556 / 0.015556`
- holdout mean event/action/split fractions: `0.013333 / 0.007222 / 0.007222`
- `claim_readiness_allowed=false`
- review status: `candidate_evidence_observed_audit_required`
- Step-10 status: `downgrade_required`
- Step-11 status: `downgrade_required`
- primary blocker: `retained_negative_discrimination_review_pending`

Acceptance:
- Step 19 must not introduce a new detector, new solver, or new claim-language gate.
- The only experimental change is the PDE-native source geometry and corresponding packet/policy registration.
- The positive seed must express a two-daughter Route-B-like geometry using existing `LandscapeSpec` primitives.
- The holdout must preserve gross support while removing the two-daughter affordance.
- A negative Step-19 result is still valid evidence: it means the redesigned PDE seeds also fail the fixed Paper-25/Appendix-C detector.

Implementation boundary:
- Step 19 is not a retrospective and not a claim-promotion step.
- Step 19 tests whether better PDE seeds can make the existing fixed detector observe the intended phenomenology.
- Step 19 does not invalidate Papers 20-25 because it does not change their detectors, gates, or runtime semantics.

Dependency note:
- Step 19 depends on Step 18 completing a coherent envelope run.
- Step 19 depends on Step 18A because the campaign requires `--v-guard-claim-gate-enabled`.
- Step 19 should precede the Paper-26 retrospective, because it gives the PDE seed-design hypothesis a fair fixed-detector test before concluding that the limitation is structural.

---

## **Step 19.1 - Geometry-Only Retained-Negative Sharpening**

- [ ] Lock the Step-19.1 boundary:
  - no P26-specific event detector,
  - no runtime detector change,
  - no Appendix-C or Paper-25 gate relaxation,
  - no solver extension,
  - no change to grid, seed panel, runtime code surface, or v-guard/Appendix-C flags,
  - only PDE-native source geometry may change.
- [ ] State the hypothesis explicitly:
  - Step 19 showed that richer PDE geometry can make the existing fixed Route-B detector observe candidate evidence,
  - Step 19 did not pass discrimination because the retained holdout also produced nonzero candidate fractions,
  - Step 19.1 tests whether geometry alone can improve discrimination by sharpening the retained negative while leaving the detector fixed.
- [ ] Preserve the Step-19 positive seed as the first control point:
  - keep `configs/landscapes/p26-step19-routeb-spindle-bifurcation-v1.json` unless a later comparison shows the positive lane has become unstable,
  - do not tune the positive seed to the detector before first isolating the holdout leakage.
- [x] Add a Step-19.1 sharpened holdout seed:
  - artifact: `configs/landscapes/p26-step19-1-routeb-spindle-sharpened-holdout-v1.json`,
  - remove implicit two-lobe affordances,
  - widen and strengthen the central guard,
  - reduce separatrix-like bands,
  - make the support more radially single-core,
  - preserve gross mass/support scale enough to remain a meaningful retained negative.
- [x] Register Step-19.1 seed-family artifact:
  - artifact: `experiments/configs/p26_step19_1_geometry_only_seed_family_v1.json`,
  - record positive seed reuse,
  - record sharpened holdout path,
  - record unchanged runtime, detector, grid, flags, packet policy, and seed panel.
- [x] Build 512x512 compiled fields:
  - control unchanged or rebuilt under a Step-19.1 field root,
  - positive reused or rebuilt from Step-19,
  - holdout rebuilt from the sharpened Step-19.1 spec,
  - field root: `outputs/p26/step19-1-fields-512`.
- [x] Dry-run the fixed-detector campaign command:
  - verify `routeb_legible_split_support`,
  - verify `p26_step19_1::*` packet IDs,
  - verify field root points to the Step-19.1 compiled fields.
- [x] Run the same-seed/replicate CUDA campaign:
  - seeds `2701`, `2702`, `2703`,
  - grid `512x512`, `dx=0.1`,
  - `600` steps,
  - four CUDA workers when VRAM is available,
  - output: `outputs/p26/step19-1-geometry-only-campaign-v1/campaign_manifest.json`,
  - result: `9/9` runs passed.
- [x] Summarize Step-19.1 campaign evidence:
  - artifact: `experiments/configs/p26_step19_1_geometry_only_campaign_summary_v1.json`,
  - review: `experiments/configs/p26_step19_1_geometry_only_seed_review_v1.json`,
  - compare positive vs. control vs. sharpened holdout Appendix-C event/action/split fractions,
  - specifically check whether seed `2702` still reverses positive-vs-holdout,
  - compare holdout leakage against Step-19 holdout leakage,
  - result: holdout leakage dropped sharply, but seed `2702` remains non-discriminating.
- [x] Re-run Step-10 and Step-11 because discrimination improved:
  - if holdout leakage remains nonzero or positive-vs-holdout remains unstable, keep `downgrade_required`,
  - if holdout drops near control while positive remains nonzero, update the blocker from `retained_negative_discrimination_review_pending` to the next remaining audit blocker.

Current Step-19.1 result:
- `campaign_status=pass`
- `run_count=9`
- `replicates_per_lane=3`
- control mean event/action/split fractions: `0.0 / 0.0 / 0.0`
- positive mean event/action/split fractions: `0.063333 / 0.015556 / 0.015556`
- sharpened holdout mean event/action/split fractions: `0.002222 / 0.001111 / 0.001111`
- holdout leakage reduced from Step 19:
  - event mean: `0.013333 -> 0.002222`
  - action mean: `0.007222 -> 0.001111`
  - split mean: `0.007222 -> 0.001111`
- Step-10 status: `downgrade_required`
- Step-11 status: `downgrade_required`
- primary blocker: `replicate_discrimination_not_stable`
- secondary blockers: `seed_2702_not_discriminating_positive_against_holdout`, `residual_holdout_leakage_observed`

Acceptance target:
- control remains `0 / 0 / 0` on event/action/split fractions,
- positive remains materially above control,
- sharpened holdout drops to zero or near-zero across all three event/action/split fractions,
- seed `2702` no longer reverses positive-vs-holdout,
- no detectors, gates, or runtime semantics are changed.

Interpretation boundary:
- Step 19.1 is a geometry-only discrimination test.
- A positive Step-19.1 result would support the claim that richer PDE source geometry can improve fixed-detector phenomenological discrimination.
- A negative Step-19.1 result would strengthen the conclusion that the current PDE seed/primitive family is still too weak or too detector-misaligned for clean Route-B discrimination.
- Step 19.1 does not itself promote claim language; promotion still requires Step-10/Step-11 and then Step-16 consumption.

---

## **Step 19.2 - Geometry-Only Positive-Stability Tuning**

- [x] Lock the Step-19.2 boundary:
  - no P26-specific event detector,
  - no runtime detector change,
  - no Appendix-C or Paper-25 gate relaxation,
  - no solver extension,
  - no change to grid, runtime code surface, v-guard gate, or Appendix-C flags,
  - only PDE-native source geometry may change.
- [x] Record the Step-19.1 diagnosis:
  - Step 19.1 successfully reduced holdout leakage,
  - sharpened holdout mean event/action/split fractions dropped to `0.002222 / 0.001111 / 0.001111`,
  - the remaining blocker is `replicate_discrimination_not_stable`,
  - seed `2702` is primarily a positive-lane instability, not a holdout-only failure,
  - positive seed `2702` has `normal_form_sigma080_candidate_present_fraction=1.0` but `fit_ok_fraction=0.0` and `mu_positive_fraction=0.0`,
  - interpretation: the evolved positive geometry is candidate-like but not Route-B-fit-compatible for seed `2702`.
- [x] Preserve the Step-19.1 sharpened holdout:
  - keep `configs/landscapes/p26-step19-1-routeb-spindle-sharpened-holdout-v1.json`,
  - do not continue weakening the holdout unless a later run shows renewed leakage,
  - treat the next design target as positive-lane stability.
- [x] Add a Step-19.2 stabilized positive seed:
  - artifact: `configs/landscapes/p26-step19-2-routeb-spindle-stabilized-positive-v1.json`,
  - broaden the two daughter supports,
  - slightly increase daughter anchor robustness,
  - reduce central separatrix brittleness,
  - preserve two-daughter Route-B-like geometry,
  - avoid adding flux or runtime-active semantics.
- [x] Register Step-19.2 seed-family artifact:
  - artifact: `experiments/configs/p26_step19_2_positive_stability_seed_family_v1.json`,
  - record stabilized positive path,
  - record Step-19.1 holdout reuse,
  - record unchanged runtime, detector, grid, flags, packet policy, and seed panel.
- [x] Build 512x512 compiled fields:
  - control unchanged or rebuilt under a Step-19.2 field root,
  - positive rebuilt from the stabilized Step-19.2 spec,
  - holdout reused or rebuilt from Step-19.1 sharpened holdout,
  - field root: `outputs/p26/step19-2-fields-512`.
- [x] Run a cheap seed-2702 preflight before the full panel:
  - lanes: positive and holdout at seed `2702`,
  - same grid and detector settings,
  - goal: check whether positive `2702` now produces nonzero fit/event evidence while holdout remains near zero,
  - do not treat preflight as claim evidence; it is seed-design screening only,
  - output: `outputs/p26/step19-2-positive-stability-preflight-2702-v1/campaign_manifest.json`,
  - result: positive `2702` became detector-legible while holdout stayed near zero.
- [x] Run the full same-seed/replicate CUDA campaign because preflight improved:
  - seeds `2701`, `2702`, `2703`,
  - grid `512x512`, `dx=0.1`,
  - `600` steps,
  - four CUDA workers when VRAM is available,
  - output: `outputs/p26/step19-2-positive-stability-campaign-v1/campaign_manifest.json`,
  - result: `9/9` runs passed.
- [x] Summarize Step-19.2 campaign evidence:
  - artifact: `experiments/configs/p26_step19_2_positive_stability_campaign_summary_v1.json`,
  - review: `experiments/configs/p26_step19_2_positive_stability_seed_review_v1.json`,
  - compare positive vs. control vs. Step-19.1 holdout Appendix-C event/action/split fractions,
  - verify whether seed `2702` now has nonzero `fit_ok`, `mu_positive`, and event/action/split fractions,
  - verify all positive seeds beat holdout on event/action/split fractions,
  - result: stable fixed-detector candidate evidence observed.
- [x] Re-run Step-10 and Step-11 because full-panel discrimination is stable:
  - if positive `2702` remains silent, keep blocker `replicate_discrimination_not_stable`,
  - if positive `2702` improves but holdout leakage reappears, keep blocker `retained_negative_discrimination_review_pending`,
  - if all positive seeds beat holdout cleanly, move to the next remaining audit gate,
  - Step-15 bridge artifacts after Step 19.2:
    - positive: `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_step19_2_v1.json`,
    - holdout: `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_after_step19_2_v1.json`,
  - Step-10 audit: `experiments/configs/p26_representation_failure_audit_after_step19_2_v1.json`,
  - Step-11 audit: `experiments/configs/p26_claim_readiness_audit_after_step19_2_v1.json`.
- [x] Unblock the positive-lane artifact/certificate gates:
  - pass certificate: `experiments/configs/p26_landscape_adequacy_certificate_canonical_positive_after_step19_2_v1.json`,
  - blocker-free lifecycle: `experiments/configs/p26_event_lifecycle_summary_canonical_positive_after_step19_2_v1.json`,
  - ready event artifact package: `experiments/configs/p26_event_artifact_package_canonical_positive_after_step19_2_v1.json`,
  - artifact-unblocked bridge: `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_step19_2_artifact_unblocked_v1.json`,
  - positive-unblocked lane bundle: `experiments/configs/p26_canonical_lane_bundle_after_step19_2_positive_unblocked_v1.json`.
- [x] Re-run downstream audits after the positive artifact unblock:
  - Step-10 audit: `experiments/configs/p26_representation_failure_audit_after_step19_2_positive_unblocked_v1.json`,
  - Step-11 audit: `experiments/configs/p26_claim_readiness_audit_after_step19_2_positive_unblocked_v1.json`,
  - result: positive lane is representation-ready for claim audit, but claim wording remains unresolved/non-promoting.
- [x] Refresh Step-16 e2e verification after the positive artifact unblock:
  - script lane: `positive_step19_2_unblocked`,
  - artifact: `experiments/configs/p26_e2e_pipeline_canonical_positive_after_step19_2_positive_unblocked_v1.json`,
  - result: `verification_status=pass_non_promoting`,
  - final blockers: `placeholder_p20_p24_evidence_families`, `candidate_event_evidence_non_promoting`.

Current Step-19.2 result:
- `campaign_status=pass`
- `run_count=9`
- `replicates_per_lane=3`
- control mean event/action/split fractions: `0.0 / 0.0 / 0.0`
- positive mean event/action/split fractions: `0.045556 / 0.023889 / 0.023889`
- holdout mean event/action/split fractions: `0.002222 / 0.001111 / 0.001111`
- positive fit/mu means: `0.612022 / 0.559140`
- all three positive seeds beat holdout on event/action/split fractions,
- seed `2702` positive vs holdout deltas: `0.07 / 0.035 / 0.035`,
- initial Step-10 status after campaign consumption: `downgrade_required`
- initial Step-11 status after campaign consumption: `downgrade_required`
- post-review Step-10 status for the positive lane: `pass`
- post-review Step-11 status for the positive lane: `representation_ready_but_claim_unresolved`
- post-review Step-16 status: `pass_non_promoting`
- resolved blocker: `replicate_discrimination_not_stable`
- resolved positive-lane audit/artifact blockers: `canonical_lane_artifacts_still_review_required`, `adequacy_certificate_status_incomplete_artifacts`, `step16_e2e_refresh_pending`
- remaining limitation: `candidate_event_evidence_non_promoting`

Acceptance target:
- positive `2702` has nonzero `fit_ok`, `mu_positive`, and event/action/split fractions,
- holdout remains near zero,
- all three positive seeds beat holdout on event/action/split fractions,
- no detectors, gates, or runtime semantics are changed,
- Step-10 blocker can move from `replicate_discrimination_not_stable` to the positive-lane post-review state.

Interpretation boundary:
- Step 19.2 is still a geometry-only discrimination test.
- It tests whether richer positive source geometry can stabilize fixed-detector Route-B legibility across stochastic replicates.
- A positive Step-19.2 result would support the stronger P26 claim that PDE source geometry can not only trigger but stabilize fixed-detector phenomenology.
- Step 19.2 plus post-review consumption unblocks the positive lane for claim audit, but does not itself promote claim language; Step-11 still leaves the result non-promoting because descriptor-backed event semantics remain unresolved.

---

## **Step 20 - Paper 26E Retrospective and Project Positioning**

- [x] Define Paper 26E:
  - `experiments/papers/26E-RetrospectiveAndPositioningForPDE-RCGeometry.md`
- [x] Scope 26E as a retrospective, not a new validator or runtime contract:
  - no schema,
  - no detector change,
  - no solver change,
  - no claim-gate relaxation,
  - no legacy behavior change.
- [x] Explain the P26 result in terms of itself:
  - P26 is now a complete representation-adequacy discipline for PDE geometry,
  - the positive spindle lane has pass certificate and ready artifact package after Step 19.2 review,
  - Step-16 e2e refresh is `pass_non_promoting`.
- [x] Explain the P26 result in terms of Papers 20-24:
  - P26 localizes, consumes, and records P20-P24 event/witness/split/campaign evidence surfaces,
  - current bridge still carries placeholder P20-P24 families that should be attached as future work.
- [x] Explain the P26 result in terms of Papers 25*:
  - stable candidate evidence remains bounded by authority order, fixed-substrate caution, closure-functional requirements, and claim-language gates,
  - semantic transfer, collapse, commitment, formal spark, and PyGRC-equivalent event language remain blocked.
- [x] Position PDE-RC relative to PyGRC:
  - PyGRC is stronger for graph-native semantic composition,
  - PDE-RC is stronger for continuous-field geometric realization and fixed-substrate diagnostic discipline,
  - fixed Euclidean `dx` limits direct representation of non-Euclidean graph adjacency.
- [x] Record the central retrospective question:
  - `What class of RC phenomenology is honestly expressible by fixed-substrate PDE geometry?`
- [x] Record the current answer:
  - PDE-RC supports stable, descriptor-localized, retained-negative-discriminated, continuous-field topological candidate phenomenology,
  - it does not yet support graph-equivalent semantic events.
- [x] Register 26E in the P26 policy bundle:
  - `experiments/policies/p26/p26_policy_bundle_v1.json`.

Acceptance:
- Paper 26E exists as a broad positioning/retrospective document.
- It incorporates Step-19.2, the post-review artifact unblock, the P20-P24 bridge context, and Paper-25 claim boundaries.
- It gives a clear non-overclaiming project-level verdict for PDE-RC geometry.

Interpretation boundary:
- Step 20 is explanatory and retrospective.
- It does not add new evidence or promote claim language.
- It frames the next research question: whether the current candidate evidence can be connected to stronger P20-P24 witness families and Paper-25 claim gates without importing graph semantics by hand.

---

## **Step 21 - Paper 26F P20-P24 Evidence Attachment Handoff**

- [x] Define Paper 26F:
  - `experiments/papers/26F-P20P24EvidenceAttachmentForDescriptorLocalizedPDEEvents.md`
- [x] Scope 26F as an evidence-attachment paper:
  - no new P26-specific event detector,
  - no solver change,
  - no Appendix-C threshold relaxation,
  - no Paper-25 claim-gate relaxation,
  - no promotion of descriptor names into source-authoritative event semantics.
- [x] Diagnose the `placeholder_p20_p24_evidence_families` blocker:
  - current Step-19.2 artifacts are P26 campaign/review records,
  - P20-P24 bridge families need native scoped attachments or explicit blockers,
  - the bridge schema can represent links but the evidence-family artifacts must be attached or generated.
- [x] Define 26F phases:
  - inventory existing P20-P24 attachability,
  - build adapter records where legitimate,
  - run minimal P20/P21 panels where needed,
  - update Step-15 bridge,
  - rerun Step-10, Step-11, and Step-16.
- [x] Tighten Phase-1 inventory criteria:
  - list minimum Step-19.2 and P20-P24 artifacts to inspect,
  - define classification decision rules,
  - define required inventory record shape.
- [x] Tighten Phase-2 adapter-record design:
  - define required adapter fields,
  - define `attachment_mode` values,
  - define `evidence_summary.status` values,
  - preserve explicit non-promotion boundary.
- [x] Tighten Phase-3 minimal-run bounds:
  - seeds `2701`, `2702`, `2703`,
  - control/positive/holdout lanes,
  - `512x512`, `dx=0.1`, `600` steps,
  - bounded P20 perturbation magnitudes,
  - bounded P21 sensitivity sweep,
  - explicit success/failure thresholds.
- [x] Define expected 26F outcomes:
  - `p20_p24_evidence_attached_non_promoting`,
  - `p20_p24_attachment_partial`,
  - `p20_p24_scope_mismatch`,
  - `p20_p24_evidence_negative`,
  - `claim_language_still_unresolved`.
- [x] Register 26F in the P26 policy bundle:
  - `experiments/policies/p26/p26_policy_bundle_v1.json`.

Acceptance:
- Paper 26F exists and gives a concrete next deliverable after 26E.
- It turns the broad 26E next-step wishlist into an executable evidence-attachment program.
- It preserves the current non-promoting claim boundary while making the placeholder blocker actionable.

Interpretation boundary:
- Step 21 does not implement 26F artifacts yet.
- Step 21 defines the next paper and handoff target.
- Claim promotion remains blocked until actual P20-P24 attachments and downstream audits exist.

---

## **Step 22 - P26F Evidence Attachment Inventory**

- [x] Build the P20-P24 attachment inventory artifact:
  - `experiments/configs/p26f_p20_p24_attachment_inventory_v1.json`
- [x] Inventory minimum Step-19.2 inputs:
  - `experiments/configs/p26_step19_2_positive_stability_campaign_summary_v1.json`,
  - `experiments/configs/p26_step19_2_positive_stability_seed_review_v1.json`,
  - `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_step19_2_artifact_unblocked_v1.json`,
  - `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_after_step19_2_v1.json`,
  - `experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_positive_v1.json`,
  - `experiments/configs/p26_event_artifact_package_canonical_positive_after_step19_2_v1.json`.
- [x] Inventory existing P20-P24 outputs and config records:
  - `outputs/p20/`, `outputs/p21/`, `outputs/p22/`, `outputs/p23/`, `outputs/p24/`,
  - relevant `experiments/configs/*p20*`, `*p21*`, `*p22*`, `*p23*`, `*p24*` records.
- [x] Classify each evidence family:
  - `attachable_without_rerun`,
  - `requires_adapter_record`,
  - `requires_new_minimal_run`,
  - `scope_mismatch`,
  - `not_available`.
- [x] Record scope checks per family:
  - lane id,
  - runtime code surface,
  - diagnostic pack,
  - comparator bundle,
  - descriptor scope,
  - retained-negative scope,
  - seed/replicate scope.
- [x] Add an inventory validator or deterministic checker:
  - fail if any P20-P24 family lacks classification,
  - fail if an attachable family lacks scope checks,
  - fail if a mismatch lacks reason codes.

Acceptance:
- Every current Step-15 P20-P24 placeholder has a concrete inventory classification.
- The inventory identifies which families can be adapted, which need new minimal runs, and which are mismatched or unavailable.
- No claim language is promoted by inventory classification.

Interpretation boundary:
- Step 22 is discovery/classification only.
- It does not attach evidence or update the bridge.

Implementation details:
- Inventory artifact: `experiments/configs/p26f_p20_p24_attachment_inventory_v1.json`.
- Deterministic checker: `experiments/scripts/p26f_attachment_inventory_contract.py`.
- Contract tests: `tests/test_p26f_attachment_inventory_contract.py`.
- P25* authority controls are explicit in the inventory (`25C`, `25D`, `25E`, `25G`, `25J`, `25K`, `25O`); Step 22 applies them as evidence/claim-boundary controls over P20-P24 attachment decisions.
- P25* is explicitly non-generative here: P20-P24 define evidence families; P25* classifies, authorizes, bounds claim language, and enforces retained-negative/fixed-substrate cautions.
- Each family now records `p25_evidence_classification`, `p25_claim_ceiling`, `fixed_substrate_caution`, `counterexample_ref`, and `holdout_evidence_classification`.
- Result: `p20_perturb_return` and `p21_spark_proxy_sensitivity` require new minimal runs; `p22_normal_form_witness`, `p23_basin_split_validation`, and `p24_comparator_control` require adapter records from Step-19.2 source data.
- Status: `complete_non_promoting`; no bridge evidence is attached and no claim language is promoted.

---

## **Step 23 - P26F Adapter Record Contracts**

- [x] Add lightweight schema for `p26f_evidence_attachment_v1`:
  - `experiments/schemas/p26/p26f_evidence_attachment_schema_v1.json`
- [x] Add validator for `p26f_evidence_attachment_v1`:
  - `experiments/scripts/p26f_evidence_attachment_contract.py`
- [x] Add tests for attachment schema/validator:
  - `tests/test_p26f_evidence_attachment_contract.py`
- [x] Require adapter fields:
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
- [x] Support `attachment_mode` values:
  - `direct_family_artifact`,
  - `adapter_record`,
  - `methodological_context_only`,
  - `negative_evidence_record`,
  - `scope_mismatch_record`.
- [x] Support `evidence_summary.status` values:
  - `candidate_support`,
  - `partial_support`,
  - `negative`,
  - `scope_mismatch`,
  - `not_available`.
- [x] Create first adapter records where inventory permits:
  - `experiments/configs/p26f_p22_witness_attachment_step19_2_positive_v1.json`,
  - `experiments/configs/p26f_p23_split_validation_attachment_step19_2_positive_v1.json`,
  - `experiments/configs/p26f_p24_governed_campaign_attachment_step19_2_positive_v1.json`.

Acceptance:
- Adapter records are machine-readable and validator-backed.
- Each adapter preserves exact source artifacts and non-promotion boundaries.
- Scope mismatch records cannot be used as claim-supporting evidence.

Interpretation boundary:
- Step 23 may re-express existing Step-19.2 outputs as scoped adapter records.
- It must not reinterpret detector evidence as semantic transfer, collapse, commitment, formal spark, or graph-equivalent events.

Implementation details:
- Shared schema: `experiments/schemas/p26/p26f_evidence_attachment_schema_v1.json`.
- Validator: `experiments/scripts/p26f_evidence_attachment_contract.py`.
- Contract tests: `tests/test_p26f_evidence_attachment_contract.py`.
- P22 adapter records Step-19.2 fixed-detector normal-form witness fields as `candidate` evidence with ceiling `candidate_continuation_support_only`.
- P23 adapter records Step-19.2 split/event/action discrimination as `candidate` evidence with ceiling `candidate_continuation_support_only`.
- P24 adapter records Step-19.2 same-seed control/positive/holdout governed comparator panel as `strong_candidate` evidence with ceiling `candidate_continuation_support_only`.
- All three adapters are `adapter_record`, `claim_support_allowed=false`, `non_promoting=true`, fixed-substrate cautioned, and retained-negative linked.

---

## **Step 24 - P26F Minimal P20/P21 Runs**

- [x] Run minimal new panels only for families classified as `requires_new_minimal_run`.
- [x] Use the fixed Step-19.2 runtime envelope:
  - seeds `2701`, `2702`, `2703`,
  - control / positive stabilized spindle / sharpened holdout lanes,
  - `512x512`, `dx=0.1`,
  - `600` steps,
  - `simulations/active/simulation-v22-cuda.py`,
  - same Appendix-C event/action/split gates as Step 19.2,
  - `v_guard` claim gate enabled where campaign tooling supports it.
- [x] Run or explicitly skip P20 perturb/return panel:
  - output: `outputs/p26/p26f-p20-perturb-return-step19-2-v1/campaign_manifest.json`,
  - perturbation magnitudes: `-0.05`, `+0.05`,
  - optional `0.0` replay only if Step-19.2 replay cannot be reused.
- [x] Run or explicitly skip P21 spark-proxy sensitivity panel:
  - output: `outputs/p26/p26f-p21-spark-proxy-step19-2-v1/campaign_manifest.json`,
  - sensitivity sweep: `0.95x`, `1.00x`, `1.05x` where supported,
  - if threshold changes would invalidate scope, record `not_available` or `requires_adapter_record` instead.
- [x] Build P20/P21 attachment records if runs are executed:
  - `experiments/configs/p26f_p20_perturb_return_attachment_step19_2_positive_v1.json`,
  - `experiments/configs/p26f_p21_spark_proxy_attachment_step19_2_positive_v1.json`.

Acceptance:
- New runs are bounded and do not expand into a broad campaign.
- Negative or weak results are preserved.
- Seed `2702` failures, if any, are explicitly recorded.
- No detector, solver, or claim-gate semantics are changed.

Interpretation boundary:
- Step 24 may add evidence.
- It still cannot promote formal spark or collapse language.

Implementation details:
- P20 runner: `experiments/scripts/p26f_run_step24_p20_perturb_return_panel.py`.
- P20 campaign manifest: `outputs/p26/p26f-p20-perturb-return-step19-2-v1/campaign_manifest.json`.
- P20 summary: `experiments/configs/p26f_p20_perturb_return_campaign_summary_step19_2_positive_v1.json`.
- P20 attachment: `experiments/configs/p26f_p20_perturb_return_attachment_step19_2_positive_v1.json`.
- P21 explicit skip/non-run attachment: `experiments/configs/p26f_p21_spark_proxy_attachment_step19_2_positive_v1.json`.
- P20 result: all 18 CUDA runs passed, but evidence is `partial_support`, not candidate support. `+5%` preserved positive-over-holdout across all seeds; `-5%` failed the `2/3` seed discrimination threshold, and control showed nonzero detector activity under perturbation.
- P21 result: not run because available `simulation-v22-cuda.py` spark-threshold knobs affect runtime spark-mask/identity dynamics, not an analysis-only detector threshold. Step 24 preserves fixed detector/runtime scope by recording `not_available`.
- Status: complete, non-promoting, with P20 diagnostic partial support and P21 fixed-scope skip preserved.

---

## **Step 24A - P26F Perturbation Asymmetry Forensics**

- [x] Analyze Step-24 `-5%`, baseline Step-19.2, and `+5%` telemetry without new CUDA runs.
- [x] Compare lane/seed deltas for:
  - event/action/split fractions,
  - normal-form fit and `mu_positive`,
  - spark-proxy pixels,
  - control leakage.
- [x] Identify whether `-5%` weakens the positive lane, strengthens the holdout, activates control leakage, or combines these effects.
- [x] Record whether the asymmetry is best treated as:
  - amplitude-threshold brittleness,
  - geometry-support brittleness,
  - detector-boundary sensitivity,
  - or unresolved.
- [x] Produce forensic artifact:
  - `experiments/configs/p26f_step24a_perturbation_asymmetry_forensics_v1.json`.

Acceptance:
- Step 24A explains why P20 remained `partial_support`.
- Step 24A does not reopen P21 spark sensitivity unless an analysis-only sensitivity path exists.
- Step 24A does not run new simulations or alter detector/runtime semantics.

Interpretation boundary:
- Step 24A is diagnostic for Step-25 bridge/audit wording.
- It does not promote claim language.

Implementation details:
- Analyzer: `experiments/scripts/p26f_analyze_step24a_perturbation_asymmetry.py`.
- Forensic artifact: `experiments/configs/p26f_step24a_perturbation_asymmetry_forensics_v1.json`.
- Diagnosis: `-5%` C0 amplitude perturbation is more disruptive than `+5%`; the observed failure mode is holdout strengthening plus positive weakening with control leakage.
- Classification: `amplitude_threshold_brittleness_with_retained_negative_leakage`.
- Most affected seed: `2701`.
- Step-25 implication: consume P20 as `available_partial_support_diagnostic`, P21 as `not_available_fixed_scope_skip`, and include `p20_perturb_return_partial_support_due_to_minus050_asymmetry` as a specific blocker.
- Status: complete, telemetry-only, non-promoting.

---

## **Step 24B - P26F P20 Perturbation Magnitude Sweep**

- [x] Extend P20 perturbation forensics with a bounded amplitude-only magnitude sweep.
- [x] Sweep decision-relevant magnitudes:
  - `-10%`,
  - `-5%` (reuse Step 24),
  - `-2.5%`,
  - `-1%`,
  - baseline Step-19.2 (reuse),
  - `+5%` (reuse Step 24),
  - `+10%`.
- [x] Omit `+1%` and `+2.5%` by design:
  - `+5%` already established positive-side useful support,
  - `+10%` provides the required positive-side upper-bound stress point.
- [x] Run new CUDA panels only for:
  - `-10%`,
  - `-2.5%`,
  - `-1%`,
  - `+10%`.
- [x] Preserve Step-19.2 runtime envelope:
  - seeds `2701`, `2702`, `2703`,
  - control / positive stabilized spindle / sharpened holdout lanes,
  - `512x512`, `dx=0.1`,
  - `600` steps,
  - `simulation-v22-cuda.py`,
  - same Appendix-C event/action/split gates,
  - `v_guard` claim gate enabled,
  - Step-19.2 packet ids retained for Appendix-C policy allowlist compatibility.
- [x] Perturb only `C0` amplitude:
  - preserve `ridge_mask`,
  - preserve `valley_mask`,
  - preserve `basin_labels`,
  - preserve topology and geometry support.
- [x] Produce magnitude-sweep artifacts:
  - `outputs/p26/p26f-p20-perturb-magnitude-sweep-step19-2-neg2701-batch-v1/campaign_manifest.json`,
  - `outputs/p26/p26f-p20-perturb-magnitude-sweep-step19-2-neg-small-2702-2703-batch-v1/campaign_manifest.json`,
  - `outputs/p26/p26f-p20-perturb-magnitude-sweep-step19-2-plus100-batch-v1/campaign_manifest.json`,
  - `experiments/configs/p26f_p20_perturb_magnitude_sweep_neg2701_batch_summary_step19_2_positive_v1.json`,
  - `experiments/configs/p26f_p20_perturb_magnitude_sweep_neg_small_2702_2703_batch_summary_step19_2_positive_v1.json`,
  - `experiments/configs/p26f_p20_perturb_magnitude_sweep_plus100_batch_summary_step19_2_positive_v1.json`,
  - `experiments/configs/p26f_step24b_perturbation_magnitude_sweep_forensics_v1.json`.

Acceptance:
- Step 24B identifies whether the `-5%` failure is monotone lower-amplitude threshold behavior, non-monotone detector-window behavior, or seed-specific instability.
- Existing Step-24 and Step-19.2 evidence is reused rather than rerun where possible.
- No detector, solver, topology, packet semantics, or claim gates are changed.

Interpretation boundary:
- Step 24B may refine the P20 diagnosis for Step 25.
- It does not promote P20 evidence beyond its measured support.
- It does not reopen P21 spark sensitivity.

Partial implementation details:
- Runner update: `experiments/scripts/p26f_run_step24_p20_perturb_return_panel.py` now supports explicit `perturbation:seed` work items via `--work-items-csv`, so targeted partial sweeps can be run without expanding the full seed/magnitude grid.
- Completed negative-focused batch:
  - Campaign manifest: `outputs/p26/p26f-p20-perturb-magnitude-sweep-step19-2-neg2701-batch-v1/campaign_manifest.json`.
  - Batch summary: `experiments/configs/p26f_p20_perturb_magnitude_sweep_neg2701_batch_summary_step19_2_positive_v1.json`.
  - Work items: `-10%:2701`, `-2.5%:2701`, `-1%:2701`, `-10%:2702`, each expanded across control / positive / holdout.
  - Runtime: `512x512`, `dx=0.1`, `600` steps, `simulation-v22-cuda.py`, Appendix-C event/action/split gates enabled, `v_guard` claim gate enabled.
  - Status: 12/12 CUDA runs passed.
- Batch interpretation:
  - Seed `2701` at `-1%` preserved strong positive-vs-holdout discrimination, with positive event/action/split means `0.100 / 0.045 / 0.045`; control leakage remained nonzero at `0.0067 / 0.0033 / 0.0033`.
  - Seed `2701` at `-2.5%` preserved weaker positive-vs-holdout discrimination, with positive event/action/split means `0.0433 / 0.0167 / 0.0167`; control leakage remained nonzero.
  - `-10%` is too strong: positive support collapsed toward the holdout level; seed `2701` failed event discrimination and seed `2702` only barely preserved it.
- Provisional result:
  - The `-5%` failure is not simply "any negative perturbation fails"; small negative perturbations can preserve the positive lane on brittle seed `2701`.
  - The likely boundary is a lower-amplitude threshold/window: `-1%` and `-2.5%` remain informative for seed `2701`, while `-10%` suppresses the positive event surface too much.
  - Full Step 24B remains open because positive magnitudes and the remaining seed coverage have not been run.
- Completed complementary small-negative batch:
  - Campaign manifest: `outputs/p26/p26f-p20-perturb-magnitude-sweep-step19-2-neg-small-2702-2703-batch-v1/campaign_manifest.json`.
  - Batch summary: `experiments/configs/p26f_p20_perturb_magnitude_sweep_neg_small_2702_2703_batch_summary_step19_2_positive_v1.json`.
  - Work items: `-1%:2702`, `-2.5%:2702`, `-1%:2703`, `-2.5%:2703`, each expanded across control / positive / holdout.
  - Runtime: `512x512`, `dx=0.1`, `600` steps, `simulation-v22-cuda.py`, Appendix-C event/action/split gates enabled, `v_guard` claim gate enabled.
  - Status: 12/12 CUDA runs passed.
- Combined small-negative interpretation:
  - `-1%` now covers all three seeds and preserves positive-vs-holdout discrimination on all three seeds.
  - `-2.5%` now covers all three seeds and preserves positive-vs-holdout discrimination on all three seeds, but seed `2702` is marginal (`positive_minus_holdout_event = 0.0033`).
  - Control leakage remains present at both `-1%` and `-2.5%`, so the result is diagnostic support for a small-negative stability window, not P20 claim promotion.
- Completed positive upper-bound batch:
  - Campaign manifest: `outputs/p26/p26f-p20-perturb-magnitude-sweep-step19-2-plus100-batch-v1/campaign_manifest.json`.
  - Batch summary: `experiments/configs/p26f_p20_perturb_magnitude_sweep_plus100_batch_summary_step19_2_positive_v1.json`.
  - Work items: `+10%:2701`, `+10%:2702`, `+10%:2703`, each expanded across control / positive / holdout.
  - Runtime: `512x512`, `dx=0.1`, `600` steps, `simulation-v22-cuda.py`, Appendix-C event/action/split gates enabled, `v_guard` claim gate enabled.
  - Status: 9/9 CUDA runs passed.
- Positive-side interpretation:
  - `+5%` remains the useful positive-side perturbation point from Step 24.
  - `+10%` is too strong: only seed `2701` cleanly preserves positive-vs-holdout event/action/split discrimination, seed `2702` reverses, and seed `2703` ties on event while control leaks.
  - This supports a bounded amplitude window rather than monotone improvement with increased positive amplitude.
- Final Step 24B forensic artifact:
  - Analyzer: `experiments/scripts/p26f_analyze_step24b_perturbation_magnitude_sweep.py`.
  - Artifact: `experiments/configs/p26f_step24b_perturbation_magnitude_sweep_forensics_v1.json`.
  - Classification: `bounded_amplitude_window_with_control_leakage`.
  - Geometry/loading finding: `geometry_support_is_necessary_but_not_sufficient`.
  - Field-loading requirement: `c0_mass_must_match_the_authored_geometry_support_window`.
  - Discrimination interval among sampled points: `-2.5%` through `+5%`.
  - Candidate-support interval among sampled points: baseline only, because perturbed runs retain control leakage.
  - Failing negative magnitudes: `-10%`, `-5%`.
  - Failing positive magnitude: `+10%`.
  - Step-25 blocker: `p20_geometry_loading_window_brittleness`.
  - Interpretation: PDE-RC descriptor-localized phenomenology depends on a coupled geometry-plus-mass condition. The basin/ridge/valley scaffold authors the possible support topology, but initialized `C0` mass must sit inside a compatible loading window for detector-legible event/action/split structure to appear.
  - Status: complete, scoped, diagnostic, non-promoting.

---

## **Step 25 - P26F Bridge and Audit Refresh**

- [x] Update the positive Step-15 bridge after 26F:
  - `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_26f_v1.json`
- [x] Replace generic placeholders with concrete family statuses:
  - `available`,
  - `blocked_scope_mismatch`,
  - `blocked_artifact_missing`,
  - `out_of_scope`,
  - or concrete negative/partial attachment status via linked P26F records.
- [x] Rerun Step-10 representation failure audit:
  - `experiments/configs/p26_representation_failure_audit_after_26f_v1.json`
- [x] Rerun Step-11 claim-readiness audit:
  - `experiments/configs/p26_claim_readiness_audit_after_26f_v1.json`
- [x] Rerun Step-16 e2e verification:
  - `experiments/configs/p26_e2e_pipeline_canonical_positive_after_26f_v1.json`
- [x] Register 26F outputs in the policy bundle:
  - `experiments/policies/p26/p26_policy_bundle_v1.json`

Acceptance:
- The final blocker is more specific than `placeholder_p20_p24_evidence_families`.
- Step-10/Step-11/Step-16 consume the updated bridge without validation errors.
- Expected first outcome remains `pass_non_promoting` unless Paper-25 claim gates also pass.

Interpretation boundary:
- Step 25 measures whether evidence-family attachment sharpens the audit state.
- It does not assume claim readiness.
- `claim_audit_ready` remains unexpected unless Paper-25 controls independently pass.

Implementation details:
- After-26F bridge: `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_26f_v1.json`.
- After-26F Step-10 audit: `experiments/configs/p26_representation_failure_audit_after_26f_v1.json`.
- After-26F Step-11 audit: `experiments/configs/p26_claim_readiness_audit_after_26f_v1.json`.
- After-26F Step-16 e2e verification: `experiments/configs/p26_e2e_pipeline_canonical_positive_after_26f_v1.json`.
- Concrete family statuses:
  - P20: `available_partial_support_diagnostic`, with `p20_geometry_loading_window_brittleness` from Step 24B.
  - P21: `out_of_scope_fixed_runtime_skip`, because spark-proxy sensitivity would alter runtime semantics rather than analysis-only thresholds.
  - P22: `available_non_promoting_candidate_adapter`.
  - P23: `available_non_promoting_candidate_adapter`.
  - P24: `available_non_promoting_strong_candidate_adapter`.
- Step-10 outcome: positive lane remains representation-audit `pass`; P26F removes generic placeholder ambiguity without changing source/runtime authority boundaries.
- Step-11 outcome: positive lane remains `representation_ready_but_claim_unresolved`; generic `placeholder_p20_p24_evidence_families` is resolved, but claim promotion is still blocked by non-promoting candidate-event authority and P20 geometry-loading brittleness.
- Step-16 outcome: `pass_non_promoting`, with final blocker `candidate_event_evidence_non_promoting`.
- Status: complete; P26F closes as evidence-attached, scoped, diagnostic, and non-promoting.

---

## **Step 26 - Paper 26G Claim Upgrade Seed Families**

- [x] Define Paper 26G:
  - `experiments/papers/26G-ClaimUpgradeSeedFamiliesForPDE-RC.md`
- [x] Scope 26G as source-geometry and field-loading exploration:
  - no P26-specific detector,
  - no Appendix-C threshold tuning,
  - no `simulation-v22-cuda.py` extension,
  - no Paper-25 gate relaxation,
  - no runtime-active semantic mode.
- [x] Use after-26F state as baseline:
  - final blocker: `candidate_event_evidence_non_promoting`,
  - concrete P20 blocker: `p20_geometry_loading_window_brittleness`,
  - P21 status: `out_of_scope_fixed_runtime_skip`,
  - P22/P23/P24: non-promoting adapter support.
- [x] Define at least three candidate families:
  - Family A: stabilized Route-B spindle variant,
  - Family B: delayed-gate bifurcation motif,
  - Family C: guarded transfer corridor motif.
- [x] Preserve the fixed runtime envelope:
  - `512x512`, `dx=0.1`, unless a separate envelope justifies another fixed grid,
  - `simulation-v22-cuda.py`,
  - same Appendix-C event/action/split gates as Step 19.2 / 26F,
  - `v_guard` claim gate enabled,
  - same-seed control/positive/holdout panel,
  - at least three seeds per lane.
- [x] Define phased evaluation for each family:
  - static geometry/loading review,
  - baseline same-seed panel,
  - P20 robustness panel,
  - P26 bridge/audit refresh for successful families.
- [x] Define upgrade criteria:
  - positive beats holdout on event/action/split for all declared seeds at baseline,
  - control remains zero or below declared leakage tolerance,
  - P20 perturb/return does not reverse discrimination,
  - P20 perturb/return does not introduce material control leakage,
  - P22/P23/P24 attachments remain scope-compatible,
  - Step-10 passes,
  - Step-11 blocks descriptor overread and source-result smuggling,
  - Step-16 remains coherent.
- [x] Register 26G in the P26 policy bundle and experiment README.

Acceptance:
- 26G exists as a bounded post-26F claim-upgrade seed-family proposal.
- 26G does not claim upgrade by definition; it defines the seed families and gates needed to test whether upgrade is possible.
- The best expected near-term result is `candidate_continuation_support_review_ready`, not collapse, commitment, transfer, formal spark, or graph-equivalent semantics.

Interpretation boundary:
- 26G tests whether the after-26F blocker is partly seed-family and geometry/loading dependent.
- It does not alter detectors, solver semantics, or Paper-25 authority.
- If no family clears the upgrade criteria, the useful result is a sharper boundary map for fixed-substrate PDE expressivity.

Implementation details:
- Paper: `experiments/papers/26G-ClaimUpgradeSeedFamiliesForPDE-RC.md`.
- Status: defined as next bounded phase; no 26G seed-family artifacts or CUDA campaign have been run yet.

---

## **Step 27 - P26G Seed-Family Inventory**

- [x] Define the 26G seed-family inventory artifact:
  - `experiments/configs/p26g_claim_upgrade_seed_family_inventory_v1.json`.
- [x] Include all three proposed families:
  - Family A: stabilized Route-B spindle variant,
  - Family B: delayed-gate bifurcation motif,
  - Family C: guarded transfer corridor motif.
- [x] Mark Family A as the first execution target.
- [x] Record the after-26F baseline:
  - final blocker: `candidate_event_evidence_non_promoting`,
  - concrete P20 blocker: `p20_geometry_loading_window_brittleness`,
  - P21: `out_of_scope_fixed_runtime_skip`,
  - P22/P23/P24: non-promoting adapter support.
- [x] For each family, record:
  - intended positive landscape spec,
  - intended retained-negative holdout spec,
  - control lane,
  - descriptor sidecar or descriptor derivation rule,
  - initialized `C0` mass policy,
  - expected geometry/loading window,
  - expected event/action/split signature,
  - non-claims,
  - Paper-25 claim ceiling.
- [x] Record the fixed runtime envelope:
  - `512x512`,
  - `dx=0.1`,
  - `simulation-v22-cuda.py`,
  - same Appendix-C event/action/split gates as Step 19.2 / 26F,
  - `v_guard` claim gate enabled,
  - same-seed control/positive/holdout panel,
  - seeds `2701`, `2702`, `2703`.
- [x] Record minimal stop/go gates:
  - baseline same-seed panel must pass before P20 robustness,
  - P20 robustness must pass before bridge/audit refresh,
  - no audit refresh if the active family does not improve over Step-19.2 / 26F,
  - Family B/C activate only if Family A fails, remains non-promoting for motif-specific reasons, or succeeds but leaves `claim_upgrade_blocked_by_single_motif_dependence` open.

Acceptance:
- The inventory is sufficient to run Family A without deciding Family B/C implementation details.
- Family B/C are explicitly retained as deferred P26G candidates, not as prose-only alternatives.
- Family B/C are not blockers for the first Family A campaign.

Implementation details:
- Artifact: `experiments/configs/p26g_claim_upgrade_seed_family_inventory_v1.json`.
- Status: complete; Step 27 records Family A as the first execution target and preserves Family B/C as deferred motif-generalization candidates with explicit activation conditions.

---

## **Step 28 - P26G Family A Authoring and Static Loading Review**

- [x] Implement only Family A first:
  - stabilized Route-B spindle variant,
  - positive landscape spec,
  - retained-negative holdout spec,
  - descriptor sidecar or descriptor derivation rule.
- [x] Center initialized `C0` mass policy inside the observed Step-24B useful window:
  - sampled discrimination interval: `-2.5%` through `+5%`,
  - avoid `-10%`, `-5%`, and `+10%` loading regimes.
- [x] Run static source/loading review before CUDA:
  - validate landscape specs,
  - verify masks/labels/ridge/valley support are preserved or intentionally revised,
  - compute initial effective support,
  - compute `C0` loading summary,
  - check expected daughter-support occupancy,
  - check retained-negative contrast.
- [x] Produce static review artifact:
  - `experiments/configs/p26g_family_a_static_loading_review_v1.json`.
- [x] Reject before simulation if loading is outside the declared geometry/loading window.

Acceptance:
- Family A has concrete source artifacts and passes static geometry/loading review.
- No simulation is run if static review fails.

Implementation details:
- Positive landscape: `configs/landscapes/p26g-family-a-routeb-stabilized-positive-v1.json`.
- Holdout landscape: `configs/landscapes/p26g-family-a-routeb-stabilized-holdout-v1.json`.
- Positive descriptor: `experiments/configs/p26g_family_a_rich_region_descriptor_positive_v1.json`.
- Holdout descriptor: `experiments/configs/p26g_family_a_rich_region_descriptor_holdout_v1.json`.
- Static review: `experiments/configs/p26g_family_a_static_loading_review_v1.json`.
- Status: complete; Family A passes static review and is ready for Step 29 baseline CUDA panel.

---

## **Step 29 - P26G Family A Baseline Same-Seed Panel**

- [x] Run the minimal baseline panel only after Step 28 passes:
  - control,
  - Family-A-positive,
  - Family-A-holdout.
- [x] Use seeds:
  - `2701`,
  - `2702`,
  - `2703`.
- [x] Preserve runtime envelope:
  - `600` steps,
  - `512x512`,
  - `dx=0.1`,
  - `simulation-v22-cuda.py`,
  - same Appendix-C event/action/split gates,
  - `v_guard` claim gate enabled.
- [x] Expected run count:
  - 9 CUDA runs.
- [x] Summarize baseline:
  - `experiments/configs/p26g_family_a_baseline_campaign_summary_v1.json`.
- [x] Stop if baseline does not improve or at least match Step-19.2 / 26F:
  - positive must beat holdout on event/action/split for all three seeds,
  - control must stay zero or below declared leakage tolerance.
- [x] If baseline fails, record:
  - `no_upgrade_family_found`,
  - or `upgrade_family_candidate_non_promoting`,
  - and do not run Step 30.

Acceptance:
- Baseline either clears the stop/go gate for P20 robustness or produces a useful no-upgrade result.

Implementation details:
- Runner: `experiments/scripts/p26g_run_family_a_baseline_panel.py`.
- Compiled fields: `outputs/p26/p26g-family-a-fields-512/`.
- Campaign manifest: `outputs/p26/p26g-family-a-baseline-v1/campaign_manifest.json`.
- Summary: `experiments/configs/p26g_family_a_baseline_campaign_summary_v1.json`.
- Status: complete; all 9 CUDA runs passed, but Family A does not clear the strict Step-29 gate because seed `2703` ties holdout at zero on event/action/split.
- Classification: `upgrade_family_candidate_non_promoting`; Step 30 is not allowed for Family A without a new Family-A iteration or activation of Family B/C.

---

## **Step 29-A - P26G Family A.1 Seed-2703 Recovery Iteration**

- [x] Define Family A.1 as a bounded positive-only iteration:
  - keep Family A holdout unchanged,
  - keep control unchanged,
  - keep detector, solver, grid, policies, and Paper-25 gates unchanged,
  - revise only the Family A positive geometry/loading source.
- [x] Target the observed Step-29 failure mode:
  - seed `2703` positive/holdout tie at zero on event/action/split,
  - no control leakage,
  - no holdout leakage,
  - positive signal present on seeds `2701` and `2702`.
- [x] Move positive initialized `C0` loading away from the lower edge of the Step-24B useful window:
  - current Family A positive mass is approximately `-2.47%` vs Step 19.2,
  - target Family A.1 positive mass should be near `0%` to `+1.5%` vs Step 19.2,
  - add mass through localized parent/daughter/separatrix support, not diffuse carrier background.
- [x] Produce Family A.1 positive source artifact:
  - `configs/landscapes/p26g-family-a1-routeb-stabilized-positive-v1.json`.
- [x] Produce Family A.1 descriptor artifact:
  - `experiments/configs/p26g_family_a1_rich_region_descriptor_positive_v1.json`.
- [x] Produce Family A.1 static loading review:
  - `experiments/configs/p26g_family_a1_static_loading_review_v1.json`.
- [x] Re-run the 9-run Step-29 baseline panel:
  - control,
  - Family-A.1-positive,
  - unchanged Family-A-holdout,
  - seeds `2701`, `2702`, `2703`,
  - same fixed runtime envelope.
- [x] Produce Family A.1 baseline summary:
  - `experiments/configs/p26g_family_a1_baseline_campaign_summary_v1.json`.
- [x] Reopen Step 30 only if Family A.1 clears the original Step-29 gate:
  - positive beats holdout on event/action/split for all three seeds,
  - control remains zero or below declared leakage tolerance.

Acceptance:
- Family A.1 either fixes the seed `2703` inert-positive failure without introducing control/holdout leakage, or records a useful bounded failure.
- Step 29-A does not loosen Step-29 acceptance criteria.
- Step 29-A does not activate P20 robustness unless the revised baseline passes all three seeds.

Implementation boundary:
- Step 29-A is not a detector, threshold, solver, or Paper-25 gate change.
- Step 29-A is a source-geometry/loading repair iteration inside P26G Family A.

Implementation details:
- Positive source: `configs/landscapes/p26g-family-a1-routeb-stabilized-positive-v1.json`.
- Positive descriptor: `experiments/configs/p26g_family_a1_rich_region_descriptor_positive_v1.json`.
- Static review: `experiments/configs/p26g_family_a1_static_loading_review_v1.json`.
- Compiled fields: `outputs/p26/p26g-family-a1-fields-512/`.
- Campaign manifest: `outputs/p26/p26g-family-a1-baseline-v1/campaign_manifest.json`.
- Summary: `experiments/configs/p26g_family_a1_baseline_campaign_summary_v1.json`.
- Status: complete; all 9 CUDA runs passed, but A.1 fails the Step-29 gate because positive event/action/split is zero for all three seeds.
- Classification: `claim_upgrade_blocked_by_geometry_loading_brittleness`; Step 30 remains blocked.
- Interpretation: localized mass increase to `+1.05%` vs Step 19.2 overcorrected and suppressed the detector-legible positive signal, showing the useful geometry/loading window is non-monotonic.

---

## **Step 29-B - P26G Family A.2 Seed-2703 Rescue Micro-Sweep**

- [x] Define Family A.2 as a seed-specific discovery micro-sweep:
  - seed `2703` only,
  - control and Family-A holdout unchanged,
  - detector, solver, grid, policies, and Paper-25 gates unchanged,
  - no Step-30 reopening from seed-2703-only evidence.
- [x] Run first 4-run batch:
  - control seed `2703`,
  - unchanged Family-A holdout seed `2703`,
  - `positive_a2_low` seed `2703`,
  - `positive_a2_shape` seed `2703`.
- [x] Define `positive_a2_low`:
  - mass target approximately `-1.5%` to `-1.0%` vs Step 19.2,
  - minimal geometry change from Family A,
  - slight localized separatrix/daughter support increase.
- [x] Define `positive_a2_shape`:
  - mass target near Family A, approximately `-2.0%` vs Step 19.2,
  - geometry change preferred over mass increase,
  - slightly widen central separatrix or daughter anchors without increasing parent shell much.
- [x] Produce first-batch source artifacts:
  - `configs/landscapes/p26g-family-a2-low-routeb-positive-v1.json`,
  - `configs/landscapes/p26g-family-a2-shape-routeb-positive-v1.json`.
- [x] Produce first-batch static review:
  - `experiments/configs/p26g_family_a2_micro_sweep_static_review_v1.json`.
- [x] Produce first-batch CUDA manifest and summary:
  - `outputs/p26/p26g-family-a2-micro-sweep-batch1-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a2_micro_sweep_batch1_summary_v1.json`.
- [x] Skip the second 4-run batch because the first batch cleared seed `2703`:
  - `positive_a2_low` cleared seed `2703`,
  - `positive_a2_shape` cleared seed `2703`,
  - `positive_a2_shape` was selected for full validation.
- [x] If one seed-2703 candidate works, run a full 9-run Step-29 validation panel before Step 30:
  - control,
  - selected Family-A.2-positive,
  - unchanged Family-A holdout,
  - seeds `2701`, `2702`, `2703`.

Acceptance:
- Seed-specific discovery is allowed, but claim/audit progress is not.
- A seed-2703 hit is only a candidate for full Step-29 validation.
- Step 30 remains blocked until a full three-seed baseline passes.

Implementation boundary:
- Step 29-B does not loosen Step-29 criteria.
- Step 29-B does not change detector thresholds, solver semantics, runtime mode, or Paper-25 gates.
- Step 29-B exists to learn whether the seed-2703 failure is locally repairable before spending on full panels.

Implementation details:
- Candidate sources:
  - `configs/landscapes/p26g-family-a2-low-routeb-positive-v1.json`,
  - `configs/landscapes/p26g-family-a2-shape-routeb-positive-v1.json`.
- Static review: `experiments/configs/p26g_family_a2_micro_sweep_static_review_v1.json`.
- Batch-1 manifest: `outputs/p26/p26g-family-a2-micro-sweep-batch1-v1/campaign_manifest.json`.
- Batch-1 summary: `experiments/configs/p26g_family_a2_micro_sweep_batch1_summary_v1.json`.
- Selected candidate: `positive_a2_shape`.
- Full validation manifest: `outputs/p26/p26g-family-a2-shape-validation-v1/campaign_manifest.json`.
- Full validation summary: `experiments/configs/p26g_family_a2_shape_validation_campaign_summary_v1.json`.
- Status: complete as partial repair; seed `2703` is repaired and event evidence is nonzero on all three seeds, but seed `2701` action/split remain tied at zero.
- Classification: `upgrade_family_candidate_non_promoting`; Step 30 remains blocked.

---

## **Step 29-C - P26G Family A.3 Seed-2701 Action/Split Rescue**

- [x] Record the method used to derive Step 29-C:
  - compare Family A, A.1, and A.2-shape seed-level outcomes,
  - inspect seed `2701` action/split failure reasons,
  - infer which geometry/loading surfaces shifted each seed across detector boundaries.
- [x] Produce derivation record:
  - `experiments/configs/p26g_family_a3_derivation_record_v1.json`.
- [x] Define Family A.3 as a seed-2701 action/split micro-sweep:
  - seed `2701` only,
  - control and Family-A holdout unchanged,
  - detector, solver, grid, policies, and Paper-25 gates unchanged,
  - no Step-30 reopening from seed-2701-only evidence.
- [x] Use `positive_a2_shape` as the base:
  - preserve A2-shape daughter geometry that repaired seed `2703`,
  - avoid A1-style parent-shell mass increase,
  - restore persistence/continuity through separatrix or relief-band support.
- [x] Run first 4-run batch:
  - control seed `2701`,
  - unchanged Family-A holdout seed `2701`,
  - `positive_a3_bridge` seed `2701`,
  - `positive_a3_relief` seed `2701`.
- [x] Define `positive_a3_bridge`:
  - A2-shape base,
  - slightly stronger/wider central separatrix,
  - minimally stronger relief bands,
  - parent shell unchanged.
- [x] Define `positive_a3_relief`:
  - A2-shape base,
  - central separatrix near A2-shape,
  - stronger/wider upper and lower relief bands,
  - anchors unchanged or minimally changed.
- [x] Produce first-batch source artifacts:
  - `configs/landscapes/p26g-family-a3-bridge-routeb-positive-v1.json`,
  - `configs/landscapes/p26g-family-a3-relief-routeb-positive-v1.json`.
- [x] Produce first-batch static review:
  - `experiments/configs/p26g_family_a3_micro_sweep_static_review_v1.json`.
- [x] Produce first-batch CUDA manifest and summary:
  - `outputs/p26/p26g-family-a3-micro-sweep-batch1-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a3_micro_sweep_batch1_summary_v1.json`.
- [x] If one seed-2701 candidate works, run a full 9-run Step-29 validation panel before Step 30:
  - control,
  - selected Family-A.3-positive,
  - unchanged Family-A holdout,
  - seeds `2701`, `2702`, `2703`.

Acceptance:
- Seed-specific discovery is allowed, but claim/audit progress is not.
- A seed-2701 hit is only a candidate for full Step-29 validation.
- Step 30 remains blocked until a full three-seed baseline passes.

Implementation boundary:
- Step 29-C does not loosen Step-29 criteria.
- Step 29-C does not change detector thresholds, solver semantics, runtime mode, or Paper-25 gates.
- Step 29-C records the method by which candidate designs are inferred from prior seed shifts.

Implementation details:
- Derivation record: `experiments/configs/p26g_family_a3_derivation_record_v1.json`.
- Source artifacts:
  - `configs/landscapes/p26g-family-a3-bridge-routeb-positive-v1.json`,
  - `configs/landscapes/p26g-family-a3-relief-routeb-positive-v1.json`.
- Static review: `experiments/configs/p26g_family_a3_micro_sweep_static_review_v1.json`.
- Micro-sweep fields: `outputs/p26/p26g-family-a3-micro-sweep-fields-512/`.
- Micro-sweep manifest: `outputs/p26/p26g-family-a3-micro-sweep-batch1-v1/campaign_manifest.json`.
- Micro-sweep summary: `experiments/configs/p26g_family_a3_micro_sweep_batch1_summary_v1.json`.
- First-batch result:
  - control seed `2701`: event/action/split `0.0/0.0/0.0`,
  - holdout seed `2701`: event/action/split `0.0/0.0/0.0`,
  - `positive_a3_bridge` seed `2701`: event/action/split `0.09833333333333333/0.03666666666666667/0.03666666666666667`,
  - `positive_a3_relief` seed `2701`: event/action/split `0.013333333333333334/0.0016666666666666668/0.0016666666666666668`.
- Selected candidate for full validation: `positive_a3_bridge`.
- Full-validation fields: `outputs/p26/p26g-family-a3-bridge-validation-fields-512/`.
- Full-validation manifest: `outputs/p26/p26g-family-a3-bridge-validation-v1/campaign_manifest.json`.
- Full-validation summary: `experiments/configs/p26g_family_a3_bridge_validation_campaign_summary_v1.json`.
- Full-validation result:
  - seed `2701` positive event/action/split `0.02666666666666667/0.006666666666666667/0.006666666666666667`,
  - seed `2702` positive event/action/split `0.013333333333333334/0.0/0.0`,
  - seed `2703` positive event/action/split `0.01/0.0/0.0`,
  - all control and holdout event/action/split fractions remained `0.0`.
- Status: complete as a seed-2701 repair but not a family repair; `positive_a3_bridge` restores seed `2701` action/split and regresses seeds `2702`/`2703` action/split to zero.
- Classification: `upgrade_family_candidate_non_promoting`; Step 30 remains blocked.

---

## **Step 29-D - P26G Family A.4 A2/A3 Field-Effect Prediction Test**

- [x] Record the A2-shape to A3-bridge correlation used to predict A4:
  - A3 bridge repaired seed `2701`,
  - the same bridge shift regressed seeds `2702` and `2703`,
  - A3 degraded normal-form fit and spark-proxy support relative to A2,
  - therefore A4 should interpolate or add local persistence rather than further strengthen the center.
- [x] Produce prediction record:
  - `experiments/configs/p26g_family_a4_prediction_record_v1.json`.
- [x] Define Family A.4 as a three-positive-seed micro-screen:
  - seeds `2701`, `2702`, `2703`,
  - positive candidates only for screening,
  - no Step-30 reopening from positive-only evidence,
  - full validation required if any candidate clears the screen.
- [x] Define `positive_a4_half_bridge`:
  - A2-shape base,
  - half-step central separatrix interpolation between A2-shape and A3-bridge,
  - half-step relief-band interpolation.
- [x] Define `positive_a4_anchor_persistence`:
  - A2-shape central separatrix and relief bands,
  - minimally stronger/wider daughter anchors,
  - no central-bridge escalation.
- [x] Produce source artifacts:
  - `configs/landscapes/p26g-family-a4-half-bridge-routeb-positive-v1.json`,
  - `configs/landscapes/p26g-family-a4-anchor-persistence-routeb-positive-v1.json`.
- [x] Produce static review:
  - `experiments/configs/p26g_family_a4_micro_screen_static_review_v1.json`.
- [x] Run first 6-run positive-only CUDA screen:
  - `positive_a4_half_bridge` seeds `2701`, `2702`, `2703`,
  - `positive_a4_anchor_persistence` seeds `2701`, `2702`, `2703`.
- [x] Produce first-screen manifest and summary:
  - `outputs/p26/p26g-family-a4-micro-screen-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a4_micro_screen_summary_v1.json`.
- [x] If one candidate has nonzero event/action/split on all three positive seeds, run full 9-run validation before Step 30:
  - control,
  - selected Family-A.4-positive,
  - unchanged Family-A holdout,
  - seeds `2701`, `2702`, `2703`.

Acceptance:
- The screen tests prediction quality, not claim readiness.
- Positive-only evidence can select a candidate but cannot reopen Step 30.
- Step 30 remains blocked until a full three-seed control/positive/holdout validation passes.

Implementation boundary:
- Step 29-D does not loosen Step-29 criteria.
- Step 29-D does not change detector thresholds, solver semantics, runtime mode, or Paper-25 gates.
- Step 29-D records whether the A2/A3 field-effect model predicts the next geometry response better than one-seed tuning.

Implementation details:
- Prediction record: `experiments/configs/p26g_family_a4_prediction_record_v1.json`.
- Source artifacts:
  - `configs/landscapes/p26g-family-a4-half-bridge-routeb-positive-v1.json`,
  - `configs/landscapes/p26g-family-a4-anchor-persistence-routeb-positive-v1.json`.
- Static review: `experiments/configs/p26g_family_a4_micro_screen_static_review_v1.json`.
- Micro-screen fields: `outputs/p26/p26g-family-a4-micro-screen-fields-512/`.
- Micro-screen manifest: `outputs/p26/p26g-family-a4-micro-screen-v1/campaign_manifest.json`.
- Micro-screen summary: `experiments/configs/p26g_family_a4_micro_screen_summary_v1.json`.
- Micro-screen result:
  - `positive_a4_anchor_persistence` passed all three positive seeds with action/split `0.03333333333333333`, `0.03666666666666667`, `0.03`,
  - `positive_a4_half_bridge` passed all three positive seeds with action/split `0.0033333333333333335`, `0.03333333333333333`, `0.04666666666666667`.
- Selected candidate for full validation: `positive_a4_anchor_persistence`.
- Full-validation fields: `outputs/p26/p26g-family-a4-anchor-validation-fields-512/`.
- Full-validation manifest: `outputs/p26/p26g-family-a4-anchor-validation-v1/campaign_manifest.json`.
- Full-validation summary: `experiments/configs/p26g_family_a4_anchor_validation_campaign_summary_v1.json`.
- Full-validation result:
  - seed `2701` positive event/action/split `0.09833333333333333/0.03333333333333333/0.03333333333333333`,
  - seed `2702` positive event/action/split `0.09833333333333333/0.02666666666666667/0.02666666666666667`,
  - seed `2703` positive event/action/split `0.09833333333333333/0.028333333333333332/0.028333333333333332`,
  - all control and holdout event/action/split fractions remained `0.0`.
- Status: complete; A4 anchor-persistence passes the full same-seed control/positive/holdout validation.
- Classification: `upgrade_family_candidate_ready_for_step30`; Step 30 is now allowed for the A4 anchor-persistence artifact set.

---

## **Step 30 - P26G Family A Minimal P20 Robustness Panel**

- [x] Run only if Step 29 baseline passes, if Step 29-A passes after Family A.1 repair, if Step 29-B finds a candidate and that candidate passes a full 9-run Step-29 validation panel, if Step 29-C finds a candidate and that candidate passes a full 9-run Step-29 validation panel, or if Step 29-D finds a candidate and that candidate passes a full 9-run Step-29 validation panel.
- [x] Use amplitude-only perturbations:
  - `-2.5%`,
  - `+5%`.
- [x] Run lanes:
  - control,
  - Family-A-positive,
  - Family-A-holdout.
- [x] Use seeds:
  - `2701`,
  - `2702`,
  - `2703`.
- [x] Expected run count:
  - 18 CUDA runs.
- [x] Add one family-specific stress point only if `-2.5%` / `+5%` are ambiguous.
- [x] Summarize and classify:
  - `experiments/configs/p26g_claim_upgrade_campaign_summary_v1.json`.
- [x] Classify as one of:
  - `no_upgrade_family_found`,
  - `upgrade_family_candidate_non_promoting`,
  - `candidate_continuation_support_review_ready`,
  - `claim_upgrade_blocked_by_control_leakage`,
  - `claim_upgrade_blocked_by_geometry_loading_brittleness`,
  - `claim_upgrade_blocked_by_single_motif_dependence`.

Acceptance:
- P20 robustness does not reverse positive-vs-holdout discrimination.
- P20 robustness does not introduce material control leakage.
- If either condition fails, stop before Step 31.

Current status:
- Completed on the Step-29-D A4 anchor-persistence artifact set.
- Step 31 remains blocked because Step 30 failed P20 robustness and retained-control criteria.

Implementation details:
- Active family: `family_a4_anchor_persistence`.
- Baseline validation input: `experiments/configs/p26g_family_a4_anchor_validation_campaign_summary_v1.json`.
- Runner: `experiments/scripts/p26f_run_step24_p20_perturb_return_panel.py`.
- Campaign manifest: `outputs/p26/p26g-step30-a4-anchor-p20-robustness-v1/campaign_manifest.json`.
- Summary: `experiments/configs/p26g_claim_upgrade_campaign_summary_v1.json`.
- All 18 CUDA runs completed successfully.
- Runtime boundary preserved:
  - amplitude-only `C0` perturbation,
  - topology unchanged,
  - detector and solver semantics unchanged,
  - `v_guard` and Appendix-C gates enabled.
- `-2.5%` result:
  - control leakage on seeds `2701`, `2702`, `2703`,
  - positive event/action/split suppressed to zero on seeds `2701` and `2702`,
  - candidate-support pass: `false`.
- `+5%` result:
  - positive remains above holdout on all seeds,
  - control leakage appears on seeds `2701` and `2703`,
  - candidate-support pass: `false`.
- Classification: `claim_upgrade_blocked_by_control_leakage`.
- Secondary blocker: `claim_upgrade_blocked_by_geometry_loading_brittleness`.
- Step 30 does not invalidate the A4 baseline result; it blocks progression to Step 31 for this artifact set.

---

## **Step 30-A - P26G Step-30 Robustness Failure Analysis**

- [x] Analyze where Step 30 robustness failed:
  - positive-lane suppression,
  - control leakage,
  - holdout behavior,
  - seed-specific effects.
- [x] Correlate Step 30 failures with Step 29* geometry/loading lessons:
  - A2 event legibility but weak action/split,
  - A3 central-bridge over-shift,
  - A4 local-anchor baseline success,
  - Step 30 amplitude-window brittleness.
- [x] Produce analysis artifact:
  - `experiments/configs/p26g_step30a_robustness_failure_analysis_v1.json`.
- [x] Separate what positive geometry can and cannot fix:
  - can target `-2.5%` positive underload for seeds `2701` and `2702`,
  - can target `+5%` positive action/split margin reduction,
  - cannot fix control leakage caused by perturbing the control lane.
- [x] Decide whether 29-E is meaningful:
  - yes, but only as a positive-lane robustness redesign,
  - no, if interpreted as sufficient to pass Step 30 without addressing control-envelope leakage.

Acceptance:
- Step 30-A must not loosen Step-30 acceptance criteria.
- Step 30-A must not promote A4 despite the strong baseline.
- Step 30-A must explicitly identify whether the blocker is positive-lane design, control-envelope design, or both.

Implementation details:
- Analysis artifact: `experiments/configs/p26g_step30a_robustness_failure_analysis_v1.json`.
- Result:
  - `-2.5%` exposes combined positive underload and control leakage,
  - `+5%` preserves positive-over-holdout but introduces control leakage,
  - control leakage is independent of positive-lane source geometry.
- Classification: `robustness_blocked_by_control_envelope_and_positive_loading_window`.
- Consequence: Step 29-E can be generated as a positive-lane robustness candidate, but a full Step-30 pass also requires either a control-stable retained-control design or a separate decision about the robustness envelope.

---

## **Step 29-E - P26G Family A.5 Robustness-Aware Positive Redesign**

- [x] Generate 29-E from both Step 29* and Step 30-A:
  - use A4 anchor-persistence as the baseline,
  - preserve A4 local daughter-anchor persistence,
  - avoid A3-style central-bridge escalation,
  - target the `-2.5%` positive underload failure,
  - preserve or improve `+5%` positive action/split margin.
- [x] Produce prediction record:
  - `experiments/configs/p26g_family_a5_prediction_record_v1.json`.
- [x] Define at least two A5 candidates:
  - one candidate for mild positive-lane loading-window widening,
  - one candidate for local support persistence without global parent-shell mass increase.
- [x] Run a positive-only robustness screen before full validation:
  - candidate positives only,
  - seeds `2701`, `2702`, `2703`,
  - perturbations `-2.5%`, baseline, `+5%`.
- [x] Produce screen manifest and summary:
  - `outputs/p26/p26g-family-a5-anchor-loading-window-positive-robustness-screen-v1/campaign_manifest.json`,
  - `outputs/p26/p26g-family-a5-anchor-relief-window-positive-robustness-screen-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a5_positive_robustness_screen_summary_v1.json`.
- [x] Evaluate whether one candidate clears positive-only robustness:
  - result: no candidate cleared strict positive-only robustness;
  - no full same-seed control/positive/holdout validation was run.
- [x] Do not claim Step-30 pass from 29-E unless control-envelope leakage is also resolved.

Implementation record:
- Added A5 source candidates:
  - `configs/landscapes/p26g-family-a5-anchor-loading-window-routeb-positive-v1.json`,
  - `configs/landscapes/p26g-family-a5-anchor-relief-window-routeb-positive-v1.json`.
- Added static review:
  - `experiments/configs/p26g_family_a5_positive_robustness_screen_static_review_v1.json`.
- Runtime result:
  - loading-window candidate technical runs passed, but strict screen failed at `-2.5%` for all three seeds (`event/action/split = 0/0/0`);
  - relief-window candidate repaired `-2.5%` underload for all three seeds, but failed at `+5%` seed `2703` with event-positive/action-zero/split-zero behavior;
  - classification: `informative_near_miss_no_candidate_clears_strict_positive_only_screen`.
- Interpretation:
  - local relief/support persistence is the better correction direction than mild loading-window widening;
  - the positive-lane loading window remains asymmetric and seed-sensitive;
  - 29-E does not resolve Step-30 retained-control leakage.

Acceptance:
- 29-E is a positive-lane robustness candidate search, not a claim-upgrade step.
- Positive-only success can reopen full validation, but it cannot bypass Step 30-A's control-envelope blocker.
- Step 31 remains blocked unless both positive robustness and retained-control criteria pass.

Implementation boundary:
- Step 29-E does not change detector thresholds, solver semantics, runtime mode, or Paper-25 gates.
- Step 29-E does not reinterpret control leakage as acceptable.
- Step 29-E exists to test whether the positive-lane part of Step 30 failure is repairable with current geometry/loading knowledge.

---

## **Step 29-F - P26G Family A.6 Balanced Relief Candidate**

- [x] Generate A6 from the Step-29-E near miss:
  - use A5 relief-window as the immediate parent,
  - preserve A5's successful `-2.5%` relief/support mechanism,
  - reduce relief-band strength enough to target the `+5%` seed-`2703` action/split dropout,
  - do not add global parent-shell mass or A3-style central bridge escalation.
- [x] Produce prediction record:
  - `experiments/configs/p26g_family_a6_prediction_record_v1.json`.
- [x] Add A6 source landscape:
  - `configs/landscapes/p26g-family-a6-balanced-relief-routeb-positive-v1.json`.
- [x] Compile A6 512x512 field:
  - `outputs/p26/p26g-family-a6-balanced-relief-fields-512/positive/init_field.npz`.
- [x] Run positive-only robustness screen:
  - seeds `2701`, `2702`, `2703`,
  - perturbations `-2.5%`, baseline, `+5%`,
  - positive lane only,
  - existing `simulation-v22-cuda.py` runtime,
  - Appendix-C and `v_guard` gates unchanged.
- [x] Produce A6 screen manifest and summary:
  - `outputs/p26/p26g-family-a6-balanced-relief-positive-robustness-screen-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a6_positive_robustness_screen_summary_v1.json`.
- [x] Evaluate whether A6 clears positive-only robustness:
  - result: A6 did not clear strict positive-only robustness;
  - no full same-seed control/positive/holdout validation was run.
- [x] Do not claim Step-30 pass unless retained-control leakage is also resolved.

Implementation record:
- A6 source:
  - `configs/landscapes/p26g-family-a6-balanced-relief-routeb-positive-v1.json`.
- A6 static review:
  - `experiments/configs/p26g_family_a6_positive_robustness_screen_static_review_v1.json`.
- Runtime result:
  - A6 fixed the A5 `+5%` seed-`2703` action/split dropout;
  - A6 reintroduced a `-2.5%` seed-`2702` failure (`event/action/split = 0/0/0`);
  - eight of nine positive-only runs passed the event/action/split triplet criterion;
  - classification: `near_miss_opposite_edge_failure_no_strict_positive_only_pass`.
- Interpretation:
  - the active tuning variable is now very likely relief-band width/coherence, not parent-shell mass or central-bridge strength;
  - A5 and A6 bracket a narrow viable window: A5 protects negative loading but loses `+5%` seed-`2703`, while A6 restores `+5%` seed-`2703` but loses `-2.5%` seed-`2702`;
  - the next candidate should interpolate between A5 and A6, not introduce a new geometry family.

Acceptance:
- A6 is an evolutionary positive-lane design step, not a claim-upgrade step.
- A6 clears only if every screened seed and perturbation has nonzero Appendix-C event, action, and split fractions.
- A6 must preserve the detector/runtime boundary used in Steps 29-E and 30.

Implementation boundary:
- Step 29-F changes only source geometry.
- Step 29-F does not change detector thresholds, solver semantics, runtime mode, Paper-25 gates, or retained-control interpretation.
- Step 29-F can identify a better active-family positive candidate, but it cannot by itself resolve Step-30 control leakage.

---

## **Step 29-G - P26G Family A.7 Midpoint Relief Probe and Screen**

- [x] Generate A7 from the A5/A6 bracket:
  - A5 relief protects the `-2.5%` edge but loses `+5%` seed `2703`;
  - A6 relief restores `+5%` seed `2703` but loses `-2.5%` seed `2702`;
  - A7 uses the midpoint relief settings: width `0.01925`, coherence `0.2325`.
- [x] Produce prediction record:
  - `experiments/configs/p26g_family_a7_prediction_record_v1.json`.
- [x] Add A7 source landscape:
  - `configs/landscapes/p26g-family-a7-midpoint-relief-routeb-positive-v1.json`.
- [x] Compile A7 512x512 field:
  - `outputs/p26/p26g-family-a7-midpoint-relief-fields-512/positive/init_field.npz`.
- [x] Run cheap 200-step edge probe before full screening:
  - `-2.5%`, seed `2702`;
  - `+5%`, seed `2703`;
  - positive lane only.
- [x] Run 600-step edge confirmation because the 200-step probe was warning-only:
  - `-2.5%`, seed `2702`;
  - `+5%`, seed `2703`;
  - result: both targeted edges passed at 600 steps.
- [x] Run full 600-step positive-only screen:
  - seeds `2701`, `2702`, `2703`,
  - perturbations `-2.5%`, baseline, `+5%`,
  - positive lane only.
- [x] Produce A7 probe/screen summary:
  - `outputs/p26/p26g-family-a7-midpoint-relief-positive-edge-probe-v1/campaign_manifest.json`,
  - `outputs/p26/p26g-family-a7-midpoint-relief-positive-edge-confirm-v1/campaign_manifest.json`,
  - `outputs/p26/p26g-family-a7-midpoint-relief-positive-robustness-screen-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a7_positive_robustness_summary_v1.json`.
- [x] Evaluate whether full positive-only robustness passes:
  - result: A7 did not clear strict positive-only robustness;
  - no Step-30-style same-seed control/positive/holdout validation was run.
- [x] Do not claim Step-30 pass unless retained-control leakage is also resolved.

Implementation record:
- A7 source:
  - `configs/landscapes/p26g-family-a7-midpoint-relief-routeb-positive-v1.json`.
- A7 runtime summary:
  - `experiments/configs/p26g_family_a7_positive_robustness_summary_v1.json`.
- Runtime result:
  - the 200-step edge probe was not reliable as a rejection gate: `-2.5%` seed `2702` was zero at 200 steps but passed at 600 steps;
  - targeted 600-step edge confirmation passed both known A5/A6 failure edges;
  - the full 9-run screen failed two different edges: `-2.5%` seed `2703` and `+5%` seed `2702`;
  - seven of nine positive-only runs passed the event/action/split triplet criterion;
  - classification: `targeted_edges_pass_full_positive_screen_fails_not_step30_eligible`.
- Interpretation:
  - the midpoint interpolation does not solve the bracket;
  - the viable region is not monotonic in relief width/coherence across seeds;
  - further improvement likely requires a second independent local parameter or a small two-dimensional search, not another single midpoint.

Acceptance:
- A7 probe pass only permits full screening; it is not acceptance.
- A7 positive-only pass only permits Step-30-style validation; it is not claim upgrade.
- A7 must pass Step-30 retained-control criteria before any downstream Step-31 bridge/audit refresh can be considered.

Implementation boundary:
- Step 29-G changes only source geometry for the positive candidate.
- Step 29-G does not change detector thresholds, solver semantics, runtime mode, Paper-25 gates, or retained-control interpretation.
- Step 29-G is allowed to use 200-step probes only as a design filter; audit-grade comparison remains 600-step unless explicitly superseded.

---

## **Step 29-H - P26G Family A.8 True-Basin Buffered Relief Probe**

- [x] Generate A8 from the A5/A6/A7 nonlinear robustness boundary:
  - start from A5 relief-window because it protected the `-2.5%` edge across seeds,
  - keep A5 relief bands for negative-loading persistence,
  - add small local inner daughter-buffer basins near the anchor shoulders,
  - avoid parent-shell mass increase,
  - avoid central bridge escalation.
- [x] Produce prediction record:
  - `experiments/configs/p26g_family_a8_prediction_record_v1.json`.
- [x] Add A8 source landscape:
  - `configs/landscapes/p26g-family-a8-true-basin-buffered-relief-routeb-positive-v1.json`.
- [x] Compile A8 512x512 field:
  - `outputs/p26/p26g-family-a8-true-basin-buffered-relief-fields-512/positive/init_field.npz`.
- [x] Run one-seed 600-step positive probe:
  - seed `2703`,
  - perturbations `-2.5%`, baseline, `+5%`,
  - positive lane only,
  - existing `simulation-v22-cuda.py` runtime,
  - Appendix-C and `v_guard` gates unchanged.
- [x] Produce A8 one-seed probe summary:
  - `outputs/p26/p26g-family-a8-true-basin-buffered-relief-positive-seed2703-probe-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a8_seed2703_probe_summary_v1.json`.
- [x] Evaluate whether the one-seed probe passes:
  - result: A8 did not clear the seed-`2703` starter probe;
  - no full 9-run positive-only screen was run.
- [x] Do not claim Step-30 eligibility unless the full positive-only screen passes.
- [x] Do not claim Step-30 pass unless retained-control leakage is also resolved.

Implementation record:
- A8 source:
  - `configs/landscapes/p26g-family-a8-true-basin-buffered-relief-routeb-positive-v1.json`.
- A8 static review:
  - `experiments/configs/p26g_family_a8_static_review_v1.json`.
- Runtime result:
  - baseline seed `2703` passed (`event/action/split = 0.098333/0.033333/0.033333`);
  - `+5%` seed `2703` passed (`event/action/split = 0.063333/0.016667/0.016667`);
  - `-2.5%` seed `2703` failed as event-only (`event/action/split = 0.010000/0.000000/0.000000`);
  - classification: `failed_seed2703_probe_negative_loading_event_only`.
- Interpretation:
  - inner daughter buffers helped the positive-loading side but did not create a true basin across loading signs;
  - the negative-loading failure moved from full dropout to event-only, which is informative but not enough;
  - A8 should not be promoted to all-seed screening in this form.

Acceptance:
- A8 one-seed success is only a design signal, not acceptance.
- A8 must pass full positive-only robustness before any Step-30-style validation.
- A8 must pass Step-30 retained-control criteria before any downstream Step-31 bridge/audit refresh can be considered.

Implementation boundary:
- Step 29-H changes only source geometry for the positive candidate.
- Step 29-H does not change detector thresholds, solver semantics, runtime mode, Paper-25 gates, or retained-control interpretation.
- Step 29-H treats `2703` as an informative first probe, not as a substitute for all-seed robustness.

---

## **Step 29-I - P26G Family A.9 Counterpart-Buffered Relief Probe**

- [x] Generate A9 from the A8 seed-`2703` probe:
  - keep A5/A8 relief bands for negative-loading persistence,
  - soften A8 inner daughter buffers slightly,
  - add small off-axis counterpart buffers inside each daughter support,
  - treat counterpart buffers as local reserve support, not third-daughter event targets,
  - avoid parent-shell mass increase,
  - avoid central bridge escalation.
- [x] Produce prediction record:
  - `experiments/configs/p26g_family_a9_prediction_record_v1.json`.
- [x] Add A9 source landscape:
  - `configs/landscapes/p26g-family-a9-counterpart-buffered-relief-routeb-positive-v1.json`.
- [x] Compile A9 512x512 field:
  - `outputs/p26/p26g-family-a9-counterpart-buffered-relief-fields-512/positive/init_field.npz`.
- [x] Run one-seed 600-step positive probe:
  - seed `2703`,
  - perturbations `-2.5%`, baseline, `+5%`,
  - positive lane only,
  - existing `simulation-v22-cuda.py` runtime,
  - Appendix-C and `v_guard` gates unchanged.
- [x] Produce A9 one-seed probe summary:
  - `outputs/p26/p26g-family-a9-counterpart-buffered-relief-positive-seed2703-probe-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a9_seed2703_probe_summary_v1.json`.
- [x] Evaluate whether the one-seed probe passes:
  - result: A9 cleared the seed-`2703` starter probe;
  - next action: promote A9 to the full 9-run positive-only robustness screen.
- [x] Do not claim Step-30 eligibility unless the full positive-only screen passes.
- [x] Do not claim Step-30 pass unless retained-control leakage is also resolved.

Implementation record:
- A9 source:
  - `configs/landscapes/p26g-family-a9-counterpart-buffered-relief-routeb-positive-v1.json`.
- A9 one-seed probe summary:
  - `experiments/configs/p26g_family_a9_seed2703_probe_summary_v1.json`.
- A9 full positive-only screen summary:
  - `experiments/configs/p26g_family_a9_positive_robustness_screen_summary_v1.json`.
- Runtime result:
  - `-2.5%` seed `2703` passed (`event/action/split = 0.065000/0.030000/0.030000`);
  - baseline seed `2703` passed but with thin margin (`event/action/split = 0.013333/0.001667/0.001667`);
  - `+5%` seed `2703` passed (`event/action/split = 0.098333/0.033333/0.033333`);
  - classification: `seed2703_probe_pass_promote_to_full_positive_screen`.
- Full-screen result:
  - eight of nine full positive-only runs passed;
  - `-2.5%` seed `2701` failed (`event/action/split = 0.000000/0.000000/0.000000`);
  - classification: `near_miss_positive_only_screen_fails_minus025_seed2701`;
  - A9 is not Step-30 eligible in this form.
- Interpretation:
  - the counterpart-buffer hypothesis is supported for seed `2703`;
  - the full screen shows the same robustness pattern as A5/A6/A7: the repair moved the underload failure to another seed rather than eliminating it;
  - baseline margin is fragile and should be watched in the full all-seed screen;
  - a further Family-A candidate would need to preserve the counterpart-buffer improvement while restoring underload support for seed `2701`.

Acceptance:
- A9 one-seed success is only a design signal, not acceptance.
- A9 must pass full positive-only robustness before any Step-30-style validation.
- A9 must pass Step-30 retained-control criteria before any downstream Step-31 bridge/audit refresh can be considered.

Implementation boundary:
- Step 29-I changes only source geometry for the positive candidate.
- Step 29-I does not change detector thresholds, solver semantics, runtime mode, Paper-25 gates, or retained-control interpretation.
- Step 29-I must not reinterpret counterpart buffers as additional semantic daughter regions.

---

## **Step 29-J - P26G Family A.10 Basin-Ecology Probe**

- [x] Generate A10 from the A9 near miss using a phenomenology-first design:
  - treat each daughter as a local basin ecology, not only an anchor/corridor pair,
  - keep A9 inner action buffers and off-axis counterpart buffers,
  - add small outer reserve shoulders inside each daughter support,
  - treat reserve shoulders as local support, not additional daughter event targets,
  - avoid parent-shell mass increase,
  - avoid central bridge escalation.
- [x] Produce prediction record:
  - `experiments/configs/p26g_family_a10_prediction_record_v1.json`.
- [x] Add A10 source landscape:
  - `configs/landscapes/p26g-family-a10-basin-ecology-routeb-positive-v1.json`.
- [x] Compile A10 512x512 field:
  - `outputs/p26/p26g-family-a10-basin-ecology-fields-512/positive/init_field.npz`.
- [x] Run one-seed 600-step positive probe:
  - seed `2701`,
  - perturbations `-2.5%`, baseline, `+5%`,
  - positive lane only,
  - existing `simulation-v22-cuda.py` runtime,
  - Appendix-C and `v_guard` gates unchanged.
- [x] Produce A10 one-seed probe summary:
  - `outputs/p26/p26g-family-a10-basin-ecology-positive-seed2701-probe-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a10_seed2701_probe_summary_v1.json`.
- [x] Evaluate whether the one-seed probe passes:
  - result: A10 cleared the seed-`2701` starter probe;
  - next action: promote A10 to the full 9-run positive-only robustness screen.
- [x] Run incremental 600-step positive-only screen for remaining seeds:
  - seeds `2702` and `2703`,
  - perturbations `-2.5%`, baseline, `+5%`,
  - positive lane only,
  - existing `simulation-v22-cuda.py` runtime,
  - seed `2701` not rerun because the starter probe already covered it.
- [x] Produce A10 full positive-only robustness screen summary:
  - `outputs/p26/p26g-family-a10-basin-ecology-positive-seeds2702-2703-screen-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a10_positive_robustness_screen_summary_v1.json`.
- [x] Evaluate whether the full positive-only screen passes:
  - result: A10 cleared all 9 positive-only seed/perturbation triplets;
  - next action: promote A10 to Step-30-style retained-control/holdout validation.
- [x] Do not claim Step-30 eligibility unless the full positive-only screen passes.
- [x] Do not claim Step-30 pass unless retained-control leakage is also resolved.

Implementation record:
- A10 source:
  - `configs/landscapes/p26g-family-a10-basin-ecology-routeb-positive-v1.json`.
- A10 one-seed probe summary:
  - `experiments/configs/p26g_family_a10_seed2701_probe_summary_v1.json`.
- A10 positive-only robustness summary:
  - `experiments/configs/p26g_family_a10_positive_robustness_screen_summary_v1.json`.
- A10 handoff:
  - `experiments/papers/26G-Handoff.md`.
- Static correction:
  - the first reserve-shoulder placement was field-identical to A9 because existing anchors overwrote it;
  - the shoulders were moved farther outer/off-axis so A10 creates a real but small local reserve-support delta.
- Runtime result:
  - `-2.5%` seed `2701` passed (`event/action/split = 0.101667/0.038333/0.038333`);
  - baseline seed `2701` passed (`event/action/split = 0.085000/0.038333/0.038333`);
  - `+5%` seed `2701` passed (`event/action/split = 0.098333/0.026667/0.026667`);
  - seed `2702` passed all remaining perturbations, with weakest point at `-2.5%` (`event/action/split = 0.013333/0.003333/0.003333`);
  - seed `2703` passed all remaining perturbations, including the previously brittle `-2.5%` case (`event/action/split = 0.101667/0.048333/0.048333`);
  - classification: `positive_only_robustness_screen_passes_all_9_triplets`.
- Interpretation:
  - the basin-ecology design signal now clears the positive-only robustness filter;
  - outer reserve shoulders repaired the A9 `-2.5%` seed-`2701` failure without suppressing baseline or `+5%` for that seed;
  - distributed reserve support also avoided the A7/A8 seed-`2703` brittleness;
  - A10 is eligible for Step-30-style retained-control/holdout validation, but has not passed Step 30.

Acceptance:
- A10 one-seed success was only a design signal, not acceptance.
- A10 passed full positive-only robustness before any Step-30-style validation.
- A10 must pass Step-30 retained-control criteria before any downstream Step-31 bridge/audit refresh can be considered.

Implementation boundary:
- Step 29-J changes only source geometry for the positive candidate.
- Step 29-J does not change detector thresholds, solver semantics, runtime mode, Paper-25 gates, or retained-control interpretation.
- Step 29-J must not reinterpret reserve shoulders as additional semantic daughter regions.

---

## **Step 29-K - P26G Family A10 Retained-Negative Baseline Validation**

- [x] Assemble A10 retained-negative field root:
  - control from existing Family-A retained control,
  - positive from A10 basin-ecology field,
  - holdout from existing Family-A retained holdout.
- [x] Run same-seed baseline validation:
  - lanes: control, positive, holdout,
  - seeds `2701`, `2702`, `2703`,
  - perturbation baseline only,
  - `600` steps,
  - `512x512`, `dx=0.1`,
  - existing `simulation-v22-cuda.py` runtime,
  - Appendix-C and `v_guard` gates unchanged.
- [x] Produce retained baseline summary:
  - `outputs/p26/p26g-family-a10-basin-ecology-retained-baseline-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_family_a10_retained_baseline_summary_v1.json`.
- [x] Evaluate retained-negative baseline gate:
  - positive must beat holdout on event/action/split for all three seeds,
  - control must remain zero or below declared leakage tolerance,
  - holdout must remain same-scope retained negative.
- [x] Reopen Step-30-style P20 robustness only if retained baseline passes.

Implementation record:
- Assembled field root:
  - `outputs/p26/p26g-family-a10-basin-ecology-retained-fields-512/`.
- Retained baseline summary:
  - `experiments/configs/p26g_family_a10_retained_baseline_summary_v1.json`.
- Runtime result:
  - all 9 CUDA runs passed,
  - control event/action/split remained `0.0/0.0/0.0` for seeds `2701`, `2702`, `2703`,
  - holdout event/action/split remained `0.0/0.0/0.0` for seeds `2701`, `2702`, `2703`,
  - positive seed `2701` baseline event/action/split: `0.085000/0.038333/0.038333`,
  - positive seed `2702` baseline event/action/split: `0.095000/0.035000/0.035000`,
  - positive seed `2703` baseline event/action/split: `0.085000/0.038333/0.038333`.
- Classification:
  - `retained_baseline_pass_ready_for_step30_b`.

Acceptance:
- A10 retained baseline passes the same-seed control/positive/holdout gate.
- Step 30B is allowed.
- No claim upgrade is allowed from Step 29-K alone.

Implementation boundary:
- Step 29-K is an artifact assembly and validation step.
- Step 29-K does not change A10 source geometry, retained holdout geometry, retained control geometry, detector thresholds, solver semantics, runtime mode, or Paper-25 gates.

---

## **Step 30-B - P26G A10 Minimal P20 Robustness Panel**

- [x] Run only after Step 29-K retained baseline passes.
- [x] Use amplitude-only perturbations:
  - `-2.5%`,
  - `+5%`.
- [x] Run lanes:
  - control,
  - A10 positive,
  - Family-A retained holdout.
- [x] Use seeds:
  - `2701`,
  - `2702`,
  - `2703`.
- [x] Expected run count:
  - 18 CUDA runs.
- [x] Produce A10 Step-30B summary:
  - `outputs/p26/p26g-step30-b-a10-basin-ecology-p20-robustness-v1/campaign_manifest.json`,
  - `experiments/configs/p26g_claim_upgrade_campaign_summary_a10_v1.json`.
- [x] Classify as one of:
  - `candidate_continuation_support_review_ready`,
  - `claim_upgrade_blocked_by_retained_control_leakage_after_positive_discrimination_pass`,
  - `claim_upgrade_blocked_by_geometry_loading_brittleness`,
  - `claim_upgrade_blocked_by_single_motif_dependence`.

Acceptance:
- P20 robustness does not reverse positive-vs-holdout discrimination.
- P20 robustness does not introduce material control leakage.
- If either condition fails, stop before Step 31.

Implementation record:
- Active family: `family_a10_basin_ecology`.
- Baseline validation input:
  - `experiments/configs/p26g_family_a10_retained_baseline_summary_v1.json`.
- Runner:
  - `experiments/scripts/p26f_run_step24_p20_perturb_return_panel.py`.
- Campaign manifest:
  - `outputs/p26/p26g-step30-b-a10-basin-ecology-p20-robustness-v1/campaign_manifest.json`.
- Summary:
  - `experiments/configs/p26g_claim_upgrade_campaign_summary_a10_v1.json`.
- All 18 CUDA runs completed successfully.
- Runtime boundary preserved:
  - amplitude-only `C0` perturbation,
  - topology unchanged,
  - detector and solver semantics unchanged,
  - `v_guard` and Appendix-C gates enabled.
- `-2.5%` result:
  - positive beats holdout on event/action/split for all seeds,
  - holdout remains zero for all seeds,
  - control leakage appears on seeds `2701`, `2702`, `2703`,
  - seed `2702` is thin and retained control action/split exceeds positive action/split.
- `+5%` result:
  - positive beats holdout on event/action/split for all seeds,
  - holdout remains zero for all seeds,
  - control leakage appears on seeds `2701` and `2703`,
  - seed `2702` control remains zero.
- Classification:
  - `claim_upgrade_blocked_by_retained_control_leakage_after_positive_discrimination_pass`.
- Primary blocker:
  - `retained_control_leakage_under_p20_perturbation`.
- Secondary observation:
  - `positive_margin_thin_minus025_seed2702`.

Interpretation:
- A10 materially improves over the earlier A4 Step-30 result.
- Positive-over-holdout discrimination is preserved across all Step-30 perturbation corners.
- The holdout no longer causes the Step-30 failure.
- The remaining blocker is retained-control leakage under amplitude perturbation.
- Step 31 remains blocked until retained-control leakage is resolved or the control-envelope policy is explicitly revised in a later step/paper.

Implementation boundary:
- Step 30B does not alter source geometry, detector thresholds, solver semantics, runtime mode, Appendix-C gates, or Paper-25 gates.
- Step 30B does not permit claim upgrade because retained-control leakage violates the P20 robustness gate.

---

## **Step 30-C - P26G Retained-Control Leakage Analysis**

- [x] Analyze why retained control leaks under A10 Step-30B perturbation:
  - compare baseline control zero state against `-2.5%` and `+5%` control leakage,
  - inspect whether leakage is generic cell-1 detector sensitivity, amplitude-window sensitivity, or policy-envelope mismatch,
  - compare control leakage magnitude against positive margins, especially `-2.5%` seed `2702`.
- [x] Determine whether the blocker is:
  - retained-control source design,
  - retained-control perturbation policy,
  - Appendix-C detector sensitivity to generic control activity,
  - or an honest fixed-substrate PDE limitation under the current envelope.
- [x] Produce analysis artifact:
  - `experiments/configs/p26g_step30c_retained_control_leakage_analysis_v1.json`.
- [x] Decide whether to proceed to:
  - retained-control redesign,
  - explicit control-envelope policy revision,
  - Family B/C motif generalization with the current blocker preserved,
  - or close 26G as blocked by retained-control leakage.

Acceptance:
- Step 30-C must not reinterpret A10 Step-30B as claim-ready.
- Step 30-C must not tune Appendix-C detector thresholds.
- Step 30-C must distinguish positive-lane success from retained-control failure.

Implementation boundary:
- Step 30-C is analysis-only unless it explicitly opens a later retained-control redesign step.
- Step 30-C does not change solver, detector, runtime, P26 schema, or Paper-25 authority.

Implementation record:
- Analysis artifact:
  - `experiments/configs/p26g_step30c_retained_control_leakage_analysis_v1.json`.
- Classification:
  - `retained_control_leakage_isolated_after_a10_positive_discrimination_pass`.
- Diagnosis:
  - A10 positive/holdout discrimination passed all Step-30B seed/perturbation corners,
  - holdout remained zero for all Step-30B seed/perturbation corners,
  - baseline retained control remained zero,
  - perturbed retained control leaked under both `-2.5%` and `+5%`,
  - the blocker is isolated to retained-control behavior under the P20 perturb-all-lanes envelope.
- Reason-count evidence:
  - baseline control: zero event/action/split windows on sampled witness steps,
  - `-2.5%` control: event-positive windows on all seeds and action/split leakage on seeds `2702` and `2703`,
  - `+5%` control: event-positive windows on seeds `2701` and `2703`, with action/split leakage on seed `2701`.
- Decision:
  - do not continue positive-geometry tuning as the next move,
  - Step 31 remains blocked,
  - open Step 30-D for retained-control repair or explicit envelope-policy decision.

---

## **Step 30-D - P26G Retained-Control Repair Or Envelope Decision**

- [x] Choose one retained-control path:
  - retained-control redesign,
  - explicit control-envelope policy revision,
  - close 26G as control-blocked under current envelope,
  - or activate Family B/C while preserving the retained-control blocker.
- [x] If redesign is chosen, author or select a retained control that remains route-B-inert under:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] If policy revision is chosen, document why perturbing the canonical cell-1 control is not the correct retained-control condition.
- [x] Produce decision artifact:
  - `experiments/configs/p26g_step30d_retained_control_decision_v1.json`.
- [x] Do not rerun Step 31 unless the retained-control blocker is resolved by an explicit accepted path.

Acceptance:
- Step 30-D must not silently relax the Step-30 control gate.
- Step 30-D must preserve A10 positive/holdout result as a real improvement.
- Step 30-D must distinguish control-policy repair from claim promotion.

Implementation boundary:
- Step 30-D may author/select a retained-control artifact or policy decision.
- Step 30-D must not change A10 positive geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates unless a new paper/step explicitly scopes that change.

Implementation record:
- Retained-control candidate:
  - `configs/landscapes/p26g-family-a10-routeb-inert-control-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-family-a10-routeb-inert-control-fields-512/control/init_field.npz`.
- Control-only screen:
  - `outputs/p26/p26g-step30d-routeb-inert-control-screen-v1/campaign_manifest.json`.
- Decision artifact:
  - `experiments/configs/p26g_step30d_retained_control_decision_v1.json`.
- Result:
  - the simple route-B-inert control candidate is rejected,
  - it is not equivalent to the original `cell-1` retained control because it removes the internal nucleus/envelope structure,
  - it also leaks at baseline, so it fails even as a diagnostic route-B-inert control.
- Classification:
  - `routeb_inert_simple_control_rejected_not_equivalent_and_leaks_baseline`.
- Decision:
  - do not check Step 31,
  - do not silently replace `cell-1` with `cell-0`/simple-carrier control,
  - open Step 30-E for a `cell-1`-equivalent retained-control repair.

---

## **Step 30-E - P26G Cell-1-Equivalent Retained-Control Repair**

- [x] Preserve the control role more strictly than Step 30-D:
  - retain cell-like carrier,
  - retain internal nucleus/envelope control condition or explicitly equivalent internal structure,
  - avoid introducing Route-B two-daughter affordance,
  - avoid silently falling back to `cell-0`.
- [x] Author one or more cell-1-equivalent retained-control candidates.
- [x] Run control-only screen first for canonical `cell-3` diagnostic:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Accept a candidate only if all control event/action/split fractions remain zero or below the declared strict tolerance.
- [x] If a candidate passes control-only screening, assemble the full A10 retained field root and rerun Step-30B-style all-lane panel.
- [x] Produce repair artifact:
  - `experiments/configs/p26g_step30e_cell3_control_screen_v1.json`.

Acceptance:
- Step 30-E must preserve control equivalence more carefully than the rejected simple-carrier control.
- Step 30-E must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-E must not check Step 31 unless the full all-lane robustness panel passes.

Implementation boundary:
- Step 30-E is a retained-control design step.
- Step 30-E may change the retained-control landscape only if the change is recorded as a control repair and not as a silent baseline substitution.

Partial implementation record:
- Canonical `cell-3` diagnostic source:
  - `configs/landscapes/cell-3.json`.
- Compiled `cell-3` control:
  - `outputs/p26/p26g-step30e-cell3-control-fields-512/control/init_field.npz`.
- Control-only screen:
  - `outputs/p26/p26g-step30e-cell3-control-screen-v1/campaign_manifest.json`.
- Cell-3 diagnostic record:
  - `experiments/configs/p26g_step30e_cell3_control_screen_v1.json`.
- Result:
  - `cell-3` is rejected as a retained-control candidate,
  - it leaks at baseline and under both `-2.5%` and `+5%`,
  - its organelles and valley channels are likely route-like affordances for the Appendix-C Route-B detector.
- Classification:
  - `cell3_rejected_legacy_control_channels_are_routeb_leaky`.
- Consequence:
  - legacy canonical cell controls are not sufficient by simple substitution,
  - the next control candidate should be a GRC-v3-like asymmetric `cell-1`-equivalent control: richer than gaussian/blob `cell-1`, but without `cell-3` channel/route affordances.
- Final Step 30-E status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-F - P26G GRCV3-Like Asymmetric Cell-1 Control**

- [x] Author a new retained-control candidate that is equivalent to `cell-1` in role but richer in geometry:
  - one cell-like carrier,
  - one nucleus-like internal region,
  - one envelope-like control boundary,
  - asymmetric continuous support geometry,
  - no two-daughter split affordance,
  - no valley/channel route affordance.
- [x] Use GRC-v3-like design principles:
  - role-bearing regions expressed through geometry,
  - asymmetric containment and boundary support,
  - local compatibility structure,
  - explicit non-claim notes.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Accept the candidate only if it remains zero or below strict tolerance on event/action/split across all seed/loading corners.
- [x] If accepted, assemble full A10 retained field root and rerun Step-30B-style all-lane panel.
- [x] Produce design and screen artifact:
  - `experiments/configs/p26g_step30f_grcv3_like_asymmetric_cell1_control_v1.json`.

Acceptance:
- Step 30-F must preserve the `cell-1` control role more faithfully than `cell-0`.
- Step 30-F must avoid the route/channel affordances that made `cell-3` leaky.
- Step 30-F must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.

Implementation boundary:
- Step 30-F is control-geometry engineering.
- Step 30-F does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

Implementation record:
- Source candidate:
  - `configs/landscapes/p26g-family-a10-grcv3-asymmetric-cell1-control-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-step30f-grcv3-asym-cell1-control-fields-512/control/init_field.npz`.
- Control-only screen:
  - `outputs/p26/p26g-step30f-grcv3-asym-cell1-control-screen-v1/campaign_manifest.json`.
- Design and screen record:
  - `experiments/configs/p26g_step30f_grcv3_like_asymmetric_cell1_control_v1.json`.
- Result:
  - `-2.5%` loading is clean for seeds `2701`, `2702`, and `2703`,
  - baseline leaks slightly,
  - `+5%` loading leaks strongly, peaking at event/action/split `0.098333/0.040000/0.040000` on seed `2702`.
- Unexpected split-like control leakage:
  - the candidate has no authored daughter basins,
  - no authored valley/channel routes,
  - no authored initial flux,
  - no intended two-daughter split affordance,
  - nevertheless `+5%` loading produces nonzero Appendix-C split-proxy fractions in all three seeds:
    - seed `2701`: split `0.010000`,
    - seed `2702`: split `0.040000`,
    - seed `2703`: split `0.015000`.
- Classification:
  - `grcv3_like_asymmetric_cell1_rejected_positive_mass_loading_leaks_routeb`.
- Interpretation:
  - the first richer `cell-1`-equivalent control preserves the intended role structure better than `cell-0` and avoids the explicit routes of `cell-3`,
  - but positive mass loading makes it Appendix-C Route-B legible,
  - the split values are detector-legible split proxies in a retained-control lane, not semantic split/collapse/commitment claims,
  - this is stronger than ordinary control leakage because it shows a single asymmetric carrier plus nucleus/envelope geometry can self-organize into two-support detector geometry under mass increase,
  - retained-control modernization must therefore use explicit geometry/mass co-tuning, not geometry enrichment alone.
- Final Step 30-F status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-G - P26G Cell-1-Equivalent Geometry/Mass Leakage Repair**

- [x] Start from the Step 30-F retained-control cell and repair the leakage without changing the positive or holdout lanes.
- [x] Preserve the `cell-1`-equivalent role structure:
  - one carrier,
  - one nucleus-like role region,
  - one envelope-like boundary,
  - no authored daughter basins,
  - no authored valley/channel route,
  - no initial flux.
- [x] Apply geometry/mass damping based on the 30-F failure:
  - reduce carrier coherence and effective mass,
  - reduce nucleus offset,
  - reduce carrier/envelope anisotropy,
  - reduce angular modulation,
  - soften nuclear-envelope and internal-containment contrast.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Track split-proxy leakage separately from event/action leakage.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce repair artifact:
  - `experiments/configs/p26g_step30g_cell1_equivalent_geometry_mass_repair_v1.json`.

Acceptance:
- Step 30-G must not weaken the retained-control equivalence requirement merely to eliminate leakage.
- Step 30-G must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-G must treat any nonzero split-proxy fraction in the control lane as a blocker unless explicitly below strict tolerance.

Implementation boundary:
- Step 30-G is a control-geometry/mass co-tuning step.
- Step 30-G does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

Implementation record:
- Source candidate:
  - `configs/landscapes/p26g-family-a10-grcv3-asymmetric-cell1-control-30g-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-step30g-cell1-geometry-mass-repair-fields-512/control/init_field.npz`.
- Control-only screen:
  - `outputs/p26/p26g-step30g-cell1-geometry-mass-repair-screen-v1/campaign_manifest.json`.
- Repair artifact:
  - `experiments/configs/p26g_step30g_cell1_equivalent_geometry_mass_repair_v1.json`.
- Result:
  - 30-G fails the strict retained-control gate,
  - `-2.5%` now leaks on seed `2702` with event/action/split `0.060000/0.046667/0.046667`,
  - baseline leaks on all three seeds, peaking at event/action/split `0.070000/0.046667/0.046667`,
  - `+5%` still leaks on all three seeds, peaking at event/action/split `0.088333/0.041667/0.041667`.
- Comparison to 30-F:
  - peak event decreased slightly from `0.098333` to `0.088333`,
  - peak split increased from `0.040000` to `0.046667`,
  - leakage widened from mostly positive-loading leakage to baseline and one negative-loading corner.
- Classification:
  - `geometry_mass_damping_rejected_widened_split_proxy_leakage`.
- Interpretation:
  - simple global damping is not a monotone control repair,
  - lower mass/contrast/asymmetry moved the cell into a detector-legible split-proxy regime across more of the envelope,
  - the next repair should isolate variables around 30-F rather than damping all knobs together.
- Final Step 30-G status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-H - P26G Shock-Absorbing Cell-1 Control**

- [x] Record the design hypothesis from Steps 30-F and 30-G:
  - a one-nucleus retained control may need perturbation-buffer geometry,
  - not just lower mass, lower contrast, or weaker asymmetry,
  - the control should redistribute pressure under loading rather than permit two-support Route-B geometry.
- [x] Start from Step 30-F rather than Step 30-G:
  - preserve the stronger single-carrier organization,
  - avoid global damping,
  - remove or avoid the internal containment pattern that may behave as a separatrix.
- [x] Preserve `cell-1`-equivalent role structure:
  - one carrier,
  - one nucleus-like role region,
  - one envelope-like boundary,
  - no authored daughter basins,
  - no authored valley/channel route,
  - no initial flux.
- [x] Add perturbation-resistance geometry:
  - continuous low-contrast outer buffer/sheath,
  - compliant nuclear envelope,
  - weak counter-pressure support opposite the nucleus offset,
  - diffusion band that smooths counter-pressure support rather than creating a daughter lobe.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Track event/action/split separately, with special attention to split-proxy fractions.
- [x] Accept the candidate only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] If accepted, assemble full A10 retained field root and rerun Step-30B-style all-lane panel.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30h_shock_absorbing_cell1_control_v1.json`.

Acceptance:
- Step 30-H must not weaken the retained-control equivalence requirement merely to suppress leakage.
- Step 30-H must not introduce explicit route/channel, two-daughter, or flux affordances.
- Step 30-H must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-H must treat any nonzero split-proxy fraction in the control lane as a blocker unless explicitly below strict tolerance.

Implementation boundary:
- Step 30-H is a retained-control perturbation-resistance design step.
- Step 30-H tests whether control stability requires geometry that absorbs/redistributes loading rather than simply reducing mass or asymmetry.
- Step 30-H does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

Implementation record:
- Source candidate:
  - `configs/landscapes/p26g-family-a10-grcv3-shock-absorbing-cell1-control-30h-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-step30h-shock-absorbing-cell1-fields-512/control/init_field.npz`.
- Primary control-only screen:
  - `outputs/p26/p26g-step30h-shock-absorbing-cell1-screen-v1/campaign_manifest.json`.
- Supplemental duplicate corner:
  - `outputs/p26/p26g-step30h-shock-absorbing-cell1-screen-plus050-seed2703-v1/campaign_manifest.json`.
- Hypothesis/design/screen artifact:
  - `experiments/configs/p26g_step30h_shock_absorbing_cell1_control_v1.json`.
- Result:
  - 30-H fails the strict retained-control gate,
  - `+5%` leakage is strongly reduced across all three seeds to event/action/split `0.003333/0.001667/0.001667`,
  - `-2.5%` leaks strongly across all three seeds, with split between `0.050000` and `0.066667`,
  - baseline seed `2702` leaks strongly with event/action/split `0.098333/0.066667/0.066667`.
- Comparison to prior controls:
  - 30-F failed mainly under positive loading,
  - 30-G widened leakage through global damping,
  - 30-H suppresses the positive-loading leak but introduces negative-loading and seed-specific baseline leakage.
- Classification:
  - `shock_absorber_suppressed_positive_loading_but_introduced_negative_loading_split_proxy`.
- Interpretation:
  - the perturbation-buffer hypothesis is partly supported,
  - a shock-absorbing sheath/counter-support can suppress positive mass-loading split proxies,
  - but the current design is polarity-biased and unstable under negative/relief loading,
  - a valid cell-1-equivalent retained control likely needs bidirectional buffering rather than a localized counter-pressure pad.
- Final Step 30-H status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-I - P26G Dual-Buffer Cell-1 Control**

- [x] Record the design hypothesis from Step 30-H:
  - the outer shock-absorbing sheath suppresses positive mass-loading leakage,
  - the localized counter-pressure support likely becomes a second support under relief,
  - negative pressure should be countered by internal tightening, not by opposite-side reinforcement.
- [x] Start from the useful part of Step 30-H:
  - keep the continuous outer pressure-absorbing sheath,
  - remove localized counter-pressure support,
  - remove counter-pressure diffusion pad,
  - avoid reverting to global damping.
- [x] Preserve `cell-1`-equivalent role structure:
  - one carrier,
  - one nucleus-like role region,
  - one envelope-like boundary,
  - no authored daughter basins,
  - no authored valley/channel route,
  - no initial flux.
- [x] Add dual-buffer geometry:
  - outer layer remains compliant for positive pressure,
  - inner layer becomes cohesive for negative relief,
  - continuous annular tightening collar around the nucleus,
  - no localized second support.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Track event/action/split separately, with special attention to whether `-2.5%` split-proxy leakage is reduced relative to 30-H without reopening `+5%` leakage.
- [x] Accept the candidate only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] If accepted, assemble full A10 retained field root and rerun Step-30B-style all-lane panel.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30i_dual_buffer_cell1_control_v1.json`.

Acceptance:
- Step 30-I must not weaken the retained-control equivalence requirement merely to suppress leakage.
- Step 30-I must not introduce explicit route/channel, two-daughter, or flux affordances.
- Step 30-I must not add localized opposite-side support that functions as a second daughter/control lobe.
- Step 30-I must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-I must treat any nonzero split-proxy fraction in the control lane as a blocker unless explicitly below strict tolerance.

Implementation boundary:
- Step 30-I is a retained-control bidirectional perturbation-resistance design step.
- Step 30-I tests whether a one-nucleus control can combine outer compliance under positive pressure with inner cohesion under negative relief.
- Step 30-I does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

Implementation record:
- Source candidate:
  - `configs/landscapes/p26g-family-a10-grcv3-dual-buffer-cell1-control-30i-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-step30i-dual-buffer-cell1-fields-512/control/init_field.npz`.
- Primary control-only screen:
  - `outputs/p26/p26g-step30i-dual-buffer-cell1-screen-v1/campaign_manifest.json`.
- Supplemental missing corner:
  - `outputs/p26/p26g-step30i-dual-buffer-cell1-screen-plus050-seed2703-v1/campaign_manifest.json`.
- Hypothesis/design/screen artifact:
  - `experiments/configs/p26g_step30i_dual_buffer_cell1_control_v1.json`.
- Result:
  - 30-I fails the strict retained-control gate,
  - `-2.5%` split leakage improves relative to 30-H, with max split `0.035000` instead of `0.066667`,
  - baseline peak split improves relative to 30-H, with max split `0.028333` instead of `0.066667`,
  - `+5%` regresses relative to 30-H, with max split `0.016667` instead of `0.001667`,
  - all perturbation regimes still have nonzero event/action/split.
- Classification:
  - `dual_buffer_balanced_polarity_but_retained_control_still_leaks`.
- Interpretation:
  - internal tightening is a better negative-pressure response than opposite-side reinforcement,
  - the dual-buffer architecture reduces the polarity-biased extremes of 30-H,
  - but the current collar/sheath balance is still detector-legible,
  - the next repair should tune this architecture rather than return to global damping or localized counter-support.
- Final Step 30-I status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-J - P26G Prediction-Driven Dual-Buffer Tuning**

- [x] Record the prediction from Steps 29-J and 30-I:
  - 30-I has the right architecture but wrong collar/sheath balance,
  - keep the dual-buffer architecture,
  - rebalance toward 30-H's positive-loading suppression without losing 30-I's negative-relief improvement.
- [x] Tune 30-I without adding new primitives:
  - reduce outer sheath detector salience,
  - smooth membrane modulation,
  - keep inner tightening collar but widen/smooth it,
  - reduce nucleus offset,
  - avoid localized counter-support and global damping.
- [x] Apply the explicit predicted knob changes:
  - nucleus center `[0.493, 0.519] -> [0.496, 0.514]`,
  - membrane anisotropy `1.10 -> 1.07`,
  - membrane angular modulation `0.035 -> 0.020`,
  - outer sheath coherence `0.70/0.30 -> 0.675/0.32`,
  - outer sheath anisotropy `1.04 -> 1.02`,
  - outer sheath angular modulation `0.018 -> 0.000`,
  - nuclear envelope exterior coherence `0.755 -> 0.765`,
  - nuclear envelope angular modulation `0.012 -> 0.006`,
  - collar radii `0.158/0.224 -> 0.150/0.235`,
  - collar coherence `0.775/0.720 -> 0.765/0.725`,
  - collar anisotropy `1.03 -> 1.01`,
  - collar angular modulation `0.008 -> 0.000`.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate predictions:
  - `+5%` should move back toward 30-H,
  - `-2.5%` should remain better than 30-H,
  - baseline should improve if seed-sensitive separatrix came from nucleus offset/membrane modulation.
- [x] Accept the candidate only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] If accepted, assemble full A10 retained field root and rerun Step-30B-style all-lane panel.
- [x] Produce prediction, design, and screen artifact:
  - `experiments/configs/p26g_step30j_prediction_driven_dual_buffer_tuning_v1.json`.

Acceptance:
- Step 30-J must not add new primitives or change the retained-control equivalence role.
- Step 30-J must not introduce explicit route/channel, two-daughter, flux, or localized counter-support affordances.
- Step 30-J must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-J must record whether the prediction succeeded even if the strict retained-control gate fails.

Implementation boundary:
- Step 30-J is a prediction-driven tuning step, not a new design family.
- Step 30-J tests whether P26G retained-control engineering has become predictive rather than random search.
- Step 30-J does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

Implementation record:
- Source candidate:
  - `configs/landscapes/p26g-family-a10-grcv3-dual-buffer-cell1-control-30j-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-step30j-dual-buffer-tuning-fields-512/control/init_field.npz`.
- Primary control-only screen:
  - `outputs/p26/p26g-step30j-dual-buffer-tuning-screen-v1/campaign_manifest.json`.
- Supplemental missing corner:
  - `outputs/p26/p26g-step30j-dual-buffer-tuning-screen-plus050-seed2703-v1/campaign_manifest.json`.
- Prediction/design/screen artifact:
  - `experiments/configs/p26g_step30j_prediction_driven_dual_buffer_tuning_v1.json`.
- Result:
  - 30-J fails the strict retained-control gate,
  - `+5%` improves relative to 30-I, with max split `0.008333` instead of `0.016667`,
  - baseline improves relative to 30-I, with max split `0.016667` instead of `0.028333`,
  - `-2.5%` regresses at seed `2701`, with event/action/split `0.095000/0.051667/0.051667`,
  - `-2.5%` seeds `2702` and `2703` are clean.
- Prediction review:
  - `+5%` prediction mostly confirmed,
  - baseline prediction mostly confirmed but not gate-passing,
  - `-2.5%` prediction partially failed because seed `2701` became brittle.
- Classification:
  - `prediction_partly_confirmed_but_seed2701_negative_loading_brittleness_blocks_control`.
- Interpretation:
  - 30-J shows prediction-level progress rather than random search,
  - smoothing the outer sheath and membrane improved the expected regimes,
  - the remaining blocker is a single seed/corner relief brittleness,
  - the next tuning should preserve 30-J's sheath/membrane changes while specifically correcting the `-2.5%`, seed `2701` failure.
- Final Step 30-J status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-K - P26G Targeted Inner-Collar Tuning**

- [x] Record the prediction from Step 30-J:
  - 30-J improved `+5%` and baseline as predicted,
  - the remaining blocker is localized to `-2.5%`, seed `2701`,
  - do not disturb the sheath, membrane, or nucleus placement that improved the other regimes.
- [x] Start from Step 30-J and change only the inner tightening collar:
  - collar coherence `0.765/0.725 -> 0.775/0.730`,
  - collar outer radius `0.235 -> 0.245`,
  - collar anisotropy remains `1.01`,
  - collar angular modulation remains `0.000`.
- [x] Preserve `cell-1`-equivalent role structure:
  - one carrier,
  - one nucleus-like role region,
  - one envelope-like boundary,
  - no authored daughter basins,
  - no authored valley/channel route,
  - no initial flux.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate predictions:
  - `-2.5%`, seed `2701` should drop relative to 30-J,
  - `+5%` should remain near 30-J/30-H low leakage,
  - baseline should not regress substantially from 30-J.
- [x] Accept the candidate only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] If accepted, assemble full A10 retained field root and rerun Step-30B-style all-lane panel.
- [x] Produce prediction, design, and screen artifact:
  - `experiments/configs/p26g_step30k_targeted_inner_collar_tuning_v1.json`.

Acceptance:
- Step 30-K must not add new primitives or change the retained-control equivalence role.
- Step 30-K must not change any 30-J knob except the inner tightening collar.
- Step 30-K must not introduce explicit route/channel, two-daughter, flux, or localized counter-support affordances.
- Step 30-K must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.

Implementation boundary:
- Step 30-K is a targeted prediction test, not a new design family.
- Step 30-K tests whether the remaining seed-corner brittleness can be corrected without disturbing the regimes that 30-J improved.
- Step 30-K does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

Implementation record:
- Source candidate:
  - `configs/landscapes/p26g-family-a10-grcv3-dual-buffer-cell1-control-30k-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-step30k-inner-collar-tuning-fields-512/control/init_field.npz`.
- Primary control-only screen:
  - `outputs/p26/p26g-step30k-inner-collar-tuning-screen-v1/campaign_manifest.json`.
- Supplemental missing corner:
  - `outputs/p26/p26g-step30k-inner-collar-tuning-screen-plus050-seed2703-v1/campaign_manifest.json`.
- Prediction/design/screen artifact:
  - `experiments/configs/p26g_step30k_targeted_inner_collar_tuning_v1.json`.
- Result:
  - 30-K fails the strict retained-control gate,
  - baseline is fully clean across all three seeds,
  - `-2.5%`, seed `2701` remains leaky with event/action/split `0.095000/0.048333/0.048333`,
  - `-2.5%`, seeds `2702` and `2703` remain clean,
  - `+5%`, seeds `2701` and `2702` are clean,
  - `+5%`, seed `2703` reopens with event/action/split `0.085000/0.035000/0.035000`.
- Prediction review:
  - baseline prediction confirmed,
  - `-2.5%`, seed `2701` repair prediction failed,
  - `+5%` preservation prediction partially failed because seed `2703` reopened.
- Classification:
  - `targeted_collar_tuning_rejected_edge_leakage_shifted_not_resolved`.
- Interpretation:
  - inner-collar-only tuning is not sufficient,
  - the baseline can now be made clean,
  - edge leakage trades between `-2.5%` seed `2701` and `+5%` seed `2703`,
  - any further repair should use a narrow coupled two-knob compromise rather than a single collar knob.
- Final Step 30-K status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-L - P26G Distributed Compliance Cell-1 Control**

- [x] Record the structural decision from Steps 30-J and 30-K:
  - fine-tuning shifted leakage between edge corners instead of eliminating it,
  - 30-J improved `+5%` and baseline but failed `-2.5%`, seed `2701`,
  - 30-K cleaned baseline but retained `-2.5%`, seed `2701` and reopened `+5%`, seed `2703`,
  - this suggests a missing structural compliance mechanism rather than a single-parameter tuning issue.
- [x] Replace dual-mechanism control with distributed compliance:
  - remove distinct strong collar behavior,
  - remove localized counter-support,
  - remove angular modulation bumps,
  - approximate continuous stiffness/compliance with multiple weak low-contrast annular bands.
- [x] Preserve `cell-1`-equivalent role structure:
  - one carrier,
  - one nucleus-like role region,
  - one envelope-like boundary,
  - no authored daughter basins,
  - no authored valley/channel route,
  - no initial flux.
- [x] Use low-contrast graded bands:
  - low-contrast nuclear envelope,
  - inner compliance band,
  - middle compliance band,
  - outer compliance band,
  - pre-membrane compliance sheath,
  - smooth outer membrane.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate structural prediction:
  - edge-corner leakage should reduce if distributed compliance avoids sharp separatrix/support formation,
  - baseline should remain clean or near-clean if role structure remains stable,
  - failure would indicate that even distributed Euclidean compliance is insufficient for this control role under the fixed detector.
- [x] Accept the candidate only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] If accepted, assemble full A10 retained field root and rerun Step-30B-style all-lane panel.
- [x] Produce structural decision, design, and screen artifact:
  - `experiments/configs/p26g_step30l_distributed_compliance_cell1_control_v1.json`.

Acceptance:
- Step 30-L must preserve `cell-1` equivalence while replacing the dual sheath/collar mechanism.
- Step 30-L must not introduce explicit route/channel, two-daughter, flux, or localized counter-support affordances.
- Step 30-L must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-L must record whether the structural pivot reduced edge-corner leakage even if the strict retained-control gate fails.

Implementation boundary:
- Step 30-L is a structural retained-control design step.
- Step 30-L tests distributed compliance, not fine-grained tuning of 30-J/30-K.
- Step 30-L does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

Implementation record:
- Source candidate:
  - `configs/landscapes/p26g-family-a10-distributed-compliance-cell1-control-30l-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-step30l-distributed-compliance-fields-512/control/init_field.npz`.
- Primary control-only screen:
  - `outputs/p26/p26g-step30l-distributed-compliance-screen-v1/campaign_manifest.json`.
- Supplemental missing corner:
  - `outputs/p26/p26g-step30l-distributed-compliance-screen-plus050-seed2703-v1/campaign_manifest.json`.
- Structural decision/design/screen artifact:
  - `experiments/configs/p26g_step30l_distributed_compliance_cell1_control_v1.json`.
- Result:
  - 30-L fails the strict retained-control gate,
  - max split is reduced to `0.033333`, lower than 30-K's `0.048333`,
  - `+5%` is clean for seeds `2701` and `2702`, and low for seed `2703` at event/action/split `0.010000/0.005000/0.005000`,
  - `-2.5%` leaks across all seeds, with max event/action/split `0.053333/0.033333/0.033333`,
  - baseline leaks broadly at low level across all seeds, with split around `0.010000-0.011667`.
- Classification:
  - `distributed_compliance_rejected_peak_reduced_but_leakage_broadened`.
- Interpretation:
  - the structural pivot helped reduce peak edge brittleness,
  - but distributed compliance is too permissive and broadens low-level baseline/relief leakage,
  - the missing structure is likely distributed compliance plus stronger central identity or stricter outer containment,
  - retained-control design remains a structural PDE-geometry problem, not just parameter tuning.
- Final Step 30-L status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-M - P26G Distributed Compliance With Central Identity Lock**

- [x] Record the hypothesis from Step 30-L:
  - distributed compliance reduced peak edge brittleness,
  - distributed compliance also broadened low-level baseline and relief leakage,
  - the missing structure may be distributed compliance plus stronger central identity or stricter outer containment.
- [x] Start from Step 30-L and keep:
  - distributed low-contrast bands,
  - zero angular modulation,
  - no localized counter-support,
  - no daughter/channel/flux primitives.
- [x] Add central identity lock:
  - nucleus coherence `0.835 -> 0.855`,
  - nuclear envelope `0.835/0.790 -> 0.855/0.805`,
  - inner compliance band `0.790/0.765 -> 0.805/0.775`.
- [x] Reduce outer permissiveness:
  - carrier coherence `0.758 -> 0.745`,
  - pre-membrane sheath `0.720/0.690 -> 0.705/0.675`,
  - outer membrane exterior `0.20 -> 0.16`.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate structural prediction:
  - baseline leakage should drop if central identity suppresses broad permissiveness,
  - `-2.5%` leakage should drop if relief contracts toward the nucleus,
  - `+5%` should remain mostly controlled if distributed compliance remains effective,
  - watch for reintroduced sharp seed-corner brittleness.
- [x] Accept the candidate only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] If accepted, assemble full A10 retained field root and rerun Step-30B-style all-lane panel.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30m_distributed_compliance_central_identity_lock_v1.json`.

Acceptance:
- Step 30-M must preserve `cell-1` equivalence and the distributed-compliance architecture.
- Step 30-M must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-M must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-M must record whether central identity lock reduces broad leakage or reintroduces edge-corner brittleness.

Implementation boundary:
- Step 30-M is a structural refinement of distributed compliance, not a return to dual collar/sheath tuning.
- Step 30-M does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

Implementation record:
- Source candidate:
  - `configs/landscapes/p26g-family-a10-distributed-compliance-cell1-control-30m-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-step30m-central-identity-lock-fields-512/control/init_field.npz`.
- Primary control-only screen:
  - `outputs/p26/p26g-step30m-central-identity-lock-screen-v1/campaign_manifest.json`.
- Supplemental missing corner:
  - `outputs/p26/p26g-step30m-central-identity-lock-screen-plus050-seed2703-v1/campaign_manifest.json`.
- Hypothesis/design/screen artifact:
  - `experiments/configs/p26g_step30m_distributed_compliance_central_identity_lock_v1.json`.
- Result:
  - 30-M fails the strict retained-control gate,
  - max split improves from 30-L's `0.033333` to `0.021667`,
  - `-2.5%` split leakage improves from 30-L max `0.033333` to 30-M max `0.013333`,
  - baseline remains nonzero and slightly worsens at peak from 30-L `0.011667` to 30-M `0.015000`,
  - `+5%` worsens from 30-L max split `0.005000` to 30-M `0.021667`.
- Classification:
  - `central_identity_lock_rejected_peak_reduced_but_positive_loading_reopened`.
- Interpretation:
  - central identity is useful and reduces relief leakage,
  - but the stronger central lock and reduced outer permissiveness reopen positive-loading leakage,
  - the next compromise should preserve some central identity gain while restoring enough outer compliance to keep `+5%` controlled.
- Final Step 30-M status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-N - P26G Distributed Compliance / Central Identity Compromise**

- [x] Record the hypothesis from Step 30-M:
  - distributed compliance reduces edge brittleness,
  - central identity lock reduces relief leakage,
  - reduced outer permissiveness reopens positive-loading leakage,
  - the next candidate should preserve some central identity while restoring outer compliance.
- [x] Start from Step 30-M and keep:
  - distributed low-contrast bands,
  - zero angular modulation,
  - no localized counter-support,
  - no daughter/channel/flux primitives.
- [x] Use intermediate central identity:
  - nucleus coherence `0.855 -> 0.848`,
  - nuclear envelope `0.855/0.805 -> 0.848/0.800`,
  - inner compliance band `0.805/0.775 -> 0.800/0.772`.
- [x] Restore outer compliance relative to 30-M:
  - carrier coherence `0.745 -> 0.752`,
  - pre-membrane sheath `0.705/0.675 -> 0.715/0.685`,
  - outer membrane exterior `0.16 -> 0.19`.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate structural prediction:
  - `+5%` leakage should improve relative to 30-M,
  - `-2.5%` should remain better than 30-L,
  - baseline should not broaden beyond 30-M.
- [x] Accept the candidate only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] If accepted, assemble full A10 retained field root and rerun Step-30B-style all-lane panel.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30n_distributed_compliance_identity_compromise_v1.json`.

Acceptance:
- Step 30-N must preserve `cell-1` equivalence and the distributed-compliance architecture.
- Step 30-N must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-N must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-N must record whether the compromise reduces positive loading without losing relief improvements.

Implementation boundary:
- Step 30-N is a structural balance test between distributed compliance, central identity, and outer compliance.
- Step 30-N does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

Implementation record:
- Source candidate:
  - `configs/landscapes/p26g-family-a10-distributed-compliance-cell1-control-30n-v1.json`.
- Compiled control field:
  - `outputs/p26/p26g-step30n-identity-compliance-compromise-fields-512/control/init_field.npz`.
- Primary control-only screen:
  - `outputs/p26/p26g-step30n-identity-compliance-compromise-screen-v1/campaign_manifest.json`.
- Supplemental missing corner:
  - `outputs/p26/p26g-step30n-identity-compliance-compromise-screen-plus050-seed2703-v1/campaign_manifest.json`.
- Hypothesis/design/screen artifact:
  - `experiments/configs/p26g_step30n_distributed_compliance_identity_compromise_v1.json`.
- Result:
  - 30-N fails the strict retained-control gate,
  - `+5%` is fully clean across all three seeds,
  - baseline improves relative to 30-M with max split `0.010000`,
  - `-2.5%` regresses relative to 30-M and returns to approximately 30-L levels with max split `0.033333`.
- Classification:
  - `identity_compliance_compromise_rejected_positive_loading_fixed_relief_regressed`.
- Interpretation:
  - restoring outer compliance fixed pressure loading,
  - weakening central identity lost relief control,
  - the structural model is confirmed: outer compliance controls pressure, central identity controls relief,
  - a future candidate would need 30-N's outer compliance with 30-M's central identity, decoupled from 30-M's reduced outer permissiveness.
- Final Step 30-N status:
  - closed as diagnostic/rejection,
  - no candidate accepted,
  - no all-lane rerun permitted,
  - Step 31 remains blocked.

---

## **Step 30-O - P26G Decoupled Central Identity / Outer Compliance Test**

- [x] Record the model from Step 30-N:
  - outer compliance controls `+5%` pressure loading,
  - central identity controls `-2.5%` relief leakage,
  - distributed compliance controls peak brittleness,
  - central identity and outer compliance need to be decoupled rather than moved together.
- [x] Start from Step 30-N and keep:
  - 30-N outer compliance,
  - distributed low-contrast bands,
  - zero angular modulation,
  - no localized counter-support,
  - no daughter/channel/flux primitives.
- [x] Restore 30-M central identity inside 30-N outer compliance:
  - nucleus coherence `0.848 -> 0.855`,
  - nuclear envelope `0.848/0.800 -> 0.855/0.805`,
  - inner compliance band `0.800/0.772 -> 0.805/0.775`.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate decoupling prediction:
  - `+5%` should remain near 30-N because outer compliance is preserved,
  - `-2.5%` should improve toward 30-M because central identity is restored,
  - baseline should remain bounded if the two structures decouple cleanly.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30o_decoupled_identity_outer_compliance_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-distributed-compliance-cell1-control-30o-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30o-decoupled-identity-compliance-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30o-decoupled-identity-compliance-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30o_decoupled_identity_outer_compliance_v1.json`.
- Result:
  - `+5%` remained bounded but not strictly clean:
    - max split `0.008333`.
  - baseline remained nonzero:
    - max split `0.013333`.
  - `-2.5%` worsened:
    - max split `0.038333`,
    - worse than 30-N (`0.033333`),
    - much worse than 30-M (`0.013333`).
- Final Step 30-O status:
  - rejected,
  - decoupling prediction failed,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-O must preserve `cell-1` equivalence and the distributed-compliance architecture.
- Step 30-O must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-O must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-O must record whether decoupling succeeds or whether pressure/relief controls remain coupled by the PDE field.

Implementation boundary:
- Step 30-O is a decoupling test of the structural model learned in 30-L through 30-N.
- Step 30-O does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-P - P26G Distributed Identity Gradient Control Test**

- [x] Record the nonlinear hypothesis learned from Steps 30-L through 30-O:
  - a stiff nucleus inside a compliant carrier can become a relief-sensitive separatrix generator,
  - central identity and outer compliance are not independent scalar knobs,
  - identity must be distributed through a smooth gradient rather than concentrated into a hard center.
- [x] Build a new control candidate that:
  - lowers peak nucleus stiffness relative to 30-M/30-O,
  - widens the identity-bearing core,
  - smooths coherence drops across envelope, inner band, middle band, and outer band,
  - reduces anisotropy and recenters the nucleus,
  - preserves outer pressure compliance,
  - adds no daughter/channel/flux primitives.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the nonlinear-pattern prediction:
  - `-2.5%` should improve relative to 30-O if hard-center relief separatrix generation was the blocker,
  - `+5%` should remain bounded if outer pressure compliance is preserved,
  - baseline should not broaden if the distributed identity gradient avoids a new two-support mode.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30p_distributed_identity_gradient_control_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-distributed-identity-gradient-cell1-control-30p-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30p-distributed-identity-gradient-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30p-distributed-identity-gradient-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30p_distributed_identity_gradient_control_v1.json`.
- Result:
  - relief peak improved relative to 30-O:
    - `-2.5%` max split `0.026667` vs 30-O `0.038333`.
  - pressure loading remained bounded:
    - `+5%` max split `0.005000`.
  - baseline regressed sharply:
    - baseline max split `0.048333`,
    - seeds `2702` and `2703` became detector-legible at rest.
- Final Step 30-P status:
  - rejected,
  - hard-center/separatrix hypothesis partially supported,
  - distributed identity alone is too permissive at baseline,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-P must preserve `cell-1` equivalence and the distributed-compliance architecture.
- Step 30-P must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-P must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-P must record whether the nonlinear hard-center/separatrix hypothesis is supported, weakened, or contradicted.

Implementation boundary:
- Step 30-P is a learning run, not just a pass/fail search.
- Step 30-P does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-Q - P26G Distributed Identity With Inert Baseline Anchor**

- [x] Record the Step 30-P nonlinear lesson:
  - smoothing identity improves relief and pressure behavior,
  - smoothing identity alone destroys baseline inertness,
  - the next candidate needs baseline anchoring that is not a hard separatrix-producing nucleus.
- [x] Build a new control candidate from 30-P that:
  - preserves the distributed identity gradient,
  - adds a weak symmetric inert anchor at the center,
  - uses no offset and no anisotropic support in the anchor,
  - avoids a localized counter-support or daughter-like pad,
  - preserves outer pressure compliance,
  - adds no daughter/channel/flux primitives.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the inert-anchor prediction:
  - baseline should improve relative to 30-P if weak symmetric anchoring restores resting inertness,
  - `-2.5%` should remain closer to 30-P than 30-O if the anchor avoids a hard-center relief separatrix,
  - `+5%` should remain bounded if outer pressure compliance is preserved.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30q_distributed_identity_inert_anchor_control_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-distributed-identity-inert-anchor-cell1-control-30q-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30q-distributed-identity-inert-anchor-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30q-distributed-identity-inert-anchor-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30q_distributed_identity_inert_anchor_control_v1.json`.
- Result:
  - relief improved relative to 30-P:
    - `-2.5%` max split `0.018333` vs 30-P `0.026667`.
  - baseline improved but remained leaky:
    - baseline max split `0.038333` vs 30-P `0.048333`,
    - seed `2703` remained strongly detector-legible at rest.
  - pressure loading regressed:
    - `+5%` max split `0.018333` vs 30-P `0.005000`.
- Final Step 30-Q status:
  - rejected,
  - inert-anchor hypothesis partially supported,
  - compact anchor also acts as a pressure-loading focus,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-Q must preserve `cell-1` equivalence and the distributed-compliance architecture.
- Step 30-Q must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-Q must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-Q must record whether orthogonal baseline anchoring is possible without reintroducing hard-center relief leakage.

Implementation boundary:
- Step 30-Q is a learning run about separating baseline inertness from relief separatrix control.
- Step 30-Q does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-R - P26G Cell-Like Nuclear Membrane Control**

- [x] Record the Step 30-Q lesson and design motivation:
  - compact anchor improves baseline/relief peaks but becomes a pressure-loading focus,
  - artificial plateau may work but is less biologically/coherence motivated,
  - a nucleus with its own soft membrane boundary is a more natural cell-like structure.
- [x] Build a new control candidate from 30-P/30-Q that:
  - uses a soft nuclear interior rather than a hard peak,
  - adds a mild nuclear membrane boundary,
  - adds an outer nuclear compliance band to absorb pressure,
  - keeps the nucleus centered or nearly centered,
  - keeps anisotropy very low,
  - preserves outer cell pressure compliance,
  - adds no daughter/channel/flux primitives.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the nuclear-membrane prediction:
  - baseline should improve relative to 30-P/30-Q if the nucleus membrane restores identity without a compact pressure focus,
  - `-2.5%` should remain better than 30-O if the soft membrane avoids hard-center relief separatrix generation,
  - `+5%` should improve relative to 30-Q if the compact pressure focus is removed.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30r_cell_like_nuclear_membrane_control_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-nuclear-membrane-cell1-control-30r-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30r-nuclear-membrane-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30r-nuclear-membrane-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30r_cell_like_nuclear_membrane_control_v1.json`.
- Result:
  - baseline improved strongly:
    - max split `0.011667`,
    - compared with 30-P `0.048333` and 30-Q `0.038333`.
  - relief remained bounded but nonzero:
    - `-2.5%` max split `0.025000`.
  - pressure loading reopened strongly:
    - `+5%` max split `0.043333`,
    - seed `2702` event/action/split `0.093333/0.043333/0.043333`.
- Final Step 30-R status:
  - rejected,
  - nuclear membrane hypothesis partially supported,
  - naturalistic nucleus boundary is effective for baseline identity,
  - the membrane/ring boundary becomes pressure-legible under `+5%`,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-R must preserve `cell-1` equivalence and the distributed-compliance architecture.
- Step 30-R must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-R must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-R must record whether cell-like nuclear membrane geometry separates baseline identity, relief stability, and pressure response better than the compact-anchor or distributed-gradient controls.

Implementation boundary:
- Step 30-R is a learning run about whether a naturalistic nucleus boundary is a better retained-control primitive than artificial plateau or compact anchor.
- Step 30-R does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-S - P26G Pressure-Buffered Nuclear Membrane Control**

- [x] Record the Step 30-R lesson:
  - the cell-like nuclear membrane is the best baseline-identity primitive so far,
  - the membrane/ring boundary becomes pressure-legible under `+5%`,
  - the next candidate should preserve the nuclear membrane and modify pressure buffering outside it.
- [x] Build a new control candidate from 30-R that:
  - preserves the soft nuclear interior,
  - softens nuclear membrane contrast,
  - broadens the perinuclear pressure buffer,
  - adds a wider cytoplasmic pressure-damping shell outside the nuclear membrane,
  - preserves outer cell pressure compliance,
  - keeps the nucleus centered or nearly centered,
  - keeps anisotropy very low,
  - adds no daughter/channel/flux primitives.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the pressure-buffered membrane prediction:
  - baseline should remain near 30-R levels if the nuclear membrane still preserves identity,
  - `+5%` should improve relative to 30-R if the exterior buffer absorbs pressure before the membrane becomes ring-legible,
  - `-2.5%` should remain bounded if the membrane is not made too diffuse.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30s_pressure_buffered_nuclear_membrane_control_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-pressure-buffered-nuclear-membrane-cell1-control-30s-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30s-pressure-buffered-nuclear-membrane-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30s-pressure-buffered-nuclear-membrane-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30s_pressure_buffered_nuclear_membrane_control_v1.json`.
- Result:
  - pressure loading was fixed relative to 30-R:
    - `+5%` max split `0.003333` vs 30-R `0.043333`.
  - baseline identity was preserved:
    - baseline max split `0.011667`, matching 30-R and much better than 30-P/30-Q.
  - relief improved:
    - `-2.5%` max split `0.015000` vs 30-R `0.025000`.
  - overall peak improved:
    - max split `0.015000` vs 30-R `0.043333` and 30-Q `0.038333`.
- Final Step 30-S status:
  - rejected under strict zero-control gate,
  - pressure-buffered membrane hypothesis mostly supported,
  - best balanced late-loop retained-control candidate so far,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-S must preserve `cell-1` equivalence and the distributed-compliance architecture.
- Step 30-S must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-S must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-S must record whether external pressure buffering can preserve nuclear-membrane baseline identity while reducing positive-loading ring legibility.

Implementation boundary:
- Step 30-S is a learning run about separating nuclear identity from pressure absorption.
- Step 30-S does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-T - P26G Residual-Tuned Nuclear Membrane Control**

- [x] Record the Step 30-S lesson:
  - pressure-buffered nuclear membrane geometry mostly works,
  - `+5%` pressure loading is nearly clean,
  - residual leakage remains in baseline and `-2.5%`,
  - the next candidate should be a narrow tune, not a redesign.
- [x] Build a new control candidate from 30-S that:
  - preserves all 30-S radii,
  - preserves the nuclear membrane and pressure-buffer layout,
  - slightly strengthens soft nuclear interior coherence,
  - slightly strengthens membrane exterior, perinuclear buffer, and cytoplasmic damping coherence,
  - keeps outer pressure compliance effectively unchanged,
  - keeps the nucleus centered or nearly centered,
  - keeps anisotropy unchanged,
  - adds no daughter/channel/flux primitives.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the residual-tune prediction:
  - baseline should improve relative to 30-S if residual drift is caused by slightly weak resting identity,
  - `-2.5%` should improve relative to 30-S if relief leakage is caused by slightly weak inner/cytoplasmic cohesion,
  - `+5%` should remain near 30-S if pressure buffering is preserved.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30t_residual_tuned_nuclear_membrane_control_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-residual-tuned-nuclear-membrane-cell1-control-30t-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30t-residual-tuned-nuclear-membrane-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30t-residual-tuned-nuclear-membrane-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30t_residual_tuned_nuclear_membrane_control_v1.json`.
- Result:
  - relief improved:
    - `-2.5%` max split `0.010000` vs 30-S `0.015000`.
  - pressure loading improved:
    - `+5%` max split `0.001667` vs 30-S `0.003333`.
  - baseline peak did not improve:
    - baseline max split `0.011667`, same as 30-S,
    - seed `2701` remained the blocking baseline corner.
  - overall peak improved:
    - max split `0.011667` vs 30-S `0.015000`.
- Final Step 30-T status:
  - rejected under strict zero-control gate,
  - residual-tune hypothesis partially supported,
  - best balanced late-loop retained-control candidate so far,
  - remaining blocker appears to be a narrow baseline-mode issue,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-T must preserve `cell-1` equivalence and the pressure-buffered nuclear-membrane architecture.
- Step 30-T must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-T must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-T must record whether residual low-level baseline/relief leakage can be reduced without reopening positive pressure loading.

Implementation boundary:
- Step 30-T is a narrow residual tuning run based on 30-S, not a new structural family.
- Step 30-T does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-U - P26G Full-Area Nested Cell Symmetry Cleanup**

- [x] Record the Step 30-T lesson and deferred smaller-nucleus note:
  - 30-T is the best balanced late-loop candidate,
  - remaining blocker is a baseline seed-2701 resting mode,
  - smaller nucleus area remains a valid later test,
  - but first test whether a full-area nested cell can be stabilized by removing low-order asymmetry.
- [x] Build a new control candidate from 30-T that:
  - preserves full nucleus area,
  - preserves all 30-T radii,
  - preserves all 30-T coherence levels,
  - centers the nucleus exactly at `[0.500, 0.500]`,
  - reduces low-order elliptic bias across membrane and buffer stack,
  - neutralizes orientations to avoid oriented resting modes,
  - adds no daughter/channel/flux primitives.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the symmetry-cleanup prediction:
  - baseline seed `2701` should improve if the blocker is low-order resting asymmetry,
  - relief and pressure gains should remain near 30-T if the nested-cell architecture is preserved,
  - failure would make the smaller-nucleus-area test more justified.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30u_full_area_nested_cell_symmetry_cleanup_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-full-area-nested-cell-symmetry-cleanup-30u-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30u-full-area-nested-cell-symmetry-cleanup-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30u-full-area-nested-cell-symmetry-cleanup-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30u_full_area_nested_cell_symmetry_cleanup_v1.json`.
- Result:
  - baseline worsened:
    - max split `0.030000` vs 30-T `0.011667`,
    - all three baseline seeds became detector-legible.
  - relief did not improve overall:
    - `-2.5%` max split `0.011667` vs 30-T `0.010000`.
  - pressure loading worsened:
    - `+5%` max split `0.006667` vs 30-T `0.001667`.
  - overall peak worsened:
    - max split `0.030000` vs 30-T `0.011667`.
- Final Step 30-U status:
  - rejected under strict zero-control gate,
  - symmetry-cleanup hypothesis contradicted,
  - slight offset/elliptic bias in 30-T was probably stabilizing,
  - smaller nucleus-area test is now more justified but still separate from 30-U,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-U must preserve `cell-1` equivalence and the pressure-buffered nuclear-membrane architecture.
- Step 30-U must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-U must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-U must record whether full-area nested-cell stability is possible before moving to smaller nucleus-area tests.

Implementation boundary:
- Step 30-U is a symmetry cleanup of 30-T, not a smaller-nucleus test.
- Step 30-U does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-V - P26G Controlled-Asymmetry Nuclear Membrane Control**

- [x] Record the Step 30-U lesson:
  - exact centering and circularization worsened baseline,
  - slight offset/elliptic bias in 30-T was likely stabilizing,
  - the next candidate should refine controlled asymmetry rather than remove it.
- [x] Build a new control candidate from 30-T that:
  - preserves full nucleus area,
  - preserves all 30-T radii,
  - preserves all 30-T coherence levels,
  - increases the stabilizing nuclear offset slightly,
  - preserves the pressure-buffered nuclear membrane architecture,
  - applies mild outer cytoplasmic/pressure-sheath asymmetry,
  - adds no daughter/channel/flux primitives.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the controlled-asymmetry prediction:
  - baseline should improve relative to 30-T if the seed-2701 blocker is a resting-mode pinning problem,
  - relief and pressure gains should remain near 30-T if asymmetry remains mild,
  - failure would make smaller nucleus-area or controlled local damping more justified.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30v_controlled_asymmetry_nuclear_membrane_control_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-controlled-asymmetry-nuclear-membrane-cell1-control-30v-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30v-controlled-asymmetry-nuclear-membrane-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30v-controlled-asymmetry-nuclear-membrane-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30v_controlled_asymmetry_nuclear_membrane_control_v1.json`.
- Result:
  - baseline improved strongly:
    - max split `0.005000` vs 30-T `0.011667`,
    - baseline seed `2701` reached split `0.000000`.
  - relief worsened:
    - `-2.5%` max split `0.020000` vs 30-T `0.010000`,
    - seed `2701` became the relief blocker.
  - pressure loading worsened:
    - `+5%` max split `0.020000` vs 30-T `0.001667`.
  - overall peak worsened:
    - max split `0.020000` vs 30-T `0.011667`.
- Final Step 30-V status:
  - rejected under strict zero-control gate,
  - controlled-asymmetry hypothesis partially supported,
  - baseline can be pinned by controlled asymmetry,
  - 30-V asymmetry amplitude/phase is too strong or pressure-facing,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-V must preserve `cell-1` equivalence and the pressure-buffered nuclear-membrane architecture.
- Step 30-V must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-V must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-V must record whether controlled asymmetry improves full-area nested-cell stability after 30-U contradicted the symmetry-cleanup hypothesis.

Implementation boundary:
- Step 30-V is a controlled-asymmetry refinement of 30-T, not a new structural family.
- Step 30-V does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-W - P26G Membrane-Only Cell-0 Retained-Control Fallback**

- [x] Record the fallback/ablation question:
  - original Step 30 needs a non-leaky retained control,
  - nested-cell geometry remains valuable but may not be required for the retained-control gate,
  - a membrane-only `cell-0` with the late-30* pressure-buffered membrane may serve as a simpler retained-control fallback.
- [x] Build a new control candidate that:
  - removes the nucleus and nuclear membrane entirely,
  - uses one smooth cell interior,
  - preserves pressure-buffered outer membrane/sheath geometry learned from 30-S/30-T,
  - keeps mild 30-T-style asymmetry in the outer cell envelope,
  - adds no daughter/channel/flux primitives.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the membrane-only prediction:
  - if stable, treat as a retained-control fallback rather than a solved nested-cell primitive,
  - if unstable, record that leakage is not caused only by nucleus/nuclear-membrane geometry,
  - compare directly against 30-T/30-V and original `cell-0`.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30w_membrane_only_cell0_control_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-membrane-only-cell0-control-30w-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30w-membrane-only-cell0-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30w-membrane-only-cell0-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30w_membrane_only_cell0_control_v1.json`.
- Result:
  - baseline worsened relative to 30-T:
    - max split `0.018333` vs 30-T `0.011667`.
  - relief did not improve:
    - `-2.5%` max split `0.010000`, matching 30-T.
  - pressure loading remained low but did not improve:
    - `+5%` max split `0.003333` vs 30-T `0.001667`.
  - overall peak worsened:
    - max split `0.018333` vs 30-T `0.011667`.
- Final Step 30-W status:
  - rejected under strict zero-control gate,
  - membrane-only `cell-0` fallback not accepted,
  - nucleus/nuclear membrane appears to provide baseline identity as well as possible leakage,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-W may satisfy the original Step-30 retained-control gate if it is stable across all nine control corners.
- Step 30-W must be documented as a membrane-only retained-control fallback, not as a solved composable nested-cell building block.
- Step 30-W must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-W must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.

Implementation boundary:
- Step 30-W is an ablation/fallback test, not a replacement for the richer nested-cell geometry-engineering thread.
- Step 30-W can unblock Step 31 only if the full all-lane retained-control panel passes after the control-only screen.

---

## **Step 30-X - P26G Biological Nuclear-Mass Allocation Control**

- [x] Record the Step 30-W lesson:
  - membrane-only `cell-0` fallback worsened baseline identity,
  - the nucleus/nuclear membrane has a functional baseline-identity role,
  - the next question is nucleus/cytoplasm proportioning rather than removal.
- [x] Measure current 30-T compiled effective support allocation:
  - nucleus area share relative to cell area,
  - nucleus effective mass/support share relative to whole cell support.
- [x] Build a new control candidate from 30-T that:
  - keeps nucleus area near ten percent of cell area,
  - shifts effective support mass toward roughly fifteen percent in the nucleus,
  - preserves the pressure-buffered nuclear membrane architecture,
  - preserves mild 30-T asymmetry rather than 30-U symmetry or 30-V stronger asymmetry,
  - adds no daughter/channel/flux primitives.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Re-measure compiled effective support allocation before CUDA:
  - confirm nucleus area is near ten percent,
  - confirm nucleus effective support share moved toward fifteen percent.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the biological-allocation prediction:
  - baseline should improve relative to 30-T if the nucleus was underweighted,
  - relief and pressure should remain bounded if the membrane/buffer architecture is preserved,
  - failure should indicate whether nucleus mass share, nucleus area, or asymmetry remains the next lever.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30x_biological_nuclear_mass_allocation_control_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-biological-nuclear-mass-allocation-cell1-control-30x-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30x-biological-nuclear-mass-allocation-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30x-biological-nuclear-mass-allocation-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30x_biological_nuclear_mass_allocation_control_v1.json`.
- Compiled support measurement:
  - 30-T nucleus area share `0.104680`,
  - 30-T nucleus effective support share `0.112518`,
  - 30-X nucleus area share `0.104680`,
  - 30-X nucleus effective support share `0.124035`,
  - target was approximately `0.10` area share and `0.15` support share.
- Result:
  - baseline worsened:
    - max split `0.023333` vs 30-T `0.011667`.
  - relief worsened:
    - `-2.5%` max split `0.021667` vs 30-T `0.010000`.
  - pressure loading worsened:
    - `+5%` max split `0.020000` vs 30-T `0.001667`.
  - overall peak worsened:
    - max split `0.023333` vs 30-T `0.011667`.
- Final Step 30-X status:
  - rejected under strict zero-control gate,
  - biological-allocation hypothesis not confirmed,
  - nucleus is necessary but overweighting it activates leakage,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-X must preserve `cell-1` equivalence and the pressure-buffered nuclear-membrane architecture.
- Step 30-X must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-X must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-X must record whether biology-inspired nucleus/cytoplasm support allocation improves retained-control stability.

Implementation boundary:
- Step 30-X is a proportioning test, not a new structural family.
- Step 30-X does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-Y - P26G Solid Nuclear Membrane Control**

- [x] Record the Step 30-X lesson:
  - nucleus/nuclear membrane remains necessary for baseline identity,
  - increasing nucleus support mass worsens leakage,
  - the next missing-property hypothesis is internal boundary resistance rather than more mass or simple geometry interpolation.
- [x] Build a new control candidate from 30-T that:
  - keeps nucleus area and effective support close to 30-T,
  - sharpens the nuclear membrane into a narrow high-contrast internal boundary,
  - preserves the outer cell membrane, cytoplasmic pressure buffers, outer pressure sheath, and mild 30-T asymmetry,
  - adds no daughter/channel/flux primitives,
  - adds no angular modulation or localized counter-support.
- [x] Compile the candidate at `512x512`, `dx=0.1`.
- [x] Measure compiled support allocation:
  - confirm the nucleus is not overweighted as in 30-X,
  - confirm the nuclear membrane ring is the structural change.
- [x] Run the same control-only screen:
  - baseline,
  - `-2.5%`,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Evaluate the solid-membrane prediction:
  - baseline should improve if the missing property is internal resistance,
  - `+5%` should remain bounded if the outer pressure sheath is preserved,
  - `-2.5%` should reveal whether the tough membrane becomes a relief separatrix.
- [x] Apply the acceptance rule: accept only if event/action/split remain zero or below strict tolerance across all nine corners.
- [x] Apply the all-lane rerun rule: assemble full A10 retained field root only if the control-only screen is accepted.
- [x] Produce hypothesis, design, and screen artifact:
  - `experiments/configs/p26g_step30y_solid_nuclear_membrane_control_v1.json`.

Implementation details:

- Source landscape:
  - `configs/landscapes/p26g-family-a10-solid-nuclear-membrane-cell1-control-30y-v1.json`.
- Compiled field:
  - `outputs/p26/p26g-step30y-solid-nuclear-membrane-fields-512/control/init_field.npz`.
- CUDA screen:
  - `outputs/p26/p26g-step30y-solid-nuclear-membrane-screen-v1/campaign_manifest.json`.
- Record:
  - `experiments/configs/p26g_step30y_solid_nuclear_membrane_control_v1.json`.
- Compiled support measurement:
  - 30-Y nucleus area share `0.104680`,
  - 30-Y nucleus effective support share `0.113471`,
  - nuclear membrane ring mean `0.609076`,
  - perinuclear mean `0.564733`.
- Result:
  - baseline improved:
    - max split `0.006667` vs 30-T `0.011667`.
  - relief worsened:
    - `-2.5%` max split `0.018333` vs 30-T `0.010000`.
  - pressure loading remained bounded:
    - `+5%` max split `0.001667`, matching 30-T.
  - overall peak worsened:
    - max split `0.018333` vs 30-T `0.011667`.
- Final Step 30-Y status:
  - rejected under strict zero-control gate,
  - solid nuclear membrane hypothesis partially confirmed,
  - internal boundary resistance helps baseline and pressure stability,
  - too-hard nuclear membrane creates relief brittleness,
  - no full all-lane rerun permitted,
  - Step 31 remains blocked.

Acceptance:
- Step 30-Y must preserve `cell-1` equivalence and the pressure-buffered nuclear-membrane architecture.
- Step 30-Y must not introduce explicit route/channel, two-daughter, flux, localized counter-support, or angular modulation affordances.
- Step 30-Y must not change A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.
- Step 30-Y must record whether a tough nuclear membrane is a missing retained-control property or a new relief-sensitive separatrix.

Implementation boundary:
- Step 30-Y is a structural-property test, not a mass-allocation or interpolation test.
- Step 30-Y does not claim Step-31 readiness unless the full all-lane panel subsequently passes.

---

## **Step 30-Z Through 30-AE - P26G Retained-Control Mechanism Resolution**

- [x] Run three mechanism tests after 30-Y:
  - 30-Z: graded tough nuclear membrane,
  - 30-AA: smaller nucleus with same retained-control role,
  - 30-AB: hard inner membrane with restored perinuclear buffer.
- [x] Evaluate the first mechanism batch:
  - 30-Z eliminated relief and baseline leakage but retained the deterministic `+5%` startup blip,
  - 30-AA was rejected because smaller nucleus reopened baseline leakage,
  - 30-AB eliminated relief and baseline leakage but retained the deterministic `+5%` startup blip.
- [x] Identify the residual mechanism:
  - the remaining `+5%` blip was deterministic,
  - it appeared at step `1`,
  - it appeared at the same location across seeds,
  - it indicated a late cytoplasmic pressure-lobe artifact rather than stochastic control instability.
- [x] Run three pressure-lobe tests:
  - 30-AC: circularize cytoplasmic pressure shell and outer cytoplasmic gradient,
  - 30-AD: dephase/rotate late cytoplasmic and pressure-sheath anisotropy,
  - 30-AE: damp local cytoplasmic shell support.
- [x] Evaluate the pressure-lobe batch:
  - 30-AC passed all nine control corners with zero event/action/split,
  - 30-AD also passed all nine control corners with zero event/action/split,
  - 30-AE was rejected because simple damping reopened strong `+5%` leakage.
- [x] Adopt 30-AC as the retained-control repair:
  - it is strict-zero across all control perturbation corners,
  - it makes the smallest interpretable change after 30-AB,
  - it preserves the nucleus/hard-inner/restored-buffer architecture while removing the late cytoplasmic pressure lobe.
- [x] Produce mechanism summary:
  - `experiments/configs/p26g_step30z_to_30ae_retained_control_mechanism_summary_v1.json`.

Implementation details:

- Accepted control-only candidates:
  - 30-AC: `outputs/p26/p26g-step30ac-pressure-lobe-circularized-screen-v1/campaign_manifest.json`,
  - 30-AD: `outputs/p26/p26g-step30ad-pressure-lobe-dephased-screen-v1/campaign_manifest.json`.
- Adopted candidate:
  - `configs/landscapes/p26g-family-a10-pressure-lobe-circularized-cell1-control-30ac-v1.json`.
- Rejected candidates:
  - 30-AA: smaller nucleus reopened baseline leakage,
  - 30-AE: local cytoplasmic damping worsened `+5%` pressure leakage.
- Cell-design inference:
  - a stable single-nucleus PDE cell requires nucleus identity, hard inner nuclear membrane, restored/compliant perinuclear buffer, pressure-damping cytoplasm, and no late anisotropic pressure lobe,
  - legacy `cell-4` is not a three-nucleus object; it is one central nucleus plus three organelle basins, a routing junction, and channels,
  - future multi-component/cell-4-like designs should keep the central nucleus as the 30AC-like identity anchor and treat the three organelle basins as pressure-handling components, not as additional nuclei, inside a shared circularized or carefully dephased cytoplasmic pressure shell.

Acceptance:
- Adopted retained-control repair must keep control event/action/split at zero across:
  - `-2.5%`,
  - baseline,
  - `+5%`,
  - seeds `2701`, `2702`, `2703`.
- Retained-control repair must not modify A10 positive geometry, retained holdout geometry, Appendix-C thresholds, solver semantics, or Paper-25 gates.

Implementation boundary:
- Step 30-Z through 30-AE is retained-control geometry engineering only.
- Passing the retained-control screen permits full all-lane Step-30 rerun, but does not itself promote claim language.

---

## **Step 30-Full-30AC - P26G A10 Full P20 Robustness Validation**

- [x] Assemble a full retained field root with:
  - adopted 30-AC control,
  - existing A10 basin-ecology positive,
  - existing A10 retained holdout.
- [x] Run the full all-lane Step-30 panel:
  - control/positive/holdout,
  - perturbations `-2.5%`, baseline, `+5%`,
  - seeds `2701`, `2702`, `2703`,
  - 600 steps,
  - unchanged Appendix-C and `v_guard` gates.
- [x] Verify retained-control gate:
  - control event/action/split remained `0.0 / 0.0 / 0.0` in all nine cases.
- [x] Verify retained-holdout gate:
  - holdout event/action/split remained `0.0 / 0.0 / 0.0` in all nine cases.
- [x] Verify positive lane remains detector-legible:
  - positive event/action/split remained nonzero in every seed and perturbation corner.
- [x] Verify positive beats holdout in every matched case.
- [x] Produce full robustness summary:
  - `experiments/configs/p26g_step30_full_control30ac_robustness_summary_v1.json`.

Implementation details:

- Field root:
  - `outputs/p26/p26g-family-a10-basin-ecology-retained-control30ac-fields-512`.
- Full panel:
  - `outputs/p26/p26g-step30-full-a10-control30ac-p20-robustness-v1/campaign_manifest.json`.
- Full panel lane maxima:
  - control: event/action/split `0.0 / 0.0 / 0.0`,
  - holdout: event/action/split `0.0 / 0.0 / 0.0`,
  - positive: event/action/split `0.101667 / 0.038333 / 0.038333`.
- Minimum positive-over-holdout margin:
  - event `0.013333`,
  - action `0.003333`,
  - split `0.003333`,
  - case: `-2.5%`, seed `2702`.
- Final Step-30 status:
  - full P20 perturb/return panel passed,
  - retained-control leakage blocker resolved,
  - A10 positive-vs-holdout discrimination preserved,
  - Step 31 is now allowed,
  - classification: `candidate_continuation_support_review_ready`.

Acceptance:
- Full Step-30 pass requires zero control, zero holdout, and positive-over-holdout discrimination in every matched seed/perturbation case.
- The pass must use existing A10 positive and holdout fields unchanged.

Implementation boundary:
- Step 30-Full-30AC does not promote semantic split/collapse/spark/commitment claims.
- Step 31 remains required for bridge/audit refresh and Paper-25-bounded claim review.

---

## **Step 31 - P26G Conditional Bridge and Audit Refresh**

- [x] Run only if an active P26G family improves over Step-19.2 / 26F after baseline and P20 robustness review.
- [x] Produce after-26G descriptor event bridge:
  - `experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_26g_v1.json`.
- [x] Produce after-26G Step-10 audit:
  - `experiments/configs/p26_representation_failure_audit_after_26g_v1.json`.
- [x] Produce after-26G Step-11 audit:
  - `experiments/configs/p26_claim_readiness_audit_after_26g_v1.json`.
- [x] Produce after-26G Step-16 e2e verification:
  - `experiments/configs/p26_e2e_pipeline_canonical_positive_after_26g_v1.json`.
- [x] Register 26G outputs in the P26 policy bundle.
- [x] Record which family produced the after-26G evidence:
  - `family_a_stabilized_route_b_spindle`,
  - `family_b_delayed_gate_bifurcation`,
  - or `family_c_guarded_transfer_corridor`.
- [x] Confirm the useful-failure branch is not used because Family A improved and Step-31 artifacts are justified.

Implementation details:

- Active family:
  - `family_a_stabilized_route_b_spindle`.
- Active variant:
  - A10 positive/holdout with 30-AC retained control.
- Consumed evidence:
  - `experiments/configs/p26g_p20_perturb_return_attachment_a10_control30ac_v1.json`,
  - `experiments/configs/p26g_claim_upgrade_campaign_summary_a10_v1.json`,
  - `experiments/configs/p26g_step30z_to_30ae_retained_control_mechanism_summary_v1.json`,
  - `experiments/configs/p26g_step30_full_control30ac_robustness_summary_v1.json`.
- Step-31 validation:
  - after-26G descriptor-event bridge: 0 validator errors,
  - after-26G Step-10 audit: 0 validator errors,
  - after-26G Step-11 audit: 0 validator errors,
  - after-26G Step-16 e2e: 0 validator errors.
- Final status:
  - `pass_non_promoting`,
  - `candidate_continuation_support_review_ready`,
  - blocker sharpened to `candidate_event_evidence_non_promoting`.
- Follow-up design record:
  - `experiments/configs/p26g_multi_component_cell_design_hypothesis_after_30ac_v1.json`.
  - This records how the 30AC nucleus-plus-buffer-plus-pressure-shell unit should be generalized before attempting a future cell-4-like multi-component retained control.

Acceptance:
- If produced, Step-10/11/16 consume the successful P26G family evidence without validation errors.
- Best expected near-term outcome remains `candidate_continuation_support_review_ready`.
- Stronger event language remains blocked unless Paper-25 gates independently pass.

---

## **Step 32 - P26G Family B/C Deferred Activation**

- [ ] Activate Family B only if:
  - Family A fails baseline or P20 robustness,
  - Family A remains blocked by `claim_upgrade_blocked_by_geometry_loading_brittleness`,
  - or Family A clears locally but leaves `claim_upgrade_blocked_by_single_motif_dependence` unresolved.
- [ ] Family B execution target:
  - delayed-gate bifurcation motif,
  - separate positive and retained-negative holdout specs,
  - descriptor sidecar or descriptor derivation rule,
  - same runtime envelope and audit boundary as Family A.
- [ ] Produce Family B static review artifact:
  - `experiments/configs/p26g_family_b_static_loading_review_v1.json`.
- [ ] Produce Family B baseline summary if static review passes:
  - `experiments/configs/p26g_family_b_baseline_campaign_summary_v1.json`.
- [ ] Produce Family B robustness summary if baseline passes:
  - `experiments/configs/p26g_family_b_robustness_campaign_summary_v1.json`.
- [ ] Activate Family C only if:
  - Family A and Family B fail to produce upgrade-ready evidence,
  - or Family B succeeds but still leaves motif-dependence unresolved.
- [ ] Family C execution target:
  - guarded transfer corridor motif,
  - separate positive and retained-negative holdout specs,
  - descriptor sidecar or descriptor derivation rule,
  - same runtime envelope and audit boundary as Family A/B.
- [ ] Produce Family C static review artifact:
  - `experiments/configs/p26g_family_c_static_loading_review_v1.json`.
- [ ] Produce Family C baseline summary if static review passes:
  - `experiments/configs/p26g_family_c_baseline_campaign_summary_v1.json`.
- [ ] Produce Family C robustness summary if baseline passes:
  - `experiments/configs/p26g_family_c_robustness_campaign_summary_v1.json`.
- [ ] Use the same stop/go rules for Family B/C as Family A:
  - static review before CUDA,
  - baseline before P20 robustness,
  - P20 robustness before bridge/audit refresh,
  - no detector, solver, threshold, or Paper-25 gate changes.

Acceptance:
- Family B/C have explicit implementation gates even though Family A remains the first execution target.
- Family B/C are used to test whether P26G evidence is motif-general rather than Route-B-spindle-specific.
- If no family clears the gates, P26G closes as a bounded negative result about fixed-substrate PDE claim-upgrade seed families.

---

## **Step 33-A - Cell-4-Like Retained-Control Search**

- [x] Start a retained-control-only search for a stable cell-4-like multi-component structure using the same runtime envelope:
  - `simulation-v22-cuda.py`,
  - `nx=512`, `ny=512`, `dx=0.1`,
  - `steps=600`,
  - perturbations `-0.025`, `0.0`, `0.05`,
  - seeds `2701`, `2702`, `2703`,
  - Appendix-C event/action/split gates enabled,
  - no detector, solver, threshold, or Paper-25 gate changes.
- [x] Test whether legacy `cell-4`-style component sketches can be stabilized by giving organelles full retained-control structure:
  - shared carrier,
  - hard outer membrane,
  - central nucleus,
  - restored perinuclear buffer,
  - shared cytoplasmic pressure shell,
  - organelle-like components.
- [x] Record failed structural branches:
  - no-route buffered components,
  - dephased component buffers,
  - softened component loading,
  - broad/tight component compliance,
  - spaced compact components,
  - subcritical whole-component inclusions,
  - strong/bounded internal absorbers,
  - shared pressure softening,
  - asymmetric absorbers,
  - local and multipoint hotspot diffusers.
- [x] Identify current best near-miss:
  - `configs/landscapes/p26g-step33a9-cell4-internal-component-absorbers-control-v1.json`.
- [x] Produce search summary:
  - `experiments/configs/p26g_step33a_cell4_like_control_search_summary_v1.json`.
- [x] Update P26G handoff with the cell-4-like search result and next branch recommendation.

Implementation details:

- No passing cell-4-like retained control was found in A1-A16.
- Best near-miss:
  - A9 passes all relief and nominal retained-control runs,
  - A9 fails only under `+5%` pressure for seeds 2701/2702.
- Important mechanism:
  - component-internal absorbers preserve nominal control better than outer component moats, global shell softening, or whole-component subcritical pockets.
- Important failure:
  - remaining leakage is sparse and hotspot-like, not global cell breakup.
- Local hotspot patches:
  - reduce specific leakage,
  - but relocate pressure or create nominal artifacts when scaled.

Acceptance:
- Step 33-A does not claim a passing retained control.
- Step 33-A records a bounded negative/near-miss result and preserves the learned design method.
- The next serious branch should redesign pressure topology rather than add more local patches.

Next recommended branch:

- A17 should test a compartment-level pressure manifold:
  - start from A9,
  - preserve neutral component envelopes and small internal absorbers,
  - add a distributed internal relief topology across components,
  - do not add valleys, route declarations, or graph-like semantics.

---

## **Step 33-B - Tri-Nucleus Retained-Control Ablation**

- [x] Add a tri-nucleus ablation before continuing with cell-4 organelle/component designs.
- [x] Define B1 as three scaled 30AC-like nucleus units inside one shared retained-control shell:
  - `configs/landscapes/p26g-step33b1-tri-nucleus-scaled-control-v1.json`.
- [x] Compile B1 at `512x512`.
- [x] Run the same 9-run retained-control screen:
  - perturbations `-0.025`, `0.0`, `0.05`,
  - seeds `2701`, `2702`, `2703`,
  - lane `control`,
  - `steps=600`,
  - Appendix-C event/action/split gates enabled.
- [x] Record whether multiplicity alone causes Route-B detector leakage.
- [x] If B1 fails, classify the failure:
  - immediate multiplicity leak,
  - buffer-overlap leak,
  - high-pressure-only leak,
  - or nominal synchronization leak.
- [x] Run B2 as an asymmetric tri-nucleus hierarchy:
  - `configs/landscapes/p26g-step33b2-asymmetric-tri-nucleus-hierarchy-control-v1.json`,
  - result: best near miss; nominal clean, sparse relief/+5 singleton leaks.
- [x] Run B3 as a merged-buffer tri-nucleus:
  - `configs/landscapes/p26g-step33b3-merged-buffer-tri-nucleus-control-v1.json`,
  - result: rejected; shared buffer topology creates broader relief and nominal leakage.
- [x] Run B4 as a dominant nucleus with soft satellites:
  - `configs/landscapes/p26g-step33b4-dominant-nucleus-soft-satellites-control-v1.json`,
  - result: nominal clean and relief action/split clean, but +5 pressure leak worsens because satellites are too permissive.
- [x] Run B5 as a 30AC mass-conserved unequal split:
  - `configs/landscapes/p26g-step33b5-mass-conserved-tri-nucleus-control-v1.json`,
  - result: rejected early; conserving the 30AC core/membrane/buffer budget across three hard nuclei reintroduces B1-style detector-legible multiplicity.
- [x] Correct the branch after confirming legacy `cell-4` is one central nucleus plus three organelle basins, not three nuclei.
- [x] Run B6 as one 30AC-like central nucleus plus three low-contrast organelle pressure baffles:
  - `configs/landscapes/p26g-step33b6-central-nucleus-three-organelle-baffles-control-v1.json`,
  - 120-step probe: all nine retained-control corners strict `0/0/0`,
  - full 600-step screen: all nine retained-control corners strict `0/0/0`.
- [x] Record B6 summary:
  - `experiments/configs/p26g_step33b_corrected_cell4_organelle_baffle_summary_v1.json`.

Acceptance:
- B1 is not a cell-4 claim.
- B1 only tests whether the 30AC retained unit can be multiplied into three nucleus-like units before adding organelles, valleys, routing, or junctions.
- Passing requires all nine retained-control runs to have event/action/split fractions equal to `0.0`.

Step 33-B current interpretation:
- A stable one-nucleus 30AC unit cannot be multiplied by simple equal splitting.
- Soft satellites avoid some negative-pressure action/split leakage but become too permissive under +5 pressure.
- Full mass conservation plus hard membranes avoids the soft-satellite mistake but makes the three nuclei independently detector-legible.
- Step 33-B is therefore an ablation, not a faithful cell-4 reconstruction.
- B6 confirms the corrected direction: one 30AC-like central identity nucleus plus three organelle/mitochondrion-like pressure-handling basins can remain strict-zero under the sampled P20 retained-control screen.
- The passing B6 baseline does not restore routing junctions or valleys; those remain late additions because they can import graph-like route semantics and detector leakage.

---

## **Step 33-C - Cell-3-Like Loop Channel Upgrade**

- [x] Use B6 as the passing cell-2-like retained-control baseline:
  - one 30AC-like central nucleus,
  - three organelle pressure baffles,
  - no routing junctions or valleys.
- [x] Inspect legacy `cell-3` topology:
  - `channel_nucleus_to_mito1`,
  - `channel_nucleus_to_mito2`,
  - `channel_mito2_to_mito3`.
- [x] Run B7 with shallow Cell-3 loop channels:
  - `configs/landscapes/p26g-step33b7-shallow-cell3-loop-channels-control-v1.json`,
  - result: failed 120-step probe because width `0.011-0.012`, coherence `0.700-0.705` channels remained detector-legible under relief and nominal corners.
- [x] Run B8 with subthreshold Cell-3 loop-channel imprints:
  - `configs/landscapes/p26g-step33b8-subthreshold-cell3-loop-channels-control-v1.json`,
  - 120-step probe: all nine retained-control corners strict `0/0/0`,
  - full 600-step screen: all nine retained-control corners strict `0/0/0`.
- [x] Record Step 33-C summary:
  - `experiments/configs/p26g_step33c_cell3_loop_channel_upgrade_summary_v1.json`.

Acceptance:
- Passing requires all nine retained-control runs to have event/action/split fractions equal to `0.0`.
- Step 33-C is a retained-control geometry result.
- It does not claim active loop transport, semantic routing, transfer, spark, collapse, or graph-equivalent behavior.

Step 33-C current interpretation:
- B6 behaves as a stable cell-2-like PDE control.
- Cell-3-like loop topology can be added, but only below the fixed-detector route-legibility threshold.
- Ordinary shallow low-coherence valleys are still too route-like.
- Subthreshold channel imprints preserve the path relations while remaining non-promoting retained-control geometry.

---

## **Step 33-D - Cell-4-Like Routing Hub Upgrade**

- [x] Use B8 as the passing cell-3-like retained-control baseline:
  - one 30AC-like central nucleus,
  - three organelle pressure baffles,
  - three subthreshold Cell-3 loop-channel imprints.
- [x] Inspect legacy `cell-4` added topology:
  - `routing_junction`,
  - `routing_junction_ridge`,
  - `channel_nucleus_to_junction`,
  - `channel_junction_to_mito1`,
  - `channel_junction_to_mito2`,
  - `channel_junction_to_mito3`.
- [x] Run B9 with pressure-neutral routing hub only:
  - `configs/landscapes/p26g-step33b9-cell4-routing-hub-only-control-v1.json`,
  - 120-step probe: all nine retained-control corners strict `0/0/0`.
- [x] Run B10 with subthreshold hub branch imprints:
  - `configs/landscapes/p26g-step33b10-subthreshold-cell4-hub-branches-control-v1.json`,
  - 120-step probe: all nine retained-control corners strict `0/0/0`,
  - full 600-step screen: all nine retained-control corners strict `0/0/0`.
- [x] Record Step 33-D summary:
  - `experiments/configs/p26g_step33d_cell4_routing_hub_upgrade_summary_v1.json`.

Acceptance:
- Passing requires all nine retained-control runs to have event/action/split fractions equal to `0.0`.
- Step 33-D is a retained-control geometry result.
- It does not claim active loop transport, semantic routing, transfer, spark, collapse, commitment, or graph-equivalent cell-4 behavior.

Step 33-D current interpretation:
- Stable cell-4-like PDE retained geometry is possible when the hub is pressure-neutral and branch channels are subthreshold imprints.
- Legacy low-coherence route grooves would likely be too strong; the passing form is a geometric topology imprint below the Appendix-C detector boundary.
- This closes the retained-control side of the cell-2 -> cell-3 -> cell-4 reconstruction sequence.

---

## **Step 33-E - P24-Style Transport and Structure Preservation Audit**

- [x] Identify the appropriate empirical/claim-governance layers for pre-promotion stable-cell checks:
  - empirical measurement: `24F`, `24A/24B`, `24H`, `24D`,
  - claim boundary: `25C`, `25D`, `25E`, `25G`, `25O`.
- [x] Implement an artifact-only analyzer over the saved 600-step field dumps:
  - `experiments/scripts/p26g_analyze_stable_cell_transport_structure.py`.
- [x] Audit B8 cell-3-like retained-control geometry:
  - input: `outputs/p26/p26g-step33b8-subthreshold-cell3-loop-channels-control-screen-v1/campaign_manifest.json`,
  - output: `outputs/p26/p26g-step33e-stable-cell-transport-structure-audit-v1/cell3_b8_transport_structure_audit.json`.
- [x] Audit B10 cell-4-like retained-control geometry:
  - input: `outputs/p26/p26g-step33b10-subthreshold-cell4-hub-branches-control-screen-v1/campaign_manifest.json`,
  - output: `outputs/p26/p26g-step33e-stable-cell-transport-structure-audit-v1/cell4_b10_transport_structure_audit.json`.
- [x] Record Step 33-E summary:
  - `experiments/configs/p26g_step33e_stable_cell_transport_structure_audit_summary_v1.json`.
- [x] Confirm Appendix-C event/action/split leakage remains zero in both audits.
- [x] Check tail-window structure preservation over authored component masks.
- [x] Check whether B8 valley flux is preferentially aligned with authored Cell-3 channels.
- [x] Check whether B10 hub/branch flux is robustly aligned or mixed.

Acceptance:
- Step 33-E must not run new simulation; it consumes existing 600-step saved fields.
- Stable seed promotion requires zero Appendix-C leakage and component support persistence in the tail window.
- Transport wording must be based on localized channel/hub flux masks, not global flux summaries.
- Any transport language must remain descriptive and fixed-substrate bounded.

Step 33-E current interpretation:
- B8 is eligible as a stable cell-3-like geometry seed equivalent:
  - structure class: `stable_structure_preserved_under_relaxation`,
  - transport class: `mean_transport_aligned_non_directed`,
  - all three authored Cell-3 channel imprints show mean tail-window flux preference and alignment,
  - directional consistency is low, so this is not a directed loop or active transport claim.
- B10 is eligible as a stable cell-4-like geometry seed equivalent:
  - structure class: `stable_structure_preserved_under_relaxation`,
  - transport class: `partial_transport_aligned_mixed_paths`,
  - inherited Cell-3 channels remain aligned, but hub branches are mixed and not robustly routing-like across all corners.
- The stable seed promotion boundary is therefore:
  - promote B6/B8/B10 as stable geometry seed equivalents,
  - do not promote B8/B10 as transport-active, semantic-routing, spark, collapse, commitment, or graph-equivalent seeds.

---

## **Step 33-F - B8-Derived Directed-Transport Iteration**

- [x] Start from B8 rather than replacing the stable Cell-3-like seed:
  - `configs/landscapes/p26g-step33b8-subthreshold-cell3-loop-channels-control-v1.json`.
- [x] Confirm explicit `init_flux` is not an active runtime mechanism in `simulation-v22-cuda`:
  - `--init-flux-hints` are metadata-only in v22.
- [x] Generate B8-derived directed-transport candidates:
  - `configs/landscapes/p26g-step33b11-endpoint-pressure-gradient-cell3-control-v1.json`,
  - `configs/landscapes/p26g-step33b12-forward-channel-bias-cell3-control-v1.json`,
  - `configs/landscapes/p26g-step33b13-weak-return-closure-cell3-control-v1.json`,
  - `configs/landscapes/p26g-step33b14-clockwise-geometry-bias-cell3-control-v1.json`,
  - `configs/landscapes/p26g-step33b15-ultraweak-return-closure-cell3-control-v1.json`,
  - `configs/landscapes/p26g-step33b16-half-clockwise-geometry-bias-cell3-control-v1.json`,
  - `configs/landscapes/p26g-step33b17-serial-east-south-bias-cell3-control-v1.json`,
  - `configs/landscapes/p26g-step33b18-sink-balanced-chain-bias-cell3-control-v1.json`.
- [x] Compile B11-B18 at `512x512`.
- [x] Run one nominal 600-step probe per candidate:
  - perturbation `0.0`,
  - seed `2701`,
  - lane `control`,
  - unchanged Appendix-C event/action/split gates,
  - unchanged solver and detector semantics.
- [x] Audit each candidate with the Step 33-E transport/structure analyzer:
  - `outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b11_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b12_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b13_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b14_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b15_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b16_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b17_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b18_transport_structure_audit.json`.
- [x] Record Step 33-F summary:
  - `experiments/configs/p26g_step33f_b8_directed_transport_iteration_summary_v1.json`.

Acceptance:
- A directed-transport candidate must keep Appendix-C leakage at `0.0`.
- A directed-transport candidate must preserve tail-window component support.
- A directed-transport candidate must improve signed path consistency, not only absolute channel alignment.
- A loop candidate must include a closed return path and must not cross the split/event detector boundary.

Step 33-F current interpretation:
- B13 and B15 show that even very weak return closure is too detector-legible:
  - B13 leakage sum `0.046667`,
  - B15 leakage sum `0.040000`.
- B14/B16 path-shape bias improves some alignment/direction metrics but still leaks:
  - B14 leakage sum `0.003333`,
  - B16 leakage sum `0.008333`.
- B11/B12/B18 remain stable but do not solve directed transport.
- B17 is the best stable candidate:
  - structure class: `stable_structure_preserved_under_relaxation`,
  - transport class: `robust_transport_aligned_non_directed`,
  - Appendix-C leakage sum: `0.0`,
  - intended positive signed tail flux on all three authored paths,
  - but directional consistency remains low (`max 0.097223`), so it is still mostly bidirectional/oscillatory channel relaxation.
- Current conclusion:
  - B17 improves B8 into a stronger channel-aligned seed,
  - no B11-B18 candidate yet qualifies as transport-active or directed-loop seed,
  - directionality likely needs source-local rectifier geometry or descriptor-backed transport corridor roles, not just stronger uniform valleys.

---

## **Step 33-G - B10-Derived Hub/Branch Alignment Iteration**

- [x] Keep B10 as the stable cell-4-like base:
  - `configs/landscapes/p26g-step33b10-subthreshold-cell4-hub-branches-control-v1.json`.
- [x] Generate B10-derived branch-alignment candidates:
  - `configs/landscapes/p26g-step33b19-hub-serial-south-bias-cell4-control-v1.json`,
  - `configs/landscapes/p26g-step33b20-hub-east-south-route-cell4-control-v1.json`,
  - `configs/landscapes/p26g-step33b21-hub-pressure-rectifier-cell4-control-v1.json`,
  - `configs/landscapes/p26g-step33b22-hub-west-suppressed-three-branch-cell4-control-v1.json`.
- [x] Compile B19-B22 at `512x512`.
- [x] Run one nominal 600-step probe per candidate:
  - perturbation `0.0`,
  - seed `2701`,
  - lane `control`,
  - unchanged Appendix-C event/action/split gates,
  - unchanged solver and detector semantics.
- [x] Audit each candidate with the Step 33-E transport/structure analyzer:
  - `outputs/p26/p26g-step33g-b10-branch-alignment-iteration-v1/b19_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33g-b10-branch-alignment-iteration-v1/b20_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33g-b10-branch-alignment-iteration-v1/b21_transport_structure_audit.json`,
  - `outputs/p26/p26g-step33g-b10-branch-alignment-iteration-v1/b22_transport_structure_audit.json`.
- [x] Record Step 33-G summary:
  - `experiments/configs/p26g_step33g_b10_branch_alignment_iteration_summary_v1.json`.

Acceptance:
- A B10-derived branch-alignment candidate must preserve zero Appendix-C leakage.
- It must improve hub/branch localized transport relative to B10 without adding return closure or changing runtime semantics.
- Any branch-direction language remains descriptive and fixed-substrate bounded.

Step 33-G current interpretation:
- B19/B20/B22 improve some alignment/direction metrics but leak:
  - B19 leakage sum `0.028333`,
  - B20 leakage sum `0.025000`,
  - B22 leakage sum `0.035000`.
- B21 is the best stable B10-derived update:
  - structure class: `stable_structure_preserved_under_relaxation`,
  - transport class: `partial_transport_aligned_mixed_paths`,
  - Appendix-C leakage sum: `0.0`,
  - max path directional consistency: `0.427087`,
  - strongest localized signal is on the hub-to-south branch.
- Current conclusion:
  - B21 is a useful update analogous to B17, but for B10,
  - B21 is not transport-active or semantic-routing evidence,
  - source-local hub rectifier geometry is more promising than broad branch strengthening,
  - the next useful iteration should tune B21 so nucleus-to-hub and hub-to-south agree without introducing leakage.

---

## **Step 34 - P26H Domain/Homeostasis Envelope Comparison Plan**

- [x] Define Paper 26H:
  - `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md`.
- [x] Use promoted P26G stable aliases as the only source landscapes under test:
  - `configs/landscapes/cell-1-stable.json`,
  - `configs/landscapes/cell-2-stable.json`,
  - `configs/landscapes/cell-3-stable.json`,
  - `configs/landscapes/cell-4-stable.json`,
  - `configs/landscapes/cell-3-stable-withtransit.json`,
  - `configs/landscapes/cell-4-stable-withtransit.json`.
- [x] Lock comparison envelopes:
  - `E0_p26g_fixed_baseline`: fixed domain, homeostat off,
  - `E1_p21e_dt_drop_adaptive_homeostat_i3`: 21E dt-drop envelope with `domain-adapt-interval=3`,
  - `E2_adaptive_i3_homeostat_off`: adaptive domain without homeostasis,
  - `E3_fixed_domain_homeostat_on`: homeostasis without adaptive domain,
  - `E4_p21e_adaptive_homeostat_i50_counterexample`: slow-cadence counterexample.
- [x] Record machine-readable plan:
  - `experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json`.
- [x] Preserve claim boundary:
  - source geometry unchanged,
  - detector thresholds unchanged,
  - solver semantics unchanged,
  - Paper-25 gates unchanged,
  - result class is `non_promoting_envelope_sensitivity_evidence`.

Acceptance:
- Step 34 is complete when the paper and plan exist, validate as readable JSON/Markdown, and define the envelope matrix without launching CUDA.
- Step 34 must explicitly separate domain adaptation from homeostasis.
- The 21E fast-cadence envelope must be represented with `domain-adapt-interval=3`.
- The slow-cadence counterexample must be represented with `domain-adapt-interval=50`.

Step 34 current interpretation:
- 26H is not a new geometry search.
- 26H asks whether P26G stable cells are fixed-envelope artifacts or whether their stability/transit behavior persists or changes under adaptive/homeostatic envelopes.
- The main scientific contrast is `fixed geometry result` vs `envelope-sensitive runtime phenomenology`.

---

## **Step 35 - P26H Stage-A Envelope Matrix Execution**

- [x] Implement or reuse a runner that consumes:
  - `experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json`,
  - promoted stable aliases,
  - envelope IDs `E0..E4`.
- [x] Compile promoted aliases at `512x512`, `dx=0.1` if fresh compiled fields are needed.
- [x] Run Stage A matrix:
  - six aliases,
  - five envelopes,
  - seed `2701`,
  - `600` steps,
  - `30` total runs.
- [x] Ensure runtime command includes:
  - `--v-guard-claim-gate-enabled`,
  - Appendix-C event/action/split gates,
  - normal-form witness enabled,
  - authoritative hook stream capture for `post_core_pre_closure.dt`.
- [x] Summarize each run with:
  - stability surface,
  - dt-drop surface,
  - spark-proxy/normal-form surface,
  - transit surface for channel/hub aliases,
  - explicit envelope ID and command.
- [x] Emit Stage-A summary:
  - `experiments/configs/p26h_stage_a_domain_homeostasis_matrix_summary_v1.json`.

Acceptance:
- Every Stage-A row must either complete or fail closed with a reason code.
- No row may be interpreted as claim-promoting.
- Candidate dt-drop windows for P26G aliases must be discovered or verified; original 21E `cell1/cell4` windows are priors only.
- Any leakage under adaptive/homeostasis envelopes must be recorded as an envelope-induced behavior, not a source-geometry failure unless E0 also regresses.

Implementation details:
- Runner:
  - `experiments/scripts/p26h_run_stage_a_envelope_matrix.py`.
- Summary builder:
  - `experiments/scripts/p26h_summarize_stage_a_envelope_matrix.py`.
- Successful manifest:
  - `outputs/p26/p26h-stage-a-envelope-matrix-v2/campaign_manifest.json`.
- Successful compiled fields:
  - `outputs/p26/p26h-stage-a-fields-512/`.
- Successful summary:
  - `experiments/configs/p26h_stage_a_domain_homeostasis_matrix_summary_v1.json`.
- The first launch attempt:
  - `outputs/p26/p26h-stage-a-envelope-matrix-v1/campaign_manifest.json`,
  - failed closed before runtime because the Step-19.1 Appendix-C split wrapper rejected new `p26h::...` packet IDs.
- Resolution:
  - the v2 runner generated P26H-local Appendix-C action, instrumentation, and split policy wrappers under `outputs/p26/p26h-stage-a-envelope-matrix-v2/policies/`,
  - detector semantics were not loosened; only packet admission was scoped to P26H Stage A.

Stage-A execution result:
- `30 / 30` rows completed with `status=pass`.
- All six promoted aliases ran across all five envelopes with seed `2701`.
- No row is claim-promoting; all rows remain `non_promoting_envelope_sensitivity_evidence`.

Envelope-level result snapshot:
- `E0_p26g_fixed_baseline`:
  - pass count `6/6`,
  - dt-drop candidate count `0`,
  - Appendix-C event/action/split means all `0.0`,
  - normal-form fit-ok mean approximately `0.372`,
  - normal-form mu-positive mean approximately `0.317`.
- `E1_p21e_dt_drop_adaptive_homeostat_i3`:
  - pass count `6/6`,
  - dt-drop candidate count `0`,
  - Appendix-C event/action/split means all `0.0`,
  - homeostat engaged mean approximately `0.333`,
  - normal-form mu-positive mean drops to approximately `0.043`.
- `E2_adaptive_i3_homeostat_off`:
  - pass count `6/6`,
  - dt-drop candidate count `0`,
  - Appendix-C event/action/split means all `0.0`,
  - normal-form fit-ok mean approximately `0.410`,
  - normal-form mu-positive mean approximately `0.027`.
- `E3_fixed_domain_homeostat_on`:
  - pass count `6/6`,
  - dt-drop candidate count `0`,
  - Appendix-C event/action/split means all `0.0`,
  - homeostat engagement remains `0.0`,
  - normal-form mu-positive mean approximately `0.306`.
- `E4_p21e_adaptive_homeostat_i50_counterexample`:
  - pass count `6/6`,
  - dt-drop candidate count `0`,
  - Appendix-C event/action/split means all `0.0`,
  - homeostat engaged mean approximately `0.020`,
  - normal-form fit-ok mean highest at approximately `0.459`,
  - normal-form mu-positive mean approximately `0.269`.

Step 35 current interpretation:
- P26H Stage A completed as a clean envelope-sensitivity run, not a claim-upgrade run.
- The main positive result is stability preservation:
  - all six promoted P26G stable-cell aliases remained runtime-stable across all five envelopes,
  - including the 21E-style fast adaptive-domain/homeostat envelope with `domain-adapt-interval=3`,
  - and including the adaptive-domain/no-homeostat isolation envelope with `domain-adapt-interval=3`.
- The absence of dt-drop/spark is not a failure for stable-cell aliases:
  - in this context, dt-drop/spark is an instability diagnostic,
  - a stable cell should absorb or dissipate the perturbing envelope rather than enter the 21E instability regime.
- The 21E dt-drop envelope therefore did not destabilize the promoted P26G cells under the current 600-step seed-2701 Stage-A panel.
- Adaptive/homeostatic envelopes changed normal-form/spark-proxy surfaces but did not activate Appendix-C event/action/split eligibility.
- Step 36 should now classify envelope robustness and controlled deformation, not search for sparks in stable cells.
- Stage B, if any, should expand alias/envelope pairs that show informative envelope contrast while preserving stability.

---

## **Step 36 - P26H Stage-A Review and Stage-B Promotion Decision**

- [x] Classify Stage-A rows using explicit labels:
  - `fixed_only_stability`,
  - `adaptive_domain_preserves_stability`,
  - `adaptive_domain_fast_cadence_preserves_stability`,
  - `adaptive_domain_induces_leakage`,
  - `homeostasis_preserves_stability`,
  - `homeostasis_induces_leakage`,
  - `fast_cadence_no_instability_preserved`,
  - `fast_cadence_dt_drop_instability_candidate`,
  - `slow_cadence_no_dt_drop_counterexample`,
  - `transit_signal_strengthened_non_promoting`,
  - `transit_signal_reversed_or_mixed`.
- [x] Select Stage-B promotions:
  - only alias/envelope pairs with interpretable dt-drop, stability, or transit-signal contrast,
  - no promotion from a single surprising artifact without replayability rationale.
- [x] Define Stage-B three-seed runs:
  - seeds `2701`, `2702`, `2703`,
  - selected alias/envelope pairs only.
- [x] Record promotion decision:
  - `experiments/configs/p26h_stage_b_promotion_decision_v1.json`.
- [x] Run selected Stage-B three-seed replicate matrix:
  - selected aliases:
    - `cell_1_stable`,
    - `cell_3_stable_withtransit`,
    - `cell_4_stable_withtransit`,
  - selected envelopes:
    - `E0_p26g_fixed_baseline`,
    - `E1_p21e_dt_drop_adaptive_homeostat_i3`,
    - `E2_adaptive_i3_homeostat_off`,
    - `E4_p21e_adaptive_homeostat_i50_counterexample`,
  - seeds:
    - `2701`,
    - `2702`,
    - `2703`,
  - total rows:
    - `36`.
- [x] Emit Stage-B replicate summary:
  - `experiments/configs/p26h_stage_b_envelope_replicate_summary_v1.json`.

Acceptance:
- Stage B is optional; it is launched only after Stage-A review.
- The promotion decision must explicitly state whether the 21E `interval=3` envelope behaves differently from the `interval=50` counterexample.
- If all adaptive/homeostasis rows preserve stable-cell structure and do not enter dt-drop/spark instability, close P26H as a positive stable-cell envelope-robustness result.
- If any adaptive/homeostasis row is leaky, classify that as envelope-induced destabilization unless E0 also regresses.

Implementation details:
- Promotion decision:
  - `experiments/configs/p26h_stage_b_promotion_decision_v1.json`.
- Stage-B manifest:
  - `outputs/p26/p26h-stage-b-envelope-replicate-v1/campaign_manifest.json`.
- Stage-B summary:
  - `experiments/configs/p26h_stage_b_envelope_replicate_summary_v1.json`.
- Runner:
  - `experiments/scripts/p26h_run_stage_a_envelope_matrix.py`,
  - generalized during Step 36 to support selected aliases, selected envelopes, multiple seeds, and `--stage-id stage_b`.

Stage-B result:
- `36 / 36` selected rows completed with `status=pass`.
- No dt-drop candidates were observed across selected aliases, envelopes, or seeds.
- Appendix-C event/action/split means remained `0.0` across selected aliases, envelopes, and seeds.
- Fast adaptive/homeostatic pressure preserved stability across seeds:
  - `E1_p21e_dt_drop_adaptive_homeostat_i3` passed `9/9`,
  - `E2_adaptive_i3_homeostat_off` passed `9/9`,
  - `E4_p21e_adaptive_homeostat_i50_counterexample` passed `9/9`,
  - `E0_p26g_fixed_baseline` passed `9/9`.

Envelope-level replicate result:
- `E0_p26g_fixed_baseline`:
  - pass count `9/9`,
  - dt-drop candidate count `0`,
  - normal-form mu-positive mean approximately `0.384`,
  - spark-proxy active step fraction `1.0`.
- `E1_p21e_dt_drop_adaptive_homeostat_i3`:
  - pass count `9/9`,
  - dt-drop candidate count `0`,
  - homeostat engaged mean approximately `0.333`,
  - normal-form mu-positive mean approximately `0.036`,
  - spark-proxy active step fraction `1.0`.
- `E2_adaptive_i3_homeostat_off`:
  - pass count `9/9`,
  - dt-drop candidate count `0`,
  - normal-form mu-positive mean approximately `0.039`,
  - spark-proxy active step fraction `1.0`.
- `E4_p21e_adaptive_homeostat_i50_counterexample`:
  - pass count `9/9`,
  - dt-drop candidate count `0`,
  - homeostat engaged mean approximately `0.020`,
  - normal-form mu-positive mean approximately `0.326`,
  - spark-proxy active step fraction approximately `0.999`.

Step 36 current interpretation:
- Stage B confirms the Stage-A robustness result across seeds.
- The selected stable cells do not enter dt-drop/spark instability under the 21E-style fast adaptive-domain/homeostat envelope.
- `interval=3` behaves differently from `interval=50` in diagnostic surfaces:
  - fast adaptive envelopes (`E1`, `E2`) strongly suppress normal-form mu-positive fraction,
  - fast adaptive envelopes also expand spark-proxy pixel support,
  - the slow-cadence `E4` counterexample preserves higher mu-positive normal-form fractions.
- This is evidence of controlled envelope-sensitive deformation, not event activation.
- P26H can close as a positive stable-cell envelope-robustness result unless a later analysis wants deeper transport-field decomposition.

---

## **Minimum Viable Paper-26 Target**

The minimum viable `26A` implementation target is one representation-adequacy lane that contains:

- one robust control,
- one multi-basin boundary case,
- one retained holdout,
- explicit translation/lowering provenance,
- effective-measure or concentration diagnostics,
- curvature or soft-mode diagnostics,
- readback/flux diagnostics,
- time-resolved artifacts,
- selector/diagnostic validation when expected selectors or expected regions are declared,
- reviewed evidence-status mapping when catalog or analogue evidence is cited,
- explicit runtime code surface and run identity record,
- a fixed-substrate caution audit,
- a counterexample retention check,
- an authorability verdict if richer PDE-native semantics are proposed,
- and a final Paper-25 claim-readiness audit.

Minimum diagnostic proxies for the first viable lane:

- effective measure:
  - thresholded support area `A(theta, t)` plus `C_max(t)`
- curvature or soft-mode:
  - discrete Laplacian proxy reported as RMS, max absolute value, and anchor-site value
- basin compatibility:
  - adjacency/compatibility table with declared status categories
- readback or flux:
  - signed net transfer across declared inlet/outlet sections or interface bands

Preferred first-wave realization:

- control/reference:
  - `cell-1`
- positive analogue:
  - `p26-spindle-transfer-mediation`
  - inspired by `grcv3-rich-v4-transfer-mediation-probe`
- suppressor/holdout:
  - `p26-spindle-center-coupling-blocked`
  - inspired by `grcv3-rich-v4-center-coupling-probe`

Deferred second wave:

- branch-ordered collapse analogue:
  - `p26-branch-ordered-collapse-probe`
  - inspired by `grcv3-rich-collapse-example`

Prototype/claim boundary:

- exploratory prototyping may stop at a `representation_development` or `artifact_incomplete` verdict;
- only lanes that pass into `representation_ready_for_claim_audit` should proceed to claim-readiness audit.

If this minimum lane cannot be produced, the correct outcome is not stronger claim language.
The correct outcome is a representation-development verdict plus explicit remediation on source, diagnostics, or artifacts.
