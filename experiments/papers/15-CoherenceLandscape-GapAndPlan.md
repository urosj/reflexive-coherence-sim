# Paper 15 — Coherence Landscape Gap (v12–v16) and Implementation Plan

## Summary

The new compositional landscape paper (`papers/2026-02-ComposingCells.md`) defines a richer object than our current initialization path: a **described coherence landscape** composed from primitives (basins, ridges, valleys, saddles, plateaus), potentially hierarchical, with explicit biological interpretation.

Current v12-v16 sims still initialize `C` mainly from Gaussian seeds loaded from `configs/blobs.json` (the current basin-like seed file; in older notes this is often referred to as `basins.json`). This gives tunable starts, but not a first-class landscape description that can be interpreted and compiled into a coherent initial field artifact.

This paper defines the implementation gap and a concrete plan to close it with:

- an **external landscape compiler utility** (outside sim loop),
- a version-compatible **compiled init-field artifact**,
- only **minor simulator changes** to load precompiled fields instead of blob seeds when requested.

The objective is to treat landscape composition as a build step, not as solver logic.

## The Gap: What We Have vs What Paper 2026-02 Requires

What current v12-v16 does:

- load Gaussian blob specs from `configs/blobs.json` through `configs/blob_config.py`,
- construct `C0` as sum of blobs + noise,
- continue with existing PDE/invariant/closure pipeline.

What the compositional construction paper requires:

- describe landscapes declaratively (not hardcoded in simulation),
- represent primitives and relations (nested basins, membrane ridges, valleys/channels),
- compile those descriptions into a concrete `C0` field artifact,
- preserve provenance so runs can be traced back to a landscape spec + compiler version.

Primary gap:

- we have seed-level parameterization, but not a landscape-level specification and compilation toolchain.

## Scope and Non-Goals

In scope:

- external tool: `landscape spec -> compiled C0 artifact`,
- minimal sim loader hook for v12-v16,
- diagnostics and validation for compiled landscapes,
- reproducible provenance (spec hash, compiler version, build params).

Out of scope:

- changing PDE operators or closure mathematics in this paper,
- embedding DSL parsing/composition logic inside simulation core,
- replacing existing blob initialization as default behavior.

## Operational Experiment Contract (Bridge to Paper 14)

To make composition directly useful for read-back efficacy work, every landscape experiment in this paper should follow a fixed contract.

What to generate:

- a set of initial `C0` fields compiled from primitive compositions,
- optional compile-time auxiliary masks (ridge/valley/basin labels),
- optional initial transport hints only if explicitly enabled (default: no custom `J0`).

What to hold constant (for comparability):

- same simulator version and solver path,
- same `dt`, clamps, regularizers, and projection settings,
- same `beta_rb` sweep protocol from Paper 14,
- same seeds and run horizon per comparison set.

What is expected to move:

- `OCR_active`, `FRG`, `LCE`, and `RLI` should move away from near-flat baseline behavior,
- active regions should become localized and interpretable (ridges/channels/junctions),
- recurrence metrics should become meaningful only when return pathways exist.

This keeps Paper 15 (landscape composition) aligned with Paper 14 (read-back observability/efficacy).

## Phenomenology-First Primitive Semantics

For implementation and validation, primitives are defined in field terms first; biological naming is a later labeling layer.

- ridge: steep gradient boundary (high `|grad C|`),
- valley: connective corridor (reduced/intermediate `C` with persistent directed transport),
- saddle: routing/branching locus (local junction/decision geometry),
- basin: coherence accumulation region (local attractor pocket).

Biological terms (membrane, ER, nucleus, etc.) are optional annotations, not required for algorithmic correctness.

## Definitions (Version-Compatible)

### Landscape Spec (`LandscapeSpec`)

A declarative source file (YAML/JSON) describing:

- meta: name, author, date, description, dimension,
- primitive set and parameters,
- optional potential/profile hints (with explicit compile policy),
- optional compile directives (feathering, normalization policy, masks).

This aligns conceptually with Appendix B in `papers/2026-02-ComposingCells.md`, but implementation starts with a strict v1 subset.

### Potential Profile Contract (`potential`)

Potential definitions in the spec (double-well, triple-well, soft-plateau, steep) are interpreted as **field-shaping and validation guidance** in v1, and optional dynamic-coupling inputs in v2.

v1 behavior (required):

- compiler records potential type/params in manifest,
- optional compile policy applies a profile transform to primitive target levels (for example remapping nominal coherence bands),
- compiler emits derived diagnostics (phase-band occupancy, basin contrast margins) for quality control.

v1 non-goal:

- no direct PDE potential replacement is introduced by this paper; solver physics remains unchanged.

v2 path (optional):

- pass potential profile as an auxiliary artifact to allow explicit initialization-consistent potential hooks when/if simulator lanes adopt them.

### Initial Flux Hint Contract (`initial_flux`)

`initial_flux` is supported as an optional spec section, but remains external-first and strictly opt-in.

v1 behavior (required):

- compiler validates and stores flux intent metadata (`direction`, `magnitude`, `channels`) in manifest,
- optional emits `J0_hint_x` / `J0_hint_y` arrays (not consumed by simulators by default),
- default run path ignores `J0_hint_*` unless explicit simulation flag enables it.

v1 non-goal:

- no hidden transport injection; baseline initialization semantics must stay comparable.

Suggested future loader flag:

- `--init-flux-hints on|off` (default `off`) to consume `J0_hint_*` only in explicitly marked experiments.

### Compiled Init Field (`CompiledInitField`)

A runtime artifact produced by the external compiler, containing:

- `C0`: float32 array, shape `[Ny, Nx]` (or `[Nz, Ny, Nx]` later),
- optional masks/aux channels (ridge mask, valley mask, basin labels),
- manifest metadata for provenance and compatibility checks.

Suggested container: `.npz` with a sidecar `meta.json` (or manifest embedded in NPZ as JSON string).

### Build Manifest (`LandscapeBuildManifest`)

Required provenance fields:

- `schema_version`,
- `compiler_version`,
- `spec_path`,
- `spec_sha256`,
- `nx`, `ny`, `dx` (and `nz` if present),
- `value_range` and normalization mode,
- compile timestamp.

### Compatibility Principle

If no compiled field is provided, sims keep current behavior (`configs/blobs.json` path). This preserves all existing scripts and regression baselines.

## External Tool Architecture (Primary Work)

The compiler lives outside active simulations (for example under `experiments/scripts/` or `experiments/landscape/`).

### Pipeline

1. Parse and validate `LandscapeSpec`.
2. Resolve primitive graph (parent/child, references, channels).
3. Rasterize primitives to grid domain.
4. Apply composition policy (overwrite/blend/min/max by primitive type).
5. Apply post-process policy (clamp/smooth/normalize if configured).
6. Emit `CompiledInitField` artifact + manifest + optional previews.

### v1 Primitive Support (Recommended)

Implement first:

- `basin` (disk/ellipse with coherence interior),
- `ridge` (annulus/band transition around parent basin),
- `valley` (channel path with width and coherence floor/cap).

Defer to v2 unless needed immediately:

- explicit `saddle` injectors,
- full plateau generation policies,
- 3D geometry and population/coupling macros.

### Canonical Seed Families (Comparable, Not Bespoke)

To avoid one-off artistic seeds, define a small fixed family for controlled sweeps.

- `Cell-0`: one basin + one enclosing ridge.
- `Cell-1`: `Cell-0` + nested nucleus basin + nucleus ridge.
- `Cell-2`: `Cell-1` + three organelle basins.
- `Cell-3`: `Cell-2` + two to three valleys (channels).
- `Cell-4`: `Cell-3` + one saddle-like routing junction (or ring corridor with branch point).

Each family uses a compact parameter set:

- basin radii and coherence levels,
- ridge width and interior/exterior contrast,
- valley width, depth, and path curvature,
- saddle/junction location and branch angle.

This enables reproducible version comparisons and parameter sweeps without changing semantic class.

### CLI Contract (Example)

```bash
./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec configs/landscapes/eukaryotic_cell_v1.yaml \
  --nx 1024 --ny 1024 --dx 0.1 \
  --out outputs/landscapes/eukaryotic_cell_v1
```

Output example:

- `outputs/landscapes/eukaryotic_cell_v1/init_field.npz`
- `outputs/landscapes/eukaryotic_cell_v1/meta.json`
- `outputs/landscapes/eukaryotic_cell_v1/preview.png` (optional debug-only)

### Canonical Visualization Policy (v1 and v2)

To avoid viewer drift, there is one authoritative visualization path for initial conditions:

- load the compiled field in the simulator and render step `0` (no evolution),
- treat simulator rendering as canonical for all inspection and comparison artifacts.

Compiler-side previews are allowed only as convenience/debug images and are non-authoritative.  
This policy remains in force for both v1 and v2.

## Minimal Simulator Changes (v12-v16)

Add only loader-level integration; keep solver core untouched.

### Required Flags

- `--init-field <path>`: optional path to compiled init artifact (`.npz`),
- `--init-field-key <name>`: default `C0`,
- optional `--init-mode auto|blob|field` (default `auto`).

### Initialization Rule

- if `init_mode=blob` or `--init-field` absent: current blob path unchanged,
- if `init_mode=field` (or `auto` with valid `--init-field`): load `C0` from artifact and skip blob composition,
- keep existing optional noise behavior explicit (default off for compiled fields unless flag says otherwise).

### Metadata Rule

Snapshot `meta.json` should include:

- `init_source`: `blob` or `compiled_field`,
- `init_field_path` (if used),
- manifest summary: `spec_sha256`, `compiler_version`, `schema_version`.

This keeps run provenance auditable for landscape experiments.

## Artifact Contract and Validation

### `init_field.npz` (required keys)

- `C0`: float32 `[Ny, Nx]`,
- optional: `ridge_mask`, `valley_mask`, `basin_labels`.
- optional: `J0_hint_x`, `J0_hint_y` (only for explicit flux-hint experiments).

### Validation Rules

- shape matches runtime grid (`nx`, `ny`) or fails with clear error,
- finite values only,
- value range policy enforced (for example clamp to `[0, C_max_init]`),
- optional mass normalization policy (`none`, `target_mass`, `target_mean`).

### Primitive Detectability Gate (Required)

Before simulation, compiled seeds must pass detector checks at `t=0`.

Required flow:

1. compile seed,
2. run primitive detectors on `C0`,
3. assert expected counts/topology for selected family.

Example assertions:

- `Cell-0`: one outer ridge loop and one dominant basin,
- `Cell-1`: one outer ridge loop + one nucleus ridge loop + two dominant basins,
- `Cell-2+`: expected organelle basin count present,
- `Cell-3+`: expected valley/channel count present,
- `Cell-4`: at least one routing junction/saddle marker detected.

Seeds failing detectability should be rejected before expensive PDE runs.

### Post-Compile `K`-Term Diagnostics (Required Offline)

To connect composition quality with RC mechanisms, compiler-side inspection should compute `K`-term proxy maps from `C0` (and optionally `J0_hint` when present):

- `lambda_map = lambda_C * C0 * g` (density substrate proxy),
- `xi_map = xi_C * (grad C0 outer grad C0)` (ridge/membrane proxy),
- `zeta_map = zeta_C * (J_hint outer J_hint)` when hints are present; otherwise report as unavailable at `t=0`.

Required scalar summaries:

- `lambda_rms`, `xi_rms`, optional `zeta_rms`,
- active-area fractions above fixed quantile thresholds,
- overlap metrics between `xi_map` hotspots and declared ridge masks.

This is an offline audit/validation step; it must not alter simulator dynamics.

### Determinism

Compiler should be deterministic given:

- same spec,
- same compile args,
- same compiler version.

This enables exact run replay.

## Offline Tooling Around the Compiler

Separate from simulators:

1. `validate_landscape_spec.py`
2. `build_coherence_landscape.py`
3. `inspect_coherence_landscape.py` (metrics + optional debug preview; not canonical viewer)
4. `check_landscape_detectability.py` (required pre-run gate)
5. `analyze_landscape_k_terms.py` (lambda/xi/zeta proxy diagnostics)

Suggested quick metrics:

- basin count/areas,
- ridge continuity score,
- valley connectivity graph,
- initial `C0` mass and histogram.

These are build-time diagnostics and should not live in active simulation loops.

## Landscape-to-Readback Connection (Loop-Capable Seeds)

Stable shapes alone are not enough for reflexive read-back signatures. For `RLI` and lagged effects to be interpretable, seeds should include return-capable structure:

- at least two basins with a connecting corridor,
- at least one routing point (saddle/junction) or closed ring corridor,
- nontrivial channel geometry so transport can branch and return.

A single isolated basin-with-ridge can be useful for stability controls, but it is not sufficient as a primary read-back efficacy seed.

## Implementation Plan (v12-v16 Compatible)

### Iteration 1: Canonical Spec + Schema Validator

- define `LandscapeSpec` schema v1,
- implement strict validation (types, ranges, reference integrity),
- add strict contracts for `potential` and optional `initial_flux`,
- provide canonical `Cell-0..Cell-4` example specs.

Acceptance:

- invalid references fail with actionable errors,
- potential and initial-flux sections validate with explicit allow/deny rules,
- schema version stamped in artifacts,
- canonical family specs pass validation in CI.

### Iteration 2: External Compiler v1 (Basins/Ridges/Valleys)

- implement rasterization/composition for v1 primitives,
- emit `init_field.npz` + `meta.json`,
- add preview export and summary metrics,
- emit `K`-proxy diagnostics (`lambda/xi/(optional zeta)`),
- add detectability checker with family-specific expected-count assertions.

Acceptance:

- compiled fields load correctly at target resolutions,
- deterministic output hash under fixed inputs,
- baseline compile time acceptable for 512/1024 grids,
- `K`-proxy diagnostics are stable/reproducible for canonical seeds,
- detectability gate passes for canonical family set.

### Iteration 3: Minimal Loader Hook in v12-v16

- add `--init-field` (and optional `--init-mode`) to v12-v16 active sims,
- optionally add `--init-flux-hints` (default off, explicit only),
- branch only in initialization section,
- preserve current blob defaults.

Acceptance:

- no behavior change for existing commands,
- field mode runs end-to-end in v12-v16,
- flux-hint mode is strictly opt-in and disabled by default,
- snapshot metadata includes init provenance.

### Iteration 4: Regression and Contract Tests

- unit tests for schema and compiler geometry,
- loader contract tests for v12-v16 (flags + metadata + shape checks),
- golden tests for deterministic canonical family specs,
- integration tests for fixed-condition Paper 14 metric sweeps (`OCR/FRG/LCE/RLI`).

Acceptance:

- CI catches schema drift and artifact incompatibility,
- compile + load path verified without GPU dependencies,
- metric movement from `Cell-0` to `Cell-4` is non-degenerate in at least one baseline lane.

### Iteration 5: Advanced Features (Optional)

- add saddle/plateau policies,
- add spec macros (population/coupling templates),
- add 3D extension path when needed.

Acceptance:

- advanced features do not break v1 artifacts,
- compatibility versioning remains explicit.

### Iteration 6: v2 Extension Types (Scoped)

Introduce the theory DSL extensions with explicit boundaries:

- `cell_population`: template replication with deterministic placement/jitter controls,
- `coupling`: cross-cell corridors/junction constraints (topology only in compiler, no solver changes),
- `external_field`: compile-time background shaping layer (kept separate from PDE forcing unless explicitly enabled).

Acceptance:

- v2 extensions are version-gated and do not change v1 seed outputs,
- provenance records extension use unambiguously,
- comparability suite can run with/without each extension class.

## Failure Modes to Guard Against

- spec flexibility without strict schema leads to non-reproducible builds,
- in-sim parser creep increases simulator complexity and version drift,
- silent normalization differences create false experimental conclusions,
- replacing default blob path too early breaks existing scripts and baselines.

Primary composition-specific failure modes:

- ridges too soft for current numerics: gradient boundary not strong enough to survive clamps/projection,
- valleys without directional drive: channels equalize quickly but do not sustain transport structure.

Practical tuning guidance:

- ridge effectiveness scales with contrast and inverse width (`DeltaC / width`), so ridge parameters must be tuned relative to gradient-term sensitivity (`xi` path),
- valley effectiveness depends on depth, curvature, and neighboring basin contrast; tune to produce persistent directed `J`, not only transient flattening.

Mitigation:

- strict schema + manifest hashes,
- external-only compiler boundary,
- explicit normalization policies,
- opt-in integration flags with default legacy path.

## Why This Matters

This closes a structural gap between theory and experiments:

- Paper 2026-02 gives a language for composing meaningful landscapes.
- v12-v16 currently consume simple seeds.
- The compiler bridge lets us run the same solver stack on semantically rich, reproducible initial states.

That enables experiments about **what landscape we apply RC to**, without confounding that question with changes to PDE numerics.

Expected direction of change versus single-Gaussian starts:

- higher and more localized `OCR_active`,
- non-flat `FRG` response under `beta_rb` sweeps,
- nontrivial `LCE` accumulation under fixed protocols,
- interpretable `RLI` only when loop-capable topology is present.

## Abstract (Proposed)

We identify a practical gap between compositional coherence-landscape theory and current RC simulation initialization in v12-v16. Existing runs are seeded primarily from Gaussian blob configurations, which do not encode hierarchical landscape structure (basins, ridges, valleys, saddles) described in the compositional construction framework. We propose an external, versioned landscape compiler that transforms declarative landscape specifications into compiled initial coherence-field artifacts, with manifest-level provenance, canonical `Cell-0..Cell-4` seed families, and required detectability checks at `t=0`. Integration into v12-v16 is intentionally minimal: optional loader flags for compiled fields and metadata pass-through, while preserving legacy blob defaults. This separation keeps solver dynamics unchanged, reduces simulator complexity, and enables reproducible Paper-14-style efficacy experiments (`OCR/FRG/LCE/RLI`) where landscape semantics are a first-class variable.
