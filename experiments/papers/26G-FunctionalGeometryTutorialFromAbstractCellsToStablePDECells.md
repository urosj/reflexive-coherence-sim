# Paper 26G - Functional Geometry Tutorial: From Abstract Cells to Stable PDE-RC Cells

Date: 2026-05-10

Companion to:

- `experiments/papers/26G-ClaimUpgradeSeedFamiliesForPDE-RC.md`
- `experiments/papers/26G-Step33A-Cell4LikeControlSearchHistory.md`
- `experiments/papers/26G-Handoff.md`
- `configs/landscapes/README.md`

Promoted stable aliases:

```text
configs/landscapes/cell-1-stable.json             == 30-AC
configs/landscapes/cell-2-stable.json             == B6
configs/landscapes/cell-3-stable.json             == B8
configs/landscapes/cell-4-stable.json             == B10
configs/landscapes/cell-3-stable-withtransit.json == B17
configs/landscapes/cell-4-stable-withtransit.json == B21
```

## 1. Purpose

This paper is a tutorial record for the practical geometry-engineering result of Paper 26G.

The original `cell-1` through `cell-4` seeds were abstract structural sketches. They encoded the parts that should exist:

- cytoplasm,
- membrane,
- nucleus,
- organelles,
- channels,
- routing hub.

The P26G stable cells encode a different kind of object. They encode what each part must do under the fixed PDE-RC runtime:

- carry identity without splitting,
- absorb pressure without forming false daughter supports,
- preserve internal structure without creating detector-legible leakage,
- align relaxation along authored corridors without claiming graph-native routing.

The core tutorial lesson is:

```text
To make an abstract cell stable in PDE-RC, translate semantic parts into pressure roles.
```

The result is not a semantic upgrade. The stable cells are still bounded by the P25/P26 claim discipline:

```text
stable retained-control geometry, not spark, collapse, commitment, semantic transfer, or PyGRC-equivalent routing.
```

## 2. Fixed Experimental Boundary

The transformations below were not obtained by changing the solver, detectors, or claim gates.

The stable aliases come from the P26G search under:

- runtime: `simulations/active/simulation-v22-cuda.py`,
- grid: `512x512`,
- `dx=0.1`,
- run length: `600` steps for full retained-control panels,
- domain mode: fixed,
- closure mode: soft,
- nonlocal mode: on,
- Appendix-C event/action/split gates enabled,
- `v_guard` claim gate enabled,
- perturbations: `-2.5%`, nominal, `+5%`,
- seeds: `2701`, `2702`, `2703`.

Therefore the stable-cell result is a source-geometry result. It is not a detector-retuning result.

## 3. Why the Original Cells Were Not Enough

The original cells are good abstract seeds. They are not yet stable functional PDE objects.

Original design pattern:

```text
part exists -> add basin/ridge/valley with intended semantic role
```

PDE-RC stability requires a stricter pattern:

```text
part exists -> identify pressure role -> tune support, buffer, and relief topology -> then test whether semantic-looking behavior survives
```

The difference matters because PDE-RC is a continuous fixed-substrate system. A basin is not just a node. A ridge is not just a boundary. A valley is not just an edge. Each primitive contributes to local support, curvature, separatrix formation, and relaxation flow. If the primitive is too coherent, too concave, too sharp, too symmetric, or too route-like, the runtime can produce detector-legible event/action/split signatures even when the intended lane is a retained control.

The repeated P26G lesson was:

```text
Literal semantic structure is often too active.
Stable PDE structure must be pressure-functional first and semantic-looking second.
```

## 4. Functional Vocabulary

The stable cells introduced a practical vocabulary that was not present in the original abstract cells.

`Carrier`

The global cell body that carries the object without acting as a high-coherence event source. In stable cells it is lower and more compliant than the original cytoplasm.

`Compliant outer membrane`

The cell boundary must contain the object, but it must not become a hard ring or separatrix that creates false split signatures under pressure.

`Identity-bearing nucleus`

The nucleus must remain recognizable, but it cannot simply be a high-coherence island. A high-coherence island behaves like an independent support center.

`Hard inner nuclear membrane`

A strong local identity lock around the nucleus. This protects the nucleus, but only works when paired with buffers outside it.

`Perinuclear pressure buffer`

The region between nucleus and cytoplasm that absorbs startup and perturbation pressure. Without this, the nucleus pushes directly into the cytoplasm and can create daughter-like support.

`Cytoplasmic pressure shell`

A graded shell that distributes pressure radially instead of letting it collapse into a small hotspot.

`Outer pressure compliance sheath`

The outer relief layer that prevents membrane pressure from becoming detector-legible under positive loading.

`Organelle pressure baffle`

A low-contrast internal component that perturbs and absorbs pressure without acting as an independent identity center.

`Internal damping pocket`

A small low-coherence absorber inside an organelle baffle. It dissipates pressure inside the component rather than creating an outer moat around it.

`Subthreshold channel imprint`

A valley-like corridor whose coherence is close enough to cytoplasm that it records a preferred relaxation path without becoming an active route.

`Pressure-neutral hub`

A hub that exists geometrically but does not behave as a new source, sink, or routing node.

`Source-local rectifier`

An asymmetric local hub or channel feature that biases flux measurements while remaining below Appendix-C leakage thresholds.

## 5. Cell-1: From Nucleus Sketch to Pressure-Stable Identity Unit

Original seed:

```text
configs/landscapes/cell-1.json
```

Original abstraction:

- cytoplasm basin at coherence `0.85`,
- plasma membrane with `0.85 -> 0.15` boundary,
- nucleus basin at coherence `0.94`,
- nuclear envelope with `0.94 -> 0.85` boundary.

This is a clear abstract cell: body plus nucleus. The problem is that it encodes the nucleus mainly as a high-coherence basin. Under the reflexive PDE loop, that can behave less like a stable organelle and more like a compact support source pressing into the surrounding field.

Stable alias:

```text
configs/landscapes/cell-1-stable.json
```

P26G source:

```text
configs/landscapes/p26g-family-a10-pressure-lobe-circularized-cell1-control-30ac-v1.json
```

Functional changes:

- cytoplasm became a lower-coherence carrier (`0.750`) instead of a high-coherence body (`0.85`),
- the outer membrane became wider and compliant (`0.340 -> 0.384`) rather than a narrow hard boundary,
- the nucleus became a moderate interior (`0.824`) rather than a standalone high-coherence island (`0.94`),
- the hard identity lock moved to the inner nuclear membrane (`0.980 -> 0.820`),
- a restored perinuclear buffer was added (`0.140 -> 0.242`),
- a circularized cytoplasmic pressure shell was added (`0.242 -> 0.304`),
- an outer cytoplasmic gradient and compliance sheath were added near the plasma boundary.

Why this was needed:

The stable cell-1 equivalent had to separate identity from pressure. The original nucleus encoded identity directly as a high basin. The stable version makes the nucleus identifiable through a hard inner membrane, then surrounds it with graded pressure handling so the object can relax without creating false split/event structure.

Result:

`30-AC` resolved retained-control leakage while preserving the A10 positive-vs-holdout result:

```text
control event/action/split = 0.0 / 0.0 / 0.0 across all nine perturbation/seed cases
```

Interpretation:

```text
Cell-1 stability requires a nucleus plus a pressure system, not just a nucleus basin.
```

## 6. Cell-2: From Three Organelles to Three Pressure Baffles

Original seed:

```text
configs/landscapes/cell-2.json
```

Original abstraction:

- `cell-1` plus three mitochondrion/organelle basins,
- organelle coherence around `0.80`,
- enclosing organelle ridges with `0.80 -> 0.75` transition.

The original design expresses the correct component count, but the P26G search showed that additional internal basins can become additional detector-legible support centers. The failed tri-nucleus ablation was especially important: splitting the stable cell-1 nucleus budget across three internal centers made the structures independently legible.

Stable alias:

```text
configs/landscapes/cell-2-stable.json
```

P26G source:

```text
configs/landscapes/p26g-step33b6-central-nucleus-three-organelle-baffles-control-v1.json
```

Functional changes:

- the stable 30AC nucleus and pressure shell were retained,
- the three organelles were not treated as nuclei,
- each organelle became a low-contrast pressure baffle,
- organelle coherence stayed near cytoplasm (`0.744` to `0.748`),
- organelle membranes were moderate (`~0.758` to `0.764`, exterior `~0.740` to `0.742`),
- each organelle received a small internal damping pocket (`~0.704` to `0.708`).

Why this was needed:

The organelles needed to exist without acting like independent identity centers. The stable design solved this by making each organelle primarily a pressure-handling object. The damping pocket absorbs pressure inside the component. The membrane is present but not hard enough to become a separatrix. The component is real, but passive.

Result:

`B6` became the stable cell-2-like retained-control baseline:

```text
central 30AC nucleus + three organelle pressure baffles
strict-zero retained-control response over the full nine-run panel
```

Interpretation:

```text
Cell-2 stability requires organelles to be baffles before they are semantic components.
```

## 7. Cell-3: From Route Valleys to Subthreshold Channel Imprints

Original seed:

```text
configs/landscapes/cell-3.json
```

Original abstraction:

- `cell-2` plus three valley channels,
- nucleus-to-mitochondrion paths,
- a mitochondrion-to-mitochondrion path,
- channel coherence around `0.52` to `0.56`.

The original channels are semantically clear. They say: these parts can exchange or route coherence. In the PDE runtime, however, valleys at that strength can act as low-coherence grooves. Grooves can become detector-legible corridors or separatrices before the rest of the cell is pressure-stable.

Stable alias:

```text
configs/landscapes/cell-3-stable.json
```

P26G source:

```text
configs/landscapes/p26g-step33b8-subthreshold-cell3-loop-channels-control-v1.json
```

Functional changes:

- B6 pressure-baffle organelles were retained,
- cell-3 channels were reintroduced as subthreshold imprints,
- channel coherence moved close to cytoplasm (`0.733` to `0.735`) rather than the original `0.52` to `0.56`,
- channels were treated as relaxation preferences, not active transport valleys.

Why this was needed:

The B7 attempt showed that shallow but still route-like channels were detector-legible. B8 solved this by moving channels below the active-route threshold. This preserved enough geometry for measured mean alignment, but not enough to produce Appendix-C leakage.

Result:

`B8` became the stable cell-3-like retained-control geometry:

```text
stable_structure_preserved_under_relaxation
mean transport alignment along authored channel imprints
no directed loop claim
```

Interpretation:

```text
Cell-3 stability requires channels to begin as subthreshold relaxation imprints.
```

## 8. Cell-4: From Routing Hub to Pressure-Neutral Hub and Branch Imprints

Original seed:

```text
configs/landscapes/cell-4.json
```

Original abstraction:

- `cell-3` plus a routing junction basin,
- routing junction radius `0.04`,
- hub coherence `0.77`,
- routing junction ridge `0.77 -> 0.64`,
- four branch valleys with coherence around `0.52` to `0.56`.

This is a direct graph-like abstraction: a routing hub and branch edges. It is conceptually useful, but it is too literal for retained-control PDE stability. A hub basin can become a new support center. Branch valleys can become active routes or detector-legible split structure.

Stable alias:

```text
configs/landscapes/cell-4-stable.json
```

P26G source:

```text
configs/landscapes/p26g-step33b10-subthreshold-cell4-hub-branches-control-v1.json
```

Functional changes:

- B8 stable cell-3-like structure was retained,
- the hub became smaller and pressure-neutral (`radius 0.021`, coherence `0.744`),
- the hub ridge was moderate (`0.758 -> 0.740`),
- branch valleys were raised close to cytoplasm (`0.740`) instead of original low route values,
- branches were authored as imprints, not transport declarations.

Why this was needed:

The hub had to be present without becoming a source, sink, or routing node. The stable design therefore made the hub pressure-neutral and kept the branch paths subthreshold. This preserves cell-4-like topology as a retained geometry, while avoiding the false claim that PDE geometry has produced graph-native routing.

Result:

`B10` became the stable cell-4-like retained-control geometry:

```text
stable_structure_preserved_under_relaxation
partial transport alignment with mixed paths
no active routing claim
```

Interpretation:

```text
Cell-4 stability requires a hub that is pressure-neutral before it can be tested as a router.
```

## 9. Transit Variant: Cell-3-Stable-Withtransit

Stable-withtransit alias:

```text
configs/landscapes/cell-3-stable-withtransit.json
```

P26G source:

```text
configs/landscapes/p26g-step33b17-serial-east-south-bias-cell3-control-v1.json
```

Base:

```text
cell-3-stable / B8
```

Design change:

B17 did not simply strengthen all channels. Earlier attempts showed that stronger or closed-loop route geometry quickly becomes detector-legible. B17 instead de-emphasized the west branch and biased the nucleus-to-east-to-south serial chain.

Measured outcome:

```text
structure_class = stable_structure_preserved_under_relaxation
transport_class = robust_transport_aligned_non_directed
max Appendix-C leakage sum = 0.0
max path directional consistency = 0.097223
```

Signed tail flux:

```text
nucleus -> west: +0.0000919
nucleus -> east: +0.0003761
east -> south:   +0.0004226
```

Interpretation:

B17 is a useful transit signal because all three authored path signs point in the intended direction while retained-control leakage remains zero. But it is not a directed-transport seed. The directional component is small relative to absolute tangent flux, so the correct wording is:

```text
stable channel-aligned non-directed transit signal
```

Not:

```text
loop transport, graph routing, semantic transfer, or active circulation
```

## 10. Transit Variant: Cell-4-Stable-Withtransit

Stable-withtransit alias:

```text
configs/landscapes/cell-4-stable-withtransit.json
```

P26G source:

```text
configs/landscapes/p26g-step33b21-hub-pressure-rectifier-cell4-control-v1.json
```

Base:

```text
cell-4-stable / B10
```

Design change:

B21 did not add a stronger routing branch. Stronger hub-route preference was tested and became leaky in B19/B20/B22. B21 instead used a mild asymmetric hub ridge as a source-local pressure rectifier.

Measured outcome:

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

Interpretation:

B21 is useful because it produced a strong localized branch-direction signal without Appendix-C leakage. It is not clean routed transport because the branch signs are not role-consistent. The strongest localized signal is hub-to-south, but it points opposite the authored tangent convention.

Correct wording:

```text
stable hub/branch rectifier signal with mixed path signs
```

Not:

```text
cell-4 routing success, graph-like branch dispatch, semantic transfer, or active transport proof
```

## 11. The General Translation Recipe

For newcomers, the practical recipe is:

1. Start with the abstract cell role.
2. Identify which primitive makes the role detector-legible under PDE relaxation.
3. Replace direct semantic strength with pressure handling.
4. Add buffers before adding new components.
5. Add component interiors as damping or baffle structures before adding route semantics.
6. Add channels as subthreshold imprints before testing transport.
7. Add hubs as pressure-neutral structures before testing routing.
8. Treat every transport result as non-promoting until P24/P25-style evidence says otherwise.

In compact form:

```text
abstract node  -> identity-bearing pressure object
abstract edge  -> subthreshold relaxation imprint
abstract hub   -> pressure-neutral junction
abstract route -> measured flux tendency, not semantic transfer
```

## 12. What Changed From Original to Stable Cells

| Cell | Original abstraction | Stable functional replacement | Why |
|---|---|---|---|
| `cell-1` | high-coherence nucleus inside cytoplasm | moderate nucleus + hard inner membrane + perinuclear buffer + pressure shells | prevents nucleus from becoming a false support source |
| `cell-2` | three organelle basins | three low-contrast organelle baffles with internal damping pockets | prevents organelles from becoming independent nuclei |
| `cell-3` | explicit low-coherence channels | subthreshold channel imprints near cytoplasm coherence | preserves path preference without route leakage |
| `cell-4` | hub basin plus branch valleys | pressure-neutral hub plus subthreshold branch imprints | preserves topology without graph-like routing claims |
| `cell-3-withtransit` | not present in original set | B17 serial east-south bias | induces signed channel-aligned flux without leakage |
| `cell-4-withtransit` | not present in original set | B21 hub pressure rectifier | induces localized hub/branch signal without clean routing claim |

## 13. What This Means for Future Seed Design

The stable cells are reusable because they encode functional geometry, not just historical cell labels.

Future PDE-RC seed design should use them as building blocks under these rules:

- Use `cell-X-stable` when the lane needs retained-control stability.
- Use `cell-X-stable-withtransit` only when a transport-aligned signal is relevant and the non-promoting boundary is acceptable.
- Do not treat `withtransit` as transport proof.
- Do not replace Paper-25 claim gates with visual interpretation.
- When adding new structure, first ask what pressure role it has.
- When a structure leaks, diagnose the pressure role before changing semantic labels.

The main result is:

```text
PDE-RC cells become stable when abstract structure is rewritten as pressure topology.
```

This is the practical bridge from early RC cell sketches to stable functional PDE-RC seeds.
