# **Rotations Implementation Checklist (simulation-v17)**

Companion to `experiments/papers/16-Rotations-GapAndPlan.md`.

v1 policy:

- Rotation is implemented and evaluated as a `simulation-v17` runtime feature.
- No landscape DSL/compiler rotation primitives are required in v1.
- Required `rotation_config.json` sidecar is used for resolved runtime provenance.

---

## **0) Baseline Freeze and Comparison Envelope (v17 Rotation Program)**

- [x] Freeze non-rotation baseline in `simulation-v17` (`rotation.mode=off`) with fixed seed/grid/horizon envelope.
- [x] Lock comparison envelope metadata (solver knobs, closure mode, domain mode, operator settings, artifact paths).
- [x] Lock canonical CLI/runtime rotation surface (flag names + defaults) for v1.
- [x] Define canonical artifact layout for rotation runs (telemetry, scores, figures, report).
- [x] Archive baseline summary pack for later deltas.

**Done when:** `rotation=off` baseline is reproducible and version-tagged for v17.

---

## **1) v17 Runtime Scaffold and Rotation Mode Surface**

- [x] Create `simulations/active/simulation-v17-cuda.py` from v16 baseline as dedicated lane.
- [x] Add rotation mode contract (`off`, `seed_only`, `warmup_vortex`, `reflexive_gradC`, `reflexive_J2`, `reflexive_J2_memory`).
- [x] Add mode-specific arguments:
  - `--rot-omega`,
  - `--rot-sigma`,
  - `--rot-cap-speed`,
  - optional `--rot-core-radius`,
  - `--rot-warmup-steps`,
  - `--rot-warmup-ramp`,
  - `--rot-warmup-decay`,
  - `--rot-memory-gamma`.
- [x] Add seed/warmup vortex CLI surface:
  - `--rot-seed-kind`,
  - `--rot-seed-center`,
  - `--rot-seed-strength`,
  - `--rot-seed-radius`,
  - `--rot-seed-width`,
  - optional `--rot-vortex-json`.
- [x] Ensure `rotation=off` path is behavior-identical to v17 baseline.
- [x] Add run metadata fields (`rotation_mode`, `rotation_source`, `psi_builder_source`, `warmup_steps`, `memory_gamma`).

**Acceptance**
- v17 runs end-to-end in headless/UI modes.
- `rotation=off` parity is verified against frozen v17 baseline.

---

## **2) Flux-Path Integration (`J_total = J_RC + J_rot`)**

- [x] Insert rotation channel at the transport composition point (after `J_RC`, before divergence).
- [x] Implement `u_rot = grad_perp(psi)` with matched finite differences.
- [x] Implement `J_rot = C * u_rot` and `J_total = J_RC + J_rot`.
- [x] Route metric update through `J_total` path used by the core loop.
- [x] Keep RC-only provenance for reflexive builders (`psi` derived from `J_RC`, not `J_total`).
- [x] Enforce domain-mask compatibility: `J_rot` outside active/effective domain is exactly `0`.

**Acceptance**
- Rotation channel is mathematically and code-path explicit.
- No hidden alternate `J` injection path exists.

---

## **3) R1 Semantics Enforcement (Seed vs Warmup)**

- [x] Implement `seed_only` contract: allowed to shape `C_init` (optional identity placement), no runtime `J_rot` after `t=0`.
- [x] Restrict `seed_only` changes to initial artifacts only (`init_field` inputs); solver/runtime transport path after step `0` must remain unchanged.
- [x] Implement `warmup_vortex` contract: runtime `J_rot` active only for `t in [0, T_warmup]`.
- [x] Implement warmup ramp-down option.
- [x] Enforce post-warmup hard shutoff unless an R2 mode is explicitly selected.
- [x] Add audit checks for warmup enable fraction.

**Acceptance**
- Seed-only and warmup-limited semantics are unambiguous in code and artifacts.

---

## **4) R2 Modes (Stateless First, Memory Optional)**

- [x] Implement `reflexive_gradC` (`psi = omega * blur(|grad C|)`).
- [x] Implement `reflexive_J2` (`psi = omega * blur(|J_RC|^2)`).
- [x] Add optional memory variants (`psi_{t+1} = (1-gamma)psi_t + gamma*psi_reflexive(state_t)`).
- [x] Add explicit model-class labels in outputs (`reflexive_constitutive` vs `reflexive_memory`).
- [x] Ensure memory modes are opt-in and bounded by safety guards.
- [x] Add explicit source provenance field (`psi_builder_source`) and fail-fast if reflexive modes are not sourced from RC-only quantities (`J_RC`, not `J_total`).

**Acceptance**
- Stateless reflexive modes run with no additional hidden state.
- Memory mode is explicit, telemetry-complete, and disable-able.

---

## **5) Safety Guards and Defaults (Paper-16 v1 Defaults)**

- [x] Implement cap-speed default from envelope: `cap_speed_default = 0.25 * dx / dt`.
- [x] Implement CFL witness: `rot_cfl_max = max(|u_rot|) * dt / dx`.
- [x] Implement CFL status thresholds:
  - `rot_cfl_warn = 0.25`
  - `rot_cfl_fail = 0.50`
- [x] Implement cap saturation witnesses:
  - `rot_scale_min`
  - `rot_saturation_frac` with `rot_saturation_scale = 0.2`.
- [x] Implement warmup audit tolerance:
  - `eps_warmup = max(0.01, 2/total_steps)`.
  - Treat `eps_warmup` as step-accounting audit tolerance, not a performance-tuned parameter.
- [x] Implement divergence-free witnesses for `u_rot`:
  - `rot_div_rms`
  - `rot_div_q90`.

**Acceptance**
- `rot_cfl_status` is emitted (`ok|warn|fail`) and drives validity labeling.
- Cap-saturation flags are emitted and tested.
- `rot_div_rms`/`rot_div_q90` stay near numerical-noise floor in regression envelopes.

---

## **6) Telemetry, Scoring Inputs, and Provenance Packets**

- [x] Add per-step rotation telemetry (`J_rot_rms`, `J_rc_rms`, `J_rot_over_rc`, `rot_speed_max`, `rot_cfl_max`, `rot_scale_min`).
- [x] Add domain-mask leakage witness (`rot_outside_domain_l1`) and enforce zero leakage in strict verifier mode.
- [x] Define scheduled gate scalar `rot_active_t := rot_gate_on_t` and emit `rot_enabled_fraction = mean_t(rot_active_t)`.
- [x] Define magnitude activity scalar `rot_nontrivial_t := (J_rot_rms > eps_rot)` and emit `rot_nontrivial_fraction = mean_t(rot_nontrivial_t)`.
- [x] Add aggregate telemetry outputs (median/q90 for `J_rot_over_rc`, `rot_enabled_fraction`, `rot_nontrivial_fraction`).
- [x] Add warmup expected fraction field (`warmup_enabled_fraction_expected = warmup_steps/total_steps`).
- [x] Add warmup audit pass/fail field (`warmup_audit_pass`) using `eps_warmup`.
- [x] Add memory diagnostics (`psi_rms`, `psi_max`, correlations) for memory modes.
- [x] Record envelope and resolved-cap provenance in run metadata:
  - `dx`, `dt`,
  - `cap_speed_used`,
  - `cap_speed_mode` (`default` vs `explicit`),
  - `eps_rot`.
- [x] Record scoring thresholds in run metadata/sidecar:
  - `rot_cfl_warn`, `rot_cfl_fail`,
  - `theta_rot_med_thresh`, `theta_rot_q90_thresh`,
  - `eps_warmup`.
- [x] Record FRG comparability witnesses in packet metadata:
  - `frg_envelope_clean` (boolean),
  - optional `rotation_config_hash` (or equivalent canonicalized signature) for branch equality checks.
- [x] Emit `rotation_config.json` sidecar per run with required schema blocks:
  - `rotation_mode`, `rotation_version`,
  - `resolved` (`dx`, `dt` or `dt_policy`, cap and threshold defaults),
  - `provenance` (`psi_builder_source`, `uses_total_flux=false`, `adds_runtime_J_rot`, runtime schedule),
  - `seed_spec`,
  - `audits` (`eps_warmup`, forcing thresholds).
- [x] Record forcing-like dominance thresholds in run metadata:
  - `theta_rot_med = 0.5`
  - `theta_rot_q90 = 1.0`.

**Acceptance**
- All required fields for Paper-16 provenance guards are present in artifacts.

---

## **7) Morphology Metrics and Non-Implosion Gates**

- [x] Ensure existing morphology scalars are available in v17 outputs (`Rg`, `Aq`, `p2r`).
- [x] Add core-vs-cortex metric (`core_mass_frac` or equivalent `ringness` ratio).
- [x] Lock metric definitions and source pointers in metadata/docs:
  - `Rg`: mass-weighted radius proxy,
  - `Aq`: support fraction at fixed support policy (`support_q` value recorded),
  - `p2r`: `max(C)/(rms(C)+eps)`,
  - implementation source file/path and version tag.
- [x] Add tail-window ratios (`R_tail/R_init`, `A_tail/A_init`) to evaluation packet.
- [x] Add pass/fail gates for non-implosion hypothesis per run.
- [x] Emit rationale labels for each failure mode (implosion, forcing-like, CFL-risk, clamp-dependent) with precedence.
- [x] Lock validity precedence rule:
  1) `CFL_fail` -> invalid,
  2) `forcing_like` -> invalid for RC claims,
  3) `clamp_dependent` -> provenance warning,
  4) `implosion` -> phenotype failure.

**Acceptance**
- Runs can be classified as improved/non-improved morphology independently from identity persistence.

---

## **8) Regression and Contract Tests**

- [x] Add v17 runtime contract tests for mode semantics (`seed_only`, `warmup_vortex`, reflexive modes).
- [x] Add warmup shutoff audit tests (`rot_enabled_fraction` vs expected with `eps_warmup`).
- [x] Add safety witness tests (`rot_cfl_status`, cap saturation fields).
- [x] Add divergence witness tests (`rot_div_rms`, `rot_div_q90`) with tolerance bounds.
- [x] Add telemetry schema tests for required rotation keys.
- [x] Add `rotation=off` parity regression tests.
- [x] Add provenance-source tests ensuring `psi_builder_source == J_RC` for reflexive modes (fail-fast on violation).
- [x] Add explicit fail-fast source-drift guard coverage: abort when any reflexive-J2 path attempts to build `psi` from `J_total` instead of RC-only `J_RC` buffers.
- [x] Add packet-verifier tests for cross-branch comparability:
  - baseline/rb/rb2 must match on `rotation_mode` and resolved rotation parameters unless explicit override is set.
  - default verifier policy must be `rotation_mode_mismatch_allowed=false`.
- [x] Add FRG attribution tests enforcing beta-only branch deltas:
  - if any rotation field differs across baseline/rb/rb2, set `frg_envelope_clean=false` and reject FRG attribution by default.
  - include concrete regressions for:
    - baseline `rotation=off` vs rb/rb2 `rotation=reflexive_*`,
    - warmup schedule drift (`warmup_steps` mismatch),
    - resolved-cap drift (`cap_speed_used` mismatch under nominally same flags).

**Acceptance**
- CI catches semantic drift in rotation mode behavior and telemetry contracts.

---

## **9) Experiment Matrix (v1)**

- [x] Baseline: `rotation=off`.
- [x] R1a sweep: seed-only morphology variants.
- [x] R1b sweep: `warmup_steps x omega`.
- [x] R2 sweep: `omega x sigma` for stateless reflexive modes.
- [x] Optional R2B sweep: `omega x sigma x memory_gamma`.
- [x] Run at least one previously imploding cell + one secondary cell for generality.
- [x] For Tier A/B/C paired branches, enforce identical rotation settings across branches by default.
- [x] Enforce reporting rule: FRG/LCE/OCR summaries must hide or mark rows where `frg_envelope_clean=false` as non-attributable to beta.
- [x] Adopt `9.5-A` soft acceptance for v1 (single-basin claim-grade proof + reproducible pipeline) with explicit do-not-claim guardrails.
- [ ] Keep strict multi-basin 9.5 rescue requirement open for v2 (multi-seed / geometry-aware rotations).

**Acceptance**
- `9.5-A` (v1 soft acceptance): at least one locked `cell-1` envelope has a claim-grade rotation improvement with clean attribution and no forcing-like invalidation.
- strict 9.5 (multi-basin prior-imploder rescue) remains deferred to v2.

### **9.5-A Soft Acceptance (v1)**

Intent:
- v1 rotations are single-seed and not geometry-complete for multi-basin organelle layouts.
- v1 is accepted when a single-basin (`cell-1`) claim-grade improvement is reproducibly demonstrated under strict envelope rules.

Criteria (all required):
- [x] A) Claim-grade improvement on `cell-1` under locked envelope:
  - attribution clean: `frg_envelope_clean=true`, strict tier pairing clean, stable `rotation_config_hash`.
  - no forcing-like invalidation: `forcing_like=false`, `validity != invalid_for_rc_claims`, `rot_cfl_status != fail`, `rot_outside_domain_l1 == 0` (strict witness).
  - improvement target selected for v1: persistence-first/readback-compatible evidence on `cell-1` (documented in `16C`/`16D` with row-level artifacts).
- [x] B) Multi-basin limitation explicitly documented:
  - v1 single-seed rotations are not expected to fully resolve multi-basin implosion/readback behavior.
  - v2 is designated for multi-seed / segmentation-aware geometry support.
- [x] C) Pipeline readiness for v2 is preserved:
  - matrix runner, strict verifier, sidecar identity/hash, and reporting rules remain in force and reusable.
- [x] D) Reproducible evidence is linked in docs/artifacts:
  - `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_metrics.tsv`
  - `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/iteration5_run_ledger.tsv`
  - `experiments/papers/16C-Rotations-ComparisonNote-Iteration5.md`
  - `experiments/papers/16D-Rotations-ExperimentationLog-Iteration5.md`
- [x] E) Primary witness is pinned to one configuration to avoid over-claim:
  - primary `9.5-A` witness: `r1a-seed-canonical` on `cell-1` (`nonlocal=off` envelope),
  - supporting witness (secondary): `r2-reflexive_gradC-omega0.5-sigma0.05`.

Do-not-claim guardrails:
- do not claim v1 broadly prevents implosion in multi-basin cases.
- do not claim v1 improves readback in general across envelopes.
- do not claim v1 is geometry-complete; multi-basin rescue is a v2 objective.

---

## **10) Delivery Artifacts**

- [x] `simulation-v17` runbook with canonical commands.
- [x] Comparison note (`off` vs R1/R2 modes) with reproducible tables and figures.
- [x] Threshold/default manifest embedded in outputs.
- [x] `rotation_config.json` sidecars included in artifact packs and referenced in report.
- [x] Machine-readable summary for downstream analysis scripts.
- [x] User guide published for operator-facing execution/interpretation.
- [x] Agentic guide published for single-request execution protocol.
- [x] Agentic parameter exploration protocol published for iterative search campaigns.

**Acceptance**
- Another engineer can reproduce baseline + rotation matrix from docs/scripts only.

---

## **10A) Canonical CLI Presets (v1)**

- [x] Publish and pin a `seed_only` preset:
  - `--rotation-mode seed_only --rot-seed-kind ring --rot-seed-center auto_com --rot-seed-strength 1.0 --rot-seed-radius 0.32 --rot-seed-width 0.03`
- [x] Publish and pin a `warmup_vortex` preset:
  - `--rotation-mode warmup_vortex --rot-warmup-steps 200 --rot-warmup-ramp 20 --rot-warmup-decay 20 --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05`
- [x] Publish and pin a `reflexive_gradC` preset:
  - `--rotation-mode reflexive_gradC --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05`
- [x] Publish and pin a `reflexive_J2_memory` preset:
  - `--rotation-mode reflexive_J2_memory --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05 --rot-memory-gamma 0.05`

**Acceptance**
- Canonical commands are copy-paste runnable and referenced by runbook/tests.

---

## **Suggested Delivery Order**

1. Baseline Freeze and Comparison Envelope
2. v17 Runtime Scaffold and Rotation Mode Surface
3. Flux-Path Integration
4. R1 Semantics Enforcement
5. R2 Modes
6. Safety Guards and Defaults
7. Telemetry and Provenance Packets
8. Morphology Metrics and Gates
9. Regression and Contract Tests
10. Experiment Matrix
11. Delivery Artifacts
12. Canonical CLI Presets

---

## **Paper 16 v1 Clarifications (Pre-Iteration-1)**

- [x] Canonical runtime interface uses `--rot-*` flag names from Paper 16/16A.
- [x] `rot_sigma` is world-units and resolves through `sigma_px = rot_sigma / dx` in v1.
- [x] For adaptive-`dt`, `rot-cap-speed=auto` is evaluated per-step when rotation is enabled:
  - `cap_t := 0.25 * dx / dt_t`.
  - Disabled steps record cap stats as `NaN` (documented policy).
- [x] `rotation_config.json` includes:
  - `dt_policy` (and `dt` summary/hash witness when available),
  - `cap_speed_used_min`, `cap_speed_used_median`, `cap_speed_used_max` over enabled steps (or all steps with disabled as `NaN`).
- [x] Warmup gate indexing is solver update-loop telemetry indexing:
  - `rot_gate_on_t := (step_index < rot_warmup_steps)`,
  - `step_index` is the main simulation update counter used in telemetry.
- [x] `warmup_enabled_fraction_expected = warmup_steps / steps_total` is clipped to `[0, 1]`.
- [x] Reflexive source drift detector is strict and fail-fast:
  - `psi_builder_source == "J_RC"` for `reflexive_J2*`,
  - `psi` builder consumes RC-only buffers computed before `J_rot` injection,
  - abort if any path passes `J_total`.
- [x] `seed_only` may modify initialization artifacts only; runtime `J_rot` remains zero after `t=0`.
- [x] `rot_params_resolved` is the canonical branch-equality bundle and includes:
  - sigma conversion identity (`rot_sigma_world` and/or deterministic `sigma_px` with `dx`),
  - vortex-json identity/hash,
  - seed parameters even when runtime-unused.
- [x] TierB/TierC strict verifier default enforces rotation-envelope equality (`rotation_mode_mismatch_allowed=false`).
- [x] v1 sigma conversion assumes `dx == dy`; any anisotropic-policy change requires versioned contract updates.

Clarifications status note:
- Validated against current simulator/verifier contracts:
  - `simulations/active/simulation-v17-cuda.py`
  - `experiments/scripts/run_readback_tierB.py`
  - `experiments/scripts/run_readback_tierC.py`
  - `experiments/scripts/verify_readback_audit_packet.py`
- `rot_vortex_json` identity is path-based unless `rot_vortex_json_hash` is present; TierB/TierC strictness keys off the hash when available.
- Contract gate passes:
  - `python -m pytest -q tests/test_v17_rotation_scaffold_contract.py tests/test_v17_rotation_r1_semantics.py tests/test_rotation_envelope_verifier_contract.py tests/test_rotation_hash_canonicalization.py`
  - Result: `30 passed`.

---

## **Implementation Iterations (Execution Plan)**

### **Iteration 1 - Scaffold + Off-Parity**

- [x] Complete sections 0 and 1.
- [x] 1.1 Create the dedicated v17 lane and lock the Paper-16 rotation CLI surface.
  - Implementation: `simulations/active/simulation-v17-cuda.py`
  - Contract test: `tests/test_v17_rotation_scaffold_contract.py::test_v17_rotation_cli_surface_contract`
- [x] 1.2 Add baseline-freeze scaffold with envelope lock and canonical `--rot-*` defaults.
  - Runner: `experiments/scripts/run_v17_iter1_baselines.sh`
  - Manifest: `outputs/v17-iter1-baseline/envelope_lock.json` (when run)
- [x] 1.3 Wire rotation metadata into telemetry/snapshot metadata.
  - Keys: `rotation_mode`, `rotation_source`, `psi_builder_source`, `warmup_steps`, `memory_gamma`, `rot_params_resolved`
  - Contract test: `tests/test_v17_rotation_scaffold_contract.py::test_v17_rotation_metadata_fields_are_wired`
- [x] 1.4 Add matrix-profile pass-through for v17 `rotation=off` baseline profile.
  - Implementation: `experiments/scripts/run_readback_matrix.py`
  - Contract test: `tests/test_v17_rotation_scaffold_contract.py::test_readback_matrix_profile_args_include_v17_rotation_off`
- [x] 1.5 Validate strict `rotation=off` numerical parity against frozen v17 baseline envelope.
  - Frozen baseline pack: `outputs/v17-iter1-baseline/`
  - Validation artifacts:
    - `outputs/v17-iter1-baseline/baseline_validation.json`
    - `outputs/v17-iter1-baseline/baseline_summary.md`
    - `outputs/v17-iter1-baseline/parity_check.log`

**Exit criteria**
- v17 exists as a stable lane.
- `rotation=off` parity is validated.

Iteration-1 status note:
- Iteration-1 is fully validated with frozen baseline artifacts and explicit off-parity evidence.
- Frozen pack and envelope lock:
  - `outputs/v17-iter1-baseline/envelope_lock.json`
  - `outputs/v17-iter1-baseline/v17-off/run.log`
- Explicit parity artifact/check:
  - `outputs/v17-iter1-baseline/parity_check.log`
  - `outputs/v17-iter1-baseline/baseline_validation.json`
- Contract gate coverage:
  - `python -m pytest -q tests/test_v17_rotation_scaffold_contract.py`
  - `python -m pytest -q tests/test_v17_rotation_r1_semantics.py -k test_v17_rotation_off_parity_ignores_rotation_tuning_flags`

### **Iteration 2 - Core Rotation Path + R1 Semantics**

- [x] Complete sections 2 and 3.
- [x] 2.1 Integrate single-point flux composition path in core transport:
  - `J_total = J_RC + J_rot`, with `J_rot` built as `psi -> grad_perp(psi) -> C*u_rot`
  - Implementation: `simulations/active/simulation-v17-cuda.py`
- [x] 2.2 Implement R1 gating semantics:
  - `off` and `seed_only`: runtime `J_rot == 0`
  - `warmup_vortex`: gate on for `step_index < warmup_steps`, hard shutoff after
  - `seed_only`: init perturbation allowed; runtime rotation disabled
- [x] 2.3 Add RK2-safe gate accounting and run-level witnesses:
  - `rot_enabled_steps`, `rot_enabled_fraction`, `rot_gate_on_fraction`, `rot_gate_ever_on`, `rot_gate_off_after_warmup_ok`
  - Emit `rk_stage` in `post_J_postclamp` and `run_summary` telemetry packet
- [x] 2.4 Add/extend semantics tests:
  - `tests/test_v17_rotation_r1_semantics.py`
  - Covers seed-only no-runtime-flux, warmup shutoff, off-mode zero enabled steps, run-summary witnesses.
- [x] 2.5 Keep reflexive modes loud-fail in Iteration-2 (deferred to Iteration-3) for provenance-safe behavior.

**Exit criteria**
- `seed_only` and `warmup_vortex` semantics pass contract tests.

Iteration-2 status note:
- Iteration-2 core rotation path and R1 semantics are implemented with test coverage.
- Current contract gate passes:
  - `python -m pytest -q tests/test_v17_rotation_scaffold_contract.py tests/test_v17_rotation_r1_semantics.py`

### **Iteration 3 - R2 Stateless + Safety Defaults**

- [x] Complete sections 4 and 5 (stateless first).
- [x] 3.1 Implement reflexive constitutive builders and mode gates in v17 core path.
  - Modes: `reflexive_gradC`, `reflexive_J2`, `reflexive_J2_memory`
  - Implementation: `simulations/active/simulation-v17-cuda.py`
- [x] 3.2 Add reflexive provenance guards for J2-family modes.
  - `psi_builder_source == "J_RC"` invariant
  - fail-fast guard if any J2 path attempts total-flux sourcing.
- [x] 3.3 Add safety witnesses to `post_J_postclamp` telemetry.
  - `rot_speed_max`, `rot_cfl_max`, `rot_scale_min`, `rot_saturation_frac`, `rot_div_rms`, `rot_div_q90`, `rot_cap_speed_used`
- [x] 3.4 Add RK2-safe run-level safety/audit aggregates in `run_summary`.
  - `rot_cfl_status`, `rot_cfl_warn`, `rot_cfl_fail`
  - `warmup_enabled_fraction_expected`, `eps_warmup`, `warmup_audit_pass`
  - forcing-dominance summaries (`theta_rot_med`, `theta_rot_q90`) and thresholds
  - cap-speed used summaries (`cap_speed_used_min|median|max`)
- [x] 3.5 Add contract tests for reflexive modes and safety witnesses.
  - `tests/test_v17_rotation_r1_semantics.py`
  - verifies reflexive mode execution, RC-only provenance metadata for `reflexive_J2`, and CFL/cap/divergence witness emission.
- [x] 3.6 Add dedicated negative regression test for reflexive J2 provenance drift.
  - Test-only injection flag: `--rot-test-force-j2-source {rc,total}` (enabled only with `PAPER16_TEST_MODE=1`)
  - Guarded failure test:
    - `tests/test_v17_rotation_r1_semantics.py::test_v17_reflexive_j2_forced_total_source_fails_fast`
  - PASS condition: forced total-flux sourcing aborts with explicit provenance-violation message.

**Exit criteria**
- Reflexive stateless modes run with safety witnesses and default guardrails.

Iteration-3 status note:
- Iteration-3 reflexive stateless modes and Section-5 safety defaults are implemented in v17 with telemetry and run-summary audits.
- Current contract gate passes:
  - `python -m pytest -q tests/test_v17_rotation_scaffold_contract.py tests/test_v17_rotation_r1_semantics.py`

### **Iteration 4 - Telemetry + Morphology Gates + Tests**

- [x] Complete sections 6, 7, and 8.
- [x] 4.1 Add strict provenance telemetry witnesses and sidecar coverage.
  - Simulator: `simulations/active/simulation-v17-cuda.py`
  - Added: `rot_outside_domain_l1`, memory correlations, run-summary aggregates, and canonical `rotation_config.json` sidecar writeout.
- [x] 4.2 Add TierB/TierC envelope-clean comparability signals.
  - TierB: `experiments/scripts/run_readback_tierB.py`
  - TierC: `experiments/scripts/run_readback_tierC.py`
  - Added: `frg_envelope_clean`, `rotation_envelope_issues`, `rotation_config_hash`, `rot_params_resolved_by_branch`, sidecar paths in artifacts.
- [x] 4.3 Add morphology gates and validity precedence labels in TierB packets.
  - Added branch morphology summaries (`Rg`, `Aq`, `p2r`, `core_mass_frac`, `ringness`), tail ratios, non-implosion gate, and precedence labels (`CFL_fail -> forcing_like -> clamp_dependent -> implosion`).
- [x] 4.4 Extend strict verifier for rotation-envelope invariants.
  - Verifier: `experiments/scripts/verify_readback_audit_packet.py`
  - Added strict checks (default): branch rotation equality, reflexive J2 provenance (`psi_builder_source=J_RC`), and `rot_outside_domain_l1 == 0` witness enforcement.
- [x] 4.5 Add regression tests for divergence/parity/verifier drift.
  - Runtime tests: `tests/test_v17_rotation_r1_semantics.py`
  - Verifier tests: `tests/test_rotation_envelope_verifier_contract.py`
  - Added concrete mismatch regressions: mode mismatch, warmup drift, and resolved-cap drift.

**Exit criteria**
- Provenance and non-implosion gates are fully machine-auditable.

Iteration-4 status note:
- Iteration-4 telemetry/provenance, morphology gates, and strict verifier invariants are implemented and test-backed.
- Current contract gate passes:
  - `python -m pytest -q tests/test_v17_rotation_r1_semantics.py tests/test_rotation_envelope_verifier_contract.py`

### **Iteration 5 - Matrix + Report Pack**

- [x] Complete sections 9 and 10.
- [x] 5.1 Publish canonical 10A presets and matrix case builder.
  - Module: `experiments/scripts/rotation_v1_presets.py`
  - Presets pinned: `seed_only`, `warmup_vortex`, `reflexive_gradC`, `reflexive_J2_memory`
- [x] 5.2 Add Iteration-5 matrix runner + canonical pack wrapper.
  - Runner: `experiments/scripts/run_rotation_iteration5_matrix.py`
  - Wrapper: `experiments/scripts/run_rotation_iteration5_pack.sh`
  - Defaults align with compiled-field conditions (`cell-4`, `cell-1`) at `512x512`.
- [x] 5.3 Add report-pack summarizer with attribution masking rule.
  - Summarizer: `experiments/scripts/summarize_rotation_iteration5.py`
  - Artifacts: `comparison_metrics.tsv`, `comparison_summary.json/md`, `comparison_panel.png`, `threshold_default_manifest.json`
  - Reporting rule implemented: rows with `frg_envelope_clean=false` emit non-attributable FRG/OCR/LCE fields (`n/a (envelope-dirty)` / `null`).
- [x] 5.4 Add Iteration-5 contract tests (presets/matrix/summary + hash hardening).
  - Tests: `tests/test_rotation_iteration5_contract.py`
  - Hash guard regression: `tests/test_rotation_hash_canonicalization.py::test_rotation_config_hash_uses_config_bundle_not_runtime_sidecar_stats`
- [x] 5.5 Run smoke pack and publish first reproducible artifact set.
  - Smoke run output: `outputs/v17-iter5-rotation-matrix-smoke3/`
  - Summary artifacts: `outputs/v17-iter5-rotation-matrix-smoke3/summary/comparison_summary.md`
- [x] 5.6 Execute full matrix on at least one prior-implosion cell + one secondary cell and record acceptance outcome.
  - CUDA run output: `outputs/v17-iter5-rotation-matrix-claim1-cuda/`
  - Run ledger: `outputs/v17-iter5-rotation-matrix-claim1-cuda/iteration5_run_ledger.tsv`
  - Cells executed (stable ids): `cell-4` (prior-implosion target), `cell-1` (secondary).
  - Stable envelope hashes from ledger:
    - `cell-4`: `12900fbdf89a6d2d640c4defae8c384e3e695886e2d550a54bb82d7a1837130d`
    - `cell-1`: `f488cd4ef7330bc8533892f63641ecb4790bfe9ac61dede24619fbdf79551e26`
  - `9.5-A` evidence pair (same `cell-1` envelope, clean attribution):
    - baseline: `baseline-off` (`decision_strict=Not-effective`, `FRG_ratio_B=0.3045`, `frg_envelope_clean=true`, `forcing_like=false`)
    - primary rotation improvement: `r1a-seed-canonical` (`decision_strict=Effective`, `FRG_ratio_B=0.8872`, `frg_envelope_clean=true`, `forcing_like=false`, `rot_cfl_status_rb=ok`)
    - supporting rotation improvement: `r2-reflexive_gradC-omega0.5-sigma0.05` (`decision_strict=Effective`, `FRG_ratio_B=0.7871`, `frg_envelope_clean=true`, `forcing_like=false`, `rot_cfl_status_rb=ok`)
    - source pack: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_metrics.tsv`

**Exit criteria**
- First reproducible v17 rotation comparison pack is published.

Iteration-5 status note:
- Iteration-5 tooling and report pack are implemented, test-backed, and validated with both smoke and CUDA multi-cell matrix packs.
- Canonical docs are published:
  - `experiments/papers/16B-Rotations-Runbook.md`
  - `experiments/papers/16C-Rotations-ComparisonNote-Iteration5.md`
  - `experiments/papers/16D-Rotations-ExperimentationLog-Iteration5.md`
  - `experiments/papers/16F-Rotations-AgenticParameterExplorationProtocol.md`
  - `experiments/papers/16G-Rotations-UsersGuide.md`
  - `experiments/papers/16H-Rotations-AgenticGuide.md`
- Current contract gate passes:
  - `python -m pytest -q tests/test_rotation_iteration5_contract.py tests/test_v17_rotation_r1_semantics.py tests/test_rotation_hash_canonicalization.py tests/test_rotation_envelope_verifier_contract.py`
- `9.5-A` soft acceptance evidence is packaged in:
  - `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/iteration5_run_ledger.json`
  - `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_summary.json`
- strict multi-basin 9.5 remains open and is tracked in:
  - `outputs/v17-priorimploder-cell4-rotation-r3/summary/cell4_priorimploder_probe.tsv`
  - `experiments/papers/16C-Rotations-ComparisonNote-Iteration5.md`
- claim caveat:
  - accepted `9.5-A` evidence is `cell-1` single-basin under `nonlocal=off`; it does not claim multi-basin rescue.

---

## **Deferred (v2+)**

- [ ] Landscape DSL/compiler rotation block (`rotation:`) and primitive compilation support.
- [ ] Multi-seed / segmentation-aware rotation geometry for multi-basin organelle layouts.
- [ ] `reflexive_Trb` mode with explicit cached-state contract.
- [ ] Rotation + domain-homeostat coupled policies.
- [ ] Multi-field phase/topology motifs (Hopf/Mobius-like extensions).
- [ ] 3D topology-aware rotation operators.

**Rule**
- v2 work must not change v1 outputs/contracts without version bump and migration note.
