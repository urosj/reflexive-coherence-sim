# 22 - Normal-Form Spark Witness: Gap and Plan

## Status

Draft v2 (2026-03-13) - analysis and proposal note updated with Paper-21E `I14-I18` carry-forward baseline and `v22` diagnostic staging.

## Purpose

This paper opens with a direct analysis of what `simulation-v21-cuda.py` currently computes when it says "coherence", how spark and closure are actually routed, and why basin split semantics are still non-effective in the current branch.

It then proposes a disciplined way to use Appendix C of `papers/2025-11-RC-IdentityChoiceAbundance.md` in the simulator without overclaiming what `v21` can currently certify.

The planning stance is now explicit: `v22` starts from validated Paper-21 topology/shadow surfaces and adds Appendix C normal-form witness machinery on top, in diagnostic-only mode first.

The goals are:

1. make the current `v21` coherence operator explicit,
2. identify the exact mismatch between current spark proxy semantics and Appendix C normal-form spark semantics,
3. define a practical "critical spark witness" path that can be added without breaking the current explore-only contract,
4. show how Appendix C could improve identity birth placement and split diagnostics,
5. preserve semantic honesty while preparing a stronger next iteration.

---

## 1. Executive analysis

The current `v21` branch does not implement formal basin split semantics.

It explicitly declares:

* `SPARK_SEMANTICS = "proxy_instability"`
* `SPLIT_SEMANTICS = "none"`

So the correct reading of `v21` is:

* spark is implemented as an instability proxy field,
* identity birth is implemented as a closure-side response to that proxy,
* Level-B split reports are phenomenology scaffolding only,
* and no Level-C basin-birth claim is currently implemented or licensed.

This matters because some of the observed two-lobe or neck-pinch behavior can look like basin splitting, but the simulator does not yet contain:

* an attractor-count change detector,
* a critical-point witness layer,
* a daughter-basin localization rule,
* or a formal split certification path.

The current system can therefore show split-like phenomenology without implementing formal split semantics.

---

## 1A. What 21E-I14-I18 already established before Paper 22

Paper 22 does not start from a blank witness surface.

Late Paper-21E work (`I14-I18`) already established a validated explore-only baseline:

* the low-softness boundary subset was replay-tested and resolved fail-closed as unstable under the locked replay gate, not left as open ambiguity,
* per-step topology witnesses and split-block reason taxonomy were added with explicit raw-vs-derived layering and precedence,
* legacy gating signatures were shown to be binary/saturated (`stable ~ (true,0,0)` vs `unstable ~ (false,1,1)`), while topology provided continuous mechanistic context,
* directional consistency across both cells was established for a compact explanatory bundle:
  * `spark_neck_width_px_mean`
  * `spark_component_count_mean`
  * `spark_pinch_score_mean`
  * with `spark_largest_component_fraction_mean` as control,
* a non-gating shadow semantic partition was defined and validated in the campaign ledger (`21F`):
  * `routeb_legible_split_support`
  * `interface_replacement_split_adjacent`
  * `blocked_split_adjacent`
  and it preserved the stable regime, isolated the interface-replacement regime, and stayed fail-closed on broader mixed evidence.

This changes the Paper-22 starting point:

* `v22` is not introducing the first topology witness surface,
* `v22` is introducing the first Appendix-C / normal-form witness layer on top of an already validated topology-and-shadow-semantic baseline.

---

## 2. What `v21` currently computes when it says coherence

### 2.1 Coherence is a field first, and a conserved mass second

The core state variable is the scalar field `C`.

Operationally, `v21` uses `C` in two distinct ways:

1. as the local field whose gradients, curvature-like terms, and transport drive the reflexive loop,
2. as the source of a global conserved quantity, the metric-weighted mass

$$
\int C \sqrt{|g|}\, dx\,dy.
$$

This distinction is important.

The simulator does not infer conservation indirectly only from the PDE. It explicitly restores the target coherence mass through projection. That means global coherence conservation in `v21` is an enforced runtime invariant, not merely a passive observable.

### 2.2 The actual transport driver is not `C` directly, but `phi = \delta P / \delta C`

The central scalar operator in the core loop is

$$
\phi = \frac{\delta P}{\delta C}
= -\kappa \Delta_g C + V'(C) + \text{spark tilt} + \text{identity tilt}.
$$

In code terms:

* the metric Laplacian-like term is built from `C`,
* the local potential derivative comes from `Vprime_base(C)`,
* spark can deepen the potential through an explicit proxy term,
* identity can tilt the same derivative through `I_sum`.

Then velocity is computed from the gradient of `phi`, not directly from the gradient of `C`:

$$
v = -M \nabla \phi.
$$

Flux is then formed as a coherence-weighted transport quantity:

$$
J = C \, g \, v.
$$

So if we ask "what quantity actually organizes motion?", the answer is:

* `C` is the conserved field,
* but `phi` is the immediate local driver of transport.

This distinction is one of the main reasons Appendix C cannot simply be pasted on top of the current spark mask without interpretation.

### 2.3 Coherence conservation is actively re-imposed

After each RK2 core update, `v21` projects the new field back onto the invariant mass target. It does this once before the metric update and once again after the metric update so that the reported final-step mass matches the current metric.

The projection is not a uniform rescale. It adds a correction weighted by the current field `C`, then clamps to non-negativity.

This means:

* the simulator preserves global coherence mass very aggressively,
* any local split-like reorganization must occur under a hard global budget,
* and local geometry changes are always entangled with a mass-restoration step.

That is a valid modeling choice, but it should be remembered whenever we try to interpret local spark structure as a theorem-level basin bifurcation.

### 2.4 "Structured coherence" is not the same thing as total coherence

`v21` also computes a secondary quantity:

$$
C_{\mathrm{structured}} = \max(C - C_{\mathrm{bg\_floor}}, 0).
$$

This is used for:

* initial identity budget estimation,
* some adaptive-domain pressure terms,
* and support-style diagnostics.

It is not the main conserved coherence.

So there are already multiple operational surfaces in the code:

* `C` as the main field,
* `\int C \sqrt{|g|}` as conserved global coherence,
* `C_{\mathrm{structured}}` as a budgeting and support proxy,
* `phi` as the immediate transport driver.

Any Appendix C integration needs to say explicitly which of these surfaces it is analyzing.

---

## 3. Why basin split semantics are currently non-effective

### 3.1 Spark exists as a proxy field, not a formal basin event

The current intrinsic spark detector:

1. smooths `C`,
2. computes the finite-difference Hessian of the smoothed field,
3. forms the Hessian determinant,
4. computes a metric-weighted gradient norm,
5. normalizes both relative to frame maxima,
6. and activates spark where determinant is low and gradient is high.

So the implemented spark logic is:

* low relative determinant,
* high relative gradient.

This is not a theorem-level spark event. It is a steep-interface instability proxy.

### 3.2 The current detector is almost the opposite of Appendix C

Appendix C assumes a spark occurs at a point where

$$
\nabla C(x_s, t_s) = 0,
\qquad
\det(\mathrm{Hess}_x C(x_s, t_s)) = 0,
$$

and where, generically, one Hessian eigenvalue crosses zero while the others remain positive.

The current detector instead asks for:

* near-degenerate curvature,
* together with large gradient.

That means the current spark proxy tends to light up the front around a potential spark center, not the critical point itself.

This is the single most important semantic mismatch between `v21` and Appendix C.

### 3.3 Identity birth is response sampling, not basin birth localization

Once `spark_mask` is available, the closure layer does not solve for daughter minima.

Instead it:

* computes a soft birth score,
* gates births by spark extent, identity mass cap, slots, and interval,
* samples active spark pixels with `torch.multinomial`,
* and seeds Gaussian identity packets at those sampled locations.

This is a useful phenomenological closure rule, but it is not a basin split rule.

In particular, the simulator currently does not:

* find a degenerate critical point,
* estimate the unstable direction,
* predict the two daughter minima,
* or seed identities at those predicted daughter minima.

### 3.4 Level-B split reports stay honest

This is why the current Paper-21 reporting stack is correct to stay at Level-B effective split phenomenology.

It measures things like:

* persistent two-lobe organization,
* neck-pinch persistence,
* asymmetry under perturbation,
* interface-localized spark and identity concentration,
* and identity-mediated stabilization signatures.

Those are valid non-Level-C observables.

But they are not formal attractor-count change witnesses.

### 3.5 What 21E already added without changing split semantics

`v21` still declares `split_semantics="none"`, and that remains correct.

At the same time, late Paper-21E work added important non-gating surfaces:

* per-step topology witnesses,
* split-block reason taxonomy with precedence,
* compact continuous descriptors for stable-vs-unstable separation,
* and a shadow semantic partition for explore-only reporting.

These additions did not promote split semantics or mutate claim-lane rules.
They narrowed the gap between raw phenomenology and future witness semantics while staying inside the explore-only boundary.

---

## 4. What Appendix C actually gives us

Appendix C does not just say "low determinant means spark."

It gives a stronger local statement.

Near a generic spark time `t_s`, after smooth local coordinate changes, the field can be written as

$$
C_{\text{loc}}(y,\mu)
= C_0 + \sigma y_1^4 - \mu y_1^2 + \sum_{j=2}^d \lambda_j y_j^2 + O(\|(y,\mu)\|^3),
$$

with:

* `\sigma > 0`,
* `\lambda_j > 0` for transverse directions,
* and `\mu = t - t_s`.

This gives three concrete things the current simulator does not yet exploit.

### 4.1 A critical-point criterion

The spark center should satisfy:

* small gradient,
* one near-zero Hessian eigenvalue,
* positive transverse eigenvalues.

That is already far more informative than the current low-det-plus-high-grad proxy.

### 4.2 A directional geometry

Appendix C says there is a distinguished soft direction `y_1`, the eigenvector whose curvature crosses zero.

That means spark is not only a scalar event. It has an intrinsic axis.

This is exactly the missing geometric ingredient needed for turning a single active interface region into a two-daughter prediction.

### 4.3 A daughter-basin prediction rule

For `\mu > 0`, the normal form predicts daughter minima near

$$
y_1 = \pm \sqrt{\frac{\mu}{2\sigma}}.
$$

So once we estimate `\mu`, `\sigma`, and the soft eigenvector, we can predict where the two daughter basins should emerge.

That gives us a principled replacement for the current random spark-pixel birth placement.

### 4.4 A continuous intermediate before discrete separation

One useful refinement is to distinguish a continuous pre-separation morphology from a discrete split event.

This matters because many biologically suggestive cases, including cell-division-like morphologies, do not jump instantly from:

* one coherent region

to

* two disconnected coherent regions.

Instead they often pass through a connected two-lobe or necked state:

* two emerging centers,
* one still-connected support,
* and a narrowing bridge between them.

This is exactly the sort of regime that Level-B phenomenology can describe honestly, even when Level-C basin-count change is still unproven.

The right conceptual distinction is:

* **functional differentiation**: two centers or two preferred continuations emerge inside a still-connected organization,
* **topological separation**: the connecting neck thins enough that the support or basin structure actually separates.

That distinction helps reconcile the current simulator with Appendix C:

* the current `v21` machinery can already show connected two-lobe and neck-pinch phenomenology,
* Appendix C gives a local bifurcation geometry for how such differentiation can begin,
* but a true split still requires additional evidence beyond the first appearance of a soft mode.

### 4.5 Correct reading of the `\mu = 0` normal form

The normal form must be read carefully.

At exactly `\mu = 0`, the leading one-dimensional part is

$$
\sigma y_1^4.
$$

So the center is not yet a genuine two-well state. It is a degenerate, flattened critical point with zero quadratic curvature in the soft direction.

That means:

* `\mu < 0` gives one stable local minimum,
* `\mu = 0` gives the codimension-one degenerate critical configuration,
* `\mu > 0` gives the local double-well structure with daughter minima.

So if we use "figure-8" language, it should not be tied too literally to the exact static `\mu = 0` quartic alone.

The safer interpretation is:

* the exact `\mu = 0` point is the critical flat point,
* the connected two-lobe or necked morphology is the nearby observable regime around onset,
* and discrete separation depends on support thresholding, finite resolution, later-time evolution, or an explicit topology witness.

This is the correct place to separate:

* local normal-form onset,
* connected post-onset morphology,
* and actual split certification.

### 4.6 Sign convention must stay explicit

There is also a sign-convention issue that should remain explicit in any implementation note.

Appendix C is written in terms of minima of a local potential-like surface.

But in the simulator, one can talk about:

* minima of a potential surrogate,
* maxima or ridges of the coherence density field `C`,
* or extrema of the transport-driving surface `\phi`.

Those are not interchangeable by default.

So any Appendix C witness implementation must declare which surface is being fit and what counts as the relevant attractor object on that surface.

Without that declaration, the same local geometry could be described inconsistently as:

* one minimum becoming two minima,
* one peak becoming two peaks,
* or one flat ridge becoming a necked two-lobe support.

The implementation should therefore treat sign convention as part of semantics, not just presentation.

### 4.7 Effective-surface reduction boundary (explicit caveat)

Appendix C is used here as a **local effective-surface reduction**, not as a theorem about the full quasi-linear PDE state.

This means:

* witness fitting is performed on a declared surrogate surface (`smoothed C`, `phi`, or another explicitly named field),
* fitted quantities (`\mu`, `\sigma`, soft direction, daughter prediction) are witness quantities on that surface,
* and these quantities are not direct claims about attractor-count change in the full continuous simulator state.

So Appendix C compatibility in this program is witness-level and local/coarse-grained by design.

---

## 5. Proposed Appendix C integration for `v21`/`v22`

The right next step is not to replace the current spark proxy outright.

The right next step is to add a second-stage witness layer that lives on top of the current proxy path and remains semantically honest.

I will call this layer the **critical spark witness**.

### 5.1 Design principle

Use the current `spark_soft` field as a broad instability locator, then refine locally with an Appendix C-inspired test.

That gives a two-stage path:

1. cheap broad spark proxy to identify candidate regions,
2. local critical-point and normal-form analysis inside those regions.

This avoids an expensive full-domain critical-point search on every step while keeping the current simulator useful.

### 5.1A Existing topology/shadow baseline

The Paper-22 witness layer must be built alongside the established Paper-21E baseline, not instead of it.

Baseline surfaces to carry forward as complementary non-gating context:

* split-block flags:
  * `split_block_routeb_missing`
  * `split_block_window_stability_missing`
  * `split_block_front_instability_only`
* topology bundle:
  * `spark_neck_width_px_mean`
  * `spark_component_count_mean`
  * `spark_pinch_score_mean`
  * `spark_largest_component_fraction_mean`
* shadow semantic partition:
  * `routeb_legible_split_support`
  * `interface_replacement_split_adjacent`
  * `blocked_split_adjacent`

Appendix C witnesses in `v22` should sharpen geometric interpretation inside this existing surface, not erase or silently reinterpret it.

### 5.2 Stage 1: candidate region detection

Keep the current intrinsic spark field as an initial coarse detector.

Its role becomes:

* identify where something spark-like might be happening,
* restrict the expensive analysis to those neighborhoods,
* preserve continuity with existing Paper-21 observables.

At this stage, semantics remain exactly what they are now:

* `spark_soft` is still a proxy instability field.

### 5.3 Stage 2: local critical-point witness

Inside each connected candidate region:

1. smooth `C` using the same or a slightly better controlled smoothing kernel,
2. search for points where `|\nabla C|` is locally small,
3. compute the Hessian,
4. eigendecompose the Hessian,
5. retain only points where:
   * the smallest eigenvalue is near zero,
   * the remaining eigenvalues are positive enough,
   * and the local neighborhood is stable under small perturbations.

This produces a `critical_spark_candidate` surface.

Semantically, this is still not a formal theorem proof. It is a stronger structural witness than the current spark mask.

### 5.4 Stage 3: normal-form parameter estimation

For each retained candidate point `x_s`:

* let `e_1` be the eigenvector of the smallest Hessian eigenvalue,
* estimate

$$
\mu \approx -\frac{1}{2}\,\partial_{e_1 e_1} C(x_s),
$$

because in the normal form the center second derivative is `-2\mu`,

* estimate

$$
\sigma \approx \frac{1}{24}\,\partial_{e_1}^4 C(x_s),
$$

using a directional fourth-derivative stencil,

* and require `\sigma > 0`.

This gives a local fitted tuple:

$$
(x_s, e_1, \mu, \sigma, \lambda_2, \dots, \lambda_d).
$$

This tuple is the operational bridge from the paper to the simulator.

However, raw finite-difference estimation of fourth derivatives is numerically fragile on a discrete grid.

So the first implementation should not rely on a bare stencil only. The preferred order is:

1. fit a local quartic polynomial in coordinates aligned to the soft eigenvector,
2. extract `\mu` and `\sigma` from the fitted coefficients,
3. use direct finite-difference estimates only as a cross-check or fallback diagnostic.

This is important because `\partial_{e_1}^4 C` amplifies high-frequency noise strongly, even after smoothing.

If needed later, a spectral derivative path can be added as an additional comparison surface, but local polynomial fitting is the better first implementation because it is easier to localize, easier to regularize, and more naturally tied to the normal-form interpretation.

### 5.5 Stage 4: daughter-basin prediction

If the fit passes quality thresholds and `\mu > 0`, predict daughter locations by

$$
x_{\pm}
= x_s \pm \sqrt{\frac{\mu}{2\sigma}}\, e_1.
$$

These points can then be used in two ways:

1. **observability-only mode**
   * log predicted daughter positions,
   * track whether local minima actually emerge nearby on subsequent steps,
   * emit non-promoting diagnostics only.

2. **closure-assisted birth mode**
   * use `x_+` and `x_-` as preferred identity-birth seeds,
   * replacing or modulating the current multinomial pixel sampling path.

The observability-only mode should come first.

### 5.6 Stage 5: local persistence test

To avoid fitting noise spikes, a candidate should survive a short temporal witness test.

For example, require:

* candidate center remains inside the same connected active region for `k` steps,
* the soft eigenvector orientation is stable up to sign,
* `\mu` crosses from non-positive to positive or remains positive after onset,
* predicted daughter points remain inside high-interest support,
* local minima or support separation appear in the predicted neighborhood afterward.

This turns the witness from a single-frame heuristic into a small temporal packet.

---

## 5A. Observed regime distinction carried forward from Paper 21

Paper-21E established two distinct observational regimes that Paper 22 must preserve:

1. **Route-B-legible split-support regime**
   * dt-collapse visible in locked windows,
   * Route-B/local-window support present,
   * replay-robust and consumer-compatible under current policies.
2. **Interface-replacement boundary regime**
   * replay-stable but consumer-inadmissible,
   * dt-collapse replaced by persistent high interface occupancy/concentration in locked windows,
   * topology-distinct and isolatable by shadow semantics.

Appendix C is not introduced to relabel the first regime as "already certified split."
It is introduced to test whether the second regime has stronger local normal-form witness structure while remaining explore-only.

---

## 6. Which surface should Appendix C be fitted on?

This needs to be made explicit before implementation.

There are three plausible choices.

### 6.1 Raw `C`

Pros:

* closest to the wording of Appendix C as written,
* easiest theoretical story if we keep "attractors are minima of `C`".

Cons:

* noisy,
* sensitive to transport and projection artifacts,
* less aligned with the actual motion driver in code.

### 6.2 Smoothed `C`

Pros:

* closest to the current spark detector,
* more numerically stable,
* likely the best first operational choice.

Cons:

* introduces a scale choice that becomes part of semantics,
* not identical to the literal theorem statement.

### 6.3 Effective potential surface (`phi` or a monotone surrogate)

Pros:

* closer to the actual transport driver,
* may be more faithful to what the simulator treats as dynamically attractive.

Cons:

* further from the literal wording of Appendix C,
* requires more careful theoretical explanation.

### 6.4 Recommendation

Use **smoothed `C` first** for the first witness layer.

Reason:

* it stays close to current implementation practice,
* it is computationally stable,
* and it can be explained as a coarse-grained surface consistent with the appendix assumptions.

After that, compare the same witness on:

* smoothed `C`,
* and `phi`.

If the two disagree systematically, that disagreement becomes an important scientific result rather than an implementation nuisance.

Operational lock for Phase 1/2:

* each packet/report must declare exactly one authoritative fitting surface,
* alternate surfaces are comparison-only,
* and mixed-surface summaries are invalid unless an explicit disagreement field is emitted.

### 6.5 Multi-scale smoothing is mandatory, not optional

Choosing smoothed `C` introduces a scale parameter into semantics.

That is acceptable, but only if the witness is tested for robustness against that scale.

So Stage B should explicitly include a smoothing sensitivity analysis.

At minimum, rerun the witness at three nearby smoothing scales, for example:

* `1 \Delta x`,
* `2 \Delta x`,
* `3 \Delta x`.

The purpose is not to demand pixel-perfect agreement. The purpose is to test whether:

* the same critical regions are recovered,
* the same soft direction is recovered up to local tolerance,
* the sign of `\mu` is stable,
* and daughter predictions stay in the same local neighborhood.

If the witness appears only at one smoothing scale, it should be treated as low-confidence.

### 6.6 Sign convention must be validated with a synthetic normal form

The sign-convention warning in Section 4.6 is not just conceptual. It is an implementation hazard.

So before running the witness on simulator data, the implementation should include a synthetic sanity case:

* construct a small field from a known quartic normal form,
* embed it on the simulator grid,
* run the witness,
* and verify that the recovered `\mu`, `\sigma`, soft direction, and daughter locations match the known ground truth to tolerance.

This should be done explicitly for the declared fitting surface.

For example:

* if the witness is defined on smoothed `C`, validate on that surface,
* if later compared on `\phi`, add a separate synthetic validation for the `\phi` interpretation.

Without this test, sign inversion mistakes could survive for a long time while still producing visually plausible outputs.

### 6.7 Relationship to the I16 minimal explanatory bundle

Early Paper-22 validation should explicitly compare Appendix C witness activation against the compact Paper-21E bundle:

* `spark_neck_width_px_mean`
* `spark_component_count_mean`
* `spark_pinch_score_mean`
* `spark_largest_component_fraction_mean` (control)

These are already validated stable/unstable descriptors, so they are the first bridge frame for judging whether normal-form witnesses add explanatory value beyond existing topology signals.

---

## 7. What this would change in the simulator

### 7.1 Diagnostic-only `v22` Phase-1 surfaces

Initial `v22` work should remain diagnostic-only and additive.

Phase-1 outputs should include, together:

* carried-forward split-block flags,
* carried-forward topology witness bundle,
* carried-forward shadow labels:
  * `routeb_legible_split_support`
  * `interface_replacement_split_adjacent`
  * `blocked_split_adjacent`
* new Appendix C normal-form witness fields.

This keeps semantic continuity with `I14-I18` while extending observability.

### 7.2 New observables

Add fields and summaries such as:

* `critical_spark_candidate_count`
* `critical_spark_persistence_score`
* `critical_spark_mu_mean`
* `critical_spark_sigma_mean`
* `critical_spark_transverse_positive_fraction`
* `critical_spark_daughter_distance_mean`
* `critical_spark_prediction_success_fraction`
* `critical_spark_axis_field`
* `critical_spark_center_field`
* `critical_spark_daughter_field`

These should be explicitly labeled as proxy or witness surfaces, not formal theorem proofs.

### 7.3 New closure option

Add a new birth placement mode, for example:

* `identity-birth-mode = spark_pixels | appendix_c_predicted_daughters | hybrid`

Initial default should remain compatible with current behavior.

### 7.4 New policy boundary

If Appendix C witness logic changes simulator semantics in any claim-relevant way, the following must change together:

* simulator semantic declaration,
* policy id,
* schema ids for new reports,
* and explicit scope wording.

Until then, the witness layer must remain explore-only and non-promoting.

---

## 8. What this would not yet prove

Even after implementing the critical spark witness, we still would not automatically have:

* formal Level-C split certification,
* true attractor-count proof,
* theorem-level existence proof of daughter minima in the continuous system,
* or a license to rewrite historical report semantics.

The witness would improve the evidence stack, not eliminate the need for one.
Even if Paper 22 succeeds, the initial `v22` wave remains a diagnostic-only semantic extension, not a runtime split operator.

This is exactly consistent with the current Section-9 bridge logic, which requires:

* formal split certification logic,
* reproducibility with locked thresholds,
* topology or basin-count transition witness,
* critical-point or equivalent structural witness,
* and independent falsification plus negative controls.

So Appendix C is best understood as a way to supply a much stronger version of the "critical point or equivalent structural witness" family, and potentially improve the topology witness family if daughter predictions are tracked against later support separation.

### 8.1 Connectivity tracking should be an explicit bridge requirement

There is a specific certification gap worth naming directly.

A predicted pair of daughters is not yet proof of topological separation.

It is still possible for:

* the support to remain connected by a thin neck,
* the basin structure to remain connected below current resolution,
* or a filament to persist even after a strong local double-well signal appears.

So Phase 2 should explicitly track the connectivity graph of high-coherence support over time.

The minimum useful questions are:

* does a predicted daughter pair correspond to a later two-component support split under declared thresholds,
* how long does the support remain connected after the local witness turns positive,
* and how sensitive is the answer to the support threshold?

This does not by itself prove Level-C certification, but it is the correct bridge between:

* local normal-form onset,
* connected figure-8 morphology,
* and later discrete separation.

Without this bridge, the witness remains purely local and can be mistaken for stronger split evidence than it actually provides.

### 8.2 Non-generic and multi-parameter failure modes must remain admissible

Appendix C is a codimension-one generic normal-form bridge.

Real simulator packets may still show split-adjacent phenomenology without a clean local quartic onset on the chosen fitted surface, for example when events are:

* non-generic,
* strongly multi-parameter,
* transport-dominated,
* or poorly represented by the declared fitted surface at the chosen smoothing/fit scale.

So witness failure on a packet does not automatically falsify split-adjacent phenomenology; it may instead indicate model/surface mismatch or non-generic local structure.

---

## 9. Recommended staged plan

### Phase -1 - Paper-21 carry-forward lock

Before any `v22` witness implementation work:

1. lock the carried-forward Paper-21 baseline (`I14-I18`) as mandatory compatibility context,
2. pin the baseline feature bundle and split-block taxonomy,
3. pin the shadow labels and policy ids used as non-gating carry-forward surfaces,
4. lock the P22 baseline runtime envelope/packet shape to the P21E carry-forward contract (`domain-adapt-interval=3`, homeostat-domain `A_active`, spark baseline knobs, and baseline packet shape).

This prevents witness drift caused by changing the baseline mid-plan.

### Phase 0 - synthetic normal-form sanity check

Before running the witness on real simulator packets, the implementation should pass a controlled synthetic test.

The simplest useful case is:

$$
C(x,y,t) = \sigma y^4 - \mu(t) y^2 + x^2,
$$

with `\mu(t)` varying slowly through zero.

Operationally, the test should:

1. initialize the grid from the known synthetic normal form,
2. run the loop in a minimally disturbing regime so the field remains close to the planted structure,
3. run the witness on the declared fitting surface,
4. verify that the witness recovers:
   * the transition from one local minimum to two local minima on the fitted surface,
   * the correct sign of `\mu`,
   * the correct soft direction,
   * and daughter predictions close to the planted ground truth.

The main purpose of this phase is to isolate math and sign-convention errors before PDE complexity, transport, projection, and noise are introduced.

This should be treated as a required precondition for Phase 1, not a nice-to-have.

### Phase 1 - diagnostic-only `v22` branch

Deliver `sim-v22-cuda.py` as an identity-distinct fork with unchanged PDE evolution and no runtime split operator.

Carry forward and emit:

* topology witnesses,
* split-block reason flags,
* shadow semantic labels,
* and new Appendix C witness surfaces.

All Phase-1 packets must use the declared baseline envelope lock as the authoritative runtime posture; deviations require a new policy id and explicit rationale.

Goal:

* verify that `v22` extends the validated Paper-21 baseline without semantic drift on declared carry-forward surfaces.
* verify effective-surface faithfulness on anchor packets: the declared fitting surface remains temporally aligned with dt/Route-B observability, the topology bundle, and shadow semantic partition outcomes.
* enforce additive-only semantics: Appendix-C witness outcomes may explain/refine carried-forward shadow partition behavior, but may not override carried-forward shadow labels on declared parity surfaces.

### Phase 2 - offline validation and bridge evidence

For promoted candidate runs and designated controls:

* replay candidate windows,
* compare spark proxy maps with critical spark witness maps,
* rerun the witness at multiple smoothing scales,
* test whether predicted daughters align with later support separation,
* track connected-component and connectivity-graph evolution of thresholded support,
* measure false positives on known negative controls,
* explicitly compare outcomes across:
  * routeb-legible stable rows,
  * interface-replacement rows,
  * blocked partial-evidence rows,
  * negative controls.

Goal:

* determine whether the witness is useful, stable, and honest across the established regime partition.

Phase 2 should also define explicit success metrics.

The first useful set is:

* **prediction precision**:
  * primary target: do predicted daughters land within a small tolerance, for example `2 \Delta x`, of later daughter-support centroids within a short horizon such as 5 to 10 steps;
  * secondary supplemental check: alignment to local extrema may be recorded, but does not replace the centroid-based primary target;
* **witness recall**:
  * does the witness activate on the large majority of visually obvious Level-B split-like episodes;
* **false-positive rate**:
  * how often does the witness predict a split-like daughter pair where no persistent daughter structure or later support separation follows.

These metrics should remain scoped to witness quality, not Level-C certification quality.

Phase 2 should also include an explicit **negative-control tranche**.

This means running the witness on regimes chosen specifically because they are not expected to split, for example:

* low gradient-curvature coupling,
* high diffusion or other smoothing-dominant settings,
* or otherwise known non-splitting envelopes from prior phenomenology work.

The purpose is to test detector specificity, not just detector sensitivity.

The expected negative-control outcomes are:

* no critical spark candidate,
* or unstable / low-confidence local normal-form fits,
* or daughter predictions that fail the persistence and support-evolution checks.

This is important because a witness that activates everywhere a neck or fluctuation appears is not a useful Appendix C bridge. It must also fail correctly in regimes where split-like structure should not emerge.

### Phase 3 - optional closure-assisted births

If Phases 1 and 2 look good:

* add an optional identity birth mode that seeds around predicted daughter minima,
* compare against the legacy spark-pixel sampling mode,
* keep this under a new explicit semantic flag.

Goal:

* use Appendix C not only for diagnosis, but to improve how the simulator places new identities during spark-like reorganization.

### Phase 4 - runtime split operator remains out of scope

Any actual runtime split operator is out of scope until diagnostic-only semantics are validated and explicitly approved under a new policy family.

---

## 10. Main conclusion

`v21` currently computes a coherent and useful reflexive field model, but not a formal split model.

More precisely:

* global coherence is represented as metric-weighted `C` mass and actively conserved by projection,
* local motion is driven by `phi = \delta P / \delta C`,
* spark is presently a steep-interface instability proxy,
* closure births sample active spark regions rather than locating daughter minima,
* and split semantics remain explicitly disabled at the semantic-declaration level.

Appendix C gives us exactly the missing local geometry:

* a critical-point condition,
* a soft direction,
* a quartic normal form,
* and a daughter-basin prediction rule.

The correct way to use Appendix C in the `v22` line is therefore:

* not as a rhetorical reinterpretation of the current spark mask,
* but as a new critical spark witness layer built on top of the validated `I14-I18` baseline surfaces,
* first as a diagnostic-only extension with carry-forward parity,
* then for stronger bridge evidence,
* and only later, if warranted, for closure-assisted daughter-seeded births.

A positive normal-form witness does not upgrade a packet from blocked/interface-replacement to routeb-legible split support unless a separately declared policy version explicitly permits that reinterpretation.

That is the smallest next step that improves theoretical alignment while keeping Paper-21 semantically honest.

---

## Appendix E - Witness-to-Semantic-Event Activation Contract

Purpose:
define how an Appendix-C witness may become a runtime semantic event in `v22` under explicit fail-closed explore-only rules, without implying a runtime split operator.

### E.1 Why diagnostics alone are not enough

Paper-22 Phase-1 and Section-5 established:
- witness observability and runtime readability,
- semantics/provenance discipline,
- numerical sanity and guardrails,
- and a candidate `v2b` policy improvement under asymmetric hard-fail guards.

What remains missing is runtime semantic consequence.
Appendix E defines that consequence boundary explicitly.

### E.2 Event admissibility (fail-closed gate)

Event admissibility is a strict yes/no gate and must be evaluated before any event status is emitted.

A packet may pass admissibility only when all declared conditions pass:

1. policy admissibility:
- witness policy id is in an explicitly allowed set for event evaluation;
- event policy id is explicitly approved and recorded, and is not assumed identical to witness policy id.

2. surface admissibility:
- authoritative fitting surface is singular and declared;
- comparison surfaces remain comparison-only and disagreement-reportable.

3. persistence/fit admissibility:
- witness positivity and persistence pass under the declared event policy.

4. support/topology admissibility:
- Route-B/window-stability support is present;
- topology agreement requirements are satisfied per declared policy.

5. primary-target admissibility:
- primary daughter-target semantics are available and admissible;
- supplemental local-extrema targets cannot substitute for missing primary support.

6. regime exclusion:
- interface-replacement and blocked-partial regimes are excluded from event-positive outcomes unless explicitly re-versioned and approved.

7. uncertainty/failure handling:
- declared uncertainty/failure taxonomy is fail-closed;
- missing prerequisites or ambiguity never default to event-positive.

### E.3 Event emission contract (status ladder)

Event emission is a representation layer and does not imply runtime action.

Declared status ladder:
1. `none`
2. `candidate`
3. `semantic_event_report_only`
4. `semantic_event_seedable_preview`
5. `split_executable` (reserved; out of current scope)

Current-stage cap:
- emitted status may be at most `semantic_event_report_only`;
- `semantic_event_seedable_preview` may be computed for diagnostics only when explicitly enabled, and must not mutate runtime behavior.

This ladder prevents semantic jumps from diagnostic evidence to runtime split claims.

### E.4 Event action contract (bounded runtime consequences)

Runtime action is a separate field from event status and must be explicitly bounded.

Declared runtime actions:
1. `none`
2. `emit_only`
3. `seedable_preview_only`
4. `split_execute` (reserved; out of current scope)

Current-stage cap:
- allowed action value is only `none` or `emit_only`.

Initial allowed consequences (diagnostic-first):
- emit semantic-event telemetry and provenance,
- emit authoritative daughter-target semantics,
- allow report-layer semantic branch marking.

Initial prohibited consequences:
- no implicit state mutation,
- no implicit daughter birth forcing,
- no split execution operator.

Any runtime action beyond report/telemetry requires explicit new policy id and approval.

### E.5 Non-override rule

Appendix-C semantic-event outputs do not silently override:
- carried-forward shadow labels,
- carried-forward split-block taxonomy,
- claim-lane split semantics.

They add a new semantic layer with explicit policy/version provenance.

### E.6 Upgrade path

The upgrade path is staged and explicit:
1. witness-level semantic event (explore-only, non-gating),
2. optional closure-assisted support bifurcation experiments,
3. only later, if justified and approved, split-executable runtime semantics.

Until then, Appendix-C activation remains a semantic-event contract, not a split-operator claim.

### E.7 Section E0 report-only semantic-event pilot (first runtime step)

Goal:
turn validated witness outputs into bounded runtime semantic-event emission without introducing split action semantics.

Pinned policy stance for first pilot:
- witness policy id: `p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1`.
- event policy id: `p22_appendix_c_event_policy_report_only_v1`.
- runtime action cap: `emit_only`.

Pilot tranche scope:
- stable trusted anchors (event-eligible).
- negative controls (hard-fail sentinels; must remain event-negative).
- optional interface-replacement + blocked sentinels (must remain event-negative under current event policy).

Event-layer implementation boundary:
- event admissibility checked in runtime (`simulation-v22-cuda.py`) after witness payload availability.
- event status emitted in normal `v22` packet artifacts.
- inherited carry-forward surfaces remain additive and unchanged.
- no PDE, closure birth placement, split semantics, shadow labels, or split-block taxonomy mutation.

Required emitted event fields:
- `appendix_c_event_policy_id`
- `appendix_c_event_status`
- `appendix_c_event_reason`
- `appendix_c_event_authoritative_surface`
- `appendix_c_event_primary_daughter_target_kind`
- `appendix_c_event_seedable`
- `appendix_c_event_runtime_action`
- `witness_policy_id` (co-emitted for policy provenance separation)

Pilot admissibility rule (strict fail-closed):
- witness positive under pinned `v2b` witness policy,
- Route-B support present,
- window stability present,
- topology compatibility passes,
- packet not interface-replacement,
- packet not blocked partial,
- failure taxonomy admissible,
- primary daughter-target semantics present/admissible,
- negative-control class false.

If any condition fails:
- `appendix_c_event_status=none`
- `appendix_c_event_runtime_action=none`
- `appendix_c_event_reason` records block cause.

Pilot reporting surfaces:
1. event pilot summary (`json`):
- status counts,
- event-positive stable count,
- event-positive negative/interface/blocked counts,
- rerun classification agreement,
- rerun payload agreement.
2. event pilot row table (`json/csv`):
- packet/tranche id,
- witness-positive flag,
- event-positive flag,
- event reason,
- routeb/window/topology/primary-target checks,
- runtime action,
- inherited shadow + split-block labels.

Pilot acceptance criteria:
- stable event-positive rows are subset of expected stable anchors,
- negative controls remain event-negative,
- interface-replacement remains event-negative,
- blocked-partial remains event-negative,
- event classification deterministic under rerun,
- event payload deterministic under declared comparison contract,
- inherited carry-forward surfaces unchanged,
- event layer additive and non-overriding.

Runtime expected-set note:
- exact historical S032 two-row equality is not required when Appendix-E fail-closed guards remain satisfied.
- accepted runtime expected set is versioned under:
  - `p22_appendix_e_runtime_expected_set_v3_stable_broadening_fullmatrix`
  - expected positives:
    - `fs0p00-tb0p50-ss0p08-sl0p35::cell1`
    - `fs0p00-tb0p50-ss0p08-sl0p35::cell4`
    - `fs0p10-tb0p50-ss0p08-sl0p50::cell1`
    - `fs0p10-tb0p50-ss0p08-sl0p50::cell4`

Interpretation boundary:
- pilot success means runtime semantic acknowledgment exists under bounded event semantics,
- pilot success does not imply split occurrence, split execution, or claim-lane promotion.

Planned execution sequence:
1. `E0` event policy lock artifact (`p22_appendix_c_event_policy_report_only_v1`).
2. `E1` runtime field wiring + event-gate call in `simulation-v22-cuda.py`.
3. `E2` event pilot runner for summary + row table emission.
4. `E3` determinism/non-override checks.
5. `E4` authoritative pilot evidence root over stable + controls + sentinels.

---

## Appendix F - Bounded Closure-Assisted Support Bifurcation (Next Semantic Wave)

Purpose:
define the first bounded runtime consequence layer after Appendix E event emission, while remaining explore-only, non-promotion, and split-operator-free.

### F.1 Scope and semantic posture

This wave introduces a new policy family:
- witness policy (witness positivity),
- event policy (semantic-event admissibility),
- action policy (bounded runtime consequence).

The first action mode is:
- `closure_assisted_support_bifurcation_preview`

Meaning:
- runtime computes authoritative daughter targets and support-bifurcation previews,
- runtime emits bounded preview consequences,
- runtime does not execute a split operator,
- runtime does not mutate split semantics,
- runtime does not override shadow labels or split-block taxonomy.

### F.2 Action policy artifact

Declare a new action policy id:
- `p22_appendix_c_action_policy_bifurcation_preview_v1`

The policy must pin:
1. allowed witness policy ids,
2. allowed event policy id,
3. admissible tranches (first wave: stable trusted anchors only),
4. prohibited tranches (interface-replacement, blocked partial, negative controls),
5. allowed runtime action cap (`bifurcation_preview_only`).

Policy-lock hard-fail:
- any preview-positive negative-control row is a wave-level hard fail.

### F.3 Event/action separation and ladders

Event layer remains governed by Appendix E:
- `appendix_c_event_status` semantics do not change in Appendix F.

Action status ladder (`appendix_c_action_status`):
1. `none`
2. `candidate`
3. `bifurcation_preview_only`

Action ladder (`appendix_c_action_runtime_action`):
1. `none`
2. `emit_only`
3. `bifurcation_preview_only`

First-wave cap:
- maximum action is `bifurcation_preview_only`.

Still prohibited:
- `seed_daughters`,
- `mutate_support`,
- `execute_split`.

### F.4 Runtime consequence contract

For rows passing all action-policy gates, runtime may emit bounded preview fields such as:
- `appendix_c_action_policy_id`
- `appendix_c_action_status`
- `appendix_c_action_reason`
- `appendix_c_action_runtime_action`
- `appendix_c_action_packet_admissible`
- `appendix_c_action_packet_admissibility_reason`
- `appendix_c_action_matched_baseline_id`
- `appendix_c_action_mechanical_neutrality_expected`
- `appendix_c_action_mechanical_neutrality_observed`
- `appendix_c_action_primary_daughter_count`
- `appendix_c_action_primary_daughter_centroids`
- `appendix_c_action_primary_daughter_strengths`
- `appendix_c_action_preview_support_bbox`
- `appendix_c_action_preview_nonleaking`

`appendix_c_action_preview_support_bbox` definition (first wave):
- bbox of the constructed preview support envelope around authoritative primary daughter centroids on the declared authoritative surface.

Authoritative/comparison boundary:
- comparison-only alternate daughter previews may be emitted for diagnostics,
- comparison previews may not override authoritative preview payloads.

Critical boundary:
- emitted preview fields remain mechanically neutral to PDE evolution in this first wave.

### F.5 Strict activation gate

All of the following must pass:
1. witness positive under pinned witness policy,
2. event-positive under pinned event policy,
3. stable trusted-anchor regime,
4. Route-B support present,
5. window-stability support present,
6. topology compatibility pass,
7. primary daughter-target semantics admissible,
8. failure/uncertainty code in allowed set,
9. packet-level action admissibility summary is positive (`appendix_c_action_packet_admissible=true`),
10. packet not blocked,
11. packet not interface-replacement,
12. packet not negative control.

If any condition fails:
- `appendix_c_action_status=none`
- `appendix_c_action_runtime_action=none`

### F.6 First-wave test tranche

Acceptance tranche:
- stable trusted anchors,
- negative controls.

Optional debug sentinels:
- interface-replacement,
- blocked partial.

Debug sentinels are not counted in acceptance unless explicitly re-versioned.

### F.7 Required checks for the first wave

1. action remains stable-only (no non-stable preview action),
2. primary daughter-target coherence under declared primary semantics,
3. no actionable preview leakage on event-negative rows,
4. classification and payload determinism across reruns,
5. inherited carry-forward surfaces remain additive/unchanged,
6. no hidden PDE mutation versus matched non-preview baseline,
7. no upstream witness/event surface drift when preview is enabled, except additive action-layer payload emission.

### F.8 Minimal success criterion

This wave passes only if:
- preview action appears only on admissible stable rows,
- negative controls remain preview-negative,
- preview daughter targets are coherent and non-leaking,
- runtime remains deterministic,
- packet-level positivity is interpreted only through the declared packet reducer policy (sparse step-positive packets may still classify packet-positive by contract),
- inherited surfaces remain additive and unchanged,
- PDE mechanics remain unchanged,
- no split semantics are introduced.

### F.9 Execution plan (W0-W4)

1. `W0` action policy lock:
- create `p22_appendix_c_action_policy_bifurcation_preview_v1.json`.

2. `W1` runtime wiring:
- add action-layer fields in `simulation-v22-cuda.py` after event resolution.

3. `W2` preview runner:
- add runner over stable anchors + negative controls, with summary + per-row action reports.

4. `W3` invariance checks:
- no PDE mutation,
- no non-stable preview action,
- no inherited-surface drift,
- deterministic preview payloads.

5. `W4` authoritative evidence root:
- emit one authoritative preview-wave evidence root and close first bounded-action wave.

### F.10 Explicit non-claim boundary

Passing Appendix F means:
- witness -> event -> bounded runtime consequence is operational.

Passing Appendix F does not mean:
- split occurrence,
- split execution,
- claim-lane promotion,
- state-mutating support bifurcation.

Next candidate wave after F:
- `closure_assisted_support_bifurcation_seedable_v1` (still pre-split-operator).

---

## Appendix G - Closure-Assisted Support Bifurcation Seedable

Purpose:
promote Appendix F preview-only consequences into bounded actionable support consequences, while remaining explore-only, fail-closed, and still below full split execution semantics.

Namespace note:
- policy/runtime/artifact identifiers remain in the `appendix_c_*` namespace by design.
- Paper 22 Appendix G extends the established Appendix-C semantic lineage; it does not rename the lineage per appendix letter.

Boundary progression:
- Appendix F: descriptive preview-only bounded consequence.
- Appendix G: bounded actionable seedability / support-affecting consequence.
- Appendix H: split-era observer validation after support-affecting semantics exist.
- Proposal: Appendix I (true split-semantics contract) followed by Appendix I-Exec (first execution wave).

### G.1 Core semantic meaning

Seedable in Appendix G means:
- authoritative daughter/support targets are eligible closure-assistance or support-placement loci,
- runtime may instantiate bounded support-assistance or seed placements under policy,
- runtime still does not claim split occurrence, support severance, daughter realization, or split-operator execution.

This is the first non-purely descriptive runtime-consequence wave.

### G.2 Scope and semantic posture

Appendix G introduces a new action-policy family:
- witness policy: witness positivity and fit semantics,
- event policy: semantic-event admissibility,
- action policy: seedable bounded runtime consequence.

First action mode:
- `closure_assisted_support_bifurcation_seedable`

Operational intent:
- actionability extends beyond preview payloads,
- support-affecting consequences become runtime-eligible on strict gate pass,
- execution remains fail-closed and tranche-restricted.

### G.3 Required prohibitions (still out of scope)

Appendix G must still prohibit:
- full split operator execution,
- support severance as a state transition,
- lineage bifurcation as executed simulator state mutation,
- autonomous daughter state objects or daughter lifecycle state,
- claim-lane promotion,
- silent reinterpretation of carry-forward no-split observer surfaces as split certification,
- unconstrained daughter spawning or open-ended support mutation.

### G.4 Action policy artifact

Declare action policy id:
- `p22_appendix_c_action_policy_bifurcation_seedable_v1`

Policy must pin:
1. allowed witness policy ids,
2. allowed event policy id lineage,
3. required Appendix-F action policy lineage:
   - seedable-positive action is admissible only when packet is preview-admissible under the pinned approved Appendix-F lineage,
4. admissible tranches (first seedable wave: stable trusted anchors only),
5. prohibited tranches (interface-replacement, blocked partial, negative controls),
6. max runtime action cap (`bifurcation_seedable_only`),
7. packet-level reducer policy and admissibility semantics,
8. allowed failure/uncertainty codes for seedable action.

Hard-fail policy rules:
- any seedable-positive non-stable row is wave-level hard fail,
- any seedable-positive negative-control row is wave-level hard fail.

### G.5 Runtime fields and action layer

Appendix G keeps event-layer semantics unchanged and extends action layer with seedable-status fields:
- `appendix_c_action_policy_id`
- `appendix_c_action_status`
- `appendix_c_action_reason`
- `appendix_c_action_runtime_action`
- `appendix_c_action_packet_admissible`
- `appendix_c_action_packet_admissibility_reason`
- `appendix_c_action_mechanical_neutrality_expected`
- `appendix_c_action_mechanical_neutrality_observed`
- `appendix_c_action_primary_daughter_count`
- `appendix_c_action_primary_daughter_centroids`
- `appendix_c_action_primary_daughter_strengths`
- `appendix_c_action_support_seed_count`
- `appendix_c_action_support_seed_footprints`
- `appendix_c_action_support_seed_strengths`
- `appendix_c_action_support_seed_nonleaking`
- `appendix_c_action_support_seed_budget`
- `appendix_c_action_support_seed_budget_policy_id`

Action status ladder extension:
1. `none`
2. `candidate`
3. `bifurcation_preview_only`
4. `bifurcation_seedable_only`

Action runtime ladder extension:
1. `none`
2. `emit_only`
3. `bifurcation_preview_only`
4. `bifurcation_seedable_only`

### G.6 Strict seedable activation gate

All must pass:
1. witness positive under pinned witness policy,
2. event-positive under pinned event policy,
3. preview-action admissible under pinned Appendix-F action policy lineage,
4. stable trusted-anchor regime,
5. Route-B support present,
6. window-stability support present,
7. topology compatibility pass,
8. primary daughter-target semantics admissible,
9. packet-level action admissibility summary positive,
10. seed budget and placement bounds satisfied,
11. packet not blocked,
12. packet not interface-replacement,
13. packet not negative control,
14. failure/uncertainty code in allowed set.

Any failure forces:
- `appendix_c_action_status=none`
- `appendix_c_action_runtime_action=none`
- explicit fail-closed reason code.

Downgrade rule:
- preview-positive / seedable-negative packets remain valid Appendix-F preview packets.
- such packets must not be reinterpreted as seedable-positive.

### G.7 Proof obligations for Appendix G

Appendix G passes only if all are satisfied:
1. Stable-only admissibility persists.
2. No leakage to interface-replacement, blocked partial, or negative controls.
3. Actionable daughter/support targets remain coherent:
   - bounded count,
   - bounded placement,
   - deterministic provenance,
   - no primary/secondary target inversion.
4. Mechanical boundedness holds:
   - no blow-up,
   - no uncontrolled support drift,
   - no runaway accumulation loops,
   - cumulative seed footprint over time remains policy-bounded,
   - no hidden policy bypass.
5. Observer dual-track discipline holds:
   - frozen no-split baseline observers are carried,
   - split-aware/support-aware observers are emitted and compared explicitly.
6. Fail-closed execution discipline holds on any invalid policy/lineage/tranche/geometry/support condition.

### G.8 Observer dual-track requirement

Once seedable action is enabled:
- legacy no-split observer surfaces remain carried as baseline observers,
- split-aware/support-aware observer surfaces become mandatory,
- success criteria may not be defined solely by legacy no-split instrumentation.

Non-blocking legacy-observer rule:
- disagreement from legacy observer surfaces is diagnostic and must be reported,
- legacy-observer disagreement alone may neither suppress nor certify seedable action unless governing policy explicitly declares such behavior.

This prevents false closure from observer-stack mismatch.

### G.9 Execution plan (G0-G6)

1. `G0` seedable action-policy lock:
- create `p22_appendix_c_action_policy_bifurcation_seedable_v1.json`.

2. `G1` runtime field wiring:
- extend `simulation-v22-cuda.py` with seedable action fields and bounded support-affecting emission path.

3. `G2` strict gate runner:
- add seedable gate validation runner over stable + negative acceptance tranche, with optional debug sentinels.

4. `G3` observer dual-track runner:
- emit paired baseline-observer vs split-aware/support-aware observer reports.

5. `G4` mechanical boundedness/invariance checks:
- no uncontrolled support drift,
- bounded seed budget enforcement,
- deterministic classification and payload,
- no split-operator semantics introduction.

6. `G5` authoritative evidence root:
- emit immutable root and acceptance summary with required paired comparisons:
  - `seedable_off` vs `seedable_on`,
  - `baseline_observer` vs `split_aware_observer`.

7. `G6` closure decision:
- close Appendix G only on proof-obligation satisfaction.

### G.10 Minimal success criterion

Appendix G passes only if:
- seedable action appears only on admissible stable rows,
- prohibited tranches remain seedable-negative,
- support-affecting consequences are bounded, coherent, and deterministic,
- observer dual-track validation passes,
- carry-forward + Appendix F surfaces remain additive and non-overridden,
- no split operator or split-runtime state transition is introduced.

### G.11 Explicit non-claim boundary

Passing Appendix G means:
- bounded support-affecting seedability is operational under strict policy.

Passing Appendix G does not mean:
- split occurrence certification,
- split execution,
- support severance,
- autonomous daughter state realization,
- lineage bifurcation as executed simulator transition,
- claim-lane promotion.

---

## Appendix H - Split-Era Instrumentation Validation

Purpose:
validate the observer and diagnostic stack once bounded support-affecting seedability exists, while remaining explore-only, fail-closed, and still below true split execution semantics.

Boundary progression:

* Appendix F: descriptive preview-only bounded consequence.
* Appendix G: bounded actionable seedability / support-affecting consequence.
* Appendix H: split-era instrumentation validation after support-affecting semantics exist.
* Proposal: Appendix I (true split-semantics contract) followed by Appendix I-Exec (first execution wave).

### H.1 Core semantic meaning

Appendix H means:

* frozen pre-split instrumentation is carried forward unchanged as baseline observer stack,
* split-aware instrumentation is introduced alongside it,
* explicit divergence between baseline and split-aware observer stacks is measured and reported,
* observer truth is revalidated before any true split execution semantics are introduced.

Appendix H does not mean:

* split occurrence claim,
* split execution,
* support severance,
* lineage transition,
* autonomous daughter realization.

This is the first instrumentation-validation wave in which the system must no longer assume that legacy no-split observers remain semantically sufficient.

### H.2 Scope and semantic posture

Appendix H introduces an instrumentation-validation policy family:

* witness policy: witness positivity and fit semantics,
* event policy: semantic-event admissibility,
* preview action policy: Appendix F bounded preview consequence lineage,
* seedable action policy: Appendix G bounded support-affecting lineage,
* instrumentation policy: split-era observer validation and divergence accounting.

First instrumentation mode:

* `split_era_instrumentation_validation`

Operational intent:

* carry frozen pre-split instrumentation without reinterpretation,
* emit split-aware instrumentation in parallel,
* compare observer stacks explicitly,
* classify agreement, bounded divergence, drift, and replacement need,
* prohibit silent retrofitting of split-era semantics to old no-split surfaces.

### H.3 Required prohibitions (still out of scope)

Appendix H must still prohibit:

* full split operator execution,
* support severance as a state transition,
* lineage bifurcation as executed simulator mutation,
* claim-lane promotion,
* silent reinterpretation of baseline no-split observer outputs as split certification,
* silent replacement of legacy observer surfaces without explicit divergence reporting,
* unconstrained observer-surface proliferation without policy pinning.

### H.4 Instrumentation policy artifact

Declare instrumentation policy id:

* `p22_appendix_c_instrumentation_policy_split_era_validation_v1`

Policy must pin:

1. allowed witness policy ids,
2. allowed event policy id lineage,
3. allowed Appendix-F preview action policy lineage,
4. allowed Appendix-G seedable action policy lineage,
5. admissible validation tranche (first wave: stable trusted anchors + selected prohibited/control comparators),
6. required observer families:

   * frozen legacy no-split observers,
   * split-aware/support-aware observers,
7. divergence classification policy,
8. observer-surface replacement/advisory policy,
9. allowed failure/uncertainty codes for instrumentation validation,
10. authoritative acceptance path vs comparator/probe path policy,
11. sampled-step denominator contract for divergence-rate accounting,
12. reinterpretation status enum lock,
13. cross-cell parity requirement (`cell1` and `cell4` both required in authoritative acceptance),
14. lineage resolution from policy artifacts only (no hardcoded lineage constants in runtime),
15. cadence robustness audit contract:

   * authoritative cadence set locked to `{5,10}`,
   * cadence `1` is escalation-only and non-authoritative unless explicitly promoted by a new policy version,
   * per-cell stage-drop accounting required across witness/event/packet-admissible/seedable reductions.

Hard-fail policy rules:

* any authoritative acceptance that depends only on legacy observer success is wave-level hard fail,
* any seedable/split-aware positive conclusion inferred without emitting required split-aware surfaces is wave-level hard fail,
* any silent disagreement suppression is wave-level hard fail.

### H.5 Runtime fields and instrumentation layer

Appendix H keeps witness/event/action semantics unchanged and extends instrumentation reporting with validation fields:

* `appendix_c_instrumentation_policy_id`
* `appendix_c_instrumentation_mode`
* `appendix_c_instrumentation_status`
* `appendix_c_instrumentation_reason`
* `appendix_c_instrumentation_authoritative_case`
* `appendix_c_instrumentation_non_authoritative_probe_case`
* `appendix_c_instrumentation_legacy_observer_emitted`
* `appendix_c_instrumentation_split_aware_observer_emitted`
* `appendix_c_instrumentation_observer_agreement_class`
* `appendix_c_instrumentation_observer_divergence_count`
* `appendix_c_instrumentation_observer_divergence_report_id`
* `appendix_c_instrumentation_validation_path`
* `appendix_c_instrumentation_sample_denominator_kind`
* `appendix_c_instrumentation_legacy_only_forbidden`
* `appendix_c_instrumentation_route_semantics_status`
* `appendix_c_instrumentation_window_semantics_status`
* `appendix_c_instrumentation_topology_semantics_status`
* `appendix_c_instrumentation_blocked_semantics_status`
* `appendix_c_instrumentation_replacement_needed`
* `appendix_c_instrumentation_replacement_scope`
* `appendix_c_instrumentation_diagnostic_only_disagreement`
* `appendix_c_instrumentation_acceptance_eligible`
* `appendix_c_instrumentation_classification_determinism_pass`
* `appendix_c_instrumentation_semantic_projection_determinism_pass`
* `appendix_c_instrumentation_cell_parity_required`
* `appendix_c_instrumentation_cell_parity_pass`

Mandatory on every instrumentation row artifact:
* `appendix_c_instrumentation_authoritative_case`
* `appendix_c_instrumentation_non_authoritative_probe_case`

Required reinterpretation enum lock for authoritative acceptance surfaces:
* `appendix_c_instrumentation_route_semantics_status`
* `appendix_c_instrumentation_window_semantics_status`
* `appendix_c_instrumentation_topology_semantics_status`
* `appendix_c_instrumentation_blocked_semantics_status`
must use only:
* `preserved`
* `drifted`
* `replaced`
* `transitional`

Instrumentation status ladder:

1. `none`
2. `baseline_only`
3. `dual_track_emitted`
4. `divergence_reported`
5. `split_era_validated`

Instrumentation runtime ladder:

1. `none`
2. `emit_baseline_only`
3. `emit_dual_track`
4. `emit_dual_track_with_divergence_report`
5. `split_era_validation_only`

### H.6 Strict split-era instrumentation activation gate

#### H.6a Authoritative acceptance path

All must pass:

1. witness/event/preview/seedable lineage valid under policy artifacts only,
2. packet in authoritative validation tranche,
3. required baseline observer surfaces present,
4. required split-aware observer surfaces present,
5. divergence classification policy present,
6. sampled-step denominator contract present,
7. observer-stack provenance complete,
8. authoritative/non-authoritative case labeling complete,
9. legacy-only success path forbidden,
10. packet-level validation admissibility positive,
11. cell1/cell4 parity coverage present,
12. cadence in authoritative set `{5,10}`,
13. failure/uncertainty code in allowed set.

Any failure forces:

* `appendix_c_instrumentation_status=none`
* `appendix_c_instrumentation_acceptance_eligible=false`
* explicit fail-closed reason code.

#### H.6b Comparator/probe path

Comparator/probe cases may:

* emit dual-track observers,
* emit divergence reports,
* remain non-authoritative,
* remain excluded from acceptance accounting by rule.

Comparator/probe cases must never become acceptance-eligible merely because both observer stacks emitted.

### H.7 Proof obligations for Appendix H

Appendix H passes only if all are satisfied:

1. Frozen legacy baseline observers remain emitted and readable.
2. Split-aware observers are emitted on all authoritative validation cases.
3. Divergences are explicit, bounded, and classified:

   * agreement,
   * bounded divergence,
   * drift,
   * replacement required.
4. Legacy-only success criteria are forbidden.
5. Route/window/topology semantics are revalidated explicitly under split-era conditions.
6. Old blocked semantics are revalidated explicitly and may only become transitional under declared policy and evidence.
7. Observer validation remains deterministic:

   * `classification_determinism_pass=true`,
   * `semantic_projection_determinism_pass=true`,
   * exact-geometry hash may be emitted as diagnostic-only and is non-authoritative.
8. No witness/event/action semantics are overridden by instrumentation layer.
9. No split-runtime semantics are introduced.
10. Sampled-step denominator semantics are fixed and policy-locked.
11. Cross-cell parity holds across `cell1` and `cell4` authoritative cases.
12. Cadence robustness is audited on authoritative cadences `{5,10}` with explicit stage-drop accounting:

   * witness-sampled positive,
   * event-positive sampled,
   * packet-admissible,
   * seedable-positive.
13. Cadence `1` is not required for Appendix H acceptance and remains escalation-only.

### H.8 Observer dual-track requirement

Once bounded support-affecting seedability exists:

* frozen no-split observer surfaces remain mandatory as baseline observers,
* split-aware/support-aware observer surfaces remain mandatory,
* divergence between stacks must be emitted explicitly,
* success criteria may not be defined solely by legacy no-split instrumentation,
* disagreement may be diagnostic-only or advisory unless an explicit policy promotes it to a blocking condition.

This prevents forcing split-era semantics to conform to the old no-split observer stack.

### H.9 Semantic reinterpretation requirement

Appendix H must explicitly audit whether old regime labels still mean the same thing once split-era semantics are present.

At minimum, it must test:

* whether route semantics preserve meaning,
* whether window-stability semantics preserve meaning,
* whether topology compatibility semantics preserve meaning,
* whether old `blocked` classifications remain truly blocked or should instead be labeled transitional under split-era conditions.

Any reinterpretation must be:

* explicit,
* policy-versioned,
* evidence-backed,
* non-silent.

All reinterpretation outputs must use fixed status enums only:

* `preserved`
* `drifted`
* `replaced`
* `transitional`

No free-text status values may be used for authoritative acceptance surfaces.

### H.10 Execution plan (H0-H6)

1. `H0` instrumentation boundary lock:

* create `p22_appendix_c_split_era_instrumentation_boundary_lock_v1.json`.

2. `H1` instrumentation policy lock:

* create `p22_appendix_c_instrumentation_policy_split_era_validation_v1.json`.

3. `H2` runtime field wiring:

* extend `simulation-v22-cuda.py` with split-era instrumentation fields and divergence-report plumbing.

4. `H3` strict dual-track validation runner:

* run authoritative validation over stable trusted anchors plus selected prohibited/control comparators,
* run authoritative cadence matrix at `{5,10}` only.

5. `H4` semantic reinterpretation runner:

* route/window/topology/blocked meaning checks under split-era conditions,
* explicit baseline-vs-split-aware comparison outputs,
* cadence robustness reinterpretation report for `{5,10}` with per-cell stage-drop accounting.

6. `H5` authoritative evidence root:

* emit immutable root with summary, rows, and divergence reports,
* exclude non-authoritative probe cases from acceptance accounting.

7. `H6` closure decision:

* close Appendix H only if all proof obligations are satisfied.

### H.11 Minimal success criterion

Appendix H passes only if:

* all authoritative cases emit both baseline and split-aware observer stacks,
* divergences are explicit and deterministic,
* authoritative acceptance and comparator/probe paths are explicitly separated,
* legacy-only acceptance is forbidden,
* lineage checks use policy-pinned artifacts only (no hardcoded lineage constants),
* denominator semantics for divergence rates are fixed and reported,
* both `cell1` and `cell4` are covered in authoritative acceptance,
* cadence robustness audit passes for authoritative cadence set `{5,10}`,
* cadence `1` remains escalation-only and excluded from authoritative acceptance accounting unless policy-versioned,
* semantic reinterpretation checks pass for route/window/topology/blocked surfaces,
* observer validation remains additive and non-overriding,
* no split operator or split-runtime state transition is introduced,
* acceptance accounting excludes non-authoritative probe cases.

### H.12 Explicit non-claim boundary

Passing Appendix H means:

* split-era instrumentation is validated for the bounded pre-execution regime.

Passing Appendix H does not mean:

* split occurrence certification,
* split execution,
* support severance,
* lineage bifurcation as executed simulator transition,
* autonomous daughter realization,
* claim-lane promotion.

## Proposal: Appendix I - True Split-Semantics Contract and Execution Proposal

Purpose:
define the first explicit runtime contract under which bounded pre-split semantics may become a true split event, while remaining policy-pinned, fail-closed, tranche-restricted, and non-promoted unless explicitly re-versioned.

Boundary progression:

* Appendix F: descriptive preview-only bounded consequence.
* Appendix G: bounded actionable seedability / support-affecting consequence.
* Appendix H: split-era instrumentation validation.
* Proposal: Appendix I (true split-semantics contract), with execution realized only in Appendix I-Exec.

### I.1 Core semantic meaning

A true split event in Appendix I means:

* a previously unified parent support/identity basin is declared to have crossed from connected pre-split differentiation into executed daughter-support semantics,
* the runtime performs an explicit, policy-authorized split state transition,
* daughter supports are instantiated as runtime state (not merely previewed or seeded),
* parent-to-daughter continuity is recorded explicitly,
* `split_semantics` is no longer `"none"` for the affected packet/run-state.

Appendix I does not mean unrestricted branching. First-wave posture remains:

* explore-only,
* stable-tranche-only,
* fail-closed,
* heavily policy-bounded.

### I.2 Theory-to-runtime bridge

RC Appendix C provides the local onset model:

* attractors correspond to nondegenerate local minima,
* onset occurs through codimension-one degeneracy,
* one soft direction emerges,
* for `mu > 0`, daughter minima appear near symmetric offsets along that soft direction.

Paper 22 already uses this chain for witness positivity, daughter-target prediction, preview consequence, seedable support consequence, and split-era instrumentation validation.

Appendix I strengthens this into an execution rule:

* true split execution is admissible only when Appendix-C-style daughter-basin birth is already supported by the witness/event/preview/seedable stack and split-era instrumentation has been validated on that regime.

### I.3 Required policy family

Appendix I introduces a split-execution policy layer on top of existing policies:

* witness policy: normal-form positivity and fit semantics,
* event policy: semantic-event admissibility,
* preview action policy: Appendix F lineage,
* seedable action policy: Appendix G lineage,
* instrumentation policy: Appendix H lineage,
* split execution policy: Appendix I true split semantics.

Declare split execution policy id:

* `p22_appendix_c_split_execution_policy_v1`

Policy must pin:

1. allowed witness policy ids,
2. allowed event policy lineage,
3. required preview action policy lineage,
4. required seedable action policy lineage,
5. required instrumentation policy lineage,
6. admissible execution tranche,
7. allowed daughter-count semantics,
8. support severance/partition rule,
9. parent-to-daughter continuity rule,
10. reversibility policy,
11. fail-closed blocking policy,
12. execution boundedness policy.

### I.4 Definition of a true split event

A row/packet may count as a true split event only if all hold:

1. witness-positive under pinned witness policy,
2. event-positive under pinned event policy,
3. preview-positive under pinned Appendix F lineage,
4. seedable-positive under pinned Appendix G lineage,
5. split-era instrumentation validated under pinned Appendix H lineage,
6. packet in admissible stable execution tranche,
7. primary daughter-target semantics admissible,
8. daughter supports instantiable under bounded support contract,
9. parent support partition/severance admissible under declared execution rule,
10. continuity record writable without ambiguity,
11. failure/uncertainty code in allowed execution set,
12. no execution block active.

This is the first stage where packet-positive alone is insufficient; explicit execution eligibility is required.

### I.5 Runtime state changes

Appendix I must explicitly define runtime state mutation at execution:

* `split_semantics` transitions from `"none"` to a versioned executed mode (for example `executed_bifurcation_split_v1`),
* parent state emits `split_executed=true` and deterministic `split_event_id`,
* daughter supports instantiate as explicit runtime state objects,
* support ownership/continuity mapping emits with execution,
* parent support status updates under declared execution rule,
* lineage graph updates with parent->daughter edges.

### I.6 Split execution ladders

Split status ladder:

1. `none`
2. `candidate`
3. `preview_only`
4. `seedable_only`
5. `execution_eligible`
6. `split_executed`

Split runtime ladder:

1. `none`
2. `emit_only`
3. `bifurcation_preview_only`
4. `bifurcation_seedable_only`
5. `split_execution_prepare_only`
6. `execute_split`

### I.7 Daughter-support instantiation contract

For each executed split:

* daughter count must be bounded and policy-pinned,
* first-wave recommendation: exactly `2` daughters,
* daughter supports instantiate from authoritative primary daughter centroids,
* secondary targets may remain diagnostic-only and cannot override primary targets,
* support footprints, support strengths, and support ownership must emit,
* autonomous daughter state is created only at Appendix I stage.

### I.8 Parent-to-daughter continuity contract

Emit continuity fields for each executed split:

* `appendix_c_split_event_id`
* `appendix_c_split_parent_identity_id`
* `appendix_c_split_daughter_identity_ids`
* `appendix_c_split_continuity_policy_id`
* `appendix_c_split_support_partition_policy_id`
* `appendix_c_split_reversibility_policy_id`

Continuity contract must define:

* inherited vs reinitialized observables,
* coherence budget/support mass allocation,
* parent post-execution role (retained shell, partitioned, or replaced).

### I.9 Reversibility policy

Appendix I must pin one explicit execution reversibility mode:

* `irreversible`
* `reversible_with_merge_contract`
* `reversible_diagnostic_only_not_enabled`

First-wave recommendation:

* use `irreversible` unless a merge contract is already defined and validated.

### I.10 Fail-closed blocking and downgrade

Execution must fail closed if any execution prerequisite fails, including:

* tranche/prohibition violations,
* missing instrumentation validation,
* ambiguous daughter instantiation,
* ambiguous continuity mapping,
* boundedness/budget violations,
* reliance on legacy-only or probe-only evidence.

Failure consequences:

* no split execution,
* `split_semantics` unchanged,
* explicit fail-closed reason code,
* downgrade to prior admissible stage (`seedable_only` or `preview_only`) when appropriate.

### I.11 Instrumentation and observability after execution

Appendix I requires post-execution observer discipline:

* execution never certified by legacy-only observers,
* split-aware observer stack remains mandatory,
* post-execution divergence reports remain required,
* baseline observers may be carried but are non-authoritative for split execution truth.

### I.12 Boundedness and conservation discipline

Execution must preserve boundedness/conservation contracts:

* no unbounded support-mass creation,
* daughter allocation obeys declared partition/conservation rule,
* no execution path violates boundedness assumptions established in F/G/H,
* pre/post support-balance diagnostics must emit.

### I.13 Minimal first-wave scope

Narrow `I-v1` scope recommendation:

* stable trusted anchors only,
* decisive packet family only,
* exactly two daughters,
* irreversible execution,
* deterministic continuity records,
* no merge contract,
* no claim-lane promotion.

### I.14 Execution plan (I0-I7)

1. `I0` split semantic boundary lock:

* create `p22_appendix_c_true_split_boundary_lock_v1.json`.

2. `I1` split execution policy lock:

* create `p22_appendix_c_split_execution_policy_v1.json`.

3. `I2` runtime field wiring:

* add `appendix_c_split_*` fields to `simulation-v22-cuda.py`.

4. `I3` dry-run execution / prepare-only mode:

* verify execution bookkeeping without runtime mutation.

5. `I4` bounded execution runner:

* allow actual executed split only on narrow stable tranche.

6. `I5` post-execution invariance / boundedness checks:

* support budget partition,
* continuity-record determinism,
* no uncontrolled daughter proliferation,
* no invalid support severance behavior.

7. `I6` observer truth after execution:

* verify H-validated observer stack remains valid post-execution.

8. `I7` authoritative closure root:

* emit immutable execution evidence root.

### I.15 Minimal success criterion

Appendix I passes only if:

* true split execution occurs only on admissible stable rows,
* daughter instantiation is deterministic and bounded,
* parent-to-daughter continuity is recorded deterministically,
* support partition/severance obeys declared policy,
* fail-closed blocking prevents prohibited execution,
* post-execution observers remain valid under H-validated stack,
* no unbounded support or identity proliferation occurs.

### I.16 Explicit non-claim boundary

Passing Appendix I means:

* the simulator implements a first bounded, policy-governed true split execution contract.

Passing Appendix I does not mean:

* general split theory is complete,
* all RC Appendix C regimes are covered,
* merge/reversal is solved,
* claim-lane promotion is licensed by default.

## Appendix I-Exec - First Execution Wave (True Split-Semantics Contract and First Execution Proposal)

Purpose:
define the first explicit runtime contract under which bounded pre-split semantics may become a true executed split event, while remaining policy-pinned, fail-closed, tranche-restricted, and explore-only in its first wave.

Boundary progression:

* Appendix F: descriptive preview-only bounded consequence.
* Appendix G: bounded actionable seedability / support-affecting consequence.
* Appendix H: split-era instrumentation validation.
* Appendix I-Exec: first bounded execution wave under the Proposal: Appendix I contract.

### I.1 Core semantic meaning

A true split event in Appendix I-Exec means:

* a packet/run-state that previously remained in pre-execution semantics now crosses into an explicit executed split state,
* authoritative execution truth is expressed by `appendix_c_split_status=split_executed` plus `appendix_c_split_runtime_action=execute_split` (legacy `split_semantics` metadata may remain `"none"` in current `v22` and is non-authoritative for I-Exec truth),
* daughter supports are instantiated as runtime state rather than previewed or seeded only,
* parent-to-daughter continuity is recorded explicitly,
* support/identity consequences become executed state-transition semantics.

Appendix I-Exec does not mean:

* unrestricted branching,
* unconstrained daughter proliferation,
* automatic claim-lane promotion,
* generalization beyond the declared first-wave execution tranche.

### I.2 Theory-to-runtime bridge

The RC Appendix C theorem gives the local birth geometry of daughter basins:

* one soft direction emerges at the codimension-one onset,
* the quartic normal form governs local structure,
* for `mu > 0`, daughter minima appear near symmetric offsets along the soft direction.

Appendix I-Exec preserves continuity with F/G/H:

> true split execution is admissible only when Appendix-C-style daughter-basin birth is already supported by the pinned witness/event/preview/seedable stack and when split-era instrumentation has been validated on that regime.

### I.3 New policy family

Declare a new policy family:

* witness policy,
* event policy,
* preview action policy,
* seedable action policy,
* instrumentation policy,
* split execution policy.

Declare split execution policy id:

* `p22_appendix_c_split_execution_policy_v1`

The policy must pin:

1. allowed witness policy ids,
2. allowed event policy lineage,
3. required Appendix-F preview lineage,
4. required Appendix-G seedable lineage,
5. required Appendix-H instrumentation lineage,
6. admissible execution tranche,
7. daughter-count semantics,
8. support partition/severance rule,
9. parent-to-daughter continuity rule,
10. parent post-split lifecycle enum mode,
11. reversibility rule,
12. fail-closed blocking rule,
13. execution boundedness rule,
14. post-execution observer rule,
15. `appendix_c_split_packet_reducer_policy_id`,
16. `appendix_c_split_sampling_cadence_policy_id`,
17. authoritative cadence rule (default `[10]`),
18. comparator cadence rule (default `[5]`),
19. cadence `1` escalation-only rule (non-authoritative unless separately re-versioned),
20. split execution policy-schema validation contract (required keys, enums, and cadence/reducer locks must validate before runtime gate evaluation),
21. cadence-role semantics must remain non-flattened (`authoritative`, `comparator`, and `escalation-only` are distinct policy roles and may not be merged into one flat allowed set in authoritative execution paths).

### I.4 Definition of a true split event

A packet/run-state may count as a true split event only if all hold:

1. witness positive under pinned witness policy,
2. event positive under pinned event policy,
3. preview-positive under pinned Appendix-F lineage,
4. seedable-positive under pinned Appendix-G lineage,
5. split-era instrumentation validated under pinned Appendix-H lineage,
6. packet in admissible stable execution tranche,
7. primary daughter target semantics admissible,
8. daughter supports can be instantiated under bounded support contract,
9. support partition/severance is admissible under declared execution rule,
10. parent-to-daughter continuity record is writable without ambiguity,
11. execution failure/uncertainty code is in allowed set,
12. no execution block is active,
13. cadence/reducer policy constraints pass.

Any failure forces:

* `appendix_c_split_status=none`
* `appendix_c_split_runtime_action=none`
* `split_semantics` unchanged
* explicit fail-closed reason code,
* `prerequisites_missing_not_attempted` when execution was not attempted because prerequisites were not satisfied.

### I.5 Runtime state changes and two-phase commit

Appendix I-Exec must define exact state change under a two-phase commit contract:

* phase 1: `split_execution_prepare_only`
* phase 2: `execute_split`

Prepare-only must emit:

* `appendix_c_split_prepare_hash`

Execute is allowed only if:

* `appendix_c_split_prepare_hash_match_required=true`
* `appendix_c_split_prepare_hash_match_pass=true`
* no relevant policy ids changed between prepare and execute,
* no packet/step/parent identity inputs changed between prepare and execute,
* no execution-block flag changed between prepare and execute.

Canonical `prepare_hash` contract must be fixed and deterministic:

* input key ordering is canonical and policy-pinned,
* float serialization uses one declared rounding contract,
* inputs include `run_id`, `packet_id`, `step`, `parent_identity_id`,
* inputs include all pinned policy ids (`witness/event/preview/seedable/instrumentation/split/reducer/cadence`),
* inputs include declared execution inputs (`primary daughter targets`, `support partition mode`, `parent lifecycle enum`, `reversibility mode`),
* clock/random/device-order-dependent inputs are forbidden.

`appendix_c_split_prepare_hash` and `appendix_c_split_event_id` must be produced from one shared canonical ordered input-contract implementation used by both runtime and policy-validation code.

At minimum, execution changes:

* split execution-layer truth from pre-execution to executed mode (`appendix_c_split_status=split_executed`, `appendix_c_split_runtime_action=execute_split`); in current `v22` realization legacy `split_semantics` metadata remains unchanged and non-authoritative for execution truth,
* parent runtime state to `split_executed=true` with deterministic `appendix_c_split_event_id`,
* daughter supports from implicit/seedable loci to explicit runtime state objects,
* lineage/continuity graph to include parent -> daughter edges,
* support ownership bookkeeping according to declared execution policy.

### I.6 Split status and runtime ladders

Split status ladder:

1. `none`
2. `candidate`
3. `preview_only`
4. `seedable_only`
5. `execution_eligible`
6. `split_executed`

Split runtime ladder:

1. `none`
2. `emit_only`
3. `bifurcation_preview_only`
4. `bifurcation_seedable_only`
5. `split_execution_prepare_only`
6. `execute_split`

### I.7 Daughter-support instantiation contract

For each executed split:

* daughter count must be bounded and policy-pinned,
* first wave restricts to exactly `2`,
* daughter supports instantiate from authoritative primary daughter centroids,
* secondary target semantics may be diagnostic-only and cannot override primary targets,
* support footprints, support strengths, support ownership, and daughter ids must emit,
* autonomous daughter state is created only at Appendix I-Exec stage.

### I.8 Parent-to-daughter continuity contract

For every executed split, emit:

* `appendix_c_split_event_id`
* `appendix_c_split_parent_identity_id`
* `appendix_c_split_daughter_identity_ids`
* `appendix_c_split_continuity_policy_id`
* `appendix_c_split_support_partition_policy_id`
* `appendix_c_split_reversibility_policy_id`

`appendix_c_split_event_id` must be deterministically derived from fixed execution inputs and pinned policy ids only (no clock-derived, random, or device-order-dependent ids).

Continuity must state:

* inherited vs reinitialized parent observables,
* support/coherence budget allocation,
* parent post-execution lifecycle enum value:
* `parent_supervisory_shell`
* `parent_depleted_shell`
* `parent_partitioned`
* `parent_replaced`,
* daughter identity inheritance/new-tag rule.

### I.9 Reversibility contract

Allowed reversibility values:

* `irreversible`
* `reversible_with_merge_contract`
* `diagnostic_only_reversible_not_enabled`

First-wave recommendation: `irreversible`.

### I.10 Support partition / severance contract

Allowed first-wave execution modes may include:

* `partition_parent_support_into_two_daughters`
* `instantiate_two_daughters_from_parent_shell_retained`
* `instantiate_two_daughters_with_parent_shell_depleted`

Disallowed in first-wave:

* unconstrained severance,
* support creation without boundedness accounting,
* open-ended daughter spawning.

Contract must state:

* support allocation rule,
* support budget conservation/boundedness rule,
* post-execution diagnostics,
* execution failure conditions when partition cannot be resolved.

### I.11 Fail-closed blocking

Execution must fail closed if any of these hold:

* packet outside execution tranche,
* prohibited regime label,
* missing Appendix-H validation,
* ambiguous daughter instantiation,
* ambiguous continuity mapping,
* support partition violates boundedness policy,
* execution exceeds daughter-count or support-budget bounds,
* authoritative evidence contaminated by probe-only rows,
* required lineage/policy/reducer/cadence contract missing,
* prepare-hash match required but not satisfied.

Failure forces:

* no executed split,
* `split_semantics` unchanged,
* explicit fail-closed reason,
* downgrade to seedable-only or preview-only when earlier-stage conditions still hold.

### I.12 Observability and non-override after execution

Appendix I-Exec requires:

* legacy no-split observers may still emit as baseline,
* split-aware observers remain mandatory,
* execution may not be certified by legacy-only surfaces,
* authoritative execution accounting excludes probe rows by rule.

Split-aware observer outputs remain authoritative for execution semantics; legacy observers remain supplemental baseline surfaces and may not silently downgrade split-aware execution truth.

Execution may add `appendix_c_split_*` surfaces and mutate execution-scoped split state, but must not rewrite prior-layer truth fields (`witness`, `event`, `preview`, `seedable`, `instrumentation`).

### I.13 Boundedness, cumulative limits, and determinism scope

Execution must remain bounded per-step and cumulatively:

* `cumulative_support_budget_used <= cumulative_support_budget_cap`
* `cumulative_daughter_count <= cumulative_daughter_count_cap`
* no uncontrolled daughter proliferation,
* no runaway execution loop,
* no boundedness-contract violations inherited from F/G/H.

Run-scope cumulative boundedness must be enforced against one authoritative accumulator source of truth, not inferred from per-step pass counts.

Authoritative determinism is required on matched device mapping, matched cadence policy, matched reducer policy, and matched execution policy ids:

* `classification_determinism_pass=true`
* `semantic_projection_determinism_pass=true`

Cross-device geometry/hash differences may be emitted as diagnostic-only and remain non-authoritative unless separately promoted by policy.

### I.14 First-wave execution tranche

First-wave Appendix I-Exec is narrow:

* stable trusted anchors only,
* decisive packet family only,
* exactly two daughters,
* irreversible execution,
* deterministic continuity records,
* no merge contract,
* no claim-lane promotion,
* no broader regime generalization.

### I.15 Runtime fields

Appendix I-Exec should add:

* `appendix_c_split_policy_id`
* `appendix_c_split_packet_reducer_policy_id`
* `appendix_c_split_sampling_cadence_policy_id`
* `appendix_c_split_status`
* `appendix_c_split_reason`
* `appendix_c_split_runtime_action`
* `appendix_c_split_execution_eligible`
* `appendix_c_split_prepare_hash`
* `appendix_c_split_prepare_hash_match_required`
* `appendix_c_split_prepare_hash_match_pass`
* `appendix_c_split_prepare_hash_rounding_contract_id`
* `appendix_c_split_event_id`
* `appendix_c_split_parent_identity_id`
* `appendix_c_split_daughter_identity_ids`
* `appendix_c_split_daughter_count`
* `appendix_c_split_parent_post_split_lifecycle`
* `appendix_c_split_support_partition_mode`
* `appendix_c_split_support_partition_budget`
* `appendix_c_split_support_partition_nonleaking`
* `appendix_c_split_reversibility_mode`
* `appendix_c_split_post_execution_observer_validated`
* `appendix_c_split_cumulative_support_budget_used`
* `appendix_c_split_cumulative_support_budget_cap`
* `appendix_c_split_cumulative_daughter_count`
* `appendix_c_split_cumulative_daughter_count_cap`
* `appendix_c_split_fail_closed`
* `appendix_c_split_fail_closed_reason`

### I.16 Execution plan (I0-I7)

1. `I0` split semantic boundary lock

* create `p22_appendix_c_true_split_boundary_lock_v1.json`.

2. `I1` split execution policy lock

* create `p22_appendix_c_split_execution_policy_v1.json`.
* pin reducer/cadence policy ids and authoritative cadence default `[10]`.

3. `I2` runtime field wiring

* add `appendix_c_split_*` fields to `simulation-v22-cuda.py`.

4. `I3` dry-run execution / prepare-only mode

* verify execution bookkeeping without runtime mutation.
* compute deterministic `appendix_c_split_prepare_hash`.
* run golden transition fixture set:
* one `execution_eligible` (prepare-only positive),
* one `split_executed`,
* one downgraded `seedable_only`,
* one prohibited-tranche hard fail.
* enforce invariant: `execute_split` is blocked if any execution-policy-relevant id differs from prepare-time ids.

5. `I4` bounded execution runner

* allow `execute_split` only on narrow stable tranche with successful prepare-hash match.

6. `I5` post-execution boundedness / continuity checks

* support budget partition and cumulative boundedness checks,
* continuity determinism,
* no uncontrolled daughter proliferation,
* no invalid support severance,
* exact zero executed splits in interface/blocked/negative/probe tranches.

7. `I6` post-execution observer validation

* verify H-validated observer stack still works after execution,
* verify lower-layer truth fields remain non-overridden.

8. `I7` authoritative closure root

* emit immutable execution evidence root.

### I.17 Minimal success criterion

Appendix I-Exec passes only if:

* executed split occurs only on admissible stable rows,
* prepare-hash match passes for every executed split,
* precondition-missing non-attempted cases remain explicitly fail-closed (`expected_prepare_hash_missing` / compatibility `prepare_mode_required`) and remain distinct from attempted-and-failed execution (`prepare_hash_mismatch_execute`),
* daughter instantiation is deterministic and bounded,
* parent-to-daughter continuity and lifecycle enum are deterministic,
* support partition/severance obeys declared policy,
* executed split count in interface/blocked/negative/probe tranches is exactly `0`,
* lower-layer truth surfaces remain non-overridden post-execution,
* authoritative determinism holds on matched device mapping,
* cross-device geometry/hash differences remain diagnostic-only unless separately promoted,
* no unbounded support or identity proliferation occurs.

### I.18 Explicit non-claim boundary

Passing Appendix I-Exec means:

* the simulator implements a first bounded, policy-governed true split execution contract.

Passing Appendix I-Exec does not mean:

* all RC Appendix C cases are covered,
* merge/reversal is solved,
* general split theory is complete,
* claim-lane promotion is licensed by default.

### I.19 Status note (2026-03-21)

Appendix I-Exec first-wave closure is complete at authoritative root:

* `outputs/p22/S106-e057-i16-appendixia-i7-long-horizon-21e-2026-03-21-r2`

Evidence posture:

* `all_pass=true` over the long-horizon (`700` step) I7 packaging run,
* both authoritative cells execute exactly one bounded true split per run (`r1/r2`) under matched-device determinism,
* prepare-only lanes remain non-committing,
* mismatch-hash and missing-hash controls remain fail-closed with zero committed execution,
* probe comparator rows remain fail-closed and excluded from authoritative accounting,
* post-execution split-aware observer truth remains authoritative while legacy-only certification is forbidden.
* implementation-code-path lock (`S113` addendum in `22D`):
  - executed-vs-nonexecuted comparator on matched envelope shows non-split surfaces unchanged,
  - differences are confined to `appendix_c_split_*` fields,
  - split execution commit is currently downstream semantic/state bookkeeping and does not feed back into `C` evolution law in `v22` I-Exec v1.

Interpretation lock:

* Appendix I-Exec is closed as a bounded, explore-only, policy-locked true split execution contract for the admissible stable tranche,
* this does not claim general split completeness across all regimes.

## Proposal: Appendix J - Split-Feedback Geometry Contract

Purpose:
define the first contract in which committed split state becomes causally effective in subsequent `C` evolution, while remaining policy-pinned, fail-closed, tranche-restricted, and explore-only in the first feedback-coupled wave.

Boundary progression:

* Appendix F: descriptive preview-only bounded consequence.
* Appendix G: bounded actionable seedability / support-affecting consequence.
* Appendix H: split-era instrumentation validation.
* Appendix I-Exec: bounded true split execution contract (semantic commit layer).
* Appendix J-Exec: first feedback-coupled split wave (semantic commit + post-split dynamical feedback).

### J.1 Core semantic meaning

Appendix J means:

* true split remains hash-gated, bounded, and policy-pinned,
* split commit creates a persistent post-event feedback state,
* feedback state is read by core evolution on subsequent steps,
* executed and non-executed lanes are no longer expected to remain identical on all non-split fields after activation.

Appendix J does not mean:

* unrestricted branching,
* unrestricted topology-changing reflexivity,
* automatic claim-lane promotion,
* merge/reversal semantics without separate versioning.

### J.2 Theory-to-runtime bridge

Appendix C normal-form witness outputs already provide the operational tuple:

* critical point `x_s`,
* soft direction `e_1`,
* fitted `mu`, `sigma`,
* predicted daughter offsets near:
  * `x_± = x_s ± sqrt(mu/(2*sigma)) * e_1`.

Appendix I-Exec used this chain to authorize semantic split commit.
Appendix J extends the same chain to initialize and latch a post-split feedback state that modifies subsequent evolution.

### J.3 New policy family

Declare feedback execution policy id:

* `p22_appendix_c_split_feedback_execution_policy_v1`

Policy must pin:

1. inherited witness/event/preview/seedable/instrumentation/split-execution lineages,
2. feedback activation latency rule,
3. feedback-state persistence rule (state remains active until explicit termination policy),
4. ownership-mask / footprint construction rule,
5. feedback coupling rule for core operator path,
6. first-wave feedback mode id (`masked_flux_coefficients_v1`),
7. feedback termination policy id,
8. divergence-threshold contract for executed-vs-nonexecuted comparisons,
9. conservation/partition boundedness rule,
10. fail-closed feedback disable rule,
11. post-feedback observer validation rule,
12. determinism scope for feedback-coupled runs.

### J.4 Split event vs split state (explicit separation)

Appendix J requires explicit separation:

* split event: cadence-gated certification and commit,
* split state: persistent latched state used by core evolution.

Contract:

* event may remain sampled-step gated,
* latched split state persists across unsampled steps until explicit termination policy disables it,
* core reads split state every step after activation,
* no cadence-flicker semantics are allowed.
* `dt`-collapse is not a required activation precondition.
* J4 validation must include both envelope classes:
  * collapse-style envelope,
  * non-collapse envelope,
  and require the same `t*+1` latch/no-flicker causal-onset contract in both.

### J.5 Runtime state additions

Add persistent feedback fields:

* `appendix_c_split_feedback_active`
* `appendix_c_split_feedback_activation_step`
* `appendix_c_split_feedback_policy_id`
* `appendix_c_split_feedback_mode`
* `appendix_c_split_feedback_parent_lifecycle_enum`
* `appendix_c_split_feedback_owner_mask_digest`
* `appendix_c_split_feedback_daughter_footprint_digest`
* `appendix_c_split_feedback_coefficient_map_digest`
* `appendix_c_split_feedback_fail_closed`
* `appendix_c_split_feedback_fail_closed_reason`

These fields are additive and must not rewrite historical split event/commit surfaces.

### J.6 Feedback law scope (first wave)

First-wave J should stay narrow:

* keep one-field `C` evolution (no multi-field daughter PDE in first wave),
* insert coupling in `compute_flux` / `rhs_C` operator path,
* use one feedback mode only (policy-pinned): `masked_flux_coefficients_v1`,
* enforce support partition and boundedness contracts from split commit lineage.

Reference feedback law form (policy-bounded):

* `dC/dt = div(D_split(x; M+/-) * grad(C)) + F_split(C, grad(C), ...; M+/-)`

Activation rule:

* commit at sampled step `t*`,
* no retroactive change to already computed `C(t*)`,
* feedback active from `t*+1`.

### J.7 Fail-closed and boundedness

Any invalid feedback prerequisites force:

* `appendix_c_split_feedback_active=false`,
* explicit fail-closed reason,
* feedback coupling disabled in core while preserving split event history and split commit history.

Boundedness must hold per-step and cumulatively:

* no unbounded support budget growth,
* no unbounded daughter/support proliferation,
* no policy-bypass feedback loop,
* no prohibited/probe tranche leakage.

### J.8 Observability requirements

Post-feedback observer contract:

* split-aware observers remain authoritative,
* legacy-only certification remains forbidden,
* divergence reports remain explicit and deterministic,
* authoritative accounting excludes probe rows by enforced rule.

Key J acceptance delta vs I-Exec:

* matched-envelope executed vs non-executed lanes must diverge in non-split field evolution post-activation using a pinned divergence-threshold contract.

### J.9 Execution plan (J0-J7)

1. `J0` feedback semantic boundary lock
   * create `p22_appendix_c_split_feedback_geometry_boundary_lock_v1.json`.
2. `J1` feedback policy lock
   * create `p22_appendix_c_split_feedback_execution_policy_v1.json`.
3. `J2` runtime latched-state wiring
   * add `appendix_c_split_feedback_*` fields and provenance.
4. `J3` core coupling insertion
   * read feedback state inside `compute_flux` / `rhs_C` path.
5. `J4` sampled-certification vs persistent-state validation
   * prove no cadence flicker and `t*+1` causal onset in both collapse and non-collapse envelopes.
6. `J5` bounded feedback execution runner
   * admissible stable tranche only; prohibited/control/probe execute count remains zero.
7. `J6` post-feedback divergence validation
   * require non-split field divergence on matched executed vs non-executed comparator lanes.
8. `J7` conservation/observer closure root
   * boundedness, determinism, observer truth, authoritative packaging.

### J.10 Minimal success criterion

Appendix J-Exec passes only if:

* split executes only on admissible stable rows,
* latched feedback state is deterministic and activates at `t*+1`,
* feedback persists across unsampled steps,
* sampled-certification/persistent-state contract holds in both collapse and non-collapse envelopes (with no pre-activation non-split divergence and post-activation onset at/after `t*+1`),
* executed vs non-executed matched-envelope lanes diverge in at least one pinned non-split field family after `t*+1`,
* the same divergence family is absent before activation (up to pinned tolerance),
* prohibited/control/probe executed-feedback counts remain exactly zero,
* conservation/partition/budget boundedness holds,
* split-aware post-feedback observers remain authoritative and deterministic,
* lower-layer truth fields remain non-overridden.

### J.11 Explicit non-claim boundary

Passing Appendix J means:

* a first bounded, policy-governed split-feedback execution contract exists.

Passing Appendix J does not mean:

* unrestricted topology-changing reflexivity is solved,
* general split completeness across all regimes is established,
* merge/reversal is solved,
* claim-lane promotion is licensed.

### J.12 Status note

* proposal active; staged implementation in progress.
* policy-tier rule (tracked across `22/22A/22D`):
  - default Appendix-J operation uses the broader machinery-validation policy lane (plumbing/latching/coupling/fail-closed/determinism proof),
  - strict `21/21E` init-field phenomenology policy is the escalation lane for theory-lineage proof tranches when event scarcity/non-admission blocks proof targets under the broader lane,
  - passing the broader lane is not by itself certification of canonical `21/21E` phenomenology alignment.
  - every new Appendix-J evidence root must label which tier was used (`machinery-validation` vs `21/21E-phenomenology`) and whether escalation was invoked.
* applied tier usage (latest):
  - `S117` ran under `machinery-validation` tier for J3 architecture/coupling proof,
  - `S119`/`S120` ran under strict `21/21E-phenomenology` tier (escalation applied) for init-field video-lane split visualization.
* `J0` completed:
  - boundary policy: `p22_appendix_c_split_feedback_geometry_boundary_lock_v1`
  - authoritative root: `outputs/p22/S114-e061-i17-appendixje-j0-boundary-lock-2026-03-23-r1`
* `J1` completed:
  - feedback policy: `p22_appendix_c_split_feedback_execution_policy_v1`
  - envelope lock: full `21E` section `0.A` baseline envelope pinned via `p22_baseline_envelope_lock_policy_v1` requirement
  - lineage lock: explicit dependency on `Appendix I-Exec` / `Appendix I-A acceptance` via `S106*` authoritative family (`S106-r2` decisive root, `all_pass=true`)
  - authoritative root: `outputs/p22/S115-e062-i17-appendixje-j1-feedback-policy-lock-2026-03-23-r1`
* `J2` completed:
  - runtime wiring: `simulation-v22-cuda.py` emits additive `appendix_c_split_feedback_*` fields after split-layer resolution
  - validator: `experiments/scripts/p22_j2_runtime_wiring_validation.py`
  - authoritative root: `outputs/p22/S116-e063-i17-appendixje-j2-runtime-wiring-2026-03-23-r1`
  - summary: `reports/p22_j2_runtime_wiring_validation_summary_v1.json`
  - verdict: `all_pass=true`
* `J3` completed:
  - core coupling: `simulation-v22-cuda.py` reads latched split-feedback state in `compute_flux` / `rhs_C`
  - validator: `experiments/scripts/p22_j3_core_coupling_validation.py`
  - authoritative root: `outputs/p22/S117-e064-i17-appendixje-j3-core-coupling-2026-03-23-r1`
  - summary: `reports/p22_j3_core_coupling_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - lock points:
    - non-retroactive commit step at `t*` (`split_executed` row remains `feedback_active=false`),
    - feedback activation at `t*+1`,
    - persistent core coupling on subsequent steps (no cadence flicker),
    - matched rerun determinism (`r1/r2`) and full `21E` envelope pin pass.
* causal-onset evidence lock (`S121`, strict `21/21E-phenomenology` tier):
  - compare `prepare` (no-change lane) vs `execute-r1` (changed-field lane) for `S119`/`S120`,
  - pre-activation non-split deltas are exactly zero on pinned families,
  - post-activation non-split deltas are sustained and non-zero (`dt`, `dCdt_flux_rms`, `gradC_*`, spark proxy concentration),
  - activation timing matches contract (`cell1`: split `20` -> active `21`; `cell4`: split `10` -> active `11`),
  - coupling remains latched (`cell1` fraction `0.9714`, `cell4` fraction `0.9857`).
* `J4` completed:
  - validator: `experiments/scripts/p22_j4_sampled_certification_persistent_state_validation.py`
  - authoritative root: `outputs/p22/S137-e077-i17-appendixje-j4-sampled-persistent-2026-03-23-r1`
  - summary: `reports/p22_j4_sampled_certification_persistent_state_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - closure highlights:
    - split certification remains cadence-gated (non-`none` split statuses occur only on sampled steps),
    - prepare lanes may contain multiple sampled `execution_eligible` rows without commit (`split_executed` absent), activation step, or feedback-active suffix,
    - activation remains `t*+1` and feedback stays latched as contiguous suffix (no cadence strobing),
    - pre-commit event-failure context keeps feedback inactive with explicit reason,
    - dual-envelope parity passes with same latch/onset contract (`collapse` via `S119/S120`, `noncollapse` via `S136`).
* `J5` completed:
  - machinery-validation root (`120`-step):
    - `outputs/p22/S138-e078-i17-appendixje-j5-bounded-feedback-2026-03-23-r1`
  - authoritative long-horizon closure root (`700`-step):
    - `outputs/p22/S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2`
  - closure highlights (`S141`):
    - stable execute lanes commit exactly one split per run (`execute_action_fraction=1/700`),
    - feedback active suffix remains high and stable (`cell1=0.9714`, `cell4=0.9857`),
    - cumulative committed maxima bounded (`daughter_count_max=2.0`, `support_budget_used_max=2.0`),
    - negative control long run remains fully dark (`none=700`, execute fraction `0.0`).
* `J6` completed (strict `21/21E-phenomenology` tier):
  - runner: `experiments/scripts/p22_j6_post_feedback_divergence_validation.py`
  - authoritative root: `outputs/p22/S139-e079-i17-appendixje-j6-post-feedback-divergence-2026-03-23-r1`
  - summary: `reports/p22_j6_post_feedback_divergence_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - closure highlights:
    - matched execute vs prepare comparator lanes pass pinned-family divergence checks,
    - pre-activation tolerance remains zero-exceedance on pinned families,
    - first exceedance aligns with activation (`cell1: 21`, `cell4: 11`),
    - observer divergence reporting remains deterministic and split-aware authoritative.
* `J7` completed:
  - runner: `experiments/scripts/p22_j7_conservation_observer_closure_runner.py`
  - superseded initial root (checker comparator mismatch): `outputs/p22/S140-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r1`
  - authoritative corrected root: `outputs/p22/S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2`
  - summary: `reports/p22_j7_conservation_observer_closure_summary_v1.json`
  - verdict: `all_pass=true`
  - closure highlights:
    - `all_cases_basic_pass=true`,
    - `stable_execute_bounded_suffix_pass=true`,
    - `matched_rerun_determinism_pass=true`,
    - `negative_control_long_dark_pass=true`,
    - `negative_control_comparator_dark_pass=true`,
    - `authoritative_probe_exclusion_flag_pass=true`.
* identity-impact addendum completed (paired with `S141`):
  - runner: `experiments/scripts/p22_j_identity_impact_analysis.py`
  - summary: `outputs/p22/S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2/reports/p22_j_identity_impact_summary_v1.json`
  - highlights:
    - pre-activation identity tolerance passes (`max_abs_delta=0`) for both decisive cells,
    - first identity divergence is at/after activation (`cell1: 634`, `cell4: 496`),
    - execute-lane identity determinism passes (`r1/r2`) for both cells,
    - identity-impact interpretation bucket is explicit (`no_identity_change` / `no_meaningful_identity_change` / `meaningful_identity_change`), with current default-threshold result: `meaningful_identity_change` for both cells.
* readback split-vs-nosplit addendum completed (paired analysis on existing roots):
  - runner: `experiments/scripts/p22_j_readback_split_vs_nosplit_analysis.py`
  - summary root: `outputs/p22/S149-e082-i17-appendixje-readback-split-vs-nosplit-analysis-2026-03-24-r1`
  - summary: `reports/p22_j_readback_split_vs_nosplit_analysis_summary_v1.json`
  - highlights:
    - compares matched `prepare` (split-disabled) vs `execute` (split-enabled) lanes on `S141 cell1/cell4` and `S136 cell1`,
    - preserves exact-zero pre-activation deltas on pinned families and reports post-activation divergence metrics for `c_field`, readback telemetry, and `dt`,
    - records stronger post-activation readback divergence on `S141` and weaker-but-nonzero divergence on `S136`.
* Appendix J-Exec first wave closure status:
  - `J0..J7` closed with authoritative evidence under pinned policy/cadence/envelope lineage.
  - closure interpretation lock:
    - Appendix J-Exec is closed as a bounded, feedback-coupled split contract on the authoritative `700`-step `21/21E`-aligned tier,
    - committed split feedback changes subsequent continuum evolution under the locked Appendix-J contract,
    - closure remains within explicit non-claim boundary (no unrestricted topology-changing reflexivity / general split completeness claim).
* operational checklist lives in `22A` under:
  * `Appendix J-E) Split-Feedback Geometry Contract Implementation Checklist`.
