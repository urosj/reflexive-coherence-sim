# Paper 26B - Rich Basin and Region Descriptors in PDE-RC

Date: 2026-05-04

Companion to:
- `experiments/papers/26-LandscapeRepresentationInPDE-RC.md`
- `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`
- `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`
- `experiments/papers/25D-ConservedIdentity-AuthorityOrderAndClaimPrecedence.md`
- `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`
- `experiments/papers/25G-ConservedIdentity-FixedSubstrateProjectionBoundary.md`
- `experiments/papers/25J-ConservedIdentity-CollapseAsCommitment-FormalizationNote.md`
- `experiments/papers/25M-ConservedIdentity-ClosureFunctional-PreSpec.md`
- `experiments/papers/25O-ConservedIdentity-CounterexamplePreservationLock.md`

External companion context:
- `PyGRC implementation/GRCL-V3-Vocabulary.md`
- `PyGRC implementation/GRCL-V3-ArtifactIndex.md`
- `PyGRC implementation/GRCL-9V3-Vocabulary.md`
- `PyGRC implementation/GRCL-V3-LoweringArchitectureDecision.md`
- `PyGRC implementation/PDE-ParameterFamilyBridge.md`
- `PyGRC docs/reference/LandscapeLanguage-ReferenceGuide.md`
- `PyGRC docs/reference/LandscapeCompiler-ReferenceGuide.md`
- `PyGRC docs/reference/Telemetry-ReferenceGuide.md`

Possible subtitle:

**Making PDE Basins Expressive Without Importing Graph Semantics**

## Working Role of the Paper

Paper 26 established the representation-adequacy contract.
Paper 26A operationalized that contract as sidecar schemas, diagnostics, artifact packages, and audits.

Paper 26B defines the next source-representation extension:

> versioned, PDE-native basin and region descriptors that let basins, interfaces, corridors, and confinement roles carry pre-run geometry-bearing meaning.

The paper exists because the current P26 implementation is still mostly a sidecar and diagnostic enrichment layer.
It can name lanes, attach diagnostics, preserve provenance, and block overclaiming.
It does not yet make PDE basins expressive in the stronger way that rich PyGRC nodes became expressive.

Paper 26B is not:
- a collapse closeout,
- a claim-readiness pass,
- a graph migration plan,
- a direct import of PyGRC node vocabulary,
- or a change to legacy `LandscapeSpec` defaults.

Paper 26B is:
- a source-ontology extension proposal,
- gated by Step 4A authorability,
- compiled only through explicit Step-6 opt-in,
- validated by Step-7/8 diagnostics and artifacts,
- and bounded by Paper-25 claim-language controls.

## 1. Motivation

The canonical P26 spindle landscapes now have concrete basin/ridge/valley source files, compile-side adequacy reports, runtime geometry diagnostics, and telemetry-backed event artifacts.
That is useful representation-development progress.

It still leaves a structural gap.

The current PDE-native source can say:
- there are basins,
- there are ridges,
- there are valleys,
- these primitives have placement, radius, amplitude, and compile policy.

It cannot yet say, as source truth:
- this basin is a reservoir rather than a routing core,
- this shell is a confinement boundary rather than a semantic target,
- this valley is an inlet, outlet, or guarded transport corridor,
- this interface is an upper clamp, lower clamp, weak saddle bridge, or separatrix sector,
- this region is intended to support east/west transport while constraining north/south leakage,
- this basin participates in a compatibility class or retained-negative role,
- this region carries an expected diagnostic anchor but not a solved event claim.

That missing layer is the PDE analogue of the PyGRC lesson that rich nodes became expressive only when their source-side geometry and role semantics were explicit enough for lowering, telemetry, and review to preserve them.

## 2. Boundary Rule

Rich descriptors are source-side construction intent.
They are not solved runtime facts.

Allowed descriptor statements:
- a region has a basin role,
- an interface has an attachment role,
- a corridor has a declared transport role,
- a basin has a qualitative curvature or confinement intent,
- a pair of basins has a declared compatibility relation,
- a region declares expected diagnostics and explicit non-claims.

Forbidden descriptor statements:
- a collapse happened,
- a spark happened,
- a transfer succeeded,
- a flux field is solved,
- a Hessian or gradient value is solved,
- a runtime event count is embedded,
- a basin assignment after evolution is predeclared as source truth.

This follows the Paper-26 source/evidence boundary:
- source descriptors are preconditions,
- compiler sidecars are provenance,
- expected diagnostics are expectations,
- telemetry and field dumps are evidence,
- reviewed artifacts and catalogs are summaries, not replacements for replay evidence.

## 3. Placement and Compatibility

The first implementation should use a sidecar schema:

```text
p26_rich_region_descriptor_v1
```

The sidecar should reference an existing `LandscapeSpec` by path, id, and hash.
It should not require a new `LandscapeSpec` version for legacy runs.

Recommended placement:
- sidecar first:
  - `experiments/configs/p26_rich_region_descriptor_<lane>_v1.json`
- optional later embedding:
  - `extensions.p26.rich_regions`

Compatibility rules:
- absent descriptor sidecar means legacy behavior,
- descriptor sidecars do not change compilation unless Step-6 adequacy opt-in requests them,
- runtime-active behavior remains default-off,
- legacy Paper-15 compiler/runtime commands must reproduce existing artifacts when P26B opt-in is absent.

## 4. Descriptor Model

The minimal source ontology has two primary records:

```text
basin_descriptor
region_role
```

Optional later records can add:

```text
interface_descriptor
transport_corridor_descriptor
compatibility_descriptor
```

The first version should avoid over-modeling.
If a concept can be expressed as a `region_role` attached to an existing basin, ridge, or valley, do that before adding a new source object.

## 4.1 Basin Descriptor

A `basin_descriptor` attaches source-side meaning to a basin-like region.

Minimum fields:
- `descriptor_id`
- `landscape_primitive_ref`
- `basin_role`
- `claim_relevance`
- `compatibility_class`
- `confinement_intent`
- `curvature_intent`
- `transport_affordances`
- `expected_diagnostics`
- `non_claims`

Suggested `basin_role` values:
- `control_reference`
- `reservoir`
- `routing_core`
- `support_shell`
- `guarded_sink`
- `candidate_target`
- `retained_negative_target`
- `branch_candidate`
- `boundary_context`

Allowed `confinement_intent` fields:
- `axis_roles`
- `open_axes`
- `constrained_axes`
- `support_bias`
- `barrier_bias`
- `qualitative_strength`

Allowed `curvature_intent` fields:
- `class`
- `weak_axis_role`
- `stable_axis_roles`
- `ordering`

Forbidden `curvature_intent` fields:
- explicit Hessian entries,
- explicit eigenvalues,
- solved gradient values,
- runtime soft-mode conclusions.

## 4.2 Region Role

A `region_role` attaches source-side meaning to a ridge, valley, interface sector, support shell, or named subregion.

Minimum fields:
- `role_id`
- `landscape_primitive_ref`
- `region_kind`
- `region_role`
- `attachment_refs`
- `transport_role`
- `interface_role`
- `expected_diagnostics`
- `non_claims`

Suggested `region_kind` values:
- `basin_sector`
- `ridge_sector`
- `valley_corridor`
- `interface_band`
- `support_shell`
- `saddle_bridge`
- `separatrix_band`

Suggested `region_role` values:
- `inlet`
- `outlet`
- `upper_clamp`
- `lower_clamp`
- `guarded_corridor`
- `weak_bridge`
- `separatrix`
- `pressure_boundary`
- `readback_anchor`
- `retained_negative_boundary`

## 4.3 Transport Corridor Descriptor

The spindle analogue needs to express asymmetric transport intent without declaring solved transfer.

A first-version corridor descriptor may include:
- `corridor_id`
- `source_region_ref`
- `target_region_ref`
- `corridor_role`
- `allowed_directionality`
- `permissive_axes`
- `constrained_axes`
- `attachment_mode`
- `expected_flux_diagnostics`
- `non_claims`

This can encode:
- east/west permissive support,
- north/south confinement,
- left inlet and right outlet roles,
- upper and lower clamp roles,
- spindle-core routing intent.

It must not encode:
- measured transfer,
- solved flux magnitude,
- event success,
- collapse or commitment.

## 4.4 Compatibility Descriptor

The descriptor layer should make basin compatibility explicit enough for audit.

Allowed fields:
- `compatibility_id`
- `source_basin_ref`
- `target_basin_ref`
- `compatibility_relation`
- `separating_region_refs`
- `expected_diagnostic_refs`
- `blocked_inference`

Suggested `compatibility_relation` values:
- `adjacent_only`
- `corridor_connected`
- `guarded_connection`
- `separatrix_separated`
- `retained_negative_block`
- `unknown_pending_diagnostics`

## 5. Authorability Gate

No descriptor class should be added merely because a runtime trace looked interesting.

Paper 26B requires Step 4A before descriptor promotion.

The authorability check must show:
- the distinction is pre-run and geometry-bearing,
- the existing basin/ridge/valley kernel cannot already author it honestly,
- the distinction is not only a runtime trace classification,
- there is a direct or explicitly versioned lowering path,
- the matched comparator changes exactly the intended semantic family.

For the first spindle target, the central authorability question is:

> Can the existing basin/ridge/valley representation author asymmetric mediation bias and guarded center-coupling differences without a richer basin/region descriptor?

If yes, descriptors remain optional documentation.
If no, Step 14 may open a source-gap path for descriptor implementation.

## 6. Lowering Obligations

The compiler must not silently ignore descriptors.

If a Step-6 adequacy opt-in requests rich descriptors, lowering must emit:
- descriptor ids,
- primitive refs,
- lowering status per descriptor,
- direct versus enriched lowering mode,
- unsupported descriptor warnings or fail-closed errors,
- expected diagnostic anchors,
- non-claim propagation,
- provenance linking descriptor records to compiled artifacts.

If `translation_mode=direct_translation`, unsupported descriptor semantics must fail closed.
If `translation_mode=explicit_enrichment`, the sidecar must record that the enriched output has lower semantic authority than direct source carriage.

## 7. Runtime and Artifact Obligations

Rich descriptors are not evidence by themselves.

A descriptor-supported lane must still produce:
- Step-7 geometry-bearing diagnostics,
- Step-8 event artifacts,
- retained-negative comparison evidence,
- Paper-25 fixed-substrate caution,
- Step-10 failure-mode audit,
- Step-11 claim-readiness audit.

Descriptor-specific diagnostics should include:
- effective support by descriptor region,
- flux/readback by corridor or interface role,
- curvature proxy by declared weak/stable axes,
- compatibility status for declared basin pairs,
- event windows linked to descriptor ids when events are claimed.

## 8. Paper-25 Envelope Requirement

The current canonical spindle `simulation-v22-cuda.py` envelope is adequate for P26 representation-development telemetry.
It is not adequate for Paper-25 commitment, collapse, spark, split, or semantic-transfer claims.

Any descriptor-supported claim lane must use a stronger runtime envelope:
- same-seed control/positive/holdout panel,
- seed-replicate panel,
- retained negative in the same declared claim scope,
- explicit closure-functional or ambiguity-to-selection proxy,
- replayable telemetry and field dumps,
- no upgrade from high-flux relaxation to semantic transfer without audit.

The descriptor layer may make stronger evidence easier to target.
It does not make stronger evidence exist.

## 9. First PDE Spindle Translation Targets

The first P26B descriptor target is the existing PDE-native spindle pair:
- `configs/landscapes/p26-spindle-transfer-mediation.json`
- `configs/landscapes/p26-spindle-center-coupling-blocked.json`

Positive descriptor target:
- left reservoir,
- right reservoir,
- spindle core,
- upper support shell,
- lower support shell,
- left inlet,
- right outlet,
- upper clamp,
- lower clamp,
- east/west permissive corridor,
- north/south confinement.

Holdout descriptor target:
- same source family where possible,
- explicit guarded center-coupling block,
- retained-negative boundary role,
- comparator linkage to the positive spindle descriptor set.

Control descriptor target:
- either no rich descriptor,
- or a conservative `control_reference` descriptor that carries no candidate-continuation semantics.

## 10. Acceptance Criteria

Paper 26B is implemented only when the repo contains:
- a versioned rich descriptor schema,
- a minimum valid fixture,
- canonical positive/holdout spindle descriptor fixtures,
- a Step-4A authorability record for the descriptor family,
- compiler support or fail-closed explicit non-support,
- descriptor-aware Step-6 compiled-field sidecar output,
- descriptor-aware Step-7 diagnostic linkage,
- Step-8 artifact linkage by descriptor id,
- Step-10 and Step-11 audit rules that keep descriptors as preconditions unless telemetry supports the claim.

Until then, the correct status is:

```text
rich_basin_source_ontology_defined_but_not_implemented
```

Initial implementation status:

```text
rich_basin_source_ontology_implemented_as_non_authoritative_opt_in_sidecar_with_runtime_and_audit_links
```

The initial Step-14 implementation provides the schema, fixtures, validator, opt-in compiler report, descriptor-aware compiled-field sidecars, Step-7 region-support proxies, Step-8 descriptor artifact links, and Step-10/11 audit gates.
The canonical descriptor fixtures remain `defined_not_authoritative` because the current matched Step-4A authorability record says the existing basin/ridge/valley surface already authors the spindle distinction.
Therefore descriptors currently enrich authoring and compiled adequacy reports, but they do not yet carry source-authoritative claim support.

## 11. Non-Claims

Paper 26B does not claim:
- existing spindle telemetry proves semantic transfer,
- existing high-flux windows prove continuation,
- descriptor names make basins into PyGRC nodes,
- source-side roles replace runtime evidence,
- rich descriptors authorize collapse or spark language by themselves.

The purpose is narrower and more useful:

> define the PDE-native source language required to make later basin phenomenology honestly authorable, lowerable, measurable, and auditable.
