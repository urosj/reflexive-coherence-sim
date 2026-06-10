# Paper 26G Step 33-A Cell-4-Like Retained-Control Search History

## Purpose

Step 33-A was opened after the 30AC retained-control result showed that a stable cell-1-like PDE control is not just a Gaussian object. The stable control required a functional structure:

- an identity-bearing nucleus,
- a hard inner nuclear membrane,
- a restored perinuclear pressure buffer,
- a circularized cytoplasmic pressure shell,
- and no late asymmetric pressure lobe.

The Step 33-A question was whether the same design discipline could produce a stable cell-4-like retained control. The goal was not to reproduce legacy `cell-4.json` literally. The goal was to learn what a stable multi-component retained object must look like under the same P26G/P25-controlled runtime envelope.

The search deliberately kept the runtime and detector fixed:

- runtime: `simulations/active/simulation-v22-cuda.py`
- grid: `512x512`
- `dx=0.1`
- run length: `600` steps
- domain mode: fixed
- closure mode: soft
- nonlocal mode: on
- Appendix-C event/action/split gates enabled
- `v_guard` claim gate enabled
- perturbations: `-2.5%`, nominal, `+5%`
- seeds: `2701`, `2702`, `2703`
- lane: retained control only

Therefore every result below is a geometry result, not a detector, solver, or gate change.

## Executive Summary

The final Step 33 lineage did produce stable cell-like retained-control alternatives:

- `30-AC` is the adopted cell-1-like retained control.
- `B6` is the adopted cell-2-like retained control.
- `B8` is the adopted cell-3-like retained control.
- `B10` is the adopted cell-4-like retained control.

It also produced two stable transport-signal variants:

- `B17` is the strongest B8-derived channel-aligned signal.
- `B21` is the strongest B10-derived hub/branch rectifier signal.

The important distinction is that the original A1-A16 Step 33-A branch did not itself produce a passing cell-4-like retained control. Its best near-miss was:

```text
configs/landscapes/p26g-step33a9-cell4-internal-component-absorbers-control-v1.json
```

A9 passes all relief and nominal retained-control runs, but still leaks under `+5%` pressure for seeds 2701 and 2702.

The main lesson is structural:

```text
Stable multi-component controls cannot be built by simply adding organelle-like basins.
They need a pressure topology.
```

The best mechanism found inside the original A1-A16 branch was:

```text
neutral component envelopes + small component-internal absorbers
```

The mechanisms that failed are equally important:

- bare buffered components over-author support,
- subcritical whole-component pockets create nominal concavity leaks,
- outer compliance rings become moats,
- global shell softening breaks relief stability,
- stronger local absorbers are not monotonic,
- hotspot patching reduces one leak but relocates pressure.

The next serious branch should not add more local patches. It should test a compartment-level pressure manifold that gives the internal components a shared relief topology without adding route valleys or graph-like semantics.

That is what the later B-line supplied. Step 33-B split the question into ablation surfaces, rejected tri-nucleus multiplication as too detector-legible, and then corrected the cell-4 interpretation back to one central nucleus plus three organelle basins. From there:

- `B6` showed that three organelle-like internal structures can coexist with a 30AC-like central nucleus if they are pressure baffles rather than independent nuclei.
- `B8` showed that cell-3-like loop-channel imprints can be added if they remain subthreshold relaxation geometry rather than active valleys.
- `B10` showed that a cell-4-like hub and branch structure can be added if the hub is pressure-neutral and the branches remain subthreshold.
- `B17` showed that channel-aligned signed flux tendencies can be induced without leakage, but not yet as directed loop transport.
- `B21` showed that hub/branch rectifier geometry can produce a strong localized branch-direction signal without leakage, but not yet clean role-consistent routing.

The final Step 33 result is therefore not a literal resurrection of legacy `cell-4.json`. It is a PDE-native reconstruction of the cell lineage:

```text
cell-1-like: one stable identity-bearing nucleus with pressure handling
cell-2-like: cell-1-like plus three organelle pressure baffles
cell-3-like: cell-2-like plus subthreshold loop-channel imprints
cell-4-like: cell-3-like plus pressure-neutral hub and branch imprints
```

The formal claim boundary remains unchanged:

```text
stable retained-control geometry, not spark, collapse, semantic transfer, or graph-equivalent routing
```

## Prehistory: Why Cell-4 Needed Redesign

Legacy `cell-4.json` was designed earlier in the project, before the 29*/30* searches clarified how sensitive PDE retained controls are to mass, shell pressure, and detector-legible topology.

Legacy cell-4 used:

- one cytoplasmic basin,
- a plasma membrane,
- a nucleus,
- several small organelle basins,
- thin organelle membranes,
- and routing valleys/junctions.

That is a useful sketch of components, but it is not yet a robust retained-control architecture under the P26G envelope. The 30AC result implies that every stable component needs more than a basin and a membrane. It needs a complete pressure-handling role.

Step 33-A therefore started with no-route variants. Valleys and routing junctions were intentionally excluded because they risk importing graph-like semantics and creating leakage before the component units themselves are stable.

## A1 - Buffered No-Route Components

Artifact:

```text
configs/landscapes/p26g-step33a1-cell4-buffered-no-route-control-v1.json
outputs/p26/p26g-step33a1-cell4-buffered-no-route-control-screen-v1
```

Design:

A1 started from the 30AC design logic and added three buffered organelle-like components inside a shared cell shell. It omitted valleys and routing junctions.

Hypothesis:

If each organelle-like component is a small buffered unit inside the stable cell shell, then the object might behave like a retained multi-component control without route-like leakage.

Observed result:

- `-2.5%` relief runs were clean.
- Nominal mass leaked all seeds.
- `+5%` leaked seeds 2702 and 2703.

Interpretation:

A1 over-authored component mass and component identity. The components were not passive organelles; they behaved as extra support structures visible to the Route-B detector.

Lesson:

No-route is necessary but not sufficient. Component identity itself can be too strong.

## A2 - Dephased Component Buffers

Artifact:

```text
configs/landscapes/p26g-step33a2-cell4-dephased-component-buffers-control-v1.json
outputs/p26/p26g-step33a2-cell4-dephased-component-buffers-control-screen-v1
```

Design:

A2 kept the buffered component idea but dephased the component membranes and restored buffers.

Hypothesis:

Maybe the A1 failure was caused by symmetric component pressure fields reinforcing each other. Dephasing might cancel coherent detector-legible structure.

Observed result:

The run was stopped early after sustained relief-window splits appeared from roughly steps 20-140.

Interpretation:

Dephasing did not neutralize component support. It made early-window detector legibility worse.

Lesson:

Component phasing is not a primary fix when the components themselves are too support-like.

## A3 - Soft Component Loading

Artifact:

```text
configs/landscapes/p26g-step33a3-cell4-soft-component-loading-control-v1.json
outputs/p26/p26g-step33a3-cell4-soft-component-loading-control-screen-v1
```

Design:

A3 lowered organelle core and membrane loading while keeping the no-route buffered component layout.

Hypothesis:

If A1 failed because components were too strong, softening component loading should remove nominal leakage while preserving multi-component identity.

Observed result:

- Relief runs were clean.
- Nominal runs were clean.
- `+5%` leaked all seeds.

Interpretation:

A3 found the first useful baseline. It fixed the low/nominal mass regime, but high-pressure coupling remained.

Lesson:

Soft component loading is a valid ingredient, but the system still needs a high-pressure absorption mechanism.

## A4 - Broad Outer Component Compliance

Artifact:

```text
configs/landscapes/p26g-step33a4-cell4-component-outer-compliance-control-v1.json
outputs/p26/p26g-step33a4-cell4-component-outer-compliance-control-screen-v1
```

Design:

A4 kept A3's softened components and added a broad low outer compliance sheath around each component.

Hypothesis:

If `+5%` pressure is the problem, each component should have an outer buffer that absorbs pressure locally before it couples into the shared cytoplasm.

Observed result:

- Relief runs were clean.
- `+5%` runs were clean.
- Nominal runs leaked all seeds.

Interpretation:

The broad compliance sheath did absorb high pressure, but at nominal mass it became a moat or separatrix.

Lesson:

Outer compliance can solve the pressure problem by creating a new topology problem. This is the same kind of nonlinearity seen in the late 30* retained-control search.

## A5 - Tight Component Compliance

Artifact:

```text
configs/landscapes/p26g-step33a5-cell4-tight-component-compliance-control-v1.json
outputs/p26/p26g-step33a5-cell4-tight-component-compliance-control-screen-v1
```

Design:

A5 narrowed the outer component compliance sheath to avoid the broad moat failure.

Hypothesis:

A tighter local absorber might retain the pressure benefit without becoming a nominal separatrix.

Observed result:

The run was stopped early. The tight sheath reopened relief and nominal leakage.

Interpretation:

The added ring was still a detector-relevant structure, just at a smaller scale.

Lesson:

Adding another local ring is the wrong mechanism.

## A6 - Spaced Compact Components

Artifact:

```text
configs/landscapes/p26g-step33a6-cell4-spaced-compact-components-control-v1.json
outputs/p26/p26g-step33a6-cell4-spaced-compact-components-control-screen-v1
```

Design:

A6 moved components outward and compacted their membranes/buffers to reduce overlap with the central nucleus and each other.

Hypothesis:

Maybe A3 failed under `+5%` because component buffers overlapped and coupled through the central cytoplasmic region. Spacing and compaction should reduce that coupling.

Observed result:

Early completed runs showed small step-1 blips. The still-running jobs then developed repeated early splits in nominal and `+5%` runs, so the branch was stopped.

Interpretation:

Spacing and compaction reduced some coupling, but the component layout remained detector-legible.

Lesson:

The issue is not only geometric overlap. The internal components still behave too much like split-support seeds.

## A7 - Subcritical Component Inclusions

Artifact:

```text
configs/landscapes/p26g-step33a7-cell4-subcritical-component-inclusions-control-v1.json
outputs/p26/p26g-step33a7-cell4-subcritical-component-inclusions-control-screen-v1
```

Design:

A7 changed the role of the organelles. Instead of treating them as coherent component basins, it made them bounded subcritical impedance inclusions.

Hypothesis:

Maybe organelles should not be extra support objects. They should be internal impedance structures inside the cytoplasm.

Observed result:

- Relief runs were clean.
- Nominal seed 2701 leaked early.

Interpretation:

The subcritical component role helped under relief, but created nominal concavity leakage.

Lesson:

Making the whole component subcritical is too strong a role change. It creates a pocket that the detector can read.

## A8 - Low-Contrast Component Inclusions

Artifact:

```text
configs/landscapes/p26g-step33a8-cell4-low-contrast-component-inclusions-control-v1.json
outputs/p26/p26g-step33a8-cell4-low-contrast-component-inclusions-control-screen-v1
```

Design:

A8 kept the subcritical inclusion idea but lowered component membrane contrast.

Hypothesis:

Maybe A7 failed because the inclusion membrane remained too support-like. Lower membrane contrast might keep the component passive.

Observed result:

A8 reproduced the A7 nominal seed-2701 leakage.

Interpretation:

The failure was not simply membrane contrast. The whole-component subcritical pocket was the problem.

Lesson:

Do not make the entire organelle a low pocket. The component envelope must remain neutral.

## A9 - Internal Component Absorbers

Artifact:

```text
configs/landscapes/p26g-step33a9-cell4-internal-component-absorbers-control-v1.json
outputs/p26/p26g-step33a9-cell4-internal-component-absorbers-control-screen-v1
```

Design:

A9 restored A3-like neutral component envelopes and added small internal absorbers inside each component.

Hypothesis:

Pressure should be dissipated inside the component, not outside it and not by making the whole component subcritical.

Observed result:

- All relief runs were clean.
- All nominal runs were clean.
- `+5%` leaked seeds 2701 and 2702 around steps 120-180.

Measured metrics:

```text
relief/nominal max event/action/split: 0 / 0 / 0
plus050 seed2701 event/action/split: 0.013333 / 0.011667 / 0.011667
plus050 seed2702 event/action/split: 0.013333 / 0.011667 / 0.011667
first +5 hotspot centroids: [[296, 155], [298, 155]]
```

Interpretation:

A9 is the best design found in the original Step 33-A A-line. It validates the component-internal absorber mechanism, but the absorber capacity is insufficient for high-pressure perturbation.

Lesson:

Neutral component envelopes plus small internal absorbers are the strongest cell-4-like retained-control mechanism found inside A1-A16.

## A10 - Strong Internal Component Absorbers

Artifact:

```text
configs/landscapes/p26g-step33a10-cell4-strong-internal-component-absorbers-control-v1.json
outputs/p26/p26g-step33a10-cell4-strong-internal-component-absorbers-control-screen-v1
```

Design:

A10 increased the size and depth of the internal absorbers.

Hypothesis:

If A9's absorber was too weak under `+5%`, a stronger internal absorber should close the pressure leak while preserving nominal stability.

Observed result:

Nominal seed 2701 leaked at steps 60-70, so the branch was stopped.

Interpretation:

The absorber became too strong and created nominal structure.

Lesson:

Absorber capacity is not monotonic. More absorption can create a new support geometry.

## A11 - Bounded Internal Component Absorbers

Artifact:

```text
configs/landscapes/p26g-step33a11-cell4-bounded-internal-component-absorbers-control-v1.json
outputs/p26/p26g-step33a11-cell4-bounded-internal-component-absorbers-control-screen-v1
```

Design:

A11 used an intermediate absorber size/depth between A9 and A10.

Hypothesis:

There might be a narrow capacity window between A9's `+5%` weakness and A10's nominal leakage.

Observed result:

Nominal seed 2701 produced sustained leakage from about step 60 onward.

Interpretation:

The capacity bracket is asymmetric. A9 is already near the upper safe limit for nominal stability.

Lesson:

The path forward is not simply a scalar absorber-strength search.

## A12 - Shared Pressure Diffuser

Artifact:

```text
configs/landscapes/p26g-step33a12-cell4-shared-pressure-diffuser-control-v1.json
outputs/p26/p26g-step33a12-cell4-shared-pressure-diffuser-control-screen-v1
```

Design:

A12 kept A9's internal absorbers but softened the shared cytoplasmic pressure shell.

Hypothesis:

Maybe residual `+5%` pressure should be absorbed globally by the shared cytoplasm rather than by each component.

Observed result:

Relief-window leakage appeared quickly.

Interpretation:

Global shell softening destabilized the retained control.

Lesson:

The shared cytoplasmic shell is part of the stabilizer. Softening it globally destroys relief robustness.

## A13 - Asymmetric Internal Absorbers

Artifact:

```text
configs/landscapes/p26g-step33a13-cell4-asymmetric-internal-absorbers-control-v1.json
outputs/p26/p26g-step33a13-cell4-asymmetric-internal-absorbers-control-screen-v1
```

Design:

A13 kept A9's shell and component envelopes but made the internal absorbers intentionally asymmetric.

Hypothesis:

Maybe identical component absorbers synchronize under `+5%` pressure and form a Route-B pair. Asymmetry might break that synchronization.

Observed result:

Asymmetry reduced one `+5%` seed but worsened another and moved the leak earlier.

Interpretation:

The leak is not only identical-component synchronization. It is tied to pressure paths through specific regions.

Lesson:

Breaking symmetry helps one seed but harms another. It is not a robust control principle by itself.

## A14 - Hotspot Relief Absorber

Artifact:

```text
configs/landscapes/p26g-step33a14-cell4-hotspot-relief-absorber-control-v1.json
outputs/p26/p26g-step33a14-cell4-hotspot-relief-absorber-control-screen-v1
```

Design:

A14 added a local absorber at the measured A9 `+5%` hotspot around normalized coordinate `(0.58, 0.303)`.

Hypothesis:

If A9 fails through a sparse pressure hotspot, a local relief absorber at that hotspot might close the leak without redesigning the whole cell.

Observed result:

The local absorber introduced nominal leakage.

Interpretation:

The coordinate was correct, but the absorber was too large or too deep. It became an authored nominal structure.

Lesson:

Local relief features are dangerous because they can become the topology they are trying to suppress.

## A15 - Subtle Hotspot Diffuser

Artifact:

```text
configs/landscapes/p26g-step33a15-cell4-subtle-hotspot-diffuser-control-v1.json
outputs/p26/p26g-step33a15-cell4-subtle-hotspot-diffuser-control-screen-v1
```

Design:

A15 used a much smaller and shallower local diffuser at the same measured hotspot.

Hypothesis:

A subtler relief feature might damp the hotspot without becoming a nominal object.

Observed result:

- Relief runs were clean.
- Nominal runs were clean.
- The original `+5%` hotspot was reduced.
- Leakage redistributed to sparse later hotspots.

Measured redistributed hotspots:

```text
plus050 seed2701 split steps: [120]
plus050 seed2702 split steps: [210, 220, 230]
redistributed centroids:
  [[90, 165], [92, 165]]
  [[283, 175], [285, 175]]
  [[226, 259], [228, 259]]
```

Interpretation:

The local diffuser helped, but it did not create a stable pressure topology. It moved pressure to other sparse outlets.

Lesson:

Single-hotspot repair is useful diagnostically, but not sufficient structurally.

## A16 - Multipoint Shock Diffuser

Artifact:

```text
configs/landscapes/p26g-step33a16-cell4-multipoint-shock-diffuser-control-v1.json
outputs/p26/p26g-step33a16-cell4-multipoint-shock-diffuser-control-screen-v1
```

Design:

A16 added multiple shallow diffusers at the observed A15 redistributed hotspot coordinates.

Hypothesis:

If pressure relocates across sparse hotspots, a distributed set of subtle diffusers might absorb it without creating a single nominal artifact.

Observed result:

Nominal seed 2701 leaked, so the branch was stopped.

Interpretation:

Multipoint patching became too much authored structure.

Lesson:

Local patching does not scale cleanly. The next branch should redesign the pressure topology rather than keep adding diffusers.

## Cross-Attempt Pattern

The Step 33-A search produced a useful pattern map:

| Branch | Main Mechanism | What It Fixed | What It Broke |
|---|---|---|---|
| A1 | Buffered no-route components | Removed explicit routing | Nominal and high-pressure leakage |
| A2 | Dephased buffers | Tested symmetry | Relief-window leakage |
| A3 | Soft component loading | Relief and nominal stability | `+5%` pressure leakage |
| A4 | Broad outer compliance | `+5%` pressure | Nominal moat/separatrix |
| A5 | Tight outer compliance | Nothing durable | Relief and nominal leakage |
| A6 | Spacing/compaction | Some overlap coupling | Early detector-legible splits |
| A7/A8 | Subcritical inclusions | Relief stability | Nominal concavity leakage |
| A9 | Internal absorbers | Relief and nominal stability | Sparse `+5%` hotspots |
| A10/A11 | Stronger absorbers | Tested capacity | Nominal leakage |
| A12 | Shared-shell softening | Tested global relief | Relief leakage |
| A13 | Asymmetry | Reduced one seed | Worsened another |
| A14/A15 | Local hotspot repair | Reduced specific hotspot | Relocated pressure or added nominal structure |
| A16 | Multipoint patching | Tested distributed patches | Nominal leakage |

The pattern is nonlinear. It is not a smooth interpolation problem. Small changes in role can flip which perturbation fails:

- soften outer component structure and nominal mass fails,
- strengthen internal absorbers and nominal mass fails,
- soften shared shell and relief fails,
- add local hotspot relief and pressure relocates.

This is why the right method is functional geometry engineering, not parameter interpolation.

## Current Design Model

The best current model is:

```text
cell-4-like retained controls need internal components whose identity is real enough to remain components,
but not so real that they become daughter supports.
```

That implies three separate roles:

1. The outer cell shell must retain the whole object.
2. The nucleus and perinuclear buffer must stabilize internal pressure.
3. Organelles/components must dissipate pressure internally without becoming support basins or concavity wells.

A9 satisfies roles 1 and 2 and mostly satisfies role 3. It fails only when `+5%` pressure produces sparse shock outlets.

## Recommended A17 Direction

The next attempt should not be another local patch.

Recommended branch:

```text
A17 - compartment-level pressure manifold
```

Start from A9 and preserve:

- neutral component envelopes,
- small internal absorbers,
- stable shared shell,
- no route valleys,
- no explicit graph-like semantics.

Add one new functional structure:

```text
a distributed internal relief topology that connects component pressure capacity
without creating separate daughter supports or local shock notches.
```

The design question is whether the cell can have a pressure manifold rather than isolated absorbers.

Acceptance remains strict:

```text
all 9 retained-control runs must have event/action/split fractions equal to 0.0
```

If A17 fails in the same way, the correct conclusion is that cell-4-like retained controls need a deeper component architecture, not more tuning around the A9 family.

## Step 33-B Ablation Inserted Before A17

Before running A17, a cleaner ablation should be run:

```text
Step 33-B - Tri-Nucleus Retained-Control Ablation
```

This separates two questions that Step 33-A partially mixed:

1. Can a 30AC-style stable nucleus unit be multiplied inside one shared cell envelope?
2. Can cell-4-like organelles/components be stabilized?

The first B1 candidate removes organelle roles entirely:

```text
configs/landscapes/p26g-step33b1-tri-nucleus-scaled-control-v1.json
```

B1 uses three smaller 30AC-like nuclei whose total core area is approximately the area of the single 30AC nucleus. It keeps one shared retained-control shell and does not add valleys, routing, junctions, mitochondria-like inclusions, or graph-like semantics.

The acceptance target is strict:

```text
all 9 retained-control runs must have event/action/split fractions equal to 0.0
```

If B1 fails, then the problem is more fundamental than organelle pressure handling: multiple nucleus-like support centers inside one PDE envelope may already be detector-legible as daughter supports. If B1 passes, then Step 33-A's failures are more likely tied to component/organelle pressure roles rather than multiplicity alone.

Clarification after B4/B5:

Legacy `cell-4.json` is not a tri-nucleus object. It contains one central nucleus, three mitochondrion/organelle basins, a routing junction, and channels. Step 33-B is therefore an ablation that tests whether a 30AC-like nucleus unit can be split or multiplied; it is not the intended final cell-4 reconstruction.

The negative B5 result is important for that reason. Conserving the 30AC core/membrane/buffer budget across three hard nuclei does not produce a stable cell-4-like control. It makes the three nuclei independently detector-legible. The next faithful cell-4 direction should keep one 30AC-like central nucleus and redesign the three organelle basins as pressure-handling components rather than extra nuclei.

## Step 33-B6 Corrected Cell-4-Like Organelle Baffle Result

```text
configs/landscapes/p26g-step33b6-central-nucleus-three-organelle-baffles-control-v1.json
outputs/p26/p26g-step33b6-central-nucleus-three-organelle-baffles-control-probe120-v1
outputs/p26/p26g-step33b6-central-nucleus-three-organelle-baffles-control-screen-v1
experiments/configs/p26g_step33b_corrected_cell4_organelle_baffle_summary_v1.json
```

B6 used the corrected interpretation of legacy `cell-4`: one central nucleus plus three organelle basins. It preserved the adopted 30AC central nucleus and pressure shell, then added three low-contrast organelle-like baffles at cell-4-like positions. The organelles were intentionally not treated as nuclei:

- near-cytoplasm coherence,
- moderate local membranes,
- small internal damping pockets,
- no routing junction,
- no valleys,
- no authored corridors.

The 120-step probe passed all nine retained-control corners with event/action/split equal to `0.0`.

The full 600-step screen also passed all nine retained-control corners:

```text
-2.5%, seeds 2701/2702/2703: 0.0 / 0.0 / 0.0
 0.0%, seeds 2701/2702/2703: 0.0 / 0.0 / 0.0
+5.0%, seeds 2701/2702/2703: 0.0 / 0.0 / 0.0
```

This is the first passing cell-4-like retained-control baseline in Step 33. It does not prove routing, transfer, spark, collapse, or graph-equivalent cell-4 behavior. It proves a narrower but important geometry-engineering result: a central 30AC-like nucleus can coexist with three organelle-like internal structures if those structures are pressure baffles rather than independent identity centers.

## Step 33-C Cell-3-Like Loop Channel Upgrade

After B6 passed, the next question was whether the stable cell-2-like organelle-baffle control could be upgraded toward legacy `cell-3`, which adds three loop-capable valley channels:

```text
channel_nucleus_to_mito1
channel_nucleus_to_mito2
channel_mito2_to_mito3
```

B7 added these three paths as shallow, narrow valleys:

```text
configs/landscapes/p26g-step33b7-shallow-cell3-loop-channels-control-v1.json
outputs/p26/p26g-step33b7-shallow-cell3-loop-channels-control-probe120-v1
```

B7 failed the 120-step probe. The channels were still route-like enough to become detector-legible:

```text
-2.5% seed 2701: event/action/split = 0.058333 / 0.016667 / 0.016667
-2.5% seed 2702: event/action/split = 0.058333 / 0.050000 / 0.050000
 0.0% seed 2702: event/action/split = 0.033333 / 0.016667 / 0.016667
 0.0% seed 2703: event/action/split = 0.058333 / 0.025000 / 0.025000
```

B8 kept the same three Cell-3 path relations but reduced them to subthreshold channel imprints:

```text
configs/landscapes/p26g-step33b8-subthreshold-cell3-loop-channels-control-v1.json
outputs/p26/p26g-step33b8-subthreshold-cell3-loop-channels-control-probe120-v1
outputs/p26/p26g-step33b8-subthreshold-cell3-loop-channels-control-screen-v1
experiments/configs/p26g_step33c_cell3_loop_channel_upgrade_summary_v1.json
```

B8 passed both the 120-step probe and the full 600-step screen:

```text
-2.5%, seeds 2701/2702/2703: 0.0 / 0.0 / 0.0
 0.0%, seeds 2701/2702/2703: 0.0 / 0.0 / 0.0
+5.0%, seeds 2701/2702/2703: 0.0 / 0.0 / 0.0
```

The lesson is precise: Cell-3-like loop topology is possible in the retained PDE control, but ordinary low-coherence valley channels are too close to graph-like routing affordances. The passing form is a subthreshold channel imprint: present as geometry, below the Appendix-C event/action/split detector boundary, and non-promoting with respect to active transport or semantic routing.

## Step 33-D Cell-4-Like Routing Hub Upgrade

After B8 passed, the next question was whether the stable cell-3-like retained control could be upgraded toward legacy `cell-4`, which adds a saddle-like routing hub and branch channels:

```text
routing_junction
routing_junction_ridge
channel_nucleus_to_junction
channel_junction_to_mito1
channel_junction_to_mito2
channel_junction_to_mito3
```

B9 added only the routing hub:

```text
configs/landscapes/p26g-step33b9-cell4-routing-hub-only-control-v1.json
outputs/p26/p26g-step33b9-cell4-routing-hub-only-control-probe120-v1
```

B9 passed the 120-step probe across all nine retained-control corners with event/action/split equal to `0.0`. This established that a pressure-neutral hub itself does not destabilize the B8 baseline.

B10 then added four hub-branch imprints:

```text
configs/landscapes/p26g-step33b10-subthreshold-cell4-hub-branches-control-v1.json
outputs/p26/p26g-step33b10-subthreshold-cell4-hub-branches-control-probe120-v1
outputs/p26/p26g-step33b10-subthreshold-cell4-hub-branches-control-screen-v1
experiments/configs/p26g_step33d_cell4_routing_hub_upgrade_summary_v1.json
```

The branch imprints were deliberately weaker than the B8 loop imprints:

```text
branch widths: 0.0042, 0.0040, 0.0040, 0.0038
branch coherence: 0.740
```

B10 passed both the 120-step probe and the full 600-step screen:

```text
-2.5%, seeds 2701/2702/2703: 0.0 / 0.0 / 0.0
 0.0%, seeds 2701/2702/2703: 0.0 / 0.0 / 0.0
+5.0%, seeds 2701/2702/2703: 0.0 / 0.0 / 0.0
```

This is the first stable cell-4-like retained-control baseline in the P26G search. The important qualifier is that it is not legacy low-coherence routing. It is a PDE-native retained geometry imprint of cell-4 topology: central 30AC-like nucleus, three organelle baffles, subthreshold loop channels, a pressure-neutral hub, and subthreshold hub branches. It remains non-promoting with respect to active transport, semantic routing, spark, collapse, or graph-equivalent behavior.

## Step 33-E Transport and Structure Preservation Audit

Before promoting B8/B10 as stable seed equivalents, Step 33-E applied a Paper-24-style artifact-only audit to the saved 600-step field dumps:

```text
experiments/scripts/p26g_analyze_stable_cell_transport_structure.py
outputs/p26/p26g-step33e-stable-cell-transport-structure-audit-v1/cell3_b8_transport_structure_audit.json
outputs/p26/p26g-step33e-stable-cell-transport-structure-audit-v1/cell4_b10_transport_structure_audit.json
experiments/configs/p26g_step33e_stable_cell_transport_structure_audit_summary_v1.json
```

The empirical measurement layer is `24F` plus `24A/24B` window discipline and `24H` reuse-first exploration. Paper `25*` is used only as the claim-boundary layer: claim wording, evidence class, fixed-substrate caution, authority order, and counterexample discipline.

B8 result:

```text
structure_class = stable_structure_preserved_under_relaxation
transport_class = mean_transport_aligned_non_directed
max Appendix-C leakage sum = 0.0
minimum component tail/early mass ratio = 0.668338
maximum path directional consistency = 0.125573
```

All three authored Cell-3 channel imprints show mean tail-window flux preference and alignment:

```text
nucleus -> west organelle: preference 1.297, alignment 0.669
nucleus -> east organelle: preference 1.066, alignment 0.661
east organelle -> south organelle: preference 1.276, alignment 0.622
```

The important qualifier is `non_directed`: the flux is preferentially aligned with the subthreshold channel imprints, but directionality is weak and alternating. This supports "mean non-directed channel-aligned relaxation", not directed loop transport.

B10 result:

```text
structure_class = stable_structure_preserved_under_relaxation
transport_class = partial_transport_aligned_mixed_paths
max Appendix-C leakage sum = 0.0
minimum component tail/early mass ratio = 0.575177
maximum path directional consistency = 0.319419
```

The inherited Cell-3 channel imprints remain aligned in B10. The hub branches are mixed: south and west branches are preferential, while nucleus-to-hub and hub-to-east are not robust across all corners.

Step 33-E therefore justifies promoting B8/B10 as stable geometry seed equivalents, but not as transport-active seeds. The correct wording is:

```text
B8: stable cell-3-like retained-control geometry with mean, non-directed flux alignment along authored subthreshold channel imprints.
B10: stable cell-4-like retained-control geometry with pressure-neutral hub and mixed, partial branch-aligned relaxation.
```

Blocked wording remains:

```text
active semantic routing
directed loop transport
transfer
spark
collapse
commitment
graph-equivalent cell-3 or cell-4 behavior
```

## Step 33-F B8-Derived Directed-Transport Iteration

After Step 33-E, B8 was stable and channel-aligned but explicitly non-directed. Step 33-F kept B8 as the base and tested whether directed flux could be induced by geometry/mass changes without changing the solver, detector, or runtime code.

Runtime note:

```text
simulation-v22-cuda loads --init-flux-hints as metadata-only.
Step 33-F therefore did not use explicit J0 injection.
```

Candidate generator and summary:

```text
experiments/scripts/p26g_generate_b8_directed_transport_variants.py
experiments/configs/p26g_step33f_b8_directed_transport_iteration_summary_v1.json
```

The first round tested:

```text
B11 endpoint pressure gradient
B12 forward channel bias
B13 weak return closure
B14 clockwise geometry bias
```

The second round tested:

```text
B15 ultraweak return closure
B16 half-clockwise geometry bias
B17 serial east-south bias
B18 sink-balanced chain bias
```

Each candidate was compiled at `512x512` and screened on one nominal 600-step run (`seed=2701`, `perturbation=0.0`) with unchanged Appendix-C gates. The Step 33-E analyzer then measured localized channel preference, signed tangent flux, directional consistency, and leakage.

Main outcomes:

```text
B11: stable, transport_indeterminate
B12: stable, partial_transport_aligned_mixed_paths
B13: leaky, robust_transport_aligned_non_directed
B14: leaky near-miss, robust_transport_aligned_non_directed
B15: leaky, partial_transport_aligned_mixed_paths
B16: leaky, transport_indeterminate
B17: stable, robust_transport_aligned_non_directed
B18: stable, transport_indeterminate
```

The important negative result is the return-path result. B13 and B15 showed that closing the loop is the most direct way to get loop-like structure, but even weak/ultraweak south-to-nucleus return imprints cross the Appendix-C event/action/split boundary:

```text
B13 leakage sum = 0.046667
B15 leakage sum = 0.040000
```

The best positive result is B17:

```text
configs/landscapes/p26g-step33b17-serial-east-south-bias-cell3-control-v1.json
outputs/p26/p26g-step33b17-serial-east-south-bias-cell3-transport-probe-v1/campaign_manifest.json
outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b17_transport_structure_audit.json
```

B17 de-emphasizes the west branch and biases the nucleus-to-east-to-south serial chain. It preserved zero Appendix-C leakage and produced robust channel alignment:

```text
structure_class = stable_structure_preserved_under_relaxation
transport_class = robust_transport_aligned_non_directed
max Appendix-C leakage sum = 0.0
```

B17 also had the intended signed tail-flux sign on all three paths:

```text
nucleus -> west:  +0.0000919
nucleus -> east:  +0.0003761
east -> south:    +0.0004226
```

But the directed component remained small relative to absolute tangent flux:

```text
max directional consistency = 0.097223
```

So B17 is not yet a directed-transport seed. It is a stronger channel-aligned seed than B8, with the right signed tendency, but the transport remains mostly bidirectional/oscillatory relaxation.

Step 33-F lesson:

```text
Uniform basin/ridge/valley geometry can align flux to authored corridors.
It does not yet provide diode-like one-way transport.
Closed-loop geometry is currently too detector-legible.
The next candidate should test source-local rectifier geometry at channel endpoints, not simply stronger valleys or another return path.
```

## Step 33-G B10-Derived Hub/Branch Alignment Iteration

Rather than moving immediately to a new loop-band topology, Step 33-G kept the stable B10 cell-4-like seed and tried to produce the same kind of improvement B17 gave over B8: better branch alignment without adding return closure or changing runtime semantics.

Candidate generator and summary:

```text
experiments/scripts/p26g_generate_b10_branch_alignment_variants.py
experiments/configs/p26g_step33g_b10_branch_alignment_iteration_summary_v1.json
```

The batch tested:

```text
B19 hub serial south bias
B20 hub east-south route
B21 hub pressure rectifier
B22 hub west-suppressed three-branch
```

Each candidate was compiled at `512x512` and screened on one nominal 600-step run (`seed=2701`, `perturbation=0.0`) with unchanged Appendix-C gates.

Main outcomes:

```text
B19: leaky, robust_transport_aligned_non_directed
B20: leaky, partial_transport_aligned_mixed_paths
B21: stable, partial_transport_aligned_mixed_paths
B22: leaky, partial_transport_aligned_mixed_paths
```

The useful stable result is B21:

```text
configs/landscapes/p26g-step33b21-hub-pressure-rectifier-cell4-control-v1.json
outputs/p26/p26g-step33b21-hub-pressure-rectifier-cell4-transport-probe-v1/campaign_manifest.json
outputs/p26/p26g-step33g-b10-branch-alignment-iteration-v1/b21_transport_structure_audit.json
```

B21 uses a mild asymmetric hub ridge as a source-local rectifier. It preserves zero Appendix-C leakage:

```text
structure_class = stable_structure_preserved_under_relaxation
transport_class = partial_transport_aligned_mixed_paths
max Appendix-C leakage sum = 0.0
max path directional consistency = 0.427087
```

Branch-level signed tail flux:

```text
nucleus -> hub: -0.0001688
hub -> west:    +0.0002803
hub -> east:    +0.0006074
hub -> south:   -0.0019768
```

The strongest localized signal is hub-to-south, but it points opposite the authored hub-to-south tangent convention. This makes B21 an important rectifier signal but not a clean routed-transport result.

Step 33-G lesson:

```text
Broad hub-route preference becomes detector-legible quickly.
Mild source-local hub rectifier geometry is more promising.
B21 is the first stable cell-4-like seed with a strong localized branch-direction signal.
The next design should tune B21 so entry and exit branch signs/roles agree without leakage.
```

## Research Significance

Step 33-A is useful because it records both the failed local-patching route and the successful functional-architecture route.

It shows how stable structures should evolve in fixed-substrate PDE-RC:

- do not add semantic parts directly,
- first identify what physical role the part plays,
- test whether the role creates detector-legible support,
- separate nominal stability from relief stability and high-pressure stability,
- treat hotspots as diagnostics, not automatically as places to patch,
- expect nonlinear role interactions.

This is the same lesson as the late 29*/30* runs, generalized to multi-component structures:

```text
PDE-RC geometry engineering is not smooth parameter interpolation.
It is functional structure search under pressure.
```

The final B-line result adds a stronger conclusion:

```text
Stable multi-component PDE-RC cells are possible when components are introduced as pressure roles first
and only later tested for transport or routing phenomenology.
```

That is the design discipline that produced the current stable equivalents:

```text
30-AC == cell-1-like
B6    == cell-2-like
B8    == cell-3-like
B10   == cell-4-like
B17   == stable cell-3-like transport-aligned signal
B21   == stable cell-4-like hub/branch rectifier signal
```

Promoted copy aliases in `configs/landscapes`:

```text
cell-1-stable.json             == 30-AC
cell-2-stable.json             == B6
cell-3-stable.json             == B8
cell-4-stable.json             == B10
cell-3-stable-withtransit.json == B17
cell-4-stable-withtransit.json == B21
```
