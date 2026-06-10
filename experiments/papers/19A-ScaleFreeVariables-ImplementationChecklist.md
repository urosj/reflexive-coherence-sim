# **Scale-Free Variables Implementation Checklist (Paper-19A)**

Date: 2026-03-01

Companion to:
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`
- `experiments/papers/18D-ParameterSweep-ExperimentationLog.md`

Program scope:
- Deliver `v19` as a new simulator generation with scale-free guard semantics and severity-native claim gating.
- Keep `v18` frozen and audit-valid for prior result families.
- Integrate `v19` into the Paper-18 sweep machinery without mode explosion.

Policy:
- New generation, not a `v18` runtime mode.
- Claim-fail gates must use native severity telemetry; inferred proxy metrics are diagnostic-only.
- Policy and threshold changes must be versioned with new IDs; no silent edits.
- Cross-family boundary (`v18` vs `v19`) is strict by default; explicit opt-in required for cross-generation compare.
- Stiffness valve is mandatory:
  - Bucket A (hard integrity rules) may block claims,
  - Bucket B (soft exploration guidance) must not block exploration runs.
- Validity levels are mandatory and explicit in outputs:
  - `valid` (claim-eligible),
  - `warning` (analysis may continue, `claim_eligible=false`),
  - `invalid` (must stop due to hard integrity/numerical failure).
- Development trace is mandatory during implementation (same discipline as Paper-18A):
  - every non-trivial decision/change must be recorded with date, rationale, alternatives considered, and evidence paths,
  - checklist status updates must include artifact references proving the claim,
  - no section is marked done without reproducible evidence in committed docs/artifacts.

---

## **Pre-Coding Guardrails (Must Complete First)**

- [x] Add `v19_guard_schema_smoke` test (small grid, few steps) that asserts:
  - native `*_scale` fields are in `(0,1]`,
  - native `*_severity` fields are in `[0,1)`,
  - `fallback_triggered` witness semantics match fallback counters,
  - claim-gate allowlist hard-errors when a disallowed metric is wired as claim-fail input.
- [x] Add `v19_bucket_valve_smoke` with three required outcomes:
  - missing native telemetry -> `invalid` + hard stop,
  - fallback nonzero but below threshold -> `warning` + `fallback_triggered=true` + continue + `claim_eligible=false`,
  - clean case -> `valid` + `claim_eligible=true`.
- [x] Define one canonical golden calibration bundle path:
  - `experiments/policies/calibration/v19/golden/`.
- [x] Policy builder must emit a single canonical JSON blob in that path with:
  - calibration envelope set,
  - calibration seeds,
  - robust-stat method,
  - resolved thresholds,
  - source hashes/policy IDs/date.
- [x] Campaign machinery must copy the exact calibration JSON blob into campaign reports for every claim run.

**Acceptance**
- `v19_guard_schema_smoke` passes and fails for known-bad fixtures as expected.
- `v19_bucket_valve_smoke` passes all three validity-level cases.
- Any claim report can answer "which calibration was used?" from a single copied JSON blob.

### Pre-Coding Guardrails Evidence Addendum (2026-03-02)

- Implemented authoritative helper module:
  - `experiments/scripts/p19_guardrails.py`
  - scope: native guard schema/range checks, claim-fail allowlist checks, Bucket A/B valve evaluation, single validity mapper, calibration bundle contract I/O.
- Implemented shared helper consumption in campaign phases:
  - `experiments/scripts/run_p18_campaign.py`
  - consumed by `1C` (`_evaluate_baseline_health`), `2A` robustness rows, and `2D` operator diagnostics rows.
- Added required smoke tests:
  - `tests/test_v19_guard_schema_smoke.py`
  - `tests/test_v19_bucket_valve_smoke.py`
- Added canonical calibration bundle path + canonical JSON blob:
  - `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v1.json`
- Wired calibration-copy machinery in campaign code:
  - `run_p18_campaign._copy_v19_calibration_bundle_to_reports(...)`
  - claim runs in v19 family now emit:
    - `reports/<bundle_id>.copied.json`,
    - `reports/v19_claim_calibration_copy.json`.

Verification commands and outcomes:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py`
  - result: `5 passed`.
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py`
  - result: `9 passed`.
- `./venv/bin/python -m py_compile experiments/scripts/run_p18_campaign.py experiments/scripts/p19_guardrails.py`
  - result: success.
- calibration copy smoke:
  - command: `PYTHONPATH=experiments/scripts ./venv/bin/python - <<'PY' ... run_p18_campaign._copy_v19_calibration_bundle_to_reports(...) ... PY`
  - artifact root: `outputs/v19-guardrails-calibration-copy-smoke/reports/`
  - outputs:
    - `outputs/v19-guardrails-calibration-copy-smoke/reports/v19_claim_calibration_bundle_v1.copied.json`,
    - `outputs/v19-guardrails-calibration-copy-smoke/reports/v19_claim_calibration_copy.json`.

---

## **0) Lineage Freeze and Identity Contract**

- [x] Freeze and document `v18` semantics as unchanged baseline family.
- [x] Create `simulation-v19-cuda.py` lineage declaration with explicit parent (`v18`) and semantic deltas.
- [x] Ensure simulator-family identity is emitted in authoritative artifacts:
  - `sim_version`,
  - script identity hash/commit,
  - envelope hash inputs.
- [x] Enforce default block on cross-generation comparison unless policy explicitly enables it.

**Acceptance**
- `v18` and `v19` artifacts can be separated deterministically by metadata only.
- Cross-generation comparison attempts fail by default with explicit reason code.

### Lineage/Boundary Evidence Addendum (2026-03-02)

- Implemented default-deny cross-family boundary in crosspaper (`3B`) entrypoint:
  - `experiments/scripts/run_p18_crosspaper_checks.py`
  - new failure code: `failed_cross_family_compare_blocked`
  - explicit opt-in switch: `crosspaper.allow_cross_sim_family=true`
  - policy default: `experiments/scripts/manifests/p18_crosspaper_policy_v1.json` -> `cross_family_rules.allow_cross_sim_family_default=false`
  - evidence fields now emitted in 3B artifacts/digest:
    - `campaign_sim_family`, `reference_sim_family`, `allow_cross_sim_family`, `cross_family_opt_in`.
- Added compare-side (nightly `3C`) boundary check and policy control:
  - `experiments/scripts/run_p18_nightly_smoke.py`
  - `experiments/scripts/manifests/p18_nightly_policy_v1.json` adds `allow_cross_sim_family_compare=false`
  - mismatch category `cross_family` maps to `failed_cross_family_compare_blocked`.
- Hardened family identity lane derivation for lock/hash inputs:
  - `experiments/scripts/p18_manifest.py` now infers `simulator_lane` from `envelope.sim_script` instead of hardcoded `v18`.

Verification commands and outcomes:
- `./venv/bin/python -m pytest -q tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_p18_manifest_simulator_lane.py`
  - result: pass.
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_p18_manifest_simulator_lane.py`
  - result: `18 passed`.
- `./venv/bin/python -m py_compile experiments/scripts/p18_manifest.py experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py experiments/scripts/run_p18_crosspaper_checks.py experiments/scripts/run_p18_nightly_smoke.py`
  - result: success.

Persistent artifact evidence (outputs):
- default-deny negative:
  - `outputs/v19-cross-family-boundary-smoke/block-default/run_status.json`
- explicit opt-in positive:
  - `outputs/v19-cross-family-boundary-smoke/opt-in-explore/campaign/reports/3B.crosspaper_verdict.json`
  - `outputs/v19-cross-family-boundary-smoke/opt-in-explore/campaign/reports/3B.crosspaper_envelope_mapping.json`
  - `outputs/v19-cross-family-boundary-smoke/opt-in-explore/campaign/reports/3B.done.json`
  - `outputs/v19-cross-family-boundary-smoke/summary.json`

### Pre-Sim Interface Freeze Addendum (2026-03-02)

- Canonical telemetry namespace/schema contract locked in guardrails:
  - `experiments/scripts/p19_guardrails.py`
  - required key registry now includes `guard_schema_version` plus canonical aggregate keys.
  - alias/rename guard added (for example `V_guard_*` rejected in v19 schema).
- Aggregation boundary tightened:
  - range/consistency checks now operate on canonical aggregate keys only (no broad campaign reinterpretation of arbitrary telemetry fields).
- v19 claim-lane identity contract tightened:
  - runtime identity checks for active v19 require:
    - `sim_version`,
    - `sim_family`,
    - `sim_script`,
    - `sim_script_name`,
    - `sim_script_hash`,
    - `guard_schema_version`.
  - missing identity now maps to `invalid` with reason `failed_v19_identity_incomplete`.
- v19 threshold contract gate added:
  - active v19 lanes now require threshold payload to contain:
    - `v19_bucket_valve`,
    - `v19_calibration_bundle.bundle_id`.
  - missing contract maps to `invalid` with reason `failed_v19_threshold_contract`.
- Guard semantics/schema compatibility lock added:
  - `J_guard_mode` incompatible with `guard_schema_version=v19_guard_v1` is rejected (protects against unversioned hard-radial -> rational-saturation drift).

Verification commands and outcomes:
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_p18_manifest_simulator_lane.py`
  - result: pass.
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_p18_manifest_simulator_lane.py`
  - result: `22 passed`.
- `./venv/bin/python -m py_compile experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py experiments/scripts/p18_manifest.py experiments/scripts/run_p18_crosspaper_checks.py experiments/scripts/run_p18_nightly_smoke.py`
  - result: success.

Persistent artifact evidence:
- `outputs/v19-pre-sim-contract-smoke/summary.json`

### Section-0 Completion Addendum (2026-03-02)

- Added explicit lineage-freeze artifacts:
  - simulator scaffold declaration:
    - `simulations/active/simulation-v19-cuda.py`
    - declares parent linkage to `simulation-v18-cuda.py`, parent hash lock, and semantic-delta state (`lineage_scaffold_only`).
  - lineage freeze contract JSON:
    - `experiments/policies/lineage/v19/v19_lineage_freeze_v1.json`
    - records parent/child script hashes and freeze rationale.
- Extended lock-manifest identity emission:
  - `experiments/scripts/p18_manifest.py` now writes into lock payload:
    - `sim_family`,
    - `sim_version`,
    - `envelope.sim_family`,
    - `envelope.sim_script_name`,
    - `envelope.sim_script_hash`,
    - while preserving envelope-hash identity inputs with `simulator_lane` derived from script family.
- Added explicit identity contract tests:
  - `tests/test_v19_lineage_freeze_contract.py`,
  - `tests/test_v19_identity_artifact_contract.py`,
  - updated `tests/test_p18_manifest_simulator_lane.py` with lock-manifest v19 identity assertions.

Verification commands and outcomes:
- `./venv/bin/python -m pytest -q tests/test_v19_lineage_freeze_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_identity_artifact_contract.py tests/test_v19_family_activation_contract.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py`
  - result: `23 passed`.
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_identity_artifact_contract.py`
  - result: `26 passed`.
- `./venv/bin/python -m py_compile experiments/scripts/p18_manifest.py experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py experiments/scripts/run_p18_crosspaper_checks.py experiments/scripts/run_p18_nightly_smoke.py simulations/active/simulation-v19-cuda.py`
  - result: success.

Persistent artifact evidence:
- `outputs/v19-lineage-freeze-smoke/summary.json`

### Section-0 Edge-Hardening Addendum (2026-03-02)

- Hardened claim-path identity enforcement (authoritative payload surfaces):
  - `experiments/scripts/run_p18_campaign.py`
  - new shared validator: `_assert_payload_sim_identity(...)`
  - claim entry gate now requires lock-matching `sim_identity` in:
    - `campaign_verdict.json`,
    - `campaign_digest.json`.
  - prerequisite done markers now require non-empty `sim_identity` tuple (`sim_family`, `sim_version`, `sim_script`, `sim_script_name`, `sim_script_hash`).
- Extended done-surface identity stamping:
  - `experiments/scripts/p18_manifest.py` (`1A.done.json`)
  - `experiments/scripts/run_p18_campaign.py` (`1B/1C/1D/2A/2B/2B.explore/2C*/2D/2D1 done`)
  - `experiments/scripts/run_p18_crosspaper_checks.py` (`3B.done.json`)
  - `experiments/scripts/run_p18_nightly_smoke.py` (`1A.done.json`, `3C.done.json`).
- Added scaffold wrapper semantics tests:
  - `tests/test_v19_lineage_freeze_contract.py`
  - verifies:
    - `compile(..., filename=<v19 script>)` identity preservation,
    - `exec` globals (`__name__`, `__file__`, `__package__`, `__cached__`) match script-mode expectations,
    - parent integrity check executes before parent script read.
- Added payload identity validator tests:
  - `tests/test_v19_identity_artifact_contract.py`
  - validates hard failure on missing/mismatched `sim_identity`.
- Extended manifest lock test with done-surface identity assertion:
  - `tests/test_p18_manifest_simulator_lane.py`.

Verification commands and outcomes:
- `./venv/bin/python -m pytest -q tests/test_v19_lineage_freeze_contract.py tests/test_v19_identity_artifact_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_v19_family_activation_contract.py tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py`
  - result: `29 passed`.
- `./venv/bin/python -m py_compile experiments/scripts/p18_manifest.py experiments/scripts/run_p18_campaign.py experiments/scripts/run_p18_crosspaper_checks.py experiments/scripts/run_p18_nightly_smoke.py simulations/active/simulation-v19-cuda.py`
  - result: success.

Persistent artifact evidence:
- identity-only parity witness:
  - `outputs/v19-lineage-parity-smoke/identity_only_diff.json`
  - `normalized_equal=true` after identity-key normalization (`sim_version`, `homeostat_config_json`).
- stricter path-normalized sanity witness (homeostat path normalized, not dropped):
  - `outputs/v19-lineage-parity-smoke/identity_only_diff_path_normalized.json`
  - normalization rule: `homeostat_config_json -> $REPO/outputs/readback-telemetry/homeostat_config/<content_hash>.json`
  - result: `normalized_equal=true`.

---

## **1) Core Operator Deltas (v19 Simulator)**

- [x] Replace `J` axis hard clip with radial magnitude clamp (direction-preserving).
- [ ] Optional fallback (evidence-triggered): smooth rational radial saturation for `J` with native scale/severity telemetry and bounded output.
- [x] Replace velocity fixed-cap semantics with v19 guard semantics (radial/adaptive as specified in Paper-19).
- [x] Remove fixed `C_max` hard cap from primary path; keep hard non-negativity.
- [x] Rework metric/`K` regularization to relative (scale-aware) forms; keep emergency containment only as last resort.
- [x] Keep emergency containment explicit and countable (not silent).

**Acceptance**
- No primary axis-wise clamp for `J`/`v` in `v19`.
- `C` non-negativity is preserved without fixed absolute upper cap in primary path.
- Smoke runs (`64`, `128`, `512`) complete without new numerical regressions.

---

## **2) Native Telemetry Contract**

- [x] Emit per-step native guard telemetry for claim-relevant guards:
  - `J_guard_scale_*`, `J_guard_severity_*`,
  - `v_guard_scale_*`, `v_guard_severity_*` (if velocity guard active),
  - `C_emergency_fallback_frac`, `C_emergency_fallback_severity_*`,
  - metric/`K`/homeostat/identity severity fields from Paper-19 scope.
- [x] Enforce a single severity definition:
  - `severity = 1 - scale`, `scale in (0,1]`.
- [x] Ensure `J_guard_scale` is emitted from the active guard operator itself (hard radial or rational saturation), never inferred downstream.
- [x] For rational saturation path, enforce numerical safety:
  - `r = sqrt(|J|^2 + eps)`,
  - `scale` clipped to `(0,1]` under float noise,
  - FP32 evaluation for `r/scale` under mixed precision before cast-back.
- [x] Emit row-level non-silent fallback witness when emergency fallback is nonzero:
  - `fallback_triggered=true` (or equivalent status field).
- [x] Add telemetry schema validation in campaign ingestion.

**Acceptance**
- Missing required v19 telemetry causes hard fail before claim-gate evaluation (`failed_missing_guard_telemetry` or equivalent).
- Severity aggregates used in policy match simulator-native definitions exactly.

### Section-1 Step-1/2/3/4/5 Evidence Addendum (2026-03-02)

- Implemented Section-1 operator deltas in simulator:
  - `simulations/active/simulation-v19-cuda.py`
  - step-1: `J` hard radial guard with native severity aggregates.
  - step-2: emergency fallback telemetry + non-silent witness.
  - step-3: velocity guard changed from axis clip to adaptive radial (`v_guard_mode=adaptive_radial_p95`) with native severity aggregates.
  - step-4: fixed `C_max` cap removed from primary dynamics; primary path now enforces non-negativity only (`C>=0`) with emergency absolute containment retained for non-finite fallback.
  - step-5: metric and `K` regularization moved to relative scale-aware SPD semantics (`v19_metric_reg_relative_spd_v1`, `v19_k_reg_relative_spd_v1`) with native severity/fallback telemetry.
- Canonical emission-point decision (locked):
  - authoritative aggregate emission remains simulator `run_summary` payload; per-step rows are witness/diagnostic only.
- Campaign ingestion updated for native velocity guard metrics:
  - `experiments/scripts/run_p18_campaign.py`
  - reads `v_guard_*` from simulator run summary without recomputing scale/severity.
  - claim-fail use of `v_guard_*` remains explicitly disabled (`v_guard_claim_gate_enabled=false`) until dedicated calibration.
- Velocity quantile/determinism/provenance hardening:
  - deterministic nearest-rank quantile helper:
    - `simulations/helpers/v19_guard_math.py`
  - simulator now records:
    - `v_guard_quantile_q`,
    - `v_guard_quantile_method`,
    - `v_guard_reference_stat`,
    - `v_guard_stage`,
    - `v_guard_radius_floor`,
    - `v_guard_floor_active_frac`,
    - `v_guard_nonfinite_input_frac_*`.
- Guard schema validation expanded for active velocity guard:
  - `experiments/scripts/p19_guardrails.py`
  - missing velocity provenance now maps to contract violation.
- Lineage freeze checkpoint versioned for Section-1 completion:
  - `experiments/policies/lineage/v19/v19_lineage_freeze_v4.json`
  - keeps v1/v2/v3 historical and records Section-1 completion state + child hash.

Verification commands and outcomes:
- `./venv/bin/python -m py_compile simulations/active/simulation-v19-cuda.py experiments/scripts/run_p18_campaign.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_simulator_guard_telemetry.py`
  - result: success.
- `./venv/bin/python -m pytest -q tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py`
  - result: `3 passed`.
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_identity_artifact_contract.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py tests/test_v19_simulator_guard_telemetry.py`
  - result: `28 passed`.
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_identity_artifact_contract.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_guard_math_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py tests/test_p18_manifest_simulator_lane.py tests/test_compare_cross_family_boundary.py tests/test_compare_cross_family_nightly.py`
  - result: `35 passed`.
- scale smoke acceptance commands:
  - `./venv/bin/python simulations/active/simulation-v19-cuda.py --headless --no-vispy --headless-steps 8 --nx 64 --ny 64 --snapshot-interval 100 --storage-mode memory --seed 1`
  - `./venv/bin/python simulations/active/simulation-v19-cuda.py --headless --no-vispy --headless-steps 6 --nx 128 --ny 128 --snapshot-interval 100 --storage-mode memory --seed 1`
  - `./venv/bin/python simulations/active/simulation-v19-cuda.py --headless --no-vispy --headless-steps 3 --nx 512 --ny 512 --snapshot-interval 100 --storage-mode memory --seed 1`
  - result: all complete successfully (CPU sandbox) with telemetry + run summaries.

Persistent artifact evidence:
- `outputs/v19-section1-core-operator-smoke/summary.json`
- runtime telemetry source directory:
  - `outputs/v19-section1-telemetry-smoke/`
  - `outputs/v19-section1-determinism-smoke/`
- scale smoke summary:
  - `outputs/v19-section1-scale-smoke/summary.json`

### Section-2 Native Telemetry Contract Evidence Addendum (2026-03-02)

- Extended simulator-native telemetry emission for claim-relevant guard families:
  - `simulations/active/simulation-v19-cuda.py`
  - per-step witness fields (stage `post_closure`) now include:
    - `metric_reg_severity_mean_step`, `metric_reg_severity_p95_step`, `metric_reg_fallback_frac_step`,
    - `K_reg_severity_mean_step`, `K_reg_severity_p95_step`, `eig_shift_rel_mean_step`, `eig_shift_rel_max_step`,
    - `homeostat_sat_severity_step`, `domain_scale_cap_severity_step`,
    - `I_cap_severity_step`, `I_birth_gate_pressure_step`.
  - run-summary native severity aggregates/provenance now include:
    - `homeostat_sat_severity_mean/p95`,
    - `domain_scale_cap_severity_mean/p95`,
    - `I_cap_severity_mean/p95`,
    - `I_birth_gate_pressure_mean/p95`,
    - policy/provenance IDs for homeostat and identity severity definitions.
- Hardened native J-guard emission path:
  - `simulations/active/simulation-v19-cuda.py`
  - `J_guard_scale` now comes from a single active-operator helper (`hard_radial` / `rational_saturation_p2`) and emits `J_guard_mode` plus rational parameters (`J_guard_rational_p`, `J_guard_radius_eps`) in telemetry.
  - Numerical safety contract implemented for rational branch:
    - FP32 radius/ratio path,
    - explicit epsilon in radius,
    - scale finite-check + clip to `[0,1]` before cast-back.
- Tightened v19 schema contract required keys and provenance in shared helper:
  - `experiments/scripts/p19_guardrails.py`
  - required metric set now includes native metric/K/homeostat/identity severity aggregates.
  - added provenance contract checks for:
    - homeostat severity policy IDs,
    - identity severity policy IDs/fractions.
- Campaign ingestion now forwards these native fields without recomputation:
  - `experiments/scripts/run_p18_campaign.py`
  - extracts and propagates homeostat/identity severity fields and provenance from simulator `run_summary`.

Verification commands and outcomes:
- `./venv/bin/python -m py_compile simulations/active/simulation-v19-cuda.py experiments/scripts/p19_guardrails.py experiments/scripts/run_p18_campaign.py tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
  - result: success.
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_family_activation_contract.py`
  - result: `14 passed`.
- `./venv/bin/python -m pytest -q tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
  - result: `2 passed`.
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_guard_math_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_simulator_velocity_quantile_determinism.py`
  - result: `25 passed`.

Persistent artifact evidence:
- per-step/native guard telemetry stream:
  - `outputs/v19-section1-telemetry-smoke/`
- determinism witness with updated native field subset:
  - `outputs/v19-section1-determinism-smoke/`
- calibration-readiness sanity audit:
  - `outputs/v19-section2-calibration-readiness-audit/summary.json`

### **2.1) Cap Replacement Matrix (Paper-19 High-Impact Variables)**

This is the explicit "what replaced what" mapping for the cap/floor list in
`19-ScaleFreeVariables-GapAndPlan.md` Section "High-Impact Variables and v19 Treatment".

| Cap family (Paper-19 list) | v18 behavior | v19 replacement / handling (current defaults) | Native telemetry / provenance | Implementation state + evidence |
|---|---|---|---|---|
| Metric hard caps/floors (`G_ABS_MAX`, `DETG_MIN`, `DETG_MAX`) | component clamp + absolute determinant floor/cap in metric regularization | relative SPD regularization (`detg_ref` robust median, relative det floor/cap bands, trace-relative eigenfloor/eigenshift); absolute fallback kept only for non-finite containment | `metric_reg_severity_mean/p95`, `metric_reg_fallback_frac`, metric regularizer policy ID | Implemented in Section-1 step-5; see Section-1 Evidence Addendum and `19D` Session S9 decisions |
| Velocity fixed cap (`vel_max_cap`) | axis-wise absolute velocity clipping | adaptive radial guard (`v_guard_mode=adaptive_radial_p95`), radius from `p95(|v|) * multiplier` with floor/eps | `v_guard_scale_mean/p95`, `v_guard_severity_mean/p95`, `v_guard_quantile_*`, `v_guard_radius_*`, `v_guard_stage` | Implemented in Section-1 step-3; see Section-1 Evidence Addendum and `19D` Session S7 decisions |
| Flux clip (`Jx/Jy` hard clip) | per-axis clipping to fixed band | direction-preserving hard radial guard (`J_guard_mode=hard_radial`) with native scale/severity; rational mode safety implemented but not adopted in claim defaults | `J_guard_scale_mean/p95`, `J_guard_severity_mean/p95`, `J_guard_mode`, `J_guard_radius_max`, optional rational params | Implemented in Section-1 step-1; rational adoption remains optional (unchecked A/B item in Section-5) |
| Coherence upper cap (`C_max=5`) | repeated hard clamp to `[0, C_max]` | primary path now enforces non-negativity only; fixed upper cap removed; emergency absolute containment retained only in non-finite branch | `C_emergency_fallback_frac`, `C_emergency_fallback_severity_*`, row/campaign `fallback_triggered` | Implemented in Section-1 step-4; see Section-1 Evidence Addendum and `19D` Session S9 decisions |
| `K` regularization floors/shifts (`DETK_MIN`, `EIG_MIN`, `EIG_SHIFT_MAX`) | mostly absolute determinant/eigen floors and shift limits | relative SPD regularization (local-trace-relative eigenfloor/eigenshift cap, relative determinant floor) | `K_reg_severity_mean/p95`, `eig_shift_rel_mean/max`, `k_reg_policy_id` | Implemented in Section-1 step-5; see Section-1 Evidence Addendum and `19D` Session S9 decisions |
| Domain/homeostat clipping (`homeostat_cap`, domain scale clamp) | bounded controller with explicit cap/clamp witnesses | no mode explosion added; claim interpretation moved to native saturation severity/provenance surfaces rather than binary cap-hit semantics | `homeostat_sat_severity_mean/p95`, `domain_scale_cap_severity_mean/p95`, `homeostat_*_policy_id`, stage pins | Addressed in Section-2 native telemetry contract + policy ingestion; see Section-2 Evidence Addendum and `19D` Session S10 decisions |
| Identity mass caps/scales (global cap + birth-gate fractions) | init-derived cap/fraction controls with hard gating behavior | claim interpretation moved to native identity-cap/birth-pressure severity surfaces; campaign remains pass-through (no downstream derivation) | `I_cap_severity_mean/p95`, `I_birth_gate_pressure_mean/p95`, identity policy/fraction provenance | Addressed in Section-2 native telemetry contract; derivation reversal logged in `19D` Session S10 |

---

## **3) Paper-18 Machinery and Policy Updates**

- [x] Add v19 policy IDs for:
  - baseline health (`claim` envelope-calibrated),
  - robustness (`2A`) severity-based guard criteria,
  - operator regime (`2D`) severity-based criteria.
- [x] Update claim gate evaluator allowlist:
  - only native severity/stability metrics can fail claim gates.
- [x] Enforce disallowed claim-fail inputs:
  - inferred proxy metrics (`source=inferred_proxy`) -> hard error,
  - `p2r_*` as hard-fail metric -> hard error unless explicitly `warn_only`.
- [x] Keep `hit_frac` metrics as diagnostic-only in v19 claim path.
- [x] Ensure `2C1/2C2` and campaign verdicts consume native v19 telemetry fields.
- [x] Implement one authoritative validity-mapping helper (single source of truth) consumed by `1C`, `2A`, and `2D`.
- [x] Implement explicit validity-level mapping in verdict outputs:
  - Bucket-A failures -> `invalid`,
  - Bucket-B issues -> `warning` + `claim_eligible=false`,
  - no warnings/failures -> `valid`.
- [x] Ensure `warning` does not block explore-chain execution or downstream diagnostics.
- [x] Enforce control-flow contract in campaign driver:
  - stop only on `invalid`,
  - continue on `warning` with `claim_eligible=false`.

**Acceptance**
- `2A` no longer fails solely due to micro-clip hit inflation when severity is low.
- Clamp-dominated runs with high severity still fail deterministically.
- Claim gate input allowlist violations fail fast with explicit reason.
- Validity-level behavior is deterministic and visible in authoritative reports.
- `1C`, `2A`, and `2D` report consistent validity outcomes for equivalent inputs.

### Section-3 Machinery/Policy Evidence Addendum (2026-03-02)

- Added Section-3 calibration sweep entrypoint (deterministic run IDs + canonical output root):
  - `experiments/scripts/run_v19_calibration_sweep.py`
  - canonical root: `outputs/v19-calibration-s3/<calib_id>/...`
  - deterministic grid default: `{nx in [64,128,512]} x {seed in [1,42,43]}`.
- Added Section-3 calibration bundle builder + integrity verifier:
  - `experiments/scripts/build_v19_calibration_bundle.py`
  - outputs:
    - `reports/v19_calibration_table.json`
    - `reports/v19_calibration_bundle_build_record.json`
    - frozen bundle in `experiments/policies/calibration/v19/golden/<bundle_id>.json`.
- Added policy/threshold wiring for v19 claim contract:
  - `experiments/scripts/manifests/p18_policy_ids_v1.json`
    - `baseline_health_policy_id_default_v19`,
    - `v19_claim_calibration_policy_id_default`,
    - `v19_robustness_policy_id`,
    - `v19_operator_regime_policy_id`.
  - `experiments/scripts/manifests/p18_thresholds_v1.json`
    - `v19_calibration_bundle.policy_id`,
    - policy-keyed map `v19_calibration_policies`,
    - `p19_baseline_health_claim_calibrated_v1` baseline policy entry.
  - `experiments/scripts/manifests/p19_operator_regime_severity_v1.json`
  - `experiments/scripts/manifests/p19_robustness_severity_v1.json`
- Enforced policy->bundle and semantic pin contract in campaign code:
  - `experiments/scripts/run_p18_campaign.py`
  - active v19 rows now require:
    - runtime calibration policy id,
    - threshold policy entry for that id,
    - bundle-id match,
    - required runtime semantic pins; mismatch => `failed_v19_calibration_semantic_mismatch` (`invalid`).
- Updated v19 baseline policy defaulting for lock manifests:
  - `experiments/scripts/p18_manifest.py`
  - v19 envelopes without explicit baseline policy now default to `p19_baseline_health_claim_calibrated_v1`.

Verification commands and outcomes:
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py`
  - result: `4 passed`.
- `./venv/bin/python -m pytest -q tests/test_v19_family_activation_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_calibration_copy_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_v19_velocity_claim_gate_calibration_contract.py`
  - result: `20 passed`.
- `./venv/bin/python -m pytest -q tests/test_v19_guard_schema_smoke.py tests/test_v19_bucket_valve_smoke.py tests/test_v19_allowlist_phase_contract.py tests/test_v19_warning_propagation_contract.py tests/test_v19_calibration_copy_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_velocity_claim_gate_calibration_contract.py`
  - result: `31 passed`.

Persistent Section-3 artifacts:
- sweep plan:
  - `outputs/v19-calibration-s3/section3-sweep-plan/reports/v19_calibration_run_plan.json`
  - `outputs/v19-calibration-s3/section3-sweep-plan/reports/v19_calibration_run_index.json`
  - includes pinned run-contract fields (`guard_schema_version`, `v_guard_quantile_method`, `metric_reg_policy_id`, `k_reg_policy_id`, `v_guard_claim_gate_enabled`).
  - sweep runner now default-denies non-empty `calib_id` root reuse unless `--allow-reuse-calib-id`.
- bundle build smoke:
  - `outputs/v19-calibration-s3/section3-bundle-smoke/reports/v19_calibration_table.json`
  - `outputs/v19-calibration-s3/section3-bundle-smoke/reports/v19_calibration_bundle_build_record.json`
- consolidated section-3 smoke summary:
  - `outputs/v19-section3-machinery-smoke/summary.json`
- section-3 edge hardening summary:
  - `outputs/v19-section3-edge-hardening/summary.json`
- lineage resync (v5) summary:
  - `outputs/v19-lineage-freeze-resync-v5/summary.json`
- canonical bundle updated:
  - `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v1.json`
  - includes run-count hygiene fields: `n_runs_total`, `n_runs_used_for_thresholds`, `n_runs_ignored`.
  - bundle builder default now auto-selects next versioned bundle id (`vN+1`); overwrite remains explicit (`--allow-overwrite`).

---

## **4) Baseline-Health Recalibration Workflow (v19 Claim Envelopes)**

- [x] Define calibration envelopes across both invariance axes:
  - fixed `dx`, varying `L`,
  - fixed `L`, varying `dx`.
- [x] Run baseline seeds (`{1, 42, 2}` where feasible) per calibration envelope.
- [x] Build robust threshold candidates (median + MAD and/or percentile bands).
- [x] Freeze thresholds into versioned policy IDs.
- [x] Record calibration provenance in policy payload:
  - envelopes, seeds, stats method, selected thresholds, date.
- [x] Enforce threshold-tightening evidence rule:
  - no tighter claim threshold without baseline distribution evidence (`median`, `p95` minimum) plus written rationale.

**Acceptance**
- Claim baseline-health policy is envelope-calibrated and reproducible.
- Policy thresholds are traceable to explicit calibration evidence.

### Section-4 CUDA Sanity Kickoff Addendum (2026-03-02)

- Native telemetry contract closure before broad Section-4 runs:
  - `simulations/active/simulation-v19-cuda.py`
  - added run-level native aggregate `dt_adv_fallback_fraction` from per-step `dt_adv_fallback_used_step` history.
  - added required calibration-identity fields in `run_summary`:
    - `sim_family`, `sim_version`, `sim_script`, `sim_script_name`, `sim_script_hash`.
  - added native runtime device field in `run_summary`:
    - `sim_device` (`cuda` or `cpu`).
  - rationale: this key is required by the v19 native calibration allowlist and bundle builder contract.
- CUDA-only sanity sweep executed (no CPU fallback):
  - command:
    - `./venv/bin/python experiments/scripts/run_v19_calibration_sweep.py --calib-id s4-sanity-nx128-seed42-steps300-cuda --out-root outputs/v19-calibration-s4 --nx-values 128 --seeds 42 --steps 300 --snapshot-interval 200 --storage-mode memory --cuda-devices 0 --execute`
  - run log witness:
    - `outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300-cuda/runs/nx128_seed042/run.log` includes `Using device: cuda`.
  - run summary witness:
    - `outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300-cuda/runs/nx128_seed042/run_summary.json` includes `dt_adv_fallback_fraction`.
- CUDA rerun after identity-field patch:
  - command:
    - `./venv/bin/python experiments/scripts/run_v19_calibration_sweep.py --calib-id s4-sanity-nx128-seed42-steps300-cuda-v2 --out-root outputs/v19-calibration-s4 --nx-values 128 --seeds 42 --steps 300 --snapshot-interval 200 --storage-mode memory --cuda-devices 0 --execute`
  - run summary witness:
    - `outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300-cuda-v2/runs/nx128_seed042/run_summary.json` includes calibration-required identity fields and `dt_adv_fallback_fraction`.
  - builder-ingestion witness:
    - `collect_run_records([runs_root])` succeeds for:
      - `outputs/v19-calibration-s4/s4-sanity-nx128-seed42-steps300-cuda-v2/runs/`.
- CUDA/device contract hardening before full grid:
  - sweep enforcement:
    - `experiments/scripts/run_v19_calibration_sweep.py` now hard-fails if executed runs report `run_summary.sim_device != "cuda"` when using `--cuda-devices`.
  - builder enforcement:
    - `experiments/scripts/build_v19_calibration_bundle.py` now requires `sim_device` in run summaries, rejects mixed-device datasets by default, and defaults expected device class to `cuda`.
    - bundle/build-record now include `device_class` provenance.
  - seed-range pin:
    - `run_v19_calibration_sweep.py` enforces seed range `[0, 2^32-1]` to match numpy/torch seeding domain.
  - contract smoke artifacts:
    - `outputs/v19-calibration-s4/s4-cuda-contract-smoke-v3/`
    - `outputs/v19-section4-cuda-contract-hardening/summary.json`
- Section-4 kickoff summary artifact:
  - `outputs/v19-section4-cuda-sanity/summary.json`
  - captures command, run artifacts, key presence, and SHA256 witnesses for `run_summary.json` and `run.log`.
- Lineage freeze resynced after Section-4 simulator patches:
  - `experiments/policies/lineage/v19/v19_lineage_freeze_v7.json`
  - `tests/test_v19_lineage_freeze_contract.py` now treats `v6` as historical and validates `v7` against current script bytes.
- Targeted regression tests after patch:
  - `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py`
  - result: `19 passed`.

### Section-4 Full CUDA Grid v1 Addendum (2026-03-02)

- Added sweep/build contract hardening before full run:
  - `experiments/scripts/run_v19_calibration_sweep.py`
    - enforces required native calibration keys using builder contract before accepting each run.
    - enforces seed range `[0, 2^32-1]`.
  - `experiments/scripts/build_v19_calibration_bundle.py`
    - exposes shared run-summary contract validator,
    - rejection errors now include per-run diagnostics (`run_id` + key-level errors).
- Full grid execution (15 runs) completed on CUDA using true parallel shards (4 processes / 4 GPUs):
  - shards:
    - `s4-grid-2026-03-02-v1-gpu0` (`seeds=1,1111`, `nx=64,128,512`, `steps=2000`)
    - `s4-grid-2026-03-02-v1-gpu1` (`seed=42`, `nx=64,128,512`, `steps=2000`)
    - `s4-grid-2026-03-02-v1-gpu2` (`seed=99`, `nx=64,128,512`, `steps=2000`)
    - `s4-grid-2026-03-02-v1-gpu3` (`seed=12345678`, `nx=64,128,512`, `steps=2000`)
  - reversal recorded:
    - aborted sequential attempt `s4-grid-2026-03-02-v1` because current runner is sequential despite multi-device round-robin.
- Aggregate acceptance checks on merged run set:
  - run count `15/15`,
  - all runs `sim_device=cuda`,
  - `dt_adv_fallback_fraction` present and bounded for all runs,
  - builder device-contract errors: none.
- First real merged Section-4 bundle frozen (auto-versioned):
  - `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v3.json`
  - `policy_id=p19_claim_calibration_policy_v2`
  - header checks:
    - `device_class=cuda`,
    - semantic pins match (`guard_schema_version`, quantile method, reg policy IDs),
    - run counts `n_runs_total=15`, `n_runs_used_for_thresholds=15`, `n_runs_ignored=0`.
- Smoke safeguard (current state after post-freeze wiring):
  - thresholds/policy defaults now resolve to `p19_claim_calibration_policy_v2 -> v19_claim_calibration_bundle_v3`.
  - smoke bundles (`v1`, `v2`) remain historical and out of default claim mapping.

Verification commands and outcomes:
- parallel shard sweep commands (4 concurrent invocations of `run_v19_calibration_sweep.py` as listed above)
  - result: all shard sweeps completed with `status=ok`.
- aggregate acceptance probe:
  - `collect_run_records([...4 shard roots...])` + `validate_device_class_contract(...)`
  - result: `run_count=15`, `all_cuda=true`, no device errors, no missing/out-of-range `dt_adv_fallback_fraction`.
- bundle build:
  - `./venv/bin/python experiments/scripts/build_v19_calibration_bundle.py --run-root <gpu0> --run-root <gpu1> --run-root <gpu2> --run-root <gpu3> --out-root outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-merged --policy-id p19_claim_calibration_policy_v2 --recipe-id v1_percentile95`
  - result: `bundle_id=v19_claim_calibration_bundle_v3`, `run_count=15`.
- targeted regression suite after contract updates:
  - `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py`
  - result: `20 passed`.
- expanded post-grid contract suite:
  - `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py`
  - result: `30 passed`.

Persistent artifact evidence:
- full-grid shard roots:
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-gpu0/`
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-gpu1/`
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-gpu2/`
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-gpu3/`
- merged bundle build artifacts:
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-merged/reports/v19_calibration_table.json`
  - `outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-merged/reports/v19_calibration_bundle_build_record.json`
- section summary:
  - `outputs/v19-section4-grid-v1/summary.json`

### Section-4 Policy Wiring and Claim-Resolution Addendum (2026-03-02)

- Manifest wiring switched to calibrated claim defaults:
  - `experiments/scripts/manifests/p18_policy_ids_v1.json`
    - `v19_claim_calibration_policy_id_default = p19_claim_calibration_policy_v2`
    - `v19_calibration_bundle_id = v19_claim_calibration_bundle_v3`
  - `experiments/scripts/manifests/p18_thresholds_v1.json`
    - `p19_baseline_health_claim_calibrated_v1.calibration_policy_id = p19_claim_calibration_policy_v2`
    - `v19_calibration_bundle` now points to `bundle_v3` / `policy_v2`.
    - added `v19_calibration_policies.p19_claim_calibration_policy_v2` entry with required runtime pins and `sim_device=cuda`.
- Claim-runtime provenance now carries canonical simulator device:
  - `experiments/scripts/run_p18_campaign.py`
  - adds `runtime_provenance.sim_device` from native run_summary (`sim_device`) with stdout fallback.
- Added claim-lane resolution contract test (real manifest + real bundle):
  - `tests/test_v19_family_activation_contract.py`
  - asserts:
    - policy resolution selects `policy_v2 -> bundle_v3`,
    - bundle on disk has `policy_id` parity and `device_class=cuda`,
    - runtime semantic pins pass on `sim_device=cuda` and fail on `sim_device=cpu`.
- Builder hardening for post-freeze reproducibility:
  - `experiments/scripts/build_v19_calibration_bundle.py`
  - threshold contract validator enforces:
    - numeric finite thresholds,
    - monotonicity (`warn <= invalid`),
    - unit-interval bounds for calibration metrics,
    - boolean `enabled`.
  - table ordering now deterministic by `(nx, seed, run_id)` (not string-only run_id ordering).
  - build record now includes `input_run_roots`.
  - bundle metadata now includes:
    - `calibration_axes`,
    - `calibration_confidence`.
- Sweep/build contract alignment hardening:
  - `experiments/scripts/run_v19_calibration_sweep.py` now calls builder run-summary contract validator before accepting run outputs.

Verification commands and outcomes:
- `./venv/bin/python -m pytest -q tests/test_v19_family_activation_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_p18_manifest_simulator_lane.py`
  - result: `30 passed`.
- `./venv/bin/python -m pytest -q tests/test_v19_calibration_sweep_contract.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_simulator_guard_telemetry.py tests/test_v19_lineage_freeze_contract.py tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_p18_manifest_simulator_lane.py`
  - result: `36 passed`.

Persistent artifact evidence:
- post-freeze wiring summary:
  - `outputs/v19-section4-policy-wiring/summary.json`

### Section-4A Analysis + Threshold Decision Addendum (2026-03-02)

- Generated deterministic Section-4A analysis artifacts from the merged 15-run CUDA dataset (`fixed-dx/vary-L`) and frozen `bundle_v3`:
  - analyzer script:
    - `experiments/scripts/analyze_v19_section4_bundle.py`
  - outputs:
    - `outputs/v19-section4-analysis-v1/summary.json`
    - `outputs/v19-section4-analysis-v1/distributions.md`
    - `outputs/v19-section4-analysis-v1/threshold_decision_table.json`
- Dataset-integrity acceptance in Section-4A summary:
  - `run_count_total=15`, `run_count_used=15`, `run_count_ignored=0`
  - `device_class_bundle=cuda`, `all_rows_cuda=true`
  - coverage: `nx=[64,128,512]`, `seeds=[1,42,99,1111,12345678]`
- Distribution report now records pooled and per-`nx` nearest-rank quantiles (`p50/p90/p95/p99/max`) for all native calibration allowlist metrics:
  - `J_guard_severity_mean`
  - `J_guard_severity_p95`
  - `v_guard_severity_mean`
  - `v_guard_severity_p95`
  - `C_emergency_fallback_frac`
  - `dt_adv_fallback_fraction`
- Threshold decision (Section-4A scope):
  - `threshold_update_required=false`
  - keep frozen `v19_claim_calibration_bundle_v3` unchanged
  - keep `p19_claim_calibration_policy_v2` as default claim calibration policy
  - preserve `v_guard` claim-gate disabled state in frozen bundle (`enabled=false`)
- Scope boundary remains explicit:
  - Section-4B (`fixed-L`/`vary-dx`) still pending before full-axis confidence upgrade.

Verification commands and outcomes:
- `./venv/bin/python -m py_compile experiments/scripts/analyze_v19_section4_bundle.py`
  - result: success.
- `./venv/bin/python experiments/scripts/analyze_v19_section4_bundle.py --table outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-merged/reports/v19_calibration_table.json --bundle experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v3.json --out-dir outputs/v19-section4-analysis-v1`
  - result: success; analysis artifacts produced.

### Section-4B Fixed-L / Vary-dx Dataset + Candidate Freeze Addendum (2026-03-02)

- Completed Section-4B minimal fixed-`L` refinement grid on CUDA:
  - target `L=12.8`
  - levels:
    - `(nx=64, dx=0.2)`
    - `(nx=128, dx=0.1)`
    - `(nx=512, dx=0.025)`
  - seeds: `{1, 42, 99}`
  - steps: `2000`
  - total runs: `9`
- CUDA execution contract:
  - initial in-sandbox attempts correctly failed with `sim_device='cpu'` under CUDA requirement.
  - reran sweep commands outside sandbox (same runner) and obtained CUDA-valid outputs.
- Section-4B acceptance checks:
  - `n_runs_total=9`, `n_runs_used_for_thresholds=9`, `n_runs_ignored=0`
  - `device_class='cuda'`, mixed-device errors `[]`
  - `dt_adv_fallback_fraction` bounded and observed `max=0.0`
- Frozen candidate bundle for fixed-L axis:
  - `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v4.json`
  - `policy_id=p19_claim_calibration_policy_v2_fixedL_vary_dx_candidate`
  - `calibration_axes=["fixed_L_vary_dx"]`
  - `calibration_confidence="partial"` (single-axis bundle; reconciliation still pending)
- Section-4B analysis artifacts generated with axis-aware grouping (`refinement`):
  - `outputs/v19-section4b-analysis-v1/summary.json`
  - `outputs/v19-section4b-analysis-v1/distributions.md`
  - `outputs/v19-section4b-analysis-v1/threshold_decision_table.json`
- Hygiene upgrades requested post-4A are now encoded:
  - analysis provenance pins in summary:
    - bundle/policy IDs,
    - analyzer script hash,
    - calibration-table hash,
    - input-bundle hash.
  - decision-table rows include explicit gate enablement note (`enabled` + `enablement_note`), including `v_guard` disabled status.
- Scope discipline:
  - no default claim-policy rewiring performed in this Section-4B pass.
  - combined two-axis reconciliation remains the next threshold/policy decision point.

Verification commands and outcomes:
- smoke (outside sandbox; CUDA enforced):
  - `run_v19_calibration_sweep.py --calib-id s4b-fixedL-smoke-nx064 ... --nx-values 64 --dx 0.2 --seeds 1 --steps 80 --cuda-devices 0 --execute`
  - `run_v19_calibration_sweep.py --calib-id s4b-fixedL-smoke-nx128 ... --nx-values 128 --dx 0.1 --seeds 1 --steps 80 --cuda-devices 1 --execute`
  - `run_v19_calibration_sweep.py --calib-id s4b-fixedL-smoke-nx512 ... --nx-values 512 --dx 0.025 --seeds 1 --steps 80 --cuda-devices 2 --execute`
  - result: all `status=ok`.
- full 9-run grid (outside sandbox; 3 parallel shards):
  - `s4b-fixedL-v1-nx064dx020`
  - `s4b-fixedL-v1-nx128dx010`
  - `s4b-fixedL-v1-nx512dx0025`
  - result: all shard commands `status=ok`.
- merged bundle freeze:
  - `./venv/bin/python experiments/scripts/build_v19_calibration_bundle.py --run-root ... --run-root ... --run-root ... --out-root outputs/v19-calibration-s4b/s4b-fixedL-v1-merged --policy-id p19_claim_calibration_policy_v2_fixedL_vary_dx_candidate --recipe-id v1_percentile95`
  - result: `bundle_id=v19_claim_calibration_bundle_v4`.

Persistent artifact evidence:
- Section-4B execution summary:
  - `outputs/v19-section4b-v1/summary.json`

### Section-4C Two-axis Reconciliation (Option B) Addendum (2026-03-02)

- Implemented strict two-axis reconciliation entrypoint with hard semantic-pin preflight:
  - script:
    - `experiments/scripts/reconcile_v19_twoaxis_calibration.py`
  - preflight hard-fails on:
    - bundle-pin mismatches (`v3` vs `v4`),
    - run-summary semantic pin mismatches,
    - device contract mismatch.
  - preflight artifact:
    - `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_twoaxis_preflight.json`
- Hardened builder contracts for merge safety:
  - `experiments/scripts/build_v19_calibration_bundle.py`
  - added semantic pin validator (`validate_semantic_pin_contract`) shared by one-axis and merged builds.
  - improved axis inference to detect both axes on combined envelope sets.
  - combined-axis confidence now resolves to `high` when both axis patterns are present.
  - calibration table deterministic sort now includes `(nx, dx, seed, run_id)`.
- Section-4C run-set merge/recompute completed (Option B):
  - inputs:
    - axis A: `bundle_v3` run roots (`15` runs),
    - axis B: `bundle_v4` run roots (`9` runs).
  - outputs:
    - merged run count: `24/24/0`
    - frozen bundle: `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v5.json`
    - policy id: `p19_claim_calibration_policy_v3`
    - metadata:
      - `calibration_axes=["fixed_dx_vary_L","fixed_L_vary_dx"]`
      - `calibration_confidence="high"`
      - `device_class="cuda"`
- Reconciliation evidence artifacts:
  - merged reports:
    - `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_calibration_table.json`
    - `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_calibration_bundle_build_record.json`
  - axis comparison report (`v3` vs `v4` vs merged):
    - `outputs/v19-calibration-s4c/s4c-twoaxis-2026-03-02-v1/reports/v19_twoaxis_reconciliation_report.json`
  - Section-4C analysis:
    - `outputs/v19-section4c-analysis-v1/summary.json`
    - `outputs/v19-section4c-analysis-v1/distributions.md`
    - `outputs/v19-section4c-analysis-v1/threshold_decision_table.json`
  - compact Section-4C summary:
    - `outputs/v19-section4c-twoaxis-v1/summary.json`
- Threshold deltas vs default v3 (headline):
  - `J_guard_severity_mean`:
    - `invalid`: `0.7037813095 -> 0.8599074334`
    - `warn`: `0.7037813095 -> 0.8597062450`
  - `J_guard_severity_p95`:
    - `invalid`: `0.0234178871 -> 0.2310684025`
    - `warn`: `0.0234178871 -> 0.2174095482`
  - `dt_adv_fallback_fraction`: unchanged (`0.0`)
  - `C_emergency_fallback_frac`: unchanged (`0.0`)
  - `v_guard_*`: remain disabled in claim gate.
- Scope discipline:
  - default claim-policy rewiring (`policy_v2 -> policy_v3`) intentionally not executed in this step; reconciliation freeze completed first.

### Section-4C Promotion Wiring Addendum (2026-03-02)

- Promoted v19 claim defaults to two-axis reconciled policy/bundle:
  - `experiments/scripts/manifests/p18_policy_ids_v1.json`
    - `v19_claim_calibration_policy_id_default = p19_claim_calibration_policy_v3`
    - `v19_calibration_bundle_id = v19_claim_calibration_bundle_v5`
  - `experiments/scripts/manifests/p18_thresholds_v1.json`
    - `v19_calibration_bundle` now points to `bundle_v5` / `policy_v3`
    - `p19_baseline_health_claim_calibrated_v1.calibration_policy_id = p19_claim_calibration_policy_v3`
    - added `v19_calibration_policies.p19_claim_calibration_policy_v3`
- Enabled historical policy bisect support without changing default:
  - campaign policy resolver now honors per-policy `bundle_id` from `v19_calibration_policies`.
  - retained explicit mapping:
    - `p19_claim_calibration_policy_v2 -> v19_claim_calibration_bundle_v3`
    - default `p19_claim_calibration_policy_v3 -> v19_claim_calibration_bundle_v5`
- Promotion checks executed before/after rewiring:
  - v5 provenance header present (`axes`, `confidence`, `counts`, `device_class`, `policy_id`).
  - merged Option-B warning strictness observed (expected):
    - `J_guard_* warn` thresholds in `v5` are below axis-max warn values due to percentile recompute on combined population.
    - `invalid` thresholds remain at axis-max for enabled `J_guard_*`.
- Added/updated contract tests:
  - `tests/test_v19_family_activation_contract.py`
  - default claim-lane resolution now asserts:
    - `policy_v3 -> bundle_v5`,
    - `calibration_axes` include both axes,
    - `calibration_confidence=high`,
    - `device_class=cuda`.
  - added historical mapping regression:
    - `policy_v2` still resolves `bundle_v3`.
- Lightweight claim-path dry run (post-promotion) executed via campaign validity evaluator:
  - artifact:
    - `outputs/v19-section4c-promotion/claim_lane_dry_run.json`
  - result:
    - `validity_level=valid`,
    - `claim_eligible=true`,
    - resolved calibration `policy_v3 / bundle_v5`.

Verification commands and outcomes:
- promotion regression suite:
  - `./venv/bin/python -m pytest -q tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py tests/test_p18_manifest_simulator_lane.py tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py`
  - result: `33 passed`.
- post-promotion focused suite:
  - `./venv/bin/python -m pytest -q tests/test_v19_calibration_bundle_builder.py tests/test_v19_calibration_sweep_contract.py tests/test_v19_family_activation_contract.py`
  - result: `26 passed`.

Persistent artifact evidence:
- promotion summary:
  - `outputs/v19-section4c-promotion/summary.json`

### Section-4C Promotion Witness Addendum (2026-03-02, 18B/18C/18D-Aligned Params)

- Ran canonical claim-track witness with strict phase order and claim semantics:
  - command:
    - `CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_p18_nightly_smoke.py --mode claim --manifest-lock-json outputs/v19-section4c-promotion-witness-mini-v5/manifest/campaign_manifest.lock.json --policy-json experiments/scripts/manifests/p18_nightly_policy_v1.json --golden-digest-json experiments/scripts/manifests/p18_golden_nightly_digest_v1.json --out-root outputs/v19-section4c-promotion-witness-claim --run-id core-v2 --profile core --comparison-mode simulator_stage2_set --execution-backend simulator --sim-python-bin ./venv/bin/python --simulator-storage-mode memory --simulator-snapshot-interval 100 --simulator-timeout-seconds 0 --simulator-require-knob-application`
  - claim-track parameter alignment rationale (from 18B/18C/18D):
    - strict `claim` chain (not explore),
    - simulator backend on CUDA,
    - robust seed gate materialized (`n_required=3`, `k_required=3`),
    - deterministic replay (`1D`) executed before `2A/2D`.
- Canonical claim-chain outcomes under promoted defaults:
  - `1D` pass:
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/1D.done.json`
  - `2A` pass:
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/2A.done.json`
  - `2C` pass:
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/2C.done.json`
  - `2B` pass:
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/2B.done.json`
  - `2D` pass:
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/2D.done.json`
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/2D.operator_regime_verdict.json`
  - stage/campaign witnesses:
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/campaign_verdict.json`
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/reports/v19_claim_calibration_copy.json`
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/stage1_fast/rows.json` (`sim_device=cuda`, `calibration_policy_id=p19_claim_calibration_policy_v3`, `calibration_bundle_id=v19_claim_calibration_bundle_v5`)
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/campaign/stage2_long/rows.json` (`sim_device=cuda`)
- Nightly top-level status:
  - expected identity-drift failure against legacy golden:
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/reports/3C.failure.json`
    - `outputs/v19-section4c-promotion-witness-claim/core-v2/nightly_digest_diff.json`
  - mismatch class is identity-only (`mismatch_count=8`), not claim-core gate failure.
- compact witness summary:
  - `outputs/v19-section4c-promotion-witness/summary-core-v2.json`

Regression/fix trace captured during witness execution:
- Initial `core-v1` claim run reached `2D` and failed with:
  - `failed_dependency_validation: name 'sim_identity' is not defined`
  - artifact: `outputs/v19-section4c-promotion-witness-claim/core-v1/logs/operator-diagnostics.log`
- Fix applied:
  - `experiments/scripts/run_p18_campaign.py`
  - `_phase_operator_diagnostics` now initializes:
    - `sim_identity = _sim_identity_from_lock_payload(lock_payload=lock_payload)`
- Post-fix verification:
  - direct `2D` rerun on `core-v1` passed (`2D.done.json` emitted),
  - fresh full claim witness `core-v2` passed through `1D/2A/2C/2B/2D`.

Targeted verification:
- `./venv/bin/python -m py_compile experiments/scripts/run_p18_campaign.py`
  - result: success.
- `./venv/bin/python -m pytest -q tests/test_v19_family_activation_contract.py tests/test_v19_calibration_semantic_mismatch_contract.py`
  - result: `12 passed`.

### Section-4C v19 Golden Selector Addendum (2026-03-02)

- Added dedicated v19 nightly golden (legacy golden unchanged):
  - `experiments/scripts/manifests/p18_golden_nightly_digest_v2_v19.json`
  - mirror namespace:
    - `experiments/p18/manifests/p18_golden_nightly_digest_v2_v19.json`
- Added sim-family golden routing in nightly policies:
  - `experiments/scripts/manifests/p18_nightly_policy_v1.json`
  - `experiments/p18/manifests/p18_nightly_policy_v1.json`
  - mapping:
    - `golden_digest_by_sim_family.default -> .../p18_golden_nightly_digest_v1.json`
    - `golden_digest_by_sim_family.v19 -> .../p18_golden_nightly_digest_v2_v19.json`
- Nightly runner now resolves golden by `sim_family` when `--golden-digest-json` is omitted:
  - `experiments/scripts/run_p18_nightly_smoke.py`
  - explicit CLI golden still overrides selector.
  - claim-mode now hard-fails if lock `sim_family` is missing/unknown (prevents silent fallback to wrong golden lane).
- Claim wrapper now defers to policy selector by default (only passes `--golden` when explicitly requested):
  - `experiments/p18/scripts/run_p18_claim.sh`
- Added selector contract tests:
  - `tests/test_p18_nightly_golden_selector.py`
- Added v19 golden pin header and payload hash witness:
  - `sim_family=v19`
  - `policy_id=p19_claim_calibration_policy_v3`
  - `bundle_id=v19_claim_calibration_bundle_v5`
  - `expected_payload_sha256=<canonical expected digest hash>`
  - loader now validates `expected_payload_sha256` when present.

Verification:
- `./venv/bin/python -m pytest -q tests/test_compare_cross_family_nightly.py tests/test_p18_nightly_golden_selector.py`
  - result: `7 passed`.
- selector sanity against canonical witness digest:
  - resolved golden: `experiments/scripts/manifests/p18_golden_nightly_digest_v2_v19.json`
  - compare result: `mismatch_count=0`
  - artifact:
    - `outputs/v19-section4c-promotion-witness/v19-nightly-golden-selector-check.json`

---

## **5) Validation Matrix Execution**

- [x] Run v18/v19 parity sanity on legacy small envelope (`64x64`) for qualitative checkpoint.
- [x] Run time-matched Lens-RB512 reference envelope (`512`, `dx=0.1`, claim horizon target).
- [x] Run multi-seed robustness on top v19 candidates (`>=3` seeds).
- [x] Run determinism audit under `v19`.
- [x] Run invariance-axis checks:
  - fixed `dx`, varying `L`,
  - fixed `L`, varying `dx`.
- [ ] If rational saturation is evaluated, run hard-radial vs rational A/B on identical seed/envelope and compare:
  - `J_guard_severity_mean/p95`,
  - `rb_gt_grad_pct_last`,
  - `p2r` tail metrics,
  - determinism status.
- [x] Collect required comparison outputs:
  - phenotype metrics,
  - local dominance metrics,
  - guard severity metrics,
  - claim pass/fail outcomes (`2A`, `2D`, campaign verdict).

**Acceptance**
- Validation matrix artifacts are complete and replayable from locked manifests/policies.
- No claim conclusion is recorded without matching validation evidence.

### Section-5A Pilot Matrix Addendum (2026-03-02)

- Executed a CUDA-only pilot matrix (`6` claim-mode cells) using canonical S25 claim parameters aligned with 18B/18C/18D:
  - runner: `experiments/scripts/run_p18_nightly_smoke.py --mode claim --profile core --execution-backend simulator --comparison-mode simulator_stage2_set --simulator-require-knob-application`
  - runtime: `--simulator-storage-mode memory --simulator-snapshot-interval 100 --simulator-timeout-seconds 0`
  - seeds/robustness contract per manifest: `{1,42,99}` (`k_required=3`, `n_required=3`).
- Axis cells executed:
  - domain-scaling: `(nx,dx)=(64,0.1),(128,0.1),(512,0.1)`
  - refinement: `(64,0.2),(128,0.1),(512,0.025)`
- Matrix orchestration/evidence artifacts:
  - run plan + manifests:
    - `outputs/v19-validation-matrix-s5a/run_plan.json`
    - `outputs/v19-validation-matrix-s5a/manifests/*.json`
  - orchestrator (two-batch, 4-GPU shard then 2-GPU shard):
    - `outputs/v19-validation-matrix-s5a/run_s5a_pilot_parallel.sh`
  - per-cell driver logs:
    - `outputs/v19-validation-matrix-s5a/driver-logs/*.log`
  - pilot summary (authoritative):
    - `outputs/v19-validation-matrix-s5a/pilot_matrix_summary_v2.json`
- Pilot outcomes:
  - `6/6` runs resolved default calibration mapping:
    - `resolved_policy_id=p19_claim_calibration_policy_v3`
    - `resolved_bundle_id=v19_claim_calibration_bundle_v5`
  - `6/6` runs recorded simulator device class `cuda`.
  - `5/6` reached `2D.done.json` with `validity_level=valid`, `claim_eligible=true`.
  - `1/6` (`refinement nx512 dx0.025`) failed in `2A`:
    - `failed_robustness_pass_rate` (`n_pass=0`, `n_fail=3`, `k_required=3`).
  - nightly results:
    - `5/6` ended `failed_identity_drift` with mismatch categories `identity` only,
    - `1/6` ended `failed_execution` due upstream `2A` failure (no nightly diff payload).
- Scope/discipline note:
  - no policy/threshold/simulator-semantics edits were made in this pass; this is Section-5 execution evidence only.

### Section-5A Focused 2A Triage Addendum (2026-03-02)

- Per pilot follow-up, executed a focused claim run on the failing refinement cell (`nx=512`, `dx=0.025`) with expanded low-mobility sweep values:
  - sweep values: `mobility_scale=[0.2,0.3,0.4,0.5]`,
  - same claim-mode/cuda contract as S5A pilot.
- Focused run root:
  - `outputs/v19-validation-matrix-s5b-focus/claim-runs/refinement-nx512_dx0p025-mobility-lowsweep-v1`
- Outcome:
  - `2A` still fails with `failed_robustness_pass_rate`,
  - counts: `n_total=12`, `n_pass=0`, `n_fail=12`, `k_required=3`.
- Cross-row invariants across all 12 failed sweep rows:
  - `readback_guard_pass=false`,
  - `operator_shift_flag=true`,
  - `dt_adv_fallback_fraction=1.0`,
  - `fallback_triggered=false` (no emergency fallback path),
  - validity remains `valid` at bucket/guardrail level (failure is robustness-core gate, not schema/telemetry).
- Evidence artifacts:
  - `outputs/v19-validation-matrix-s5b-focus/claim-runs/refinement-nx512_dx0p025-mobility-lowsweep-v1/campaign/reports/2A.robustness_verdict.json`
  - `outputs/v19-validation-matrix-s5b-focus/lowsweep_2a_summary_v1.json`
  - run log:
    - `outputs/v19-validation-matrix-s5b-focus/focus_run.log`
- Decision for matrix progression:
  - treat `nx512/dx0.025` as a discovered unstable corner under current claim-core gate semantics (Route-B handling), rather than a nightly-selector or calibration-plumbing issue.
  - continue Section-5 expansion with this corner explicitly marked as expected robustness failure unless policy/science scope is intentionally reopened.

### Section-5B Full Matrix Addendum (2026-03-02)

- Executed full Section-5B claim matrix with expanded seed set (`5` seeds per cell):
  - seeds: `{1,42,99,1111,12345678}`,
  - cells: `6` (`5` expected-pass + `1` expected-fail-corner).
- Orchestration + run-plan artifacts:
  - `outputs/v19-validation-matrix-s5b-full/run_plan.json`
  - `outputs/v19-validation-matrix-s5b-full/manifests/*.json`
  - `outputs/v19-validation-matrix-s5b-full/run_s5b_full_parallel.sh`
  - `outputs/v19-validation-matrix-s5b-full/driver-logs/*.log`
- Authoritative full-matrix summary:
  - `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`
- Full-matrix outcomes:
  - `run_count_observed=6/6`,
  - `counts_by_claim_chain_status`:
    - `reached_2d=5`,
    - `failed_in_2a=1`,
  - `counts_by_cell_classification`:
    - `expected_pass_cell=5`,
    - `confirmed_robustness_fail_corner=1`.
- Runtime integrity checks:
  - all runs resolved default mapping:
    - `p19_claim_calibration_policy_v3 -> v19_claim_calibration_bundle_v5`,
  - all runs had `sim_device=cuda`.
- Nightly classification split (non-conflated):
  - expected-pass cells: `identity_only_drift` (`failed_identity_drift` with identity-category mismatches only),
  - known fail corner: `execution_fail` due upstream `2A` (`failed_robustness_pass_rate`).
- Added thin failure-signature regression check utility:
  - `experiments/scripts/validate_v19_known_fail_signature.py`
  - reports:
    - `outputs/v19-validation-matrix-s5a/known_fail_signature_check_v1.json`
    - `outputs/v19-validation-matrix-s5b-focus/known_fail_signature_check_v1.json`
    - `outputs/v19-validation-matrix-s5b-full/known_fail_signature_check_v1.json`
  - all signature checks passed (`readback_guard_pass=false`, `operator_shift_flag=true`, `dt_adv_fallback_fraction>=1.0`, no emergency fallback).

### Section-5C Parity Checkpoint Addendum (2026-03-02)

- Executed dedicated migration parity checkpoint lane (`v18` vs `v19`) on CUDA:
  - envelope: `nx=64`, `ny=64`, `dx=0.1`,
  - seed: `1`,
  - horizon: `headless_steps=20`,
  - runtime knobs: `closure_mode=soft`, `domain_mode=fixed`, `nonlocal_mode=off`.
- Artifacts:
  - runner:
    - `outputs/v19-parity-checkpoint/run_parity_checkpoint.sh`
  - logs:
    - `outputs/v19-parity-checkpoint/v18.log`
    - `outputs/v19-parity-checkpoint/v19.log`
  - summaries:
    - `outputs/v19-parity-checkpoint/summary.json` (raw strict-field compare),
    - `outputs/v19-parity-checkpoint/summary_v2.json` (qualitative checkpoint verdict).
- Qualitative checkpoint verdict (`summary_v2.json`):
  - `status=pass`,
  - `classification=qualitative_sanity_pass_with_expected_operator_drift`,
  - both runs on `cuda`, no `NaN/Inf` tokens, matching step count and zero missing hook steps.
- Parity artifact hygiene refinement:
  - qualitative mass key renamed to `mass_scalar_close_rel_le_0p001` (to avoid ambiguity with `I_mass`),
  - explicit `criteria[]` block added in `summary_v2.json` to make pass semantics self-describing.
- Expected numeric drift was observed and recorded (not treated as regression):
  - `dt`/`I_mass`/`ids`/`spark_mean` differ between v18 and v19 due Section-1 operator/guard deltas.
- Time-matched RB512 reference envelope evidence:
  - already covered in Section-5B full matrix:
    - `domain_scaling nx512 dx0.1` cell (`5` seeds, claim horizon `240/600`) in:
      - `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`.

---

## **6) Documentation Synchronization and Cross-References**

- [x] Keep Paper-19 (`GapAndPlan`) as normative spec for v19 semantics.
- [x] Update `18`/`18A` affected sections with short v19 delta pointers:
  - what changed,
  - where normative v19 spec lives,
  - impact scope (`claim`, `explore`, `artifact comparability`).
- [x] Add/maintain v19 user/agent companion docs if split (`19B`, `19C`).
- [x] Ensure artifact/report docs state v18/v19 comparability boundary explicitly.

**Acceptance**
- Readers of Paper-18 docs can locate v19 normative changes without ambiguity.
- No hidden policy/mechanism drift across documents.

### Section-6 Documentation Synchronization Addendum (2026-03-02)

Completed documentation synchronization updates:

1. Normative anchor reinforced in Paper-19:
- updated companion list in:
  - `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- explicit companion references now include:
  - `19B-ScaleFreeVariables-UserGuide.md`,
  - `19C-ScaleFreeVariables-AgenticGuide.md`.

2. `18`/`18A` delta-pointer updates (affected sections, short form):
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
  - added: `18 -> 19 Delta Pointer Index (Affected Areas)` table
  - each row includes: one-line change summary, normative v19 location, impact scope.
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`
  - added: `18A -> 19 Delta Pointers (Affected Contracts)` table
  - pointer rows cover:
    - robustness contract,
    - operator diagnostics contract,
    - nightly regression integrity,
    - delivery artifact/calibration lineage.

3. Artifact/report comparability boundary made explicit:
- `experiments/p18/docs/ARTIFACTS.md`
  - added `v18/v19 Comparability Boundary` section.
- `experiments/p18/docs/GOLDENS.md`
  - added `v19` golden row and explicit `sim_family` selection behavior.
  - added `Comparability Boundary` section.
- `experiments/p18/docs/README.md`
  - added `Cross-Family Boundary (v18 vs v19)` section + links to v19 guides.
- `experiments/p18/docs/SIM_ENV.md`
  - added `Family comparability note`.

4. v19 companion docs created (split docs):
- `experiments/papers/19B-ScaleFreeVariables-UserGuide.md`
- `experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md`

Rationale:
- keep `19*` as normative for v19 semantics,
- keep `18*` readable but explicitly bounded (no implicit carry-over),
- make identity/comparability boundaries machine-workflow-visible in operator docs where nightly/artifacts are interpreted.

---

## **7) Development Trace and Decision Log (Mandatory)**

- [x] Create and maintain a v19 implementation trace log:
  - preferred: `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`,
  - fallback: append dated trace entries in this `19A` file until `19D` exists.
- [x] For each implementation milestone, record:
  - date/time,
  - changed files,
  - decision summary,
  - rationale and alternatives considered,
  - policy IDs/threshold IDs touched,
  - verification commands/artifacts,
  - unresolved risks and next steps.
- [x] Link checklist checkmarks to concrete evidence paths (reports/logs/JSON outputs).
- [x] Keep failed attempts and reversals visible (do not rewrite history).
- [x] Add a short session summary after each working cycle.

**Acceptance**
- A third party can reconstruct what was changed, why, and how it was validated from docs/artifacts alone.
- Decision provenance for v19 is at least as detailed as Paper-18A trace discipline.

---

## **8) Implementation Gotchas and Hard Checks**

- [x] Clamp telemetry must be native (from clamp scale), not inferred from pre/post magnitude deltas.
- [x] Clamp-hit fraction must use tolerance (`scale < 1 - tol`) to avoid float-noise inflation.
  - v19 claim surface is severity-native (`J_guard_severity_*`, `v_guard_severity_*`) and does not expose J/V clamp-hit fractions; no hit-fraction claim gate path exists.
  - guardrail required-key set and allowlist enforce severity-native claim inputs only (`experiments/scripts/p19_guardrails.py`).
- [x] If rational saturation is used, treat `J_max` as explicit guard provenance:
  - log `J_max` (or derivation inputs) in row metadata,
  - recalibrate/freeze severity thresholds before claim use.
  - runtime emits guard provenance fields (`J_guard_mode`, `J_guard_radius_max`, `J_guard_rational_p`, `J_guard_radius_eps`) in run summary.
  - unbumped rational mode is rejected under `guard_schema_version=v19_guard_v1` (`tests/test_v19_guard_schema_smoke.py::test_v19_guard_schema_smoke_rejects_renamed_keys_and_unbumped_rational_mode`).
- [x] Severity definition must remain single-source and identical everywhere:
  - simulator emits authoritative severity,
  - campaign aggregates only (no re-derivation).
- [x] Emergency fallback must always be non-silent:
  - any `fallback > 0` sets row-level witness flag regardless of pass/fail.
- [x] `C_max` removal must be protected against slow-burn runaway:
  - monitor fallback usage on large-domain + long-horizon envelopes.
- [x] Velocity guard must not become a hidden absolute-unit cap:
  - radial semantics, deterministic adaptive reference (if used), and logged cap statistics.
- [x] Claim input allowlist must be mechanically enforced in code:
  - inferred proxies cannot fail claims,
  - `p2r_*` cannot fail claims unless explicitly `warn_only`.
- [x] Bucket discipline must remain explicit:
  - Bucket-A issues can invalidate claims,
  - Bucket-B issues can warn/demote claim eligibility but must not block learning runs.
- [x] Baseline-health recalibration must use multi-envelope, multi-seed robust statistics before freezing thresholds.
- [x] Cross-family comparison must be impossible by default:
  - enforce identity checks and explicit opt-in reasoned override only.
- [x] Migration checkpoint remains qualitative:
  - do not chase numeric parity with v18, only operator/telemetry/determinism sanity.
- [x] Trace discipline must include failed attempts and reversals, not only successful edits.
- [x] Any hard-radial -> rational-saturation transition must stay within `v19` family and be explicitly surfaced as a guard-semantics delta in metadata/docs plus policy-ID version bump.
  - schema-mode compatibility map currently allows only `hard_radial` for `v19_guard_v1` (`experiments/scripts/p19_guardrails.py`), preventing silent transition.
  - `v19` family identity and schema/policy pinning are required in claim lane (`tests/test_v19_family_activation_contract.py`, `tests/test_v19_calibration_semantic_mismatch_contract.py`).
  - versioning rule and documentation boundary are explicit in `Paper-19` and `19D` trace.

**Acceptance**
- No claim-path failure can be attributed to telemetry ambiguity or proxy-metric misuse.
- No claim-path pass can hide emergency fallback usage.

### **8.1 Daily Implementation Watchlist (Semantic Drift)**

Use this as the compact execution watchlist during active coding:
1. Severity source of truth:
   - severity is produced in simulator guard operators, never reconstructed in campaign code.
2. Hit fraction is harmless:
   - tolerance-based and diagnostic-only; cannot fail claims.
3. Emergency path is visible:
   - any fallback usage sets explicit row-level witness status.
4. Guard cap provenance is explicit:
   - cap values/derivations are logged and reproducible.
5. Claim allowlist is enforced in code:
   - inferred proxies and disallowed metrics hard-error before verdict.
6. Telemetry completeness is mandatory:
   - missing required severity/fallback fields fails before `2A/2D`.
7. Family identity stays strict:
   - all authoritative artifacts carry `v19` family identity and policy IDs.
8. Avoid guard-dominated "success":
   - sustained high severity is treated as a risk signal.
9. Migration sanity remains qualitative:
   - verify determinism/schema/stability; do not tune to replicate v18 numerics.
10. Trace log stays honest:
    - include reversals and failed attempts with evidence references.

---

## **9) Paper-19A Acceptance Criteria**

AC-19A-01:
- `v19` operator deltas are implemented as generation semantics (not optional `v18` modes).

AC-19A-02:
- Claim gates use native severity telemetry allowlist; disallowed inputs fail fast.

AC-19A-03:
- Baseline-health and robustness policy IDs are recalibrated/versioned for v19 claim envelopes.

AC-19A-04:
- Validation matrix (parity, time-matched RB512, multi-seed, determinism, two invariance axes) is executed with archived evidence.

AC-19A-05:
- v18/v19 family boundary and cross-generation opt-in are explicitly enforced in artifacts and compare logic.

AC-19A-06:
- Development trace and decision log are continuously maintained with reproducible evidence links.

AC-19A-07:
- If rational saturation fallback is adopted, A/B evidence, guard-provenance metadata, and recalibrated policy IDs are present while simulator family remains `v19`.

AC-19A-08:
- Bucket-A/B separation and `valid|warning|invalid` verdict semantics are enforced in authoritative outputs and pipeline behavior.

AC-19A-09:
- Single-source validity mapping is shared by `1C`/`2A`/`2D`, and bucket-valve smoke tests prove `invalid` stop vs `warning` continue semantics.

### **9.1) Acceptance Criteria Validation Matrix**

Authoritative machine-readable matrix artifact:
- `outputs/v19-closeout/acceptance_matrix_v1.json`

Automation metadata (schema-hardening):
- `schema_version` is explicit (`1.1.0`),
- `generated_by` includes script path/hash, command, and UTC timestamp,
- `runtime_policy_defaults` includes explicit resolved defaults (`policy`, `bundle`, `v_guard_claim_gate_enabled`, `device_class`, `calibration_axes`, `calibration_confidence`).

Validation runner:
- `experiments/scripts/validate_v19_acceptance_criteria.py`

Targeted contract test batches (S34):
- `outputs/v19-closeout/acceptance_test_run_s34_v2.json` (`59 passed`, `0 failed`)

| AC ID | Criterion | Verification method | Pass rule | Evidence | Status |
|---|---|---|---|---|---|
| AC-01 | v19 emits required native run_summary keys; missing keys hard-fail. | required-key check + guard schema tests | all required native keys present in representative claim run summary and targeted tests pass | `tests/test_v19_guard_schema_smoke.py`; `outputs/v19-validation-matrix-s5b-full/claim-runs/.../run_summary.json`; `outputs/v19-closeout/acceptance_test_run_s34_v2.json` | PASS |
| AC-02 | severity is simulator-native; campaign does not recompute `1-scale`. | static code scan + targeted tests | native severity assignments in simulator; no campaign-side recompute pattern | `simulations/active/simulation-v19-cuda.py`; `experiments/scripts/run_p18_campaign.py`; `outputs/v19-closeout/acceptance_matrix_v1.json` | PASS |
| AC-03 | bucket valve mapping is authoritative and shared across 1C/2A/2D. | call-site scan + bucket/warning contract tests | shared helper is used across phases and tests pass | `tests/test_v19_bucket_valve_smoke.py`; `tests/test_v19_warning_propagation_contract.py`; `experiments/scripts/run_p18_campaign.py` | PASS |
| AC-04 | non-silent fallback witness propagates to row + matrix surfaces. | matrix + signature artifact checks | all matrix rows carry `fallback_triggered`; known fail signature check passes | `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`; `outputs/v19-validation-matrix-s5b-full/known_fail_signature_check_v1.json` | PASS |
| AC-05 | cross-family compare default-deny with explicit opt-in. | boundary smoke artifact | blocked path returns `failed_cross_family_compare_blocked`; opt-in path succeeds | `outputs/v19-cross-family-boundary-smoke/summary.json`; `tests/test_compare_cross_family_boundary.py` | PASS |
| AC-06 | family activation uses strict signal consistency; mismatch invalidates. | family activation contract tests | targeted family activation suite passes | `tests/test_v19_family_activation_contract.py`; `outputs/v19-closeout/acceptance_test_run_s34_v2.json` | PASS |
| AC-07 | sweep runner deterministic and safe against reuse drift. | sweep contract tests + S4A summary | sweep contract tests pass; S4A has expected run counts | `tests/test_v19_calibration_sweep_contract.py`; `outputs/v19-section4-grid-v1/summary.json` | PASS |
| AC-08 | builder consumes run_summary contract and rejects missing required keys. | builder tests + S3 machinery smoke | builder contract tests pass; S3 machinery smoke `all_ok=true` | `tests/test_v19_calibration_bundle_builder.py`; `outputs/v19-section3-machinery-smoke/summary.json` | PASS |
| AC-09 | golden overwrite requires explicit allow-overwrite. | edge-hardening checks + copy contract tests | overwrite guard check true and copy contract tests pass | `outputs/v19-section3-edge-hardening/summary.json`; `tests/test_v19_calibration_copy_contract.py` | PASS |
| AC-10 | policy->bundle binding and semantic pin mismatch are hard-invalid. | semantic mismatch tests + edge-hardening checks | semantic mismatch tests pass and payload check true | `tests/test_v19_calibration_semantic_mismatch_contract.py`; `outputs/v19-section3-edge-hardening/summary.json` | PASS |
| AC-11 | S4A dataset frozen at 15/15/0 on CUDA. | S4A summary inspection | total/used/ignored = `15/15/0`, device class `cuda` | `outputs/v19-section4-grid-v1/summary.json` | PASS |
| AC-12 | S4B fixed-L dataset frozen at 9/9/0 on CUDA. | S4B summary inspection | total/used/ignored = `9/9/0`, all rows CUDA | `outputs/v19-section4b-v1/summary.json` | PASS |
| AC-13 | S4C two-axis preflight clean; merged 24/24/0 with high confidence. | S4C summary inspection | zero preflight errors; result bundle has `24/24/0`, `confidence=high`, `device_class=cuda` | `outputs/v19-section4c-twoaxis-v1/summary.json` | PASS |
| AC-14 | v-guard claim gate remains disabled in promoted bundle. | frozen bundle threshold inspection | `v_guard_severity_mean/p95.enabled=false` in bundle v5 | `experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v5.json` | PASS |
| AC-15 | v19 nightly golden lane routes by sim_family while identity drift remains strict. | selector witness + policy + matrix summary | selector resolves v19 golden and returns mismatch_count=0; matrix keeps identity-only drift classification | `outputs/v19-section4c-promotion-witness/v19-nightly-golden-selector-check.json`; `experiments/scripts/manifests/p18_nightly_policy_v1.json`; `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json` | PASS |
| AC-16 | canonical claim witness reaches 2D and nightly v19-golden selector compare is green. | promotion witness + selector check | claim chain reaches 2D in witness; selector check mismatch_count=0 | `outputs/v19-section4c-promotion-witness/summary-core-v2.json`; `outputs/v19-section4c-promotion-witness/v19-nightly-golden-selector-check.json` | PASS |
| AC-17 | S5B full matrix executed; known fail corner classified and signature-guarded. | matrix + signature reports | `6/6` cells, `5` reached 2D, `1` failed at 2A, signature check `overall_ok=true` | `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json`; `outputs/v19-validation-matrix-s5b-full/known_fail_signature_check_v1.json` | PASS |
| AC-18 | v18/v19 parity checkpoint passes qualitative criteria. | parity summary check | qualitative verdict is pass and all qualitative checks true | `outputs/v19-parity-checkpoint/summary_v2.json` | PASS |
| AC-19 | v18/v19 comparability boundary explicitly documented in p18/docs. | doc marker scan | boundary sections present in artifacts/goldens/readme/sim env docs | `experiments/p18/docs/ARTIFACTS.md`; `experiments/p18/docs/GOLDENS.md`; `experiments/p18/docs/README.md`; `experiments/p18/docs/SIM_ENV.md` | PASS |
| AC-20 | v19 user/agent guides exist and pin defaults/boundaries. | doc marker scan | 19B/19C exist and include policy/bundle defaults and boundary language | `experiments/papers/19B-ScaleFreeVariables-UserGuide.md`; `experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md` | PASS |

### **9.2) Formal Completeness Statement**

Paper-19 implementation is complete for the current scope and defaults:
- claim defaults resolve to `p19_claim_calibration_policy_v3 -> v19_claim_calibration_bundle_v5`,
- velocity guard claim gate remains disabled in promoted claim bundle,
- two-axis calibration confidence is `high`,
- full Section-5 matrix executed with one known fail corner explicitly classified and signature-guarded,
- v18/v19 parity checkpoint passed under qualitative migration criteria.

This closeout is implementation-complete for Paper-19 baseline semantics; rational-saturation A/B remains an optional follow-up item and is not part of current claim defaults.

### **9.3) Evidence Index (Top 10 Roots)**

| Root / Artifact | What it proves |
|---|---|
| `outputs/v19-closeout/acceptance_matrix_v1.json` | single authoritative AC-01..AC-20 validation matrix with pass/fail status |
| `outputs/v19-closeout/acceptance_test_run_s34_v2.json` | targeted contract suite evidence (`59 passed`) for guardrails/boundary/calibration contracts |
| `outputs/v19-section3-machinery-smoke/summary.json` | Section-3 sweep+bundle machinery baseline operational and contract-complete |
| `outputs/v19-section3-edge-hardening/summary.json` | overwrite refusal, semantic mismatch payload clarity, binding strictness |
| `outputs/v19-section4-grid-v1/summary.json` | Section-4A domain-scaling calibration dataset freeze (`15/15/0`, CUDA) |
| `outputs/v19-section4b-v1/summary.json` | Section-4B fixed-L/vary-dx dataset freeze (`9/9/0`, CUDA) |
| `outputs/v19-section4c-twoaxis-v1/summary.json` | Section-4C two-axis reconciliation (`24/24/0`, confidence `high`, bundle v5) |
| `outputs/v19-section4c-promotion-witness/summary-core-v2.json` | canonical claim-chain witness reaches through 2D with promoted defaults |
| `outputs/v19-validation-matrix-s5b-full/full_matrix_summary_v1.json` | full Section-5B matrix execution + expected fail-corner classification |
| `outputs/v19-parity-checkpoint/summary_v2.json` | qualitative v18/v19 migration parity checkpoint pass with explicit criteria |

Supplemental closeout memos:
- `experiments/papers/19E-ScaleFreeVariables-KnownCornerMemo.md`
- `experiments/papers/19F-ScaleFreeVariables-EvolutionStub.md`
