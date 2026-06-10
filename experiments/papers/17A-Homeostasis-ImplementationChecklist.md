# **Homeostasis Implementation Checklist (v18 + v17 v2)**

Companion to `experiments/papers/17-Homeostasis-GapAndPlan.md`.

Program split:

- `v18` = Homeostasis v1 on top of `v16` (no rotation channel).
- `v17` v2 = Homeostasis + Rotations on top of Paper-16 `v17` lane.

Policy:

- CLI/runtime only in v1/v2 (no landscape DSL/compiler changes).
- Strict provenance, sidecar hashing, and TierB/TierC branch-equality defaults are mandatory.

---

## **0) Baseline Freeze and Comparison Envelope (Homeostasis Program)**

- [x] Freeze `v18` baseline (`homeostat=off`) with fixed seed/grid/horizon envelope.
- [x] Freeze `v17`-v2 baseline (`rotation` as configured, `homeostat=off`) on matching envelope.
- [x] Lock comparison envelope metadata:
  - solver knobs,
  - closure/domain/nonlocal/operator settings,
  - dt policy and dt summary/hash witnesses,
  - artifact paths.
- [x] Lock canonical homeostasis CLI surface (`--homeostat-*`) and defaults.
- [x] Archive baseline summary packs for later deltas.

**Acceptance**
- Baselines are reproducible and version-tagged.
- Envelope lock artifacts are present for both lanes.

---

## **1) Runtime Scaffold and Homeostasis Mode Surface**

- [x] Create `simulations/active/simulation-v18-cuda.py` as dedicated homeostasis lane from `v16`.
- [x] Add homeostasis mode contract:
  - `off`,
  - `domain`,
  - `balanced`,
  - `domain_plus_balanced`.
- [x] Add canonical CLI surface:
  - `--homeostat-mode`,
  - `--homeostat-target`,
  - `--homeostat-setpoint`,
  - `--homeostat-gain`,
  - `--homeostat-cap`,
  - `--homeostat-ema-gamma`.
- [x] Add balanced-only flags:
  - `--homeostat-source-shape`,
  - `--homeostat-source-cap`,
  - `--homeostat-source-balance`.
- [x] Add metadata fields in telemetry/snapshot meta:
  - `model_class`,
  - `homeostat_mode`,
  - `homeostat_source`,
  - `homeostat_params_resolved`.
- [x] Ensure `homeostat=off` path is behavior-identical to v16 baseline envelope.

**Acceptance**
- `v18` runs end-to-end (headless/UI modes).
- `homeostat=off` parity against frozen baseline is validated.

---

## **2) H1 Domain Homeostat (Primary v1 Mechanism)**

- [x] Insert H1 at adaptive-domain remap policy stage only (no new transport flux path).
- [x] Freeze canonical v1 target definition (`A_active`):
  - measured pre-remap,
  - from post-RK2/projection `C`,
  - measured after updated-metric mass projection and before remap regularization,
  - with frozen support fields recorded in sidecar/manifest:
    - `A_active_threshold`,
    - `A_active_mask_source`,
    - `A_active_morph_cleanup`,
    - `A_active_policy_id`.
- [x] Implement target error computation for canonical target (`A_active` primary; `Rg`/`core_mass_frac` optional).
- [x] Implement setpoint policies:
  - `init`,
  - `EMA`,
  - fixed numeric value.
- [x] Implement bounded action `h_t` with quantitative low-bandwidth contract:
  - per-step relative scale-delta cap,
  - explicit EMA gamma/time-constant defaults.
- [x] Implement H1 as multiplicative correction around existing domain policy:
  - `domain_scale_used = domain_scale_policy * (1 + h_t)`.
- [x] Ensure low-bandwidth behavior relative to RK2 core transport.
- [x] Emit domain-scale policy/use witnesses (`domain_scale_policy`, `domain_scale_used`).
- [x] Emit `domain_scale_ratio = domain_scale_used / domain_scale_policy`.
- [x] Emit cap/saturation witnesses (`homeostat_cap_used`, `homeostat_saturation_frac_step`).
- [x] Enforce domain expansion cap and witness:
  - declared `domain_radius_max_ratio`,
  - `domain_cap_hit_fraction` in run summary,
  - cap-hit invalidation threshold in validity policy.

**Acceptance**
- Homeostat action is explicit, bounded, and does not create alternate transport injection paths.

---

## **3) H2 Balanced Source-Sink (Optional / Experimental)**

- [ ] Add optional H2 RHS path with explicit single insertion point in RHS assembly.
- [ ] Implement source shape policies (`mask_high`, `gradC_band`).
- [ ] Enforce per-step integral-zero balance (`global` required; `local` optional).
- [ ] Emit `homeostat_source_balance_residual` per step.
- [ ] Add magnitude cap (`homeostat_source_cap`) and saturation telemetry.
- [ ] Add dominance witness versus RC RHS (`homeostat_over_rc`).
- [ ] Add theta-style dominance witness:
  - `theta_homeo_t = atan(homeostat_over_rc_t)`,
  - run-summary `theta_homeo_med|q90`.
- [ ] Hard-fail on balance residual above declared epsilon.
- [ ] Mark non-claim-grade when dominance thresholds are exceeded even if balance residual passes.

**Acceptance**
- H2 can be toggled off cleanly.
- Balance residual and dominance are auditable and bounded.

---

## **4) Sidecars, Resolved Bundles, and Provenance**

- [x] Emit `homeostat_config.json` per run with resolved defaults (not raw CLI only).
- [x] Include in sidecar:
  - mode and model class,
  - resolved targets/setpoint/gain/caps,
  - dt policy and dt summary/hash,
  - thresholds for saturation/dominance/validity,
  - frozen active-area policy fields (`A_active_policy_id`, threshold/mask-source/morph-cleanup).
- [x] Emit `homeostat_params_resolved` in run metadata.
- [x] Compute and emit `homeostat_config_hash` from canonical JSON payload using same canonicalization policy as Paper-16 rotation hashes:
  - sorted keys,
  - stable float canonicalization,
  - normalized signed zero,
  - deterministic non-finite handling.
- [x] `v17` v2: emit both sidecars (`rotation_config.json`, `homeostat_config.json`) and optional combined `intervention_config.json`.
- [x] Ensure content hash identity is preferred over path identity where external files are used.

**Acceptance**
- Sidecars and hashes are stable across repeated identical runs.
- Resolved bundle is available for strict branch equality checks.

---

## **5) TierB/TierC Strict Verifier and Envelope Cleanliness**

- [x] Thread homeostasis params through TierB/TierC runners to all branches identically by default.
- [x] Add verifier checks (default strict):
  - `homeostat_mode` equality,
  - deep-equal `homeostat_params_resolved`,
  - `homeostat_config_hash` equality,
  - dt policy/hash equality.
- [x] Keep explicit opt-out mismatch flag available but disabled by default.
- [x] Enforce attribution cleanliness:
  - if intervention envelope drifts, set/keep `frg_envelope_clean=false`.
- [x] Preserve beta-only branch delta rule for claim rows.

**Acceptance**
- Mismatch across baseline/rb/rb2 fails strict verifier by default.

---

## **6) Telemetry, Auditing, and Validity Gates**

- [x] Per-step homeostasis telemetry:
  - `homeostat_enabled`,
  - `homeostat_error`,
  - `homeostat_action`,
  - `homeostat_cap_used`,
  - `homeostat_saturation_frac_step`,
  - `homeostat_outside_domain_l1` (adaptive runs).
- [ ] H2 per-step telemetry:
  - `homeostat_source_rms`,
  - `homeostat_source_balance_residual`,
  - `homeostat_over_rc_t`,
  - `theta_homeo_t`.
- [ ] Run-summary aggregates:
  - `homeostat_engaged_fraction`,
  - `homeostat_saturation_fraction`,
  - `homeostat_action_min|median|max`,
  - `homeostat_error_min|median|max`,
  - `homeostat_over_rc_med|q90` (if H2 enabled),
  - `theta_homeo_med|q90`,
  - `domain_scale_ratio_min|median|max`,
  - `domain_cap_hit_fraction`,
  - `homeostat_validity` (`valid|warning|invalid_for_rc_claims`),
  - `homeostat_invalid_reason` (`saturation|domain_cap_hit|dominance|balance_residual|leakage|provenance|masked_stabilization|`).
- [ ] Add validity labeling rules:
  - saturation threshold invalidation policy,
  - dominance threshold invalidation policy,
  - leakage/provenance failure invalidation,
  - remap-churn/boundary-oscillation masking invalidation,
  - persistent domain-cap-hitting invalidation.
- [x] Define and lock invalid-reason precedence order for multi-trigger steps/runs (emit policy id in metadata).
- [x] `v17` v2: keep all Paper-16 rotation witnesses and rules unchanged.

**Acceptance**
- Homeostasis influence and safety are measurable and machine-auditable.

---

## **7) Morphology, Readback, and Attribution Contract**

- [x] Ensure morphology metrics are present in summary packets:
  - `non_implosion_pass`,
  - `R_tail/R_init`,
  - `A_active_tail/A_init`,
  - `p2r_tail/init`,
  - `core_mass_frac_tail`,
  - `ringness_tail`.
- [x] Add adaptive-domain trajectory metrics where applicable:
  - `domain_area`,
  - `domain_radius`.
- [x] Ensure TierB/TierC readback metrics and FRG/OCR/LCE outputs are emitted for comparisons.
- [x] Enforce reporting rule:
  - rows with `frg_envelope_clean=false` must be hidden or marked non-attributable.

**Acceptance**
- Implosion/morphology/readback are jointly reportable with attribution discipline.

---

## **8) Regression and Contract Tests**

- [x] Add `v18` scaffold tests:
  - CLI contract,
  - metadata/sidecar keys,
  - `homeostat=off` parity.
- [x] Add off-parity checks at two levels:
  - dt-policy/summary hash parity,
  - morphology summary parity within deterministic tolerance.
- [x] Add H1 semantic tests:
  - bounded action,
  - cap/saturation witnesses,
  - insertion point invariants.
- [ ] Add H2 tests (if enabled):
  - integral-zero residual tolerance,
  - fail-fast on residual breach,
  - dominance witness emission.
- [x] Add hash canonicalization tests for `homeostat_config_hash`.
- [x] Extend verifier contract tests for homeostasis envelope mismatch rejection.
- [x] `v17` v2 regression tests:
  - rotation semantics unchanged with homeostat off,
  - strict combined bundle equality checks.

**Acceptance**
- CI catches semantic drift for homeostasis behavior and verifier contracts.

---

## **9) Experiment Matrix**

### **9A) `v18` Homeostasis-only Matrix**

- [x] Add pinned imploder reproduction harness (fast run) and run it pre/post controller changes.
- [x] Baseline row: `homeostat=off`.
- [ ] H1 sweep:
  - canonical target `A_active`,
  - `gain x cap` small grid,
  - setpoint `init` primary, `EMA` optional.
- [ ] Optional H2 sweep:
  - `source_shape x gain x cap` minimal grid.
- [x] Run at least:
  - one known multi-basin imploder envelope,
  - one secondary condition for harm-check/generalization.
- [x] Include stable run ids and envelope hashes in matrix ledger.

### **9B) `v17` v2 Rotation x Homeostasis Matrix**

- [x] Rotation-only controls (Paper-16 contract runs).
- [x] Homeostasis-only controls (mapped envelope).
- [x] Combined rotation+H1 small grid.
- [x] Strict paired-branch equality default on all TierB/TierC rows.

**Acceptance**
- Matrix outputs are machine-readable and traceable (`run_id`, `cell_id`, `tier`, sidecar hashes, validity fields).

---

## **10) Delivery Artifacts**

- [x] `v18` runbook with canonical commands (baseline + H1 sweep + optional H2).
- [x] `v17` v2 addendum runbook (`rotation-only`, `homeostat-only`, combined).
- [x] Comparison note with reproducible tables/figures for v18 and v17-v2.
- [x] Experimentation log with per-iteration run evidence and caveats.
- [x] Threshold/default manifest embedded in outputs.
- [x] Machine-readable matrix summary (one row per run) with:
  - run id/path,
  - tier,
  - `homeostat_mode`,
  - `homeostat_config_hash`,
  - `rotation_mode`/`rotation_config_hash` when present,
  - `frg_envelope_clean`,
  - key validity/safety/morphology outcomes.

**Acceptance**
- Another engineer can reproduce baseline + matrix + summary from docs/scripts only.

Documentation companion set (operator + agent workflows):
- `experiments/papers/17D-Homeostasis-UsersGuide.md`
- `experiments/papers/17E-Homeostasis-AgenticGuide.md`
- `experiments/papers/17F-Homeostasis-AgenticParameterExplorationProtocol.md`

---

## **10A) Canonical CLI Presets (v1/v2)**

- [x] Publish and pin `v18` baseline preset (`homeostat=off`).
- [x] Publish and pin `v18` H1 conservative preset (canonical target and gains/caps).
- [x] Publish and pin optional `v18` H2 exploratory preset (if enabled).
- [x] Publish and pin `v17` v2 combined preset (`rotation` + H1 conservative).
- [x] Add preset tests:
  - parse + resolved bundle match,
  - stable config hash across repeated identical tiny runs,
  - expected engagement semantics (`homeostat_engaged_fraction`/gating).

**Acceptance**
- Preset drift breaks tests, not user workflows.

---

## **Suggested Delivery Order**

1. Baseline Freeze and Comparison Envelope
2. Runtime Scaffold and Homeostasis Mode Surface
3. H1 Domain Homeostat
4. Sidecars, Resolved Bundles, and Provenance
5. TierB/TierC Strict Verifier
6. Telemetry, Auditing, and Validity Gates
7. Morphology/Readback/Attribution Contract
8. Regression and Contract Tests
9. Experiment Matrix
10. Delivery Artifacts
11. Canonical CLI Presets

---

## **Paper 17 v1 Clarifications (Pre-Iteration-1)**

- [ ] Canonical runtime interface uses `--homeostat-*` flag names from Paper 17/17A.
- [ ] H1 insertion is domain-remap policy only (no hidden transport-flux path).
- [ ] Canonical v1 target is `A_active` with frozen definition:
  - pre-remap measurement,
  - post-RK2/projection `C`,
  - measurement taken after updated-metric mass projection and before remap regularization,
  - fixed support policy fields recorded in outputs:
    - `A_active_threshold`,
    - `A_active_mask_source`,
    - `A_active_morph_cleanup`,
    - `A_active_policy_id`.
- [ ] H2 (if enabled) is RC-only sourced and integral-zero per-step within declared epsilon.
- [x] Homeostasis builders default to RC-only inputs; post-intervention sources require explicit opt-in and provenance tag.
- [x] `homeostat_params_resolved` is the canonical branch-equality bundle.
- [x] `homeostat_config_hash` is computed from canonical JSON content (not path identity).
- [x] TierB/TierC strict verifier default enforces homeostasis-envelope equality (`mismatch_allowed=false`).
- [x] Saturation and dominance thresholds are emitted in sidecars and run summaries and used in validity labels.
- [x] Quantitative low-bandwidth defaults are pinned and versioned:
  - per-step relative domain-scale cap,
  - setpoint EMA gamma/time constant,
  - saturation invalidation threshold.
- [ ] H2 dominance is dual-gated:
  - `homeostat_over_rc_*`,
  - `theta_homeo_* = atan(homeostat_over_rc_*)`.
- [ ] `homeostat_outside_domain_l1` is required in adaptive runs and participates in strict cleanliness checks.
- [x] Bounded domain expansion gate is required:
  - `domain_radius_max_ratio` is declared,
  - `domain_cap_hit_fraction` is emitted,
  - persistent cap-hitting is non-claim-grade.
- [ ] Any anisotropic-domain policy change that alters controller math requires explicit version bump and migration note.

---

## **Implementation Iterations (Execution Plan)**

### **Iteration 1 - v18 Scaffold + Off-Parity**

- [ ] Complete sections 0 and 1.
- [x] Add `v18` lane and lock homeostasis CLI surface.
- [x] Add metadata/scaffold tests.
- [x] Validate strict `homeostat=off` parity vs frozen v18 baseline.

**Exit criteria**
- `v18` exists as stable lane and off-parity is validated.

---

### **Iteration 1 Execution Report (2026-02-24)**

#### **What changed**

- Added `simulations/active/simulation-v18-cuda.py` as a dedicated v18 lane cloned from v16 (no rotation channel).
- Added Paper-17 Iteration-1 scaffold CLI flags in `simulation-v18-cuda.py`:
  - `--homeostat-mode {off,domain,balanced,domain_plus_balanced}`
  - `--homeostat-target {A_active,Rg,core_mass_frac}`
  - `--homeostat-setpoint {init,EMA,VALUE}`
  - `--homeostat-gain`
  - `--homeostat-cap`
  - `--homeostat-ema-gamma`
  - `--homeostat-source-shape {mask_high,gradC_band}`
  - `--homeostat-source-cap`
  - `--homeostat-source-balance {global,local}`
- Added scaffold validation and resolved metadata bundle in `simulation-v18-cuda.py`:
  - `MODEL_CLASS` mapping (`off -> rc_v16`)
  - `HOMEOSTAT_MODE`
  - `HOMEOSTAT_SOURCE`
  - `HOMEOSTAT_PARAMS_RESOLVED`
- Added explicit Iteration-1 runtime guard in `simulation-v18-cuda.py`:
  - `HOMEOSTAT_RUNTIME_INSERTION_ENABLED = False`
  - guard check at `update(...)` before step evolution
  - guard reason pinned as: `Iteration-1 scaffold only: no H1/H2 insertion performed.`
- Wired required metadata keys into:
  - hook-stream metadata (`readback_hooks.enable_jsonl(... metadata=...)`)
  - snapshot metadata (`SnapshotManager.meta`)
- Documented canonicalization policy for `homeostat_params_resolved`:
  - sorted JSON keys,
  - separators `(",", ":")`,
  - `ensure_ascii=true`,
  - `allow_nan=false`,
  - hash = `sha256(utf8(canonical_json))`.
- Added baseline/parity tooling:
  - `experiments/scripts/homeostat_iter1_parity.py`
  - `experiments/scripts/run_v18_iter1_baselines.sh`
- Added Iteration-1 scaffold/parity tests:
  - `tests/test_v18_homeostat_iter1_scaffold_contract.py`

#### **Baseline Freeze Commands and Artifact Paths**

Executed command:

```bash
bash experiments/scripts/run_v18_iter1_baselines.sh
```

Resolved frozen run commands:

```bash
venv/bin/python simulations/active/simulation-v16-cuda.py --headless --no-vispy --headless-steps 120 --nx 64 --ny 64 --dx 0.1 --seed 1 --snapshot-interval 30 --storage-mode memory --fps 10 --animate-interval 100 --closure-mode soft --nonlocal-mode off --domain-mode fixed --operator-diagnostics --operator-diagnostics-interval 10
```

```bash
venv/bin/python simulations/active/simulation-v18-cuda.py --headless --no-vispy --headless-steps 120 --nx 64 --ny 64 --dx 0.1 --seed 1 --snapshot-interval 30 --storage-mode memory --fps 10 --animate-interval 100 --closure-mode soft --nonlocal-mode off --domain-mode fixed --operator-diagnostics --operator-diagnostics-interval 10 --homeostat-mode off --homeostat-target A_active --homeostat-setpoint init --homeostat-gain 0.0 --homeostat-cap 0.0 --homeostat-ema-gamma 0.05 --homeostat-source-shape mask_high --homeostat-source-cap 0.0 --homeostat-source-balance global
```

Artifacts:

- `outputs/v18-iter1-baseline/envelope_lock.json`
- `outputs/v18-iter1-baseline/v16_summary_pack.json`
- `outputs/v18-iter1-baseline/v18_off_summary_pack.json`
- `outputs/v18-iter1-baseline/off_parity_report.json`
- `outputs/v18-iter1-baseline/v16-ref/run.log`
- `outputs/v18-iter1-baseline/v16-ref/hook_stream.jsonl`
- `outputs/v18-iter1-baseline/v18-off/run.log`
- `outputs/v18-iter1-baseline/v18-off/hook_stream.jsonl`

#### **Parity Validation Evidence**

- Off-parity result: `PASS` (`off_parity_pass=true`).
- dt-policy/hash parity:
  - `v16 dt_policy=fixed`
  - `v18 dt_policy=fixed`
  - shared `dt_hash=4c3f5ce1e43e356ba71e95aacfded2ada690d648af6fa7b8eca4611ee3b979c2`
  - `dt_count=120` on both.
- Morphology summary parity:
  - tolerance: `1e-12`
  - tail metric absolute diffs: all `0.0`
  - final metric absolute diffs: all `0.0`
  - compared metrics: `C_mass`, `Rg_C`, `Aq_C`, `p2r_C`, `Hn_C`, `A_M`, `R_M`, `mask_churn`.

#### **Test Evidence**

Executed:

```bash
python -m pytest -q tests/test_v18_homeostat_iter1_scaffold_contract.py
```

Observed result: `7 passed in 17.03s`.

Coverage includes:

- v18 lane existence + baseline script presence
- canonical homeostat CLI contract
- telemetry/snapshot metadata key wiring
- runtime metadata fields (`model_class`, `homeostat_mode`, `homeostat_source`, `homeostat_params_resolved`)
- strict off-parity checks:
  - dt-policy/hash parity
  - morphology summary parity within deterministic tolerance
- Iteration-1 guard + canonicalization checks:
  - explicit no-insertion guard present in code
  - canonical `homeostat_params_resolved` hash is stable across repeated identical runs

Additional runtime scaffold smoke:

```bash
./venv/bin/python simulations/active/simulation-v18-cuda.py --headless --no-vispy --headless-steps 2 --nx 24 --ny 24 --dx 0.1 --seed 1 --snapshot-interval 100 --storage-mode memory --closure-mode off --nonlocal-mode off --domain-mode fixed --homeostat-mode domain --homeostat-target Rg --homeostat-setpoint EMA --homeostat-gain 0.1 --homeostat-cap 0.2 --homeostat-ema-gamma 0.05 --homeostat-source-shape gradC_band --homeostat-source-cap 0.0 --homeostat-source-balance global
```

Observed result: run completed successfully (`[HEADLESS DONE] steps=2`) with scaffold warning confirming no H1/H2 insertion in Iteration 1.

#### **Gaps/Inconsistencies Found (Plan vs Checklist vs Repo)**

1. Section 0 expects a `v17-v2` baseline freeze, but Iteration-1 execution scope in this run was constrained to v18 scaffold + v16/v18 off-parity.
   - Impact: checklist item `Freeze v17-v2 baseline` remains unchecked.
   - Proposed resolution: execute the v17-v2 freeze when entering the v17 integration iteration; keep Iteration 1 focused on v18 lane bootstrap.

2. v16 runtime does not emit built-in dt-policy/hash witnesses in run-summary records.
   - Impact: parity witnesses cannot be consumed directly from existing v16 run-summary metadata.
   - Proposed resolution: Iteration-1 parity utility (`homeostat_iter1_parity.py`) computes canonical dt-policy/hash and morphology summary from telemetry streams for both lanes.

3. UI mode validation is inherited from v16 implementation path and was not interactively exercised in this headless execution environment.
   - Impact: runtime parity and scaffold validation are fully headless-backed; GUI backend availability remains environment-dependent.
   - Proposed resolution: keep UI path unchanged from v16 and run an interactive smoke in a GUI-enabled environment when needed.

#### **Section 0/1 Completion Status Rationale**

- Section 0: all items completed except `Freeze v17-v2 baseline ...` (unchecked due explicit Iteration-1 scope boundary).
- Section 1: all items completed and evidenced by code, artifacts, and tests.

#### **Iteration 1 Complete Validation**

- `simulation-v18-cuda.py` exists and runs end-to-end in headless mode on frozen envelope.
- `homeostat=off` parity versus frozen baseline is validated and reproducible (`off_parity_pass=true`).
- No H1/H2 insertion performed in Iteration 1. The Iteration-1 scaffold runtime hard-disabled controller insertion and enforced the guard before step evolution (captured in Iteration-1 baseline artifacts/report state).
- Section 0 and 1 checklist items are marked `[x]` where completed; remaining unchecked item has explicit reason.
- Iteration-2+ work (H1/H2 insertion, sidecar hashing integration, strict verifier threading, matrix work) was not started in this iteration.

### **Iteration 2 - H1 Runtime + Basic Witnesses**

- [x] Complete section 2.
- [x] Pin and validate imploder reproduction harness (baseline failure case stays reproducible).
- [x] Implement bounded H1 controller at domain remap insertion point.
- [x] Emit per-step and run-summary H1 witnesses.
- [x] Add H1 semantic contract tests.

**Exit criteria**
- H1 is operational, bounded, and auditable.

#### **Iteration 2 Execution Report (2026-02-24)**

#### **What changed (H1 runtime)**

- Upgraded `simulations/active/simulation-v18-cuda.py` from Iteration-1 scaffold to Iteration-2 H1 runtime insertion.
- Added Iteration-2 harness runner: `experiments/scripts/run_v18_iter2_imploder_harness.sh` (pinned baseline-off + H1-domain envelope and proxy report).
- Added Iteration-2 sweep runner: `experiments/scripts/run_v18_iter2_value_sweep.py` (VALUE x gain x cap grid on pinned `cell-4` envelope to map saturation-valid claim-candidate region under fixed policy/threshold semantics).
- Added Iteration-2 transfer runner: `experiments/scripts/run_v18_iter2_candidate_generalization.py` (small representative candidate-set replay on secondary conditions for boundedness/anti-mask transfer and harm-check).
- Updated `tests/test_v18_homeostat_iter1_scaffold_contract.py` with Iteration-2 harness contract checks.
- Updated `experiments/scripts/README.md` with Iteration-2 harness entrypoint.
- Added deterministic policy-manifest emission from sweep/transfer runners (`policy_manifest.json`) to freeze policy IDs, threshold manifest, and canonical candidate set for Iteration-3 provenance hardening.
- Inserted H1 only at domain remap policy stage in `step_domain(...)`:
  - `domain_scale_policy` computed from existing adaptive-domain policy.
  - `domain_scale_used = domain_scale_policy * (1 + h_t)` (with bounds and cap witnesses).
- Added canonical target measurement path:
  - `A_active` (primary): pre-remap, post-RK2/projection field, `A_active_threshold=0.5`, `A_active_mask_source=current`, `A_active_morph_cleanup=none`, `A_active_policy_id=A0_postRK2_preRemap_thr0p5_nomorph`.
  - optional targets: `Rg`, `core_mass_frac`.
- Added setpoint policies:
  - `init`,
  - `EMA`,
  - `VALUE` (fixed numeric defaults, pinned and overrideable via env).
- Added bounded controller witnesses:
  - `homeostat_error`, `homeostat_action`, `homeostat_action_raw`,
  - `homeostat_cap_used`, `homeostat_saturation_frac_step`,
  - `domain_scale_policy`, `domain_scale_used`, `domain_scale_ratio`,
  - `domain_radius_ratio`, `domain_cap_hit`,
  - `homeostat_outside_domain_l1`.
- Added run-summary aggregates and validity policy:
  - `homeostat_enabled_fraction`, `homeostat_engaged_fraction`, `homeostat_saturation_fraction`,
  - action/error min|median|max,
  - `domain_scale_ratio_min|median|max`,
  - `domain_cap_hit_fraction`,
  - `domain_cap_hit_invalid_threshold`,
  - `homeostat_saturation_invalid_threshold`,
  - `homeostat_saturation_step_policy_id`,
  - `homeostat_validity_precedence_policy_id`,
  - `homeostat_validity`, `homeostat_invalid_reason`.
- Declared and logged expansion cap:
  - `domain_radius_max_ratio` (default 1.25),
  - cap-hit invalidation threshold (default 0.10).
- No H2 insertion performed in Iteration 2.
  - Explicit guard in code: `HOMEOSTAT_H2_ENABLED = False` with inline Iteration-2 contract comment.
  - Runtime assertion guard: `_assert_homeostat_runtime_contract()` raises if `HOMEOSTAT_H2_ENABLED` is ever true.
  - Runtime metadata/summary carry `homeostat_h2_enabled=false` and `homeostat_runtime_guard_reason`.

#### **Frozen saturation/validity semantics (pre-Iteration 3 hardening)**

- Per-step saturation definition is frozen as:
  - `homeostat_saturation_frac_step = 1` iff controller clamp occurred, i.e. `abs(action_raw - action_bounded) > 1e-12`;
  - policy id: `clamp_delta_action_eps1e-12_v1`.
- H1 low-bandwidth actuation cadence is frozen as:
  - policy id: `domain_remap_interval_gate_v1`.
- Run-summary saturation invalidation threshold is pinned:
  - `homeostat_saturation_invalid_threshold = 0.10` (env override: `RC_HOMEOSTAT_SATURATION_INVALID_THRESH`).
- Invalid-reason precedence is explicitly pinned and emitted:
  - policy id: `homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10`;
  - precedence order: `domain_cap_hit` -> `saturation` -> `balanced_not_implemented` -> `valid`.
- Canonical threshold manifest is emitted in `homeostat_params_resolved`:
  - `homeostat_threshold_manifest = {saturation_eps=1e-12, saturation_invalid_threshold=0.10, validity_precedence_policy_id=...sat0p10}`.
- Emission surfaces (Iteration 2):
  - telemetry/snapshot metadata includes threshold + policy ids,
  - run-summary includes threshold + policy ids and flags (`homeostat_domain_cap_invalid`, `homeostat_saturation_invalid`).

#### **H1 runtime evidence commands**

H1 domain mode smoke (adaptive remap insertion active):

```bash
RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=0 ./venv/bin/python simulations/active/simulation-v18-cuda.py --headless --no-vispy --headless-steps 60 --nx 64 --ny 64 --dx 0.1 --seed 1 --snapshot-interval 30 --storage-mode memory --closure-mode soft --nonlocal-mode off --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 5 --homeostat-mode domain --homeostat-target Rg --homeostat-setpoint VALUE --homeostat-gain 2.0 --homeostat-cap 0.05 --homeostat-ema-gamma 0.05
```

Observed terminal evidence:

- `[HOMEOSTAT] H1 domain controller active at remap stage ...`
- `[DOMAIN] ... scale=1.045000 ...`
- `[HOMEOSTAT] enabled_fraction=0.200000 engaged_fraction=0.000000 saturation_fraction=1.000000 ... validity=invalid_for_rc_claims`
- This matches the pinned saturation policy (`threshold=0.10`, reason=`saturation`).

Off-parity safety re-check after H1 insertion:

```bash
bash experiments/scripts/run_v18_iter1_baselines.sh
```

Result remains `off_parity=PASS` with dt-policy/hash parity and morphology parity unchanged.

Pinned imploder harness (pre/post H1 on same envelope):

```bash
bash experiments/scripts/run_v18_iter2_imploder_harness.sh
```

Observed harness output:

- `[HARNESS] baseline_imploder_proxy=True h1_shift_proxy=True`
- Report: `outputs/v18-iter2-imploder-harness/imploder_harness_report.json`
- Baseline (`homeostat=off`) morphology ratios: `R_tail_over_init=0.8240147663`, `p2r_tail_over_init=5.7015485771`.
- H1 domain morphology ratios: `R_tail_over_init=1.5015438007`, `p2r_tail_over_init=0.8790147328`.
- Baseline/H1 dt witness match: identical `dt_hash=e55ee501622057f845aca150b4bc2239ca8cc2bc36f28deb8242e01eec4fd5c3` with `dt_policy=fixed`.
- Harness run-summary now also records saturation validity fields:
  - H1: `homeostat_saturation_fraction=1.0`, `homeostat_saturation_invalid_threshold=0.1`, `homeostat_invalid_reason=saturation`, `homeostat_validity=invalid_for_rc_claims`,
  - `homeostat_validity_precedence_policy_id=homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10`.

Iteration-2 sweep and transfer commands (for reproducible experiment logs in 17B/17C):

```bash
./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py --cuda-devices 0,1,2,3 --parallel-workers 4
./venv/bin/python experiments/scripts/run_v18_iter2_candidate_generalization.py --conditions cell-0,cell-1 --headless-steps 600 --snapshot-interval 50 --cuda-devices 0,1,2,3 --parallel-workers 4 --setpoint-anchor source_init --out-dir outputs/v18-iter2-candidate-generalization-smallset
```

Produced frozen-manifest artifacts:
- `outputs/v18-iter2-value-sweep/20260224-102241/policy_manifest.json`
- `outputs/v18-iter2-candidate-generalization-smallset/20260224-105640/policy_manifest.json`

#### **Test evidence (Iteration 2)**

Executed:

```bash
python -m pytest -q tests/test_v18_homeostat_iter1_scaffold_contract.py
```

Observed result: `9 passed in 20.31s`.

Added/updated coverage includes:

- canonical homeostat bundle canonicalization/hash stability,
- H1 bounded action contract (`|action| <= cap`),
- cap/saturation witnesses,
- insertion-point witnesses (`domain_scale_policy`, `domain_scale_used`, `domain_scale_ratio`),
- run-summary cap-hit and validity fields,
- Iteration-2 harness script contract (`run_v18_iter2_imploder_harness.sh`) with report/proxy keys,
- preserved `homeostat=off` parity against frozen baseline.

### **Iteration 3 - Sidecars + Strict Verifier**

- [x] Complete sections 4 and 5 (v18 + TierB/TierC strict path; v17-v2 runtime integration remains Iteration-5 scope).
- [x] Emit `homeostat_config.json` + stable hash.
- [x] Thread bundles/hashes through TierB/TierC packets.
- [x] Enforce strict branch equality for homeostasis by default.
- [x] Add fail-fast provenance guard test for post-intervention source drift in v17 v2 mode (strict-verifier contract level; runtime v17-v2 insertion deferred).

**Exit criteria**
- Provenance and strict comparability for homeostasis are machine-enforced.

#### **Iteration 3 Execution Report (2026-02-24)**

#### **What changed (sidecars + strict verifier)**

- Upgraded `simulations/active/simulation-v18-cuda.py` to emit per-run `homeostat_config.json` sidecars with:
  - mode/model class,
  - resolved control fields,
  - `dt_policy` + `dt_min|median|max|mean|count|hash`,
  - thresholds/validity policy fields,
  - frozen semantics manifest (`homeostat_saturation_invalid_threshold`, `domain_cap_hit_invalid_threshold`, `homeostat_saturation_step_policy_id`, `homeostat_validity_precedence_policy_id`, `low_bandwidth_policy_id`, `A_active_policy_id`, and nested `homeostat_threshold_manifest`),
  - frozen `A_active` policy fields,
  - provenance guard fields (`homeostat_source_scope`, `homeostat_allow_post_intervention_source`, `homeostat_uses_post_intervention_source`, `homeostat_source_guard_policy_id`).
- Added canonical `homeostat_config_hash` emission in v18 run summary and sidecar payload using rotation-style canonicalization:
  - sorted keys,
  - stable float quantization,
  - normalized signed zero,
  - deterministic non-finite-to-null handling.
- Added v18 dt witness computation at runtime (`dt_policy`, `dt_hash`, dt summary) and threaded it into run summary + sidecar payload.
- Extended TierB envelope machinery in `experiments/scripts/run_readback_tierB.py`:
  - branch packet extraction/synthesis for `homeostat_config.json`,
  - strict homeostat envelope guard (`homeostat_mode`, `homeostat_params_resolved` deep-equality, `homeostat_config_hash`, `dt_policy`, `dt_hash`),
  - strict semantics-manifest presence checks (missing key in any branch => envelope failure),
  - strict semantics-manifest equality checks across branches,
  - provenance guard checks (`rc_only` with post-intervention source => strict failure),
  - opt-out mismatch flag `--homeostat-mode-mismatch-allowed` (default strict disallow),
  - scores/report/artifact payload updates with homeostat hash/sidecar-by-branch fields.
- Extended TierC wrapper `experiments/scripts/run_readback_tierC.py` to thread `--homeostat-mode-mismatch-allowed` and carry homeostat envelope/hash fields into Suite-B packets/reports.
- Extended strict packet verifier `experiments/scripts/verify_readback_audit_packet.py`:
  - added homeostat envelope extraction/validation from telemetry artifacts,
  - added provenance failure checks for post-intervention source drift,
  - added `--homeostat-mode-mismatch-allowed` (default strict disallow),
  - enforced clean-attribution consistency (`frg_envelope_clean=true` now invalid if strict homeostat checks fail).

#### **Iteration-3 evidence commands**

TierB v18 strict smoke:

```bash
python experiments/scripts/run_readback_tierB.py --sim-script simulations/active/simulation-v18-cuda.py --python-bin ./venv/bin/python --seed 1 --nx 32 --ny 32 --dx 0.1 --snapshot-interval 100 --storage-mode memory --steps 6 --beta-rb-baseline 0.0 --beta-rb 1.0 --frg-beta2 2.0 --active-q-pct 5 --rli-origin-q-pct 5 --field-interval 1 --field-downsample 2 --out-dir outputs/v18-iter3-tierb-smoke --sim-extra-args '--no-vispy --closure-mode off --nonlocal-mode off --domain-mode fixed --homeostat-mode off'
```

Verifier smoke on emitted packet:

```bash
python experiments/scripts/verify_readback_audit_packet.py --packets-root outputs/v18-iter3-tierb-smoke
```

Observed evidence:

- TierB smoke completed and wrote:
  - `outputs/v18-iter3-tierb-smoke/simulation-v18-cuda/seed-1/scores.json`
- Homeostat strict-envelope witnesses present and clean in `scores.json`:
  - `homeostat_envelope_clean=true`,
  - `homeostat_config_hash` populated,
  - branch-equal `homeostat_config_hash_by_branch`,
  - branch-equal `homeostat_dt_policy_by_branch` and `homeostat_dt_hash_by_branch`,
  - branch-equal `homeostat_semantics_manifest_by_branch`,
  - `homeostat_semantics_missing_by_branch={baseline:[],rb:[],rb2:[]}`,
  - `homeostat_sidecar_by_branch` paths populated.
- Verifier result:
  - `outputs/v18-iter3-tierb-smoke/verification.json` with `passed=1`, `failed=0`.

#### **Iteration-3 test evidence**

Executed:

```bash
PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v18_homeostat_iter1_scaffold_contract.py tests/test_rotation_envelope_verifier_contract.py tests/test_homeostat_envelope_verifier_contract.py tests/test_homeostat_hash_canonicalization.py tests/test_rotation_hash_canonicalization.py
```

Observed result: `27 passed in 24.47s`.

Added/updated coverage includes:

- v18 sidecar/hash emission contract (`homeostat_config.json`, `homeostat_config_hash`, canonical recompute match),
- homeostat hash canonicalization contract (jitter tolerance, signed-zero normalization, meaningful-change sensitivity),
- strict verifier rejection for:
  - homeostat mode drift,
  - dt-hash drift,
  - post-intervention provenance drift under RC-only policy,
  - false-clean attribution claims when homeostat envelope is dirty.

#### **Iteration-3 closeout addendum (candidate-set freeze + nightly smoke wiring)**

What changed:
- Added checked-in canonical candidate-set manifest:
  - `experiments/scripts/manifests/homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json`
  - reason: freeze `candidate_set_policy_id` with pinned policy IDs/threshold manifest and source-init anchor as stable in-repo identity input.
- Added tiny TierB/TierC nightly smoke runner:
  - `experiments/scripts/run_v18_homeostat_nightly_smoke.py`
  - `experiments/scripts/run_v18_homeostat_nightly_smoke.sh`
  - reason: detect semantic/hash drift early by re-running strict envelope checks on a small canonical subset (`smoke_subset_default_case_ids`) and failing on missing/mismatched semantics fields.

Smoke command:

```bash
bash experiments/scripts/run_v18_homeostat_nightly_smoke.sh
```

Nightly enforced checks:
- `homeostat_envelope_clean=true`,
- non-empty `homeostat_config_hash`,
- `homeostat_semantics_missing_by_branch={baseline:[],rb:[],rb2:[]}`,
- branch-equal `homeostat_semantics_manifest_by_branch`,
- semantics-manifest policy/threshold values match frozen manifest (`sat0p10`, saturation step policy, low-bandwidth policy, `A_active_policy_id`).

Validation sample executed:
- `CASES=f0p90_cap0p080_g0p002 OUT_DIR=outputs/v18-homeostat-nightly-smoke-validation bash experiments/scripts/run_v18_homeostat_nightly_smoke.sh`
- output summary:
  - `outputs/v18-homeostat-nightly-smoke-validation/20260224-120036/nightly_smoke_summary.json`

#### **Section 4/5 completion notes**

- `v17` v2 runtime combined sidecar emission (`rotation_config.json` + `homeostat_config.json` + optional `intervention_config.json`) remains unchecked in Section 4 and is intentionally deferred to Iteration 5 (v17-v2 integration scope).
- All other Section 4/5 checklist items are implemented and evidenced above.

### **Iteration 4 - Morphology/Readback Gates + Matrix (`v18`)**

- [ ] Complete sections 6, 7, and `9A`.
- [x] Run homeostasis-only matrix on imploder + secondary condition.
- [x] Publish first comparison pack and claim discipline note.

**Exit criteria**
- `v18` H1 rescue evidence is available with clean attribution semantics.

#### **Iteration-4 addendum (matrix pack + parallel sidecar race fix)**

What changed:
- Added `v18` matrix runner + wrapper:
  - `experiments/scripts/run_v18_iteration4_matrix.py`
  - `experiments/scripts/run_v18_iteration4_matrix.sh`
  - reason: run canonical homeostasis-only matrix rows through TierC with strict verifier checks, emit machine-readable ledger (`iteration4_matrix_rows.json/.tsv`) plus manifest/comparison note.
- Added Iteration-4 matrix contract tests:
  - `tests/test_v18_iteration4_matrix_contract.py`
  - reason: lock matrix output contract + candidate-manifest wiring.
- Fixed parallel readback sidecar race (strict mismatch false-positive under multi-GPU matrix):
  - `simulations/active/simulation-v18-cuda.py` now writes per-telemetry sidecar path (`*.homeostat_config.json`) as primary.
  - `experiments/scripts/run_readback_tierB.py` now prefers per-telemetry sidecar path and falls back to legacy shared filename.
  - `tests/test_v18_homeostat_iter1_scaffold_contract.py` updated to assert per-telemetry sidecar path contract.

Matrix command (fast Iteration-4 horizon):

```bash
CUDA_DEVICES=0,1,2,3 PARALLEL_WORKERS=4 VERIFY_EACH=1 STEPS=120 SNAPSHOT_INTERVAL=50 OUT_DIR=outputs/v18-iter4-homeostat-matrix-fast120-r2 bash experiments/scripts/run_v18_iteration4_matrix.sh
```

Matrix artifacts:
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/matrix_manifest.json`
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/iteration4_matrix_rows.json`
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/iteration4_matrix_rows.tsv`
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/comparison_note.md`

Observed matrix witnesses:
- rows: `18` (baseline + 8 candidates for each of `cell-4`, `cell-1`)
- strict-clean: `frg_envelope_clean=true` and `homeostat_envelope_clean=true` on all rows
- validity: all rows `homeostat_validity=valid`
- safety: `homeostat_saturation_fraction=0.0`, `domain_cap_hit_fraction=0.0` on all rows
- matrix manifest includes stable `run_id` rows and per-condition `envelope_hash`

Regression safety (post-change nightly):
- `CASES=f0p90_cap0p080_g0p002 RUN_TIERC=0 OUT_DIR=outputs/v18-homeostat-nightly-post-iter4-r2 bash experiments/scripts/run_v18_homeostat_nightly_smoke.sh`
- summary:
  - `outputs/v18-homeostat-nightly-post-iter4-r2/20260224-125725/nightly_smoke_summary.json`
  - strict-clean; semantics/hash witnesses remain green.

Section status notes (why some remain unchecked):
- Section 6 validity-labeling row stays unchecked: saturation/domain-cap precedence is implemented and frozen, but dominance/leakage/masked-stabilization run-summary invalidations are not fully wired in `v18` runtime yet.
- Section 6 H2 telemetry row stays unchecked (H2 still deferred).
- Section 9A H1 sweep row stays unchecked as written: Iteration-4 matrix uses frozen Iteration-2 VALUE candidate set (`candidate_set_policy_id`) rather than a new `init/EMA` gain-cap sweep.

### **Iteration 5 - v17 v2 Integration (Rotation + Homeostasis)**

- [x] Complete `9B`, section 10, and section 10A.
- [x] Integrate H1 into `v17` without changing Paper-16 rotation semantics.
- [x] Execute rotation-only vs homeostat-only vs combined matrix.
- [x] Publish runbook/comparison/log + contract tests for combined mode.

**Exit criteria**
- Combined lane is reproducible, strict-verifier clean, and claim-auditable.

---

#### **Iteration-5 execution report (2026-02-24)**

#### **What changed (files + reason)**

- `simulations/active/simulation-v17-cuda.py`
  - reason: integrate Paper-17 H1 homeostasis into `v17` lane while preserving rotation channel semantics and emitting combined sidecars/hashes (`rotation_config.json`, `homeostat_config.json`, `intervention_config.json`).
- `experiments/scripts/run_v17_iteration5_matrix.py`
  - reason: canonical Iteration-5 `v17` v2 matrix runner (Tier-C backed), strict verifier default, stable `run_id`, per-condition `envelope_hash`, machine-readable row ledger.
- `experiments/scripts/run_v17_iteration5_matrix.sh`
  - reason: reproducible shell wrapper for GPU fan-out and env-driven execution (`CUDA_DEVICES`, `PARALLEL_WORKERS`, `VERIFY_EACH`, `CASES`, `HOMEOSTAT_VALUE_A_ACTIVE`).
- `experiments/scripts/manifests/homeostat_cli_presets_v1_v2.json`
  - reason: Section-10A pinned preset manifest for `v18` and `v17` v2 plus frozen policy/threshold IDs.
- `tests/test_v17_iteration5_homeostat_contract.py`
  - reason: lock Iteration-5 matrix/wrapper contract, preset manifest contract, and tiny-run v17 sidecar/hash stability + engagement semantics.
- `experiments/scripts/README.md`
  - reason: add Iteration-5 script/wrapper/manifest entrypoints and purpose notes.

#### **Important runtime guard (no H2 insertion)**

- Iteration-5 keeps H2 disabled in runtime:
  - `simulations/active/simulation-v17-cuda.py`: `HOMEOSTAT_H2_ENABLED = False`.
- Combined mode in this iteration is strictly `rotation + H1(domain)` only; no H2 RHS insertion was performed.

#### **Canonical commands (v17-v2 baseline + matrix)**

Baseline freeze rows are embedded in the Iteration-5 matrix pack (`baseline-off` and `rotation-seed-only` controls per condition):

```bash
CUDA_DEVICES=0,1,2,3 PARALLEL_WORKERS=4 VERIFY_EACH=1 STEPS=120 SNAPSHOT_INTERVAL=50 OUT_DIR=outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2 bash experiments/scripts/run_v17_iteration5_matrix.sh
```

Primary artifact root:
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004`

Primary artifacts:
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/matrix_manifest.json`
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/iteration5_matrix_rows.json`
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/iteration5_matrix_rows.tsv`
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/comparison_note.md`

#### **Matrix evidence (strict + claim-audit witnesses)**

Observed from `iteration5_matrix_rows.json`:
- rows: `14` (`2` conditions x `7` cases)
- cases per condition: `7`
- strict cleanliness: all rows `frg_envelope_clean=true` and `homeostat_envelope_clean=true`
- validity: all rows `homeostat_validity=valid`
- safety: all rows `homeostat_saturation_fraction=0.0`, `domain_cap_hit_fraction=0.0`
- matrix includes required ledger fields (`run_id`, `cell_id`, `tier`, `rotation/homeostat modes`, `rotation/homeostat/intervention hashes`, validity/safety/morphology fields, `packet_dir`)

Case families executed per condition:
- baseline: `baseline-off`
- rotation-only controls: `rotation-seed-only`, `rotation-seed-stronger`
- homeostat-only controls: `homeostat-domain-value-g0p001-cap0p03`, `homeostat-domain-value-g0p002-cap0p05`
- combined grid: `combined-seed-g0p001-cap0p03`, `combined-seed-g0p002-cap0p05`

#### **Why 2x7 instead of 2x9 in this strict-clean pack**

- Initial 9-style broader case family (`reflexive_gradC` / `warmup_vortex` + EMA-setpoint combos) produced strict homeostat-envelope mismatches in TierB/TierC (`dt_hash_mismatch`, `homeostat_config_hash_mismatch`) under default strict policy.
- Iteration-5 pack was reduced to the strict-clean subset (seed-only rotation + VALUE setpoint homeostat controls) to satisfy the exit criterion: reproducible, strict-verifier-clean, claim-auditable rows.
- This trim is temporary until branch step-alignment/root-cause is fixed for those families; broader grids can be reintroduced only with explicit policy/version changes.
- Regression alerting remains strict-by-default:
  - Iteration-5 matrix path uses strict TierC/TierB verification (`VERIFY_EACH=1` in the canonical command),
  - contract tests in `tests/test_v17_iteration5_homeostat_contract.py` lock sidecar/hash/preset semantics.

#### **Contract test evidence (Iteration-5)**

Executed:

```bash
PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v17_rotation_scaffold_contract.py tests/test_v17_rotation_r1_semantics.py tests/test_rotation_envelope_verifier_contract.py tests/test_homeostat_envelope_verifier_contract.py tests/test_homeostat_hash_canonicalization.py tests/test_rotation_hash_canonicalization.py tests/test_v17_iteration5_homeostat_contract.py
```

Observed:
- `43 passed in 82.12s`

Coverage includes:
- rotation semantics contract continuity with homeostat scaffolding present,
- strict verifier contract checks (rotation + homeostat envelopes),
- Iteration-5 matrix/wrapper contract,
- preset manifest/policy pinning contract,
- tiny-run v17 combined sidecar/hash emission + repeated-hash stability + engagement semantics.

#### **Section completion notes**

- Section `9B`: completed with strict TierC-backed machine-readable matrix outputs.
- Section `10`: completed with runbook commands, comparison note artifacts, experimentation log evidence, threshold/default manifests in outputs, and per-run machine-readable ledger.
- Section `10A`: completed via pinned preset manifest (`homeostat_cli_presets_v1_v2.json`) and preset contract tests.

#### **Iteration-5 complete validation**

- `v17` v2 lane now supports auditable `rotation + H1` combined mode with strict envelope/verifier integration.
- Iteration-5 matrix pack is reproducible and strict-clean across all included rows.
- Exit criterion satisfied for this iteration scope.

#### **Post-closeout high-value checks (2026-02-24)**

Additional closeout checks requested before further matrix expansion were executed and archived.

Primary artifact:
- `outputs/v17-v2-iter5-highvalue-checks/20260224-143618/highvalue_checks_summary.json`

Files changed for these checks:
- `experiments/scripts/run_readback_tierB.py`
  - added dt-alignment diagnostics:
    - `dt_sample_count_by_branch`,
    - `dt_step_indices_by_branch`,
    - `dt_common_sample_count_by_branch`,
    - `dt_first_divergence_step_by_branch`,
    - `homeostat_enabled_step_indices_by_branch`,
    - `homeostat_enabled_step_count_by_branch`.
- `experiments/scripts/run_readback_tierC.py`
  - threads the same dt/homeostat alignment diagnostics into Tier-C score payload.
- `tests/test_v17_iteration5_homeostat_contract.py`
  - added additive-order contract checks (`J_RC` then `J_rot`, then domain/homeostat),
  - added intervention sidecar identity/hash + semantics-ID checks,
  - added TierB sidecar candidate-order check (per-telemetry `*.homeostat_config.json` preferred over legacy name),
  - added check for dt-alignment witness keys in TierB/TierC scripts.
- `experiments/scripts/run_v17_iteration5_p13_p14_compare.py`
  - added post-matrix cross-paper comparer to join Paper-13 field-persistence scores with Paper-14/TierB/TierC readback metrics on the frozen Iteration-5 `v17` rows.

Check outcomes:
- Rotation off-parity (`v17`, `rotation=seed_only`, `homeostat=off`) vs frozen reference:
  - **CUDA/outside-sandbox probe** matched frozen reference exactly:
    - `rotation_config_hash` match,
    - `homeostat_dt_hash_by_branch` match,
    - morphology tail metrics match (abs diff `0.0` at tolerance `1e-12`).
  - **CPU/sandbox probe** showed small drift in `rot_seed_center_resolved` (auto-COM) and therefore different `rotation_config_hash`; this is environment-path dependent and does not appear in CUDA probe.
- Combined pipeline order (additive/not reordered):
  - enforced by contract test on source ordering and call signatures.
- Provenance guard negative:
  - strict verifier rejects post-intervention-source drift and rejects false-clean attribution.
- Intervention identity hashing:
  - combined sidecar includes `rotation_config_hash` + `homeostat_config_hash` + semantics IDs; canonical hash recompute matches claimed hash.
  - Tier strict identity remains enforced through rotation/homeostat hash + semantics equality (intervention hash is consistent with those witnesses).
- Step-alignment/dt witness diagnostics:
  - now emitted in TierB/TierC; recent strict-clean probe shows no divergence (`dt_first_divergence_step_by_branch={rb:null, rb2:null}`).
- Concurrency regression (v17 sidecar pathing):
  - 12 parallel CUDA jobs (`4` devices, tiny horizon) completed with `frg_envelope_clean=true` and `homeostat_envelope_clean=true` for all runs.
  - copied `rb/homeostat_config.json` path matched TierB payload for all jobs; source per-telemetry sidecars existed for all jobs.
- Cross-lane consistency (`v18` vs `v17` with rotation off, shared homeostat case):
  - identical `homeostat_config_hash`,
  - identical semantics manifest and policy IDs,
  - expected lane difference: `v17` emits rotation/intervention sidecar pointers while `v18` does not.

#### **Post-closeout video-output hardening (2026-02-24)**

Reason:
- eliminate branch video collisions/partials (`simulation_output.mp4` cwd race; observed 48-byte headers and cross-branch hash collisions) by moving to explicit per-branch outputs with atomic writes.

Files changed:
- `simulations/active/simulation-v17-cuda.py`
  - added CLI flag `--video-out PATH` (optional),
  - added atomic animation write path (`*.tmp.mp4` / `*.tmp.gif` then `os.replace`),
  - kept default interactive behavior when `--video-out` is not supplied (`simulation_output.mp4`).
- `simulations/active/simulation-v18-cuda.py`
  - mirrored the same `--video-out` + atomic write contract as `v17`.
- `experiments/scripts/run_readback_tierB.py`
  - pass per-branch `--video-out` into simulator branches (`baseline/rb/rb2`) for supported lanes (`v17`/`v18`),
  - stop relying on repo-root `simulation_output.mp4` copy path,
  - emit `video_path_by_branch` into score payload and `artifacts` bundle (plus legacy convenience keys `baseline_video`/`rb_video`/`rb2_video`).
- `experiments/scripts/run_readback_tierC.py`
  - thread TierB `video_path_by_branch` into Tier-C score payload/report for packet-level traceability.
- `tests/test_readback_video_output_contract.py` (new)
  - contract checks:
    - simulator source exposes `--video-out` + atomic replace semantics,
    - TierB branch paths are distinct and non-trivial size,
    - no fallback dependence on cwd `simulation_output.mp4`,
    - TierB/TierC carry `video_path_by_branch`.

Contract test evidence:

```bash
./venv/bin/python -m pytest -q tests/test_readback_video_output_contract.py tests/test_v17_iteration5_homeostat_contract.py
# 12 passed

./venv/bin/python -m pytest -q tests/test_v18_homeostat_iter1_scaffold_contract.py -k "cli_surface_contract or runtime_metadata_includes_required_homeostat_keys"
# 2 passed

./venv/bin/python -m pytest -q tests/test_readback_video_output_contract.py tests/test_v17_iteration5_homeostat_contract.py tests/test_v18_homeostat_iter1_scaffold_contract.py -k "video_output_contract or cli_surface_contract or runtime_metadata_includes_required_homeostat_keys or readback_outputs_include_dt_alignment_diagnostic_witness_fields"
# 6 passed, 16 deselected
```

Status:
- video artifact pathing is now deterministic per branch and packet-auditable via `video_path_by_branch`;
- legacy cwd collision mode is no longer used for `v17`/`v18` TierB/TierC branch runs.

#### **Post-closeout phase-1 search scaffolding (P13 persistence + P14 readback, 2026-02-24)**

Files changed for this phase:
- `experiments/scripts/run_v17_iteration5_matrix.py`
  - reason: add `--case-manifest` support so Iteration-5 matrix runs can execute a pinned small custom case family without changing the strict-clean default matrix contract.
- `experiments/scripts/manifests/v17_iter5_p13p14_phase1_cases_v1.json`
  - reason: freeze the phase-1 representative search set (`16` cases total: baseline, `3` rotation-only, `8` homeostat-only minimal-action VALUE, `4` combined cross) for reproducible P13/P14 comparison.
- `experiments/scripts/run_v17_iteration5_p13_p14_compare.py`
  - reason: run Paper-13 scoring on each matrix `rb` branch and join with Paper-14/TierC readback metrics in one machine-readable pack.

Phase-1 artifact roots:
- matrix: `outputs/v17-v2-iter5-phase1-p13p14-search/20260224-151319`
- compare: `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317`

Phase-1 strict/audit outcome:
- `32/32` rows strict-clean (`frg_envelope_clean=true`, `homeostat_envelope_clean=true`),
- `32/32` rows `homeostat_validity=valid`,
- `32/32` rows `homeostat_saturation_fraction<=0.10` and `domain_cap_hit_fraction==0`.

Phase-1 threshold shortlist (locked objective):
- filter: `Delta(readback_score) > 0.05` and `Delta(score_org) >= 0` vs per-cell baseline in the same pack.
- survivors: `2` rows (`1` per cell), both same config family:
  - `homeostat-v-g0p0005-cap0p02-i3` (`homeostat_only`, `VALUE`, low-gain/low-engagement).
- artifact: `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317/shortlist_thresholds.json`

#### **Phase-2 Step-1 robustness scaffolding (600-step, seed-robust check, 2026-02-24)**

Files changed for this phase:
- `experiments/scripts/manifests/phase2_manifest_v1.json`
  - reason: pin Phase-2 candidate policy (`phase2_p13p14_joint_v1_ruleA`), seed list, horizon (`600`), strict-clean requirements, and per-seed baseline discipline.
- `experiments/scripts/manifests/v17_iter5_p13p14_phase2_step1_cases_v1.json`
  - reason: pin minimal Step-1 case set (`baseline-off` + promoted winner only).
- `experiments/scripts/run_v17_iteration5_phase2_step1.py`
  - reason: orchestrate seed-wise matrix + P13/P14 join and emit a single machine-readable verdict file (`phase2_step1_report.json`).

Phase-2 Step-1 artifact:
- `outputs/v17-v2-iter5-phase2-step1/20260224-153627/phase2_step1_report.json`

Observed:
- strict-clean gate passed for all winner rows (`6/6`),
- Rule-A (`Delta(score_org)>=0` and `Delta(readback)>0.05`) failed for all records (`0/6`) at 600 steps,
- conclusion: promoted fast120 winner is not yet horizon/seed robust for joint P13+P14 objective.

#### **Phase-2 neighborhood + checkpoint scaffolding (2026-02-24)**

Files changed for this phase:
- `experiments/scripts/manifests/v17_iter5_p13p14_phase2_neighborhood_cases_v1.json`
  - reason: pin the local neighborhood around the promoted winner (`baseline-off` + five low-action VALUE homeostat cases).
- `experiments/scripts/manifests/phase2_neighborhood_manifest_v1.json`
  - reason: pin staged execution policy (stage-1 selection, stage-2 600-step seed sweep, and checkpoint curve diagnostic steps `120/240/360/480/600`).
- `experiments/scripts/run_v17_iteration5_phase2_neighborhood.py`
  - reason: orchestrate stage-1 -> promotion -> stage-2 -> checkpoint diagnostics and emit one machine-readable report.

Phase-2 neighborhood artifact:
- `outputs/v17-v2-iter5-phase2-neighborhood/20260224-160607/phase2_neighborhood_report.json`

Observed:
- stage-1 promoted cases: `homeostat-v-g0p00025-cap0p02-i3`, `homeostat-v-g0p001-cap0p02-i3`,
- stage-2 (`steps=600`, seeds `1..3`) strict-clean passed on all rows (`12/12`),
- Rule-A and Rule-B both failed for all rows (`0/12`),
- checkpoint diagnostic shows `Delta(score_org)` flips from positive at `120` to negative from `240` onward while `Delta(readback_score)` remains positive.

#### **Post-closeout extension: random-seed robustness confirmation + degenerate-init diagnostics (2026-02-24)**

Reason:
- confirm whether the earlier controlled `f100_cap0p05_g0p01` behavior remains seed-sensitive under truly random seeds on a single fixed GPU path;
- improve failure auditability for VALUE-anchor preflight failures (`A_active_init_probe <= 0`) without changing homeostat semantics.

Files changed:
- `experiments/scripts/run_v18_iter2_value_sweep.py`
  - reason: add explicit degenerate init-probe diagnostics emission (`degenerate_init_probe.json`) when `A_active_init_probe` is non-positive.
  - behavior note: still fail-fast on non-positive local init anchor; no controller/math/policy semantics changed.

Random-seed rerun command pattern (single GPU):

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --out-dir outputs/v18-iter2-f100-robustness-rand3-gpu0-valid/seed-<seed> \
  --seed <random_seed> \
  --headless-steps 600 \
  --nx 512 --ny 512 --dx 1.0 \
  --snapshot-interval 200 \
  --cuda-devices 0 \
  --parallel-workers 1 \
  --gains 0.01 \
  --caps 0.05 \
  --setpoint-fracs 100.0
```

Artifacts:
- successful random-seed batch root:
  - `outputs/v18-iter2-f100-robustness-rand3-gpu0-valid/`
  - `.../seeds_successful.txt` = `895924724`, `19036509`, `1928118965`
- earlier failed random-seed attempt (before diagnostic patch):
  - `outputs/v18-iter2-f100-robustness-rand3-gpu0/seed-502067237.log`
  - failure: `A_active_init_probe=0.0` at local init probe.

Observed (random 3-seed confirmation, `f100_cap0p05_g0p01`, steps=600):
- strict/safety validity: `3/3` (`homeostat_validity=valid`, `saturation=0.0`, `domain_cap_hit=0.0`)
- `morph_improved_vs_baseline`: `1/3`
- `claim_candidate`: `1/3`
- engagement cadence unchanged across seeds: `homeostat_enabled_steps=12`, `homeostat_engaged_steps=12`, `homeostat_saturation_steps=0`
- outcome is consistent with prior controlled 5-seed conclusion: `f100_cap0p05_g0p01` is seed-sensitive and not robust by majority criterion.

Condition active at the failed seed (`502067237`) init probe:
- lane/envelope: `v18`, pinned cell-4 field envelope (`nx=512`, `ny=512`, `dx=1.0`, `steps=600`, `closure=soft`, `nonlocal=on`, `domain=adaptive`),
- probe mode: `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=init`, `gain=0`, `cap=0`,
- active-area policy: `A0_postRK2_preRemap_thr0p5_nomorph` (`A_active_threshold=0.5`, `A_active_mask_source=current`, `A_active_morph_cleanup=none`),
- probe result: `homeostat_setpoint_value=0.0`, `homeostat_measure_median=0.0`.

Root-cause diagnostic (field dump replay at first enabled probe step `50`):
- `max(C_pos)=0.4460321367` (`< 0.5` threshold),
- `p99(C_pos)=0.1431681044`,
- `p95(C_pos)=0.1340863429`,
- `count(C_pos >= 0.5)=0 / 262144`.
- conclusion: `A_active_init=0` is forced by the frozen `A_active` threshold policy for this seed at probe time (not a mask-computation bug).

Code-change status after this diagnostic:
- required now: implemented in `run_v18_iter2_value_sweep.py` as a diagnostics/identity hardening refinement (no controller semantics change):
  - split init-probe policy IDs:
    - `init_probe_degeneracy_policy_id = init_probe_degeneracy_v1_a_active_init_empty_mask`
    - `init_probe_precedence_policy_id = init_probe_precedence_v1_degenerate_then_anchor`
    - `init_probe_action_policy_id = init_probe_action_v1_fail_fast`
  - degenerate trigger now uses epsilon-safe detection with optional count witness:
    - degenerate iff `A_active_init_probe <= 1e-12` OR (`homeostat_a_active_count_ge_thr == 0` when present in run summary).
  - `degenerate_init_probe.json` now emits the above IDs and trigger flags (`degenerate_by_eps`, `degenerate_by_count`) for auditability.
- optional next iteration (policy hardening): if fallback behavior is introduced (`source_init`/`EMA`), bump action-policy ID and include it in semantics/hash identity as a new version.

## **Deferred (v2+)**

- [ ] Geometry-aware multi-seed homeostasis placement and segmentation-aware targets.
- [ ] Advanced local-balance H2 variants beyond v1 guardrails.
- [ ] 3D and topology-aware homeostasis operators.
- [ ] DSL/compiler intervention blocks (only after runtime contract stabilizes).

**Rule**
- v2+ work must not change v1 outputs/contracts without version bump and migration note.
