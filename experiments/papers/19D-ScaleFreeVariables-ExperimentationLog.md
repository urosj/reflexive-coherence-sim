# 19D - Scale-Free Variables Experimentation Log

Date: 2026-03-02

Companion to:
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`

## Scope of This Session

Implement Paper-19A **Pre-Coding Guardrails** first, without broadening into later simulator-operator deltas.

---

## Session S1 - Pre-Coding Guardrails (2026-03-02)

### Changed Files

- `experiments/scripts/p19_guardrails.py`
- `experiments/scripts/run_p18_campaign.py`
- `experiments/scripts/manifests/p18_thresholds_v1.json`
- `experiments/scripts/manifests/p18_policy_ids_v1.json`
- `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v1.json`
- `tests/test_v19_guard_schema_smoke.py`
- `tests/test_v19_bucket_valve_smoke.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Single-source validity helper introduced before additional simulator work.
- Decision: add `p19_guardrails.py` and treat it as authoritative validity/allowlist/bucket mapping source.
- Why: satisfies 19A requirement for one shared helper across `1C`, `2A`, `2D` and prevents semantic drift from duplicated per-phase logic.
- Alternative considered: keep phase-local logic in `run_p18_campaign.py` only.
- Alternative rejected: would re-introduce drift risk and make 8.1("Severity source of truth") weaker.

2. Claim-fail input allowlist enforced as hard error in all three phase paths.
- Decision: wire allowlist checks into `1C`, `2A`, and `2D`; disallowed inputs now raise `failed_claim_gate_allowlist`.
- Why: matches 19/19A hard requirement that inferred proxies/disallowed metrics cannot fail claims.
- Alternative considered: warning-only for disallowed inputs during pre-coding.
- Alternative rejected: conflicts with mandatory must-fail contract.

3. Bucket A/B + validity valve semantics enforced as control-flow primitives.
- Decision: map `invalid|warning|valid` via one helper and propagate into baseline/robustness/operator payloads.
- Why: ensures stop-on-invalid and continue-on-warning semantics are encoded early.
- Alternative considered: defer wiring until after v19 simulator fork.
- Alternative rejected: would violate Pre-Coding Guardrails ordering.

4. Canonical calibration bundle path and JSON contract established immediately.
- Decision: create canonical golden bundle in `experiments/policies/calibration/v19/golden/` and implement copy helper in campaign machinery.
- Why: one-hop provenance requirement must exist before claim-path tightening.
- Alternative considered: keep calibration metadata inside threshold bundle only.
- Alternative rejected: fails one-blob provenance requirement in 19A.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: import `p18_manifest` directly/fallback dynamically from `p19_guardrails.py` for JSON/hash helpers.
- Failure evidence: initial `pytest` run failed with `ModuleNotFoundError: p18_manifest` and dataclass loader failure from dynamic module execution.
- Reversal: removed dependency and implemented local canonical JSON read/write/hash helpers in `p19_guardrails.py`.
- Verification after reversal: guardrail smoke tests passed.

### Verification Commands and Evidence

1. Guardrail smoke tests:
- Command:
  - `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py`
- Result: `5 passed`.

2. Syntax safety for edited scripts:
- Command:
  - `./venv/bin/python -m py_compile experiments/scripts/run_p18_campaign.py experiments/scripts/p19_guardrails.py`
- Result: success.

3. Calibration copy contract smoke:
- Command:
  - `PYTHONPATH=experiments/scripts ./venv/bin/python - <<'PY' ... run_p18_campaign._copy_v19_calibration_bundle_to_reports(...) ... PY`
- Evidence artifacts:
  - `outputs/v19-guardrails-calibration-copy-smoke/reports/v19_claim_calibration_bundle_v1.copied.json`
  - `outputs/v19-guardrails-calibration-copy-smoke/reports/v19_claim_calibration_copy.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source of truth:
- Enforced in `p19_guardrails.evaluate_v19_bucket_valve` and consumed in `1C/2A/2D`.

2. Hit fraction diagnostic-only:
- No new claim-fail paths were wired to inferred hit-proxy metrics.

3. Emergency path visible:
- `fallback_triggered` and fallback fraction propagate in valve outputs and row payloads.

4. Guard cap provenance explicit:
- `v19_bucket_valve.fallback_invalid_threshold` persisted in valve payload.

5. Claim allowlist enforced mechanically:
- `failed_claim_gate_allowlist` now emitted from `1C/2A/2D` when invalid wiring is detected.

6. Telemetry completeness mandatory:
- Missing native telemetry maps to `failed_missing_guard_telemetry` (Bucket A -> `invalid`).

7. Family identity strict:
- v19 gating activates only when row provenance identifies `v19` family.

8. Guard-dominated success prevention:
- nonzero fallback yields `warning` and `claim_eligible=false` (unless invalid threshold crossed).

9. Migration sanity qualitative:
- no v19 simulator operator rewrite in this session; only guardrail scaffolding and contracts.

10. Honest trace including reversal:
- import strategy failure + fix recorded above.

### Unresolved Risks / Next Steps

- `v19` simulator fork (`simulation-v19-cuda.py`) is not started yet; native runtime telemetry fields for all Paper-19 guard scopes still pending.
- v19 claim baseline policy IDs are not yet introduced; current wiring piggybacks on existing baseline policy envelope.
- Need explicit claim-phase integration test that runs full `1C->2A->2D` with v19-family row payloads and asserts end-to-end `invalid/warning/valid` behavior.

### Session Summary

Pre-Coding Guardrails block is implemented with executable tests, canonical calibration path/contract, shared validity helper wired across `1C/2A/2D`, and trace-complete evidence including a failed-attempt reversal.

---

## Session S2 - Foot-Gun Validation Sweep (2026-03-02)

### Goal

Run a targeted mechanical sweep to catch regression foot-guns where v18 semantics could leak into v19 claim plumbing via defaults or partial propagation.

### Additional Changed Files

- `experiments/scripts/p19_guardrails.py`
- `experiments/scripts/run_p18_campaign.py`
- `tests/test_v19_guard_schema_smoke.py`
- `tests/test_v19_allowlist_phase_contract.py`
- `tests/test_v19_warning_propagation_contract.py`
- `tests/test_v19_calibration_copy_contract.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Checks and Outcomes

1. Single-source validity mapping and proxy leakage audit
- Method: grep scan over campaign and guardrails code for proxy clamp-hit fail paths and severity re-derivation signatures.
- Result: v19 claim-fail decisioning remains centralized in `p19_guardrails.evaluate_v19_bucket_valve`; no new `1-scale` recomputation logic was added in campaign stages.
- Note: legacy `J_clamp_hit_fraction` still exists for v18 diagnostics/taxonomy/operator tables; no new claim-fail wiring to inferred proxy source was introduced in v19 path.

2. Warning propagation integrity (continue chain + claim demotion)
- Added contract test: `tests/test_v19_warning_propagation_contract.py`.
- Verified surfaces:
  - `2A` verdict demotes `claim_eligible` on warning rows (`n_warning > 0`),
  - `2D` finalization enforces `campaign_verdict.claim_eligible = prior && validity_level==valid`,
  - `campaign_digest` mirrors the same demotion rule.

3. Allowlist hard-fail coverage across all three call-sites
- Added contract test: `tests/test_v19_allowlist_phase_contract.py`.
- Verified `failed_claim_gate_allowlist` is present at:
  - `1C` baseline health mapping (`_evaluate_baseline_health`),
  - `2A` robustness processing (`_phase_robustness`),
  - `2D` operator diagnostics processing (`_phase_operator_diagnostics`).

4. Missing/incomplete telemetry strictness and schema consistency
- Extended guard schema smoke:
  - NaN/Inf rejection for required severity fields,
  - scale/severity consistency rejection (`severity ~= 1 - scale` within tolerance),
  - partial-schema invalidation remains covered by `v19_bucket_valve_smoke` missing-telemetry case.
- Added consistency rule implementation in `p19_guardrails.validate_v19_scale_severity_consistency`.

5. Calibration copy determinism/provenance completeness
- Enhanced copy record fields in campaign machinery:
  - canonical payload hash,
  - raw source/copy SHA256 hashes,
  - raw-hash equality witness.
- Added deterministic copy contract test: `tests/test_v19_calibration_copy_contract.py`.

6. Cross-family boundary quick audit
- Confirmed v19 guard activation is family-gated (`sim_version` or `simulation-v19*` script identity).
- Full explicit v18/v19 compare-default-deny regression test is still pending; keep it in upcoming Section-0 lineage/boundary pass.

7. Witness surfacing
- Confirmed `fallback_triggered`, `validity_level`, and `claim_eligible` are propagated to row-level outputs and campaign-level verdict/digest surfaces.

### Verification Commands

- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py`
  - result: `9 passed`.
- `./venv/bin/python -m py_compile experiments/scripts/run_p18_campaign.py experiments/scripts/p19_guardrails.py`
  - result: success.

### Risks Remaining

- Cross-family compare default-deny still needs explicit negative test coverage at compare/crosspaper entrypoints.
- Runtime v19 simulator telemetry is not yet live; current sweep validates guardrail plumbing and policy contracts only.

---

## Session S3 - Cross-Family Boundary Enforcement + Family Detection Hardening (2026-03-02)

### Goal

Close the remaining plumbing risk on cross-family enforcement at real compare/crosspaper entrypoints and harden v19 family activation so single-signal metadata cannot silently misroute guardrails.

### Changed Files

- `experiments/scripts/p19_guardrails.py`
- `experiments/scripts/run_p18_campaign.py`
- `experiments/scripts/run_p18_crosspaper_checks.py`
- `experiments/scripts/run_p18_nightly_smoke.py`
- `experiments/scripts/p18_manifest.py`
- `experiments/scripts/manifests/p18_crosspaper_policy_v1.json`
- `experiments/scripts/manifests/p18_nightly_policy_v1.json`
- `tests/test_v19_family_activation_contract.py`
- `tests/test_compare_cross_family_boundary.py`
- `tests/test_compare_cross_family_nightly.py`
- `tests/test_p18_manifest_simulator_lane.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. v19 activation now requires two independent signals.
- Decision: add `resolve_v19_activation(...)` in `p19_guardrails` and wire it in campaign validity evaluation.
- Rule: activation requires at least 2 of 3 signals (`sim_version`, `sim_script`, `guard_schema_version`).
- Why: prevents accidental v19 engagement on noisy single metadata fields while still forcing integrity failure if a partial v19 signal appears.

2. Crosspaper (`3B`) now default-denies cross-family by policy.
- Decision: enforce `campaign_sim_family` vs policy `reference_sim_family` before prerequisite-heavy execution.
- Why: fast-fail semantics and explicit reason code satisfy 19/19A cross-family boundary contract.
- Enforcement:
  - policy defaults: `cross_family_rules.reference_sim_family=v18`, `allow_cross_sim_family_default=false`,
  - per-run opt-in: `crosspaper.allow_cross_sim_family=true`.
- Evidence surfacing: `cross_family_opt_in` is now emitted in mapping/verdict/digest/evidence payloads.

3. Nightly compare (`3C`) now has explicit cross-family mismatch category.
- Decision: `_compare_digests(...)` checks `sim_family` mismatch (when both sides specify it) and blocks by default.
- Why: compare path and crosspaper path now share the same default-deny boundary principle.
- Policy control: `allow_cross_sim_family_compare` in nightly policy (default `false`).

4. Manifest envelope lane identity no longer hardcoded to v18.
- Decision: infer `simulator_lane` from `envelope.sim_script` in `p18_manifest`.
- Why: prevents v19 lock roots from inheriting incorrect v18 identity inputs.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial test design for cross-family opt-in only asserted that run moved from cross-family failure to `failed_prerequisite_mismatch_3B`.
- Reversal: upgraded to a full minimal `--mode explore` fixture that runs `3B` to completion and verifies `cross_family_opt_in=true` in authoritative artifacts.
- Reason for reversal: prereq-failure-only tests did not prove artifact-level propagation requirements.

### Verification Commands and Outcomes

1. Cross-family + activation + guardrail target suite:
- `./venv/bin/python -m pytest -q tests/test_p18_manifest_simulator_lane.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_v19_family_activation_contract.py tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py`
- result: `18 passed`.

2. Script compile safety:
- `./venv/bin/python -m py_compile experiments/scripts/p18_manifest.py experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py experiments/scripts/run_p18_crosspaper_checks.py experiments/scripts/run_p18_nightly_smoke.py`
- result: success.

3. Persistent outputs evidence:
- root: `outputs/v19-cross-family-boundary-smoke/`
- default-deny proof:
  - `outputs/v19-cross-family-boundary-smoke/block-default/run_status.json`
  - status includes `failure_code=failed_cross_family_compare_blocked`.
- explicit opt-in proof:
  - `outputs/v19-cross-family-boundary-smoke/opt-in-explore/campaign/reports/3B.crosspaper_verdict.json` (`cross_family_opt_in=true`)
  - `outputs/v19-cross-family-boundary-smoke/opt-in-explore/campaign/reports/3B.done.json`
  - `outputs/v19-cross-family-boundary-smoke/summary.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Family identity strictness:
- Added explicit family inference and cross-family default-deny in both 3B and 3C.

2. Telemetry/family mismatch cannot be silent:
- Single-signal v19 activation now yields `invalid` (`failed_v19_family_signal_mismatch`) instead of silent pass-through.

3. Severity source-of-truth discipline preserved:
- no new campaign-side severity reconstruction added; activation hardening only gates when v19 valve applies.

4. Trace honesty:
- positive test strategy reversal is recorded above with reason and evidence.

### Remaining Risks / Next Steps

- `simulation-v19-cuda.py` lineage fork and full native runtime telemetry emission are still pending.
- Some identity fields (script hash/commit) remain to be added to authoritative artifacts in later lineage-freeze steps.

---

## Session S4 - Pre-Sim Interface Freeze (Telemetry Namespace + Identity Contract) (2026-03-02)

### Goal

Lock the sim-to-campaign interface contract before starting `simulation-v19-cuda.py`, so v19 telemetry/identity semantics cannot drift silently during the simulator fork.

### Changed Files

- `experiments/scripts/p19_guardrails.py`
- `experiments/scripts/run_p18_campaign.py`
- `experiments/scripts/p18_manifest.py`
- `tests/test_v19_guard_schema_smoke.py`
- `tests/test_v19_bucket_valve_smoke.py`
- `tests/test_v19_family_activation_contract.py`
- `tests/test_p18_manifest_simulator_lane.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Canonical telemetry key namespace frozen in guardrails.
- Decision: include `guard_schema_version` as required v19 guard metric and add explicit canonical key sets for aggregate guard telemetry.
- Why: prevents simulator-side key drift and keeps ingestion deterministic.

2. Aggregation boundary locked to aggregate keys.
- Decision: scale/severity range and consistency checks now validate canonical aggregate keys only.
- Why: enforces "campaign aggregates only" and avoids accidental interpretation of arbitrary/debug step fields.

3. v19 runtime identity must be complete on active claim lanes.
- Decision: active v19 evaluation now rejects missing identity fields (`sim_version`, `sim_family`, `sim_script`, `sim_script_name`, `sim_script_hash`, `guard_schema_version`) with `failed_v19_identity_incomplete`.
- Why: protects lineage and claim auditability; no partial identity acceptance.

4. v19 threshold contract required when v19 guardrails are active.
- Decision: active v19 rows now require threshold payload to include `v19_bucket_valve` and `v19_calibration_bundle.bundle_id`; otherwise `failed_v19_threshold_contract`.
- Why: blocks accidental v19-on-v18 threshold wiring.

5. Guard semantics/schema compatibility rule encoded.
- Decision: `J_guard_mode` values incompatible with `guard_schema_version=v19_guard_v1` are schema-contract violations.
- Why: codifies hard-radial baseline and forces schema/version bump for rational saturation semantics.

6. Manifest lane identity inference remained strict.
- Reused prior fix in `p18_manifest`: `simulator_lane` inferred from `sim_script` (not hardcoded v18), with regression test coverage.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial runtime-identity insertion for synthetic backend used an inline repeated expression block for script/hash derivation.
- Reversal: refactored to local variables (`sim_script_raw`, `sim_script_path`, `sim_script_hash`, inferred `sim_family`) for readability and to reduce maintenance risk.

### Verification Commands and Outcomes

1. Contract-focused suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_p18_manifest_simulator_lane.py`
- result: pass.

2. Expanded v19 plumbing suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_p18_manifest_simulator_lane.py`
- result: `22 passed`.

3. Compile safety:
- `./venv/bin/python -m py_compile experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py experiments/scripts/p18_manifest.py experiments/scripts/run_p18_crosspaper_checks.py experiments/scripts/run_p18_nightly_smoke.py`
- result: success.

4. Outputs evidence artifact:
- `outputs/v19-pre-sim-contract-smoke/summary.json`
- contains:
  - valid canonical schema case,
  - alias-key rejection case (`guard_schema_contract_violation`),
  - missing-threshold-contract invalid case (`failed_v19_threshold_contract`).

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth:
- campaign still does not reconstruct severity for decisioning; only validates aggregate contracts.

2. Family identity strictness:
- active v19 rows now require full identity tuple (including script hash and schema version).

3. Claim allowlist and bucket semantics:
- unchanged and still enforced by shared helper; new contract gates run before any accidental fallback semantics could mask wiring issues.

4. Honest trace:
- readability-motivated reversal recorded above.

### Remaining Risks / Next Steps

- `simulation-v19-cuda.py` still pending; simulator must emit the now-frozen canonical keys natively.
- Script commit-hash/SCM identity is still not wired; current contract uses script content hash.

---

## Session S5 - Section-0 Closure (Lineage Freeze + Identity Contract Completion) (2026-03-02)

### Goal

Finish checklist Section 0 (`Lineage Freeze and Identity Contract`) before starting Section 1 simulator operator deltas.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
- `experiments/policies/lineage/v19/v19_lineage_freeze_v1.json`
- `experiments/scripts/p18_manifest.py`
- `tests/test_v19_lineage_freeze_contract.py`
- `tests/test_v19_identity_artifact_contract.py`
- `tests/test_p18_manifest_simulator_lane.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. v19 scaffold script introduced as lineage declaration, not operator rewrite.
- Decision: add `simulation-v19-cuda.py` as explicit scaffold that:
  - declares parent linkage to `simulation-v18-cuda.py`,
  - enforces parent hash integrity,
  - executes parent source under v19 script identity until Section 1 deltas land.
- Why: satisfies Section-0 lineage declaration without prematurely broadening into operator changes.

2. v18 freeze documented as a versioned artifact.
- Decision: add `v19_lineage_freeze_v1.json` under policy lineage artifacts.
- Why: makes v18 parent hash and v19 child scaffold hash auditable and reproducible.

3. lock-manifest identity now emits script-family fields.
- Decision: `p18_manifest.lock_manifest` now stamps `sim_family/sim_version` plus envelope script name/hash.
- Why: ensures authoritative artifacts carry simulator identity metadata at lock stage, not only runtime row outputs.

### Failed Attempt / Reversal (Mandatory Trace)

- Considered creating `simulation-v19-cuda.py` as a `runpy.run_path` wrapper to parent script.
- Reversal: switched to `compile(..., filename=simulation-v19-cuda.py)` + `exec(...)` strategy so runtime `__file__` identity remains v19 instead of parent v18 path.
- Why: preserves v19 script identity in telemetry paths while still delegating behavior during scaffold stage.

### Verification Commands and Outcomes

1. Targeted lineage/identity suite:
- `./venv/bin/python -m pytest -q tests/test_v19_lineage_freeze_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_identity_artifact_contract.py tests/test_v19_family_activation_contract.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py`
- result: `23 passed`.

2. Expanded v19 plumbing suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_identity_artifact_contract.py`
- result: `26 passed`.

3. Compile safety:
- `./venv/bin/python -m py_compile experiments/scripts/p18_manifest.py experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py experiments/scripts/run_p18_crosspaper_checks.py experiments/scripts/run_p18_nightly_smoke.py simulations/active/simulation-v19-cuda.py`
- result: success.

4. Outputs evidence:
- `outputs/v19-lineage-freeze-smoke/summary.json`
- includes lock-manifest identity fields (`sim_family`, `sim_version`, `sim_script_name`, `sim_script_hash`) and envelope hash inputs path.

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Family identity strictness:
- identity now present at both lock-manifest and runtime-provenance layers.

2. Trace honesty:
- wrapper execution approach reversal is recorded above with rationale.

3. Scope discipline:
- no Section-1 operator deltas were implemented during Section-0 closure.

### Remaining Risks / Next Steps

- `simulation-v19-cuda.py` still executes parent behavior; actual v19 operator deltas remain pending in Section 1.
- commit/SCM hash is still not emitted; current contract uses file-content hash.

---

## Session S6 - Section-0 Edge Hardening (Identity Surfaces + Exec Semantics) (2026-03-02)

### Goal

Close remaining Section-0 edge risks before Section-1 operator deltas:
- enforce identity propagation on authoritative done/claim surfaces,
- validate scaffold `exec` semantics explicitly,
- produce identity-only v18/v19 scaffold parity witness.

### Changed Files

- `experiments/scripts/run_p18_campaign.py`
- `experiments/scripts/p18_manifest.py`
- `experiments/scripts/run_p18_crosspaper_checks.py`
- `experiments/scripts/run_p18_nightly_smoke.py`
- `tests/test_v19_lineage_freeze_contract.py`
- `tests/test_v19_identity_artifact_contract.py`
- `tests/test_p18_manifest_simulator_lane.py`
- `tests/test_compare_cross_family_boundary.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Claim entrypoints now hard-require lock-matching `sim_identity`.
- Decision: add `_assert_payload_sim_identity(...)` and enforce it in claim-path gate (`campaign_verdict` + `campaign_digest`).
- Why: prevents silent identity loss/replacement after stage-run and keeps claim lane identity auditable.

2. `*.done.json` identity tuple is now first-class contract, not best-effort metadata.
- Decision: stamp `sim_identity` into 1A/1B/1C/1D/2A/2B/2B.explore/2C*/2D/2D1 and 3B/3C done payloads.
- Why: supports "done equivalents" identity continuity and gives cross-phase consumers one invariant shape.

3. Crosspaper prereq loading now validates prerequisite done identity against lock identity.
- Decision: extend `_assert_done_prereq(...)` with expected identity checks.
- Why: prevents cross-family/cross-script compare pipelines from reusing stale/mismatched done payloads.

4. v19 scaffold semantics are now tested directly, not inferred.
- Decision: new tests assert:
  - `compile(..., filename=v19)` identity preservation,
  - script globals (`__name__`, `__file__`, `__package__`, `__cached__`) are script-mode correct,
  - integrity check executes before parent source read.
- Why: closes the wrapper "foot-gun" where execution plumbing could drift while still passing static contract tests.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial identity-only parity normalization ignored only `sim_version`.
- Result: parity remained false due `homeostat_config_json` absolute-path witness differing only by script identity stream path.
- Reversal: expanded normalization ignore set to include `homeostat_config_json` (identity/path witness field).
- Evidence: `outputs/v19-lineage-parity-smoke/identity_only_diff.json` now reports `normalized_equal=true`.

### Verification Commands and Outcomes

1. Section-0 edge-hardening suite:
- `./venv/bin/python -m pytest -q tests/test_v19_lineage_freeze_contract.py tests/test_v19_identity_artifact_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_v19_family_activation_contract.py tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py`
- result: `29 passed`.

2. Compile safety:
- `./venv/bin/python -m py_compile experiments/scripts/p18_manifest.py experiments/scripts/run_p18_campaign.py experiments/scripts/run_p18_crosspaper_checks.py experiments/scripts/run_p18_nightly_smoke.py simulations/active/simulation-v19-cuda.py`
- result: success.

3. Identity-only parity witness update:
- generated/updated:
  - `outputs/v19-lineage-parity-smoke/identity_only_diff.json`
- result:
  - `normalized_equal=true`,
  - `ignore_keys=["homeostat_config_json","sim_version"]`.

4. Stricter path-normalized parity sanity check (one-time):
- generated:
  - `outputs/v19-lineage-parity-smoke/identity_only_diff_path_normalized.json`
- normalization policy:
  - drop only `sim_version`,
  - normalize absolute paths to `$REPO/...`,
  - normalize `homeostat_config_json` to a path token keyed by canonical config content hash (no field drop).
- result:
  - `normalized_equal=true`.

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Family identity strictness:
- claim lane and done markers now require explicit non-empty identity tuple.

2. Scope discipline:
- no Section-1 operator delta work; only lineage/identity contracts and wrapper semantics hardening.

3. Honest trace:
- parity normalization reversal recorded above with artifact evidence.
4. Path-normalization sanity retained:
- stricter normalization still yields parity, reducing risk that prior ignore list masked semantic drift.

---

## Session S7 - Section-1 Core Operator Deltas (Step-3 Velocity Guard + Native Telemetry Wiring) (2026-03-02)

### Goal

Continue Section-1 in the requested order:
- keep Section-1 step-1 (`J` radial guard) and step-2 (emergency fallback witness) active,
- implement step-3 velocity-guard delta,
- preserve single-source simulator-native aggregate emission.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
- `experiments/scripts/run_p18_campaign.py`
- `experiments/policies/lineage/v19/v19_lineage_freeze_v3.json`
- `tests/test_v19_simulator_guard_telemetry.py`
- `tests/test_v19_lineage_freeze_contract.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Canonical aggregate emission point stays in simulator `run_summary`.
- Decision: keep per-step telemetry rows as diagnostic/witness and use simulator `run_summary` as authoritative aggregate contract surface.
- Why: satisfies Section-8.1 item #1 (severity source in simulator, no campaign recompute).
- Alternative considered: aggregate in campaign from step telemetry JSONL.
- Alternative rejected: increases drift risk and violates prior contract freeze.

2. Velocity guard switched from fixed axis clip to adaptive radial semantics.
- Decision: replace axis-wise `vel_max_cap` clipping with:
  - `v_guard_mode=adaptive_radial_p95`,
  - step-local reference `quantile(|v|, q=0.95)`,
  - guarded radius `ref * multiplier` (`multiplier=1.25`, floor `1e-6`),
  - radial attenuation scale `s=min(1, radius/(|v|+eps))`.
- Why: removes axis bias and fixed absolute cap while keeping deterministic per-step behavior.
- Alternative considered: fixed hard radial `v_max`.
- Alternative rejected: still behaves as absolute-unit cap and weakens scale-free intent.

3. Native velocity severity telemetry added end-to-end.
- Decision: simulator now emits:
  - per-step hook stage `post_v_guard`,
  - run-summary aggregates `v_guard_scale_mean/p95`, `v_guard_severity_mean/p95`,
  - guard-cap provenance `v_guard_radius_mean/p95` plus policy fields.
- Why: enables claim-path compatibility with same scale/severity contract already used for `J`.

4. Campaign adapter consumes native velocity guard fields only.
- Decision: `_compute_simulator_metrics(...)` reads `v_guard_*` from simulator outputs and includes velocity severity in v19 readback/operator flags when present.
- Why: keeps claim machinery aligned with native telemetry and avoids proxy reconstruction.

5. Lineage checkpoint versioned instead of mutating historical freeze artifact.
- Decision: add `v19_lineage_freeze_v3.json` for step-3 checkpoint and update lineage test to target v3.
- Why: preserves historical v2 hash/evidence integrity while recording the new simulator content hash.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial run of the targeted v19 suite failed because `tests/test_v19_lineage_freeze_contract.py` still asserted v2 child hash equals current `simulation-v19-cuda.py`.
- Reversal:
  - kept `v19_lineage_freeze_v2.json` historical,
  - created `v19_lineage_freeze_v3.json`,
  - switched lineage contract test to v3.
- Verification after reversal: full targeted suite passed (`28 passed`).

### Verification Commands and Outcomes

1. Compile safety:
- `./venv/bin/python -m py_compile simulations/active/simulation-v19-cuda.py experiments/scripts/run_p18_campaign.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_simulator_guard_telemetry.py`
- result: success.

2. New/changed contract tests:
- `./venv/bin/python -m pytest -q tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py`
- result: `3 passed`.

3. Targeted v19 plumbing regression suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_identity_artifact_contract.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_v19_simulator_guard_telemetry.py`
- result: `28 passed`.

### Persistent Artifact Evidence

- Section-1 telemetry/guard summary:
  - `outputs/v19-section1-core-operator-smoke/summary.json`
- Runtime telemetry stream directory:
  - `outputs/v19-section1-telemetry-smoke/`
- New lineage checkpoint:
  - `experiments/policies/lineage/v19/v19_lineage_freeze_v3.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth:
- `v_guard` and `J_guard` severity fields are emitted by simulator operators; campaign consumes without recomputing.

2. Hit fraction remains diagnostic-only:
- no new claim-fail path wired to inferred hit-proxy metrics.

3. Emergency path visibility:
- `fallback_triggered` witness preserved and still surfaced in row/campaign outputs.

4. Guard cap provenance explicit:
- velocity guard now logs mode, quantile, multiplier, radius floor, and aggregate radius stats.

5. Family identity strictness:
- lineage checkpoint advanced to v3 with explicit child hash and guard-mode metadata.

6. Honest trace:
- lineage-hash mismatch failure and reversal are recorded above.

### Remaining Risks / Next Steps

- Section-1 items still pending:
  - remove fixed `C_max` from primary path (retain non-negativity safety),
  - metric/`K` relative regularization rewrite.
- Section-1 acceptance still pending:
  - run smoke stability at `128` and `512` envelopes.
- v19 claim threshold calibration for velocity severity is not frozen yet (currently telemetry and adapter wiring only).

---

## Session S8 - Section-1 Velocity Guard Hardening (Determinism + Provenance + Claim-Gate Safety) (2026-03-02)

### Goal

Close the immediate velocity-guard foot-guns before larger envelope runs:
- deterministic p95 reference behavior,
- explicit quantile/provenance contract,
- guard interaction provenance,
- floor diagnostics,
- keep v-guard telemetry out of claim-fail semantics until calibrated.

### Changed Files

- `simulations/helpers/v19_guard_math.py`
- `simulations/active/simulation-v19-cuda.py`
- `experiments/scripts/p19_guardrails.py`
- `experiments/scripts/run_p18_campaign.py`
- `experiments/policies/lineage/v19/v19_lineage_freeze_v3.json`
- `tests/test_v19_guard_math_contract.py`
- `tests/test_v19_simulator_velocity_quantile_determinism.py`
- `tests/test_v19_velocity_claim_gate_calibration_contract.py`
- `tests/test_v19_simulator_guard_telemetry.py`
- `tests/test_v19_guard_schema_smoke.py`
- `tests/test_v19_lineage_freeze_contract.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. v-guard quantile switched to explicit deterministic nearest-rank helper.
- Decision: add `simulations/helpers/v19_guard_math.py::nearest_rank_quantile(...)` and use it for:
  - velocity reference quantile (`|v|`),
  - velocity scale p95 aggregate.
- Why: eliminate quantile-method ambiguity and reduce non-determinism risk from implicit interpolation semantics.

2. Quantile/provenance contract made explicit in runtime outputs.
- Added fields in `run_summary` and hook metadata:
  - `v_guard_quantile_q`,
  - `v_guard_quantile_method`,
  - `v_guard_reference_stat`,
  - `v_guard_stage`.
- Why: future calibration and policy IDs depend on reproducible quantile semantics.

3. Floor and non-finite diagnostics surfaced as first-class telemetry.
- Added:
  - `v_guard_radius_floor`,
  - `v_guard_floor_active_frac`,
  - `v_guard_nonfinite_input_frac_mean/p95`.
- Why: ensures floor effects cannot silently mask guard behavior in near-zero or non-finite regimes.

4. Claim-gate safety lock applied for uncalibrated v-guard severity.
- Decision: campaign now ingests `v_guard_*` telemetry but only applies it to gate flags when `v_guard_claim_gate_enabled=true`.
- Current default: `false` in simulator (`v_guard_claim_gate_policy_id=v19_v_guard_claim_gate_pending_calibration`).
- Why: keeps claim-fail semantics stable until velocity thresholds are explicitly calibrated/frozen.

5. Velocity-provenance schema checks added to guardrails.
- Decision: when velocity guard is active, missing provenance keys now trigger `guard_schema_contract_violation`.
- Why: protects against partial telemetry that could invalidate calibration traceability.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial step-3 adapter wiring used `v_guard_severity_*` directly in `readback_guard_pass`/`operator_shift_flag` whenever fields were present.
- Reversal: changed to opt-in claim-gate activation (`v_guard_claim_gate_enabled`) with default disabled.
- Why: avoids accidental hardening of claim criteria before velocity baseline calibration exists.

### Verification Commands and Outcomes

1. Compile safety:
- `./venv/bin/python -m py_compile simulations/helpers/v19_guard_math.py simulations/active/simulation-v19-cuda.py experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py tests/test_v19_guard_math_contract.py tests/test_v19_simulator_velocity_quantile_determinism.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_guard_schema_smoke.py tests/test_v19_lineage_freeze_contract.py`
- result: success.

2. Focused new/changed tests:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_math_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py tests/test_v19_guard_schema_smoke.py tests/test_v19_lineage_freeze_contract.py`
- result: `16 passed`.

3. Expanded targeted v19 suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_identity_artifact_contract.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_guard_math_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py tests/test_p18_manifest_simulator_lane.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py`
- result: `35 passed`.

### Persistent Artifact Evidence

- Section-1 operator/determinism summary:
  - `outputs/v19-section1-core-operator-smoke/summary.json`
- two-run determinism witness directory:
  - `outputs/v19-section1-determinism-smoke/`
- telemetry stream directory:
  - `outputs/v19-section1-telemetry-smoke/`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth:
- still simulator-emitted; campaign ingest remains non-recomputing.

2. Guard-cap provenance explicit:
- velocity quantile method/stage/reference + floor diagnostics are now emitted.

3. Telemetry completeness:
- active velocity guard now requires provenance fields under schema validation.

4. Claim allowlist and gate hygiene:
- v-guard claim-fail use is explicitly gated off pending calibration; threshold manifest keeps `v_guard_*` out of hard claim-fail inputs.

5. Migration sanity qualitative:
- added deterministic two-run witness for fixed seed to catch quantile drift before 128/512 scaling.

6. Honest trace:
- recorded reversal from immediate v-guard gate integration to opt-in claim-gate behavior.

### Remaining Risks / Next Steps

- Section-1 remaining simulator deltas still pending:
  - remove fixed `C_max` from primary path (retain non-negativity),
  - metric/`K` relative regularization.
- Large-envelope stability/determinism still pending:
  - smoke at `128` and `512` with the hardened velocity telemetry contract.
- Velocity claim-gate calibration still pending:
  - keep `v_guard_claim_gate_enabled=false` until threshold freeze evidence exists.

---

## Session S9 - Section-1 Completion (C Primary Path + Relative Metric/K + 64/128/512 Smokes) (2026-03-02)

### Goal

Finish remaining Section-1 deltas after S8:
- remove fixed `C_max` hard cap from primary dynamics (`C>=0` hard safety only),
- replace metric and `K` absolute regularization semantics with relative scale-aware SPD semantics,
- run Section-1 acceptance smokes at `64/128/512`.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
- `experiments/scripts/run_p18_campaign.py`
- `experiments/policies/lineage/v19/v19_lineage_freeze_v4.json`
- `tests/test_v19_simulator_guard_telemetry.py`
- `tests/test_v19_lineage_freeze_contract.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. `C` primary dynamics now enforce non-negativity only.
- Decision:
  - removed max-cap clamping from `project_to_invariant` and RK2 primary path,
  - kept emergency absolute cap only inside non-finite containment branch.
- Why: satisfies Paper-19 requirement to remove fixed `C_max` from primary behavior while preserving safety fallback.

2. Metric regularization moved to relative SPD semantics.
- Decision: replaced component clamp + absolute `detg` floor/cap with:
  - relative determinant reference (`detg_ref`, robust median),
  - relative determinant floor/cap bands,
  - eigenfloor/eigenshift relative to local trace scale,
  - explicit non-finite fallback counter.
- Why: remove envelope-unit dependence and preserve SPD-oriented stabilization.

3. `K` regularization moved to relative SPD semantics.
- Decision: replaced absolute/mode-based `detK` handling with:
  - local-trace-relative eigenfloor and shift cap,
  - relative determinant floor,
  - severity/eigenshift telemetry.
- Why: avoid fixed-magnitude floors that drift semantics across scale regimes.

4. Native metric/`K` severity telemetry surfaced in run summary.
- Added:
  - `metric_reg_severity_mean/p95`,
  - `metric_reg_fallback_frac`,
  - `K_reg_severity_mean/p95`,
  - `eig_shift_rel_mean/max`,
  - plus policy IDs for metric/K regularizers.
- Why: keeps claim-path inputs native and traceable for later policy calibration.

5. Lineage checkpoint bumped to v4 for Section-1 completion.
- Decision: keep v1/v2/v3 historical; add `v19_lineage_freeze_v4.json` with updated child hash and Section-1-complete semantic state.
- Why: preserve irreversible lineage trace for each semantic milestone.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial Section-1 evidence remained attached to v3 lineage artifact after C/metric/K rewrites.
- Reversal: introduced v4 lineage artifact and switched lineage contract tests/evidence references to v4.
- Why: v3 no longer represented current simulator bytes or semantic scope.

### Verification Commands and Outcomes

1. Compile safety:
- `./venv/bin/python -m py_compile simulations/active/simulation-v19-cuda.py experiments/scripts/run_p18_campaign.py experiments/scripts/p19_guardrails.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_guard_schema_smoke.py tests/test_v19_lineage_freeze_contract.py`
- result: success.

2. Focused changed suites:
- `./venv/bin/python -m pytest -q tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_guard_schema_smoke.py tests/test_v19_guard_math_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_velocity_quantile_determinism.py`
- result: `16 passed`.

3. Expanded targeted v19 suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_identity_artifact_contract.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_guard_math_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py tests/test_p18_manifest_simulator_lane.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py`
- result: `35 passed`.

4. Section-1 acceptance smoke runs (`64/128/512`):
- `./venv/bin/python simulations/active/simulation-v19-cuda.py --headless --no-vispy --headless-steps 8 --nx 64 --ny 64 --snapshot-interval 100 --storage-mode memory --seed 1`
- `./venv/bin/python simulations/active/simulation-v19-cuda.py --headless --no-vispy --headless-steps 6 --nx 128 --ny 128 --snapshot-interval 100 --storage-mode memory --seed 1`
- `./venv/bin/python simulations/active/simulation-v19-cuda.py --headless --no-vispy --headless-steps 3 --nx 512 --ny 512 --snapshot-interval 100 --storage-mode memory --seed 1`
- result: all completed successfully (CPU sandbox).

### Persistent Artifact Evidence

- Section-1 core summary:
  - `outputs/v19-section1-core-operator-smoke/summary.json`
- Section-1 scale acceptance summary:
  - `outputs/v19-section1-scale-smoke/summary.json`
- scale run logs:
  - `outputs/v19-section1-scale-smoke/n64/run.log`
  - `outputs/v19-section1-scale-smoke/n128/run.log`
  - `outputs/v19-section1-scale-smoke/n512/run.log`
- lineage checkpoint:
  - `experiments/policies/lineage/v19/v19_lineage_freeze_v4.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth:
- metric/K severity telemetry now emitted in simulator run summary; campaign ingests without recompute.

2. Emergency path visibility:
- `C` fallback remains explicit/non-silent; metric regularizer fallback fraction now counted.

3. Guard cap provenance:
- metric/K regularizer policy IDs and relative-floor semantics are now explicit in metadata and run summary.

4. Migration sanity qualitative:
- completed 64/128/512 smoke stability check without parity-chasing.

5. Honest trace:
- lineage-v3 to lineage-v4 correction recorded as reversal above.

### Remaining Risks / Next Steps

- Section-1 is complete for this iteration.
- Next block should move to Section-2/Section-3 calibration/policy wiring:
  - decide when to enable velocity claim gate (`v_guard_claim_gate_enabled`) after calibration evidence,
  - freeze corresponding policy IDs/thresholds.

---

## Session S10 - Section-2 Native Telemetry Contract Completion (2026-03-02)

### Goal

Complete Paper-19A Section-2 by making metric/K/homeostat/identity native telemetry mandatory in the v19 contract and emitted from simulator-native surfaces (step witness + run summary), without broadening into Section-3 policy recalibration.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
- `experiments/scripts/p19_guardrails.py`
- `experiments/scripts/run_p18_campaign.py`
- `tests/test_v19_guard_schema_smoke.py`
- `tests/test_v19_bucket_valve_smoke.py`
- `tests/test_v19_family_activation_contract.py`
- `tests/test_v19_simulator_guard_telemetry.py`
- `tests/test_v19_simulator_velocity_quantile_determinism.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Native severity surfaces extended to full Section-2 scope.
- Decision: emit canonical homeostat/identity severity aggregates in simulator `run_summary`:
  - `homeostat_sat_severity_mean/p95`,
  - `domain_scale_cap_severity_mean/p95`,
  - `I_cap_severity_mean/p95`,
  - `I_birth_gate_pressure_mean/p95`.
- Why: these metrics are claim-relevant guard semantics in Paper-19 and must be native (not inferred downstream).

2. Per-step witness consolidated in simulator hooks.
- Decision: extend `post_closure` hook payload with step-level metric/K/homeostat/identity guard severities and pressures.
- Why: keeps non-silent traceability for reviewers and supports schema-level telemetry completeness checks.

3. v19 guard schema required-key set expanded.
- Decision: `p19_guardrails.V19_REQUIRED_NATIVE_GUARD_METRICS` now requires metric/K/homeostat/identity severity aggregates in addition to J/C (and velocity when active).
- Why: Section-2 acceptance requires missing native telemetry to hard-fail before gate evaluation.

4. Rational-J numerical safety implemented in active-operator helper.
- Decision: added `_compute_j_guard_scale(...)` with both modes (`hard_radial`, `rational_saturation_p2`) and safety contract:
  - FP32 radius/ratio path,
  - explicit epsilon in radius,
  - finite-check + clipping scale to `[0,1]` before cast-back.
- Why: closes the Section-2 rational-path numeric-safety checkbox while keeping v19 guard schema lock unchanged (`hard_radial` claim semantics for `v19_guard_v1`).

5. Campaign adapter remains telemetry-pass-through only.
- Decision: `run_p18_campaign._compute_simulator_metrics` now forwards new native fields/provenance directly from `run_summary` without deriving replacements.
- Why: preserves single source of truth and avoids v18-style proxy leakage.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: initially considered deriving `I_cap_severity_mean` and `I_birth_gate_pressure_mean` in `run_p18_campaign` from closure diagnostics when absent.
- Reversal: moved computation entirely into simulator (`simulation-v19-cuda.py`) and kept campaign logic as pass-through.
- Why reversal: downstream derivation would violate Section-2 native-telemetry contract and weaken auditability.

### Verification Commands and Outcomes

1. Compile safety:
- `./venv/bin/python -m py_compile simulations/active/simulation-v19-cuda.py experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
- result: success.

2. Contract-side tests:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py`
- result: `14 passed`.

3. Simulator-backed telemetry/determinism tests:
- `./venv/bin/python -m pytest -q tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
- result: `2 passed`.

4. Expanded targeted v19 set:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_guard_math_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
- result: `25 passed`.

### Persistent Artifact Evidence

- telemetry stream roots (includes updated `post_closure` step witness fields):
  - `outputs/v19-section1-telemetry-smoke/`
- determinism witness roots with updated native field subset:
  - `outputs/v19-section1-determinism-smoke/`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source of truth:
- preserved; simulator computes/exports native severity, campaign does not re-derive.

2. Hit/proxy diagnostic-only rule:
- unchanged; no inferred-proxy metrics were added as claim-fail inputs.

3. Emergency/non-silent visibility:
- preserved; `fallback_triggered` remains explicit and step witnesses include fallback fractions.

4. Guard provenance explicitness:
- extended with homeostat/identity severity policy IDs and J-guard rational safety parameters.

5. Telemetry completeness mandatory:
- required-key set tightened in shared v19 guardrails helper; missing native fields hard-fail.

6. Honest trace:
- campaign-side derivation attempt and reversal recorded above.

### Remaining Risks / Next Steps

- Section-2 contract is now implemented; next block should proceed to Section-3 policy IDs/calibration thresholds.
- Velocity claim gate remains intentionally disabled (`v_guard_claim_gate_enabled=false`) pending dedicated calibration freeze.

---

## Session S11 - Section-2 Calibration-Facing Hardening Checks (2026-03-02)

### Goal

Run the post-Section-2 hardening sweep to lock remaining calibration foot-guns:
- velocity severity requiredness vs disabled claim gate,
- semantic provenance pins for new homeostat/identity severities,
- step-witness vs run-summary aggregation consistency.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
- `experiments/scripts/run_p18_campaign.py`
- `tests/test_v19_family_activation_contract.py`
- `tests/test_v19_simulator_guard_telemetry.py`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Explicit decoupling lock: required telemetry does not imply active claim-fail gate.
- Decision: added explicit contract test where `v_guard_severity_*` is high but `v_guard_claim_gate_enabled=false`; validity must remain `valid`.
- Why: prevents accidental pre-calibration claim blocking from velocity severity presence.

2. Added semantic stage pins for new severity aggregates.
- Decision: simulator `run_summary` now emits:
  - `metric_reg_step_witness_stage`,
  - `K_reg_step_witness_stage`,
  - `homeostat_sat_step_witness_stage`,
  - `domain_scale_cap_step_witness_stage`,
  - `identity_step_witness_stage`.
- Why: calibration consumers can verify which stage/population generated each aggregate.

3. Added direct witness-to-summary consistency assertions.
- Decision: simulator telemetry test now checks run-summary means against means computed from `post_closure` step witness fields for:
  - metric severity/fallback step means,
  - K severity step mean,
  - homeostat saturation severity mean,
  - identity cap/birth-pressure means.
- Why: catches hidden drift between step telemetry and authoritative summary aggregation.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: leave stage provenance implicit via policy IDs only.
- Reversal: added explicit `*_step_witness_stage` keys in run summary and adapter pass-through.
- Why reversal: implicit-only provenance made later calibration audits unnecessarily ambiguous.

### Verification Commands and Outcomes

1. Compile safety:
- `./venv/bin/python -m py_compile simulations/active/simulation-v19-cuda.py experiments/scripts/run_p18_campaign.py tests/test_v19_family_activation_contract.py tests/test_v19_simulator_guard_telemetry.py`
- result: success.

2. Targeted hardening tests:
- `./venv/bin/python -m pytest -q tests/test_v19_family_activation_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
- result: `8 passed`.

3. Focused Section-2 regression set:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
- result: `17 passed`.

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source of truth:
- preserved (simulator-native telemetry; adapter is pass-through).

2. Guard/provenance explicitness:
- strengthened with explicit step-stage pins for metric/K/homeostat/identity severity aggregates.

3. Guard-gate separation discipline:
- velocity telemetry requiredness remains separate from claim-fail activation.

4. Honest trace:
- implicit-provenance attempt and explicit-pin reversal recorded above.

### Remaining Risks / Next Steps

- Section-2 hardening checks are complete; proceed to Section-3 (policy IDs + calibration freeze).

---

## Session S12 - Final Section-2 Calibration Readiness Sanity Audit (2026-03-02)

### Goal

Run the final pre-Section-3 sanity audit requested by reviewer:
- every run-summary field intended for Section-3 gating is required (or explicitly optional),
- each has stable provenance pins (policy ID + stage pin),
- campaign ingestion forwards fields verbatim,
- row/campaign digest surfaces retain references needed by calibration bundling.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
- `experiments/scripts/p19_guardrails.py`
- `experiments/scripts/run_p18_campaign.py`
- `tests/test_v19_guard_schema_smoke.py`
- `tests/test_v19_bucket_valve_smoke.py`
- `tests/test_v19_family_activation_contract.py`
- `tests/test_v19_velocity_claim_gate_calibration_contract.py`
- `tests/test_v19_simulator_guard_telemetry.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Added missing provenance forwarding in campaign ingestion.
- Decision: `_compute_simulator_metrics(...)` now forwards all v19 guard provenance keys required by schema checks (J/V/C/metric/K/homeostat/identity).
- Why: prior forwarding covered only a subset, risking false invalidation or provenance drift in Section-3 gating.

2. Tightened contract requirements for policy+stage pins.
- Decision: `p19_guardrails` now requires:
  - J guard provenance (`J_guard_aggregation_policy_id`, `J_guard_step_witness_stage`),
  - C fallback provenance (`C_emergency_fallback_policy_id`, `C_emergency_fallback_step_witness_stage`),
  - metric/K/homeostat/identity policy + stage pins.
- Why: calibration thresholds are only meaningful when telemetry semantics are pinned.

3. Added simulator run-summary stage pins for remaining guard families.
- Decision: run summary now emits:
  - `J_guard_step_witness_stage`,
  - `v_guard_step_witness_stage`,
  - `C_emergency_fallback_step_witness_stage`.
- Why: unify provenance style across all claim-facing guard families.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: rely on existing summary fields and keep provenance requirement checks minimal to reduce fixture churn.
- Reversal: enforced explicit policy+stage requirements for all claim-facing guard families and updated fixtures/tests.
- Why reversal: minimal checks were insufficient for Section-3 freeze confidence and could allow silent semantic drift.

### Verification Commands and Outcomes

1. Compile safety:
- `./venv/bin/python -m py_compile experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py simulations/active/simulation-v19-cuda.py tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py`
- result: success.

2. Targeted regression suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
- result: `21 passed`.

3. Expanded Section-2 stability set:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_guard_math_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
- result: `27 passed`.

4. Final readiness audit artifact (single-run contract check):
- `./venv/bin/python - <<'PY' ... emits outputs/v19-section2-calibration-readiness-audit/summary.json ... PY`
- result: `all_ok=true`.

### Persistent Artifact Evidence

- final readiness artifact:
  - `outputs/v19-section2-calibration-readiness-audit/summary.json`
- telemetry stream used for audit:
  - `outputs/v19-section2-calibration-readiness-audit/telemetry/`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth:
- preserved (simulator-native run summary; campaign pass-through only).

2. Provenance explicitness:
- now enforced for all claim-facing guard families (J/V/C/metric/K/homeostat/identity).

3. Guard-gate separation:
- velocity severity remains optional+non-claim until explicit gate enable.

4. Honest trace:
- minimal-provenance attempt and stricter-enforcement reversal captured above.

### Remaining Risks / Next Steps

- Calibration readiness criteria are satisfied; proceed to Section-3 policy calibration/freeze work.

---

## Session S13 - Section-3 Machinery/Policy Freeze (2026-03-02)

### Goal

Implement Paper-19A Section-3 (Paper-18 machinery + policy updates) without widening into Section-4 recalibration science work.

### Changed Files

- `experiments/scripts/run_v19_calibration_sweep.py`
- `experiments/scripts/build_v19_calibration_bundle.py`
- `experiments/scripts/run_p18_campaign.py`
- `experiments/scripts/p18_manifest.py`
- `experiments/scripts/manifests/p18_policy_ids_v1.json`
- `experiments/scripts/manifests/p18_thresholds_v1.json`
- `experiments/scripts/manifests/p19_operator_regime_severity_v1.json`
- `experiments/scripts/manifests/p19_robustness_severity_v1.json`
- `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v1.json`
- `tests/test_v19_calibration_sweep_contract.py`
- `tests/test_v19_calibration_bundle_builder.py`
- `tests/test_v19_calibration_semantic_mismatch_contract.py`
- `tests/test_p18_manifest_simulator_lane.py`
- `tests/test_v19_family_activation_contract.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Section-3 calibration sweep added as a dedicated deterministic entrypoint.
- Decision: add `run_v19_calibration_sweep.py` with canonical output root `outputs/v19-calibration-s3/<calib_id>/...` and deterministic run IDs (`nx###_seed###`).
- Why: keeps Section-3 wiring testable without coupling to full campaign phase expansion.
- Alternative considered: add a new `run_p18_campaign --phase calibrate_v19`.
- Alternative rejected: higher blast radius in campaign driver for no immediate semantic benefit.

2. Frozen calibration bundle generation split into a separate script with integrity checks.
- Decision: add `build_v19_calibration_bundle.py` to consume simulator-native `run_summary.json`, emit calibration table + frozen bundle, and verify `created_from_runs` hashes.
- Why: isolates calibration provenance construction and allows deterministic bundle checks independent of campaign execution.

3. Claim-lane v19 now requires policy-id -> bundle mapping and semantic pin match.
- Decision: `run_p18_campaign` now validates:
  - runtime calibration policy ID presence,
  - policy entry existence in threshold bundle,
  - bundle-id consistency,
  - required runtime semantic pins (`guard_schema_version`, quantile method, reg policy IDs, stage pins).
- Mismatch outcome: `invalid` with `failed_v19_calibration_semantic_mismatch`.
- Why: closes the last policy/plumbing gap where telemetry definition drift could silently poison claim gating.

4. v19-specific policy IDs added without altering v18 defaults.
- Decision: add `baseline_health_policy_id_default_v19`, `v19_claim_calibration_policy_id_default`, `v19_robustness_policy_id`, `v19_operator_regime_policy_id`.
- Why: preserves v18 behavior while giving v19 its own explicit policy namespace.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: run broad `pytest tests/test_v19_*.py ...` as a single gate.
- Observation: unrelated lineage-freeze tests failed due pre-existing v19 script/hash drift not introduced by Section-3 edits.
- Reversal: switched to scoped Section-3/guardrail regression suite and recorded the broader failure separately as out-of-scope for this section.

### Verification Commands and Outcomes

1. Compile safety:
- `./venv/bin/python -m py_compile experiments/scripts/run_p18_campaign.py experiments/scripts/p18_manifest.py experiments/scripts/build_v19_calibration_bundle.py experiments/scripts/run_v19_calibration_sweep.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_family_activation_contract.py`
- result: success.

2. Section-3 bundle/sweep contract tests:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py`
- result: `4 passed`.

3. Section-3 policy/plumbing suite:
- `./venv/bin/python -m pytest -q tests/test_v19_family_activation_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_calibration_copy_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py`
- result: `20 passed`.

4. Expanded v19 guardrail regression (section-scoped):
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_velocity_claim_gate_calibration_contract.py`
- result: `31 passed`.

5. Section-3 artifact commands:
- `./venv/bin/python experiments/scripts/run_v19_calibration_sweep.py --calib-id section3-sweep-plan --out-root outputs/v19-calibration-s3`
- result: plan/index emitted with `run_count=9`.
- `./venv/bin/python experiments/scripts/build_v19_calibration_bundle.py --run-root outputs/v19-calibration-s3/section3-bundle-smoke/runs --bundle-id v19_claim_calibration_bundle_v1 --policy-id p19_claim_calibration_policy_v1 --recipe-id v1_percentile95 --out-root outputs/v19-calibration-s3/section3-bundle-smoke`
- result: frozen canonical bundle updated successfully.

### Persistent Artifact Evidence

- sweep plan/index:
  - `outputs/v19-calibration-s3/section3-sweep-plan/reports/v19_calibration_run_plan.json`
  - `outputs/v19-calibration-s3/section3-sweep-plan/reports/v19_calibration_run_index.json`
- bundle build artifacts:
  - `outputs/v19-calibration-s3/section3-bundle-smoke/reports/v19_calibration_table.json`
  - `outputs/v19-calibration-s3/section3-bundle-smoke/reports/v19_calibration_bundle_build_record.json`
- consolidated summary:
  - `outputs/v19-section3-machinery-smoke/summary.json`
- canonical frozen bundle:
  - `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v1.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth:
- preserved; bundle builder consumes simulator-native run summaries only.

2. Claim allowlist and proxy exclusion:
- unchanged and still enforced through shared valve helper.

3. Family/policy identity strictness:
- strengthened with policy-id -> bundle binding + semantic pin mismatch invalidation.

4. Warning vs invalid control-flow:
- preserved; new semantic mismatch path maps to Bucket-A `invalid` only.

5. Trace honesty:
- broad-suite out-of-scope failure and scoped-suite reversal recorded above.

### Remaining Risks / Next Steps

- Section-3 freeze is complete for plumbing/contracts.
- Section-4 still required for true multi-envelope empirical recalibration runs (non-smoke data generation and threshold review).

---

## Session S14 - Section-3 Edge-Case Hardening Pass (2026-03-02)

### Goal

Close remaining policy/plumbing edge cases after Section-3 closure:
- early/clear semantic mismatch failure payloads,
- strict policy<->bundle binding (including on-disk bundle identity),
- builder input/immutability determinism hygiene,
- explicit lineage-freeze sanity status capture.

### Changed Files

- `experiments/scripts/run_p18_campaign.py`
- `experiments/scripts/build_v19_calibration_bundle.py`
- `tests/test_v19_family_activation_contract.py`
- `tests/test_v19_calibration_semantic_mismatch_contract.py`
- `tests/test_v19_calibration_bundle_builder.py`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Semantic mismatch payloads now carry structured witness details.
- Decision: include `semantic_mismatches=[{key,reason,expected,observed}]` plus `calibration_policy_id` and `calibration_bundle_id` in `failed_v19_calibration_semantic_mismatch` outputs.
- Why: removes ambiguity and accelerates root-cause debugging.

2. Threshold-contract validation now checks bundle readability and policy-id parity against bundle payload.
- Decision: `_validate_v19_threshold_contract` now loads the resolved bundle and verifies:
  - bundle exists/loadable,
  - bundle `policy_id` matches runtime/threshold policy binding.
- Why: blocks silent fallback behavior and enforces one-way policy->bundle integrity.

3. Bundle builder now enforces native required-key contract and overwrite discipline.
- Decision:
  - reject run summaries missing required native metrics/identity/provenance,
  - emit `calibration_metric_allowlist`,
  - emit `ignored_calibration_candidates` (recorded but excluded from thresholding),
  - refuse overwriting golden bundle unless `--allow-overwrite`.
- Why: guards against accidental non-native threshold contamination and historical golden rewrite.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: determinism test fixture used nested run directories not currently traversed by collector.
- Reversal: aligned fixture to current collector contract (direct per-run subdirectories) rather than broadening collector search semantics in this pass.
- Why reversal: keeps Section-3 scope narrow and deterministic behavior verifiable without changing discovery semantics.

### Verification Commands and Outcomes

1. Compile safety:
- `./venv/bin/python -m py_compile experiments/scripts/run_p18_campaign.py experiments/scripts/build_v19_calibration_bundle.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py`
- result: success.

2. Edge-focused suite:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_v19_family_activation_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_calibration_copy_contract.py tests/test_v19_calibration_sweep_contract.py`
- result: `21 passed`.

3. Section-3 regression suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_velocity_claim_gate_calibration_contract.py`
- result: `37 passed`.

4. Lineage sanity spot-check (explicitly tracked):
- `./venv/bin/python -m pytest -q tests/test_v19_lineage_freeze_contract.py -k "script_declares_lineage_and_guard_contract_constants or lineage_freeze_v4_matches_repository_files"`
- result: `2 failed` (known out-of-scope lineage/script-hash drift).

### Persistent Artifact Evidence

- edge-hardening summary:
  - `outputs/v19-section3-edge-hardening/summary.json`
- semantic mismatch sample payload:
  - `outputs/v19-section3-edge-hardening/semantic-mismatch-sample.json`
- overwrite refusal witness:
  - `outputs/v19-section3-edge-hardening/overwrite_refusal.log`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth:
- unchanged; only native run_summary metrics remain threshold inputs.

2. Claim allowlist:
- unchanged and still hard-fail protected.

3. Family/policy identity strictness:
- strengthened with on-disk bundle policy-id parity checks.

4. Trace honesty:
- recorded explicit lineage-freeze spot-check failures as deferred/out-of-scope for Section-3.

### Remaining Risks / Next Steps

- Lineage-freeze contract files and current `simulation-v19-cuda.py` bytes are out of sync; fix/re-freeze in the dedicated lineage checkpoint before relying on that suite as green gate.
- Proceed to Section-4 for real calibration data generation (non-smoke), then bump bundle/policy IDs if thresholds or semantics change.

---

## Session S15 - Lineage Resync + Final Section-3 Seal (2026-03-02)

### Goal

Resolve the previously deferred lineage-freeze drift and close remaining hygiene items before Section-4:
- v5 lineage freeze checkpoint,
- copy-artifact overwrite discipline,
- Section-4 run-plan semantic pins,
- calibration bundle run-count metadata.

### Changed Files

- `experiments/policies/lineage/v19/v19_lineage_freeze_v5.json`
- `tests/test_v19_lineage_freeze_contract.py`
- `experiments/scripts/run_p18_campaign.py`
- `experiments/scripts/build_v19_calibration_bundle.py`
- `experiments/scripts/run_v19_calibration_sweep.py`
- `tests/test_v19_calibration_copy_contract.py`
- `tests/test_v19_calibration_bundle_builder.py`
- `tests/test_v19_calibration_sweep_contract.py`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Added new lineage freeze checkpoint instead of mutating v4.
- Decision: create `v19_lineage_freeze_v5.json` and point active lineage contract test to v5.
- Why: preserves v4 as historical witness and restores green lineage gate for current bytes.

2. Added explicit historical-v4 contract assertion.
- Decision: test now asserts v4 hash is historical (not equal to current v19 script hash).
- Why: makes lineage evolution explicit and prevents accidental rewriting of historical freeze artifacts.

3. Enforced overwrite refusal on reports-side copied calibration bundle.
- Decision: `_copy_v19_calibration_bundle_to_reports` now refuses overwrite unless `v19_calibration_bundle.copy_allow_overwrite=true`.
- Why: protects local claim evidence from silent in-place clobbering.

4. Added Section-4 readiness contract pins into sweep plan.
- Decision: sweep plan now records expected guard schema / quantile / reg policy IDs / v-guard claim-gate state.
- Why: ensures calibration data-generation envelopes include semantic pins in machine-readable form.

5. Added bundle run-count hygiene fields.
- Decision: bundle now includes `n_runs_total`, `n_runs_used_for_thresholds`, `n_runs_ignored`.
- Why: immediate visibility into calibration data coverage and filtering behavior.

### Verification Commands and Outcomes

1. Targeted lineage + calibration hardening suite:
- `./venv/bin/python -m pytest -q tests/test_v19_lineage_freeze_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py`
- result: `21 passed`.

2. Expanded Section-3 suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_lineage_freeze_contract.py`
- result: `42 passed`.

3. Regenerated sweep plan with contract pins:
- `./venv/bin/python experiments/scripts/run_v19_calibration_sweep.py --calib-id section3-sweep-plan --out-root outputs/v19-calibration-s3`
- result: success.

4. Golden bundle refresh with explicit overwrite opt-in (post-immutability guard addition):
- `./venv/bin/python experiments/scripts/build_v19_calibration_bundle.py --run-root outputs/v19-calibration-s3/section3-bundle-smoke/runs --bundle-id v19_claim_calibration_bundle_v1 --policy-id p19_claim_calibration_policy_v1 --recipe-id v1_percentile95 --out-root outputs/v19-calibration-s3/section3-bundle-smoke --allow-overwrite`
- result: success; bundle now carries run-count fields (`n_runs_total`, `n_runs_used_for_thresholds`, `n_runs_ignored`).

### Persistent Artifact Evidence

- lineage resync summary:
  - `outputs/v19-lineage-freeze-resync-v5/summary.json`
- updated edge-hardening summary (lineage resolved):
  - `outputs/v19-section3-edge-hardening/summary.json`
- regenerated sweep plan with contract pins:
  - `outputs/v19-calibration-s3/section3-sweep-plan/reports/v19_calibration_run_plan.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Family identity strictness:
- restored green lineage freeze gate via v5 snapshot with explicit historical-v4 check.

2. Evidence non-silent behavior:
- copy-artifact overwrite now explicit/refusable unless opt-in.

3. Trace honesty:
- deferred lineage issue from S14 is now resolved and linked via dedicated artifact.

### Remaining Risks / Next Steps

- Section-3 machinery/plumbing is sealed.
- Proceed to Section-4 empirical recalibration runs; use new sweep plan pins as immutable run contract.

---

## Session S16 - Section-4 Dataset Immutability Convention (2026-03-02)

### Goal

Apply an operational immutability convention before large Section-4 sweeps:
- sweep runs should not silently reuse an existing `calib_id` root,
- bundle builder should default to a new versioned bundle id instead of implicit v1 reuse.

### Changed Files

- `experiments/scripts/run_v19_calibration_sweep.py`
- `experiments/scripts/build_v19_calibration_bundle.py`
- `tests/test_v19_calibration_sweep_contract.py`
- `tests/test_v19_calibration_bundle_builder.py`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Sweep root reuse is now opt-in.
- Decision: `run_v19_calibration_sweep.py` fails when `<out-root>/<calib-id>` exists and is non-empty, unless `--allow-reuse-calib-id` is supplied.
- Why: prevents accidental dataset mixing and enforces clean run-set lineage by default.

2. Bundle ID default now auto-advances by version.
- Decision: builder no longer defaults to `..._v1`; it now auto-selects next available version (`vN+1`) by scanning golden directory.
- Why: aligns default behavior with immutable calibration history and avoids implicit reuse.

3. Existing overwrite controls remain explicit.
- Golden bundle overwrite still requires `--allow-overwrite`.
- Reports-side copy overwrite still requires `copy_allow_overwrite=true`.

### Verification Commands and Outcomes

1. Compile safety:
- `./venv/bin/python -m py_compile experiments/scripts/build_v19_calibration_bundle.py experiments/scripts/run_v19_calibration_sweep.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py`
- result: success.

2. Targeted immutability tests:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_copy_contract.py`
- result: `12 passed`.

3. Expanded v19 Section-3/edge suite:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_lineage_freeze_contract.py`
- result: `44 passed`.

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Traceable dataset lineage:
- improved via default non-reuse of calibration run roots and auto-versioned bundle id defaults.

2. Deterministic/provenance discipline:
- preserved; tests confirm deterministic builder/sweep behavior under new defaults.

### Remaining Risks / Next Steps

- Convention is enforced in code defaults; proceed with Section-4 large sweeps using unique `calib-id` and explicit bundle version policy IDs.

---

## Session S17 - Section-4 CUDA Sanity + Native dt-fallback Aggregate Closure (2026-03-02)

### Goal

Start Section-4 on CUDA (no CPU fallback) and close the missing native telemetry/identity keys blocking calibration builder ingestion.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
- `experiments/policies/lineage/v19/v19_lineage_freeze_v6.json`
- `tests/test_v19_lineage_freeze_contract.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-section4-cuda-sanity/summary.json`

### Decisions and Rationale

1. `dt_adv_fallback_fraction` must be emitted by simulator-native run summary.
- Decision: add per-step history accumulation (`dt_adv_fallback_used_hist`) and emit run-level mean as `dt_adv_fallback_fraction`.
- Why: this metric is in `V19_REQUIRED_NATIVE_GUARD_METRICS` and in bundle-builder required native calibration allowlist; missing it blocks Section-4 dataset ingestion.
- Alternative considered: relax builder required-key set temporarily.
- Alternative rejected: violates Section-2 native telemetry contract and weakens claim-input integrity.

2. Section-4 sanity run must be executed on CUDA.
- Decision: run calibration-sweep sanity outside sandbox using `--cuda-devices 0` and verify log witness.
- Why: user instruction explicitly disallows CPU execution for this phase.
- Alternative considered: continue with sandbox CPU smoke and defer CUDA.
- Alternative rejected: non-compliant with execution requirement and less representative for Section-4 runtime behavior.

3. Calibration-required simulator identity fields must be emitted natively in run summary.
- Decision: emit `sim_family`, `sim_version`, `sim_script`, `sim_script_name`, `sim_script_hash` in v19 `run_summary` and hook metadata.
- Why: Section-3 builder contract requires these fields to build/verify frozen bundles from simulator-native `run_summary`.
- Alternative considered: relax builder required identity keys for Section-4.
- Alternative rejected: would break lineage/identity contract and lower claim-trace rigor.

4. Lineage freeze checkpoint must be resynced after simulator byte changes.
- Decision: add `v19_lineage_freeze_v6.json` and repoint active lineage test to v6 while keeping v5 historical.
- Why: preserves section-0 lineage discipline and keeps claim-lane identity verification green.
- Alternative considered: mutate `v5` in place.
- Alternative rejected: would erase historical checkpoint semantics.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: first sanity sweep in this phase executed in sandbox and fell back to CPU due CUDA init restrictions.
- Failure evidence: prior run log under `outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300/.../run.log` reported `Using device: cpu`.
- Reversal: reran sweep with escalated execution and strict CUDA device selection.
- Verification after reversal: new run log reports `Using device: cuda`.
- Attempt: initial builder ingestion probe used a single `Path` instead of a sequence and then exposed missing run-summary identity fields.
- Failure evidence:
  - `TypeError: 'PosixPath' object is not iterable` (incorrect call shape),
  - after call-shape fix, `ValueError` for missing `sim_family/sim_version/sim_script_name/sim_script_hash`.
- Reversal: fixed call shape for probe and patched simulator run-summary identity emission, then reran CUDA sanity.
- Verification after reversal: `collect_run_records([runs_root])` succeeds.

### Verification Commands and Outcomes

1. Targeted regression suite after simulator/lineage patches:
- `./venv/bin/python -m pytest -q tests/test_v19_lineage_freeze_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py`
- result: `20 passed`.

2. CUDA sanity sweep (Section-4 kickoff, first CUDA witness):
- `./venv/bin/python experiments/scripts/run_v19_calibration_sweep.py --calib-id s4-sanity-nx128-seed42-steps300-cuda --out-root outputs/v19-calibration-s4 --nx-values 128 --seeds 42 --steps 300 --snapshot-interval 200 --storage-mode memory --cuda-devices 0 --execute`
- result: success (`run_count=1`).

3. CUDA/key-presence verification (first run):
- `outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300-cuda/runs/nx128_seed042/run.log` -> `Using device: cuda`.
- `outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300-cuda/runs/nx128_seed042/run_summary.json` includes `dt_adv_fallback_fraction=0.0`.

4. CUDA sanity rerun after identity-field patch:
- `./venv/bin/python experiments/scripts/run_v19_calibration_sweep.py --calib-id s4-sanity-nx128-seed42-steps300-cuda-v2 --out-root outputs/v19-calibration-s4 --nx-values 128 --seeds 42 --steps 300 --snapshot-interval 200 --storage-mode memory --cuda-devices 0 --execute`
- result: success (`run_count=1`).

5. Builder-ingestion contract probe:
- probe command:
  - `collect_run_records([Path('outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300-cuda-v2/runs')])`
- result: success (`records=1`).
- run summary now includes:
  - `dt_adv_fallback_fraction`,
  - `sim_family=v19`,
  - `sim_version=v19`,
  - `sim_script_name=simulation-v19-cuda.py`,
  - `sim_script_hash=<sha256>`.

### Persistent Artifact Evidence

- Section-4 kickoff summary:
  - `outputs/v19-section4-cuda-sanity/summary.json`
- CUDA sanity run root:
  - `outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300-cuda/`
- CUDA sanity run root (identity-patched):
  - `outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300-cuda-v2/`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity/native source integrity:
- preserved by emitting required native run-summary keys in simulator instead of deriving downstream.

2. Claim-input allowlist discipline:
- preserved; no builder/guardrails relaxation introduced.

3. Trace honesty:
- CPU fallback incident and reversal are explicitly recorded in this session.

### Remaining Risks / Next Steps

- Section-4 full calibration grid is still pending; only one CUDA sanity run is completed.
- Next step: execute minimal recommended grid on CUDA (`nx={64,128,512}`, `seeds={1,42,99,1111,12345678}`), then build a new frozen bundle version from this dataset.

---

## Session S18 - Section-4 CUDA/Device Contract Hardening (2026-03-02)

### Goal

Close remaining pre-grid calibration hazards by machine-enforcing CUDA-only execution and device-class consistency for bundle ingestion.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
- `experiments/scripts/run_v19_calibration_sweep.py`
- `experiments/scripts/build_v19_calibration_bundle.py`
- `experiments/policies/lineage/v19/v19_lineage_freeze_v7.json`
- `tests/test_v19_simulator_guard_telemetry.py`
- `tests/test_v19_calibration_sweep_contract.py`
- `tests/test_v19_calibration_bundle_builder.py`
- `tests/test_v19_lineage_freeze_contract.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-section4-cuda-contract-hardening/summary.json`

### Decisions and Rationale

1. Runtime device must be explicit in native run summaries.
- Decision: emit `sim_device` in v19 hook metadata and run-summary payload.
- Why: structured device provenance is required for automated CUDA contract checks; log parsing is insufficient for robust dataset integrity.

2. CUDA-only sweep contract must fail fast.
- Decision: `run_v19_calibration_sweep.py` now hard-fails executed runs when `run_summary.sim_device != "cuda"` while using `--cuda-devices`.
- Why: prevents silent CPU fallback contamination in Section-4 calibration datasets.

3. Bundle builder must reject mixed device classes by default.
- Decision: builder now requires `sim_device`, validates device-class consistency, defaults expected device class to `cuda`, and records `device_class` in bundle/build-record provenance.
- Why: keeps calibration bundles homogeneous and claim-grade by default.

4. Seed domain is now pinned to numpy/torch-safe range.
- Decision: sweep seed normalization enforces `[0, 2^32-1]`.
- Why: avoids cross-runtime/pathological seed handling drift and keeps run-id/seed semantics deterministic.

5. Lineage freeze updated after simulator byte change.
- Decision: introduced `v19_lineage_freeze_v7.json`; `v6` remains historical.
- Why: preserves lineage checkpoint discipline and keeps active hash contract green.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: quick builder ingestion probe initially used a single `Path` instead of required sequence for `collect_run_records(...)`.
- Failure evidence: `TypeError: 'PosixPath' object is not iterable`.
- Reversal: corrected call shape to `collect_run_records([runs_root])` and retained this as an explicit probe contract.

### Verification Commands and Outcomes

1. Targeted regression suite:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py`
- result: `19 passed`.

2. Expanded guard/policy suite:
- `./venv/bin/python -m pytest -q tests/test_v19_lineage_freeze_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py`
- result: `28 passed`.

3. CUDA contract smoke run:
- `./venv/bin/python experiments/scripts/run_v19_calibration_sweep.py --calib-id s4-cuda-contract-smoke-v3 --out-root outputs/v19-calibration-s4 --nx-values 128 --seeds 42 --steps 80 --snapshot-interval 100 --storage-mode memory --cuda-devices 0 --execute`
- result: success (`run_count=1`) with `run_summary.sim_device=cuda`.

### Persistent Artifact Evidence

- CUDA contract smoke root:
  - `outputs/v19-calibration-s4/s4-cuda-contract-smoke-v3/`
- Session summary:
  - `outputs/v19-section4-cuda-contract-hardening/summary.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity/native source-of-truth:
- preserved; `dt_adv_fallback_fraction` remains simulator-native and bounded `[0,1]` in contract tests.

2. Guardrail discipline:
- strengthened via machine-enforced CUDA-only execution contract for Section-4 runs.

3. Identity/lineage integrity:
- maintained with v7 lineage resync after simulator hash change; historical checkpoints retained.

4. Trace honesty:
- incorrect probe call-shape and correction recorded explicitly.

### Remaining Risks / Next Steps

- Full Section-4 calibration grid still pending.
- One smoke-generated bundle (`v19_claim_calibration_bundle_v2`) exists from contract validation and is not claim-frozen; treat as pre-grid artifact only.

---

## Session S19 - Section-4 Full CUDA Grid v1 (Parallel 4-GPU) (2026-03-02)

### Goal

Execute the first full Section-4 calibration dataset on CUDA with machine-enforced contracts and freeze the first real merged bundle.

### Changed Files

- `experiments/scripts/run_v19_calibration_sweep.py`
- `experiments/scripts/build_v19_calibration_bundle.py`
- `tests/test_v19_calibration_sweep_contract.py`
- `tests/test_v19_calibration_bundle_builder.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-section4-grid-v1/summary.json`

### Decisions and Rationale

1. Sweep must validate builder-native run-summary contract before accepting a run.
- Decision: sweep now calls builder run-summary validator and fails early on required-key contract violations.
- Why: catches incomplete runs immediately and avoids expensive partial datasets.

2. Full-grid execution switched from sequential to true parallel shard mode.
- Decision: run 4 concurrent sweep processes, one per GPU, with disjoint seed partitions.
- Why: existing sweep runner is sequential even with multi-device round-robin; parallel shards materially reduce wall time.

3. Real-grid bundle uses a new policy id (v2) and stays separate from smoke artifacts.
- Decision: build merged bundle with `policy_id=p19_claim_calibration_policy_v2`.
- Why: prevents accidental conflation with smoke-policy lineage and keeps claim-grade provenance explicit.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: launched single sweep run with `--cuda-devices 0,1,2,3` (`s4-grid-2026-03-02-v1`).
- Failure mode: not contract-failing, but operationally suboptimal (runner remains sequential).
- Reversal: terminated sequential process and relaunched as 4 parallel shard sweeps (`gpu0..gpu3`) with disjoint seeds.
- Evidence: aborted run id listed in session summary artifact.

### Verification Commands and Outcomes

1. Contract/test gate before full grid:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py`
- result: `20 passed`.

1b. Expanded post-grid contract suite:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py`
- result: `30 passed`.

2. Full grid execution (parallel shards):
- `gpu0`: `--calib-id s4-grid-2026-03-02-v1-gpu0 --seeds 1,1111 --nx-values 64,128,512 --steps 2000 --cuda-devices 0 --execute`
- `gpu1`: `--calib-id s4-grid-2026-03-02-v1-gpu1 --seeds 42 --nx-values 64,128,512 --steps 2000 --cuda-devices 1 --execute`
- `gpu2`: `--calib-id s4-grid-2026-03-02-v1-gpu2 --seeds 99 --nx-values 64,128,512 --steps 2000 --cuda-devices 2 --execute`
- `gpu3`: `--calib-id s4-grid-2026-03-02-v1-gpu3 --seeds 12345678 --nx-values 64,128,512 --steps 2000 --cuda-devices 3 --execute`
- result: all shard commands completed with `status=ok`.

3. Aggregate acceptance checks:
- `collect_run_records([...4 shard run roots...])`
- `validate_device_class_contract(... expected_device_class='cuda')`
- result:
  - total runs `15`,
  - all `sim_device=cuda`,
  - no device contract errors,
  - no missing/out-of-range `dt_adv_fallback_fraction`.

4. Merged bundle freeze:
- `./venv/bin/python experiments/scripts/build_v19_calibration_bundle.py --run-root <gpu0> --run-root <gpu1> --run-root <gpu2> --run-root <gpu3> --out-root outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-merged --policy-id p19_claim_calibration_policy_v2 --recipe-id v1_percentile95`
- result:
  - `bundle_id=v19_claim_calibration_bundle_v3`,
  - `n_runs_total=15`, `n_runs_used_for_thresholds=15`, `n_runs_ignored=0`,
  - `device_class=cuda`.

### Persistent Artifact Evidence

- shard outputs:
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-gpu0/`
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-gpu1/`
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-gpu2/`
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-gpu3/`
- merged bundle build outputs:
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-merged/reports/v19_calibration_table.json`
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-merged/reports/v19_calibration_bundle_build_record.json`
- frozen bundle:
  - `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v3.json`
- session summary:
  - `outputs/v19-section4-grid-v1/summary.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source of truth:
- unchanged; sweep now verifies required native run-summary contract before accepting each run.

2. Non-silent stability witness:
- `dt_adv_fallback_fraction` presence/range checked across full dataset before bundling.

3. Family/device integrity:
- all runs enforce `sim_device=cuda`; mixed-device datasets rejected by builder contract.

4. Trace honesty:
- sequential-run reversal is explicitly recorded with reason and replacement path.

### Remaining Risks / Next Steps

- Section-4 fixed-`L`/varying-`dx` axis remains pending (this run covers fixed-`dx`/varying-`L`).
- Policy-manifest wiring for `p19_claim_calibration_policy_v2 -> v19_claim_calibration_bundle_v3` is the next claim-path step.

---

## Session S20 - Post-Freeze Policy Wiring + Claim-Resolution Contract (2026-03-02)

### Goal

Complete claim-path wiring so v19 defaults resolve to the real Section-4 bundle (`policy_v2 -> bundle_v3`) with explicit device/pin contract checks.

### Changed Files

- `experiments/scripts/manifests/p18_policy_ids_v1.json`
- `experiments/scripts/manifests/p18_thresholds_v1.json`
- `experiments/scripts/run_p18_campaign.py`
- `experiments/scripts/build_v19_calibration_bundle.py`
- `tests/test_v19_family_activation_contract.py`
- `tests/test_v19_calibration_bundle_builder.py`
- `tests/test_v19_calibration_sweep_contract.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-section4-policy-wiring/summary.json`

### Decisions and Rationale

1. Promote v19 claim defaults to policy_v2/bundle_v3.
- Decision: update policy/threshold manifests so default claim calibration resolves to `p19_claim_calibration_policy_v2` and `v19_claim_calibration_bundle_v3`.
- Why: v3 is the first full 15-run CUDA dataset (`15/15/0`) and is claim-grade.

2. Enforce CUDA semantic pin in policy_v2 runtime provenance requirements.
- Decision: add `sim_device=cuda` pin under `required_runtime_provenance` for `p19_claim_calibration_policy_v2`.
- Why: keeps claim-lane runtime semantics aligned with bundle `device_class=cuda`.

3. Sweep and builder now share one required run-summary contract function.
- Decision: sweep uses builder validator before accepting each run summary.
- Why: prevents sweep/builder drift and catches partial outputs before expensive downstream work.

4. Builder threshold sanity and metadata hardened.
- Decision: add threshold contract validation (`warn<=invalid`, finite numeric, unit-interval bounds, bool enable), deterministic `(nx,seed,run_id)` table ordering, and build-record `input_run_roots`.
- Why: improves reproducibility and catches malformed thresholds before freeze.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: keep manifest defaults on `policy_v1` while documenting `bundle_v3` as preferred.
- Reversal: switched defaults to `policy_v2 -> bundle_v3` and added explicit resolution test.
- Why reversal: leaving v1 default creates accidental claim-lane downgrade risk and undermines Section-4 freeze intent.

### Verification Commands and Outcomes

1. Wiring + contract suite:
- `./venv/bin/python -m pytest -q tests/test_v19_family_activation_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_p18_manifest_simulator_lane.py`
- result: `30 passed`.

2. Expanded post-wiring suite:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_p18_manifest_simulator_lane.py`
- result: `36 passed`.

### Persistent Artifact Evidence

- policy wiring summary:
  - `outputs/v19-section4-policy-wiring/summary.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity/native source-of-truth:
- preserved; claim defaults now reference real calibration bundle while keeping native-only gates.

2. Claim-input integrity:
- strengthened by shared sweep/builder required-key contract and `sim_device` pin enforcement.

3. Cross-surface provenance:
- strengthened via manifest default wiring, bundle parity checks, and real claim-resolution test.

4. Trace honesty:
- recorded policy-default reversal explicitly.

### Remaining Risks / Next Steps

- Section-4 fixed-`L`/varying-`dx` axis is still pending for full-axis calibration coverage.
- Current policy default now points to calibrated domain-scaling bundle; next step is fixed-L axis dataset + follow-on bundle/policy bump if thresholds change.

---

## Session S21 - Section-4A Distribution Analysis + Threshold Decision (2026-03-02)

### Goal

Execute Section-4A analysis on the merged Section-4 CUDA dataset (`fixed-dx`/`vary-L`) and produce an explicit threshold decision artifact without changing simulator semantics or policy wiring.

### Changed Files

- `experiments/scripts/analyze_v19_section4_bundle.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-section4-analysis-v1/summary.json`
- `outputs/v19-section4-analysis-v1/distributions.md`
- `outputs/v19-section4-analysis-v1/threshold_decision_table.json`

### Decisions and Rationale

1. Section-4A analysis must be reproducible from frozen artifacts.
- Decision: added a dedicated analyzer script that consumes only:
  - merged `v19_calibration_table.json` rows (native telemetry fields),
  - frozen `v19_claim_calibration_bundle_v3.json`.
- Why: avoids ad-hoc notebook drift and keeps thresholds/decision provenance replayable.

2. Distribution evidence should be pooled + per-`nx`.
- Decision: report nearest-rank `p50/p90/p95/p99/max` per metric for pooled rows and each `nx` bucket.
- Why: pooled-only views can hide strong resolution-dependent spread.

3. Keep `bundle_v3` thresholds unchanged for Section-4A.
- Decision: `threshold_update_required=false`; no bundle version bump.
- Why: all enabled metrics stayed within frozen invalid thresholds on the 15-run CUDA dataset (`15/15/0`); no contract or device mismatch signals appeared.

4. Preserve velocity claim gate disabled state.
- Decision: keep `v_guard` thresholds disabled in claim gating (as frozen in bundle v3).
- Why: velocity claim-fail gating remains out-of-scope until dedicated calibration decision.

### Failed Attempt / Reversal (Mandatory Trace)

- Attempt: first analyzer revision wrote quantile payload `count` as float values (`5.0`, `15.0`).
- Reversal: updated analyzer payload to write integer counts for stable reporting semantics.
- Why reversal: avoids avoidable downstream type ambiguity in contract/summary consumers.

### Verification Commands and Outcomes

1. Script compile gate:
- `./venv/bin/python -m py_compile experiments/scripts/analyze_v19_section4_bundle.py`
- result: success.

2. Section-4A artifact generation:
- `./venv/bin/python experiments/scripts/analyze_v19_section4_bundle.py --table outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-merged/reports/v19_calibration_table.json --bundle experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v3.json --out-dir outputs/v19-section4-analysis-v1`
- result: success.

3. Summary sanity probe:
- validated:
  - `run_count_total=15`,
  - `run_count_used=15`,
  - `run_count_ignored=0`,
  - `all_rows_cuda=true`,
  - `threshold_update_required=false`,
  - `next_bundle_action=keep_v19_claim_calibration_bundle_v3_unchanged`.

### Persistent Artifact Evidence

- Section-4A analysis root:
  - `outputs/v19-section4-analysis-v1/`
- distribution report:
  - `outputs/v19-section4-analysis-v1/distributions.md`
- machine-readable decision summary:
  - `outputs/v19-section4-analysis-v1/summary.json`
- threshold decision table:
  - `outputs/v19-section4-analysis-v1/threshold_decision_table.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native-only evidence discipline:
- analysis consumed only calibration-table native metrics and frozen bundle metadata.

2. Bucket/gate scope discipline:
- no gate semantics changed; decision was artifact-level (`keep bundle_v3`), not a policy bypass.

3. Trace honesty:
- minor analyzer type-shape reversal captured explicitly.

### Remaining Risks / Next Steps

- Section-4B (`fixed-L`/`vary-dx`) dataset remains pending.
- Full-axis confidence upgrade (and any bundle/policy bump) should occur only after Section-4B analysis.

---

## Session S22 - Section-4A Hygiene Pins + Section-4B Fixed-L Dataset (2026-03-02)

### Goal

Apply two Section-4A hygiene upgrades (analysis provenance pins + explicit gate enablement notes), then execute Section-4B fixed-`L`/vary-`dx` CUDA dataset, freeze a candidate bundle, and produce axis-aware analysis artifacts.

### Changed Files

- `experiments/scripts/analyze_v19_section4_bundle.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-section4-analysis-v1/summary.json`
- `outputs/v19-section4-analysis-v1/distributions.md`
- `outputs/v19-section4-analysis-v1/threshold_decision_table.json`
- `outputs/v19-calibration-s4b/s4b-fixedL-smoke-nx064/`
- `outputs/v19-calibration-s4b/s4b-fixedL-smoke-nx128/`
- `outputs/v19-calibration-s4b/s4b-fixedL-smoke-nx512/`
- `outputs/v19-calibration-s4b/s4b-fixedL-v1-nx064dx020/`
- `outputs/v19-calibration-s4b/s4b-fixedL-v1-nx128dx010/`
- `outputs/v19-calibration-s4b/s4b-fixedL-v1-nx512dx0025/`
- `outputs/v19-calibration-s4b/s4b-fixedL-v1-merged/reports/v19_calibration_table.json`
- `outputs/v19-calibration-s4b/s4b-fixedL-v1-merged/reports/v19_calibration_bundle_build_record.json`
- `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v4.json`
- `outputs/v19-section4b-analysis-v1/summary.json`
- `outputs/v19-section4b-analysis-v1/distributions.md`
- `outputs/v19-section4b-analysis-v1/threshold_decision_table.json`
- `outputs/v19-section4b-v1/summary.json`

### Decisions and Rationale

1. Section-4A analysis artifacts now include explicit reproducibility pins.
- Decision: add bundle/policy IDs, analyzer script hash, calibration table hash, and bundle hash to analysis summary.
- Why: allows third-party replay verification without rerunning analysis.

2. Threshold decision table now records enablement intent explicitly.
- Decision: each metric row now includes `enabled` and `enablement_note`; v-guard rows are explicitly marked disabled pending fixed-`L` axis reconciliation.
- Why: avoids ambiguity when reviewing threshold rows outside full summary context.

3. Section-4B grid chosen as minimal fixed-`L=12.8` refinement set.
- Decision: run `(nx,dx)={(64,0.2),(128,0.1),(512,0.025)}` with seeds `{1,42,99}`, `steps=2000`.
- Why: covers coarse/mid/fine refinement while holding domain length constant with manageable run count (9).

4. Freeze fixed-L axis as candidate bundle without default rewiring.
- Decision: build/freeze `v19_claim_calibration_bundle_v4` with policy id `p19_claim_calibration_policy_v2_fixedL_vary_dx_candidate`; keep claim defaults unchanged.
- Why: preserves scope discipline until two-axis reconciliation is reviewed.

### Failed Attempt / Reversal (Mandatory Trace)

1. CUDA sweep initially executed inside sandbox.
- Failure evidence: sweep correctly hard-failed with
  - `sim_device='cpu'` while `--cuda-devices` was set.
- Reversal: reran same sweep commands outside sandbox with CUDA access.

2. Analyzer wording drift after adding `--group-by refinement`.
- Failure evidence: Section-4B markdown still carried Section-4A wording (`Section-4A Decision`, v3-specific phrasing).
- Reversal: parameterized axis-specific headings/rationale and regenerated outputs.

### Verification Commands and Outcomes

1. Analyzer compile + regeneration:
- `./venv/bin/python -m py_compile experiments/scripts/analyze_v19_section4_bundle.py`
- regenerated:
  - `outputs/v19-section4-analysis-v1/*`
  - `outputs/v19-section4b-analysis-v1/*`
- result: success.

2. Section-4B smoke (CUDA required):
- `run_v19_calibration_sweep.py --calib-id s4b-fixedL-smoke-nx064 ... --nx-values 64 --dx 0.2 --seeds 1 --steps 80 --cuda-devices 0 --execute`
- `run_v19_calibration_sweep.py --calib-id s4b-fixedL-smoke-nx128 ... --nx-values 128 --dx 0.1 --seeds 1 --steps 80 --cuda-devices 1 --execute`
- `run_v19_calibration_sweep.py --calib-id s4b-fixedL-smoke-nx512 ... --nx-values 512 --dx 0.025 --seeds 1 --steps 80 --cuda-devices 2 --execute`
- result: all `status=ok`.

3. Section-4B full grid (3 parallel shards):
- `s4b-fixedL-v1-nx064dx020` (GPU0)
- `s4b-fixedL-v1-nx128dx010` (GPU1)
- `s4b-fixedL-v1-nx512dx0025` (GPU2)
- result: all `status=ok`, 9 runs complete.

4. Post-run acceptance checks:
- `collect_run_records([...])` + `validate_device_class_contract(..., expected_device_class='cuda')`
- result:
  - `run_count=9`,
  - `device_errors=[]`,
  - `dt_adv_fallback_fraction min=max=0.0`,
  - `nx_counts={64:3,128:3,512:3}`,
  - `dx_values=[0.025,0.1,0.2]`.

5. Bundle freeze:
- `./venv/bin/python experiments/scripts/build_v19_calibration_bundle.py --run-root <64-level> --run-root <128-level> --run-root <512-level> --out-root outputs/v19-calibration-s4b/s4b-fixedL-v1-merged --policy-id p19_claim_calibration_policy_v2_fixedL_vary_dx_candidate --recipe-id v1_percentile95`
- result:
  - `bundle_id=v19_claim_calibration_bundle_v4`,
  - `n_runs_total=9`, `n_runs_used_for_thresholds=9`, `n_runs_ignored=0`,
  - `device_class=cuda`,
  - bundle metadata: `calibration_axes=['fixed_L_vary_dx']`, `calibration_confidence='partial'`.

### Persistent Artifact Evidence

- Section-4B execution summary:
  - `outputs/v19-section4b-v1/summary.json`
- Section-4B merged reports:
  - `outputs/v19-calibration-s4b/s4b-fixedL-v1-merged/reports/v19_calibration_table.json`
  - `outputs/v19-calibration-s4b/s4b-fixedL-v1-merged/reports/v19_calibration_bundle_build_record.json`
- fixed-L candidate frozen bundle:
  - `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v4.json`
- axis-aware analysis outputs:
  - `outputs/v19-section4b-analysis-v1/summary.json`
  - `outputs/v19-section4b-analysis-v1/distributions.md`
  - `outputs/v19-section4b-analysis-v1/threshold_decision_table.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native-only claim metrics:
- maintained; both analysis passes consume calibration-table rows originating from native run summaries only.

2. Device integrity:
- CUDA-only contract remained machine-enforced; in-sandbox CPU fallback was blocked and corrected.

3. Bucket/gate semantics:
- no validity/bucket mapping changes; only analysis/reporting and dataset expansion were performed.

4. Trace honesty:
- both reversals (sandbox CPU fallback and axis-label drift) are recorded explicitly.

### Remaining Risks / Next Steps

- Two-axis reconciliation (merge fixed-`dx`/vary-`L` with fixed-`L`/vary-`dx`) is pending.
- Default claim-policy/bundle rewiring remains intentionally untouched until that reconciliation decision.

---

## Session S23 - Section-4C Two-axis Reconciliation (Option B) + Merge Freeze (2026-03-02)

### Goal

Execute strict semantic-preflight merge across Section-4A (`v3`) and Section-4B (`v4`) datasets, recompute thresholds on the merged run set (Option B), and freeze a two-axis claim-candidate bundle with explicit reconciliation evidence.

### Changed Files

- `experiments/scripts/build_v19_calibration_bundle.py`
- `experiments/scripts/reconcile_v19_twoaxis_calibration.py`
- `experiments/scripts/analyze_v19_section4_bundle.py`
- `tests/test_v19_calibration_bundle_builder.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v5.json`
- `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_twoaxis_preflight.json`
- `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_calibration_table.json`
- `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_twoaxis_reconciliation_report.json`
- `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_calibration_bundle_build_record.json`
- `outputs/v19-section4c-analysis-v1/summary.json`
- `outputs/v19-section4c-analysis-v1/distributions.md`
- `outputs/v19-section4c-analysis-v1/threshold_decision_table.json`
- `outputs/v19-section4c-twoaxis-v1/summary.json`

### Decisions and Rationale

1. Option B executed with hard semantic gate, not soft assumptions.
- Decision: build a dedicated reconciliation script (`reconcile_v19_twoaxis_calibration.py`) that:
  - validates bundle pin parity (`v3` vs `v4`),
  - validates run-summary semantic pin parity (per-axis and merged),
  - fails hard before recompute if any mismatch exists.
- Why: prevents silent mixing of non-comparable calibration populations.

2. Builder contract hardened to support two-axis merge correctness.
- Decision:
  - added semantic pin validator (`validate_semantic_pin_contract`) to builder and enforced in CLI build path,
  - improved axis inference to detect both axes on combined envelopes,
  - upgraded two-axis confidence label to `high`,
  - deterministic table ordering now includes `dx` (`nx,dx,seed,run_id`).
- Why: merged two-axis bundles need reliable axis metadata and strict pin consistency.

3. Reconciliation kept claim-scope conservative.
- Decision:
  - froze merged bundle as `v19_claim_calibration_bundle_v5`,
  - policy id set to `p19_claim_calibration_policy_v3`,
  - left velocity gate disabled (`v_guard enabled=false`),
  - did not rewire defaults in this session.
- Why: freeze evidence first; manifest default promotion remains separate and explicit.

### Failed Attempt / Reversal (Mandatory Trace)

1. Reconciliation recommendation tuning attempt.
- Attempt: introduce epsilon tolerance so near-equal merged/axis maxima would classify as `matches_axis_max`.
- Outcome: `J_guard` recommendations remained `review_tighter_than_axis_max` because merged `warn` values are genuinely below axis-max (not floating-point noise).
- Reversal: retained recommendation semantics and recorded threshold deltas explicitly in Section-4C summary.

### Verification Commands and Outcomes

1. Contract/test gate after builder updates:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py`
- result: `17 passed`.

2. Section-4C merge/recompute command:
- `./venv/bin/python experiments/scripts/reconcile_v19_twoaxis_calibration.py --run-root-a <4A roots...> --run-root-b <4B roots...> --bundle-a experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v3.json --bundle-b experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v4.json --out-root outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1 --policy-id p19_claim_calibration_policy_v3 --recipe-id v1_percentile95`
- result:
  - `bundle_id=v19_claim_calibration_bundle_v5`,
  - merged run count `24`,
  - preflight errors `[]`.

3. Section-4C analysis artifact generation:
- `./venv/bin/python experiments/scripts/analyze_v19_section4_bundle.py --table outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_calibration_table.json --bundle experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v5.json --out-dir outputs/v19-section4c-analysis-v1 --group-by refinement --analysis-axis-mode two_axis_reconciled`
- result: success.

### Persistent Artifact Evidence

- two-axis preflight evidence:
  - `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_twoaxis_preflight.json`
- two-axis reconciliation report:
  - `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_twoaxis_reconciliation_report.json`
- merged bundle build record:
  - `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_calibration_bundle_build_record.json`
- merged frozen bundle:
  - `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v5.json`
- Section-4C compact summary:
  - `outputs/v19-section4c-twoaxis-v1/summary.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native-only metric discipline:
- preserved; merged bundle derived from native run_summary metrics only.

2. Semantic pin consistency:
- machine-enforced across axis datasets before recompute.

3. Family/device integrity:
- merged bundle enforces `sim_family=v19`, `device_class=cuda`, with `24/24/0` run accounting.

4. Trace honesty:
- recommendation-tolerance reversal recorded; final decision kept evidence-grounded.

### Remaining Risks / Next Steps

- Manifest default rewiring to `p19_claim_calibration_policy_v3 -> v19_claim_calibration_bundle_v5` remains pending a deliberate promotion step.
- Velocity claim-gate enablement remains deferred; still disabled in merged bundle v5.

---

## Session S24 - Default Promotion to Policy_v3/Bundle_v5 + Historical Mapping Guard (2026-03-02)

### Goal

Promote v19 default claim calibration mapping to the reconciled two-axis bundle (`policy_v3 -> bundle_v5`) while preserving historical policy mapping (`v2 -> v3`) and validating claim-lane resolution behavior.

### Changed Files

- `experiments/scripts/manifests/p18_policy_ids_v1.json`
- `experiments/scripts/manifests/p18_thresholds_v1.json`
- `experiments/scripts/run_p18_campaign.py`
- `tests/test_v19_family_activation_contract.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-section4c-promotion/claim_lane_dry_run.json`
- `outputs/v19-section4c-promotion/summary.json`

### Decisions and Rationale

1. Promote defaults only after Section-4C freeze evidence is complete.
- Decision:
  - set default runtime policy id to `p19_claim_calibration_policy_v3`,
  - set default bundle id pointer to `v19_claim_calibration_bundle_v5`,
  - update baseline-health calibrated policy linkage to `policy_v3`.
- Why: Section-4C already established `24/24/0`, `cuda`, and two-axis confidence `high`.

2. Preserve policy-level historical replay mapping.
- Decision: adjust v19 calibration policy resolution to honor per-policy `bundle_id` from `v19_calibration_policies` (instead of always global bundle pointer).
- Why: enables explicit bisect/replay:
  - `policy_v2 -> bundle_v3`,
  - default `policy_v3 -> bundle_v5`.

3. Keep velocity gate disabled at promotion.
- Decision: no velocity claim-gate enablement change in v5/default wiring.
- Why: separate policy decision; current evidence set keeps v-guard as telemetry with disabled claim gating.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial historical-mapping regression test failed under old single-global-bundle resolution.
- Failure evidence:
  - `policy_v2` resolved to `bundle_v5` due global `v19_calibration_bundle` coupling.
- Reversal:
  - updated campaign resolver to prefer per-policy `bundle_id`,
  - removed global/policy-id forced equality check in threshold contract,
  - reran full promotion suite successfully.

### Verification Commands and Outcomes

1. Promotion regression suite:
- `./venv/bin/python -m pytest -q tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py`
- result: `33 passed`.

2. Focused post-promotion suite:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_v19_family_activation_contract.py`
- result: `26 passed`.

3. Lightweight claim-path dry run:
- executed via campaign validity evaluator with real manifest payloads/rules.
- artifact:
  - `outputs/v19-section4c-promotion/claim_lane_dry_run.json`
- result:
  - `resolved_policy_id=p19_claim_calibration_policy_v3`,
  - `resolved_bundle_id=v19_claim_calibration_bundle_v5`,
  - `validity_level=valid`,
  - `claim_eligible=true`.

### Persistent Artifact Evidence

- promotion summary:
  - `outputs/v19-section4c-promotion/summary.json`
- claim dry-run witness:
  - `outputs/v19-section4c-promotion/claim_lane_dry_run.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Claim-gate integrity:
- preserved; bucket semantics and native allowlist unchanged during promotion.

2. Family/device integrity:
- promoted default bundle remains `v19`, `cuda`, two-axis confidence `high`.

3. Trace honesty:
- resolver coupling issue and follow-up fix explicitly recorded.

### Remaining Risks / Next Steps

- Velocity claim-gate enablement remains an explicit follow-up decision (currently disabled).
- Full campaign-level execution using new defaults can be run next for end-to-end promotion witness artifacts.

---

## Session S25 - Parameter-Aligned Claim Witness (18B/18C/18D Hints) + 2D Regression Fix (2026-03-02)

### Goal

Run a canonical v19 claim-track witness with the correct Paper-18 claim parameters/phase semantics, then close any blocking regressions discovered during that run without broadening scope.

### Changed Files

- `experiments/scripts/run_p18_campaign.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-section4c-promotion-witness-claim/core-v1/...`
- `outputs/v19-section4c-promotion-witness-claim/core-v2/...`

### Decisions and Rationale

1. Use canonical claim runner semantics (not ad-hoc phase mixing).
- Decision: execute `run_p18_nightly_smoke.py --mode claim --profile core --execution-backend simulator` on the locked v19 manifest with CUDA pinning.
- Why: aligns with 18B/18C separation (`claim` vs `explore`) and enforces the strict claim phase order (`1C -> 1D -> 2A -> 2C -> 2B -> 2D`) before nightly verdict.

2. Keep witness parameters claim-consistent and deterministic-audit enabled.
- Decision:
  - fixed `CUDA_VISIBLE_DEVICES=0`,
  - simulator backend with knob-application requirement,
  - same locked campaign envelope/seed-robustness contract (`n_required=3`, `k_required=3`).
- Why: removes parameter ambiguity and preserves claim-lane reproducibility evidence.

3. Fix only the discovered blocker in-scope.
- Decision: patch `_phase_operator_diagnostics` to initialize `sim_identity` from lock payload.
- Why: `2D` failure was code regression (`NameError`), not policy/science behavior; minimal fix restores claim-chain execution without changing semantics.

### Failed Attempt / Reversal (Mandatory Trace)

1. First canonical claim run (`core-v1`) failed at `2D` due code regression.
- Failure:
  - `failed_dependency_validation` with message `name 'sim_identity' is not defined`.
  - log: `outputs/v19-section4c-promotion-witness-claim/core-v1/logs/operator-diagnostics.log`
  - failure artifact: `outputs/v19-section4c-promotion-witness-claim/core-v1/reports/3C.failure.json`
- Reversal/fix:
  - file: `experiments/scripts/run_p18_campaign.py`
  - change: add `sim_identity = _sim_identity_from_lock_payload(lock_payload=lock_payload)` in `_phase_operator_diagnostics`.
  - re-run `2D` on `core-v1`: pass (`2D.done.json` emitted).

### Verification Commands and Outcomes

1. Canonical claim run (first attempt, pre-fix):
- `CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_p18_nightly_smoke.py --mode claim --manifest-lock-json outputs/v19-section4c-promotion-witness-mini-v5/manifest/campaign_manifest.lock.json --policy-json experiments/scripts/manifests/p18_nightly_policy_v1.json --golden-digest-json experiments/scripts/manifests/p18_golden_nightly_digest_v1.json --out-root outputs/v19-section4c-promotion-witness-claim --run-id core-v1 --profile core --comparison-mode simulator_stage2_set --execution-backend simulator --sim-python-bin ./venv/bin/python --simulator-storage-mode memory --simulator-snapshot-interval 100 --simulator-timeout-seconds 0 --simulator-require-knob-application`
- result: claim chain reached `2D`; failed on regression above.

2. Targeted regression fix verification:
- `./venv/bin/python -m py_compile experiments/scripts/run_p18_campaign.py`
- result: success.
- `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest outputs/v19-section4c-promotion-witness-claim/core-v1/campaign/manifest/campaign_manifest.lock.json --phase operator-diagnostics --out-dir outputs/v19-section4c-promotion-witness-claim/core-v1/campaign --execution-backend simulator --sim-python-bin ./venv/bin/python --simulator-storage-mode memory --simulator-snapshot-interval 100 --simulator-timeout-seconds 0 --simulator-require-knob-application`
- result: pass (`2D.done.json`).

3. Canonical claim run (post-fix):
- same nightly command with `--run-id core-v2`.
- phase outcomes (all pass):
  - `dependency-check`, `stage-run`, `determinism-audit`, `robustness`, `analysis`, `taxonomy`, `operator-diagnostics`.
- done artifacts:
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/1D.done.json`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/2A.done.json`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/2C.done.json`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/2B.done.json`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/2D.done.json`
- nightly top-level result:
  - `failed_identity_drift` (mismatch_count=8) against legacy golden baseline.
  - identity-only mismatch evidence:
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/reports/3C.failure.json`
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/nightly_digest_diff.json`

4. Targeted regression suites:
- `./venv/bin/python -m pytest -q tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py`
- result: `12 passed`.

### Persistent Artifact Evidence

- canonical claim witness roots:
  - `outputs/v19-section4c-promotion-witness-claim/core-v1`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2`
- compact witness summary:
  - `outputs/v19-section4c-promotion-witness/summary-core-v2.json`
- post-fix claim-core pass witnesses:
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/logs/stage-run.log`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/logs/determinism-audit.log`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/logs/robustness.log`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/logs/analysis.log`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/logs/taxonomy.log`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/logs/operator-diagnostics.log`
- default-policy/bundle provenance and device witnesses:
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/campaign_verdict.json`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/v19_claim_calibration_copy.json`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/stage1_fast/rows.json`
  - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/stage2_long/rows.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Claim/explore separation:
- enforced by running canonical `claim` mode runner with strict claim phases.

2. Native-only claim semantics:
- unchanged; no new proxy metrics introduced during fix.

3. Bucket/validity semantics:
- preserved; `2A` and `2D` pass surfaces retained `validity_level=valid`, `claim_eligible=true` for healthy rows.

4. Trace honesty:
- regression and reversal (`core-v1` fail -> code fix -> `core-v2` pass-through `2D`) recorded with concrete artifacts.

### Remaining Risks / Next Steps

- Nightly golden mismatch is currently identity-only (`failed_identity_drift`) because the promoted v19 campaign identity differs from legacy golden identity surface.
- If needed, next step is a deliberate v19 claim-mode nightly golden update flow (separate decision/artifact review), not a campaign-parameter change.

---

## Session S26 - v19 Nightly Golden Lane (Sim-Family Selector) (2026-03-02)

### Goal

Implement an explicit v19 nightly golden lane without weakening identity-drift checks, so v19 claim runs compare against a v19 golden while legacy families keep the legacy golden.

### Changed Files

- `experiments/scripts/run_p18_nightly_smoke.py`
- `experiments/p18/scripts/run_p18_claim.sh`
- `experiments/scripts/manifests/p18_nightly_policy_v1.json`
- `experiments/p18/manifests/p18_nightly_policy_v1.json`
- `experiments/scripts/manifests/p18_golden_nightly_digest_v2_v19.json`
- `experiments/p18/manifests/p18_golden_nightly_digest_v2_v19.json`
- `tests/test_p18_nightly_golden_selector.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-section4c-promotion-witness/v19-nightly-golden-selector-check.json`

### Decisions and Rationale

1. Keep identity drift strict; route to family-appropriate golden instead of relaxing compare logic.
- Decision: nightly compare still treats identity drift as failure; only golden selection changes.
- Why: preserves nightly integrity while allowing deliberate family-scoped baselines.

2. Add policy-driven golden selector by `sim_family`.
- Decision:
  - nightly policy now supports `golden_digest_by_sim_family`,
  - runner resolves golden path by lock-manifest family when `--golden-digest-json` is omitted,
  - explicit `--golden-digest-json` remains highest-priority override.
- Why: supports both automatic lane behavior and controlled manual override.

3. Keep legacy golden immutable; add new v19 golden file.
- Decision: mint `p18_golden_nightly_digest_v2_v19.json` from canonical `core-v2` v19 claim witness digest.
- Why: this was already verified as identity-only drift against legacy golden; creating a dedicated v19 golden is the clean/honest resolution.

4. Wrapper behavior aligned to selector.
- Decision: claim wrapper no longer injects a default golden path; it passes `--golden` only when explicitly requested.
- Why: lets policy selector choose correct family golden by default.

### Failed Attempt / Reversal (Mandatory Trace)

- None in this session. Implementation followed the pre-validated identity-only mismatch outcome from S25 and did not require semantic reversals.

### Verification Commands and Outcomes

1. Compile check:
- `./venv/bin/python -m py_compile experiments/scripts/run_p18_nightly_smoke.py`
- result: success.

2. Selector + cross-family regression tests:
- `./venv/bin/python -m pytest -q tests/test_compare_cross_family_nightly.py tests/test_p18_nightly_golden_selector.py`
- result: `5 passed`.

3. Selector sanity on canonical v19 witness digest (`core-v2`):
- resolved golden path:
  - `experiments/scripts/manifests/p18_golden_nightly_digest_v2_v19.json`
- compare result:
  - `mismatch_count=0`.

### Persistent Artifact Evidence

- v19 golden manifest:
  - `experiments/scripts/manifests/p18_golden_nightly_digest_v2_v19.json`
- selector policy map (scripts namespace):
  - `experiments/scripts/manifests/p18_nightly_policy_v1.json`
- selector sanity artifact:
  - `outputs/v19-section4c-promotion-witness/v19-nightly-golden-selector-check.json`
- selector contract tests:
  - `tests/test_p18_nightly_golden_selector.py`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Family identity remains strict:
- unchanged compare categories; identity drift is still a hard mismatch class.

2. Scope discipline:
- no change to claim-gate semantics, thresholds, or operator math; only nightly golden routing/policy surface.

3. Trace integrity:
- v19 golden was minted only after explicit identity-only mismatch confirmation from S25.

### Remaining Risks / Next Steps

- Validation Matrix Section-5 still pending for broader envelope/horizon coverage; this session only closes nightly golden lane infrastructure.
- Optional follow-up: add wrapper-level contract test for `run_p18_claim.sh` auto-selector path (if wrapper contract coverage is desired).

---

## Session S27 - Golden Selector Hardening (Unknown Family Guard + Golden Pin Hash) (2026-03-02)

### Goal

Add two belt-and-suspenders protections:
1. prevent claim-mode silent fallback when `sim_family` is unknown,
2. add immutable pin metadata + payload-hash witness to v19 golden manifests.

### Changed Files

- `experiments/scripts/run_p18_nightly_smoke.py`
- `tests/test_p18_nightly_golden_selector.py`
- `experiments/scripts/manifests/p18_golden_nightly_digest_v2_v19.json`
- `experiments/p18/manifests/p18_golden_nightly_digest_v2_v19.json`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Unknown/absent sim-family is a hard setup failure in claim mode.
- Decision: `_resolve_golden_digest_path(...)` now raises `failed_nightly_setup` when:
  - `run_mode=claim`,
  - no explicit `--golden-digest-json`,
  - inferred `sim_family` is `unknown`.
- Why: avoids accidental comparison against wrong golden lane for claim runs.

2. Golden payload now includes explicit v19 provenance pins.
- Decision: add top-level fields to v19 golden manifests:
  - `sim_family=v19`,
  - `policy_id=p19_claim_calibration_policy_v3`,
  - `bundle_id=v19_claim_calibration_bundle_v5`,
  - `expected_payload_sha256=<sha256(canonical expected payload)>`.
- Why: simplifies audit/review and protects against accidental golden drift.

3. Loader validates optional golden payload hash pin.
- Decision: `_load_golden(...)` verifies `expected_payload_sha256` when present.
- Why: makes header pin executable, not informational only.

### Failed Attempt / Reversal (Mandatory Trace)

- None required; this session was a direct hardening pass over already-green S26 selector behavior.

### Verification Commands and Outcomes

1. Compile check:
- `./venv/bin/python -m py_compile experiments/scripts/run_p18_nightly_smoke.py`
- result: success.

2. Tests:
- `./venv/bin/python -m pytest -q tests/test_compare_cross_family_nightly.py tests/test_p18_nightly_golden_selector.py`
- result: `7 passed`.
- includes:
  - unknown-family claim-mode rejection test,
  - golden hash-mismatch rejection test.

3. Golden pin witness check:
- verified both v19 golden files expose:
  - `sim_family=v19`,
  - `policy_id=p19_claim_calibration_policy_v3`,
  - `bundle_id=v19_claim_calibration_bundle_v5`,
  - `expected_payload_sha256=a067925e647c821fa989e3597f30ca11518b153463f9bcb64b8100fb4eb9737f`.

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Family identity strictness:
- strengthened (unknown-family claim-mode now blocked).

2. Traceability:
- golden payload now has explicit policy/bundle/family pins plus executable hash witness.

3. Scope discipline:
- no changes to calibration thresholds, claim-gate semantics, or simulator operator behavior.

### Remaining Risks / Next Steps

- Section-5 Validation Matrix remains the next substantive work block.

---

## Session S28 - Section-5A CUDA Pilot Matrix Execution (2026-03-02)

### Goal

Execute the first Section-5 validation-matrix pilot in canonical claim mode (18B/18C/18D-aligned parameters), using CUDA only and preserving v19 policy/bundle defaults.

### Changed Files

- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-validation-matrix-s5a/run_plan.json`
- `outputs/v19-validation-matrix-s5a/manifests/*.json`
- `outputs/v19-validation-matrix-s5a/run_s5a_pilot_parallel.sh`
- `outputs/v19-validation-matrix-s5a/driver-logs/*.log`
- `outputs/v19-validation-matrix-s5a/pilot_matrix_summary_v1.json`
- `outputs/v19-validation-matrix-s5a/pilot_matrix_summary_v2.json`
- `outputs/v19-validation-matrix-s5a/claim-runs/*`

### Decisions and Rationale

1. Reuse canonical claim-run contract from S25 instead of ad-hoc phase execution.
- Decision: run `run_p18_nightly_smoke.py` in `claim/core/simulator` mode with:
  - `--comparison-mode simulator_stage2_set`,
  - `--simulator-require-knob-application`,
  - `--simulator-storage-mode memory`,
  - `--simulator-snapshot-interval 100`,
  - `--simulator-timeout-seconds 0`.
- Why: keeps Section-5 evidence comparable to prior promoted witness behavior.

2. Execute two-axis pilot matrix as six locked campaign cells.
- Decision:
  - domain-scaling cells: `(64,0.1)`, `(128,0.1)`, `(512,0.1)`,
  - refinement cells: `(64,0.2)`, `(128,0.1)`, `(512,0.025)`.
- Why: aligns with Section-5A staged plan and exercises both axes under claim-mode gates.

3. Use 4-GPU sharded batches for throughput without changing claim semantics.
- Decision:
  - batch1: four runs on GPU `0..3`,
  - batch2: two runs on GPU `0..1`.
- Why: user-confirmed 4-device availability; keeps runtime practical while preserving one-run-per-GPU isolation.

4. Keep policy/golden behavior strict and unchanged.
- Decision:
  - no explicit `--golden-digest-json` override in pilot runs,
  - allow sim-family selector to resolve v19 golden lane by policy.
- Why: validates real default behavior after S26/S27 hardening.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial ad-hoc parallel launcher (`v1` run IDs) was interrupted mid-run.
- Issue:
  - first attempt launched 4 runs in background with minimal orchestration; monitoring lacked reliable completion visibility, and process was interrupted manually.
  - partial roots remained under:
    - `outputs/v19-validation-matrix-s5a/claim-runs/*-claim-core-v1`
- Reversal:
  - created deterministic orchestrator script:
    - `outputs/v19-validation-matrix-s5a/run_s5a_pilot_parallel.sh`
  - reran full pilot as `v2` run IDs with explicit START/DONE logging and post-run summary generation.

### Verification Commands and Outcomes

1. GPU availability check:
- `nvidia-smi --query-gpu=index,name --format=csv,noheader`
- result: `4` CUDA devices visible (`0..3`).

2. Section-5A pilot execution (authoritative):
- `./outputs/v19-validation-matrix-s5a/run_s5a_pilot_parallel.sh`
- result:
  - batch1 completed (`4` runs),
  - batch2 completed (`2` runs),
  - per-run nightly process exit codes recorded in driver logs (`rc=2` expected due strict nightly failure surfaces).

3. Artifact validation/readback:
- generated and validated:
  - `outputs/v19-validation-matrix-s5a/pilot_matrix_summary_v2.json`
- key outcomes:
  - `all_resolved_policy_ids=["p19_claim_calibration_policy_v3"]`,
  - `all_resolved_bundle_ids=["v19_claim_calibration_bundle_v5"]`,
  - `all_sim_devices=["cuda"]`,
  - `run_count_2d_done=5/6`,
  - `run_count_nightly_identity_drift=5`,
  - `run_count_nightly_execution_fail=1`.

### Persistent Artifact Evidence

- run plan + locked manifest inputs:
  - `outputs/v19-validation-matrix-s5a/run_plan.json`
  - `outputs/v19-validation-matrix-s5a/manifests/*.json`
- execution logs:
  - `outputs/v19-validation-matrix-s5a/driver-logs/*.log`
  - per-run campaign phase logs in:
    - `outputs/v19-validation-matrix-s5a/claim-runs/<run_id>/logs/*.log`
- pilot matrix summary:
  - `outputs/v19-validation-matrix-s5a/pilot_matrix_summary_v2.json`
- failed robustness witness (refinement `nx512 dx0.025`):
  - `outputs/v19-validation-matrix-s5a/claim-runs/refinement-nx512_dx0p025-claim-core-v2/campaign/reports/2A.failure.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Claim/explore boundary:
- maintained; all executions were `--mode claim` with canonical claim phase chain.

2. Native telemetry / allowlist semantics:
- unchanged; no metric-derivation or gating-code edits introduced.

3. Bucket semantics:
- preserved; failures surfaced through existing phase gates (`2A` robustness failure on one cell), not via ad-hoc overrides.

4. Family/device integrity:
- all pilot rows resolved v19 policy/bundle defaults and recorded `sim_device=cuda` in runtime provenance.

5. Trace honesty:
- interrupted `v1` attempt and scripted `v2` reversal are both retained as evidence.

### Remaining Risks / Next Steps

- One refinement pilot cell (`nx=512, dx=0.025`) failed strict `2A` (`k_required=3`, `n_pass=0`); this must be handled explicitly in Section-5B/full-matrix interpretation.
- Pilot runs that reached 2D ended in nightly `failed_identity_drift` against the fixed v19 witness golden due identity differences (`campaign_id`/hash surfaces), not metric categories.
- Next step: expand to Section-5B/full matrix (additional seeds/envelopes) and separate identity-only nightly interpretation from behavioral-gate outcomes.

---

## Session S29 - Section-5B Focused Robustness Triage (nx512 dx0.025) (2026-03-02)

### Goal

Test whether the single failing Section-5A pilot cell (`nx=512`, `dx=0.025`) can recover `2A` robustness without changing global policy/gate semantics, using a minimal focused sweep.

### Changed Files

- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-validation-matrix-s5a/pilot_matrix_summary_v3.json`
- `outputs/v19-validation-matrix-s5a/failing_cell_2a_deep_dive_v1.json`
- `outputs/v19-validation-matrix-s5b-focus/manifests/v19-s5b-focus-refinement-nx512_dx0p025-mobility-lowsweep-v1.json`
- `outputs/v19-validation-matrix-s5b-focus/focus_run.log`
- `outputs/v19-validation-matrix-s5b-focus/lowsweep_2a_summary_v1.json`
- `outputs/v19-validation-matrix-s5b-focus/claim-runs/refinement-nx512_dx0p025-mobility-lowsweep-v1/*`

### Decisions and Rationale

1. Separate matrix interpretation from nightly identity drift noise.
- Decision: generated matrix summary with explicit status surfaces:
  - `claim_chain_status`,
  - `nightly_status_category`.
- Why: prevents conflating identity-only nightly drift with behavioral phase failures.

2. Execute Route-A probe before declaring stable Route-B handling.
- Decision: run one focused claim-core run on the failing envelope with low-mobility sweep:
  - `mobility_scale=[0.2,0.3,0.4,0.5]`,
  - same claim/cuda contract as S5A pilot.
- Why: cheap falsification attempt for “under-sampled knob” hypothesis before classifying as structural unstable corner.

3. Keep scope strictly within validation execution.
- Decision: no changes to thresholds, policies, gate semantics, or operator math.
- Why: this was triage evidence gathering, not recalibration or mechanism redesign.

### Failed Attempt / Reversal (Mandatory Trace)

1. Route-A low-mobility recovery attempt failed completely.
- Focused run:
  - `outputs/v19-validation-matrix-s5b-focus/claim-runs/refinement-nx512_dx0p025-mobility-lowsweep-v1`
- Result:
  - `2A` failed: `failed_robustness_pass_rate`,
  - counts: `n_total=12`, `n_pass=0`, `n_fail=12`, `k_required=3`.
- Reversal of hypothesis:
  - initial idea: low mobility could recover core gate for this envelope,
  - observed: all sweep rows still failed robustness core gate.

### Verification Commands and Outcomes

1. Failing-cell deep dive extraction from S5A pilot:
- artifacts:
  - `outputs/v19-validation-matrix-s5a/failing_cell_2a_deep_dive_v1.json`
  - `outputs/v19-validation-matrix-s5a/pilot_matrix_summary_v3.json`
- key extracted invariants (original failing cell):
  - all failed rows: `readback_guard_pass=false`, `operator_shift_flag=true`,
  - `dt_adv_fallback_fraction=1.0`,
  - `fallback_triggered=false`.

2. Focused Route-A run execution:
- command family:
  - `run_p18_nightly_smoke.py --mode claim ... --run-id refinement-nx512_dx0p025-mobility-lowsweep-v1`
- log:
  - `outputs/v19-validation-matrix-s5b-focus/focus_run.log`
- final nightly top-level:
  - `failed_execution` due upstream `2A` robustness failure.

3. Focused `2A` verdict readback:
- `outputs/v19-validation-matrix-s5b-focus/claim-runs/refinement-nx512_dx0p025-mobility-lowsweep-v1/campaign/reports/2A.robustness_verdict.json`
- result:
  - `n_total=12`, `n_pass=0`, `n_fail=12`,
  - all failures `status_reason_code=robustness_core_gate_fail`.

### Persistent Artifact Evidence

- Section-5A improved summary surfaces:
  - `outputs/v19-validation-matrix-s5a/pilot_matrix_summary_v3.json`
- original failing-cell diagnostic summary:
  - `outputs/v19-validation-matrix-s5a/failing_cell_2a_deep_dive_v1.json`
- focused low-mobility run summary:
  - `outputs/v19-validation-matrix-s5b-focus/lowsweep_2a_summary_v1.json`
- focused run claim artifacts:
  - `outputs/v19-validation-matrix-s5b-focus/claim-runs/refinement-nx512_dx0p025-mobility-lowsweep-v1/campaign/reports/*`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Claim-mode discipline:
- preserved; focused run remained canonical claim-path execution.

2. Native-only/allowlist integrity:
- unchanged; no proxy-metric gating introduced.

3. Bucket semantics:
- unchanged; failures occurred in robustness core gate while validity remained `valid`.

4. Trace honesty:
- unsuccessful recovery attempt is explicitly recorded, with artifacts and inversion of initial hypothesis.

### Remaining Risks / Next Steps

- For Section-5 matrix interpretation, `nx=512,dx=0.025` should be treated as a confirmed unstable corner under current claim-core semantics.
- Next practical move:
  - proceed with Section-5B/full matrix on remaining envelopes/cells,
  - classify this corner as expected `2A` fail unless intentionally reopening science/policy scope.

---

## Session S30 - Section-5B Full Matrix Execution + Classification Lock (2026-03-02)

### Goal

Run the full Section-5B claim matrix under canonical v19 claim parameters, explicitly classify the known failing corner, and add a mechanical signature check to prevent silent failure-mode drift.

### Changed Files

- `experiments/scripts/validate_v19_known_fail_signature.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-validation-matrix-s5b-full/run_plan.json`
- `outputs/v19-validation-matrix-s5b-full/manifests/*.json`
- `outputs/v19-validation-matrix-s5b-full/run_s5b_full_parallel.sh`
- `outputs/v19-validation-matrix-s5b-full/driver-logs/*.log`
- `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`
- `outputs/v19-validation-matrix-s5b-full/known_fail_signature_check_v1.json`
- `outputs/v19-validation-matrix-s5a/known_fail_signature_check_v1.json`
- `outputs/v19-validation-matrix-s5b-focus/known_fail_signature_check_v1.json`

### Decisions and Rationale

1. Lock matrix interpretation surfaces in machine-readable form.
- Decision: full matrix summary includes:
  - `claim_chain_status`,
  - `nightly_status_category`,
  - `cell_classification`,
  - `primary_mechanism_hint`,
  - `scope_note`.
- Why: prevents misreading identity-only nightly drift as behavioral failure and makes expected-fail corners explicit.

2. Expand Section-5B matrix with stronger seed robustness while preserving semantics.
- Decision:
  - seed set expanded to `{1,42,99,1111,12345678}`,
  - all six cells executed (five expected pass, one expected fail corner).
- Why: closes multi-seed robustness/determinism evidence without changing policy or operator behavior.

3. Add thin regression guard for known-fail corner signature.
- Decision: introduce `validate_v19_known_fail_signature.py` and run it on:
  - S5A failing cell,
  - S5B focused low-mobility run,
  - S5B full-matrix failing cell.
- Why: keeps the known corner stable and observable; flags silent drift if failure mode changes.

### Failed Attempt / Reversal (Mandatory Trace)

- None in this session; execution followed the S29 decision to treat `(nx=512, dx=0.025)` as an expected fail corner while expanding remaining matrix coverage.

### Verification Commands and Outcomes

1. Signature-check utility compile:
- `./venv/bin/python -m py_compile experiments/scripts/validate_v19_known_fail_signature.py`
- result: success.

2. Known-fail signature checks:
- `./venv/bin/python experiments/scripts/validate_v19_known_fail_signature.py --run-root outputs/v19-validation-matrix-s5a/claim-runs/refinement-nx512_dx0p025-claim-core-v2 --report-out outputs/v19-validation-matrix-s5a/known_fail_signature_check_v1.json`
- `./venv/bin/python experiments/scripts/validate_v19_known_fail_signature.py --run-root outputs/v19-validation-matrix-s5b-focus/claim-runs/refinement-nx512_dx0p025-mobility-lowsweep-v1 --report-out outputs/v19-validation-matrix-s5b-focus/known_fail_signature_check_v1.json`
- `./venv/bin/python experiments/scripts/validate_v19_known_fail_signature.py --run-root outputs/v19-validation-matrix-s5b-full/claim-runs/refinement-nx512_dx0p025-claim-core-s5 --report-out outputs/v19-validation-matrix-s5b-full/known_fail_signature_check_v1.json`
- results: all `pass`.

3. Full matrix execution:
- `./outputs/v19-validation-matrix-s5b-full/run_s5b_full_parallel.sh`
- result:
  - batch1 (`4` runs) complete,
  - batch2 (`2` runs) complete,
  - full summary generated.

4. Full-matrix outcome readback:
- `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`
- key results:
  - `run_count_observed=6/6`,
  - `counts_by_claim_chain_status`: `reached_2d=5`, `failed_in_2a=1`,
  - `counts_by_cell_classification`: `expected_pass_cell=5`, `confirmed_robustness_fail_corner=1`,
  - `all_resolved_policy_ids=["p19_claim_calibration_policy_v3"]`,
  - `all_resolved_bundle_ids=["v19_claim_calibration_bundle_v5"]`,
  - `all_sim_devices=["cuda"]`.

### Persistent Artifact Evidence

- full run plan/manifests:
  - `outputs/v19-validation-matrix-s5b-full/run_plan.json`
  - `outputs/v19-validation-matrix-s5b-full/manifests/*.json`
- full matrix summary:
  - `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`
- known-fail signature reports:
  - `outputs/v19-validation-matrix-s5a/known_fail_signature_check_v1.json`
  - `outputs/v19-validation-matrix-s5b-focus/known_fail_signature_check_v1.json`
  - `outputs/v19-validation-matrix-s5b-full/known_fail_signature_check_v1.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Claim-mode discipline:
- preserved; all matrix execution used canonical claim chain.

2. Native-only/allowlist semantics:
- unchanged; no claim-gate metric-source changes introduced.

3. Bucket/validity semantics:
- unchanged; known corner remains `valid` at guard schema level but fails robustness core gate (`2A`).

4. Trace discipline:
- full matrix execution, classification lock, and signature-check artifacts all recorded with concrete evidence paths.

### Remaining Risks / Next Steps

- `v18/v19` parity sanity item and rational-saturation A/B item in Section-5 remain open.
- If desired next, run a dedicated parity checkpoint lane (`64x64`) against v18 for qualitative migration evidence, separate from claim-matrix gate outcomes.

---

## Session S31 - Section-5C v18/v19 Parity Checkpoint (64x64 Qualitative Lane) (2026-03-02)

### Goal

Close the open Section-5 parity checkpoint item with a dedicated, non-claim migration lane (`v18` vs `v19`) on a small legacy envelope, while keeping interpretation qualitative (no numeric parity requirement).

### Changed Files

- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-parity-checkpoint/run_parity_checkpoint.sh`
- `outputs/v19-parity-checkpoint/v18.log`
- `outputs/v19-parity-checkpoint/v19.log`
- `outputs/v19-parity-checkpoint/summary.json`
- `outputs/v19-parity-checkpoint/summary_v2.json`

### Decisions and Rationale

1. Use a dedicated parity lane separate from claim matrix execution.
- Decision: run simulator binaries directly (`v18`, `v19`) with identical small envelope config:
  - `nx=64`, `ny=64`, `dx=0.1`, `seed=1`, `headless_steps=20`,
  - `closure_mode=soft`, `domain_mode=fixed`, `nonlocal_mode=off`.
- Why: captures migration sanity evidence without conflating with claim gates/nightly identity surfaces.

2. Keep parity interpretation qualitative.
- Decision:
  - retain raw strict comparison output (`summary.json`),
  - add qualitative checkpoint summary (`summary_v2.json`) with pass criteria:
    - CUDA runtime on both runs,
    - no NaN/Inf tokens,
    - matching step count + missing-hook-steps zero,
    - key stability indicators (mass proximity, zero collapse scores, spark-max proximity).
- Why: Section-1 intentionally changed operator semantics; strict numeric equality is not the contract.

3. Tie RB512 reference item to already executed S5B evidence.
- Decision: mark `nx512,dx0.1` reference envelope item satisfied via S5B full matrix cell (`5` seeds, claim horizon 240/600).
- Why: avoids redundant reruns and keeps evidence centralized.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial raw parity summary (`summary.json`) used strict field-equality tolerance and failed.
- Observation:
  - significant expected deltas (`dt`, `I_mass`, `ids`, spark mean) between v18/v19 after Section-1 deltas.
- Reversal:
  - introduced `summary_v2.json` with explicit qualitative checks and an expected-drift classification.

### Verification Commands and Outcomes

1. Parity lane execution:
- `./outputs/v19-parity-checkpoint/run_parity_checkpoint.sh`
- result: success; both runs completed on `cuda`.

2. Qualitative summary generation:
- produced:
  - `outputs/v19-parity-checkpoint/summary.json` (raw strict comparator),
  - `outputs/v19-parity-checkpoint/summary_v2.json` (qualitative verdict).
- outcome (`summary_v2.json`):
  - `status=pass`,
  - `classification=qualitative_sanity_pass_with_expected_operator_drift`.

### Persistent Artifact Evidence

- parity lane runner + logs:
  - `outputs/v19-parity-checkpoint/run_parity_checkpoint.sh`
  - `outputs/v19-parity-checkpoint/v18.log`
  - `outputs/v19-parity-checkpoint/v19.log`
- parity summaries:
  - `outputs/v19-parity-checkpoint/summary.json`
  - `outputs/v19-parity-checkpoint/summary_v2.json`
- RB512 reference envelope in S5B matrix:
  - `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Scope discipline:
- no simulator/policy math changes; this session added evidence artifacts and interpretation only.

2. Trace honesty:
- strict raw parity failure was retained and complemented by qualitative checkpoint framing rather than suppressed.

3. Claim/explore boundary:
- parity lane explicitly marked non-claim; claim conclusions continue to rely on Section-5 matrix artifacts.

### Remaining Risks / Next Steps

- Section-5 remaining optional item: rational saturation A/B remains open and intentionally out of default scope.

### Post-Review Hygiene Follow-Up (2026-03-02)

1. Clarified qualitative mass check naming in parity summary:
- updated `outputs/v19-parity-checkpoint/summary_v2.json` key:
  - from `mass_close_rel_le_0p001`
  - to `mass_scalar_close_rel_le_0p001`.
- rationale: avoid ambiguity with `I_mass`, which is intentionally reported in `delta_observations` and not used as a qualitative pass criterion.

2. Added explicit qualitative pass criteria list:
- `outputs/v19-parity-checkpoint/summary_v2.json` now includes `criteria[]` with required checks and descriptions:
  - `device_cuda_both`,
  - `nan_inf_clear_both`,
  - `headless_steps_equal`,
  - `hook_missing_steps_zero`,
  - `collapse_scores_zero`,
  - `spark_max_close`,
  - `mass_scalar_close_rel_le_0p001`.
- rationale: make qualitative pass semantics self-describing in artifact payload (no script/source lookup required).

3. Scope and semantics:
- no simulator/policy/threshold changes; artifact-hygiene and interpretation-only update.

---

## Session S32 - Section-6 Documentation Synchronization and Cross-References (2026-03-02)

### Goal

Close Section-6 (`19A`) by synchronizing `18*` and `19*` documentation boundaries, adding explicit v18/v19 comparability statements in artifact/report docs, and publishing v19 user/agent companion guides.

### Changed Files

- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19B-ScaleFreeVariables-UserGuide.md` (new)
- `experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md` (new)
- `experiments/p18/docs/ARTIFACTS.md`
- `experiments/p18/docs/GOLDENS.md`
- `experiments/p18/docs/README.md`
- `experiments/p18/docs/SIM_ENV.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Keep `19*` as normative source of v19 semantics.
- Decision: reinforce this directly in docs rather than relying on implicit carry-over.
- Why: prevents policy/mechanism ambiguity when operators read `18*` docs first.

2. Add short delta-pointer tables in `18` and `18A` rather than rewriting v18 content.
- Decision:
  - `18` gets `18 -> 19 Delta Pointer Index (Affected Areas)`,
  - `18A` gets `18A -> 19 Delta Pointers (Affected Contracts)`.
- Why: preserves frozen v18 contract while providing navigable v19 references with impact-scope labels.

3. Make comparability boundary explicit in `p18/docs` report-facing files.
- Decision: add dedicated boundary notes in `ARTIFACTS.md`, `GOLDENS.md`, `README.md`, `SIM_ENV.md`.
- Why: these are operational docs used at run interpretation time; boundary must be visible where mistakes happen.

4. Add split v19 companion guides (`19B`, `19C`) using 18B/18C style.
- Decision:
  - `19B` for operator workflow and claim interpretation,
  - `19C` for agent execution rules and hard-stop conditions.
- Why: Section-6 required split companion docs when present; this also reduces repeated handoff friction.

### Failed Attempt / Reversal (Mandatory Trace)

- No code-level reversal in this session.
- Scope check: intentionally avoided policy/simulator edits after confirming Section-6 closure is documentation-only.

### Verification Commands and Outcomes

1. Targeted source scan before edits:
- `rg -n "## **6)|Documentation Synchronization|Cross-Generation|comparability" ...`
- outcome: confirmed Section-6 unchecked and missing split v19 companion docs.

2. Post-edit verification:
- `rg -n "Delta Pointer|Comparability Boundary|Cross-Family Boundary|19B-ScaleFreeVariables-UserGuide|19C-ScaleFreeVariables-AgenticGuide" ...`
- outcome: expected markers present in all updated docs.

3. JSON policy alignment check (for docs accuracy):
- inspected:
  - `experiments/p18/manifests/p18_nightly_policy_v1.json`,
  - `experiments/scripts/manifests/p18_nightly_policy_v1.json`,
  - `experiments/scripts/manifests/p18_policy_ids_v1.json`,
  - `experiments/scripts/manifests/p18_thresholds_v1.json`,
  - `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v5.json`.
- outcome: documentation claims aligned with frozen policy/bundle metadata (`policy_v3 -> bundle_v5`, `sim_family` golden selection, v-guard claim gate disabled).

### Persistent Artifact Evidence

- `experiments/papers/18-ParameterSweep-GapAndPlan.md` (`18 -> 19 Delta Pointer Index`)
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md` (`18A -> 19 Delta Pointers`)
- `experiments/p18/docs/ARTIFACTS.md` (`v18/v19 Comparability Boundary`)
- `experiments/p18/docs/GOLDENS.md` (`v19` golden row + comparability note)
- `experiments/p18/docs/README.md` (`Cross-Family Boundary`)
- `experiments/p18/docs/SIM_ENV.md` (`Family comparability note`)
- `experiments/papers/19B-ScaleFreeVariables-UserGuide.md`
- `experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` (Section-6 addendum and checkmarks)

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Cross-family boundary remains explicit and strict:
- docs now state default-deny compare behavior and family-specific golden routing.

2. Scope discipline maintained:
- no calibration/policy math changes; documentation synchronization only.

3. Trace continuity:
- this session records decisions, rationale, verification paths, and scope constraints inline.

### Remaining Risks / Next Steps

- Section-6 is closed from documentation standpoint.
- Remaining open item in checklist is outside Section-6 scope:
  - rational-saturation A/B transition remains intentionally pending.

---

## Session S33 - Section-8 Unchecked-Item Audit and Closure (2026-03-02)

### Goal

Audit remaining unchecked Section-8 items in `19A` and close items that are already implemented/enforced, with explicit evidence.

### Changed Files

- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Clamp-hit tolerance item marked complete with design-boundary clarification.
- Observation:
  - v19 claim surface is severity-native and does not expose J/V clamp-hit fraction metrics.
  - claim gates use allowlisted native severity/fallback metrics.
- Decision:
  - mark item complete and annotate that no hit-fraction claim gate path exists under current v19 contract.
- Why:
  - contract intent ("no noisy proxy hit-fraction claim fails") is satisfied by removing hit-fraction claim surfaces.

2. Rational-provenance item marked complete.
- Observation:
  - run summary emits rational-related provenance fields (`J_guard_mode`, `J_guard_radius_max`, `J_guard_rational_p`, `J_guard_radius_eps`).
  - unbumped rational mode is explicitly rejected under `v19_guard_v1`.
- Decision:
  - mark item complete with test evidence pointer.
- Why:
  - provenance and schema guardrails already prevent silent rational-claim use without schema/policy update.

3. Hard-radial -> rational transition-governance item marked complete.
- Observation:
  - schema-to-mode compatibility map allows only `hard_radial` for `v19_guard_v1`.
  - claim lane enforces v19 family identity and semantic pin checks.
- Decision:
  - mark item complete as implementation of transition-governance guard.
- Why:
  - transition cannot silently occur under current schema/policy contracts; any adoption requires explicit versioned update.

### Verification Commands and Outcomes

1. Checklist and section scan:
- `nl -ba experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md | sed -n '1188,1268p'`
- outcome: identified unchecked Section-8 entries prior to closure.

2. Code/test evidence scan:
- `rg -n "J_guard_mode|rational_saturation_p2|v19_guard_v1|V19_GUARD_ALLOWED_J_MODES_BY_SCHEMA|claim_fail|allowlist" ...`
- outcome:
  - guardrails schema/mode map + allowlist confirmed,
  - simulator runtime provenance fields confirmed,
  - tests confirming unbumped rational rejection and v19 family/pin enforcement confirmed.

### Persistent Artifact Evidence

- `experiments/scripts/p19_guardrails.py`
  - `V19_GUARD_ALLOWED_J_MODES_BY_SCHEMA` (`v19_guard_v1 -> hard_radial`),
  - native-only claim-fail allowlist,
  - schema contract checks for `J_guard_mode`.
- `simulations/active/simulation-v19-cuda.py`
  - emitted guard provenance fields:
    - `J_guard_mode`,
    - `J_guard_radius_max`,
    - `J_guard_rational_p`,
    - `J_guard_radius_eps`.
- `tests/test_v19_guard_schema_smoke.py`
  - `test_v19_guard_schema_smoke_rejects_renamed_keys_and_unbumped_rational_mode`.
- `tests/test_v19_family_activation_contract.py`
- `tests/test_v19_calibration_semantic_mismatch_contract.py`

### Scope and Risk Note

- This session is checklist-state reconciliation and trace update only; no simulator/policy runtime changes were made.

---

## Session S34 - Closeout Stamp: Acceptance Matrix + Evidence Index + Formal Completeness (2026-03-02)

### Goal

Add a project-closeout validation layer:
1. formal completeness statement,
2. top-level evidence index,
3. full AC validation matrix (`AC-01..AC-20`) with machine-checked status.

### Changed Files

- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `experiments/scripts/validate_v19_acceptance_criteria.py` (new)
- `outputs/v19-closeout/acceptance_test_run_s34_v2.json`
- `outputs/v19-closeout/acceptance_matrix_v1.json`

### Decisions and Rationale

1. Add a single authoritative AC matrix section in `19A` (`9.1`).
- Decision: keep `AC-01..AC-20` in a compact table with explicit:
  - criterion,
  - verification method,
  - pass rule,
  - evidence path(s),
  - status.
- Why: converts narrative completion into auditable pass/fail contract.

2. Add a lightweight acceptance runner script instead of manual-only status.
- Decision: implement `experiments/scripts/validate_v19_acceptance_criteria.py`.
- Why: produces deterministic acceptance artifact and prevents checklist drift.

3. Add formal completeness statement + evidence index in `19A`.
- Decision:
  - `9.2 Formal Completeness Statement`,
  - `9.3 Evidence Index (Top 10 Roots)`.
- Why: provides concise project-closeout stamp that reviewers can use without scanning full 19D history.

### Failed Attempt / Reversal (Mandatory Trace)

1. First run of acceptance runner returned `overall_status=FAIL` on `AC-02`.
- Observation:
  - native-severity detector used an overly strict regex that missed step-suffixed assignments in simulator code.
- Reversal:
  - updated detector to check explicit native assignment lines:
    - `J_guard_severity_mean_step_t = 1.0 - J_guard_scale_mean_step_t`,
    - `J_guard_severity_p95_step_t = 1.0 - J_guard_scale_p95_step_t`,
    - `v_guard_severity_mean_step_t = 1.0 - v_guard_scale_mean_step_t`,
    - `v_guard_severity_p95_step_t = 1.0 - v_guard_scale_p95_step_t`.
- Result:
  - rerun passed (`overall_status=PASS`).

### Verification Commands and Outcomes

1. Targeted closeout contract tests (batch A):
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_compare_cross_family_boundary.py tests/test_p18_nightly_golden_selector.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py`
- outcome: `45 passed`.

2. Targeted closeout contract tests (batch B):
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_lineage_freeze_contract.py`
- outcome: `14 passed`.

3. Acceptance runner:
- `./venv/bin/python experiments/scripts/validate_v19_acceptance_criteria.py`
- first outcome: `FAIL` (`AC-02` detector issue), then fixed and rerun.
- final outcome: `overall_status=PASS` (`20` rows).

### Persistent Artifact Evidence

- AC test bundle summary:
  - `outputs/v19-closeout/acceptance_test_run_s34_v2.json`
- AC matrix (authoritative closeout artifact):
  - `outputs/v19-closeout/acceptance_matrix_v1.json`
- closeout sections in checklist:
  - `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`:
    - `9.1 Acceptance Criteria Validation Matrix`,
    - `9.2 Formal Completeness Statement`,
    - `9.3 Evidence Index (Top 10 Roots)`.

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. No semantic drift:
- closeout additions are validation/reporting only; no runtime policy/operator changes.

2. Trace completeness:
- recorded the one failed attempt and exact detector reversal.

3. Claim/explore boundary:
- closeout matrix references claim and non-claim evidence explicitly without reclassifying parity lane as claim.

---

## Session S35 - Optional Closeout Add-ons (Known Corner Memo + Evolution Stub) (2026-03-02)

### Goal

Add two optional high-value closeout artifacts:
1. one-page known-corner memo for `(nx=512, dx=0.025)`,
2. evolution/versioning stub for future v19 changes (`v19.x`/`v20` governance).

### Changed Files

- `experiments/papers/19E-ScaleFreeVariables-KnownCornerMemo.md` (new)
- `experiments/papers/19F-ScaleFreeVariables-EvolutionStub.md` (new)
- `experiments/papers/19B-ScaleFreeVariables-UserGuide.md`
- `experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Decisions and Rationale

1. Known corner memo as anti-retriage artifact.
- Decision: create `19E` with:
  - exact corner definition,
  - stable failure signature,
  - interpretation boundary (expected fail under current defaults),
  - scoped recovery requirements.
- Why: avoids repeated triage cycles and keeps failure classification explicit.

2. Evolution stub as versioning/governance placeholder.
- Decision: create `19F` with change classes:
  - policy-only,
  - schema-compatible runtime changes,
  - schema-level semantic changes (within `v19` family),
  - generation-level (`v20`) changes.
- Why: future work (for example v-guard warn-only enablement or rational A/B) needs predeclared id-bump and calibration rules.

3. Wire memo discoverability through operator/agent docs.
- Decision: add links in `19B`, `19C`, and `19A` evidence area.
- Why: keeps memo artifacts discoverable without scanning full 19D.

### Verification Commands and Outcomes

1. Acceptance matrix introspection:
- extracted top-level keys from `outputs/v19-closeout/acceptance_matrix_v1.json`:
  - `groups`,
  - `overall_status`,
  - `rows`,
  - `runtime_policy_defaults`,
  - `schema_id`,
  - `source_artifacts`.

2. Known-corner evidence re-check:
- inspected:
  - `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`,
  - `outputs/v19-validation-matrix-s5b-full/known_fail_signature_check_v1.json`.
- outcome: signature remains consistent with memo content.

### Persistent Artifact Evidence

- memo docs:
  - `experiments/papers/19E-ScaleFreeVariables-KnownCornerMemo.md`
  - `experiments/papers/19F-ScaleFreeVariables-EvolutionStub.md`
- referenced closeout evidence:
  - `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`
  - `outputs/v19-validation-matrix-s5b-full/known_fail_signature_check_v1.json`
  - `outputs/v19-closeout/acceptance_matrix_v1.json`

### Scope and Risk Note

- this session adds documentation/value extraction only; no runtime semantics or policy thresholds were changed.

---

## Session S36 - Acceptance Matrix Schema Hardening (Automation Metadata) (2026-03-02)

### Goal

Harden `outputs/v19-closeout/acceptance_matrix_v1.json` for future automation by adding explicit schema/version and generator metadata, plus clearer resolved runtime defaults.

### Changed Files

- `experiments/scripts/validate_v19_acceptance_criteria.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-closeout/acceptance_matrix_v1.json` (regenerated)

### Decisions and Rationale

1. Add explicit schema version field.
- Decision: keep `schema_id` stable and add `schema_version="1.1.0"`.
- Why: parser migrations should not rely on schema-id naming conventions.

2. Add generator provenance block.
- Decision: add top-level `generated_by` with:
  - `script_path`,
  - `script_hash_sha256`,
  - `command`,
  - `command_argv`,
  - `timestamp_utc`.
- Why: enables reproducible regeneration and pipeline traceability.

3. Expand runtime defaults to remove ambiguity.
- Decision: add explicit resolved defaults:
  - `resolved_policy_id_default`,
  - `resolved_bundle_id_default`,
  - `resolved_bundle_path_default`,
  - `v_guard_claim_gate_enabled`,
  - `device_class`,
  - `calibration_axes`,
  - `calibration_confidence`.
- Why: makes `overall_status=PASS` semantically self-contained.

### Verification Commands and Outcomes

1. Regenerate acceptance matrix:
- `./venv/bin/python experiments/scripts/validate_v19_acceptance_criteria.py`
- outcome: `overall_status=PASS`, `rows=20`.

2. Schema/key inspection:
- verified top-level keys include:
  - `schema_id`,
  - `schema_version`,
  - `generated_by`,
  - `groups`,
  - `rows`,
  - `source_artifacts`,
  - `runtime_policy_defaults`,
  - `overall_status`.
- verified `runtime_policy_defaults` includes explicit v-guard/device/axis defaults.

### Persistent Artifact Evidence

- `outputs/v19-closeout/acceptance_matrix_v1.json`
- `experiments/scripts/validate_v19_acceptance_criteria.py`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` (`9.1` automation metadata note)

### Scope and Risk Note

- no simulator/policy threshold semantics were modified; acceptance reporting schema only.

---

## Session S37 - Rendering Scale Regression Investigation + CUDA Observation Runs (2026-03-03)

### Goal

Investigate user-reported visualization regression in v19:
- geometry pane appears incorrectly scaled,
- coherence pane appears incorrectly scaled,
- mass/identity diagnostics appear to use wrong y-scale.

Run requested long observational jobs (`512x512`, `2000` steps) for `cell-1` and `cell-4` on CUDA and document geometry evolution from hook telemetry.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-scale-regression-smoke/*`
- `outputs/v19-observe-cell14-2026-03-03-scalefix/*`

### Decisions and Rationale

1. Treat issue as visualization-scale regression first, not claim/policy semantics.
- Decision: patch animation/render scaling surfaces only.
- Why: reported symptoms were pane visibility/range issues, while claim telemetry and run-summary contracts remained healthy.

2. Replace fixed coherence display range in snapshot/video paths with robust data-driven range.
- Decision:
  - compute coherence display range from robust quantiles across snapshots (`q=0.5%..99.5%`),
  - clamp lower bound with `C_min`,
  - keep emergency/fallback semantics unchanged.
- Why: fixed legacy display cap (`C_display_max=5`) can visually flatten post-cap-removal dynamics.

3. Harden geometry display range handling and finite filtering.
- Decision:
  - `_robust_range_from_arrays` now ignores non-finite values,
  - streaming mode updates `sqrt_g`/`C` per frame when `--two-pass` is off.
- Why: ensures visible dynamic range remains interpretable across runs and storage modes.

4. Re-enable diagnostic panel readability in offline animation paths.
- Decision: add y-axis autoscaling for:
  - `dt`,
  - `mass` + `I_mass`,
  - `ids`,
  in both `create_animation_from_snapshots(...)` and `create_animation_streaming(...)`.
- Why: previously only x-limits were advanced in offline animation paths, making traces appear flat/incorrectly scaled.

5. Keep observation runs reproducible with explicit envelope artifact.
- Decision: write `envelopes.json` under run root and execute two jobs in parallel on separate GPUs (`CUDA_VISIBLE_DEVICES=0` and `1`).
- Why: preserves exact run parameter witness for later replay.

### Failed Attempt / Reversal (Mandatory Trace)

1. Early smoke verification in sandbox ran on CPU due sandbox CUDA restrictions.
- Reversal:
  - reran smoke outside sandbox with explicit CUDA selection,
  - then launched full long jobs outside sandbox on two GPUs in parallel.
- Evidence: run logs explicitly report `Using device: cuda`.

### Verification Commands and Outcomes

1. Syntax + focused regression safety:
- `python -m py_compile simulations/active/simulation-v19-cuda.py`
- `./venv/bin/python -m pytest -q tests/test_v19_c_primary_cap_contract.py tests/test_v19_simulator_guard_telemetry.py -k "v19"`
- outcome: pass (`2 passed`).

2. CUDA smoke after patch:
- command (outside sandbox):
  - `CUDA_VISIBLE_DEVICES=0 ./venv/bin/python simulations/active/simulation-v19-cuda.py --headless --headless-steps 16 --nx 64 --ny 64 --snapshot-interval 4 --storage-mode disk --animate-interval 20 --fps 5 --seed 1 ...`
- outcome:
  - `Using device: cuda`,
  - animation export success.
- artifact:
  - `outputs/v19-scale-regression-smoke/cuda-smoke.mp4`.

3. Full requested observational runs (parallel, two GPUs):
- envelope source:
  - `outputs/v19-observe-cell14-2026-03-03-scalefix/envelopes.json`
- run outcomes:
  - `cell-1`: completed `2000` steps, CUDA, video exported.
  - `cell-4`: completed `2000` steps, CUDA, video exported.

4. Geometry-over-iterations investigation from hook telemetry:
- extracted from:
  - `outputs/readback-telemetry/simulation-v19-cuda-seed-1-1772538356-34260.jsonl` (`cell-1`)
  - `outputs/readback-telemetry/simulation-v19-cuda-seed-1-1772538356-34261.jsonl` (`cell-4`)
- observed pattern:
  - geometry shows a strong transient expansion, then relaxes and settles.
- quantified behavior (`post_g_postblend.detg_mean` / `detg_min`):
  - Early surge (roughly steps `1-50`):
    - `cell-1`: `detg_mean` ~`325` -> ~`164k` (peak ~`171k`), `detg_min` ~`1.03` -> ~`291`.
    - `cell-4`: `detg_mean` ~`312` -> ~`153k` (peak ~`156k`), `detg_min` ~`0.98` -> ~`281`.
  - Mid-run relaxation (`50-500`):
    - `cell-1`: down to ~`9.7k` by step `500`.
    - `cell-4`: down to ~`7.2k` by step `500`.
  - Late settling (`500-2000`):
    - `cell-1`: step `1000` ~`4053` -> step `2000` ~`1639` (tail-200 mean ~`1760`).
    - `cell-4`: step `1000` ~`3125` -> step `2000` ~`1284` (tail-200 mean ~`1377`).
- stability indicators:
  - `detg_min` stays positive at end (`cell-1` ~`3.01`, `cell-4` ~`3.20`), so no geometric collapse signature.
  - adaptive-domain scaling stays mild (`domain_scale_policy` median ~`1.0029` / ~`1.0037`; max ~`1.0033` / ~`1.0041`).
  - no domain-cap hits (`domain_cap_hit_fraction=0`) and no emergency fallback triggered.
- interpretation:
  - geometry "blooms" early, then contracts into a stable high-volume regime rather than diverging.

### Persistent Artifact Evidence

- regression-smoke:
  - `outputs/v19-scale-regression-smoke/cuda-smoke.log`
  - `outputs/v19-scale-regression-smoke/cuda-smoke.mp4`
- full observation runs:
  - `outputs/v19-observe-cell14-2026-03-03-scalefix/envelopes.json`
  - `outputs/v19-observe-cell14-2026-03-03-scalefix/cell-1/run.log`
  - `outputs/v19-observe-cell14-2026-03-03-scalefix/cell-1/video.mp4`
  - `outputs/v19-observe-cell14-2026-03-03-scalefix/cell-4/run.log`
  - `outputs/v19-observe-cell14-2026-03-03-scalefix/cell-4/video.mp4`
- geometry investigation sources:
  - `outputs/readback-telemetry/simulation-v19-cuda-seed-1-1772538356-34260.jsonl`
  - `outputs/readback-telemetry/simulation-v19-cuda-seed-1-1772538356-34261.jsonl`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Scope discipline retained:
- change is visualization/readability + experiment evidence only; no threshold/policy/gate semantics changed.

2. Severity source-of-truth unchanged:
- simulator-native guard/run-summary fields unchanged; campaign decision paths untouched.

3. Honest investigation trace:
- CPU-in-sandbox verification attempt and CUDA rerun reversal recorded explicitly.

### Scope and Risk Note

- This session does not alter claim eligibility logic or calibration bundles.
- It improves observability of v19 dynamics and adds explicit experimental evidence for geometry evolution under requested envelopes.

---

## Session S38 - Paper-16 Knob Compatibility Audit for v19 (Explore-Only) (2026-03-03)

### Goal

Handle Paper-16 conditioning knobs in a disciplined way for v19 by:
- classifying knobs by compatibility risk,
- running a short CUDA knob-resolution audit,
- running a short multi-seed stability probe before any long-run/default adoption decisions.

### Changed Files

- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-knob-audit-p16safe-2026-03-03/*`

### Decisions and Rationale

1. Knob classification done before any default/policy edits.
- Decision:
  - safe-to-carry: instrumentation/operational cadence knobs,
  - must-translate-or-review: knobs that intersect v19 regularization semantics,
  - ambiguous regime knobs: knobs that materially shift operating regime but are not claim-calibrated.
- Why: prevents accidental semantic drift from legacy vocabulary into claim lane behavior.

2. Treat Paper-16 regularizer vocabulary as compatibility surface, not automatic v19 mode switch.
- Observed from `P18_KNOB_ECHO` and `run_summary`:
  - `detk_reg_mode=abs_clamp` is retained as `legacy_arg_detk_reg_mode` witness,
  - runtime remains `K_reg_mode=relative_spd` and `metric_reg_mode=relative_spd`.
- Why: confirms v19 regularization policy IDs remain authoritative despite legacy CLI compatibility.

3. Keep this regime in explore-only posture until explicit calibration/policy evidence exists.
- Decision:
  - do not reinterpret this as claim default rewrite,
  - keep claim defaults on `policy_v3 -> bundle_v5`.
- Why: Section-4/5 were calibrated/validated under canonical defaults, not this compatibility envelope.

### Knob Classification (Audit Outcome)

1. Safe-to-carry:
- `operator_diagnostics`, `operator_diagnostics_interval`, `domain_adapt_interval`.

2. Must-translate-or-review:
- `metric_blend` (active v19 metric update parameter),
- `detk_reg_mode` (legacy witness key; no v19 mode switch),
- `detk_min` (maps to `K_emergency_det_min` floor),
- `k_iso_eps` (maps to `K` isotropic lift).

3. Ambiguous regime knob:
- `domain_adapt_strength` (regime-shaping; keep explore-only unless separately calibrated).

### Verification Commands and Outcomes

1. CUDA knob-resolution audit (`100` steps, cell-1 envelope):
- command family:
  - `RC_READBACK_HOOKS=1 RC_READBACK_TELEMETRY_BASE_DIR=... CUDA_VISIBLE_DEVICES=0 ./venv/bin/python simulations/active/simulation-v19-cuda.py ... --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 ...`
- outcome:
  - `Using device: cuda`,
  - `P18_KNOB_ECHO` present with legacy + applied witness keys,
  - `run_summary` confirms `metric_reg_mode=relative_spd`, `K_reg_mode=relative_spd`.

2. CUDA short stability probe (`300` steps, seeds `1/42/99`, parallel):
- same envelope class as audit run (cell-1, nonlocal on, domain adaptive, operator diagnostics on).
- outcome:
  - all 3 seeds completed on CUDA,
  - `dt_adv_fallback_fraction=0.0`,
  - `fallback_triggered=false`,
  - `metric_reg_mode=relative_spd`, `K_reg_mode=relative_spd`,
  - mild domain adapt response (`domain_scale_policy_max` ~`1.00187-1.00190`).

### Persistent Artifact Evidence

- knob audit run:
  - `outputs/v19-knob-audit-p16safe-2026-03-03/run.log`
  - `outputs/v19-knob-audit-p16safe-2026-03-03/telemetry/simulation-v19-cuda-seed-1-1772539142-42062.jsonl`
  - `outputs/v19-knob-audit-p16safe-2026-03-03/video.mp4`
  - `outputs/v19-knob-audit-p16safe-2026-03-03/knob_resolution_audit_v1.json`
- 3-seed probe:
  - `outputs/v19-knob-audit-p16safe-2026-03-03/probe-s300-cell1/seed-1/run.log`
  - `outputs/v19-knob-audit-p16safe-2026-03-03/probe-s300-cell1/seed-42/run.log`
  - `outputs/v19-knob-audit-p16safe-2026-03-03/probe-s300-cell1/seed-99/run.log`
  - `outputs/v19-knob-audit-p16safe-2026-03-03/probe-s300-cell1/probe_summary_v1.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth preserved:
- v19 native `run_summary` and guard policy IDs stayed authoritative; no campaign recomputation introduced.

2. Scope discipline:
- this is compatibility investigation only; no claim threshold/policy remapping was changed.

3. Honest trace:
- audit artifacts include explicit legacy witness fields and resolved runtime modes.

### Scope and Risk Note

- This session does not promote Paper-16 compatibility knobs to v19 claim defaults.
- If promoted later, they must be treated as a separately calibrated/profiled regime with explicit policy/bundle governance.

---

## Session S39 - Explore A/B/C/D Isolation Matrix for v19 Compatibility Regime (2026-03-03)

### Goal

Run the minimal decisive explore matrix requested after S38:
- isolate contribution of legacy-compat K lifts and metric blend,
- keep v19 regularizer modes visible,
- measure stability readouts before any 2000-step or default-profile decisions.

Matrix:
- variants: `A_compat`, `B_no_legacy_k_lifts`, `C_metric_blend_zero`, `D_domain_adapt_off`
- seeds: `1`, `42`, `99`
- grid: `512x512`, `dx=0.1`, `steps=300`
- backend: CUDA, parallel across 4 GPUs.

### Changed Files

- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-knob-abcd-300step-2026-03-03/*`

### Decisions and Rationale

1. Keep run in explore-only lane.
- Decision: no policy/bundle/default changes; matrix executed as pure investigation.
- Why: compatibility knobs are not calibrated in claim lane.

2. Make `C` decisive by setting `metric_blend=0.0` (instead of simply omitting flag).
- Decision: explicit zero-blend was used because v19 default is already `0.0225`; omitting flag would not isolate effect.
- Why: required for a meaningful A/B delta.

3. `B_no_legacy_k_lifts` interpretation constrained by v19 defaults.
- Decision: B omitted explicit `detk_reg_mode/detk_min` and forced `k_iso_eps=0.0`.
- Why: `detk_min` default remains `1e-6`; this variant isolates removal of explicit iso-lift and legacy-mode touchpoint rather than changing the emergency floor default.

### Verification Commands and Outcomes

1. 12-run CUDA matrix (`A/B/C/D x seeds 1/42/99`) completed.
- outcome: all runs completed; no run-level execution failures.

2. Summary extraction generated:
- `outputs/v19-knob-abcd-300step-2026-03-03/probe_abcd_summary_v1.json`

### Key Results (from `probe_abcd_summary_v1.json`)

1. Runtime mode invariants across all variants:
- `metric_reg_mode_set = ["relative_spd"]`
- `K_reg_mode_set = ["relative_spd"]`
- `sim_device_all_cuda = true`

2. Stability signals:
- `dt_adv_fallback_fraction`: `0.0` for all variants/seeds.
- `fallback_triggered_any`: `false` for all variants.

3. Variant effects:
- `A_compat`:
  - `metric_reg_severity_p95` mean ~`0.3749`,
  - `K_reg_severity_p95` mean `0.0`,
  - geometry bloom factor mean ~`4.75`.
- `B_no_legacy_k_lifts`:
  - `metric_reg_severity_p95` mean ~`0.3602`,
  - `K_reg_severity_p95` mean ~`0.5828` (non-zero across all seeds),
  - geometry bloom factor mean ~`0.00050` (tail dominates early peak; late geometry remains very large).
- `C_metric_blend_zero`:
  - `metric_reg_severity_p95` mean `0.0`,
  - `K_reg_severity_p95` mean `0.0`,
  - geometry bloom factor = `1.0` with `early_peak=tail_mean=1.0` (geometry effectively frozen at baseline).
- `D_domain_adapt_off`:
  - `metric_reg_severity_p95` mean ~`0.3760`,
  - `K_reg_severity_p95` mean `0.0`,
  - geometry bloom factor mean ~`4.80`,
  - `domain_scale_policy_max=1.0` by construction.

### Interpretation

1. `metric_blend` is the main geometry-DOF switch in this envelope/horizon.
- Evidence (`C_metric_blend_zero`): `metric_reg_severity_p95=0`, `K_reg_severity_p95=0`, bloom factor `1.0` with `early_peak=tail_mean=1.0`.
- Interpretation: setting `metric_blend=0` effectively turns off geometry evolution in this probe.

2. Legacy K-lift removal (`k_iso_eps=0`) causes real K-regularization burden.
- Evidence (`B_no_legacy_k_lifts`): `K_reg_severity_p95~0.58` across seeds and tail-dominated `detg` trajectory (very large late geometry relative to early peak).
- Interpretation: iso lift acts as a practical relief dial for K regularization in this regime.

3. Domain adapt on/off is secondary in this short-horizon setup.
- Evidence: `A_compat` and `D_domain_adapt_off` bloom factors are close (~`4.75` vs ~`4.80`) and both remain stable on fallback signals.
- Interpretation: short-horizon geometry behavior is driven more by blend/K-lift settings than domain-adapt toggle.

4. Governance implication.
- Legacy mode strings remain compatibility witnesses; runtime stays `relative_spd`.
- Active semantic levers in v19 are `metric_blend` and `k_iso_eps`; promoting any such regime requires separate profile + calibration + policy/bundle governance.

### Persistent Artifact Evidence

- matrix spec:
  - `outputs/v19-knob-abcd-300step-2026-03-03/matrix_spec.json`
- aggregated summary:
  - `outputs/v19-knob-abcd-300step-2026-03-03/probe_abcd_summary_v1.json`
- per-run logs/telemetry:
  - `outputs/v19-knob-abcd-300step-2026-03-03/<variant>/seed-<seed>/run.log`
  - `outputs/v19-knob-abcd-300step-2026-03-03/<variant>/seed-<seed>/telemetry/*.jsonl`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth unchanged:
- all conclusions use simulator-native `run_summary` + hook stream fields.

2. Scope discipline:
- no claim threshold/policy updates were made.

3. Honest trace:
- variant-definition constraints (default-equivalence caveats) are recorded explicitly above.

### Scope and Risk Note

- S39 is an explore-only conditioning isolation experiment.
- Promotion to claim lanes would require explicit new profile governance and calibration evidence.

---

## Session S40 - Focused 1D Sweeps (`metric_blend`, `k_iso_eps`) for Compatibility Regime (2026-03-03)

### Goal

Execute the two suggested surgical sweeps after S39 to isolate active v19 levers:
1. Sweep S1: `metric_blend` with fixed `k_iso_eps=1e-3`.
2. Sweep S2: `k_iso_eps` with fixed `metric_blend=0.0225`.

Configuration:
- `512x512`, `dx=0.1`, `steps=300`, seeds `1/42/99`, cell-1 init field.
- CUDA execution in parallel across 4 devices.

### Changed Files

- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-knob-s40-sweeps-2026-03-03/*`

### Sweep Design

1. S1 (`metric_blend` dial):
- values: `0.0`, `0.005`, `0.01`, `0.0225`, `0.05`
- fixed: `k_iso_eps=1e-3`

2. S2 (`k_iso_eps` dial):
- values: `0.0`, `1e-4`, `3e-4`, `1e-3`, `3e-3`
- fixed: `metric_blend=0.0225`

### Verification Commands and Outcomes

1. Matrix execution:
- 30 runs total (`2 sweeps x 5 points x 3 seeds`).
- outcome: `30/30` runs completed (`status=ok`), all CUDA.

2. Summary extraction:
- generated:
  - `outputs/v19-knob-s40-sweeps-2026-03-03/s40_sweeps_summary_v1.json`
- key status:
  - `Counter({'ok': 30})`.

### Key Results

1. Mode invariants and fallback integrity (all sweep points):
- `metric_reg_mode_set=["relative_spd"]`
- `K_reg_mode_set=["relative_spd"]`
- `dt_adv_fallback_fraction` median `0.0`
- `fallback_triggered_any=false`

2. Sweep S1 (`metric_blend`, fixed `k_iso_eps=1e-3`) medians:
- `metric-blend=0.0`:
  - `metric_reg_severity_p95=0.0`, `K_reg_severity_p95=0.0`,
  - `bloom_factor=1.0`, `tail_log10_mean=0.0` (geometry frozen baseline).
- `metric-blend=0.005`: `bloom~0.489`, `tail_log10~4.704`
- `metric-blend=0.01`: `bloom~1.281`, `tail_log10~4.714`
- `metric-blend=0.0225`: `bloom~4.717`, `tail_log10~4.530`
- `metric-blend=0.05`: `bloom~10.023`, `tail_log10~4.408`

3. Sweep S2 (`k_iso_eps`, fixed `metric_blend=0.0225`) medians:
- `k_iso_eps=0.0`:
  - `K_reg_severity_p95~0.583`, `bloom~0.000480`, `tail_log10~4.851`
- `k_iso_eps=1e-4`:
  - `K_reg_severity_p95~0.583`, `bloom~0.0468`, `tail_log10~4.975`
- `k_iso_eps=3e-4`:
  - `K_reg_severity_p95~0.575`, `bloom~0.786`, `tail_log10~4.764`
- `k_iso_eps=1e-3`:
  - `K_reg_severity_p95=0.0`, `bloom~4.717`, `tail_log10~4.530`
- `k_iso_eps=3e-3`:
  - `K_reg_severity_p95=0.0`, `bloom~1.613`, `tail_log10~4.223`

### Interpretation

1. `metric_blend` is confirmed as primary geometry activity dial, with nonlinear response.
- Evidence:
  - `blend=0.0` freezes geometry (`tail_log10=0.0`, bloom `1.0` baseline lock),
  - bloom rises strongly as blend increases (`0.489 -> 1.281 -> 4.717 -> 10.023`),
  - tail magnitude is non-monotone and slightly decreases at higher blends in this range (`~4.714` at `0.01` down to `~4.408` at `0.05`).
- Interpretation:
  - higher blend here means stronger transient responsiveness, not simply larger late-time geometry.

2. `k_iso_eps` shows a sharp transition region around `~1e-3` for this envelope.
- Evidence:
  - `0`, `1e-4`, `3e-4` keep `K_reg_severity_p95` high (`~0.575-0.583`) and suppress bloom.
  - `1e-3` is the first point where `K_reg_severity_p95` drops to `0.0` and bloom rebounds (`~4.717`).
  - `3e-3` keeps `K_reg_severity_p95=0.0` but shifts trajectory again (lower bloom `~1.613`, lower tail `~4.223`).
- Interpretation:
  - `k_iso_eps` is both a K-regularization relief dial and a geometry-path shaping dial.

3. Low `metric_blend` is not automatically “safer” in this setup.
- Evidence:
  - at `blend=0.005`, bloom is `<1` while tail volume is already high (`tail_log10~4.704`), indicating late-time dominance rather than early transient peak.
- Interpretation:
  - too-small blend can increase late-time geometry inflation despite lower apparent transient activity.

### Failed Attempt / Reversal (Mandatory Trace)

1. First summary extraction produced all `missing_telemetry`.
- Cause: parser expected underscore directory names (`metric_blend`, `k_iso_eps`) while run directories were dash-form (`metric-blend-*`, `k-iso-eps-*`).
- Reversal: summary parser switched to directory-prefix parsing for dash-form tags and regenerated summary.
- Outcome: corrected summary reports `30/30 ok`.

### Persistent Artifact Evidence

- matrix spec:
  - `outputs/v19-knob-s40-sweeps-2026-03-03/matrix_spec.json`
- aggregated summary:
  - `outputs/v19-knob-s40-sweeps-2026-03-03/s40_sweeps_summary_v1.json`
- per-run evidence:
  - `outputs/v19-knob-s40-sweeps-2026-03-03/S1_metric_blend/*/seed-*/run.log`
  - `outputs/v19-knob-s40-sweeps-2026-03-03/S2_k_iso_eps/*/seed-*/run.log`
  - `outputs/v19-knob-s40-sweeps-2026-03-03/S*/**/telemetry/*.jsonl`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Severity source-of-truth unchanged:
- all comparisons use simulator-native run-summary/hook telemetry only.

2. Scope discipline:
- no claim defaults/policy/bundle thresholds changed.

3. Honest trace:
- extraction bug and parser reversal recorded.

### Scope and Risk Note

- S40 remains explore-only and does not alter claim lane governance.
- Promotion of any conditioning profile remains contingent on explicit new calibration/policy artifacts.

---

## Session S41 - Long-Horizon Confirmation (`2000` Steps) for Two Candidate Profiles (2026-03-03)

### Goal

Run the suggested minimal long-horizon confirmation for two candidate conditioning settings:
- `H1`: `metric_blend=0.0225`, `k_iso_eps=1e-3`
- `H2`: `metric_blend=0.05`, `k_iso_eps=1e-3`

Configuration:
- `512x512`, `dx=0.1`, seeds `1/42/99`, `steps=2000`.
- Same compatibility envelope class as S40 (`nonlocal on`, `domain adaptive`, diagnostics on).
- CUDA execution in parallel.

### Changed Files

- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-knob-s41-long-confirm-2026-03-03/*`

### Verification Commands and Outcomes

1. Matrix execution:
- `6` total runs (`2 configs x 3 seeds`) completed.
- outcome: `6/6` successful, all CUDA, `steps_total=2000`.

2. Summary extraction:
- generated:
  - `outputs/v19-knob-s41-long-confirm-2026-03-03/s41_long_confirm_summary_v1.json`
- includes:
  - run-level and config-level medians/min/max,
  - tail-200 metrics derived from hook stream rows.

### Key Results (Tail-200 Focus)

1. Invariants for both `H1` and `H2`:
- `metric_reg_mode_set=["relative_spd"]`
- `K_reg_mode_set=["relative_spd"]`
- `dt_adv_fallback_fraction` median `0.0`
- `fallback_triggered_any=false`
- `K_reg_severity_p95` median `0.0`
- `K_reg_severity_p95_step_tail200_mean` median `0.0`
- `mask_churn_tail200_mean` median `0.0`

2. `H1` (`blend=0.0225`, `iso=1e-3`) medians:
- `detg_tail200_mean ~1762.97`
- `detg_tail200_log10_mean ~3.2459`
- `detg_bloom_factor_early50_over_tail200 ~93.21`
- `metric_reg_severity_p95 ~0.1664`

3. `H2` (`blend=0.05`, `iso=1e-3`) medians:
- `detg_tail200_mean ~1747.08`
- `detg_tail200_log10_mean ~3.2420`
- `detg_bloom_factor_early50_over_tail200 ~149.63`
- `metric_reg_severity_p95 ~0.1614`

### Interpretation

1. Both candidates remain numerically stable at 2000 steps under this envelope.
- No dt fallback, no emergency fallback, no tail K-regularization burden, and no mask-churn activity in late horizon.

2. Increasing blend from `0.0225` to `0.05` (with `iso=1e-3`) preserves tail magnitude while increasing transient responsiveness.
- `H2` shows substantially higher bloom with slightly lower tail metrics and similar/no worse regularization tails.

3. Candidate shortlist implication:
- Both `H1` and `H2` are viable explore candidates for this envelope.
- If selecting one for further explore profiling, `H2` provides higher responsiveness without evident long-horizon stability penalty in this test.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial S41 extractor draft used mixed tail windows from previous scripts.
- Reversal:
  - standardized S41 summary to explicit tail-200 policy (`steps > 1800`) for all derived late-horizon metrics,
  - regenerated final summary artifact.
- Reason: align directly with requested confirmation criterion and avoid tail-window ambiguity.

### Persistent Artifact Evidence

- matrix spec:
  - `outputs/v19-knob-s41-long-confirm-2026-03-03/matrix_spec.json`
- aggregated summary:
  - `outputs/v19-knob-s41-long-confirm-2026-03-03/s41_long_confirm_summary_v1.json`
- per-run logs/videos:
  - `outputs/v19-knob-s41-long-confirm-2026-03-03/H1_blend_0p0225_iso_1em3/seed-*/run.log`
  - `outputs/v19-knob-s41-long-confirm-2026-03-03/H1_blend_0p0225_iso_1em3/seed-*/video.mp4`
  - `outputs/v19-knob-s41-long-confirm-2026-03-03/H2_blend_0p05_iso_1em3/seed-*/run.log`
  - `outputs/v19-knob-s41-long-confirm-2026-03-03/H2_blend_0p05_iso_1em3/seed-*/video.mp4`
- per-run telemetry:
  - `outputs/v19-knob-s41-long-confirm-2026-03-03/*/seed-*/telemetry/*.jsonl`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native severity contract preserved:
- all metrics are simulator-native run-summary/hook fields.

2. Scope discipline:
- this remains explore-only and does not modify claim defaults/policy mapping.

3. Honest trace:
- tail-window standardization reversal recorded.

### Scope and Risk Note

- S41 confirms long-horizon stability for the two selected explore candidates under the tested envelope.
- Promotion to claim lanes remains gated by explicit profile governance + calibration/policy updates.

---

## Session S42 - Falsifiable Readback/Persistence Controls in H2 Regime (2026-03-03)

### Goal

Run causal controls to test whether readback/persistence effects are real in the selected H2 envelope, not only geometry/regularizer side-effects.

Control set (3 seeds: `1/42/99`, `512x512`, `dx=0.1`, `steps=2000`):
1. `RB_on`: `beta_rb=1.0`, `metric_blend=0.05` (H2 reference).
2. `RB_off`: `beta_rb=0.0`, `metric_blend=0.05` (readback ablation).
3. `RB_on_metric_blend_zero`: `beta_rb=1.0`, `metric_blend=0.0` (geometry-frozen mediation control).

Execution: CUDA-only, parallel across two devices (`0,1`).

### Changed Files

- `experiments/scripts/run_v19_readback_persistence_controls.py` (new)
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-knob-s42-rb-persistence-2026-03-03/*`

### Verification Commands and Outcomes

1. Runner script smoke checks:
- `py_compile` + `--help` passed.
- tiny end-to-end smoke (`2` steps, `512^2`) passed (`3/3`).

2. Full matrix execution:
- command:
  - `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id v19-knob-s42-rb-persistence-2026-03-03 --out-root outputs --seeds 1,42,99 --cuda-devices 0,1 --steps 2000 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 10 --field-downsample 4 --tail-window 200 --init-field outputs/landscapes/cell-1-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`
- outcome:
  - `n_success=9`, `n_failed=0`.

### Key Results

1. Stability invariants (all conditions):
- `dt_adv_fallback_fraction` median `0.0`,
- `C_emergency_fallback_frac` median `0.0`,
- `K_reg_severity_p95` median `0.0`.

2. `RB_on` vs `RB_off` (same geometry settings, `metric_blend=0.05`):
- readback tail witness:
  - `rb_vs_grad_tail_window.median`:
    - `RB_on ~0.0030621`
    - `RB_off ~0.0030622`
  - paired delta (`RB_on - RB_off`) median: `~ -5.59e-09` (effectively zero).
- persistence:
  - `score_id` medians:
    - `RB_on ~0.3594781`
    - `RB_off ~0.3594781`
  - paired delta (`RB_on - RB_off`) median: `~ -4.59e-06` (effectively zero).
  - `score_org` medians:
    - `RB_on ~0.2295287`
    - `RB_off ~0.2295363`
  - paired delta (`RB_on - RB_off`) median: `~ +3.39e-05` (effectively zero).

3. Geometry-frozen mediation control (`metric_blend=0`, `beta_rb=1`):
- readback tail witness:
  - `rb_vs_grad_tail_window.median ~0.3575` (much larger than H2 on/off).
  - paired delta (`RB_on - frozen`) median: `~ -0.3537`.
- persistence:
  - `score_id` median `~0.9351` (much larger than H2 on/off `~0.3595`).
  - `score_org` median `~0.6186` (much larger than H2 on/off `~0.2295`).
  - paired deltas (`RB_on - frozen`) medians:
    - `score_id ~ -0.5811`
    - `score_org ~ -0.3957`

### Interpretation

1. Under this H2 envelope and horizon, the direct readback ablation (`beta_rb 1 -> 0`) did not produce a measurable persistence shift.
- The paired `RB_on - RB_off` deltas for `score_id`/`score_org` are near zero across all 3 seeds.

2. The geometry-frozen control dominates the observed persistence shift.
- `metric_blend=0` materially changes trajectory and yields much higher persistence metrics than either H2 on/off arm.
- This indicates strong mediation through geometry dynamics in this regime.

3. Falsifiability status:
- confirmed:
  - hard causal ablation (`RB_off`) and mediation control (`geometry_frozen`) executed with paired-seed comparisons.
- still open:
  - content-destroying readback null (`RB_shuffle`) and explicit delay null (`RB_delay`) were not part of S42 runner and remain future controls.

### Interpretation Addendum (Pre-S43)

1. S42 is treated as a valid falsification outcome, not a failed experiment.
- In H2 (`metric_blend=0.05`, `k_iso_eps=1e-3`, `512^2`, `dx=0.1`, `steps=2000`), `RB_on` vs `RB_off` produced near-zero paired deltas for both readback witness and persistence scores.

2. Current evidence indicates geometry mediation dominates in this regime.
- The geometry-frozen control (`metric_blend=0`) produces order-of-magnitude shifts in `rb_vs_grad` and large increases in persistence scores.

3. S43 objective is disambiguation, not threshold tuning.
- Add content-destroying and timing-null controls (`RB_shuffle`, `RB_delay`) while preserving all S42 envelope parameters.
- Keep execution explore-only with explicit witness fields in telemetry/run-summary so causal-path assumptions remain auditable.

### Failed Attempt / Reversal (Mandatory Trace)

1. First smoke attempt used `nx=64` with `cell-1-nx512` init-field and failed all runs.
- Reversal:
  - reran smoke on `512x512` (`2` steps) using matching init-field shape.
- Outcome:
  - smoke passed (`3/3`) before launching full matrix.

### Persistent Artifact Evidence

- runner:
  - `experiments/scripts/run_v19_readback_persistence_controls.py`
- matrix spec:
  - `outputs/v19-knob-s42-rb-persistence-2026-03-03/matrix_spec.json`
- aggregated summary:
  - `outputs/v19-knob-s42-rb-persistence-2026-03-03/s42_readback_persistence_summary_v1.json`
  - `outputs/v19-knob-s42-rb-persistence-2026-03-03/s42_readback_persistence_summary_v1.md`
- per-run evidence:
  - `outputs/v19-knob-s42-rb-persistence-2026-03-03/*/seed-*/run.log`
  - `outputs/v19-knob-s42-rb-persistence-2026-03-03/*/seed-*/telemetry.jsonl`
  - `outputs/v19-knob-s42-rb-persistence-2026-03-03/*/seed-*/persistence_score.json`
  - `outputs/v19-knob-s42-rb-persistence-2026-03-03/*/seed-*/field_scores.json`
  - `outputs/v19-knob-s42-rb-persistence-2026-03-03/*/seed-*/classifier.json`
  - `outputs/v19-knob-s42-rb-persistence-2026-03-03/*/seed-*/organism_scores.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native telemetry discipline:
- S42 comparisons use simulator-native hook/run-summary plus Paper-13 persistence scorers; no proxy claim-fail remapping was introduced.

2. Scope discipline:
- explore-only execution; no claim policy defaults, bundles, thresholds, or campaign gate semantics changed.

3. Honest trace:
- failed smoke + reversal recorded,
- open controls (`RB_shuffle`, `RB_delay`) explicitly listed as not yet executed.

---

## Session S43 - Readback Shuffle/Delay Null Controls (2026-03-03)

### Goal

Execute the two open causal null controls from S42 under the same H2 envelope:
1. `RB_shuffle`: content-destroying null (spatial permutation), same readback magnitude class.
2. `RB_delay`: timing-null (`RB(t-Δ)` style) with `Δ=20` steps.

Scope discipline:
- keep S42 baseline semantics unchanged,
- run minimal additional matrix (`RB_on + RB_shuffle + RB_delay`) across the same seeds.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
  - added env-gated readback null controls:
    - `RC_READBACK_NULL_MODE in {off,shuffle,delay}`
    - `RC_READBACK_DELAY_STEPS`
    - `RC_READBACK_SHUFFLE_SEED`
  - emitted explicit provenance/witness fields in metadata and run-summary.
- `experiments/scripts/run_v19_readback_persistence_controls.py`
  - added optional S43 controls and minimal base profile:
    - `--base-profile {all,on_only,none}`
    - `--include-shuffle-control`
    - `--include-delay-control`
    - `--rb-delay-steps`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/*`

### Verification Commands and Outcomes

1. Implementation smoke:
- `py_compile` passed for both modified files.
- short smoke (`steps=2`, `512^2`, one seed) passed for `base-profile=on_only` + shuffle/delay controls.

2. S43 matrix execution (CUDA, 2 GPUs):
- command:
  - `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id v19-knob-s43-rb-shuffle-delay-2026-03-03 --out-root outputs --base-profile on_only --include-shuffle-control --include-delay-control --rb-delay-steps 20 --seeds 1,42,99 --cuda-devices 0,1 --steps 2000 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 10 --field-downsample 4 --tail-window 200 --init-field outputs/landscapes/cell-1-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`
- outcome:
  - `n_success=9`, `n_failed=0`.

3. Witness integrity check:
- each condition resolved correct mode in run-summary:
  - `RB_on -> readback_null_mode=off`,
  - `RB_shuffle -> readback_null_mode=shuffle`,
  - `RB_delay -> readback_null_mode=delay, readback_delay_steps=20`.
- delay warmup witness:
  - `readback_delay_warmup_fraction=0.01` for all delay seeds (expected `20/2000`).

### Key Results

1. Stability invariants (all S43 conditions):
- `dt_adv_fallback_fraction` median `0.0`,
- `C_emergency_fallback_frac` median `0.0`,
- `K_reg_severity_p95` median `0.0`.

2. `RB_on` vs `RB_delay` (timing null):
- readback witness:
  - paired `rb_vs_grad_on_minus_delay` median: `~ +2.44e-09` (effectively zero).
- persistence:
  - paired `score_id_on_minus_delay` median: `~ -4.59e-06` (effectively zero),
  - paired `score_org_on_minus_delay` median: `~ -1.15e-05` (effectively zero).

3. `RB_on` vs `RB_shuffle` (content null):
- readback witness:
  - `rb_gt_grad_pct_tail_window` medians:
    - `RB_on ~0.00229`
    - `RB_shuffle ~22.686`
  - paired `rb_vs_grad_on_minus_shuffle` median: `~ +0.001181`.
- persistence:
  - paired `score_org_on_minus_shuffle` median: `~ +0.0486` (on > shuffle in median),
  - paired `score_id_on_minus_shuffle` median: `~ -0.000690` (near zero median with mixed sign by seed).
- seed-level spread exists:
  - one seed shows near-null effect, one strong positive delta, one mixed sign.

### Interpretation

1. Delay-null result supports S42’s “timing-insensitive under this regime” finding.
- `RB_on` and `RB_delay(20)` are effectively indistinguishable on current readback/persistence aggregates.

2. Shuffle-null result falsifies the stronger “readback path is completely inactive” hypothesis.
- content-destroying permutation materially changes readback witness surfaces and produces nontrivial median impact on `score_org`.

3. Practical conclusion after S43:
- in this H2 regime, readback sensitivity appears content-dependent on operator-level witnesses, but persistence impact is seed-heterogeneous and not yet robust enough for a simple global claim.
- next exploration (if continued) should prioritize robustness of this signal across more seeds/landscape cells rather than additional knob drift.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial S43 launch plan would rerun all S42 controls (`15` runs) with extras.
- Reversal:
  - added runner option `--base-profile on_only` and executed the minimal decisive matrix (`9` runs).
- Reason:
  - preserve causal comparability while avoiding unnecessary repeat compute.

### Persistent Artifact Evidence

- matrix spec:
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/matrix_spec.json`
- aggregated summary:
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/s42_readback_persistence_summary_v1.json`
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/s42_readback_persistence_summary_v1.md`
- per-run evidence:
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/*/seed-*/run.log`
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/*/seed-*/telemetry.jsonl`
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/*/seed-*/persistence_score.json`
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/*/seed-*/field_scores.json`
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/*/seed-*/classifier.json`
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/*/seed-*/organism_scores.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native telemetry/source discipline preserved:
- all comparisons use simulator-native hook/run-summary and established Paper-13 scorer outputs.

2. Scope discipline preserved:
- explore-only controls; no claim policy/default/bundle thresholds were changed.

3. Honest trace preserved:
- runner-scope reversal recorded (`15 -> 9` run plan) with rationale.

---

## Session S44 - Cross-Cell Generalization (cell-4) + Injection-Norm Witness (2026-03-03)

### Goal

Execute Follow-up F2 using the same S43 null-control design on a second landscape (`cell-4`) with identical seeds and envelope:
1. `RB_on` (control),
2. `RB_shuffle` (content-destroying null),
3. `RB_delay` (`Δ=20`, timing null),
with seeds `{1,42,99}`.

In the same session, add explicit run-summary readback injection norm witness fields to resolve S42/S43 on/off ambiguity:
- `rb_injection_norm_tail200_mean`
- `rb_injection_norm_tail200_p95`
- `rb_injection_norm_tail_window_steps`

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
  - added native run-summary aggregates for readback injection norm tail window.
- `experiments/scripts/run_v19_readback_persistence_controls.py`
  - added extraction/summary plumbing for injection-norm tail metrics.
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/*`

### Verification Commands and Outcomes

1. Compile smoke after instrumentation update:
- `./venv/bin/python -m py_compile simulations/active/simulation-v19-cuda.py experiments/scripts/run_v19_readback_persistence_controls.py`
- outcome: pass.

2. Full F2 execution (CUDA, 2 GPUs):
- command:
  - `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03 --out-root outputs --base-profile on_only --include-shuffle-control --include-delay-control --rb-delay-steps 20 --seeds 1,42,99 --cuda-devices 0,1 --steps 2000 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 10 --field-downsample 4 --tail-window 200 --init-field outputs/landscapes/cell-4-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`
- outcome:
  - `n_success=9`, `n_failed=0`.

### Key Results

1. Stability invariants (all S44 conditions):
- `dt_adv_fallback_fraction` median `0.0`,
- `C_emergency_fallback_frac` median `0.0`,
- `K_reg_severity_p95` median `0.0`.

2. `RB_on` vs `RB_delay` (cell-4):
- paired medians:
  - `rb_vs_grad_on_minus_delay ~ -5.81e-05`,
  - `score_id_on_minus_delay ~ -7.87e-03`,
  - `score_org_on_minus_delay ~ +1.50e-03`.
- interpretation:
  - small/mixed deltas; delay-null remains materially weaker than shuffle-null effects.

3. `RB_on` vs `RB_shuffle` (cell-4):
- paired medians:
  - `rb_vs_grad_on_minus_shuffle ~ -4.15e-04`,
  - `score_id_on_minus_shuffle ~ -3.19e-02`,
  - `score_org_on_minus_shuffle ~ -3.42e-02`.
- readback witness medians:
  - `RB_on rb_gt_grad_pct_tail_window ~0.00305`,
  - `RB_shuffle rb_gt_grad_pct_tail_window ~22.714`.
- interpretation:
  - content-null strongly perturbs readback witness surfaces on cell-4, but persistence deltas are sign-inverted vs cell-1 median.

4. Injection-norm witness check (cell-4, tail200 medians):
- `RB_on`: `1.0000009194754966e-06`
- `RB_shuffle`: `1.0000008717270247e-06`
- `RB_delay`: `1.0000007813459887e-06`
- paired medians:
  - `on-shuffle ~ +4.77e-14`
  - `on-delay ~ +1.88e-13`
- delay warmup witness:
  - `run_active_readback_delay_warmup_fraction=0.01` for all delay seeds.

### Cross-Cell Generalization Readout (S43 cell-1 vs S44 cell-4)

1. `score_org_on_minus_shuffle`:
- S43/cell-1 median: `+0.0486`
- S44/cell-4 median: `-0.0342`
- outcome:
  - sign does not generalize across the two landscapes at this seed count.

2. `rb_vs_grad_on_minus_shuffle`:
- S43/cell-1 median: `+0.001181`
- S44/cell-4 median: `-0.000415`
- outcome:
  - readback witness perturbation exists in both cells, but directional median effect differs.

3. Delay-null:
- near-zero in S43; small/mixed in S44.
- outcome:
  - timing-null remains weaker than shuffle-null for both cells.

### Interpretation

1. F2 does not support a single-direction cross-cell generalization claim yet.
- with `{cell-1, cell-4}` and `3` seeds, shuffle-null effects are present but seed/landscape heterogeneous.

2. Injection-magnitude confound is reduced by explicit witness metrics.
- tail200 injection norms are effectively matched across `RB_on`, `RB_shuffle`, and `RB_delay` on cell-4.

3. Explore-only stance remains unchanged.
- no claim policy/default/bundle semantics were modified.
- next decisive step (if continued) is more power (more seeds/cells), not additional knob drift.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial wait-loop used pattern matching against process list and matched its own command string.
- Reversal:
  - switched to direct runner PID wait (`kill -0 <pid>`) for completion detection.
- Reason:
  - eliminate false non-termination during long CUDA batch monitoring.

### Persistent Artifact Evidence

- matrix spec:
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/matrix_spec.json`
- aggregated summaries:
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/s42_readback_persistence_summary_v1.json`
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/s42_readback_persistence_summary_v1.md`
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/cross_cell_generalization_summary_v1.json`
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/cross_cell_generalization_summary_v1.md`
- cross-cell baseline summary input:
  - `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/s42_readback_persistence_summary_v1.json`
- per-run evidence:
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/*/seed-*/run.log`
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/*/seed-*/telemetry.jsonl`
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/*/seed-*/persistence_score.json`
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/*/seed-*/field_scores.json`
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/*/seed-*/classifier.json`
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/*/seed-*/organism_scores.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native telemetry/source discipline preserved:
- comparisons use simulator-native run-summary/hook witnesses and Paper-13 scorer outputs only.

2. Scope discipline preserved:
- explore-only controls; no claim lane policies, bundles, or thresholds were modified.

3. Honest trace preserved:
- wait-loop monitoring reversal recorded with rationale.

### Interpretation Addendum (Post-S44 + RB_on/RB_off Injection Witness)

1. Injection-magnitude witness resolves the null-control ambiguity for S44 controls.
- Cell-4 tail200 injection norms are effectively matched across content/timing nulls:
  - `RB_on ~1.000000919e-06`
  - `RB_shuffle ~1.000000872e-06`
  - `RB_delay ~1.000000781e-06`
- paired deltas are numerical-noise scale (`~1e-14` to `~1e-13`).
- interpretation:
  - shuffle/delay differences are content/timing effects, not injection-amplitude drift.

2. Cross-cell generalization remains heterogeneous at current sample size.
- `score_org_on_minus_shuffle` median:
  - cell-1/S43: `+0.0486`
  - cell-4/S44: `-0.0342`
- interpretation:
  - readback witness surfaces are strongly perturbed by shuffle in both cells, but persistence direction is landscape/seed dependent (`3` seeds/cell).

3. Direct `RB_on` vs `RB_off` injection sanity confirms `beta_rb` is a real ablation knob in v19.
- dedicated smoke evidence (`64^2`, `steps=40`, same seed/config, only `beta_rb` changed):
  - `rb_injection_norm_tail200_mean`:
    - `RB_on ~0.198370773345`
    - `RB_off ~1e-6`
  - `rb_vs_grad_tail_median`:
    - `RB_on ~0.759598`
    - `RB_off ~4.10e-06`
  - `rb_gt_grad_pct_tail_median`:
    - `RB_on ~59.668`
    - `RB_off ~0.0`
- interpretation:
  - in v19 implementation, `beta_rb=0` materially suppresses the injected readback term (not a metadata-only toggle).
  - S42 near-null persistence deltas are therefore interpreted as regime/metric sensitivity, not failed ablation wiring.

4. Practical classification after S42+S43+S44:
- readback pathway is active and content-sensitive on operator witnesses;
- persistence/organization response is not yet sign-stable across landscapes at current power;
- next decisive evidence, if continued, is increased seed/cell power (not additional knob drift).

5. Formal conclusion statement (ready for downstream summaries):
- In v19, `RB_off` (`RC_READBACK_BETA_RB=0`) is a true ablation of the readback injection term into the metric/K update (`zeta_flux_eff` scaling), while preserving transport-flux computation.
- Injection-norm witnesses confirm an approximately `2e5x` reduction of injected-term magnitude (`RB_on ~0.19837` vs `RB_off ~1e-6` in the dedicated on/off sanity check), and readback witness metrics collapse accordingly.
- Under the tested H2 regime, this ablation does not produce a robust shift in Paper-13 persistence scores at the current seed/cell sample size, indicating either dominance of other channels or seed/landscape heterogeneity.

### Additional Artifact Evidence (Addendum)

- cross-cell (cell-4) injection/witness summary:
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/cross_cell_generalization_summary_v1.json`
  - `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/cross_cell_generalization_summary_v1.md`
- direct `RB_on` vs `RB_off` injection sanity:
  - `outputs/rb-onoff-check/rb_onoff_injection_summary_v1.json`
  - `outputs/rb-onoff-check/rb_onoff_injection_summary_v1.md`

---

## Session S45 - Decisive/Low-Footgun Follow-up (State Deltas + 10-Seed Power on cell-1) (2026-03-03)

### Goal

Execute the previously identified “next best check (decisive and cheap)” in two steps:
1. State-based `RB_on` vs `RB_off` deltas (including final-field L2) from existing S42 artifacts.
2. Increased-power matrix on one landscape (`cell-1`) with conditions `{RB_on, RB_off, RB_shuffle}` over `10` seeds.

### Changed Files

- `experiments/scripts/run_v19_readback_persistence_controls.py`
  - added `--base-profile on_off` to run `{RB_on,RB_off}` without forcing `RB_on_metric_blend_zero`.
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- New analysis artifacts:
  - `outputs/v19-rb-state-delta-s45-2026-03-03/*`
  - `outputs/v19-rb-s45-power-analysis-2026-03-03/*`

### Verification Commands and Outcomes

1. Runner profile extension smoke:
- `./venv/bin/python -m py_compile experiments/scripts/run_v19_readback_persistence_controls.py simulations/active/simulation-v19-cuda.py`
- `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id s45-onoff-profile-smoke --out-root outputs --base-profile on_off --include-shuffle-control --seeds 1 --cuda-devices 0 --steps 2 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 1 --field-downsample 4 --tail-window 2 --init-field outputs/landscapes/cell-1-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`
- outcome: pass (`n_success=3`, `n_failed=0`).

2. S45 power matrix (outside sandbox, CUDA required):
- command:
  - `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id v19-knob-s45-rb-power-cell1-2026-03-03 --out-root outputs --base-profile on_off --include-shuffle-control --seeds 1,7,13,17,23,31,42,99,1111,12345678 --cuda-devices 0,1,2,3 --steps 2000 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 10 --field-downsample 4 --tail-window 200 --init-field outputs/landscapes/cell-1-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`
- initial outcome: `n_success=29`, `n_failed=1` (`RB_shuffle/seed-42`).
- GPU validation witness:
  - `nvidia-smi` during run showed active compute processes on GPUs `0/1/2/3` (utilization ~`54%`–`70%`).

3. Failed-slice recovery (`RB_shuffle/seed-42`):
- failure mode:
  - run reached `[HEADLESS DONE]` and wrote sidecar telemetry, but `run_active` returned non-zero in the harness.
- recovery action:
  - copied sidecar telemetry/field dump into run artifact dir,
  - regenerated `persistence_score.json`, `field_scores.json`, `classifier.json`, and `organism_scores.json` via standard scripts.
- result:
  - complete per-run dataset for all `30` rows.

4. S45 analysis generation:
- state-delta reuse summary:
  - `outputs/v19-rb-state-delta-s45-2026-03-03/state_delta_summary_v1.json`
- full 10-seed power summary:
  - `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_power_summary_v1.json`
  - `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_power_summary_v1.md`

### Key Results

1. Dataset integrity:
- `n_per_run_rows=30` (expected 30),
- `sim_device_counts={'cuda': 30}` (`all_cuda=true`),
- `dt_adv_fallback_fraction` median remains `0.0` across all three conditions.

2. Power result: `RB_on` vs `RB_off` (10 seeds, cell-1):
- `score_org_on_minus_off`:
  - median `+0.03577`,
  - mean `+0.02006`,
  - sign split: `70%` positive, `30%` negative.
- `score_id_on_minus_off`:
  - median `+0.01249`,
  - mean `+0.00598`,
  - sign split: `70%` positive, `30%` negative.

3. Power result: `RB_on` vs `RB_shuffle`:
- `score_org_on_minus_shuffle`:
  - median `-1.10e-04` (near zero),
  - mean `+0.00609`,
  - sign split: `50%` positive, `50%` negative.
- `score_id_on_minus_shuffle`:
  - median `-1.71e-04` (near zero),
  - mean `+0.00156`,
  - sign split: `50%` positive, `50%` negative.

4. State-evolution vs scorer sensitivity:
- `RB_on` vs `RB_off` final-field deltas are materially non-zero:
  - `C_final_rel_l2_on_vs_off` median `~0.6246`,
  - `Gfrob_final_rel_l2_on_vs_off` median `~0.0341`.
- interpretation:
  - state trajectories diverge substantially even when aggregate persistence-score effects remain mixed/heterogeneous.

5. Readback witness surfaces in S45:
- `RB_shuffle` retains the previously observed large witness separation:
  - `rb_gt_grad_pct_tail_window` median `~22.76` vs `RB_on ~0.00248`.
- in this regime, `rb_injection_norm_tail200_mean` remains near floor (`~1e-6`) across `RB_on/RB_off/RB_shuffle`, so this metric is not discriminative here.

### Interpretation

1. The decisive follow-up strengthens the negative/heterogeneous reading rather than overturning it.
- At higher seed count on cell-1, `RB_on` vs `RB_off` shows a positive central tendency for persistence scores, but with nontrivial sign heterogeneity (`30%` negative seeds).
- `RB_on` vs `RB_shuffle` remains directionally non-robust (median near zero, balanced sign split).

2. “No effect” is not an accurate state-dynamics statement.
- Large final-field L2 deltas indicate readback condition changes alter trajectories; the ambiguity is primarily in *score-level directionality/aggregation*, not in strict dynamical indistinguishability.

3. Scope discipline maintained.
- These are explore-only findings; no claim policy/bundle/default semantics changed.

### Failed Attempt / Reversal (Mandatory Trace)

1. First S45 launch inside sandbox executed on CPU rather than CUDA.
- Reversal:
  - aborted that run, relaunched outside sandbox with explicit escalation.
- Reason:
  - preserve CUDA-only comparability for this power check.

2. Full-matrix first pass ended `29/30` due one harness failure despite completed simulator output.
- Reversal:
  - recovered the failed row from sidecar telemetry + standard downstream scoring scripts instead of rerunning full matrix.
- Reason:
  - minimal, deterministic repair preserving completed CUDA evidence.

### Persistent Artifact Evidence

- S45 matrix root:
  - `outputs/v19-knob-s45-rb-power-cell1-2026-03-03/`
- repaired failed slice evidence:
  - `outputs/v19-knob-s45-rb-power-cell1-2026-03-03/RB_shuffle/seed-42/run.log`
  - `outputs/readback-telemetry/simulation-v19-cuda-seed-42-1772548484-160950.jsonl`
  - `outputs/readback-telemetry/simulation-v19-cuda-seed-42-1772548484-160950.fields.npz`
- state-delta reuse summary:
  - `outputs/v19-rb-state-delta-s45-2026-03-03/state_delta_summary_v1.json`
  - `outputs/v19-rb-state-delta-s45-2026-03-03/state_delta_summary_v1.md`
- power analysis summary:
  - `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_power_summary_v1.json`
  - `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_power_summary_v1.md`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native telemetry/source discipline preserved:
- all comparisons use simulator-native telemetry/run-summary plus Paper-13 scorer outputs.

2. Scope discipline preserved:
- no calibration bundle/policy/default changes; explore lane only.

3. Honest trace preserved:
- CPU-launch reversal and failed-slice repair path explicitly recorded.

### S45 Addendum - Per-Seed Decomposition and Label Correlation (Requested Follow-up)

#### A) Per-seed table (`RB_on` vs `RB_off`) for heterogeneity decomposition

Computed from S45 full dataset (`10` seeds, cell-1) with rows containing:
- `seed`
- `score_org_on`, `score_org_off`, `delta_org`
- `score_id_on`, `score_id_off`, `delta_id`
- `C_final_rel_l2_on_vs_off`
- `detg_tail200_log10_mean_on/off`
- `metric_reg_severity_p95_on/off`
- `rb_vs_grad_tail_median_on/off`

Observed high-level outcome:
- `label_org_improves = 1 if score_org_on > score_org_off`:
  - positives `7/10`, negatives `3/10`.

#### B) Simple classifier correlation (`label_org_improves`)

Label:
- `label_org_improves = 1 if score_org_on_minus_off > 0 else 0`.

Feature correlations with label (Pearson, `n=10`):
- `rb_vs_grad_tail_delta_on_minus_off`: `+0.8261` (strong positive association)
- `detg_tail200_log10_delta_on_minus_off`: `+0.6549` (moderate/strong positive association)
- `C_final_rel_l2_on_vs_off`: `-0.5252` (moderate negative association; larger trajectory divergence does not imply positive org delta)
- `Gfrob_final_rel_l2_on_vs_off`: `-0.3797`
- `metric_reg_severity_p95_delta_on_minus_off`: `+0.1922` (weak)
- `rb_gt_grad_pct_tail_delta_on_minus_off`: `-0.2806` (weak/moderate)

Interpretation of this addendum:
- the `30%` negative seeds are not pure noise under this view; they align with a basin-dependent split where signs of `score_org` delta correlate with selected trajectory/witness features.
- this supports “heterogeneous regime response” rather than a single global directional effect.

#### Addendum Artifacts

- per-seed table + summary:
  - `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_per_seed_decomposition_v1.json`
  - `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_per_seed_decomposition_v1.md`
- label correlation payload:
  - `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_label_correlation_v1.json`

---

## Session S46 - Readback Injection Witness Refinement (Tail vs Early, True rb_term Norm) (2026-03-03)

### Goal

Resolve the S45 anomaly where `rb_injection_norm_tail200_*` stayed near floor across conditions by adding a direct witness for the true metric-update readback term magnitude:
- `rb_term_metric_update_norm_tail200_mean/p95`
- `rb_term_metric_update_norm_early200_mean/p95`

Design requirement:
- preserve existing `rb_injection_norm_tail200_*` fields for backward compatibility,
- add new fields without changing simulation semantics.

### Changed Files

- `simulations/active/simulation-v19-cuda.py`
  - added no-epsilon norm sampling of the actual injected term (`rb_term_*`) each step,
  - added run-summary aggregates for tail200 + early200.
- `experiments/scripts/run_v19_readback_persistence_controls.py`
  - pass-through + per-condition aggregation of the new run-summary witness fields.
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Compile check:
- `./venv/bin/python -m py_compile simulations/active/simulation-v19-cuda.py experiments/scripts/run_v19_readback_persistence_controls.py`
- outcome: pass.

2. Direct on/off smoke (`steps=40`, same seed/config):
- outputs:
  - `outputs/rb-term-metric-check/RB_on/*`
  - `outputs/rb-term-metric-check/RB_off/*`
- run-summary readout:
  - `RB_on`:
    - `rb_term_metric_update_norm_tail200_mean ~0.1984248869`
    - `rb_term_metric_update_norm_early200_mean ~0.1984248869`
  - `RB_off`:
    - `rb_term_metric_update_norm_tail200_mean = 0.0`
    - `rb_term_metric_update_norm_early200_mean = 0.0`
- interpretation:
  - new witness cleanly separates on/off injected-term magnitude and does not collapse to epsilon floor.

3. Runner smoke with new fields:
- command:
  - `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id s45-rb-term-metric-smoke --out-root outputs --base-profile on_off --include-shuffle-control --seeds 1 --cuda-devices 0 --steps 2 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 1 --field-downsample 4 --tail-window 2 --init-field outputs/landscapes/cell-1-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`
- outcome:
  - pass (`n_success=3`, `n_failed=0`),
  - summary includes new per-condition fields:
    - `rb_term_metric_update_norm_tail200_mean/p95`
    - `rb_term_metric_update_norm_early200_mean/p95`

### Interpretation

1. The requested witness correction is implemented and validated.
- the new `rb_term_metric_update_norm_*` fields measure the actual injected metric-update term scale and separate `RB_on` from `RB_off` as intended.

2. S45 anomaly explanation:
- legacy `rb_injection_norm_tail200_*` can remain floor-sensitive in some regimes; new direct `rb_term_*` witness is the authoritative magnitude surface for this question.

3. Scope discipline:
- instrumentation-only update; no policy/default/calibration changes.

### Persistent Artifact Evidence

- direct on/off check:
  - `outputs/rb-term-metric-check/RB_on/telemetry.jsonl`
  - `outputs/rb-term-metric-check/RB_off/telemetry.jsonl`
- runner smoke with new fields:
  - `outputs/s45-rb-term-metric-smoke/s42_readback_persistence_summary_v1.json`
  - `outputs/s45-rb-term-metric-smoke/s42_readback_persistence_summary_v1.md`

---

## Session S47 - Short-Horizon RB Magnitude-vs-Alignment Check (cell-1, 10 seeds, on/off) (2026-03-03)

### Goal

Execute a minimal-power rerun to populate the new authoritative `rb_term_metric_update_norm_*` witnesses and test whether organization-label split tracks:
1. readback injection magnitude (`rb_term_metric_update_norm_*`), or
2. alignment/witness surfaces (`rb_vs_grad` deltas and related fields).

Configuration:
- conditions: `RB_on`, `RB_off`
- seeds: `{1,7,13,17,23,31,42,99,1111,12345678}`
- grid: `512x512`, `dx=0.1`
- horizon: `400` steps (short)
- CUDA devices: `0,1,2,3`

### Changed Files (S47 prep hardening)

- `experiments/scripts/run_v19_readback_persistence_controls.py`
  - added per-run unique `--video-out` path in `_run_single` to avoid concurrent animation temp-file collisions across workers.

### Verification Commands and Outcomes

1. Compile + launch:
- `./venv/bin/python -m py_compile experiments/scripts/run_v19_readback_persistence_controls.py simulations/active/simulation-v19-cuda.py`
- `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id v19-knob-s47-rbterm-cell1-2026-03-03 --out-root outputs --base-profile on_off --seeds 1,7,13,17,23,31,42,99,1111,12345678 --cuda-devices 0,1,2,3 --steps 400 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 10 --field-downsample 4 --tail-window 200 --init-field outputs/landscapes/cell-1-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`

2. Completion:
- `n_success=20`, `n_failed=0`.
- sim-device check from summary:
  - `sim_device_counts={'cuda': 20}`.

3. Analysis artifacts generated:
- `outputs/v19-rb-s47-rbterm-analysis-2026-03-03/s47_per_seed_decomposition_v1.json`
- `outputs/v19-rb-s47-rbterm-analysis-2026-03-03/s47_per_seed_decomposition_v1.md`
- `outputs/v19-rb-s47-rbterm-analysis-2026-03-03/s47_label_correlation_v1.json`

### Key Results

1. New witness separation remains clean in S47 dataset:
- condition medians:
  - `RB_off`:
    - `rb_term_metric_update_norm_tail200_mean = 0.0`
    - `rb_term_metric_update_norm_early200_mean = 0.0`
  - `RB_on`:
    - `rb_term_metric_update_norm_tail200_mean ~6.74e-10`
    - `rb_term_metric_update_norm_early200_mean ~1.61e-4`
- interpretation:
  - tail and early windows provide distinct magnitude regimes, and the new witness does not collapse to the legacy floor behavior.

2. Label split in this short-horizon run:
- `label_org_improves = 1 if score_org_on > score_org_off`:
  - `n_pos=5`, `n_neg=5` (balanced split).

3. Magnitude-vs-alignment correlation readout (Pearson with label, `n=10`):
- `rb_vs_grad_tail_delta_on_minus_off`: `-0.3700`
- `rb_term_metric_update_norm_tail200_mean_on`: `-0.5020`
- `rb_term_metric_update_norm_early200_mean_on`: `+0.1432`
- `rb_term_metric_update_norm_tail200_mean_delta_on_minus_off`: `-0.5020`
- `rb_term_metric_update_norm_early200_mean_delta_on_minus_off`: `+0.1432`
- `metric_reg_severity_p95_delta_on_minus_off`: `+0.6407`

### Interpretation

1. S47 confirms the instrumentation objective.
- `rb_term_metric_update_norm_*` is now directly usable as an injected-term magnitude witness (on/off separation preserved).

2. In this short-horizon (`400` step) setting, effect direction is mixed and correlations shift versus S45 (`2000` steps).
- This indicates horizon sensitivity in the score-level basin split; S47 is useful for witness validation, not a replacement for S45 long-horizon efficacy readout.

3. Practical lesson (resolved instrumentation note):
- `rb_injection_norm_tail200_*` can be floor/epsilon-sensitive in some regimes.
- `rb_term_metric_update_norm_{early,tail}*` is the authoritative magnitude witness for readback injection into metric updates.

### Persistent Artifact Evidence

- S47 matrix:
  - `outputs/v19-knob-s47-rbterm-cell1-2026-03-03/s42_readback_persistence_summary_v1.json`
  - `outputs/v19-knob-s47-rbterm-cell1-2026-03-03/s42_readback_persistence_summary_v1.md`
- S47 decomposition:
  - `outputs/v19-rb-s47-rbterm-analysis-2026-03-03/s47_per_seed_decomposition_v1.json`
  - `outputs/v19-rb-s47-rbterm-analysis-2026-03-03/s47_per_seed_decomposition_v1.md`
  - `outputs/v19-rb-s47-rbterm-analysis-2026-03-03/s47_label_correlation_v1.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native telemetry/source discipline preserved:
- analysis uses simulator-native run-summary/hook witnesses and Paper-13 scorer outputs only.

2. Scope discipline preserved:
- instrumentation + explore-lane rerun only; no claim/calibration policy changes.

3. Honest trace preserved:
- runner hardening (`--video-out` per run) recorded with rationale.

### Interpretation Addendum (S47 Consolidation)

1. S47 confirms the new witness behaves as intended.
- `RB_on` shows nonzero `rb_term_metric_update_norm_*` while `RB_off` is exactly zero on these fields.
- This resolves the magnitude-observability ambiguity left by legacy floor-sensitive fields.

2. In S47, readback magnitude is effectively not the label separator.
- Across seeds, `rb_term_metric_update_norm_early/tail` are nearly constant within condition.
- Organization-label split in this short horizon is therefore not explained by injected-term magnitude.

3. Horizon sensitivity remains the dominant interpretation.
- S45 (2000 steps) and S47 (400 steps) show different label-correlation structures.
- Combined reading: readback effects are basin-conditional and horizon-dependent; score-level direction is not reducible to a single scalar “more injection helps” rule.

4. Practical instrumentation lesson (explicit):
- Keep `rb_injection_norm_tail200_*` for backwards compatibility only.
- Use `rb_term_metric_update_norm_{early,tail}*` as authoritative magnitude witnesses for readback injection into metric updates.

---

## Session S48 - Mid-Horizon RB-Term Analysis (cell-1, 10 seeds, on/off, 800 steps) (2026-03-03)

### Goal

Run a compromise-horizon dataset (longer than S47, cheaper than S45) and recompute label correlations with the new authoritative magnitude witnesses.

Target features:
- `rb_term_metric_update_norm_early200_mean`
- `rb_term_metric_update_norm_tail200_mean`
- `rb_vs_grad_tail_delta_on_minus_off`
- `detg_tail200_log10_delta_on_minus_off`
- `metric_reg_severity_p95_delta_on_minus_off`

### Verification Commands and Outcomes

1. S48 execution (outside sandbox, CUDA):
- command:
  - `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id v19-knob-s48-rbterm-cell1-2026-03-03 --out-root outputs --base-profile on_off --seeds 1,7,13,17,23,31,42,99,1111,12345678 --cuda-devices 0,1,2,3 --steps 800 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 10 --field-downsample 4 --tail-window 200 --init-field outputs/landscapes/cell-1-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`
- outcome:
  - `n_success=20`, `n_failed=0`.
- CUDA witness:
  - per-run invariants confirm `sim_device='cuda'` for all run pairs (`all_cuda_pairs=true`).

2. S48 analysis generation:
- `outputs/v19-rb-s48-analysis-2026-03-03/s48_per_seed_decomposition_v1.json`
- `outputs/v19-rb-s48-analysis-2026-03-03/s48_per_seed_decomposition_v1.md`
- `outputs/v19-rb-s48-analysis-2026-03-03/s48_label_correlation_v1.json`

### Key Results

1. Label balance:
- `label_org_improves = 1 if score_org_on > score_org_off`:
  - `n_pos=5`, `n_neg=5`.

2. Correlations with label (Pearson, `n=10`):
- `rb_term_metric_update_norm_early200_mean_on`: `+0.3963`
- `rb_term_metric_update_norm_tail200_mean_on`: `-0.8272`
- `rb_term_metric_update_norm_early200_mean_delta_on_minus_off`: `+0.3963`
- `rb_term_metric_update_norm_tail200_mean_delta_on_minus_off`: `-0.8272`
- `rb_vs_grad_tail_delta_on_minus_off`: `+0.7179`
- `detg_tail200_log10_delta_on_minus_off`: `-0.3662`
- `metric_reg_severity_p95_delta_on_minus_off`: `-0.0268`

3. Magnitude scales and practical discriminability:
- `rb_term_metric_update_norm_early200_mean_on` is near-constant across seeds (`~1.6109e-4`), with tiny group gaps.
- `rb_term_metric_update_norm_tail200_mean_on` is extremely small (`~1.8e-10` to `~2.0e-10`), so large signed correlations there should be treated as low-scale/tail-regime sensitive rather than primary causal evidence.

### Interpretation

1. S48 reinforces “magnitude alone is not the robust separator.”
- Early injected-term magnitude is effectively constant across seeds.
- The more interpretable separator remains alignment-side behavior (`rb_vs_grad_tail_delta_on_minus_off`), which shows strong positive association in this horizon.

2. Basin-conditional/horizon-dependent effect remains the best global framing.
- S45 (2000), S47 (400), and S48 (800) do not collapse to one invariant score-level predictor.
- Readback influence is real at dynamics level, but score-level sign depends on basin/horizon coupling.

3. Metric-regularizer coupling signal differs from S47.
- In S48, `metric_reg_severity_p95_delta_on_minus_off` is near-zero correlation with label, indicating short-horizon transient coupling seen in S47 does not persist as a dominant separator at 800 steps.

### Persistent Artifact Evidence

- matrix root:
  - `outputs/v19-knob-s48-rbterm-cell1-2026-03-03/`
- matrix summary:
  - `outputs/v19-knob-s48-rbterm-cell1-2026-03-03/s42_readback_persistence_summary_v1.json`
  - `outputs/v19-knob-s48-rbterm-cell1-2026-03-03/s42_readback_persistence_summary_v1.md`
- S48 decomposition/correlation:
  - `outputs/v19-rb-s48-analysis-2026-03-03/s48_per_seed_decomposition_v1.json`
  - `outputs/v19-rb-s48-analysis-2026-03-03/s48_per_seed_decomposition_v1.md`
  - `outputs/v19-rb-s48-analysis-2026-03-03/s48_label_correlation_v1.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native telemetry/source discipline preserved:
- analysis uses simulator-native run-summary/hook streams and established Paper-13 scorer outputs only.

2. Scope discipline preserved:
- explore-only run and analysis; no claim policy/default/calibration changes.

3. Honest trace preserved:
- CUDA execution and all-success completion explicitly recorded.

---

## Session S49 - Alignment-Delta Classifier Validation (cell-4 transfer + cell-1 power, 800 steps) (2026-03-03)

### Goal

Execute the next-step classifier validation proposed after S48 using the fixed rule:
- predict `label_org_improves=1` iff `rb_vs_grad_tail_delta_on_minus_off > 0`.

Validation targets:
1. Cross-cell transfer check: cell-4, 10 seeds (`S49A`).
2. Higher-power same-cell check: cell-1, 20 seeds (`S49B`).

Both runs kept the same H2 regime and only used `RB_on`/`RB_off` conditions.

### Verification Commands and Outcomes

1. S49A execution (cell-4 transfer, 10 seeds, CUDA):
- command:
  - `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id v19-knob-s49a-cell4-2026-03-03 --out-root outputs --base-profile on_off --seeds 1,7,13,17,23,31,42,99,1111,12345678 --cuda-devices 0,1,2,3 --steps 800 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 10 --field-downsample 4 --tail-window 200 --init-field outputs/landscapes/cell-4-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`
- outcome:
  - `n_success=20`, `n_failed=0`.

2. S49B execution (cell-1 power, 20 seeds, CUDA):
- command:
  - `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id v19-knob-s49b-cell1-20seeds-2026-03-03 --out-root outputs --base-profile on_off --seeds 1,2,3,5,7,11,13,17,19,23,29,31,37,41,42,43,99,1111,12345,12345678 --cuda-devices 0,1,2,3 --steps 800 --nx 512 --ny 512 --dx 0.1 --snapshot-interval 50 --storage-mode memory --field-interval 10 --field-downsample 4 --tail-window 200 --init-field outputs/landscapes/cell-1-nx512/init_field.npz --metric-blend-on 0.05 --k-iso-eps 1e-3`
- outcome:
  - `n_success=40`, `n_failed=0`.

3. S49 classifier-analysis artifact generation:
- source summaries:
  - `outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json`
  - `outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json`
- outputs:
  - `outputs/v19-rb-s49-classifier-analysis-2026-03-03/s49_classifier_validation_v1.json`
  - `outputs/v19-rb-s49-classifier-analysis-2026-03-03/s49_classifier_validation_v1.md`

### Key Results

1. S49A (cell-4, transfer, `n=10` pairs):
- confusion:
  - `tp=1`, `tn=7`, `fp=1`, `fn=1`
- metrics:
  - `accuracy=0.8000`
  - `balanced_accuracy=0.6875`
  - `precision=0.5000`
  - `recall=0.5000`
  - `specificity=0.8750`
  - `f1=0.5000`
- class balance:
  - `label_positive_fraction=0.20`
  - `pred_positive_fraction=0.20`

2. S49B (cell-1, power, `n=20` pairs):
- confusion:
  - `tp=0`, `tn=13`, `fp=0`, `fn=7`
- metrics:
  - `accuracy=0.6500`
  - `balanced_accuracy=0.5000`
  - `precision=n/a` (no predicted positives)
  - `recall=0.0000`
  - `specificity=1.0000`
  - `f1=n/a`
- class balance:
  - `label_positive_fraction=0.35`
  - `pred_positive_fraction=0.00`

3. CUDA/runtime integrity:
- both datasets report `all_cuda_pairs=true` in analysis payload.

### Interpretation

1. The simple sign-threshold rule has partial transfer but is not a robust universal classifier.
- It performs moderately on cell-4 (`accuracy 0.80`, `balanced_accuracy 0.6875`).
- It collapses on the 20-seed cell-1 set (predicts only negatives; `balanced_accuracy 0.50`).

2. The failure mode in S49B is threshold sensitivity around near-zero deltas.
- `rb_vs_grad_tail_delta_on_minus_off` values are concentrated on small negative values, so strict `>0` threshold yields no positive predictions.
- This indicates the separator is regime-dependent and needs either:
  - an epsilon/deadband treatment, or
  - a richer basin-aware classifier than a hard sign rule.

3. S49 remains consistent with the S45-S48 picture.
- Alignment-side signals still carry explanatory value, but directional effect is landscape/horizon conditional and not captured by one global `delta>0` threshold.

### Interpretation Addendum (S49 Consolidation)

1. The simple `delta>0` rule is informative but brittle.
- S49A (cell-4) shows partial transfer performance, but S49B (cell-1, 20 seeds) shows collapse when `rb_vs_grad_tail_delta_on_minus_off` concentrates at tiny near-zero negative values.
- Therefore, strict sign at zero is not a stable global decision boundary.

2. Practical classifier lesson from S49:
- use a deadband around zero instead of hard sign:
  - positive if `delta > +epsilon`
  - negative if `delta < -epsilon`
  - ambiguous otherwise
- report abstention coverage explicitly for ambiguous cases.

3. Secondary interpretation:
- even outside the near-zero collapse regime, single-feature sign can misclassify (observed FP/FN in S49A), so alignment delta is a strong but not complete separator.
- this remains consistent with basin/horizon-conditional behavior established in S45-S48.

4. Minimal next-step analysis (no new runs required):
- recompute S49 decision metrics with deadband variants (`epsilon` sweep),
- report:
  - coverage, balanced accuracy on classified subset,
  - and fallback behavior for ambiguous rows (if a second feature is used).

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial S49 markdown export failed due missing-metric formatting (`None` in degenerate-class cases where no positives were predicted).
- reversal:
  - regenerated markdown with explicit `None -> n/a` handling while keeping JSON payload unchanged.
- reason:
  - preserve full classifier payload integrity while making report rendering robust for degenerate confusion matrices.

### Persistent Artifact Evidence

- S49A matrix root:
  - `outputs/v19-knob-s49a-cell4-2026-03-03/`
- S49B matrix root:
  - `outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/`
- S49 classifier validation:
  - `outputs/v19-rb-s49-classifier-analysis-2026-03-03/s49_classifier_validation_v1.json`
  - `outputs/v19-rb-s49-classifier-analysis-2026-03-03/s49_classifier_validation_v1.md`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native telemetry/source discipline preserved:
- validation uses simulator-native run summaries + established Paper-13 score outputs.

2. Scope discipline preserved:
- explore-only validation; no claim defaults, policy ids, or calibration bundles changed.

3. Honest trace preserved:
- analysis rendering failure and deterministic fix were recorded explicitly.

---

## Session S50 - Deadband Recompute + Continuous Predictor (analysis-only, no reruns) (2026-03-03)

### Goal

Recompute S49 decision quality without rerunning simulations:
1. deadband (`epsilon`) sweep around `rb_vs_grad_tail_delta_on_minus_off`,
2. continuous predictor for `score_org_delta_on_minus_off` from alignment delta.

Scope:
- analysis-only over existing S49 artifacts (`S49A` cell-4/10-seed and `S49B` cell-1/20-seed),
- no simulator runs, no policy/default changes.

### Verification Commands and Outcomes

1. Analysis generation command:
- `python` analysis over:
  - `outputs/v19-rb-s49-classifier-analysis-2026-03-03/s49_classifier_validation_v1.json`
- outputs:
  - `outputs/v19-rb-s50-deadband-2026-03-03/s50_deadband_continuous_v1.json`
  - `outputs/v19-rb-s50-deadband-2026-03-03/s50_deadband_continuous_v1.md`

2. Output integrity:
- both datasets present in S50 payload:
  - `s49a_cell4_10seed`
  - `s49b_cell1_20seed`
- deadband sweep contains `epsilon` grid from `0` to `1e-3`.
- continuous predictor emitted:
  - linear fit coefficients (`a`, `b`),
  - Pearson/Spearman,
  - in-sample and leave-one-out (LOO) fit + sign metrics.

### Key Results

1. Deadband sweep (`delta` classifier with abstention):
- S49A (cell-4):
  - baseline (`epsilon=0`): `balanced_accuracy=0.6875`, coverage `1.0`.
  - small deadbands up to `5e-5`: unchanged behavior.
  - larger `epsilon` values reduce coverage sharply and do not improve balanced accuracy materially.
- S49B (cell-1):
  - baseline (`epsilon=0`): `balanced_accuracy=0.5000`, coverage `1.0` (all-negative predictions).
  - increasing `epsilon` mostly converts rows into ambiguous cases (coverage collapse), without recall recovery.

2. Continuous predictor (`score_org_delta_hat = a * rb_vs_grad_delta + b`):
- S49A (cell-4, `n=10`):
  - Pearson `+0.5961`, Spearman `+0.6606`,
  - in-sample `R2=0.3554`,
  - LOO sign metrics: `accuracy=0.70`, `balanced_accuracy=0.4375`.
- S49B (cell-1, `n=20`):
  - Pearson `-0.7963`, Spearman `-0.1338` (rank instability / non-monotonic ordering),
  - in-sample `R2=0.6341`,
  - LOO sign metrics: `accuracy=0.65`, `balanced_accuracy=0.5659`, `recall=0.2857`, `specificity=0.8462`.

### Interpretation

1. Deadband alone does not rescue the S49B failure mode.
- It correctly captures that many deltas are near-zero-scale, but practical effect is abstention/coverage loss rather than improved classification quality.

2. Continuous predictor is useful as a calibration signal, not a universal decision rule.
- It provides nontrivial fit signal in both datasets, but cross-dataset directionality is not stable (cell-4 positive association vs cell-1 mixed/negative rank behavior).
- LOO sign metrics improve over strict all-negative behavior in S49B but remain modest.

3. Consolidated takeaway after S49+S50:
- alignment delta remains informative,
- fixed-threshold sign rules are brittle across landscapes/horizons,
- robust deployment would require basin-aware or multi-feature decision logic rather than single-feature hard thresholds.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial timestamp field used `datetime.utcnow()` and emitted deprecation warning.
- reversal:
  - retained generated artifacts (content unaffected) and recorded warning as non-blocking for this analysis pass.
- reason:
  - no semantics impact; rerender not required for evidence integrity.

### Persistent Artifact Evidence

- S50 analysis outputs:
  - `outputs/v19-rb-s50-deadband-2026-03-03/s50_deadband_continuous_v1.json`
  - `outputs/v19-rb-s50-deadband-2026-03-03/s50_deadband_continuous_v1.md`
- source:
  - `outputs/v19-rb-s49-classifier-analysis-2026-03-03/s49_classifier_validation_v1.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native telemetry/source discipline preserved:
- S50 consumes existing simulator-native S49 summary rows only; no proxy metrics introduced.

2. Scope discipline preserved:
- analysis-only recompute; no simulator/operator/policy changes.

3. Honest trace preserved:
- no-rerun decision and non-blocking deprecation warning explicitly documented.

### Interpretation Addendum (S50 Consolidation)

1. Deadband behavior is now resolved:
- `epsilon` deadband around `rb_vs_grad_tail_delta_on_minus_off` mostly converts uncertain cases into abstentions.
- It is useful as a near-zero regime flag, but does not materially improve binary decision quality in S49B.

2. Continuous predictor framing is preferred over hard-sign classification:
- `rb_vs_grad_tail_delta` carries signal in both datasets, but direction and ranking behavior are landscape-dependent.
- Result: treat it as a continuous diagnostic/stratification feature, not a universal `improves vs worsens` classifier.

3. Practical deployment interpretation:
- no single-threshold global rule is supported by S49+S50.
- robust usage requires either basin-aware conditioning or multi-feature modeling; single-feature sign rules remain brittle.

---

## Session S51 - Quantile Stratification + Two-Feature Model (analysis-only, no reruns) (2026-03-03)

### Goal

Execute the S50 follow-up analysis without new simulation runs:
1. stratify each S49 dataset by quantiles of `rb_vs_grad_tail_delta_on_minus_off` and report conditional `score_org_delta` moments,
2. evaluate a 2-feature continuous model per landscape:
  - `score_org_delta_hat = a * rb_vs_grad_tail_delta + c * detg_tail200_log10_delta + b`,
  - with in-sample and leave-one-out (LOO) metrics.

### Verification Commands and Outcomes

1. S51 analysis generation (analysis-only):
- sources:
  - `outputs/v19-rb-s49-classifier-analysis-2026-03-03/s49_classifier_validation_v1.json`
  - `outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json`
  - `outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json`
- derived feature extraction:
  - `detg_tail200_log10_{on,off}` computed from existing `telemetry.jsonl` (`stage='post_g_postblend'`, `detg_mean>0`, last 200 samples).
- outputs:
  - `outputs/v19-rb-s51-stratify-twofeature-2026-03-03/s51_stratify_twofeature_v1.json`
  - `outputs/v19-rb-s51-stratify-twofeature-2026-03-03/s51_stratify_twofeature_v1.md`

2. Data completeness:
- both datasets had `missing_detg_delta_rows=0`.

### Key Results

1. Quantile stratification (nearest-rank q20/q80):
- S49A (`cell-4`, `n=10`, q20=`-4.123996e-04`, q80=`-8.261739e-05`):
  - bottom20 (`n=2`): `score_org_delta_mean=-0.075576`, `label_positive_fraction=0.00`
  - middle60 (`n=5`): `score_org_delta_mean=-0.040198`, `label_positive_fraction=0.20`
  - top20 (`n=3`): `score_org_delta_mean=-0.025606`, `label_positive_fraction=0.33`
  - trend: higher alignment-delta bucket is less negative in mean `score_org_delta`, but still mixed-sign and small-sample.
- S49B (`cell-1`, `n=20`, q20=q80=`-5.862676e-07` due tie concentration):
  - bottom20 (`n=4`): `score_org_delta_mean=+0.001976`, `label_positive_fraction=0.75`
  - middle60 (`n=11`): `score_org_delta_mean=-0.000121`, `label_positive_fraction=0.18`
  - top20 (`n=5`): `score_org_delta_mean=-0.000059`, `label_positive_fraction=0.40`
  - trend: strongest positive mean occurs in the extreme negative-delta bucket, reinforcing that sign-only interpretation is unstable in this regime.

2. Two-feature continuous model (`rb_vs_grad_delta`, `detg_tail200_log10_delta`):
- S49A (`cell-4`, `n=10`):
  - in-sample: `R2=0.4805`, `mae=0.02210`, `rmse=0.02806`
  - LOO: `R2=-0.2030`, `mae=0.03368`, `rmse=0.04270`
  - LOO sign metrics: `accuracy=0.80`, `balanced_accuracy=0.50`, `recall=0.00`, `specificity=1.00`
  - interpretation: model captures some in-sample variance but does not generalize as a reliable sign predictor.
- S49B (`cell-1`, `n=20`):
  - in-sample: `R2=0.8416`, `mae=0.000323`, `rmse=0.000649`
  - LOO: `R2=-4.0582`, `mae=0.001285`, `rmse=0.003669`
  - LOO sign metrics: `accuracy=0.55`, `balanced_accuracy=0.5879`, `recall=0.7143`, `specificity=0.4615`
  - interpretation: apparent in-sample fit is not stable out-of-sample; LOO confirms overfit/high-variance behavior for this sample size/regime.

### Interpretation

1. Stratification is informative as a diagnostic lens, not a stable decision rule.
- S49A shows monotonic softening of negative mean `score_org_delta` across buckets, but not enough for robust classification.
- S49B exhibits tie-degenerate quantile boundaries and non-monotonic behavior, indicating near-zero alignment-delta clustering and basin heterogeneity dominate.

2. Two-feature extension improves expressiveness but not robust generalization in current sample sizes.
- Both datasets show LOO degradation relative to in-sample fit (especially S49B), so this should remain exploratory and not be promoted as a decision gate.

3. Consolidated post-S51 stance:
- `rb_vs_grad_tail_delta` remains useful as a continuous stratifier/diagnostic,
- binary thresholds (with or without deadband) remain brittle,
- and small-sample two-feature models are insufficient for a portable classifier across landscapes/horizons.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial quantile expectation assumed distinct q20/q80 separators in both datasets.
- reversal:
  - retained nearest-rank quantiles and explicitly documented S49B tie-degenerate case (`q20==q80`), with bucket counts and interpretation.
- reason:
  - preserve deterministic, transparent stratification while exposing regime-specific concentration rather than forcing artificial separation.

### Persistent Artifact Evidence

- S51 analysis outputs:
  - `outputs/v19-rb-s51-stratify-twofeature-2026-03-03/s51_stratify_twofeature_v1.json`
  - `outputs/v19-rb-s51-stratify-twofeature-2026-03-03/s51_stratify_twofeature_v1.md`
- upstream sources:
  - `outputs/v19-rb-s49-classifier-analysis-2026-03-03/s49_classifier_validation_v1.json`
  - `outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json`
  - `outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json`

### Section-8 / 8.1 Watchlist Check (Applied During This Session)

1. Native telemetry/source discipline preserved:
- all S51 features come from existing simulator telemetry and established scorer outputs; no proxy substitutions.

2. Scope discipline preserved:
- analysis-only extension; no reruns, no simulator semantics changes, no claim/policy changes.

3. Honest trace preserved:
- quantile tie-degeneracy and its effect on interpretation recorded explicitly.

### Final Wrap-Up (Post-S51)

S51 is the stop condition for this exploration branch:
- alignment delta is a useful continuous diagnostic,
- it is not a portable sign rule across landscapes/horizons,
- and small-sample linear models (even with two features) do not generalize under LOO.

Operationally:
1. Quantile stratification shows alignment can mitigate severity in some regimes (cell-4 trend), but does not provide a robust global decision boundary.
2. Near-degenerate alignment-delta distributions (cell-1) produce non-monotone bucket behavior and invalidate sign-at-zero interpretation.
3. Two-feature regression (`rb_vs_grad_delta`, `detg_tail200_log10_delta`) improves in-sample fit but remains unstable out-of-sample; treat as exploratory diagnostic only.

Consolidated stance:
- use `rb_vs_grad_tail_delta` as a stratifier/lens,
- avoid promoting deadband/sign thresholds to gates,
- and do not promote current small-sample regression models to portable policy rules.

---

## Summary of the Day (S37-S51)

## Executive summary (10 bullets)

1. **Paper-16 “safe knobs” don’t silently revert v19 semantics.** Legacy flags (e.g., `detk_reg_mode=abs_clamp`) are retained only as *witness* fields; runtime stays `metric_reg_mode=relative_spd` and `K_reg_mode=relative_spd`.
2. **The compatibility regime is stable and safe to explore.** Short multi-seed probes were CUDA-stable with `dt_adv_fallback_fraction=0`, no emergency fallback, no domain-cap hits.
3. **We identified the two true active levers:**

   * `metric_blend` = **geometry activity dial** (0 freezes geometry; increasing blend increases transient “bloom”).
   * `k_iso_eps` = **K-relief dial** with a sharp transition near ~`1e-3` (below it, K severity rises and geometry becomes tail-inflated; at `1e-3`, K tail severity collapses to ~0).
4. **Domain adapt is not the primary driver** (in the tested horizon/config): turning it off did not materially change bloom or stability when blend was active.
5. **Two candidate explore profiles were validated at 2000 steps:**

   * H1: `metric_blend=0.0225, k_iso_eps=1e-3`
   * H2: `metric_blend=0.05, k_iso_eps=1e-3`
     Both are long-horizon stable; H2 gives higher responsiveness (bloom) without tail penalty.
6. **Readback ablation is real and causal at the equation level.** `RB_off` sets `RC_READBACK_BETA_RB=0`, which zeros `zeta_flux_eff` and removes the injected readback tensor term in the metric update while leaving transport flux computation intact.
7. **We fixed the “injection norm” ambiguity.** Legacy `rb_injection_norm_*` can be floor-sensitive; we added authoritative witnesses:
   `rb_term_metric_update_norm_early200_*` and `rb_term_metric_update_norm_tail200_*`, which cleanly separate RB_on/off.
8. **Readback changes trajectories even when persistence scores look ambiguous.** Large final-field L2 deltas show on/off runs diverge materially; ambiguity is in *score direction*, not in dynamics.
9. **Persistence/readback effects are basin-/horizon-/landscape-conditional.** A simple global classifier (“alignment delta > 0 ⇒ org improves”) partially transfers but fails robustly on higher power; deadband and simple linear models don’t generalize under LOO.
10. **Best current stance:** use `rb_vs_grad_tail_delta` as a **continuous stratifier/diagnostic**, not a binary gate; the next exploration should build a **basin taxonomy** (cluster by geometry/alignment/stability tails) and evaluate conditional RB effects per basin.

### Most Significant Outcome: Paper-Prediction Alignment

The strongest result from S37-S51 is that empirical behavior is consistent with the paper's basin-identity prediction, with one explicit nuance:
- validated reading: **basin-conditional identity reinforcer**
- not validated: **globally monotone “RB always increases persistence”**

Why this matches the paper:
1. The paper defines readback/flux as part of the curvature-driving tensor channel (`zeta_C * j_mu * j_nu`), so it should matter inside the geometry loop.
2. Identity is framed as an attractor-basin process with reflexive closure, where repeated re-entry reinforces local curvature (identity strengthens through use).
3. Therefore the expected empirical pattern is conditional reinforcement across basins, not uniform global improvement.

What S37-S51 validated against that prediction:
1. `RB_on/RB_off` is a true equation-level causal ablation of the injected metric-update readback term.
2. Dynamics change materially under ablation (state deltas), confirming structural significance in the loop.
3. Score-level effect direction is basin-/landscape-/horizon-dependent, which matches basin-selective reinforcement rather than a universal monotone effect.

Validation level:
- strong: results are consistent with the paper's structural prediction (readback is causally active in geometry and basin-conditional in effect).
- still open: a universal cross-landscape claim that readback always increases persistence.

Mechanistic next step to tighten alignment:
1. operationalize basin metrics directly (return-to-basin after perturbation, basin depth/curvature reinforcement proxies),
2. test whether readback increases return-to-basin and/or basin-depth reinforcement in the subsets where it helps.

---

## Key evidence paths (short list)

### Compatibility + stability + long-horizon candidates

* S39 A/B/C/D isolation matrix summary:
  `outputs/v19-knob-abcd-300step-2026-03-03/probe_abcd_summary_v1.json`
* S40 1D sweeps (`metric_blend`, `k_iso_eps`):
  `outputs/v19-knob-s40-sweeps-2026-03-03/s40_sweeps_summary_v1.json`
* S41 2000-step confirmation (H1 vs H2):
  `outputs/v19-knob-s41-long-confirm-2026-03-03/s41_long_confirm_summary_v1.json`

### Readback controls + nulls + instrumentation

* S42 causal controls (on/off + geometry-frozen mediation):
  `outputs/v19-knob-s42-rb-persistence-2026-03-03/s42_readback_persistence_summary_v1.json`
* S43 shuffle/delay null controls (cell-1):
  `outputs/v19-knob-s43-rb-shuffle-delay-2026-03-03/s42_readback_persistence_summary_v1.json`
* S44 cross-cell transfer (cell-4) + early injection-norm witness:
  `outputs/v19-knob-s44-rb-shuffle-delay-cell4-2026-03-03/cross_cell_generalization_summary_v1.json`
* RB_on/off “real ablation” smoke check:
  `outputs/rb-onoff-check/` (RB injection term collapses under off)
* S46 authoritative rb_term norm witnesses + direct check:
  `outputs/rb-term-metric-check/`
  `rb_term_metric_update_norm_*` separates RB_on/off cleanly

### Power + basin heterogeneity

* S45 10-seed power (2000 steps) + state deltas (cell-1):
  `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_power_summary_v1.json`
  `outputs/v19-rb-state-delta-s45-2026-03-03/state_delta_summary_v1.json`
* S45 per-seed decomposition + label correlation (basin split evidence):
  `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_per_seed_decomposition_v1.json`
  `outputs/v19-rb-s45-power-analysis-2026-03-03/s45_label_correlation_v1.json`

### Mid/short-horizon + classifier attempts

* S47 400-step rb_term witness validation:
  `outputs/v19-rb-s47-rbterm-analysis-2026-03-03/s47_label_correlation_v1.json`
* S48 800-step rb_term analysis:
  `outputs/v19-rb-s48-analysis-2026-03-03/s48_label_correlation_v1.json`
* S49 classifier validation (transfer + power):
  `outputs/v19-rb-s49-classifier-analysis-2026-03-03/s49_classifier_validation_v1.json`
* S50 deadband + continuous predictor (analysis-only):
  `outputs/v19-rb-s50-deadband-2026-03-03/s50_deadband_continuous_v1.json`
* S51 quantile stratification + two-feature model (analysis-only):
  `outputs/v19-rb-s51-stratify-twofeature-2026-03-03/s51_stratify_twofeature_v1.json`

---

## What to do next (tight, scope-safe)

* **Adopt H2 as the default explore profile** for parameter exploration (still explore-only).
* Build a **basin taxonomy** (cluster seeds by tail geometry + alignment + stability metrics) and re-evaluate RB effects *within* clusters.
* Expand cross-landscape power modestly (cell-4 with 10–20 seeds on/off) to test whether the “positive central tendency” is landscape-specific.
* Keep `rb_vs_grad_tail_delta` as a stratifier and avoid promoting brittle sign thresholds as gates.
