# Paper 26G - Claim Upgrade Seed Families for PDE-RC

Date: 2026-05-05
Updated: 2026-05-10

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
- `experiments/papers/26E-RetrospectiveAndPositioningForPDE-RCGeometry.md`
- `experiments/papers/26F-P20P24EvidenceAttachmentForDescriptorLocalizedPDEEvents.md`
- `experiments/papers/26G-Handoff.md`
- `experiments/papers/26G-Step33A-Cell4LikeControlSearchHistory.md`
- `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`

Possible subtitle:

**From One Stabilized Motif to Claim-Upgrade Candidate Families**

## Working Role of the Paper

Paper 26G began as the next bounded phase after 26F. It is now also the
results record for the first PDE-native claim-upgrade seed-family search.

26F closed the placeholder evidence-family gap, but the result remained non-promoting:

```text
candidate_event_evidence_non_promoting
```

with the concrete P20 blocker:

```text
p20_geometry_loading_window_brittleness
```

26G asks whether new PDE-native seed families can improve that state without changing:

- `simulation-v22-cuda.py`,
- Appendix-C event/action/split detectors,
- Paper-25 gates,
- grid/runtime envelope,
- runtime-active semantics,
- or the P26 descriptor/audit contracts.

The target is not to prove collapse, commitment, transfer, or formal spark.
The target is narrower:

```text
Can geometry-plus-loading seed families produce stronger, more robust, retained-negative-discriminated candidate evidence that is eligible for Paper-25 claim upgrade review?
```

## Implementation Status After Steps 29-J Through 33-G

The implemented 26G search produced a stronger result than the initial proposal expected. It did not prove collapse, spark, semantic transfer, or graph-equivalent cell behavior, but it did produce stable PDE-native alternatives to the legacy cell seeds and two transport-signal variants.

Stable cell-equivalent retained-control lineage:

- `30-AC` is the adopted cell-1-like retained control:
  - stable alias: `configs/landscapes/cell-1-stable.json`
  - source: `configs/landscapes/p26g-family-a10-pressure-lobe-circularized-cell1-control-30ac-v1.json`
  - full panel: `experiments/configs/p26g_step30_full_control30ac_robustness_summary_v1.json`
  - result: strict-zero control across all nine `-2.5%`, nominal, `+5%` perturbation/seed cases while preserving A10 positive-vs-holdout discrimination.
- `B6` is the adopted cell-2-like retained control:
  - stable alias: `configs/landscapes/cell-2-stable.json`
  - source: `configs/landscapes/p26g-step33b6-central-nucleus-three-organelle-baffles-control-v1.json`
  - summary: `experiments/configs/p26g_step33b_corrected_cell4_organelle_baffle_summary_v1.json`
  - result: central 30AC-like nucleus plus three low-contrast organelle baffles, strict-zero retained-control response over the full nine-run panel.
- `B8` is the adopted cell-3-like retained control:
  - stable alias: `configs/landscapes/cell-3-stable.json`
  - source: `configs/landscapes/p26g-step33b8-subthreshold-cell3-loop-channels-control-v1.json`
  - summary: `experiments/configs/p26g_step33c_cell3_loop_channel_upgrade_summary_v1.json`
  - audit: `experiments/configs/p26g_step33e_stable_cell_transport_structure_audit_summary_v1.json`
  - result: stable subthreshold loop-channel imprints with mean non-directed flux alignment, but no directed loop or active transport claim.
- `B10` is the adopted cell-4-like retained control:
  - stable alias: `configs/landscapes/cell-4-stable.json`
  - source: `configs/landscapes/p26g-step33b10-subthreshold-cell4-hub-branches-control-v1.json`
  - summary: `experiments/configs/p26g_step33d_cell4_routing_hub_upgrade_summary_v1.json`
  - audit: `experiments/configs/p26g_step33e_stable_cell_transport_structure_audit_summary_v1.json`
  - result: stable pressure-neutral hub and branch imprint with mixed partial branch-aligned relaxation, but no active routing claim.

Transport-signal lineage:

- `B17` is the strongest B8-derived channel-aligned signal:
  - stable-withtransit alias: `configs/landscapes/cell-3-stable-withtransit.json`
  - source: `configs/landscapes/p26g-step33b17-serial-east-south-bias-cell3-control-v1.json`
  - summary: `experiments/configs/p26g_step33f_b8_directed_transport_iteration_summary_v1.json`
  - result: zero Appendix-C leakage, robust channel alignment, and intended signed tail-flux sign on all three authored paths; still non-directed because max directional consistency is only `0.097223`.
- `B21` is the strongest B10-derived hub/branch rectifier signal:
  - stable-withtransit alias: `configs/landscapes/cell-4-stable-withtransit.json`
  - source: `configs/landscapes/p26g-step33b21-hub-pressure-rectifier-cell4-control-v1.json`
  - summary: `experiments/configs/p26g_step33g_b10_branch_alignment_iteration_summary_v1.json`
  - result: zero Appendix-C leakage and a strong localized hub-to-south branch-direction signal with max directional consistency `0.427087`; still not clean routed transport because branch signs are not role-consistent.

The 29-E through 29-J sequence remains important as the method record for positive-lane geometry/loading engineering. It showed that stable detector-legible behavior is not obtained by smooth interpolation alone. The successful A10/30AC chain emerged from co-tuning geometry, pressure relief, and mass placement under the fixed reflexive PDE loop. The promoted retained cell-equivalent, however, is `30-AC`, not 29-J by itself.

The current status of 26G is therefore:

```text
candidate_continuation_support_review_ready
pass_non_promoting
stable_cell_equivalent_lineage_available
transport_signal_lineage_available_non_directed
```

The key result is practical:

```text
PDE-RC can now engineer stable cell-like retained structures by functional geometry design,
and can induce localized transport-aligned signals,
but fixed-substrate PDE geometry still does not make graph-native semantic events first-class.
```

## 1. Starting State After 26F

The current best lane is the Step-19.2 stabilized spindle positive.
It has:

- stable baseline event/action/split discrimination,
- concrete P20-P24 evidence-family attachment,
- P20 partial diagnostic support,
- P22/P23/P24 non-promoting candidate or strong-candidate adapters,
- Step-10 positive lane audit `pass`,
- Step-11 positive lane audit `representation_ready_but_claim_unresolved`,
- Step-16 e2e `pass_non_promoting`.

Its remaining limitations are:

- only one positive motif family has been stabilized,
- perturbed runs show control leakage,
- P20 robustness is partial rather than claim-upgrade-grade,
- P21 remains fixed-scope out of scope,
- descriptor-localized evidence is still not source-authoritative event semantics.

The key lesson from 26F is:

```text
geometry support is necessary but not sufficient;
C0 mass must match the authored geometry support window.
```

26G treats that as a design requirement.

## 2. Non-Goals

26G does not:

- introduce a P26-specific event detector,
- tune Appendix-C thresholds to fit the new seeds,
- add flux terms or runtime-active semantic modes,
- import PyGRC graph semantics as PDE source authority,
- relax Paper-25 claim-language locks,
- claim semantic transfer, collapse, commitment, formal spark, or PyGRC-equivalent graph events by construction.

26G is a source-geometry and field-loading exploration paper.
It is not a detector paper and not a claim-promotion paper by itself.

## 3. Claim-Upgrade Hypothesis

The 26G hypothesis is:

```text
The after-26F non-promoting status may be caused partly by insufficient seed-family diversity and imperfect geometry/loading matching, not by a hard impossibility of PDE-RC candidate upgrade.
```

A stronger seed family should therefore improve three surfaces at once:

- baseline positive-vs-holdout event/action/split discrimination,
- P20 perturb/return robustness without control leakage,
- family-level repeatability across more than one geometry motif.

If this succeeds, the possible upgrade is still bounded.
The expected best first upgrade is:

```text
candidate_continuation_support_only
```

not collapse, commitment, semantic transfer, or formal spark.

## 4. Seed Family Requirements

Each 26G seed family must declare:

- family id,
- positive landscape spec,
- retained-negative holdout spec,
- control lane,
- descriptor sidecar or descriptor derivation rule,
- intended geometry/loading window,
- initialized `C0` mass policy,
- expected event/action/split signature,
- explicit non-claims,
- Paper-25 claim ceiling,
- replay command surface.

The family must preserve:

- `512x512`, `dx=0.1`, unless a separate envelope explicitly justifies another fixed grid,
- `simulation-v22-cuda.py`,
- same Appendix-C event/action/split gates as Step 19.2/26F,
- `v_guard` claim gate enabled,
- same-seed control/positive/holdout panel,
- at least three seeds per lane,
- retained-negative same-scope contrast.

## 5. Candidate Seed Families

26G should start with three bounded families.

### Family A - Stabilized Route-B Spindle Variant

Purpose:

- keep the successful Step-19.2 motif,
- reduce control leakage under amplitude perturbation,
- widen the geometry/loading window.

Design direction:

- maintain two-daughter support geometry,
- increase separatrix contrast without over-confining the positive lane,
- reduce background control activation by lowering diffuse support outside the authored route,
- calibrate initial `C0` mass to the middle of the observed `-2.5%` to `+5%` window.

Expected useful outcome:

- P20 improves from `partial_support` to `stronger_diagnostic_support` or `candidate_support`,
- no claim promotion unless Paper-25 audit agrees.

### Family B - Delayed-Gate Bifurcation Motif

Purpose:

- test whether detector-legible candidate continuation can arise from a different PDE-native topology, not just the spindle Route-B motif.

Design direction:

- one parent reservoir,
- two daughter basins,
- a soft central gate that opens only after support accumulates,
- retained negative with gate blocked or misaligned,
- loading tuned to avoid immediate overfill.

Expected useful outcome:

- independent family-level support for descriptor-localized candidate event evidence,
- evidence that the result is not single-motif overfitting.

### Family C - Guarded Transfer Corridor Motif

Purpose:

- test a PDE-native analogue of mediated transfer without importing graph transfer semantics.

Design direction:

- left and right reservoirs,
- narrow but robust corridor,
- lateral guard ridges,
- holdout with corridor geometrically present but loading-incompatible or guard-conflicted,
- mass window chosen so support moves through corridor without global smear.

Expected useful outcome:

- candidate transfer-window evidence remains non-promoting,
- stronger retained-negative contrast if corridor geometry/loading is well matched.

## 6. Evaluation Protocol

Each family runs in phases.

Phase 1: static source and loading review

- validate landscape specs,
- validate descriptor sidecars,
- compute initial effective support and geometry/loading summary,
- reject families whose `C0` loading is outside declared support windows before simulation.

Phase 2: baseline same-seed panel

- control / positive / holdout,
- seeds `2701`, `2702`, `2703` or a declared new seed triplet,
- `600` steps,
- fixed Appendix-C and Paper-25 gates.

Phase 3: P20 robustness panel

- amplitude-only perturbations around the declared loading center,
- at minimum `-2.5%`, `+5%`, and one family-specific stress point,
- require control leakage review.

Phase 4: P26 bridge/audit refresh

- attach P20/P22/P23/P24 family evidence,
- preserve P21 fixed-scope status unless an analysis-only sensitivity path exists,
- rerun Step-10, Step-11, and Step-16 for successful families.

## 7. Upgrade Criteria

A family is not upgrade-eligible unless all of these pass:

- positive beats holdout on event/action/split for all declared seeds at baseline,
- control remains zero or below declared leakage tolerance at baseline,
- retained-negative same-scope contrast is attached,
- P20 perturb/return does not reverse positive-vs-holdout discrimination,
- P20 perturb/return does not introduce material control leakage,
- P22/P23/P24 attachments remain scope-compatible,
- Step-10 positive lane audit passes,
- Step-11 does not identify descriptor overread or source-result smuggling,
- Step-16 e2e remains pass or pass-non-promoting with a strictly narrower blocker.

If these pass, the family may request Paper-25 review for:

```text
candidate_continuation_support_only
```

The family must still block:

- semantic transfer success,
- collapse,
- commitment,
- formal spark,
- graph-equivalent event semantics.

## 8. Failure Modes

26G fails usefully if:

- no new family beats the Step-19.2 spindle result,
- positive and holdout both activate under perturbation,
- control leakage persists across all families,
- geometry/loading windows are too narrow to be practically meaningful,
- a family only succeeds by becoming visually/structurally equivalent to the existing spindle motif,
- claim upgrade remains blocked by Paper-25 authority gates.

These outcomes still improve the project by mapping the boundary of fixed-substrate PDE expressivity.

## 9. Deliverables

Recommended first deliverables:

```text
experiments/configs/p26g_claim_upgrade_seed_family_inventory_v1.json
experiments/configs/p26g_claim_upgrade_family_a_routeb_stabilized_v1.json
experiments/configs/p26g_claim_upgrade_family_b_delayed_gate_v1.json
experiments/configs/p26g_claim_upgrade_family_c_guarded_corridor_v1.json
experiments/scripts/p26g_build_claim_upgrade_seed_families.py
experiments/scripts/p26g_run_claim_upgrade_campaign.py
experiments/scripts/p26g_summarize_claim_upgrade_campaign.py
experiments/configs/p26g_claim_upgrade_campaign_summary_v1.json
experiments/configs/p26g_claim_upgrade_audit_refresh_v1.json
```

The exact implementation may reuse existing Step-18/19/24 runners if that avoids new runtime machinery.

## 10. Expected Outcome

The expected outcome is not claim-ready collapse or transfer.

The expected outcome is one of:

- `no_upgrade_family_found`,
- `upgrade_family_candidate_non_promoting`,
- `candidate_continuation_support_review_ready`,
- `claim_upgrade_blocked_by_control_leakage`,
- `claim_upgrade_blocked_by_geometry_loading_brittleness`,
- `claim_upgrade_blocked_by_single_motif_dependence`.

The best realistic near-term result is:

```text
candidate_continuation_support_review_ready
```

That would mean:

- multiple PDE-native seed families produce stable candidate evidence,
- geometry/loading windows are not pathologically narrow,
- retained negatives remain discriminating,
- and P25 has a legitimate bounded upgrade question to answer.

It would still not mean semantic transfer, collapse, commitment, formal spark, or PyGRC-equivalent graph semantics.

## 11. Actual Outcome Through Step 33-G

The actual outcome is stronger than a single Family-A success and weaker than claim promotion.

26G produced:

- one clean Family-A perturb/return pass with A10 positive and 30AC retained control,
- a stable retained-control replacement for legacy cell-1,
- a stable cell-2-like organelle-baffle seed,
- a stable cell-3-like loop-channel-imprint seed,
- a stable cell-4-like hub-and-branch-imprint seed,
- one B8-derived transport-aligned seed (`B17`),
- one B10-derived hub/branch rectifier seed (`B21`).

The result upgrades the engineering position of PDE-RC:

```text
from: isolated spindle candidate plus fragile retained controls
to: a reusable stable-cell seed lineage with bounded transport-signal variants
```

It does not upgrade the semantic claim tier. The correct language remains:

```text
stable PDE-native geometry equivalents
descriptor-localized candidate evidence
transport-aligned or branch-rectifier signals
non-promoting with respect to collapse, spark, semantic transfer, and graph-equivalent routing
```

The most important lesson is that stable PDE-RC structures are engineered by roles, not by literal drawing:

- a nucleus needs an identity role plus pressure handling,
- a membrane needs containment without becoming a detector-legible separatrix,
- an organelle must act as a pressure baffle before it can act as a component,
- a channel can be a subthreshold relaxation imprint before it can be a transport claim,
- a hub must be pressure-neutral before branch routing can be tested.

This is why 26G is a results paper rather than only a seed proposal. It records the first stable PDE-native cell lineage produced by the P26/P25-controlled workflow.

## 12. Clean Closure Registry

The P26G result is now closed as a reusable, non-promoting seed lineage.

Discoverability and registry artifacts:

- stable aliases live next to the original cell seeds in `configs/landscapes/`,
- promoted alias manifest: `experiments/configs/p26g_promoted_stable_cell_alias_manifest_v1.json`,
- landscape catalog entry: `configs/landscapes/README.md`,
- policy bundle registration: `experiments/policies/p26/p26_policy_bundle_v1.json`,
- tutorial: `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`,
- detailed search history: `experiments/papers/26G-Step33A-Cell4LikeControlSearchHistory.md`.

Closure status:

```text
clean_closure_complete_non_promoting_with_stable_cell_aliases
```

The closure means downstream work can import `cell-X-stable` and `cell-X-stable-withtransit` directly without reconstructing the P26G search path. It does not change the claim boundary: the aliases are stable functional PDE geometries and bounded transit-signal variants, not semantic event proofs.
