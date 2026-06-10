# Paper 28 - Experience as Flux-Curvature Alignment in PDE-RC

Date: 2026-05-10

Subtitle:

```text
A bounded diagnostic program for measuring how a PDE coherence field uses, resists, and reshapes authored geometry.
```

Companion to:

- `papers/2025-11-ReflexiveCoherence.md`
- `papers/2025-11-RC-IdentityChoiceAbundance.md`
- `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`
- `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`
- `experiments/papers/26E-RetrospectiveAndPositioningForPDE-RCGeometry.md`
- `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`
- `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md`
- `experiments/papers/27-ReflexiveCoherenceObservabilityAndSeedProtocol.md`
- `experiments/papers/27B-RCExplorersFieldManual.md`
- `experiments/papers/27C-RCAgentOperationsCompanion.md`
- `experiments/papers/28A-ExperienceAsFluxCurvatureAlignment-ImplementationChecklist.md`
- `experiments/papers/28B-OperatorTensorTelemetryGapAndPlanForP28L4.md`
- `experiments/papers/28C-OperatorTensorTelemetryImplementationChecklistForP28L4.md`
- `experiments/papers/28-Handoff.md`

## 1. Role

Paper 28 is the first post-27 diagnostic program and is now closed as a bounded flux-curvature diagnostic ladder.

It asks how to begin measuring the `experience` side of Reflexive Coherence in a PDE substrate without overclaiming subjective experience, agency, collapse, or spark.

The answer established here is:

```text
In PDE-RC, flux-curvature alignment is measurable only as a bounded diagnostic ladder:
the measured relation between where coherence flux flows, which authored geometry it uses,
which curvature directions it follows, and which operator/readback tensor structures support that use.
```

This paper does not claim that a PDE field has subjective experience.

It defines a bounded diagnostic surface for asking whether a geometry is merely present or actually used by the field.

Final Step-46 result:

```text
PDE-RC artifacts contain measurable flux-curvature phenomena,
but they only become visible under geometry qualification, regional scoping,
active-null controls, and stage-specific tensor provenance.
```

Active-null controls are essential to this result. Shifted, empty, or weak local nulls can show that a signal is not purely mask-placement noise, but they are not enough to show that the selected region is special among other active field regions. The reportable optional layers in the final ladder depend on active nulls: same-run, non-overlapping, flux/readback-active regions that lack the qualifying geometry or fail the target gate.

Without active-null controls, Step 22 would have remained a promising local-null result rather than `L1r`; Step 45 could not have promoted `L2t`; and Step 42 would have remained a weaker operator-alignment prototype rather than a selected-region `L4rb` layer.

## Active Null Controls

Active null controls are one of the main methodological upgrades in Paper 28.

They solve a specific problem:

```text
distinguishing a signal that is specific to a qualified geometry
from a signal that merely appears where flux happens to be present.
```

### Problem With Shifted or Empty Nulls

Earlier P28 steps used shifted masks, same-area masks, and local null masks. These are useful first controls because they test whether a measured signal is purely a mask-placement artifact.

However, Step 22 exposed their limit. The selected targets, especially `east_organelle_pressure_baffle` and `east_organelle_moderate_membrane`, beat their paired local nulls strongly. But some paired nulls had little or no usable flux-Hessian support. That meant the target was partly being compared against an inert or weakly active region.

The conclusion was:

```text
beating a dead or weak null does not prove that the geometry is special;
it only proves that flux is not uniformly present everywhere.
```

That is not strong enough for a report-layer result.

### Definition

An active null is a control region that is active enough to be a meaningful competitor but lacks the target's qualifying geometry.

Construction requirements:

- same run, seed, source family, runtime envelope, snapshot cadence, boundary condition, and field state;
- non-zero usable flux/readback support;
- no overlap with the target region;
- comparable area or explicitly recorded area difference;
- failure of the relevant geometry qualification or target gate;
- same analyzer, same metric, same thresholds, and same tensor stage where applicable.

In practice, an active null for `east_organelle_pressure_baffle` may be a west or south organelle/baffle-like region from the same run that carries usable flux but fails the Step-21 geometry qualification or later target-layer gate.

### Why Active Nulls Are Harder

The shifted-null question is:

```text
does the target beat nearby empty or displaced space?
```

The active-null question is:

```text
does the target beat other active structures in the same runtime environment?
```

This is a stricter specificity test. If an envelope or field state makes all active regions align with flux, then the target should not beat the active null and the claim remains blocked.

For Paper 28, this distinction is decisive. The final selected-region layers are not just "real mask beats empty mask" results. They require the target to beat active competing regions.

### Step-24 Result

Step 24 retested the Step-22 true-L1 direction targets against active nulls:

```text
mean real flux-Hessian alignment:        0.7930
mean active-null flux-Hessian alignment: 0.6449
mean flux-Hessian delta:                +0.1481

wins at 0.05 margin: 19 / 24
wins at 0.10 margin: 16 / 24
wins at 0.15 margin: 14 / 24
wins at 0.20 margin: 11 / 24
```

The active nulls were not inert. They carried substantial flux-Hessian alignment. The effect shrank sharply from the Step-22 local-null result, but it survived.

That is why Step 24 supports:

```text
true_L1_direction_reduced_but_still_feasible_under_active_nulls
```

This is the basis for `L1r`. Without Step 24, `L1r` would not be formalized.

### Step-44 L2t Application

The same principle was later applied to the tensor-shape L2 return.

Step 44 tested selected east-organelle targets against active organelle/null competitors using the new 28C tensor telemetry. The promotable signal was not broad Hessian L2 and not semantic basin/ridge/saddle classing. It was specifically:

```text
L2t_readback_tensor_shape_selected_region
```

The target regions beat active nulls on `post_K_raw::rb_term` tensor-shape features:

```text
anisotropy contrast
nonflat fraction contrast
strength contrast
```

This supports a narrow selected-region tensor-shape diagnostic. It does not support semantic L2.

### Consequence

Active nulls allow the paper to make a stronger diagnostic statement:

```text
the selected geometry is not merely a passive container for flux,
and not merely located in a high-flux area;
it organizes or aligns flux/readback structure better than active competing regions
in the same runtime environment.
```

This remains a diagnostic statement. It does not promote subjective experience, agency, spark, collapse, semantic transfer, semantic L2, broad L3, or broad L4.

## 2. Theory Motivation

The 2025-11 RC formulation treats experience as a derived functional of coherence and flux. In that framing, experience is not a symbolic label. It is connected to the alignment between field motion, curvature, and closed-loop use of structure.

The relevant theoretical statement is:

```text
experience is a flux-curvature invariant of coherence,
not an externally attached memory or report.
```

Paper 26 established that PDE-RC is not the primary semantic substrate for graph-native RC events. PyGRC remains better for expressive event composition.

But PDE-RC is well suited to one specific explanatory task:

```text
showing what it means for a continuous field to inhabit a geometry.
```

That is the narrow purpose of Paper 28.

## 3. Core Distinction

Paper 26G showed that abstract source shapes are insufficient. Stable PDE-RC structures required functional geometry: membranes, buffers, reserve shoulders, nucleus-like anchors, pressure-damping regions, and co-tuned field loading.

Paper 28 asks a next question:

```text
Can we measure whether the field uses those functional structures?
```

The distinction is:

| Surface | Question | Example |
|---|---|---|
| Authored geometry | What structure was placed in the source? | nucleus, membrane, valley, shoulder |
| Runtime occupation | Where did coherence mass go? | support occupancy |
| Flux-curvature alignment | Did flow use or resist the structure? | first proxy: `J_C · grad C` alignment |
| Tension surface | Where did geometry and flow conflict? | misalignment, shear, leakage, sharp sign changes |
| Experience proxy | Which structures were repeatedly used under closed-loop evolution? | sustained regional alignment |

The experience proxy begins only at the third surface. A geometry that is visually present but not used by flux is not yet an experienced affordance in this diagnostic sense.

## 4. Minimum Diagnostic Proxy

The first proxy should be simple and computable from existing runtime artifacts.

Important naming note:

```text
The first metric is technically flux-gradient alignment.
Paper 28 treats it as the first computable flux-curvature proxy because `grad C`
is the available local affordance surface in existing PDE-RC artifacts.
Direct Hessian, metric, landscape-curvature, and closure-functional alignment are not part of L0;
they enter only through the curvature-aware ladder below when artifacts support them.
```

Pointwise alignment:

```text
alignment(x,t) = (J_C(x,t) · grad C(x,t)) / (|J_C(x,t)| |grad C(x,t)| + eps)
```

Regional use:

```text
E_use(region,t) = integral_region |J_C| |grad C| dx
```

Regional resonance:

```text
E_align(region,t) = flux-weighted mean_region alignment(x,t)
```

Regional tension:

```text
E_tension(region,t) = fraction_region where alignment(x,t) < 0
```

Temporal persistence:

```text
E_persist(region) = fraction of sampled steps where E_align remains above threshold and E_tension remains below threshold
```

Sanity companion:

```text
E_occupancy(region,t) = integral_region C dx
```

`E_occupancy` does not measure experience. It prevents misreading an unused or empty region as a meaningful low-alignment result.

Interpretation:

- high `E_use` with compatible-sign `E_align`: geometry is actively and compatibly used,
- high `E_use` with high `E_tension`: geometry is engaged but conflicted,
- low `E_use`: geometry is present but mostly unused,
- rising `E_tension` near a leakage or split surface: candidate mismatch,
- stable alignment across envelopes: candidate experienced affordance.

All thresholds must be declared before claim-bearing comparison.

Sign convention must be calibrated before interpreting positive or negative alignment. Depending on the simulator's flux convention, compatible support-preserving flow may align with `+grad C` or `-grad C`. A report must lock `compatible_alignment_sign` before cross-run comparison.

## 5. Curvature-Aware Metric Ladder

The name `flux-curvature alignment` should not collapse to Layer 0.

Paper 28 therefore uses a metric ladder.

### L0 - Flux-Gradient Alignment

```text
A_grad(x,t) = (J_C · grad C) / (|J_C| |grad C| + eps)
```

Status:

```text
minimum retrospective diagnostic
```

Purpose:

```text
Did flux follow the local slope/affordance surface of C?
```

### L1 - Flux-Principal-Curvature Alignment

Compute the Hessian of the coherence field:

```text
H_C(x,t) = Hess(C)(x,t)
```

Let:

```text
H_C e_i = lambda_i e_i
```

Then compare flux direction with principal curvature directions:

```text
A_principal_i(x,t) = ((J_C · e_i)^2) / (|J_C|^2 + eps)
```

Dominant curvature-direction alignment:

```text
A_curv_dir(x,t) = ((J_C · e_max)^2) / (|J_C|^2 + eps)
```

where `e_max` is the eigenvector associated with the largest absolute curvature eigenvalue.

Interpretation:

- high `A_curv_dir`: flux follows a principal curvature channel,
- low `A_curv_dir`: flux cuts across local curvature structure,
- high `|J_C|` with low `A_curv_dir`: candidate shear, bypass, or resistance.

### L2 - Flux Through Curvature Classes

Classify the local Hessian structure:

```text
hessian_shape_class(x,t):
  positive_definite  if lambda_1 > 0 and lambda_2 > 0
  negative_definite  if lambda_1 < 0 and lambda_2 < 0
  indefinite         if lambda_1 * lambda_2 < 0
  flat_or_weak       if max(|lambda_i|) < threshold
```

Curvature class names are Hessian-shape labels over `C`, not semantic basin claims.

Their semantic interpretation depends on the simulator's `C`/energy convention. A report must emit both the neutral Hessian class and any interpreted geometry class separately:

```json
{
  "hessian_shape_class": "positive_definite",
  "interpreted_geometry_class": "basin_like",
  "interpretation_basis": "calibrated_C_convention"
}
```

Then measure flux use by class:

```text
E_use_by_curvature_class(region,t,class) =
  integral_region_intersect_class |J_C| dx
```

and tension by class:

```text
E_tension_by_curvature_class(region,t,class) =
  fraction_region_intersect_class where A_grad has incompatible sign
```

Interpretation examples:

- corridor flux concentrated in saddle/valley-like classes supports bounded flux-channel use,
- boundary leakage through ridge-like classes supports boundary conflict,
- high whole-field flux with flat/weak curvature may indicate nonspecific substrate motion rather than authored-geometry use.

These interpretations are unavailable until the `C`/energy convention and Hessian stability status are calibrated.

### L1d - Structure-Tensor Direction Proxy

Step 13 showed that Hessian principal-curvature and curvature-class layers remain unstable on current artifacts, while the `gradC` structure-tensor orientation is much more stable.

Paper 28 therefore defines a bounded intermediate layer:

```text
L1d_structure_tensor_direction_proxy
```

This layer measures whether flux aligns with a stable local orientation/channel proxy:

```text
A_tensor_dir(x,t) =
  ((J_C(x,t) dot e_tensor(x,t))^2) / (|J_C(x,t)|^2 + eps)
```

where `e_tensor` is the dominant orientation of the smoothed `gradC` structure tensor.

Allowed interpretation:

```text
flux aligns with a stable local orientation/channel proxy
```

Blocked interpretation:

```text
flux aligns with Hessian principal curvature
flux follows basin/ridge/saddle curvature classes
```

L1d is curvature-adjacent, not full Hessian curvature. It may emit only when adjacent-scale tensor direction stability and anisotropy confidence pass, and regional interpretation still requires null-mask comparison.

Step 17 tested whether L1d can serve as a gate back toward true Hessian L1 direction by checking Hessian direction only inside L1d-certified regional masks. The result was exploratory only:

```text
L1_direction_region_only_exploratory
```

Some real regions pass the tensor-Hessian and flux-Hessian direction gates, especially organelle-baffle and mixed membrane-boundary regions. However, shifted same-area null masks pass more often overall. Therefore L1d remains the formal report rung, and true Hessian L1 direction is not promoted. The allowed interpretation is:

```text
some regions show exploratory agreement between stable orientation channels,
Hessian direction, and flux direction
```

The blocked interpretation remains:

```text
Paper 28 has recovered true Hessian principal-curvature alignment
```

Step 18 then localized this partial bridge signal rather than attempting promotion. The strongest targeted class was:

```text
organelle_baffle:
  real passes: 151
  shifted-null passes: 85
  real-over-null wins: 65
  mean flux-Hessian delta: +0.2239
```

Valley-corridor and membrane-boundary regions also showed positive flux-Hessian behavior, but with weaker or more mixed null separation. Across the targeted classes, average tensor-Hessian alignment deltas remained negative, so the result stays mechanism-exploratory:

```text
targeted_bridge_review_complete_no_l1_promotion
```

This means the Step-17/18 bridge identifies where future true-L1 work should focus, but it does not add a reportable Hessian L1 rung.

Step 19 retested the strongest candidate with stricter local nulls. The result remained mixed:

```text
targeted_organelle_bridge_mixed_local_nulls_no_l1_promotion
```

For organelle-baffle regions:

```text
real passes: 151
local-null passes: 99
real-over-local-null wins: 41
strict wins at 0.20 margin: 30
mean flux-Hessian delta: +0.1968
mean tensor-Hessian delta: -0.1411
```

This preserves `organelle_baffle` as the best target for any future true-L1 rerun. It also explains why promotion is still blocked: flux-Hessian improvement survives locally, but tensor-Hessian direction agreement does not yet beat local nulls cleanly enough.

Step 20 then tested whether a small high-cadence `512x512` readback rerun could resolve this. It did not:

```text
targeted_readback_mixed_no_l1_promotion
```

For the targeted probe:

```text
organelle_baffle:
  real passes: 8
  local-null passes: 3
  real-over-local-null wins: 2
  mean flux-Hessian delta: +0.3372
  mean tensor-Hessian delta: -0.0599

valley_corridor:
  real passes: 6
  local-null passes: 0
  real-over-local-null wins: 0
  mean flux-Hessian delta: +0.6586
  mean tensor-Hessian delta: -0.1660
```

This is an important boundary result. Higher-cadence readback strengthens the sense that flux-Hessian alignment is present in target regions, but it does not solve the tensor-Hessian bridge. Therefore true Hessian L1 remains unpromoted under the current bridge policy.

Step 21 then changed the order of the test. Instead of asking whether flux alignment could rescue an unstable curvature interpretation, it searched for Hessian-stable geometry first, before applying any flux-alignment gate:

```text
hessian_stable_targets_found_true_L1_test_ready
```

The search covered `2519` region/artifact pairs across existing Step-7, Step-12, and Step-20 artifacts. It found `119` real geometry passes and `99` real-over-local-null geometry wins. The strongest target class was `organelle_baffle`, with `59` real passes, `55` geometry wins, and mean tensor-Hessian delta `+0.1936`.

The best specific targets were:

```text
east_organelle_pressure_baffle:
  pairs: 73
  real passes: 24
  local-null passes: 0
  real-over-local-null geometry wins: 23
  mean tensor-Hessian delta: +0.1969
  mean Hessian-stability delta: +0.1565

east_organelle_internal_damping_pocket:
  pairs: 73
  real passes: 22
  local-null passes: 0
  real-over-local-null geometry wins: 22
  mean tensor-Hessian delta: +0.1638
  mean Hessian-stability delta: +0.1962
```

This does not promote true Hessian L1, because Step 21 is intentionally geometry-first and no-flux. It does, however, revise the continuation path: true-L1 testing should no longer be run over broad semantic regions first. It should be run only over geometry-qualified targets such as the east-organelle pressure and damping regions in the P26H cell-3/cell-4 stable-with-transit strata.

Step 22 applied that restricted test. It evaluated flux-Hessian alignment only inside the Step-21 primary geometry-qualified targets and carried the geometry qualification into every row:

```text
true_L1_direction_feasible_in_geometry_qualified_regions
```

The primary-scope test covered `72` real/local-null pairs, of which `36` passed the Step-21 geometry qualification. Inside those `36` qualified pairs:

```text
wins at 0.05 margin: 30 / 36
wins at 0.10 margin: 30 / 36
wins at 0.15 margin: 28 / 36
wins at 0.20 margin: 27 / 36
mean flux-Hessian delta: +0.5481
mean real flux-Hessian alignment: 0.7168
mean local-null flux-Hessian alignment: 0.1687
```

The strongest region-level results were:

```text
east_organelle_pressure_baffle:
  wins at 0.20 margin: 12 / 12
  mean flux-Hessian delta: +0.8146

east_organelle_moderate_membrane:
  wins at 0.20 margin: 12 / 12
  mean flux-Hessian delta: +0.7713

east_organelle_internal_damping_pocket:
  wins at 0.05 margin: 6 / 12
  wins at 0.20 margin: 3 / 12
  mean flux-Hessian delta: +0.0583
```

This is the first P28 result that supports bounded true-L1 direction feasibility. The wording must stay narrow. The result is regional, selected-target-only, and direction-only:

```text
In Step-21 geometry-qualified east-organelle pressure/membrane targets,
flux aligns with the certified Hessian direction better than paired local nulls.
```

The scientific lesson is that true L1 did not emerge from broad semantic masks. It became feasible only after the geometry itself was first certified as Hessian-stable. The correct order is now:

```text
1. qualify Hessian-stable geometry;
2. test flux-Hessian alignment inside those regions;
3. compare against paired local nulls;
4. keep the claim regional and direction-only.
```

It still does not license Hessian curvature-class claims, basin/ridge/saddle semantics, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics. It also does not convert L1d into a global true-L1 layer. The internal damping pocket remains mixed, and the strongest two targets partly win because their paired local nulls have no usable flux-Hessian support.

There is also a persistence caveat. The mean persistence at the `0.05` flux-Hessian margin is only `0.1656`. So Step 22 supports regional true-L1 direction feasibility, not persistent experience-like flux-curvature use. The updated ladder is:

```text
L0:
  reportable flux-gradient diagnostic

L1d:
  reportable structure-tensor direction proxy

true L1 direction:
  feasible regionally in selected geometry-qualified targets

L2:
  still blocked; no curvature classes

L3:
  not yet established; persistence and curvature-update remain open

L4:
  not yet attempted; requires operator/geometry provenance
```

Step 23 freezes this result and makes the continuation decision:

```text
regional_true_L1_direction_feasibility_supported_in_selected_geometry_qualified_targets
```

The promoted regional candidates are:

```text
east_organelle_pressure_baffle
east_organelle_moderate_membrane
```

The mixed/non-promoted candidate is:

```text
east_organelle_internal_damping_pocket
```

The formalization decision is conservative:

```text
active_null_replication_before_schema_formalization
```

The reason is that the strongest Step-22 wins partly rely on paired local nulls with no usable flux-Hessian support. Before adding a formal true-L1 report layer, Paper 28 should test the same selected targets against active local nulls that carry comparable flux/readback support but lack the geometry-qualified Hessian direction.

Step 24 performs that active-null replication:

```text
true_L1_direction_reduced_but_still_feasible_under_active_nulls
```

The active nulls are not empty masks. They are same-run, non-overlapping, failed-geometry regions with usable flux-Hessian support. Under this harder comparison:

```text
active nulls available: 24 / 24
wins at 0.05 margin: 19 / 24
wins at 0.10 margin: 16 / 24
wins at 0.15 margin: 14 / 24
wins at 0.20 margin: 11 / 24
mean flux-Hessian delta: +0.1481
mean real flux-Hessian alignment: 0.7930
mean active-null flux-Hessian alignment: 0.6449
```

By region:

```text
east_organelle_pressure_baffle:
  wins at 0.05 margin: 11 / 12
  wins at 0.15 margin: 7 / 12
  wins at 0.20 margin: 7 / 12
  mean flux-Hessian delta: +0.1707

east_organelle_moderate_membrane:
  wins at 0.05 margin: 8 / 12
  wins at 0.15 margin: 7 / 12
  wins at 0.20 margin: 4 / 12
  mean flux-Hessian delta: +0.1254
```

This changes the confidence level. Step 24 shows that active nulls substantially reduce the Step-22 effect, but they do not erase it. The selected-region true-L1 direction result is therefore stronger than a shifted-empty-null artifact, but still not global true L1 and still not L2 curvature semantics.

Step 25 formalizes this result as a deliberately narrow optional report layer:

```text
L1r_true_hessian_direction_geometry_qualified_region
```

The `r` marks the layer as regional. It is not the same as global true L1. It may emit only when a region carries:

```text
Step-21 geometry qualification
Step-22 selected-region flux-Hessian feasibility
Step-24 active-null replication
selected_region_direction_only claim scope
```

An emitted `L1r` record must include geometry-qualification provenance, active-null replication provenance, the target region id, source stratum, envelope, real and active-null flux-Hessian alignment, flux-Hessian delta, and strict-margin wins. Missing active-null provenance blocks emission.

Step 26 adds the first emitted L1r example report:

```text
experiments/configs/p28_flux_curvature_experience_report_l1r_example_v1.json
```

The example emits L1r only for `east_organelle_pressure_baffle` in `p26h_stage_b_envelope_replicate::cell_3_stable_withtransit` under `E1_p21e_dt_drop_adaptive_homeostat_i3`. Its readback is:

```text
real flux-Hessian alignment:        0.7633
active-null flux-Hessian alignment: 0.5593
flux-Hessian delta:                +0.2040
```

Global true L1 remains unavailable in this report, and L2 curvature classes remain unavailable. The example exists to make the optional L1r contract executable, not to broaden the claim scope.

Before any L2 work, P28 should close L1r explicitly: L1r is selected-region, geometry-qualified, active-null-replicated, Hessian-direction-only, and diagnostic-only. It is not global true L1, L2 curvature classing, basin/ridge/saddle semantics, leakage/transit proof, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.

Step 27 performs that closeout:

```text
L1r_selected_region_true_hessian_direction_closed
```

The closeout freezes allowed L1r language to:

```text
selected-region L1r direction readback
geometry-qualified regional true-Hessian-direction feasibility
active-null-replicated regional flux-Hessian alignment
```

It also blocks the corresponding overreads:

```text
global true L1
L2 curvature classing
basin/ridge/saddle semantics
leakage/transit proof
experience, agency, spark, collapse, transfer, or PyGRC-equivalent events
```

The next L2 attempt, if pursued, must therefore be neutral-class feasibility only inside L1r-qualified regions. It must begin with neutral Hessian-shape labels such as `positive_definite`, `negative_definite`, `indefinite`, `flat_or_weak`, and `ill_conditioned`, not semantic basin/ridge/saddle names.

Step 28 then tests whether L1r generalizes enough to become a broader region-class or global true-L1 layer. It does not:

```text
L1r_selected_region_only_global_L1_still_blocked
```

The active-null-replicated evidence covers `24` rows, `2` selected region ids, `2` region classes, `2` source families, and `3` seeds, with `14 / 24` wins at the `0.15` margin and mean flux-Hessian delta `+0.1481`. This remains enough for selected-region L1r, but not enough for a region-class `L1c` layer because each represented class has only one active-null-replicated region id and strict-margin support remains below the promotion threshold. Global true L1 remains blocked.

The current P28 ladder is therefore:

```text
L0:
  reportable flux-gradient diagnostic

L1d:
  reportable structure-tensor direction proxy

L1r:
  optional selected-region true-Hessian-direction layer,
  geometry-qualified and active-null-replicated

L1c:
  not promoted; region-class generalization failed

global true L1:
  still not emitted

L2:
  still blocked; no curvature classes
```

Step 29 tests the first neutral L2 path on the L1r-qualified regions. It keeps semantic names blocked and only uses neutral Hessian-shape labels:

```text
positive_definite
negative_definite
indefinite
flat_or_weak
ill_conditioned
```

The result is:

```text
neutral_L2_exploratory_in_L1r_regions
```

All `24 / 24` real L1r target rows have a stable neutral class, and all are dominated by `indefinite`. However, active nulls are also stable in `20 / 24` rows and share the same neutral class in `22 / 24` rows. Real targets beat active nulls on the neutral-class gate only `4 / 24` times, with mean adjacent class-agreement delta `-0.0109`. Therefore Step 29 does not promote L2. The honest interpretation is that L1r regions are Hessian-shape legible, but the neutral class is not specific enough against active nulls to become a reportable L2 layer.

Step 30 then asks the narrower question implied by Step 29: if both real targets and active nulls usually share the same neutral `indefinite` class, do the real L1r targets differ within that class?

```text
indefinite_refinement_exploratory_partial_signal
```

The refinement remains neutral and tests only within-class features:

```text
indefinite fraction
Hessian direction stability
Hessian anisotropy
eigenvalue balance
curvature strength
flux-Hessian alignment conditioned on indefinite pixels
```

The result is stronger than the coarse Step-29 class gate, but still not promotable:

```text
rows tested: 24
real stable count: 24 / 24
active-null stable count: 15 / 24
real beats active null: 10 / 24
mean direction-stability delta: +0.1438
mean anisotropy delta: +0.0243
mean flux-Hessian indefinite delta: +0.2555
```

By region, the pressure baffle remains the stronger target:

```text
east_organelle_pressure_baffle:
  real-over-active-null wins: 6 / 12
  mean flux-Hessian indefinite delta: +0.3301
  mean real direction stability: 0.9826
  mean real anisotropy: 0.8552
  mean real flux-Hessian indefinite alignment: 0.9048

east_organelle_moderate_membrane:
  real-over-active-null wins: 4 / 12
  mean flux-Hessian indefinite delta: +0.1809
  mean real direction stability: 0.9570
  mean real anisotropy: 0.8223
  mean real flux-Hessian indefinite alignment: 0.7632
```

Step 30 therefore improves the mechanism story without changing the claim boundary. L1r does not work because selected regions have a unique neutral curvature class. It works inside a shared `indefinite` regime where selected real targets have stronger directional stability, anisotropy, and flux-Hessian indefinite alignment than many active nulls. But the separation is partial, not decisive. L2 remains exploratory, semantic basin/ridge/saddle naming remains blocked, and no event or experience claim is promoted.

Step 31 closes the current state by making the implicit structure explicit:

```text
flux_curvature_classification_ladder_closed_current_state
```

Paper 28 is now best understood as a classification ladder for measured flux-curvature properties. It does not classify experience directly. It classifies bounded readback relations between flux, gradient, orientation, Hessian direction, and neutral curvature structure:

```text
L0:
  reportable flux-gradient use

L1d:
  reportable structure-tensor direction proxy

L1r:
  selected-region, geometry-qualified, active-null-replicated true Hessian-direction

L2-neutral:
  stable but non-discriminating; exploratory

L2-indefinite-refined:
  exploratory partial within-class signal, strongest in pressure-baffle

L2-semantic:
  blocked
```

This reframing matters because it prevents two overreads. First, the ladder is not a scalar ranking of geometry quality. Each rung classifies a different measured relation. Second, the ladder is not an experience detector. It is an experience-adjacent measurement system that may support later bounded language only if temporal and governance gates also pass.

The Step-31 closeout keeps `L1r` as the highest bounded curvature-direction layer currently formalized. It keeps `L2-neutral` and `L2-indefinite-refined` exploratory, and keeps semantic basin/ridge/saddle labels blocked. If P28 continues, the next useful question is temporal rather than another static L2 refinement:

```text
Step 32 - L3 Curvature-Update Classification Feasibility
```

The L3 question should be classification-only:

```text
Does flux use precede curvature reinforcement, erosion, or no-change in selected L1r regions compared with active nulls?
```

Step 32 runs that feasibility test using regional mean `|J_C|` as flux use and the Hessian Frobenius norm as the curvature scalar. It compares the selected L1r regions against their active nulls and asks whether the temporal relation can be classified as reinforcement, erosion, or no-change:

```text
L3_mixed_update_positive_correlation_signal_no_class_promotion
```

The result is not blank. Real selected L1r regions show stronger positive flux-to-curvature-update correlation than active nulls:

```text
rows tested: 24
failures: 0
mean real update correlation: +0.4255
mean active-null update correlation: +0.1747
mean update-correlation delta: +0.2508
```

By region:

```text
east_organelle_pressure_baffle:
  mean real update correlation: +0.4786
  mean active-null delta: +0.3026

east_organelle_moderate_membrane:
  mean real update correlation: +0.3725
  mean active-null delta: +0.1991
```

However, the declared classifier does not emit an L3 class:

```text
real update classes: mixed = 24 / 24
active-null update classes: mixed = 24 / 24
reportable L3 classes: 0 / 24
real beats active null under L3 class gate: 0 / 24
```

This is the correct boundary. Step 32 supports a positive temporal correlation signal, especially in pressure-baffle, but it does not support clean reinforcement, erosion, or no-change classification. L3 therefore remains exploratory/unpromoted. The ladder now has evidence that selected L1r regions may couple flux use to later curvature change more strongly than active nulls, but not yet in a class-stable way.

Step 33 separates that mixed L3 result into two questions:

```text
L3a:
  real-vs-active-null update-correlation advantage

L3b:
  reinforcement / erosion / no-change class emission
```

It then tests whether the L3a signal replicates across update windows (`dt=1`, `dt=2`, `dt=3`) and curvature scalars:

```text
hessian_frobenius
max_abs_eigenvalue
hessian_anisotropy
direction_stability
```

The result is:

```text
L3a_update_correlation_exploratory_partial_replication
```

Overall:

```text
rows tested: 24
failures: 0
scalar-window correlations: 288
replicated rows: 11 / 24
correlation wins: 139 / 288
mean correlation delta: +0.1356
```

The region split is balanced rather than decisive:

```text
east_organelle_moderate_membrane:
  replicated rows: 6 / 12
  correlation wins: 68 / 144
  mean correlation delta: +0.1419

east_organelle_pressure_baffle:
  replicated rows: 5 / 12
  correlation wins: 71 / 144
  mean correlation delta: +0.1294
```

The stronger separation is by source and envelope:

```text
cell_4_stable_withtransit:
  replicated rows: 8 / 12
  mean correlation delta: +0.2607

cell_3_stable_withtransit:
  replicated rows: 3 / 12
  mean correlation delta: +0.0106

E1_p21e_dt_drop_adaptive_homeostat_i3:
  replicated rows: 7 / 12
  mean correlation delta: +0.2657

E2_adaptive_i3_homeostat_off:
  replicated rows: 4 / 12
  mean correlation delta: +0.0056
```

The scalar pattern is also informative. Direction-stability, Hessian Frobenius norm, and max absolute eigenvalue carry the positive signal across windows. Hessian anisotropy is negative on average, so it should not be used as a promoting scalar in the current L3a path.

Step 33 therefore improves the temporal picture but does not promote L3. The L3a update-correlation advantage partially replicates, especially in `cell_4_stable_withtransit` and E1 adaptive/homeostatic strata. It is not broad enough for a report layer. L3b reinforcement/erosion/no-change remains blocked.

Step 34 tests that concentrated signal directly. It restricts the scope to the predeclared positive stratum:

```text
source family:
  p26h_stage_b_envelope_replicate::cell_4_stable_withtransit

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3
```

It also removes the scalar that Step 33 showed was counterproductive:

```text
accepted scalars:
  direction_stability
  hessian_frobenius
  max_abs_eigenvalue

excluded scalar:
  hessian_anisotropy
```

The result is a narrow positive:

```text
L3a_targeted_update_correlation_cell4_E1_confirmed
```

Within that targeted stratum:

```text
rows tested: 6
rows passing targeted L3a gate: 6 / 6
accepted scalar-window correlations: 54
accepted scalar-window wins: 54 / 54
mean correlation delta: +0.6967
mean real correlation: +0.4381
mean active-null correlation: -0.2586
```

Both selected regions pass:

```text
east_organelle_pressure_baffle:
  rows passing: 3 / 3
  accepted wins: 27 / 27
  mean correlation delta: +0.7320

east_organelle_moderate_membrane:
  rows passing: 3 / 3
  accepted wins: 27 / 27
  mean correlation delta: +0.6615
```

All accepted scalar-window combinations pass. The strongest mean deltas come from direction-stability update, especially `dt=2` (`+1.0306`) and `dt=1` (`+0.9400`). Hessian Frobenius and max absolute eigenvalue also remain positive across all windows.

This is the first P28 result that supports a narrow temporal report-layer candidate:

```text
L3a_targeted_update_correlation_cell4_E1
```

The scope is intentionally narrow. It is not general L3a, not L3b reinforcement/erosion/no-change, and not an experience or event claim. It says only that in the selected cell-4/E1 stratum, real L1r regions show a replicated update-correlation advantage over active nulls across accepted curvature scalars and update windows.

This also exposes a useful asymmetry in the ladder. After Step 34, L2 is the weakest rung: neutral classing is stable but non-discriminating, within-`indefinite` refinement is only partial, and semantic curvature labels remain blocked. The L3 path became stronger only after narrowing to the cell-4/E1 stratum and excluding non-promoting features. A later L2 return should use the same discipline: re-test L2 only inside the strongest confirmed stratum, preserve active-null comparison, refine neutral features before semantic naming, and keep basin/ridge/saddle labels blocked unless a separate convention and semantic gate passes.

Step 35 formalizes the Step-34 targeted result as an optional report layer:

```text
L3a_targeted_update_correlation_cell4_E1
```

This layer is unavailable by default. It may emit only when the report carries Step-34 confirmation provenance and preserves the exact tested scope:

```text
source family:
  p26h_stage_b_envelope_replicate::cell_4_stable_withtransit

envelope:
  E1_p21e_dt_drop_adaptive_homeostat_i3

accepted scalars:
  direction_stability
  hessian_frobenius
  max_abs_eigenvalue

update windows:
  dt=1, dt=2, dt=3

claim scope:
  targeted_update_correlation_cell4_E1_only
```

The emitted fields must include the Step-34 confirmation reference, target region id, accepted scalar set, update windows, correlation counts, win counts, real and active-null mean correlations, and mean correlation delta. Any broader L3a use remains unavailable or blocked.

Step 35 also locks two explicit blocked claims:

```text
general_l3a_from_targeted_l3a
l3b_reinforcement_erosion_no_change_from_l3a
```

This is a report-contract formalization, not a new simulation result. It makes the narrow L3a result reconstructable while preserving the boundary that P28 has not yet emitted general L3a, L3b reinforcement/erosion/no-change classes, L2 semantic classes, or any experience/event claim.

### L3 - Flux-Curvature Update

Layer 3 asks whether use leaves a geometric trace.

Curvature scalar options:

```text
kappa_F(x,t) = ||Hess(C)(x,t)||_F
kappa_trace(x,t) = trace(Hess(C)(x,t))
kappa_det(x,t) = det(Hess(C)(x,t))
kappa_max_abs(x,t) = max_i |lambda_i|
```

Regional reinforcement proxy:

```text
E_curv_reinforce(region) =
  corr_t(E_use(region,t), mean_region kappa_F(t + delta_t) - mean_region kappa_F(t))
```

Interpretation:

- flux followed by increased curvature: candidate reinforcement,
- flux followed by decreased curvature: candidate erosion, relaxation, or leakage,
- flux with no curvature change: transient use without detected reshaping.

L3 is optional. It requires sufficient snapshot cadence and stable Hessian estimates.

### L4 - Flux-Induced-Geometry Alignment

Layer 4 is optional and only available if runtime/operator provenance supports it.

A minimal proxy for the induced coherence tensor is:

```text
K_proxy = lambda C I + xi grad C grad C^T + zeta J_C J_C^T
```

Then:

```text
A_K(x,t) = (J_C^T K_proxy J_C) / (|J_C|^2 ||K_proxy|| + eps)
```

Interpretation:

- high `A_K`: flux is aligned with the induced coherence-geometry proxy,
- low `A_K`: flux is not well explained by the available induced-geometry proxy.

L4 must be marked unavailable unless the coefficients, operator conventions, and required runtime fields are provenance-safe.

Step 36 performs the first L4 feasibility inventory:

```text
L4_blocked_current_artifacts_operator_tensor_provenance_missing
```

This is not an empirical negative L4 result. It is a provenance boundary. The v22 runtime contains the operator construction and scalar diagnostics needed to understand the operator regime, but current persisted field dumps do not preserve the tensor components required for reportable flux-induced-geometry alignment.

Existing field dumps support the lower rungs:

```text
L0:
  stored flux, gradient, and C fields

L1d:
  structure-tensor direction from stored fields

L1r:
  selected-region Hessian direction after geometry qualification

L3a:
  targeted update-correlation over accepted curvature scalars
```

For L4, the existing stored operator proxies are only scalar or trace-like:

```text
post_K_raw__T_grad_trace_field
post_K_raw__T_rb_trace_field
post_g_postblend__G_frob_field
operator_detK / condK / detg scalar diagnostics
```

These are useful as operator-magnitude context, but they do not preserve tensor orientation or off-diagonal structure. They cannot support:

```text
J_C^T K J_C
```

without guessing the missing tensor components.

The missing fields include:

```text
K_xx, K_xy, K_yy
g_xx, g_xy, g_yy
inverse metric components if used
I_sum or an explicit identity-term unavailable declaration
component-level readback / gradient / identity tensor terms
```

Therefore P28 could not emit L4 from trace-only proxies. This led to the Paper-28B/28C tensor telemetry branch rather than an L4 claim from incomplete artifacts. Higher-cadence L3a/L3b telemetry remains deferred as a later evidence-quality upgrade; it was not required to make the L4 provenance decision.

### Step 37-46 - Final Flux-Curvature Diagnostic Ladder Closeout

Steps 37-46 reopen the L4 path through the Paper-28B/28C tensor telemetry branch, test operator-tensor readback, return to L2 with the new tensor evidence, and close the paper.

The final closeout verdict is:

```text
P28_flux_curvature_diagnostic_ladder_final_closeout
```

The central result is not that PDE-RC proves experience. It is:

```text
Flux-curvature relations are observable in PDE-RC,
provided they are treated as a bounded diagnostic ladder rather than a single scalar metric.
```

The active-null result is part of that central result, not an auxiliary check. Paper 28 only treats a regional signal as promotable when the selected region beats active comparison regions that still carry meaningful flux/readback activity. This prevents the common false positive where a target beats an empty or inert null simply because the null has no comparable field use.

The final ladder is:

```text
L0:
  reportable flux-gradient geometry-use diagnostic

L1d:
  reportable structure-tensor direction proxy

L1r:
  optional selected-region true Hessian-direction layer,
  geometry-qualified and active-null-replicated

L2t:
  optional selected-region readback-tensor shape layer over post_K_raw::rb_term

L3a:
  optional targeted update-correlation layer for cell_4_stable_withtransit / E1 only

L4rb:
  optional selected-region readback-term operator-direction layer
```

Active-null dependency:

```text
L1r:
  requires active-null replication after geometry qualification

L2t:
  requires readback-tensor shape contrast against active organelle/null regions

L3a:
  requires real-vs-active-null update-correlation advantage in the targeted cell-4/E1 stratum

L4rb:
  requires selected-region operator-direction contrast against active/null comparators
```

This is why the final ladder is not merely a sequence of metrics. It is a controlled comparison ladder. The controls must be active enough to make a win meaningful.

The closed or blocked layers are:

```text
semantic L2 basin/ridge/saddle classes:
  blocked

L3b reinforcement/erosion/no-change classes:
  blocked

broad L4 induced-geometry alignment:
  blocked

post_g_postblend alignment:
  blocked

subjective experience / agency / semantic transfer / spark / collapse:
  blocked
```

The operator-tensor continuation established that `post_K_raw` and `post_g_postblend` are not interchangeable. The useful L4 signal is stage-specific:

```text
L4rb_readback_term_direction_selected_region
```

It emits only for selected regions and only for the `post_K_raw::rb_term` tensor contribution. It does not claim final induced-metric alignment.

The L2 return established a similarly narrow tensor-assisted result:

```text
L2t_readback_tensor_shape_selected_region
```

This is not Hessian semantic L2. It is a selected-region readback-tensor shape refinement using `post_K_raw::rb_term` anisotropy, nonflat fraction, and strength contrasts against active nulls.

Paper 28 therefore closes with a real but bounded result:

```text
PDE-RC does expose measurable flux-curvature/operator-direction structure,
but the evidence is regional, tensor-stage-specific, and diagnostic-only.
```

Implementation target:

```text
L0-L2 where artifacts support Hessian reconstruction.
L3 only when cadence supports temporal curvature differences.
L4 only when induced geometry/operator fields are reconstructable.
Missing higher layers downgrade to unavailable, not failed.
```

Step 46 extends this target with the validated optional selected-region layers `L2t` and `L4rb`.

## 6. Retrospective Artifact Targets

Paper 28 began retrospectively before adding scoped tensor telemetry for the L4/L2t continuation.

Initial targets:

- `cell-1-stable` / `30AC`,
- `cell-3-stable-withtransit` / `B17`,
- `cell-4-stable-withtransit` / `B21`,
- A10 positive family,
- one or more rejected/leaky historical controls from the 30* search,
- one or more pre-A10 positive families such as A9 when artifacts are available.

Reason:

```text
Existing 26G/26H artifacts already contain a rich contrast set:
stable, transit-bearing, leaky, underloaded, overloaded, and envelope-stressed geometries.
```

The first question is not whether the proxy can certify experience. The first question is whether it discriminates known functional geometry outcomes.

## 7. Retrospective Comparisons

The retrospective analysis asked:

1. Does `30AC` show lower destructive tension than failed retained-control candidates?
2. Do B17/B21 show localized corridor or transport-region use compared to B8/B10?
3. Does A10 show improved alignment/tension behavior over A9 in the positive lane?
4. Does the 26H adaptive/homeostatic envelope alter alignment without destroying stable-cell structure?
5. Do known leaky controls show elevated tension or misalignment near the leakage surface?
6. Do shifted, rotated, or shuffled region masks destroy the apparent regional signal?
7. Do alignment conclusions remain consistent when checked against mass/support occupancy?

Useful negative outcome:

```text
If flux-curvature alignment does not separate stable, leaky, and transit-bearing cases, then it is not a useful experience proxy for this PDE substrate.
```

That would still be a valuable Paper-28 result.

## 8. Claim Boundary

Allowed language:

- diagnostic experience proxy,
- flux-curvature alignment,
- measured use of geometry,
- resonance/tension surface,
- candidate experienced affordance,
- bounded PDE-RC experience diagnostic.

Blocked language:

- subjective experience,
- consciousness,
- agency,
- semantic transfer,
- formal collapse,
- formal spark,
- commitment,
- PyGRC-equivalent event semantics.

Paper 28 is not a claim-promotion paper.

It is an instrumentation and interpretation paper that creates a measurable bridge from the 2025-11 theory of experience to PDE-RC artifacts.

## 9. Evidence and Inference Labels

Paper 28 inherits the Paper-27C evidence/inference labeling rule.

Every interpretation must separate:

`measured_outcome`

Numerical values from telemetry, snapshots, manifests, or validated summaries.

`recorded_design_intent`

What the source geometry, checklist, or handoff says a region was meant to do.

`inferred_mechanism`

The proposed explanation of why a measured alignment/tension pattern occurred.

`unsupported_speculation`

Any explanation not backed by telemetry, masks, artifacts, or design records.

In particular, statements such as "this shoulder absorbs pressure" or "this valley carries transit" must remain inferred unless regional flux/alignment data shows that behavior.

## 10. Report Shape and Implemented Contract

The analyzer emits diagnostic JSON reports with human-readable summaries.

Minimum report fields:

```json
{
  "schema_id": "p28_flux_curvature_experience_report_v1",
  "paper_id": "P28",
  "source_run": "",
  "source_landscape": "",
  "runtime_envelope": {},
  "detector_scope": "diagnostic_only",
  "metric_layers": {
    "L0_flux_gradient": "emitted",
    "L1d_structure_tensor_direction_proxy": "emitted|unavailable",
    "L1_flux_principal_curvature": "unavailable",
    "L2_flux_curvature_class": "unavailable",
    "L3_flux_curvature_update": "unavailable",
    "L4_flux_induced_geometry": "unavailable"
  },
  "regions": {
    "region_id": {
      "mask_source": "",
      "mask_comparability_class": "",
      "alignment_mean": 0.0,
      "alignment_std": 0.0,
      "tension_fraction": 0.0,
      "use_integral": 0.0,
      "occupancy_integral": 0.0,
      "l1d_tensor_direction_alignment_mean": null,
      "l1d_adjacent_scale_stability_mean": null,
      "l1d_long_scale_stability_mean": null,
      "l1d_anisotropy_confidence_mean": null,
      "l1d_real_null_delta": null,
      "l1d_added_value_over_l0": false,
      "l1d_emission_status": "emitted|unavailable",
      "l1d_reason_codes": [],
      "principal_curvature_alignment_mean": null,
      "curvature_class_use": {},
      "hessian_shape_class_use": {},
      "interpreted_geometry_class_use": {},
      "curvature_update_correlation": null,
      "induced_geometry_alignment_mean": null,
      "sampled_steps": 0,
      "interpretation": "unused_geometry"
    }
  },
  "analysis_provenance": {
    "analyzer_version": "",
    "input_artifact_hashes": {},
    "snapshot_cadence": null,
    "sampled_step_ids": [],
    "gradient_method": "central_difference",
    "hessian_method": "central_difference",
    "hessian_stability_status": "unavailable",
    "flux_source": "stored",
    "compatible_alignment_sign": "calibrated_positive",
    "boundary_condition": "known",
    "curvature_thresholds": {},
    "unavailable_layers": {},
    "eps": 1e-12,
    "thresholds": {}
  },
  "claim_ceiling": "diagnostic",
  "blocked_claims": [
    "subjective_experience",
    "agency",
    "semantic_transfer",
    "formal_collapse",
    "formal_spark"
  ]
}
```

This was the initial report-contract shape. The implemented schema and validator expanded it with `L1d`, `L1r`, `L2t`, targeted `L3a`, and `L4rb` optional layers while preserving the diagnostic claim ceiling.

## 11. Relationship to Learning and Abundance

Paper 28 is the first step toward two later questions.

Learning:

```text
Does repeated field engagement leave a measurable geometric aftereffect that changes later response?
```

Abundance:

```text
Does conserved coherence differentiate into richer usable affordances rather than flattening?
```

Paper 28 does not answer those questions yet.

It creates the measurement surface needed before they can be asked cleanly.

## 12. Acceptance

Paper 28 succeeds if it produces a bounded diagnostic method that can say:

```text
this authored geometry was used compatibly,
this authored geometry was unused,
this authored geometry was engaged under tension,
or this proxy failed to discriminate known cases.
```

It fails usefully if the proxy is non-discriminating, too artifact-dependent, or too sensitive to snapshot cadence.

Either result improves the PDE-RC boundary map.

## 13. Status

Paper 28 is closed after Step 46.

It began with retrospective analysis of existing 26G/26H artifacts, then added a default-off tensor telemetry branch through 28B/28C when L4 proved impossible from trace-only operator proxies.

No new runtime semantics, solver behavior, detector thresholds, or claim language were introduced. The only simulator change was default-off, read-only operator tensor telemetry, gated by `RC_READBACK_OPERATOR_TENSOR_DUMP=1` and routed through the existing field-dump mechanism.

Final closeout:

```text
P28 established a bounded flux-curvature diagnostic ladder:
L0, L1d, L1r, L2t, targeted L3a, and L4rb.
```

Final boundary:

```text
P28 demonstrates measurable flux-curvature phenomena in PDE-RC artifacts.
It does not prove subjective experience, agency, semantic transfer, formal spark,
formal collapse, global true L1, semantic L2, broad L3, or broad induced-geometry L4.
```
