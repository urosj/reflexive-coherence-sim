# **Coherence Landscape Compiler Implementation Checklist (v12-v16)**

Companion to `experiments/papers/15-CoherenceLandscape-GapAndPlan.md`.

---

## **0) Baseline Freeze and Comparison Envelope**

- [x] Freeze baseline Gaussian/blob runs for target lanes (`v12-cuda`, `v13-cuda`, `v14-cuda`, `v15-cuda`, `v16-cuda`) with aligned seeds/grids/horizon.
- [x] Lock Paper-14 metric envelope for comparison (`OCR_active`, `FRG`, `LCE`, `RLI`) with fixed scoring thresholds.
- [x] Define canonical artifact layout for landscape runs and comparisons.
- [x] Archive baseline summaries for post-composition deltas.

**Done when:** baseline pack is reproducible and version-tagged.

Iteration-1 status note:
- Full-horizon freeze pack generated at `outputs/p15-iter1-baseline/` (`512x512`, `2000` steps) with a versioned manifest.

---

## **1) `LandscapeSpec` v1 Schema + Validator**

- [x] Define schema contract (`meta`, `primitives`, compile directives, manifest-required fields).
- [x] Add strict contracts for `potential` (v1 compile guidance only) and optional `initial_flux`.
- [x] Validate primitive references and parent/child graph integrity.
- [x] Add schema fixtures for canonical `Cell-0..Cell-4`.

**Acceptance**
- Invalid specs fail with actionable errors.
- Schema versioning and compatibility policy are explicit.

---

## **2) External Compiler v1 (Basin/Ridge/Valley)**

- [x] Implement compiler pipeline: parse -> resolve -> rasterize -> compose -> post-process -> emit.
- [x] Implement v1 primitives: `basin`, `ridge`, `valley`.
- [x] Emit `init_field.npz` with `C0` and optional masks (`ridge_mask`, `valley_mask`, `basin_labels`).
- [x] Emit `meta.json` with manifest (`spec_sha256`, `compiler_version`, grid/discretization, normalization policy).
- [x] Ensure deterministic outputs for fixed inputs.
- [x] Keep compiler preview output (if any) explicitly debug-only and non-authoritative.

**Acceptance**
- Compiler outputs are deterministic and loadable at 512/1024 grids.
- Compile-time overhead is measured and bounded.

---

## **3) Canonical Seed Families (`Cell-0..Cell-4`)**

- [x] Provide canonical spec files for `Cell-0`, `Cell-1`, `Cell-2`, `Cell-3`, `Cell-4`.
- [x] Lock compact parameter ranges (radii, contrasts, ridge width, valley width/depth, junction location).
- [x] Add generation presets for aligned sweeps (same seeds/modes/steps).
- [x] Freeze first reference seed-family artifact pack.

**Acceptance**
- Family set is reproducible and directly comparable across lanes.

---

## **4) Primitive Detectability Gate (Required Pre-Run)**

- [x] Implement detector runner for basins/ridges/valleys/saddle-like junctions on `C0`.
- [x] Enforce family-specific count/topology assertions at `t=0`.
- [x] Fail fast on detectability mismatch before PDE execution.
- [x] Persist detectability report artifact per compiled seed.

**Acceptance**
- Only detectability-passing seeds can enter simulation matrix.

---

## **5) Post-Compile `K`-Term Diagnostics (Offline)**

- [x] Implement `analyze_landscape_k_terms.py` for `lambda_map`, `xi_map`, optional `zeta_map` (when flux hints exist).
- [x] Emit scalar summaries: `lambda_rms`, `xi_rms`, optional `zeta_rms`.
- [x] Emit overlap metrics between `xi` hotspots and declared ridge masks.
- [x] Store diagnostics in stable artifact format for comparison.

**Acceptance**
- `K`-proxy diagnostics are reproducible for canonical seeds.
- Diagnostics remain offline-only and do not alter solver dynamics.
- For families that declare ridge masks (`Cell-0..Cell-4`), `xi_map` hotspot overlap with `ridge_mask` must be `>= 0.80` (80%) on the configured hotspot threshold.

---

## **6) Minimal Simulator Loader Hook (v12-v16)**

- [x] Add `--init-field` and `--init-mode auto|blob|field` to active lanes.
- [x] Add optional `--init-field-key` (default `C0`).
- [x] Add optional `--init-flux-hints` flag (default `off`, explicit-only behavior).
- [x] Keep legacy blob init path as default and unchanged.
- [x] Add/confirm a step-0 visualization run path so simulator rendering is the canonical initial-condition viewer.
- [x] Extend snapshot `meta.json` with init provenance (`init_source`, `init_field_path`, manifest summary).

**Acceptance**
- Existing commands are behavior-identical without new flags.
- Field mode runs end-to-end in all target lanes.
- Canonical visualization uses simulator step-0 rendering; no separate authoritative compiler viewer.

---

## **7) Regression and Contract Tests**

- [x] Add schema/validator tests for valid and invalid `LandscapeSpec` cases.
- [x] Add compiler geometry tests for basin/ridge/valley rasterization.
- [x] Add golden-output tests for deterministic canonical family specs.
- [x] Add loader contract tests per lane (flags, shape checks, metadata propagation).
- [x] Add detectability-gate tests and `K`-diagnostics smoke tests.

**Acceptance**
- CI catches schema drift, artifact incompatibility, and loader regressions.

---

## **8) Paper-14 Metric Integration Runs**

- [x] Run aligned `beta_rb` sweeps for baseline blobs and compiled `Cell-0..Cell-4`.
- [x] Keep solver constants fixed (`dt`, clamps, regularizers, projection policy).
- [x] Score with existing read-back tooling and produce side-by-side metric panels.
- [x] Record expected directionality checks (localized `OCR_active`, non-flat `FRG`, nontrivial `LCE`, interpretable `RLI` with loop-capable topologies).

**Acceptance**
- At least one baseline lane shows non-degenerate movement from `Cell-0` to `Cell-4`.
- Non-degenerate movement is defined using configured thresholds (default from `experiments/scripts/readback_thresholds.json`):
  - `OCR_active >= 0.05`,
  - `FRG1` and `FRG2` both `>= 0.005`,
  - `FRG_saturation_ratio >= 0.6`,
  - `LCE_auc >= 0.01`,
  - `RLI` change is nontrivial (recommended gate: `|DeltaRLI_auc| >= 0.01`).
- Threshold values used for a run must be recorded in the run metadata/report.

---

## **9) Delivery Artifacts**

- [x] Publish canonical spec examples under `configs/landscapes/`.
- [x] Publish compiler/detector/diagnostic scripts under `experiments/scripts/`.
- [x] Publish runbook doc for build -> detect -> run -> score workflow.
- [x] Publish first comparison note summarizing baseline-vs-composed results.

**Acceptance**
- Another engineer/agent can reproduce the full workflow from docs and scripts only.

---

## **10) `LandscapeSpec` v2 Extension (Strict S5/S6 Support)**

Companion design/spec:
- `experiments/papers/15I-CoherenceLandscape-SpecV2-S5S6Extension.md`

- [x] Add schema support for v2 fields:
  - top-level `geometry.distance_mode` (`euclidean|periodic_torus`),
  - optional `period_x`, `period_y`,
  - optional per-primitive distance override.
- [x] Add ridge asymmetry controls for strict **S5 asymmetric annulus** expression:
  - elliptic/asymmetric annular support parameters,
  - bounded asymmetry validation to prevent degenerate annulus construction.
- [x] Add periodic seam-aware geometry construction for strict **S6 periodic seam-spanning ring** expression:
  - basin, ridge, and valley distance kernels,
  - explicit Euclidean-vs-periodic contrast tests for seam-spanning layouts.
- [x] Extend compiler manifest/provenance with v2 geometry flags:
  - schema version,
  - geometry distance mode,
  - periods,
  - per-primitive overrides,
  - v2 asymmetry fields when present,
  - deterministic compiler version tag.
- [x] Add v2 fixtures for:
  - `S5` asymmetric annulus,
  - `S6` periodic seam-spanning ring,
  - and schema contract tests.
- [x] Add compatibility tests proving:
  - v1 `Cell-0..Cell-4` behavior is unchanged,
  - and v1-equivalent behavior remains default when no v2 fields are present.
- [x] Add determinism tests for v2 landscapes:
  - repeated compile identical outputs,
  - plus one fixed expected-hash fixture for strict S5 and one for strict S6.
- [x] Add one minimal runbook path for S5 and one for S6.
- [x] Add explicit non-goal / regression guard:
  - no PDE runtime changes,
  - no P24 stage/verdict logic changes,
  - extension remains strictly a landscape expressiveness/provenance upgrade.

**Acceptance**
- `S5` asymmetric annulus and `S6` periodic seam-spanning ring are expressible as first-class landscapes without ad hoc approximation.
- Euclidean and periodic seam-spanning constructions are distinguishable where expected.
- v1 behavior remains default and backward compatible.
- v2 artifacts are deterministic and provenance-complete.
- Strict S5/S6 support is achieved without changing runtime RC evolution rules.

Section-10 status note:
- `LandscapeSpec` v2 strict S5/S6 implementation is complete and validated for Wave-1 use.
- Evidence bundle: `outputs/15I-v2-validation-2026-04-02/`:
  - `v2_behavior_report.json`
  - `s5_strict_c0.png`, `s5_strict_ridge_mask.png`
  - `s6_euclidean_c0.png`, `s6_euclidean_valley_mask.png`
  - `s6_periodic_c0.png`, `s6_periodic_valley_mask.png`
- Key tests:
  - `tests/test_landscape_spec_contract.py`
  - `tests/test_landscape_compiler_geometry.py`
  - `tests/test_landscape_compiler_contract.py`
  - `tests/test_landscape_compiler_golden.py`
  - `tests/test_landscape_compiler_v2_golden.py`
- Full landscape contract/compiler suite status: `45 passed`.

---

## **Suggested Delivery Order**

1. Baseline Freeze and Comparison Envelope
2. `LandscapeSpec` v1 Schema + Validator
3. External Compiler v1
4. Canonical Seed Families
5. Primitive Detectability Gate
6. Post-Compile `K`-Term Diagnostics
7. Minimal Simulator Loader Hook
8. Regression and Contract Tests
9. Paper-14 Metric Integration Runs
10. Delivery Artifacts
11. `LandscapeSpec` v2 Extension (S5/S6 Strict Support)

---

## **Implementation Iterations (Execution Plan)**

### **Iteration 1 — Contract + Seeds**

- [x] Complete sections 0 and 1.
- [x] Add canonical `Cell-0..Cell-4` specs (section 3 skeleton).

**Exit criteria**
- Comparison envelope and schema are frozen.
- Canonical seed specs validate cleanly.

### **Iteration 2 — Compiler + Detectability**

- [x] Complete sections 2 and 4.
- [x] Produce first compiled artifact pack for `Cell-0..Cell-4`.

**Exit criteria**
- Deterministic compiler output.
- Detectability gate enforces family expectations.

Iteration-2 status note:
- Compiler + detectability scripts are published under `experiments/scripts/`.
- Reference compiled pack with detectability reports is published at `outputs/p15-iter2-compiled-pack/`.
- Summary artifacts:
  - `outputs/p15-iter2-compiled-pack/compile_detect_summary_nx512_ny512.tsv`
  - `outputs/p15-iter2-compiled-pack/compile_detect_summary_nx1024_ny1024.tsv`

### **Iteration 3 — Loader + Provenance**

- [x] Complete section 6.
- [x] Add init provenance propagation to run metadata.

**Exit criteria**
- Field-init mode works across all target lanes.
- Legacy blob-default behavior unchanged.

Iteration-3 status note:
- Loader smoke run completed across `v12-cuda`..`v16-cuda` with default/blob/field triplets:
  - `outputs/p15-iter3-loader-smoke/summary.tsv`
- Default behavior parity verified: `default` and `--init-mode blob` produce identical `[HEADLESS DONE]` lines per lane.
- Field mode path verified end-to-end in all target lanes with compiled `Cell-0` artifact.

### **Iteration 4 — Tests + Diagnostics**

- [x] Complete sections 5 and 7.
- [x] Gate on CI passing for schema/compiler/loader/detectability checks.

**Exit criteria**
- Compiler and integration contracts are test-backed and stable.

Iteration-4 status note:
- Offline `K` diagnostics script and strict canonical-family runner are published:
  - `experiments/scripts/analyze_landscape_k_terms.py`
  - `experiments/scripts/run_landscape_iteration4_k_diagnostics.sh`
- Canonical diagnostics artifact pack is published at:
  - `outputs/p15-iter4-k-diagnostics/k_terms_summary_nx256_ny256.tsv`
- CI-style contract gate passes for schema/compiler/loader/detectability/diagnostics tests:
  - `python -m pytest -q tests/test_landscape_spec_contract.py tests/test_landscape_compiler_contract.py tests/test_landscape_compiler_geometry.py tests/test_landscape_compiler_golden.py tests/test_landscape_detectability_contract.py tests/test_landscape_loader_contract.py tests/test_init_field_loader.py tests/test_landscape_k_diagnostics_contract.py`

### **Iteration 5 — Efficacy Comparison Pack**

- [x] Complete section 8 and section 9.
- [x] Publish first baseline-vs-composed metric report.

**Exit criteria**
- Paper-14 metrics show interpretable composed-seed effects.
- Reproducible artifact pack is published.

Iteration-5 status note:
- Efficacy pack runner + summarizer scripts are published:
  - `experiments/scripts/run_landscape_iteration5_efficacy_pack.sh`
  - `experiments/scripts/summarize_landscape_efficacy.py`
- Runbook and first comparison note are published:
- Runbook, comparison note, and operator/agent guides are published:
  - `experiments/papers/15C-CoherenceLandscape-Runbook.md`
  - `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
  - `experiments/papers/15G-CoherenceLandscape-UsersGuide.md`
  - `experiments/papers/15H-CoherenceLandscape-AgenticGuide.md`
- First aligned efficacy artifact pack is published at:
  - `outputs/p15-iter5-efficacy/`
  - `outputs/p15-iter5-efficacy/summary/comparison_metrics.tsv`
  - `outputs/p15-iter5-efficacy/summary/comparison_panel.png`
- Current threshold-gate outcome on the fixed v16 profile (`seed=1`, `128x128`, `200` steps):
  - all conditions miss `OCR_active >= 0.05` (largest observed: `blob=0.00607`),
  - `Cell-4` passes 5/6 gates (`FRG1`, `FRG2`, `FRG_saturation_ratio`, `LCE_auc`, `|DeltaRLI_auc|`) but fails `OCR_active`,
  - non-degenerate `Cell-0 -> Cell-4` movement gate is currently `False`.
- Exit criteria remain open pending a profile that satisfies the non-degenerate movement gate.

---

## **Deferred (v2+)**

These are intentionally deferred until v1 completion:

- [ ] explicit saddle/plateau generation policies beyond v1 defaults,
- [ ] `cell_population` replication templates,
- [ ] `coupling` across multiple composed cells,
- [ ] `external_field` layering contract,
- [ ] 3D landscape compilation path.

**Rule**
- v2 work must not change v1 outputs/contracts without version bump and migration note.
- Single-viewer policy persists in v2: simulator step-0 rendering remains canonical; compiler previews remain debug-only.
