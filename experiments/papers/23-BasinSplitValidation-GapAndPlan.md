# Paper 23 - Basin Birth Validation: Theory-to-Code Bridge After P22 (GapAndPlan)

**Date:** 2026-03-24  
**Companion Inputs:**
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`
- `experiments/papers/22D-NormalFormWitness-ExperimentationLog.md` (`S141`, `S143`, `S145`, `S149`, `S150`, `S151`, `S152`)
- `experiments/papers/23D-BasinSplitValidation-ExperimentationLog.md`
- `2025-11-RC-IdentityChoiceAbundance.md` (Appendix C normal-form bifurcation anchor)

**Companion Checklist:**
- `experiments/papers/23A-BasinSplitValidation-ImplementationChecklist.md`

## 1) Why Paper 23 Exists (After P22)

Paper 22 closed the execution staircase through `J`:

- semantic split commit (`I-Exec`) is closed,
- feedback-coupled post-split evolution (`J-Exec`) is closed,
- long-horizon boundedness/determinism holds (`S141` at `700`, `S150` at `1000`),
- prepare-vs-execute divergence is causal (zero pre-activation, nonzero post-activation).

What remains open is not execution mechanics. It is the **theory bridge**:

**Does the observed split-feedback behavior satisfy formal basin-birth conditions from RC Appendix C, or only produce split-consistent morphology under bounded policy?**

Paper 23 is the basin-proof layer on top of closed P22 execution.

## 2) Scope, Status, and Non-Goals

**Status:** explore-only, diagnostic, non-promotion.

**Locked non-goals:**
- no claim-lane promotion,
- no silent reinterpretation of P22 split execution as formal basin birth,
- no policy widening without explicit versioning.

**Allowed in P23:**
- basin-count observers,
- Hessian/degeneracy diagnostics,
- daughter localization vs normal-form prediction,
- persistence/re-merge validation.

## 3) Theory Anchor (RC Appendix C)

Paper 23 keeps the theorem in scope, not as decoration:

1. near onset, a codimension-one degeneracy produces a soft mode,
2. local normal form predicts daughter minima emergence for post-onset parameter sign,
3. daughter geometry is structured (not random spark pixels),
4. persistent daughter basins are the meaningful target, not transient neck morphology.

Paper 23 must therefore demonstrate **turnability**:
- theorem objects can be instantiated from runtime data,
- instantiation is deterministic,
- outputs are auditable and comparable across matched runs.


## 3A) Primitive grid-geometric objects

Before asking whether “one basin became two,” we must define what the basin object is on a discrete simulation field. The starting point is the RC support picture: the realized spatial domain is not assumed in advance, but is derived from the support of coherence; identity basins are connected components of that realized support. In the continuum statement, this is the role of $\Omega_t=\mathrm{supp}\,C(\cdot,t)$ and its connected components $B_i(t)$. Paper 23 must now translate that ontology into an explicit detector on an $X\times X$ grid.

Let $\Omega_h \subset \mathbb Z^2$ be the simulation grid, and let $S:\Omega_h\to\mathbb R$ be the declared observation surface for basin analysis. This surface must be pinned by policy and may be the raw field $C$, a smoothed field, or a declared surrogate surface, but only one surface may be authoritative within a decision table. The sign convention is also policy-pinned per run family: a basin is defined either as minima of a declared potential-like surface or maxima of a declared support/coherence-like surface, and this choice may not vary within one authoritative decision table. All basin decisions are made on the policy-pinned preprocessed surface

$$
\widetilde S = \mathcal P(S;\theta_{\mathrm{prep}}),
$$

where $\mathcal P$ is the declared preprocessing map. No later basin claim may silently mix raw and processed surfaces.

We distinguish the following primitive objects.

### 3A.0 Compositional primitive vocabulary parity

Paper 23 must stay aligned with the five-primitives vocabulary in `papers/2026-02-ComposingCells.md`:

* basin,
* plateau,
* valley,
* ridge,
* saddle.

The current basin/split ontology in this paper already covers basin/valley/ridge/saddle behavior strongly through support, extremum, barrier/neck, and persistence logic. The explicit parity gap to close is **plateau** as a first-class primitive, rather than leaving flat-support multi-center structure implicit under connected multi-center/subbasin language only.

Required plateau semantics:

* low-gradient shared support region,
* can host multiple internal centers/basins,
* does not imply separator completion by itself.

Required plateau outputs (explore-only, non-certifying):

* `primitive_plateau_count`
* `primitive_plateau_area`
* `primitive_plateau_center_count`
* `plateau_contains_multiple_basins_flag`
* `plateau_gradient_flatness_score`

Required plateau relation surfaces:

* `relation_supports_plateau_basin_i_basin_j`
* `plateau_encloses_substructure`
* `plateau_separator_absent_flag`

These additions remain under fail-closed policy lineage and may not bypass Level-C gate discipline.

### 3A.1 Support set

Define the active support set

$$
A_h := \{x\in\Omega_h : Q(x)\ge \tau_{\mathrm{supp}}\},
$$

where $Q$ and $\tau_{\mathrm{supp}}$ are detector-policy quantities. $Q$ may equal $\widetilde S$ directly, or another declared support quantity derived from the same authoritative surface.

The support set is the discrete analogue of the realized RC domain. It answers the question: **where does the field count as present at all?**

### 3A.2 Support component

A **support component** is a connected component of $A_h$ under the declared connectivity convention (4-neighbor or 8-neighbor, pinned by policy).

This is the outermost topological unit. A support component is not yet a basin. One support component may contain:

* one basin,
* several subbasin candidates,
* or several true basin regions.

This distinction is essential. “One connected support component” does not imply “one basin.”

### 3A.3 Local extremum candidate

A point $x\in\Omega_h$ is a **local extremum candidate** of $\widetilde S$ if it satisfies the policy-pinned neighborhood criterion in its local neighborhood $N_r(x)$. Depending on the declared sign convention, this is either a local minimum or a local maximum.

A local extremum candidate is only a primitive feature. It is not yet evidence of daughter-basin birth.

### 3A.4 Noise extremum

A local extremum candidate is a **noise extremum** if it fails one or more promotion criteria:

* minimum area,
* minimum prominence / barrier depth,
* minimum persistence,
* merge-distance stability,
* representative-point stability.

Noise extrema may exist inside a basin without increasing basin count. This is how we distinguish a rough or noisy basin from a true multi-basin configuration.

### 3A.5 Basin region

A **basin region** is a connected region $B\subseteq A_h$ associated with a detector-stable dominant extremum such that:

1. $B$ lies inside one support component,
2. $B$ passes minimum-area and prominence rules,
3. its representative extremum is stable under the declared neighborhood rule,
4. it is separated from neighboring basin regions by a valid barrier / saddle / neck criterion,
5. it satisfies the persistence filter.

Thus a basin is not defined by extremum count alone. It is an extremum-supported, detector-stable, persistent connected region.

### 3A.6 Connected multi-center basin

A **connected multi-center basin** is a support component that contains two or more non-noise extremum candidates, but still only one basin region under the declared detector, because valid basin separation is not yet established.

This corresponds to connected two-lobe / necked morphology: structurally differentiated, but not yet a true two-basin state. This matches the Paper 22 distinction between local onset, connected post-onset morphology, and actual separation. 

### 3A.7 Subbasin candidate

A **subbasin candidate** is a detector-stable internal region inside a support component that satisfies local extremum and local prominence conditions, but has not yet been promoted to a full basin region because one or more criteria remain unresolved:

* insufficient barrier depth,
* insufficient persistence,
* unresolved merge-distance ambiguity,
* unresolved partition inside the enclosing support component.

This notion is required because the field may contain a cluster of meaningful internal regions inside a larger support component without those regions yet counting as distinct daughter basins.

### 3A.8 True two-basin separation

A **true two-basin separation** is present when, under the declared surface and detector policy:

1. two basin regions $B_1,B_2$ exist,
2. each passes area, prominence, representative-point, and persistence criteria,
3. the regions are separated by a valid barrier / saddle / neck criterion,
4. the separation persists for the declared hold / duty-cycle window,
5. the configuration is not invalidated by immediate or short-window remerge.

This is the first state that may support explore-only Level-C evidence.

---

## 3B) Mathematical decision quantities

The basin detector must emit explicit, policy-pinned quantities. Basin count may never be inferred from visual appearance alone.

### 3B.1 Support and component counts

Let

$$
N_{\mathrm{supp}}(t) := \#{\text{support components at step }t}.
$$

This is the count of outer support components.

Let

$$
N_{\mathrm{basin}}(t) := \#{\text{basin regions at step }t}.
$$

This is the count of detector-valid persistent basin regions.

The distinction between (N_{\mathrm{supp}}) and (N_{\mathrm{basin}}) is mandatory.

### 3B.2 Extremum prominence / barrier depth

For each extremum candidate $x_k$, define its prominence or barrier depth $p_k$ relative to neighboring candidates under the declared sign convention. Promotion beyond noise requires

$$
p_k \ge \tau_{\mathrm{prom}}.
$$

This prevents shallow spikes from being interpreted as daughter-basin evidence.

### 3B.3 Basin area

For each basin region $B_k$, define

$$
\mathrm{area}(B_k)=|B_k|,h^2
\qquad\text{or}\qquad
\mathrm{area_frac}(B_k)=\frac{|B_k|}{|\Omega_h|}.
$$

Promotion to basin status requires

$$
\mathrm{area}(B_k)\ge \tau_{\mathrm{area}}.
$$

### 3B.4 Neck / bridge statistic

For two neighboring internal regions $R_i,R_j$, define a neck or bridge statistic $w_{ij}$ under the declared detector. This may be:

* bridge thickness,
* minimum saddle-strip width,
* or a declared equivalent separator measure.

Distinct basin promotion requires not only two internal regions, but a valid separator condition such as

$$
w_{ij}\le \tau_{\mathrm{neck}}
$$

together with prominence and persistence support.

### 3B.5 Persistence / duty cycle

For any basin-class candidate $B_k(t)$, define:

* hold length $L_k$,
* duty cycle $D_k$ over a declared window.

Persistent basin status requires

$$
L_k \ge \tau_{\mathrm{hold}}
\quad\text{and/or}\quad
D_k \ge \tau_{\mathrm{duty}}.
$$

This explicitly filters transient fragmentation.

### 3B.6 Representative-point rules

Every basin or subbasin candidate must emit a representative point under the declared policy:

* centroid,
* deepest minimum / highest maximum,
* or both.

This is necessary for stable localization comparison against predicted daughters.

### 3B.7 Hierarchy quantities

At each sampled step, the detector must emit:

* number of support components,
* number of basin regions,
* number of subbasin candidates,
* number of noise extrema,
* representative points,
* prominence values,
* area values,
* neck / barrier statistics,
* persistence counters.

This hierarchy is the authoritative primitive output on which later shape or level decisions are built.

---

## 3C) Algorithmic interpretation rule

At each sampled step, Paper 23 defines the basin observer in the following order.

### Step 1: Construct the authoritative analysis surface

Build $\widetilde S$ from the declared observation surface and preprocessing policy.

### Step 2: Construct support

Build $A_h$ using the declared support rule, then compute all support components under the pinned connectivity convention.

### Step 3: Detect primitive extremum candidates

Detect local extremum candidates on $\widetilde S$ using the declared neighborhood rule.

### Step 4: Remove noise extrema

Filter candidates using:

* prominence threshold,
* minimum-area threshold,
* merge-distance rule,
* persistence / stability rule.

Surviving candidates are either basin-region seeds or subbasin candidates.

### Step 5: Partition each support component

Within each support component, classify internal structure into one of:

* one basin region,
* connected multi-center basin,
* subbasin-candidate cluster,
* two or more true basin regions.

This step is where one distinguishes “rough single basin” from “multiple internal candidates” from “true separated daughters.”

### Step 6: Emit hierarchical state

Emit per-step state:

* support component ids,
* basin region ids,
* subbasin candidate ids,
* noise extremum ids,
* representative points,
* transition events.

### Step 7: Only then apply higher-level morphology labels

No later morphology, localization, degeneracy, or persistence label may bypass this primitive grid-geometric layer.

---

## 3D) Consequence for later shape and level claims

Later shape labels are not primitive facts. They are statements about the evolution of the primitive grid-geometric objects above.

Thus labels such as:

* `single_basin_compact`,
* `connected_two_lobe`,
* `necked_preseparation`,
* `two_basin_separated_transient`,
* `two_basin_separated_persistent`

must be interpreted as claims about:

* support components,
* basin regions,
* subbasin candidates,
* and noise extrema
  under the declared detector.

This yields the following interpretation order:

1. **Primary geometric ontology**

   * support component,
   * basin region,
   * subbasin candidate,
   * noise extremum.

2. **Primary certifying channels**

   * basin-count transition,
   * barrier / neck separation,
   * persistence / remerge.

3. **Supporting theorem-bridge channels**

   * critical-region center $x_s$,
   * local Hessian $H$,
   * soft mode $e_1$,
   * $(\mu,\sigma)$ fit,
   * predicted-vs-observed daughter localization.

4. **Interpretive side channels**

   * geometry divergence,
   * identity-impact,
   * readback,
   * dt behavior.

Therefore:

* two extrema do not imply two basins,
* two subbasin candidates do not yet imply daughter-basin birth,
* and one support component may still contain meaningful internal structure without qualifying as two basins.

Only after the primitive grid-geometric layer is fixed can the later taxonomy and Level-C decision be interpreted non-ambiguously.

## 4) Theory-to-Code Bridge Contract

Paper 23 defines a bridge contract from theorem quantities to runtime estimators:

1. `x_s` (critical region center):
   - estimated from local low-gradient region near split-candidate support.
   - selection rule must be policy-pinned:
     - centroid of maximal low-gradient connected component, or
     - argmin of smoothed gradient norm in candidate region, or
     - declared weighted-center rule.
2. `H` (local Hessian):
   - estimated from `C` snapshots in the same local neighborhood.
   - `hessian_surface_id` and detector `analysis_surface_policy_id` may differ only under explicit dual-surface declaration in the same packet.
   - packet-level dual-surface rule:
     - both surface ids must be emitted,
     - no mixed-surface Hessian aggregation is allowed,
     - channel-specific provenance must remain explicit (`detector_surface_ref` vs `bridge_surface_ref`),
     - first-wave default: if surfaces differ, packet stays non-Level-C unless a separate surface-equivalence policy is versioned and passed.
3. `e_1` (soft direction):
   - minimum-eigenvalue eigenvector of `H`.
4. `mu`, `sigma` (normal-form fit tuple):
   - estimated from local fit (diagnostic-only; not mutation gate).
5. predicted daughter loci `x_+`, `x_-`:
   - computed from fit tuple and soft mode.
6. observed daughter loci:
   - extracted from post-transition minima packets/basin centers.
   - representative-point rule must be policy-pinned for non-unimodal basins:
     - centroid-only, or
     - deepest-minimum-point-only, or
     - centroid and minimum-point pair (both emitted).
   - canonicalization rule:
     - one canonical representative-point policy must be used consistently across localization, persistence tracking, and remerge classification,
     - optional secondary representatives may be emitted as diagnostic-only.
7. localization error:
   - distance between predicted and observed daughter loci.
8. persistence/re-merge:
   - daughter-basin lifetime and merge-back behavior across fixed window.

If these objects are not extractable and stable, no Level-C claim is allowed.


## 4A) Geometric Shape Taxonomy (policy-pinned, derived from Sections 3A–3D)

The geometric shape taxonomy is defined **over** the primitive grid-geometric objects of Sections 3A–3D. It does not replace the basin detector and may not override it. Every shape label must be derivable from the authoritative detector state:

* number of support components,
* number of basin regions,
* number of subbasin candidates,
* number of non-noise extremum candidates,
* separator / neck / barrier statistics,
* persistence / remerge state.

Thus, shape labels are morphology summaries of the detector state, not independent claims.

### 4A.1 Shape-class principle

A shape class is an ordered summary of the field configuration at a sampled step. It answers:

1. how many support components exist,
2. how many basin regions are detector-valid,
3. whether internal structure is noise, multi-center, or subbasin-like,
4. whether any valid separator exists,
5. whether any separation is transient or persistent.

No shape class may certify Level-C on its own. Level-C remains a later decision layer built from basin-count, persistence, and supporting bridge evidence.

### 4A.2 Policy-pinned classes

The following classes are authoritative for first-wave P23. Additional classes require separate versioning.

#### (a) `single_basin_compact`

Definition:

* one support component,
* one basin region,
* no stable subbasin candidates,
* no valid internal separator,
* no meaningful multi-center structure beyond noise extrema.

Interpretation:

* ordinary one-basin state,
* no structured daughter-birth evidence.

#### (b) `single_basin_rough`

Definition:

* one support component,
* one basin region,
* one or more internal noise extrema,
* no stable subbasin candidates,
* no valid separator.

Interpretation:

* still one basin,
* internal roughness or spike structure does not count as daughter evidence.

#### (c) `connected_multi_center_basin`

Definition:

* one support component,
* one basin region,
* two or more non-noise internal extremum candidates,
* no detector-valid separation into distinct basin regions.

Interpretation:

* structured internal differentiation exists,
* but it is still one basin.

This class is the general detector-level parent of connected two-lobe configurations.

#### (d) `subbasin_cluster_within_single_support`

Definition:

* one support component,
* one detector-valid basin region or unresolved basin partition,
* two or more stable subbasin candidates,
* separator / barrier evidence insufficient for promotion to true separated basin regions.

Interpretation:

* the support contains meaningful internal daughter-like organization,
* but topological / persistence criteria for true basin birth are not yet met.

This class is required to distinguish meaningful internal partition structure from mere roughness.

#### (e) `connected_two_lobe`

Definition:

* one support component,
* one basin region,
* two dominant internal centers or subbasin candidates,
* spatial organization approximately aligned with the declared soft axis,
* no detector-valid separation into two persistent basin regions.

Interpretation:

* connected daughter-like morphology,
* consistent with post-onset but pre-separation structure.

This is a more specific subclass of `connected_multi_center_basin`.

#### (f) `necked_preseparation`

Definition:

* one support component,
* two dominant internal daughter-like regions,
* a valid neck / bridge / saddle structure is present,
* but detector-valid basin separation is not yet certified or persistence is not yet satisfied.

Interpretation:

* strongest connected precursor of true two-basin separation,
* still not Level-C by itself.

#### (g) `two_basin_separated_transient`

Definition:

* two detector-valid basin regions are present,
* separator / barrier criteria are satisfied,
* persistence threshold is not yet met.

Interpretation:

* true separation is present at the current sampled step,
* but still transient.

#### (h) `two_basin_separated_persistent`

Definition:

* two detector-valid basin regions are present,
* separator / barrier criteria are satisfied,
* persistence threshold is satisfied,
* no disqualifying early remerge has occurred.

Interpretation:

* first shape class eligible to support explore-only Level-C, subject to the later decision layer.

#### (i) `persistent_with_remerge_late`

Definition:

* two basin regions satisfied persistent separation for the required window,
* but later remerge occurred.

Interpretation:

* important morphological evidence,
* **not Level-C by default** unless separately re-versioned.

This default consequence is fixed by policy.

### 4A.3 Allowed transition order

For first-wave P23, the allowed shape evolution is ordered. Not all runs must pass through every class, but later classes may not be claimed without satisfying the detector conditions of the earlier geometric regime they imply.

Some runs may skip intermediate labels due to detector resolution limits or abrupt transitions, but a later class may be claimed only when the detector evidence for that class is directly present at the sampled step(s).

Strict jump guard:
- `connected_multi_center_basin -> two_basin_separated_persistent` may not be accepted unless at least one of the following is explicitly emitted:
  1. a sampled `two_basin_separated_transient` state in the current candidate lineage, or
  2. a declared direct-separation detector event proving separator + persistence thresholds were satisfied without an intermediate sampled transient label.

The natural progression is:

$$
\texttt{single\_basin\_compact}
\to
\texttt{single\_basin\_rough}
\to
\texttt{connected\_multi\_center\_basin} \\
\to
\texttt{connected\_two\_lobe}
\to
\texttt{necked\_preseparation} \\
\to
\texttt{two\_basin\_separated\_transient}
\to
\texttt{two\_basin\_separated\_persistent}
$$

with optional downgrade or later transition to:

$$
\texttt{persistent\_with\_remerge\_late}.
$$

This order is a morphology-ordering rule, not a claim that every run must realize every intermediate class.

### 4A.4 Shape evidence fields

Each sampled step classified by the shape observer must emit the detector evidence that justifies the class, including at minimum:

* support component count,
* basin region count,
* subbasin candidate count,
* non-noise extremum count,
* representative points,
* area / area fraction per basin or subbasin,
* prominence / barrier depth,
* neck / bridge statistic,
* soft-axis alignment metric,
* persistence counters,
* remerge flag if applicable.

A shape label without these evidentiary fields is non-authoritative.

### 4A.5 Interpretation constraints

The following constraints are mandatory:

1. **Two extrema do not imply two basins.**
2. **Two subbasin candidates do not imply true separation.**
3. **One support component may contain multiple meaningful internal regions while still constituting one basin.**
4. **Shape labels may summarize detector state, but may not override detector state.**
5. **No shape class below `two_basin_separated_persistent` may support explore-only Level-C.**
6. **`persistent_with_remerge_late` is not Level-C by default unless separately re-versioned.**

### 4A.6 Role in later decision logic

This taxonomy plays three roles:

* it provides a policy-pinned morphology language for the field,
* it localizes where the run sits relative to basin birth,
* and it constrains later Level-C decisions to use basin-aware geometry rather than raw extremum counts.

Accordingly, the primary certifying channels remain:

* basin-count transition,
* separator / barrier evidence,
* persistence / remerge state,

while localization and degeneracy remain supporting channels, and geometry / identity / readback / dt remain sidecar interpretation channels.

## 4B) Topology Visualization Contract (P1viz)

Paper 23 also requires a deterministic visualization layer so primitive-composition and taxonomy outputs are inspectable by eye, not only by row tables.

First-wave `P1viz` is explicitly pre-run-artifact driven:

* no simulation rerun is required,
* visualization must consume existing `P0` telemetry packets plus `P1`, `P1d`, and active-reference `P1e-v3` rows,
* rendering is explore-only and non-certifying.

### 4B.1 `P1viz-a` single-step topology plate

For each selected `(row_id, step)`, emit a single-step plate over the analysis surface with color-distinct overlays for:

* basin cores / subbasin cores,
* ridge walls,
* valley channels,
* saddle passes,
* junction nodes,
* enclosing rings,
* support/basin boundaries,
* taxonomy class + reason and observer/composition disagreement diagnostics.

### 4B.2 `P1viz-b` checkpoint panel

Emit checkpoint strips/panels for canonical steps (for example `0,1,10,100,700,1000`) across decisive rows (`cell1`, `cell4`) so temporal evolution is visible in one figure family.

`P1viz-b` may be generated in the same run as `P1viz-a` when both consume the same pre-run artifact set.

### 4B.3 `P1viz-c` optional animation

A full sequence animation is optional and remains non-certifying.
It may only summarize already-emitted primitive/taxonomy evidence and may not introduce new decision logic.

### 4B.4 Discipline constraints

* deterministic panel ordering and hash-manifest output are mandatory,
* color identity for primitive/object classes must be stable across panels,
* probe/non-authoritative rows remain excluded from authoritative acceptance accounting.

## 4C) Basin Reinforcement Observer Contract (P1f)

`P1f` is a diagnostic-only reinforcement-growth observer layer above `P1/P1b/P1c/P1d/P1e`.
It is explicitly non-certifying and non-mutating:

* no Level-C promotion from `P1f`,
* no override of `P3/P4/P5` adjudication,
* no mutation of runtime split execution semantics.

### 4C.1 `P1f-a` observable emission

`P1f-a` emits a policy-pinned panel of per-step reinforcement observables attached to detector-valid objects (`support_component`, `basin_region`, `subbasin_candidate`, `daughter_pair`, `separator_candidate`, `enclosing_structure`).

Required policy ids:

* `p23_reinforcement_observer_policy_id`
* `p23_reinforcement_observable_panel_policy_id`
* `p23_reinforcement_smoothing_policy_id`
* `p23_reinforcement_derivative_policy_id`
* `p23_reinforcement_window_policy_id`
* `p23_reinforcement_object_attachment_policy_id`

Required observable families:

* basin-depth/barrier (`reinforce_barrier_depth_obs`, `reinforce_separator_depth_obs`, `reinforce_escape_cost_obs`)
* curvature/local geometry (`reinforce_curvature_obs`, `reinforce_softmode_margin_obs`, `reinforce_basin_sharpness_obs`)
* area/support (`reinforce_basin_area_obs`, `reinforce_support_area_obs`, `reinforce_subbasin_area_obs`, `reinforce_area_ratio_obs`)
* outside-compensation/depletion (`reinforce_outside_depletion_obs`, `reinforce_neighbor_contrast_obs`, `reinforce_flux_supply_margin_obs`)
* topology-complexity (`reinforce_topology_complexity_obs`, `reinforce_channel_routing_obs`, `reinforce_enclosure_strength_obs`)

`P1f-a` must emit:

* full per-step trajectories,
* explicit window flags/summaries (`early`, `dt-drop`, `post-activation`, `700`, `1000`),
* object-attachment semantics and lineage refs.

### 4C.2 `P1f-b` growth-regime classification

`P1f-b` classifies each observable trajectory with a closed, policy-pinned regime enum:

* `insufficient_data`
* `flat_or_none`
* `monotone_increasing`
* `monotone_saturating`
* `slow_fast_slow_candidate`
* `thresholded_transition`
* `nonmonotone_competitive`
* `reversal_or_decay`
* `split_disrupted`
* `ambiguous_mixed`

`P1f-b` must emit derived trend quantities (smoothed series + finite-difference trend metrics), inflection candidates, disruption/competition flags, and cross-observable panel disagreement fields.

Candidate S-like behavior is an allowed regime label only; it is not a theorem/closure tag.

### 4.1) Hessian Surface Contract (Mandatory)

To keep theorem evidence reproducible, `H` must be computed on one declared scalar surface, not ad hoc mixtures.

Required fields:
- `hessian_surface_id` (versioned policy id),
- `hessian_surface_source` (for example: raw `C`, smoothed `C`, declared surrogate potential),
- `hessian_surface_smoothing_rule`,
- `hessian_surface_smoothing_scale`,
- `hessian_surface_boundary_rule`,
- `hessian_neighborhood_policy_id` (local radius/shape/multi-scale rule for gradient/Hessian estimation).

Authoritative runs must not mix surfaces within one decision table.

### 4.2) Basin Detector Contract (Mandatory)

Before P1, basin detection must be policy-pinned, not tuned per run.

Required fields:
- `basin_detector_policy_id`,
- smoothing/pre-filter rule,
- connectivity rule (4/8-neighborhood or declared equivalent),
- minimum basin area rule,
- basin merge-distance rule,
- basin split/merge tie-break rule.

This prevents detector drift from masquerading as basin-birth evidence.

## 5) Updated Level Semantics

- **Level-B (phenomenology):** lobe/neck/spark structure.
- **Level-I/J (execution):** policy-governed split commit + feedback-coupled divergence (already proven in P22).
- **Level-C (formal basin birth):** attractor-count transition with degeneracy witness, daughter localization, and persistence evidence.

Paper 23 starts at Level-I/J baseline and tests whether Level-C is additionally satisfied.

## 6) Empirical Constraints Inherited from P22

These are fixed constraints for interpretation:

1. **Causal onset lock:** pre-activation deltas are zero; divergence starts at/after `t*+1`.
2. **Late identity divergence lock:** identity effects are downstream and can appear late (`S143`/`S151` pattern).
3. **Channel-specific reinforcement lock (`700 -> 1000`):**
   - reinforced: geometry + identity channels,
   - not reinforced: `dt`/readback amplitude channels.
4. **Bounded execution lock:** one executed split per authoritative execute lane remains dominant.

P23 cannot contradict these without explicit superseding evidence.

## 6A) Dual-Envelope Observation Contract

P23 basin analysis must be observed on two complementary envelope classes:

1. `domain-adapt-interval = 3` (`spark_activity_lane`)
   - used to observe `dt`-drop-adjacent regimes and stronger split activity where daughter-basin development is more likely to appear.
2. `domain-adapt-interval = 50` (`stability_tracking_lane`)
   - used to observe detector/basin tracking stability over longer horizons under reduced adaptive churn.

Interpretation rule:
- `interval=3` is discovery-pressure lane (activity-rich),
- `interval=50` is stability lane (tracking-quality pressure).

Neither lane alone certifies Level-C; both are required for robust interpretation.

## 7) Core Proof Obligations for Paper 23

A Level-C basin-birth candidate must pass all:

1. parent basin identifiable pre-transition,
2. local degeneracy signature near transition region,
   - codimension-one support requires:
     - one soft mode near zero,
     - transverse eigenvalues positive within declared conditioning tolerance,
3. two post-transition daughter minima with barrier/saddle separation,
4. two persistent daughter basins (not only minima points) under the declared detector,
5. predicted-vs-observed daughter localization quantified,
6. persistence window satisfied,
7. no immediate re-merge in declared window,
   - `persistent_with_remerge_late` is non-Level-C by default unless separately re-versioned,
8. deterministic outputs across matched reruns,
9. probe rows excluded from authoritative acceptance accounting.

## 7A) Proof-Obligation to Artifact Mapping (Required)

Each Level-C proof obligation must map to explicit row-level artifact fields/statuses:

1. parent basin identifiable pre-transition
   - `parent_basin_identified=true|false`
   - `parent_basin_region_id`
2. local codimension-one degeneracy support
   - `degeneracy_status`
   - `soft_mode_count`
   - `transverse_positivity_status`
3. barrier-separated daughters
   - `daughter_separator_status`
   - `barrier_depth_status`
4. persistent two-basin support
   - `persistence_status`
   - `duty_cycle_status`
5. predicted-vs-observed localization
   - `localization_bucket`
   - `soft_axis_alignment_bucket`
6. no immediate remerge
   - `remerge_status`
7. determinism on matched reruns
   - `classification_determinism_pass`
   - `projection_determinism_pass`
8. probe exclusion
   - `authoritative_case`
   - `non_authoritative_probe_case`

Absence of any required field/status is fail-closed for Level-C support.

Failure of any item remains at Level-B or Level-I/J interpretation.

## 8) Comments on Current Direction (Review Notes)

These comments are intentionally prescriptive:

1. **Keep Hessian in scope** because it is the theorem bridge, not optional garnish.
2. **Do not over-claim from one channel**:
   - geometry spread increase alone does not prove basin birth,
   - identity change alone does not prove basin birth.
3. **Treat `dt` and readback amplitudes as side channels**:
   - informative for regime characterization,
   - not certifying conditions for Level-C.
4. **Do not regress to “spark pixel” daughter logic**:
   - daughter comparison must use normal-form prediction pipeline.
5. **Keep P22 policy discipline intact**:
   - lineage pins, probe exclusion, deterministic denominator semantics.
6. **Two minima are not two basins**:
   - Level-C requires persistent daughter regions, not pointwise minima only.
7. **Codimension-one evidence requires transverse support**:
   - one soft mode alone is insufficient without transverse positivity under declared tolerances.

## 9) Execution Plan (P23 Phases)

1. **P0 - Baseline import lock**
   - import decisive P22 roots (`S141`, `S150`, `S151`, `S152`) as normative baseline.
   - require baseline coverage tags to include:
     - strong positive split-feedback lane,
     - stability/long-horizon lane,
     - sidecar identity-impact evidence,
     - sidecar readback evidence,
     - geometry-change / no-identity-change evidence path (via pinned sidecar lineage).
   - lock P23 import/policy artifacts before detector logic:
     - `experiments/policies/p23/basin_split/p23_policy_ids_v1.json`
     - `experiments/policies/p23/basin_split/p23_policy_bundle_v1.json`
     - `experiments/configs/p23_import_plan_v1.example.json`
     - `experiments/schemas/p23/p23_import_manifest_schema_v1.json`
     - `experiments/schemas/p23/p23_baseline_packet_schema_v1.json`
     - `experiments/schemas/p23/p23_detector_contract_schema_v1.json`
     - `experiments/schemas/p23/p23_witness_import_schema_v1.json`
     - `experiments/schemas/p23/p23_identity_basin_sidecar_schema_v1.json`
     - `experiments/schemas/p23/p23_decision_packet_schema_v1.json`
   - execute runner spine:
     - `experiments/scripts/p23_p0_baseline_import_lock_runner.py`
   - emit deterministic P0 surfaces:
     - `p23_import_summary_v1.json`
     - `p23_import_manifest_v1.json`
     - `p23_imported_root_index_v1.json`
     - `p23_baseline_packets_v1.jsonl`
     - `p23_row_plan_v1.json`
     - `p23_root_manifest_v1.json`
     - `file_hashes.sha256`
   - fail-closed conditions:
     - missing mandatory imported surfaces,
     - missing required lineage policy flags in imported case commands,
     - claim-lane request,
     - detector logic fields appearing in import-plan rows.
2. **P0.5 - P1 pre-lock closure**
   - close lock layer prerequisites before any detector runtime:
     - `experiments/policies/p23/basin_split/p23_semantic_boundary_lock_v1.json`
     - `experiments/policies/p23/basin_split/p23_surface_detector_lock_v1.json`
     - `experiments/policies/p23/basin_split/p23_primitive_ontology_lock_v1.json`
     - `experiments/policies/p23/basin_split/p23_shape_taxonomy_lock_v1.json`
     - `experiments/policies/p23/basin_split/p23_theory_bridge_lock_v1.json`
   - run pre-lock closure validator:
     - `experiments/scripts/p23_p1_prelock_closure_runner.py`
   - freeze required pre-P1 contract fields:
     - semantic boundary fields,
     - `analysis_surface_policy_id`,
     - `hessian_surface_id`,
     - `basin_detector_policy_id`,
     - primitive hierarchy semantics,
     - shape taxonomy classes + progression/interpretation constraints,
     - theory-bridge estimator/prediction/localization/persistence policy ids,
     - component/basin lineage matching policy ids.
3. **P1 - Basin observer implementation**
   - basin count/trajectory extraction and candidate transition emission.
   - run both observation envelope classes (`domain-adapt-interval=3` and `50`).
   - emit a parallel geometry-native internal-structure lens (non-certifying sidecar) in the same rows:
     - `geom_non_noise_extremum_count`,
     - `geom_subbasin_candidate_count`,
     - `geom_local_minima_point_count`,
     - `geom_connected_multi_center_flag`,
     - `geom_nested_structure_class`,
     - `geom_separator_candidate_count`,
     - plus observer-vs-geometry agreement/disagreement fields (`observer_underrecognition_flag`, `observer_oversegmentation_flag`).
   - keep operational split-era observer fields unchanged; do not silently replace primary P1 detector outputs.
   - first runner artifact:
     - `experiments/scripts/p23_p1_basin_observer_runner.py`
4. **P1b - Topological element observer**
   - promote geometry-native lens to explicit element map:
     - center/core candidates,
     - ridge-wall/enclosure candidates,
     - neck candidates,
     - separator candidates,
     - bridge/channel candidates,
     - junction candidates.
   - emit per-element representative points (or masks) and confidence/status fields.
   - keep element layer non-certifying and parallel to operational observer fields.
   - first runner artifact:
     - `experiments/scripts/p23_p1b_topological_element_observer_runner.py`
5. **P1c - Topology relation graph**
   - construct per-step relation packet over P1b elements:
     - center-within-enclosure,
     - center-to-center bridge/channel,
     - neck-between-lobes,
     - separator completeness,
     - nested containment and junction connectivity.
   - emit deterministic relation lineage and ambiguity flags.
   - taxonomy must consume relation packet, not raw extremum counts.
   - first runner artifact:
     - `experiments/scripts/p23_p1c_topology_relation_runner.py`
6. **P1d - Rule-based taxonomy readout**
   - deterministic classifier over:
     - primitive detector outputs (P1),
     - geometry elements (P1b),
     - topology relations (P1c).
   - emit class + reasons + ambiguity/disagreement notes.
   - prohibit direct class promotion from extremum counts alone.
   - first runner artifact:
     - `experiments/scripts/p23_p1d_taxonomy_readout_runner.py`
7. **P1e - Primitive-composition observer**
   - emit parallel primitive-composition element vocabulary (non-certifying):
     - `basin_core`,
     - `subbasin_core`,
     - `ridge_wall`,
     - `valley_channel`,
     - `saddle_pass`,
     - `junction_node`,
     - `enclosing_ring`.
   - emit deterministic relation fields:
     - `encloses(basin, subbasin)`,
     - `connects(channel, basin_i, basin_j)`,
     - `separates(ridge, region_i, region_j)`,
     - `routes_via(junction, channel_a, channel_b)`.
   - keep composition layer parallel/non-overriding relative to operational P1 fields.
   - first runner artifact:
     - `experiments/scripts/p23_p1e_primitive_composition_observer_runner.py`
8. **P1e-v2 - Geometry-native primitive-composition observer**
   - compute primitive composition directly from per-step surfaces/masks when present:
     - `ridge_wall`,
     - `enclosing_ring`,
     - `valley_channel`,
     - `junction_node`,
     - `saddle_pass`.
   - enforce staged detector order:
     - wall/ring,
     - channel/junction,
     - saddle,
     - relation logic,
     - taxonomy diagnostic compare.
   - emit explicit per-row detection provenance:
     - `direct_surface_step`,
     - `init_surface_step0`,
     - `fallback_proxy`.
   - keep taxonomy revision suggestions diagnostic-only and non-certifying.
   - first runner artifact:
     - `experiments/scripts/p23_p1e_v2_primitive_composition_observer_runner.py`
8A. **P1e-v3 - Plateau-complete primitive-composition observer**
   - add explicit plateau primitive/relation outputs while preserving separator parity and explore-only semantics.
   - retain geometry/core decoupling for valley/channel tracking with fail-closed gating.
   - first runner artifact:
     - `experiments/scripts/p23_p1e_v3_primitive_composition_observer_runner.py`
8B. **P1viz-a + P1viz-b - Topology visualization from pre-run artifacts**
   - co-generate single-step plates (`P1viz-a`) and checkpoint panels (`P1viz-b`) from pinned `P0/P1/P1d/P1e-v3` outputs.
   - emit figure set + deterministic summary/hash manifests under one visualization root.
   - first runner artifact:
     - `experiments/scripts/p23_p1viz_b_checkpoint_panel_runner.py`
8C. **P1viz-c - Optional full-step animation**
   - optional animation sidecar over the same pre-run primitive/taxonomy evidence.
   - remains non-certifying and does not alter decision logic.
8D. **P1f-a - Basin reinforcement observable emission**
   - emit policy-pinned reinforcement observable panel per-step over detector-valid objects.
   - emit object-attachment semantics, validity flags, lineage refs, and window summaries (`early`, `dt-drop`, `post-activation`, `700`, `1000`).
   - first runner artifact:
     - `experiments/scripts/p23_p1f_a_reinforcement_observer_runner.py`
8E. **P1f-b - Reinforcement growth-regime classification**
   - classify per-observable trajectories with closed regime enum (`insufficient_data`, `flat_or_none`, `monotone_increasing`, `monotone_saturating`, `slow_fast_slow_candidate`, `thresholded_transition`, `nonmonotone_competitive`, `reversal_or_decay`, `split_disrupted`, `ambiguous_mixed`).
   - emit derived trend metrics, disruption/competition flags, and panel agreement/disagreement summaries.
   - first runner artifact:
     - `experiments/scripts/p23_p1f_b_reinforcement_regime_runner.py`
9. **P2 - Degeneracy witness layer**
   - local Hessian/soft-mode diagnostics at candidate transitions.
   - first runner artifact:
     - `experiments/scripts/p23_p2_degeneracy_witness_runner.py`
10. **P3 - Daughter localization comparator**
   - normal-form predicted vs observed daughter loci.
   - first runner artifact:
     - `experiments/scripts/p23_p3_daughter_localization_comparator_runner.py`
11. **P4 - Persistence/re-merge validation**
   - persistence windows and re-merge metrics.
   - compare persistence/remerge outcomes across both envelope classes.
   - first runner artifact:
     - `experiments/scripts/p23_p4_persistence_remerge_runner.py`
12. **P5 - Integrated closure packet**
   - explicit Level-B vs Level-I/J vs Level-C decision table.
   - first runner artifact:
     - `experiments/scripts/p23_p5_integrated_level_decision_runner.py`
13. **P6 - Reinforcement lens (`700 -> 1000`)**
   - compute early-post (`activation..700`) vs tail (`701..1000`) spread on:
     - geometry channel,
     - identity channel,
     - dt side channel,
     - readback side channel.
   - enforce non-certifying sidecar interpretation:
     - no single-channel Level-C certification,
     - explicit disagreement note,
     - fixed channel-priority interpretation order.
   - first runner artifact:
     - `experiments/scripts/p23_p6_reinforcement_lens_runner.py`
14. **P7 - Identity/Basin-area sidecar**
   - emit per-step daughter basin/support sidecar fields:
     - `daughter_basin_area_proxy_d1`,
     - `daughter_basin_area_proxy_d2`,
     - `basin_overlap_area_proxy`,
     - `basin_separation_area_proxy`,
     - `parent_residual_area_proxy`,
     - `daughter_support_q_d1`,
     - `daughter_support_q_d2`,
     - `parent_residual_support_q`.
   - join sidecar with P5 basin evidence and identity-impact channel:
     - `agreement|disagreement|not_applicable`,
     - explicit non-certifying flags,
     - interpretation note on disagreement.
   - enforce explore-only discipline:
     - identity sidecar cannot certify Level-C,
     - probe rows remain non-authoritative.
   - first runner artifact:
     - `experiments/scripts/p23_p7_identity_basin_sidecar_runner.py`
15. **P8 - Data/schema/determinism + safety closure**
   - validate required schema ids are present on decisive artifacts:
     - basin observer rows,
     - degeneracy witness rows,
     - localization summary,
     - persistence/re-merge summary,
     - integrated decision table.
   - validate root-manifest + hash-sheet discipline across `P0..P7` roots.
   - validate deterministic row/table ordering across emitted tables.
   - enforce authoritative decision enum locks (no free-text statuses).
   - validate safety/discipline guards:
     - explore-only/non-promotion scope,
     - probe exclusion from authoritative acceptance,
     - lineage-pin preservation,
     - explicit policy-id emission across P23 components,
     - diagnostic non-mutation/static non-runtime-execution.
   - first runner artifact:
     - `experiments/scripts/p23_p8_data_schema_safety_closure_runner.py`

## 10) Acceptance Criteria (Explore-Only Closure)

Paper 23 is complete when:

1. theory-to-code bridge objects are implemented and deterministic,
2. basin observer and transition detector are stable on matched reruns,
3. degeneracy witness is emitted for all candidates (diagnostic-only),
4. daughter localization error is quantified against normal-form prediction,
5. persistence/re-merge logic separates transient fragmentation from persistent two-basin births,
6. authoritative outputs preserve P22 discipline (lineage, probe exclusion, non-promotion),
7. narrative closure explicitly states whether Level-C is supported in explore-only mode.
8. when channels disagree, interpretation uses fixed priority:
   - primary: basin-count + persistence channels,
   - supporting: localization + degeneracy channels,
   - sidecar: geometry/identity/readback/dt channels.
9. long-horizon reinforcement lens (`700 -> 1000`) is emitted for decisive rows and remains non-certifying with explicit channel-disagreement interpretation.
10. identity/basin-area sidecar is emitted per-step with deterministic agreement/disagreement semantics and explicit non-certifying interpretation.
11. data/schema/determinism and safety/discipline closure root is green on the authoritative `P0..P7` chain.
12. `P1viz-a`/`P1viz-b` visualization outputs are generated from pre-run artifacts with deterministic figure ordering and summary/hash manifests.
13. `P1f-a`/`P1f-b` reinforcement outputs are emitted as diagnostic-only observer layers with closed regime enum, explicit disagreement handling, and no Level-C promotion authority.

## 11) Non-Claim Boundary

Passing Paper 23 means:
- basin-birth validation machinery is complete and evidence-backed.

Passing Paper 23 does not automatically mean:
- unrestricted topology-changing reflexivity is solved,
- merge/reversal contracts are solved,
- claim-lane promotion is licensed.

---

## Appendix: Minimal Artifact Set for 23A

Paper 23A should require, at minimum:

1. `p23_basin_observer_rows_v1.json`
2. `p23_degeneracy_witness_rows_v1.json`
3. `p23_daughter_localization_summary_v1.json`
4. `p23_persistence_remerge_summary_v1.json`
5. `p23_level_decision_table_v1.json`
6. `p23_identity_basin_sidecar_summary_v1.json`
7. `p23_identity_basin_sidecar_rows_v1.json`
8. `p23_p1viz_b_checkpoint_panel_summary_v1.json`
9. `p23_p1f_reinforcement_observer_summary_v1.json`
10. `p23_p1f_reinforcement_observer_rows_v1.jsonl`
11. `p23_p1f_reinforcement_regime_summary_v1.json`
12. `p23_p1f_reinforcement_regime_rows_v1.jsonl`

All required artifacts must carry deterministic provenance and policy lineage fields.

Decision-table labels should use:
- `level_b_only`
- `level_ij_only`
- `level_c_not_reached`
- `level_c_supported_explore_only`

and should avoid unconditional `level_c_reached` wording in explore-only closure packets.
