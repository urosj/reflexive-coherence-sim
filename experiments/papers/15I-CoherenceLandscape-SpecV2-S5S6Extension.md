# 15I — Coherence Landscape Spec v2 (S5/S6 Extension Proposal)

Date: 2026-04-02

Companion to:
- `experiments/papers/15-CoherenceLandscape-GapAndPlan.md`
- `experiments/papers/15A-CoherenceLandscape-ImplementationChecklist.md`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

Status:
- implemented for current scope
- validation-backed extension for strict S5/S6 Wave-1 diagnostics
- v2 extension (opt-in; v1 defaults unchanged)

---

## 1) Purpose

Define a minimal `LandscapeSpec` v2 extension that is sufficient to express strict Wave-1 substrate diagnostic families:

- S5 asymmetric annulus,
- S6 periodic seam-spanning ring.

The goal is not a broad geometry-language redesign. The goal is to add only what is needed to make S5/S6 first-class and reproducible, while preserving v1 behavior for existing landscapes.

---

## 2) Why this extension exists

In 24E Wave 1, S5 and S6 are high-value diagnostics:

- S5 tests whether slight asymmetry can support distributed parenthood instead of immediate inward collapse.
- S6 tests whether periodic topology materially supports parenthood, rather than merely permitting it.

If the compiler cannot express these families cleanly, Wave-1 conclusions risk reflecting language limits instead of substrate limits.

---

## 3) Scope and non-goals

In scope:
- seam-aware periodic geometry construction for basin/ridge/valley distance evaluation,
- minimal asymmetric annulus controls for ridge primitives,
- manifest and schema provenance for v2 fields,
- test coverage and backward-compatibility gates.

Out of scope:
- PDE runtime changes,
- new stage/verdict logic in P24,
- broad new primitive classes,
- changes to default v1 landscape behavior.

---

## 4) Spec v2 schema delta (proposed)

### 4.1 Versioning and compatibility

- `schema_version` adds `2.0.0`.
- v1 (`1.0.0`) remains fully valid and unchanged.
- v2 fields are optional and ignored by v1 specs.

### 4.2 New top-level geometry contract

Add optional top-level object:

```json
"geometry": {
  "distance_mode": "euclidean",
  "period_x": 1.0,
  "period_y": 1.0
}
```

Rules:
- `distance_mode`: `"euclidean"` (default) or `"periodic_torus"`.
- `period_x`, `period_y`: positive floats; default `1.0`.
- if `distance_mode="euclidean"`, periods are informational only.

### 4.3 Optional per-primitive distance override

For `basin`, `ridge`, and `valley`:

```json
"distance_mode_override": "inherit"
```

Allowed values:
- `"inherit"` (default),
- `"euclidean"`,
- `"periodic_torus"`.

Purpose:
- allow targeted seam tests without forcing the entire landscape to periodic-distance construction.

### 4.4 Ridge asymmetry controls (S5 minimal support)

Add optional fields to `ridge` primitive:

```json
"shape_mode": "circular",
"anisotropy_ratio": 1.0,
"orientation_deg": 0.0,
"angular_modulation_amplitude": 0.0,
"angular_modulation_phase_deg": 0.0
```

Rules:
- `shape_mode`: `"circular"` (default) or `"elliptic"`.
- `anisotropy_ratio`: `>= 1.0` (only used for `elliptic`).
- `orientation_deg`: float degrees.
- `angular_modulation_amplitude`: `0.0 .. 0.7` (small/moderate asymmetry by contract).
- `angular_modulation_phase_deg`: float degrees.
- compiler must reject parameter combinations that invert annulus ordering or produce degenerate effective radii/thickness.

Interpretation:
- `elliptic` + `anisotropy_ratio` gives anisotropic ring support.
- angular modulation gives controlled nonuniform ring thickness/coherence.
- defaults preserve v1 circular symmetric behavior.

### 4.5 Canonical v2 examples (minimal)

S5-like ridge fragment:

```json
{
  "type": "ridge",
  "name": "asymmetric_ring",
  "parent": "cytoplasm",
  "ridge_type": "boundary",
  "inner_radius": 0.28,
  "outer_radius": 0.34,
  "interior_coherence": 0.82,
  "exterior_coherence": 0.18,
  "shape_mode": "elliptic",
  "anisotropy_ratio": 1.25,
  "orientation_deg": 35.0,
  "angular_modulation_amplitude": 0.20,
  "angular_modulation_phase_deg": 210.0
}
```

S6-like top-level geometry:

```json
"geometry": {
  "distance_mode": "periodic_torus",
  "period_x": 1.0,
  "period_y": 1.0
}
```

---

## 5) Compiler patch proposal (concrete)

### 5.1 Schema validator updates

File targets:
- `experiments/scripts/landscape_schema.py`

Changes:
- add `SCHEMA_VERSION` support for `2.0.0`,
- validate top-level `geometry`,
- validate per-primitive `distance_mode_override`,
- validate new ridge asymmetry fields.

### 5.2 Distance-kernel updates

File targets:
- `experiments/scripts/landscape_compiler_core.py`

Add helper kernels:
- wrapped axis delta:
  - `delta = min_abs_signed(x - c, period)`,
- point distance under mode:
  - euclidean current behavior,
  - periodic torus using wrapped deltas per axis.

Apply to:
- basin mask distance,
- ridge annulus distance (parent-centered),
- valley distance.

### 5.3 Valley periodic path distance (robust first version)

For periodic mode, compute polyline distance against tiled path lifts:
- replicate path points with offsets in `{(-1,0,1)} x {(-1,0,1)}` scaled by periods,
- take minimum distance over lifted copies.

Rationale:
- simple, deterministic, and good enough for v2 Wave-1 diagnostics.

### 5.4 Ridge asymmetry rasterization

For ridge with `shape_mode="elliptic"`:
- rotate coordinate frame by `orientation_deg`,
- scale one axis by `anisotropy_ratio` before radial distance.

For angular modulation:
- compute polar angle in local frame,
- modulate effective radius/coherence by:
  - `1 + A * cos(theta - phase)`.

Defaults (`A=0`, ratio=1) reproduce v1 exactly.

### 5.5 Manifest/provenance additions

Emit in `meta.json`:
- `schema_version`,
- `geometry.distance_mode`,
- `geometry.period_x`,
- `geometry.period_y`,
- per-primitive v2 fields when present,
- deterministic compiler version tag for v2 path.

These fields are required to be campaign-consumable downstream so governed-campaign summaries can distinguish:
- strict v2 S5/S6 substrates,
- v1-compatible baselines,
- and any temporary approximation paths.

---

## 6) Test plan (required)

### 6.1 Backward compatibility

- Existing `cell-0..cell-4` compile outputs unchanged for identical inputs.
- Existing tests continue passing without fixture edits unless expected metadata expansion is intentional.
- when v2 fields are absent, compiler behavior remains v1-equivalent by default.

### 6.2 New schema tests

Add/extend:
- valid v2 geometry cases,
- invalid `distance_mode`,
- invalid periods (`<=0`),
- invalid asymmetry ranges.

### 6.3 New geometry tests

S5 test:
- asymmetric ridge produces measurable nonuniform annular support (non-degenerate).

S6 test:
- same seam-spanning geometry under `periodic_torus` and `euclidean` must produce materially different compiled support topology/connectivity where expected.
- seam-near geometry is contiguous under periodic mode and not equivalent under euclidean mode.

### 6.4 Determinism tests

- repeated v2 compile on same input yields identical `init_field.npz` and stable hash.
- include fixed expected-hash fixtures for one strict S5 landscape and one strict S6 landscape.

---

## 7) Acceptance criteria

This proposal is complete when:

- v2 schema fields are validated and documented,
- S5 and S6 can be expressed directly (without ad hoc overlap hacks),
- Euclidean and periodic seam-spanning constructions are distinguishable where expected,
- v1 behavior remains default and unchanged,
- determinism and compatibility tests are green,
- outputs carry explicit v2 provenance,
- no PDE runtime behavior changes are introduced by this extension.

---

## 8) Implementation sequence (recommended)

1. Schema patch and fixtures.
2. Distance-kernel periodic mode.
3. Ridge asymmetry mode.
4. Compiler/manifest emit updates.
5. Tests (compatibility + S5/S6 + determinism).
6. Add minimal runbook examples for S5/S6.

If implementation complexity becomes unexpectedly high:
- ship periodic distance mode first (S6 strict support),
- keep S5 on constrained approximation temporarily,
- then complete ridge asymmetry in a short follow-up.

---

## 9) Linkage to 24E

24E should continue treating this as a substrate-language capability dependency, not a discovery-claim surface:

- 15I owns landscape expressiveness.
- 24E owns Wave-1 diagnostic interpretation and campaign progression rules.

Wave-1 conclusions in 24E should cite campaign artifacts and indicate whether S5/S6 were run on:
- strict v2 substrate definitions,
- or temporary approximation paths.
