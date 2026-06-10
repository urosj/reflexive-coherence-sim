# Landscape Specs (Paper 15 v1/v2)

Canonical `LandscapeSpec` fixtures used by Paper-15 and 24E Wave-1 substrate discovery.

## Tier 0: v1 baseline family (historical canonical)

- `configs/landscapes/cell-0.json`
- `configs/landscapes/cell-1.json`
- `configs/landscapes/cell-2.json`
- `configs/landscapes/cell-3.json`
- `configs/landscapes/cell-4.json`

Progressive v1 semantics:
- `Cell-0`: one basin + one outer ridge
- `Cell-1`: `Cell-0` + nucleus basin + nucleus ridge
- `Cell-2`: `Cell-1` + three organelle basins (+ ridges)
- `Cell-3`: `Cell-2` + valley channels
- `Cell-4`: `Cell-3` + saddle-like routing junction via hub basin + branch valleys

## Tier 0B: P26G stable PDE-native cell equivalents

These are copied aliases of the P26G stable retained-control results, placed alongside the original `cell-X` seeds for direct reuse. They are not replacements for the historical baseline cells.

- `configs/landscapes/cell-1-stable.json`
  - copied from `p26g-family-a10-pressure-lobe-circularized-cell1-control-30ac-v1.json`
  - role: stable cell-1-like retained-control geometry
- `configs/landscapes/cell-2-stable.json`
  - copied from `p26g-step33b6-central-nucleus-three-organelle-baffles-control-v1.json`
  - role: stable cell-2-like central nucleus plus organelle pressure baffles
- `configs/landscapes/cell-3-stable.json`
  - copied from `p26g-step33b8-subthreshold-cell3-loop-channels-control-v1.json`
  - role: stable cell-3-like subthreshold loop-channel imprint
- `configs/landscapes/cell-4-stable.json`
  - copied from `p26g-step33b10-subthreshold-cell4-hub-branches-control-v1.json`
  - role: stable cell-4-like pressure-neutral hub and branch imprint
- `configs/landscapes/cell-3-stable-withtransit.json`
  - copied from `p26g-step33b17-serial-east-south-bias-cell3-control-v1.json`
  - role: stable cell-3-like geometry with transport-aligned, non-directed signal
- `configs/landscapes/cell-4-stable-withtransit.json`
  - copied from `p26g-step33b21-hub-pressure-rectifier-cell4-control-v1.json`
  - role: stable cell-4-like geometry with hub/branch rectifier signal

Claim boundary:

- `cell-X-stable` means retained-control stable under the P26G/P25 envelope that produced it.
- `cell-X-stable-withtransit` means stable with measured transport-aligned signal, not graph-equivalent routing, semantic transfer, spark, collapse, or commitment.
- The copied JSON metadata is intentionally left as the source P26G metadata so provenance remains explicit.

Tutorial:

- `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md` explains how the original abstract `cell-X` seeds were translated into RC-stable functional pressure geometries.

## Tier 1: strict v2 canonical substrate defaults (primary Wave-1 anchors)

- `configs/landscapes/s5-asymmetric-annulus.json`
- `configs/landscapes/s6-periodic-seam-ring.json`

These are the authoritative strict v2 defaults for:
- `S5` asymmetric annulus family
- `S6` periodic seam-spanning family

## Tier 2: strict v2 bridge/comparator variants (secondary)

- `configs/landscapes/cell-1-s5-asymmetric-annulus.json`
- `configs/landscapes/cell-1-s6-periodic-seam-ring.json`
- `configs/landscapes/cell-4-s5-asymmetric-annulus.json`
- `configs/landscapes/cell-4-s6-periodic-seam-ring.json`

These are cell-anchored comparator bridges between baseline families and strict v2 S5/S6 families.

## Validation entrypoint

- `./venv/bin/python experiments/scripts/validate_landscape_spec.py`
- or `python experiments/scripts/validate_landscape_spec.py`

Validate only strict v2 canonical defaults:

```bash
./venv/bin/python experiments/scripts/validate_landscape_spec.py \
  --spec configs/landscapes/s5-asymmetric-annulus.json \
  --spec configs/landscapes/s6-periodic-seam-ring.json
```

## Compiler entrypoint

```bash
./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec configs/landscapes/s5-asymmetric-annulus.json \
  --nx 512 --ny 512 --dx 0.1 \
  --out outputs/landscapes/s5-asymmetric-annulus
```

## Detectability gate

```bash
./venv/bin/python experiments/scripts/check_landscape_detectability.py \
  --init-field outputs/landscapes/s5-asymmetric-annulus/init_field.npz \
  --spec configs/landscapes/s5-asymmetric-annulus.json \
  --family cell-1 \
  --strict
```

Note:
- detectability family thresholds are currently defined for `cell-0..cell-4`.
- S5/S6 strict families should use artifact inspection + governed campaign comparators until dedicated S-family detectability profiles are added.
