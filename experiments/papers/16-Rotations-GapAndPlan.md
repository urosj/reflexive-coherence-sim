# Paper 16 - Rotations Gap and Plan (simulation-v17)

## Summary

Paper 16 defines a conservative, provenance-first plan for adding rotational structure to RC simulations to address the implosion failure mode without hiding behavior behind external forcing.
All implementation in this paper is scoped to a dedicated `simulation-v17` lane.

The key correction is semantic:

- "rotation as seed" must be one-shot or finite warmup only,
- persistent rotational transport is a dynamics channel and must be labeled explicitly,
- stateful rotational memory is a distinct model class from stateless constitutive closure.

This paper separates those cases and gives an implementation and evaluation contract that can be audited.

## Problem Statement

### G1 - Score axis mismatch

Identity persistence can remain high while morphology collapses (compact high-peak core, shrinking support, low field interaction). A run can look "persistent" on identity counts while failing as a non-imploding body plan.

### G2 - Implosion as transport/geometry failure

Implosion typically appears as:

- increasing peakiness,
- shrinking active area,
- shrinking effective radius,
- contractile adaptive-domain behavior,
- weak boundary activity and sparse maintenance dynamics.

### G3 - Forcing ambiguity in prior rotation proposals

If a prescribed rotational field is injected continuously, improved morphology may be actuator-driven rather than RC-emergent. This breaks interpretability and provenance.

### G4 - Numerical safety

Naive vortex formulas can be singular and produce CFL violations. Rotation must be divergence-safe, capped, and instrumented.

## Design Principles

1. No hidden forcing: every rotation mode must declare whether rotation is seed-only, warmup-limited, or persistent constitutive coupling.
2. Single transport path: when enabled, rotation enters through flux composition only:

   `J_total = J_RC + J_rot`, with `J_rot = C * u_rot`.

3. Divergence-safe construction: `u_rot` must be built from a streamfunction:

   `u_rot = (d_y psi, -d_x psi)`.

4. Provenance-first telemetry: runs must record rotation mode and safety witnesses.

## Scope (v1)

In scope:

- 2D rotational transport only,
- streamfunction-based construction,
- vortex-list seed/warmup and reflexive constitutive modes,
- morphology + persistence + provenance evaluation.
- implementation in `simulation-v17` only (no retrofit path in this paper).
- runtime-first configuration via simulator CLI flags with mandatory sidecar provenance.

Out of scope:

- Hopf/Mobius/phase-field extensions,
- multi-field topological dynamics,
- claiming topological invariants in 2D as solved.
- landscape DSL/compiler rotation primitives in v1.

### v1 Delivery Mode (Runtime-First, No DSL/Compiler Dependency)

v1 does not require landscape schema/compiler updates. Rotation is configured at simulator runtime via CLI flags (or equivalent runtime config surface), with strict telemetry/provenance.

Required provenance hardening:

- emit `rotation_config.json` into each run artifact directory with resolved values (`mode`, `omega`, `sigma`, `warmup_steps`, `memory_gamma`, `dx`, `dt`, `cap_speed_used`, thresholds).

Rationale:

- fastest iteration for hypothesis testing,
- avoids schema churn before a stable rotation recipe exists,
- keeps v1 claims focused on solver dynamics and morphology outcomes.

## Corrected Rotation Semantics

### Phase R1 - Rotation as seed, not persistent channel

#### R1a: One-shot seed

- Vortex primitives shape initial morphology only.
- `seed_only` may modify `C_init` (and optionally identity placement), but must not add any runtime `J_rot` contribution after `t=0`.
- No rotational transport term during subsequent evolution.

#### R1b: Warmup-limited channel

- Rotational channel active only on `t in [0, T_warmup]`.
- After warmup: `J_rot = 0`.
- Optional smooth ramp-down near warmup end.

Contract: after warmup, no rotation term exists unless R2 is explicitly enabled.

### Phase R2 - Rotation as constitutive coupling

#### R2 (stateless constitutive)

- `psi = f(state_t)` each step.
- No additional evolved state variable.
- Recommended initial reflexive forms:
  - `psi = omega * blur(|grad C|)`,
  - `psi = omega * blur(|J_RC|^2)`.
- Reflexive `psi` inputs must be derived from RC-only quantities (for example `J_RC`, not `J_total`) to avoid rotation self-driving through its own injected channel.

#### R2B (stateful memory, optional)

- `psi_{t+1} = (1-gamma) psi_t + gamma psi_reflexive(state_t)`.
- Introduces an additional memory state.
- Allowed only with explicit labeling and bounded-energy guardrails.

## Model-Class Labels

To avoid conflation, every run must be classified as one of:

- `seed_only` (R1a),
- `warmup_vortex` (R1b),
- `reflexive_constitutive` (R2),
- `reflexive_memory` (R2B).

## Minimal Runtime Contract

Insertion point in transport loop:

1. Compute `J_RC`.
2. Compute/update `psi` based on mode.
3. Compute `u_rot = grad_perp(psi)` and apply speed cap.
4. Compute `J_rot = C * u_rot`.
5. Compose `J_total = J_RC + J_rot`.
6. Continue divergence update and metric update with `J_total`.

Numerical guards:

- per-cell speed cap for `u_rot`,
- optional warmup decay multiplier,
- `rot_cfl_max` witness, defined as `rot_cfl_max = max(|u_rot|) * dt / dx`,
- `rot_scale_min` witness (clipping severity).

## CLI Contract (v1 Runtime Interface)

In v1, CLI/runtime config is authoritative; DSL/compiler rotation blocks are deferred.

Core mode selection:

- `--rotation-mode {off,seed_only,warmup_vortex,reflexive_gradC,reflexive_J2,reflexive_J2_memory}`

Semantics:

- `off`: no rotation channel.
- `seed_only`: modify initial condition only; no runtime `J_rot`.
- `warmup_vortex`: runtime `J_rot` only for first `warmup_steps`.
- `reflexive_gradC`: runtime constitutive `psi` from `|grad C|`.
- `reflexive_J2`: runtime constitutive `psi` from `|J_RC|^2`.
- `reflexive_J2_memory`: stateful-memory variant (explicitly different model class).

Strength/geometry flags:

- `--rot-omega FLOAT`
- `--rot-sigma FLOAT` (v1 default interpretation: world units)
- `--rot-cap-speed FLOAT|auto`
- `--rot-core-radius FLOAT` (optional, reserved for future core-regularized profiles)

Warmup flags:

- `--rot-warmup-steps INT`
- `--rot-warmup-ramp INT`
- `--rot-warmup-decay INT`

Memory-mode flag:

- `--rot-memory-gamma FLOAT`

Seed/warmup vortex specification:

- single-vortex flags:
  - `--rot-seed-kind {ring,gaussian}`
  - `--rot-seed-center X,Y|auto_com`
  - `--rot-seed-strength FLOAT`
  - `--rot-seed-radius FLOAT`
  - `--rot-seed-width FLOAT` (ring)
- optional multi-vortex override:
  - `--rot-vortex-json PATH`

Auto-cap policy:

- `rot-cap-speed=auto` resolves from envelope as `0.25 * dx / dt`.
- for adaptive-`dt` lanes, v1 policy is `auto_dynamic_dt`: evaluate this relation per-step with current `dt_t`; record resolved cap statistics in telemetry/sidecar.

## `rotation_config.json` Sidecar Contract (v1)

Each run emits a sidecar with resolved runtime rotation config (for example under `.../simulation-v17-cuda/seed-1/rotation_config.json`), including:

- mode and version fields (`rotation_mode`, `rotation_version`),
- resolved envelope and safety defaults (`dx`, `dt` or `dt_policy`, `cap_speed_mode`, `cap_speed_used`, `rot_cfl_warn`, `rot_cfl_fail`),
- provenance (`psi_builder_source`, `uses_total_flux=false`, `adds_runtime_J_rot`, runtime schedule),
- seed spec (single-vortex or JSON override),
- guardrail thresholds (`eps_warmup`, `theta_rot_med_thresh`, `theta_rot_q90_thresh`).

The sidecar is mandatory for reproducibility in v1 CLI-first runs.

Reference schema example:

```json
{
  "rotation_mode": "warmup_vortex",
  "rotation_version": "v1",
  "resolved": {
    "dx": 0.1,
    "dt": 1.0,
    "cap_speed_mode": "auto",
    "cap_speed_used": 0.025,
    "rot_cfl_warn": 0.25,
    "rot_cfl_fail": 0.50,
    "omega": 0.5,
    "sigma": 0.05,
    "warmup_steps": 200,
    "warmup_ramp": 20,
    "warmup_decay": 20,
    "memory_gamma": null
  },
  "provenance": {
    "psi_builder_source": "J_RC",
    "uses_total_flux": false,
    "adds_runtime_J_rot": true,
    "runtime_J_rot_schedule": "warmup_only"
  },
  "seed_spec": {
    "seed_kind": "ring",
    "seed_center_mode": "auto_com",
    "seed_center": [0.5, 0.5],
    "seed_strength": 2.0,
    "seed_radius": 0.32,
    "seed_width": 0.03,
    "vortex_json_path": null
  },
  "audits": {
    "eps_warmup": 0.01,
    "theta_rot_med_thresh": 0.5,
    "theta_rot_q90_thresh": 1.0
  }
}
```

## Provenance and Telemetry Requirements

Every run packet must include:

- `rotation_mode`,
- `rotation_source` (`none|seed_only|warmup_vortex|reflexive_state|reflexive_memory`),
- `psi_builder_source` (required for reflexive modes; `J_RC` for J2 builders),
- `warmup_steps`,
- `steps_total`,
- `memory_gamma`,
- `rot_enabled_fraction` (schedule-based fraction where warmup/rotation gate is ON),
- `rot_nontrivial_fraction` (magnitude-based fraction where `J_rot_rms > eps_rot`),
- `J_rot_rms`, `J_rc_rms`, `J_rot_over_rc` (median, q90),
- `rot_speed_max`,
- `rot_cfl_max`,
- `rot_scale_min`,
- `rot_cfl_status` (`ok|warn|fail` using `rot_cfl_warn/rot_cfl_fail` thresholds),
- `rot_cfl_warn`, `rot_cfl_fail` (resolved values used by this run),
- `rot_saturation_frac` (fraction of sampled steps where `rot_scale_min < rot_saturation_scale`),
- `rot_outside_domain_l1` (domain-mask leakage witness; strict mode expects `0.0`),
- `warmup_enabled_fraction_expected = warmup_steps / total_steps` (when `mode=warmup_vortex`),
- `warmup_audit_pass`,
- `rot_params_resolved` (resolved omega/sigma/cap/warmup/memory values).
- guardrail thresholds used at scoring time (`eps_warmup`, `theta_rot_med_thresh`, `theta_rot_q90_thresh`).

For memory modes:

- `psi_rms`,
- `psi_max`,
- `corr(|u_rot|, |grad C|)` or `corr(|u_rot|, |J_RC|)`.

Reflexive provenance field:

- `psi_builder_source` must be `J_RC` for reflexive-J2 modes.

Warmup audit rule:

- for `warmup_vortex`, require `|rot_enabled_fraction - warmup_enabled_fraction_expected| <= eps_warmup`.

Forcing-dominance scalar:

- per step define `theta_rot_t = J_rot_rms_t / (J_RC_rms_t + eps)`; aggregate as median and q90 in packet outputs.

### v1 default guardrails (engineering defaults)

These defaults are engineering guardrails for reproducible v1 comparisons in `simulation-v17`.  
They are not theory-derived constants and may be tightened after reference-run calibration.

- `eps_warmup = max(0.01, 2/total_steps)` (practical default is typically `0.01` in common run lengths),
- `rot_cfl_warn = 0.25`,
- `rot_cfl_fail = 0.50`,
- `cap_speed_default = 0.25 * dx / dt` (for adaptive-`dt` lanes: evaluate with current `dt_t`; chosen so capped rotation alone satisfies `rot_cfl_max <= 0.25`),
- `rot_saturation_scale = 0.2`,
- `rot_saturation_frac_max = 0.10`,
- `theta_rot_med = 0.5`,
- `theta_rot_q90 = 1.0`.

Rationale:

- `eps_warmup` is an audit tolerance for step-accounting discretization; it is not tuned for performance.
- `eps_warmup` is set to catch warmup shutoff bugs while remaining robust to off-by-one step accounting.
- `rot_cfl_warn/fail` establish conservative safety headroom (`warn`) and a hard instability line (`fail`) for explicit advection-like transport contributions.
- `cap_speed_default` is tied to `dx/dt` so cap semantics remain stable across envelopes instead of drifting with timestep changes.
- `rot_saturation_scale` and `rot_saturation_frac_max` detect runs that are persistently cap-saturated (aggressive forcing-like behavior).
- `theta_rot_med` and `theta_rot_q90` are chosen to identify rotation-dominated transport without rejecting modest helper-channel behavior.
- The objective is to prevent provenance drift and keep rotation runs comparable while testing non-implosion hypotheses.

Interpretation note:

- These thresholds are guardrails, not optimization targets.
- Passing a guardrail does not prove reflexive rotation.
- Failing a guardrail does not disprove reflexive rotation; it indicates the run is rotation-dominated and should be interpreted as forcing-like in v1 analyses.
- `rot_cfl_status=fail` marks a run invalid for scientific interpretation in v1.

## Evaluation Contract

Rotation is accepted only if morphology improves without provenance regressions.

### Morphology metrics (tail and full-run)

- radius proxy (`Rg` and `R_tail/R_init`),
- active area (`Aq` and `A_tail/A_init`),
- peakiness (`p2r` tail level and trend),
- core-vs-cortex split (`core_mass_frac` within a fixed COM-centered core radius, or equivalent `ringness` ratio),
- optional ring/cortex interaction metrics.

### Identity and field persistence

- identity persistence must not degrade materially,
- field persistence and organism composite scores must be reported together.

### Provenance guards

- no material increase in floor/clamp engagement,
- read-back efficacy lanes should not collapse,
- `rot_cfl_status` must not be `fail` (and `warn` runs are labeled CFL-risk),
- cap saturation guard: flag forcing-like if `rot_saturation_frac > rot_saturation_frac_max`,
- forcing-like dominance threshold is explicit: flag if `median(J_rot_over_rc) > theta_rot_med` or `q90(J_rot_over_rc) > theta_rot_q90`.

### Cross-branch comparability guard (Tier A/B/C)

For paired/branched evaluations (baseline/rb/rb2):

- FRG/LCE/OCR attribution contract: `beta` (read-back strength) is the only branch-varying parameter.
- Rotation is treated as shared envelope state, not a branch variable.
- rotation configuration must match across branches unless explicitly allowed,
- packet verifier default policy: `rotation_mode_mismatch_allowed = false`,
- required equality checks: `rotation_mode`, `rot_params_resolved`, and key provenance fields (`rotation_source`, `psi_builder_source` when applicable).

Concrete mismatch examples that invalidate beta-only attribution:

- baseline `rotation=off`, rb/rb2 `rotation=reflexive_*`,
- same `rotation_mode` but mismatched warmup schedule (for example `warmup_steps` drift),
- same nominal flags but different resolved values (`cap_speed_used`, `dt_policy`).

Verifier/aggregator behavior:

- hard-fail FRG branch packet validation on rotation mismatch by default,
- optional override is exploratory only and must set `frg_envelope_clean=false`,
- FRG/LCE/OCR tables must surface `frg_envelope_clean` so mismatched runs are excluded from beta-effect claims.

#### TierB/TierC Operator Note: Verifier Invariants (Strict)

Goal: for TierB/TierC packets, the measured response must reflect only intended `beta` perturbation; baseline/rb/rb2 must be envelope-identical except `beta`.

Required invariants:

1. Same envelope across branches (script/version, seed/grid/steps, solver modes, init field provenance).
2. Same resolved rotation configuration across branches (`rotation_mode`, `rot_params_resolved`, `rotation_source`, `psi_builder_source` when applicable).
3. Well-formed beta triplet (Suite A/B structure with explicit `frg_suite` and `beta_triplet`).
4. Provenance/domain guard: reflexive-J2 modes must use `psi_builder_source=J_RC`; rotation outside active domain must be zero by witness.

Strict verifier pseudocode:

```python
def verify_packet_strict(packet):
    require(packet.frg_suite in {"A", "B"})
    require(set(packet.branches.keys()) == {"baseline", "rb", "rb2"})

    for b in ("baseline", "rb", "rb2"):
        require_exists(packet[b]["scores_json"])
        require(
            "rotation_config_json" in packet[b] or "rot_params_resolved" in packet[b]
        )

    env_keys = [
        "sim_script_id", "version_id", "seed",
        "nx", "ny", "dx", "steps",
        "closure_mode", "nonlocal_mode", "domain_mode",
        "init_field_hash",
    ]
    for k in env_keys:
        assert eq3(packet["baseline"][k], packet["rb"][k], packet["rb2"][k]), fail(f"env_mismatch:{k}")

    # dt may be fixed or adaptive-policy based
    assert eq3(packet["baseline"]["dt_policy"], packet["rb"]["dt_policy"], packet["rb2"]["dt_policy"]), fail("env_mismatch:dt_policy")
    if packet["baseline"]["dt_policy"] == "fixed":
        assert eq3(packet["baseline"]["dt"], packet["rb"]["dt"], packet["rb2"]["dt"]), fail("env_mismatch:dt")

    rot_keys = ["rotation_mode", "rotation_source", "warmup_steps", "memory_gamma", "rot_params_resolved"]
    for k in rot_keys:
        assert eq3(packet["baseline"][k], packet["rb"][k], packet["rb2"][k]), fail(f"rot_mismatch:{k}")

    if packet["baseline"]["rotation_mode"] in {"reflexive_J2", "reflexive_J2_memory"}:
        assert packet["baseline"]["psi_builder_source"] == "J_RC", fail("provenance:psi_source")
        assert packet["rb"]["psi_builder_source"] == "J_RC", fail("provenance:psi_source")
        assert packet["rb2"]["psi_builder_source"] == "J_RC", fail("provenance:psi_source")

    # domain-mask witness required for strict mode
    for b in ("baseline", "rb", "rb2"):
        assert packet[b]["rot_outside_domain_l1"] == 0.0, fail(f"provenance:domain_mask:{b}")

    b0, b1, b2 = packet["beta_triplet"]
    assert len({b0, b1, b2}) == 3, fail("beta_triplet_degenerate")
    if packet["frg_suite"] == "B":
        d1 = b1 - b0
        d2 = b2 - b1
        assert d1 > 0, fail("suiteB_delta_nonpositive")
        assert abs(d2 - d1) <= 1e-9, fail("suiteB_nonuniform_delta")

    return PASS
```

Rationale: `beta` must be the only delta across branches; otherwise FRG/LCE/OCR stop isolating read-back effects.

## Experiment Matrix (minimal)

Baseline:

- rotation off.

R1a:

- seed-only morphology variants (no runtime rotation).

R1b:

- warmup sweeps: `warmup_steps` x `omega`.

R2:

- stateless reflexive sweeps: `omega` x `sigma`.

R2B (optional):

- memory sweeps: `omega` x `sigma` x `memory_gamma`.

Stop criteria:

- strong clamp/floor dependence,
- poor morphology despite high rotational power,
- safety witness violations.

## Risks and Mitigations

Risk: rotation overwhelms RC channel.

- Mitigation: cap speed, monitor `J_rot_over_rc`, enforce conservative sweep ranges.

Risk: spinning compact core (no real morphological rescue).

- Mitigation: gate on radius/area metrics, not just persistence counts.

Risk: memory mode behaves as hidden forcing.

- Mitigation: explicit model-class labeling, bounded `psi`, mandatory telemetry.

## Acceptance Criteria

A rotation configuration is successful only if all hold on at least one previously imploding case:

1. Morphology improves:
   - `R_tail/R_init >= r_min`,
   - `A_tail/A_init >= a_min`,
   - tail peakiness bounded.
2. Identity persistence is not materially degraded.
3. Provenance remains clean:
   - no material clamp/floor inflation,
   - read-back efficacy does not collapse.
4. Safety witnesses pass:
   - `rot_cfl_max <= rot_cfl_fail`,
   - non-pathological cap usage (`rot_saturation_frac <= rot_saturation_frac_max`).
5. Forcing-like dominance is not triggered:
   - `median(J_rot_over_rc) <= theta_rot_med`,
   - `q90(J_rot_over_rc) <= theta_rot_q90`.

## Versioning Policy (v17 Only)

Paper 16 is a `v17` paper. Rotation work described here is implemented in a distinct `simulation-v17` codepath and treated as a separate experiment family with its own contracts and baselines.
`v17` results are not directly comparable to `v16` baselines unless rotation is `off` and the remaining solver envelope is matched.
Within v17, v1 rotation claims must remain comparable across runs using the same CLI/runtime envelope and resolved sidecar config.

## Paper 16 v1 Clarifications (Pre-Iteration-1)

The following clarifications are normative for v1 implementation and verification:

1. Canonical runtime interface uses `--rot-*` flag names from this paper/checklist.

2. `rot_sigma` is specified in world units; convert using `sigma_px = rot_sigma / dx`.

3. For adaptive-`dt` lanes, `rot-cap-speed=auto` is evaluated per-step when rotation is enabled:
   `cap_t := 0.25 * dx / dt_t`.
   When rotation is disabled at a step, cap statistics use `NaN` for that step.

4. `rotation_config.json` must include `dt_policy` (and, when available, a `dt` summary/hash witness) and cap statistics
   `cap_speed_used_min`, `cap_speed_used_median`, `cap_speed_used_max` computed over enabled steps (or all steps with disabled steps as `NaN`).

5. Warmup gate indexing uses solver main-loop telemetry step numbers:
   `rot_gate_on_t := (step_index < rot_warmup_steps)`, where `step_index` is the simulation update-loop counter.

6. `warmup_enabled_fraction_expected = warmup_steps / steps_total` is clipped to `[0, 1]` before auditing.

7. Reflexive source drift detector (fail-fast):
   for `reflexive_J2` and `reflexive_J2_memory`, `psi_builder_source` must be `"J_RC"`, and `psi` must be built from an RC-only buffer computed before adding `J_rot`;
   if any code path provides `J_total` to the `psi` builder, abort.

8. `seed_only` may alter initialization artifacts only; runtime `J_rot` is always zero after `t=0`.

9. `rot_params_resolved` is the canonical branch-equality bundle for baseline/rb/rb2 strict checks and must include:
   `rot_sigma_world` and/or deterministic sigma conversion fields (`sigma_px` with `dx`), vortex-json identity/hash, and seed parameters (including runtime-unused seed fields).

10. TierB/TierC strict verification defaults to rotation-envelope strictness for branch comparability (`rotation_mode_mismatch_allowed=false` by default).

11. v1 grid-spacing assumption for sigma conversion is `dx == dy`; if that assumption is ever relaxed, conversion policy must be versioned explicitly.

## Next Steps

1. Implement the `simulation-v17` pilot with explicit mode labels and telemetry.
2. Run minimal matrix on one known imploding cell.
3. If v1 finds stable recipes, decide go/no-go for v2 landscape DSL/compiler integration of rotation primitives.
4. Only then consider phase/topology extensions (post-v1).

## Reference CLI Presets (v1)

Seed-only (true initial-only):

- `--rotation-mode seed_only --rot-seed-kind ring --rot-seed-center auto_com --rot-seed-strength 1.0 --rot-seed-radius 0.32 --rot-seed-width 0.03`

Warmup bootstrap:

- `--rotation-mode warmup_vortex --rot-warmup-steps 200 --rot-warmup-ramp 20 --rot-warmup-decay 20 --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05`

Reflexive boundary swirl:

- `--rotation-mode reflexive_gradC --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05`

Reflexive J2 with memory:

- `--rotation-mode reflexive_J2_memory --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05 --rot-memory-gamma 0.05`
