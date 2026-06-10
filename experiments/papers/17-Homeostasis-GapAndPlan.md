# Paper 17 - Homeostasis Gap and Plan (v18 + v17 v2)

## Summary

Paper 17 introduces a claim-grade homeostasis layer that addresses a gap left open by Paper 16 rotations:
rotations are a useful shear/redistribution channel, but they are not a general envelope stabilizer for adaptive multi-basin imploders.

This paper splits delivery into two lanes:

- `v18` (derived from `v16`): Homeostasis v1 without rotations.
- `v17` v2 (derived from Paper-16 lane): Homeostasis + Rotations.

The key contract is strict separation of intervention roles:

- rotations remain a flux channel (`J_total = J_RC + J_rot`),
- homeostasis remains a bounded viability/envelope controller,
- both are provenance-auditable, branch-equality-verifiable, and claim-safe.

## Problem Statement

### G1 - Rotation is not sufficient for multi-basin rescue

Paper-16 results show rotation can improve selected objectives in constrained envelopes, but does not reliably rescue multi-basin imploders under strict claim-grade constraints.

### G2 - Missing reflexive viability feedback loop

Current loops can collapse morphology (area/radius/core balance) in adaptive+nonlocal regimes without an explicit low-bandwidth homeostatic regulator.

### G3 - Hidden forcing risk

Any stabilizer can become covert forcing unless:

- source provenance is RC-only and explicit,
- authority is bounded with saturation witnesses,
- dominance over RC dynamics is measured and gated.

### G4 - Comparability risk across TierB/TierC

Without strict equality bundles and sidecar hashing for homeostasis parameters, paired-branch readback claims are fragile.

## Design Principles

1. Reflexive-only inputs: homeostasis reads RC-only state (for example `C`, `gradC`, `J_RC`, morphology scalars), never post-intervention totals by default.
2. Bounded authority: per-step intervention is capped and saturation is auditable.
3. Two-timescale control: homeostasis acts slower than core RK2 transport.
4. Single insertion points: intervention enters at one explicit stage per mechanism.
5. Strict identity bundles: resolved params + hashes + dt policy must match across paired branches by default.
6. Explainable telemetry: each mechanism must expose witnesses for non-dominance and numerical safety.

## Scope

### v1 scope (`v18`): Homeostasis extensions of `v16`

In scope:

- `H1` Domain homeostat (default and preferred): modifies adaptive-domain remap policy only.
- `H2` Balanced source-sink homeostat (optional research path): adds conservative integral-zero source/sink term to `dC/dt`.
- strict telemetry, sidecars, verifier integration, and matrix evaluation.

Out of scope for v1:

- rotation channel in `v18`,
- DSL/compiler changes,
- topology/phase-field extensions.

### v2 scope (`v17`): Homeostasis x Rotations

In scope:

- preserve Paper-16 rotation semantics exactly,
- add homeostat as separate, auditable intervention channel,
- evaluate rotation-only vs homeostat-only vs combined on known imploders.

Out of scope for v2 (initial):

- changing rotation CLI semantics from Paper-16,
- uncontrolled mixed intervention paths.

## Model-Class Labels

Every run must emit one explicit model class label.

### `v18` model classes

- `rc_v16` (homeostat off)
- `homeostat_domain_v1`
- `homeostat_balanced_v1`
- `homeostat_domain+balanced_v1`

### `v17` v2 model classes

- `rotation_v1` (Paper-16 baseline)
- `rotation_v1+homeostat_domain_v1`
- `rotation_v1+homeostat_balanced_v1` (optional later)

These labels are required in telemetry meta, snapshot meta, run summary, and sidecar payloads.

## Runtime Contract

### `v18` v1 core contract (relative to `v16`)

Core loop remains:

`phi -> v -> J_RC -> div(J_RC)` + identity + nonlocal + RK2 + metric update + invariant projection.

### Canonical H1 viability definition (frozen for v1)

To prevent semantic drift, v1 freezes one canonical primary target definition:

- primary target: `A_active`
- measurement field: post-RK2, post-clamp/projection `C` used just before domain remap
- measurement timing: **pre-remap** (before any homeostat/domain rescale is applied)
- ordering detail (frozen): measurement is taken **after** mass projection on the updated metric and **before** any remap regularization/resampling.
- support policy: same support policy used by morphology gates (policy id and threshold value must be recorded in manifest/sidecar)
- frame: effective-domain masked area fraction
- frozen support components:
  - `A_active_threshold` (numeric or quantile rule),
  - `A_active_mask_source` (`reference|current|fixed`),
  - `A_active_morph_cleanup` policy (for example `none|open|close`, with kernel params if used).
- required sidecar id field:
  - `A_active_policy_id` (for example `A0_postRK2_preRemap_thr0.5_nomorph`).

Any change to this definition requires a version bump and migration note.

#### H1 Domain homeostat (`v18`)

- Reads viability scalar(s) from pre-remap current state (`A_active`, `Rg`, `core_mass_frac`, `mask_churn`; one canonical target required).
- Computes bounded correction `h_t`.
- Applies only at domain remap policy stage (adaptive scale policy), not as a transport flux term.

Controller form (v1 frozen policy):

- H1 is a **multiplicative correction** around existing domain policy scale, not a replacement:
  - `domain_scale_used = domain_scale_policy * (1 + h_t)` then clipped by configured bounds.
- Emit `domain_scale_ratio = domain_scale_used / domain_scale_policy` as a first-class witness.
- Enforce bounded expansion policy:
  - `domain_radius_max_ratio` (relative to initial radius) must be declared and logged.
  - emit `domain_cap_hit_fraction` when this cap binds.

Invariant:

- no new transport flux path is introduced.

#### H2 Balanced source-sink (`v18`, optional)

- Adds `S_homeo(x,t)` in RHS stage.
- `S_homeo` must be:
  - RC-only sourced,
  - per-step integral-zero (within epsilon),
  - magnitude-capped with saturation telemetry.

Invariant:

- mass/invariant projection contract must remain within declared tolerance.
- dominance over RC RHS must be measured and gated (not only balance residual).

### `v17` v2 contract (rotation + homeostat)

- Keep Paper-16 flux composition unchanged:
  - `J_total = J_RC + J_rot`.
- Add H1 at domain remap stage (post-RK2 as in current loop ordering).
- Default provenance rule:
  - homeostat builder consumes RC-only signals, not post-intervention totals.

Hard provenance guard (required):

- if homeostat builder receives post-intervention signals (for example from `J_total`) while RC-only mode is active, fail-fast.
- post-intervention sourcing is allowed only with explicit opt-in flag and explicit provenance label in metadata/sidecar.

## CLI Contract

CLI-only configuration in v1/v2. No DSL/compiler dependency.

### Homeostasis flags (`v18` and `v17` v2)

- `--homeostat-mode {off,domain,balanced,domain_plus_balanced}`
- `--homeostat-target {A_active,Rg,core_mass_frac}` (default `A_active`)
- `--homeostat-setpoint {init,EMA,VALUE}` (default `init`)
- `--homeostat-gain FLOAT`
- `--homeostat-cap FLOAT`
- `--homeostat-ema-gamma FLOAT`

Balanced-only:

- `--homeostat-source-shape {mask_high,gradC_band}`
- `--homeostat-source-cap FLOAT`
- `--homeostat-source-balance {global,local}`

### Rotation compatibility (`v17` v2)

All `--rot-*` flags from Paper-16 remain canonical and unchanged.

## Provenance, Sidecars, and Identity Bundles

### Canonical resolved bundles

- `homeostat_params_resolved` (new canonical bundle)
- `rot_params_resolved` (Paper-16 canonical bundle, unchanged)
- `dt_policy` + dt summary/hash witnesses
- content hashes for any external intervention file inputs

### Sidecar outputs

`v18`:

- `homeostat_config.json` per run artifact root
- sidecar must include frozen target-policy fields:
  - `A_active_policy_id`,
  - `A_active_threshold`,
  - `A_active_mask_source`,
  - `A_active_morph_cleanup`.

`v17` v2:

- `rotation_config.json` (existing)
- `homeostat_config.json` (new)
- optional `intervention_config.json` linking both payloads and hashes

### Strict branch equality (TierB/TierC default)

For baseline/rb/rb2 paired runs, default strict verifier must require equality of:

- envelope + `dt_policy` + dt summary/hash,
- `homeostat_params_resolved`,
- `rot_params_resolved` (if rotation enabled),
- sidecar hashes.

`beta` remains the only allowed branch delta unless explicit opt-out is supplied.

## Telemetry and Auditing Requirements

### Per-step minimum witnesses

`v18`:

- `homeostat_enabled`
- `homeostat_error`
- `homeostat_action`
- `homeostat_cap_used`
- `homeostat_saturation_frac_step`
- `domain_scale_policy`, `domain_scale_used` (H1)
- `domain_scale_ratio`
- `homeostat_source_rms`, `homeostat_source_balance_residual` (H2)
- safety witnesses: `dt`, `cfl_core`, and outside-domain leakage witness if applicable
- `homeostat_outside_domain_l1` (required for adaptive runs)

`v17` v2:

- all Paper-16 rotation witnesses unchanged,
- plus all homeostasis witnesses above.

### Run-summary minimum aggregates

- `homeostat_engaged_fraction`
- `homeostat_saturation_fraction`
- `homeostat_action_min|median|max`
- `homeostat_error_min|median|max`
- `homeostat_over_rc_med|q90` (for H2; compare homeostat RHS magnitude to RC RHS)
- `theta_homeo_med|q90` where `theta_homeo_t = atan(homeostat_over_rc_t)`
- `domain_scale_ratio_min|median|max`
- `domain_cap_hit_fraction`
- `homeostat_validity` (`valid|warning|invalid_for_rc_claims`)
- `homeostat_invalid_reason` (`saturation|domain_cap_hit|dominance|balance_residual|leakage|provenance|masked_stabilization|`)
- existing rotation summary witnesses where rotation is enabled (`theta_rot_*`, CFL, leakage, warmup/provenance audits)

### Invalidation / claim discipline

Required gating defaults:

- if `homeostat_saturation_fraction` exceeds configured threshold, mark run non-claim-grade (`invalid_for_rc_claims` or declared warning policy),
- if homeostat dominance (`homeostat_over_rc` or `theta_homeo`) exceeds threshold, mark non-claim-grade,
- if leakage / provenance checks fail, strict verifier fails.
- if remap churn/boundary oscillation witnesses exceed thresholds, classify as masked stabilization and non-claim-grade.
- if `domain_cap_hit_fraction` exceeds threshold, classify as masked stabilization and non-claim-grade.

Run-summary QoL contract:

- set one canonical status and reason:
  - `homeostat_validity = valid | warning | invalid_for_rc_claims`
  - `homeostat_invalid_reason = "" | saturation | domain_cap_hit | dominance | balance_residual | leakage | provenance | masked_stabilization`
- when multiple invalidation conditions trigger, choose reason by fixed precedence and emit the precedence policy in metadata.

Default quantitative contracts (v1):

- `homeostat_domain_delta_cap_per_step` (relative scale change cap) must be declared and logged.
- default cap policy is low-bandwidth; threshold values are embedded in manifest/sidecars.
- default saturation invalidation threshold is declared (recommended initial policy: 5-10% of steps).
- adaptive-domain expansion cap is declared and logged (recommended initial policy: `domain_radius <= 1.25 * domain_radius_init`).
- cap-hit invalidation threshold is declared and logged (recommended initial policy: non-claim-grade if cap hits are persistent).

## Evaluation Contract

### Morphology and implosion metrics

Required full-run and tail-window metrics:

- `non_implosion_pass`
- `R_tail/R_init`
- `A_active_tail/A_active_init`
- `p2r_tail/init`
- `core_mass_frac_tail`
- `ringness_tail`
- domain trajectory (`domain_area`, `domain_radius`) for adaptive runs

### Readback and attribution

- TierB/TierC FRG/OCR/LCE summaries,
- `frg_envelope_clean` enforcement unchanged.

Reporting rule remains mandatory:

- rows with `frg_envelope_clean=false` are hidden or marked non-attributable to beta.

Rescue-vs-mask distinction (required for claims):

- A run is counted as rescued only if non-implosion pass is achieved **without**:
  - excessive homeostat saturation,
  - remap churn explosion/boundary oscillation,
  - dominance invalidation.
- Otherwise classify as masked stabilization, not rescue.

## Experiment Matrix

### `v18` v1 matrix (homeostasis only)

Required:

- baseline: `homeostat=off`,
- H1 sweep (primary): `gain x cap` with canonical target `A_active`, setpoint `init` plus optional `EMA`,
- H2 sweep (optional/research): small `source_shape x gain x cap` grid,
- at least:
  - one known multi-basin imploder envelope (primary rescue target),
  - one secondary condition/cell for harm-check and generality.

Imploder reproduction harness (required early):

- maintain a pinned, fast repro harness for at least one known failing imploder envelope.
- run this harness before and after controller changes to prevent target drift.

### `v17` v2 matrix (rotation + homeostasis)

Required:

- rotation-only controls (use Paper-16 claim-grade winners where applicable),
- homeostat-only controls,
- combined rotation+homeostat grid (`small gain/cap`) on imploder envelope,
- strict paired-branch envelope equality default on all TierB/TierC rows.

## Risks and Mitigations

1. Hidden forcing through homeostat authority
   - Mitigation: caps, saturation telemetry, dominance metrics, strict invalidation policy.
2. Remap artifacts from H1
   - Mitigation: remap churn witnesses, leakage witness, low-bandwidth defaults.
3. H2 bias/invariant drift
   - Mitigation: per-step balance residual check, hard-fail above epsilon, strict source caps.
4. Parameter sprawl and reproducibility drift
   - Mitigation: canonical presets, strict resolved bundles, sidecar hashing, matrix manifests.
5. Rotation-homeostat interaction regressions
   - Mitigation: staged rollout (`v18` prove H1 first, then integrate into `v17` v2 with unchanged Paper-16 rotation contract).

## Acceptance Criteria

### `v18` v1 acceptance

1. On at least one known imploder envelope:
   - baseline (`homeostat=off`) fails non-implosion gate,
   - H1 flips to pass without dominance/saturation invalidation, without leakage/provenance failures, and without remap-churn masking.
2. H2 path (if executed):
   - either passes stricter dominance + balance rules,
   - or is explicitly labeled experimental/non-claim-grade.
3. Reproducibility:
   - another engineer can reproduce baseline + H1 sweep from runbook/scripts only.
4. Off-parity discipline:
   - `homeostat=off` parity holds at both dynamics and summary-envelope levels (dt policy/hash + morphology summaries within tolerance).

### `v17` v2 acceptance

1. Paper-16 rotation-only behavior remains contract-stable.
2. On target multi-basin imploder:
   - combined rotation+H1 achieves non-implosion pass without forcing-like invalidation and without CFL fail.
3. TierB/TierC strictness:
   - branch equality passes by default for rotation + homeostasis bundles.
4. Attribution cleanliness:
   - `frg_envelope_clean=true` for claim rows.

## Delivery Order (Suggested)

1. `v18` scaffold and homeostasis CLI + sidecar contracts.
2. H1 runtime insertion + pinned imploder reproduction harness.
3. telemetry + strict verifier updates.
4. H1 matrix on known imploder + secondary condition.
5. Optional H2 prototype with strict balance/dominance guards.
6. Integrate H1 into `v17` while preserving Paper-16 rotation contracts.
7. Combined matrix (`rotation-only`, `homeostat-only`, `combined`) and claim-grade evaluation.

## Paper 17 v1 Clarifications (Pre-Iteration-1)

- canonical H1 target for v1 is `A_active` with frozen definition (pre-remap, post-RK2/projection field).
- frozen `A_active` policy is encoded as `A_active_policy_id` and includes threshold, mask source, and morph-cleanup policy.
- H1 is multiplicative around existing domain policy (`domain_scale_used = domain_scale_policy * (1 + h_t)`), not policy replacement.
- low-bandwidth defaults are explicit and versioned:
  - per-step relative domain-scale delta cap,
  - setpoint EMA gamma/time constant,
  - saturation invalidation threshold.
- H2 dominance is gated with both ratio and angle:
  - `homeostat_over_rc_*`,
  - `theta_homeo_* = atan(homeostat_over_rc_*)`.
- homeostat provenance defaults to RC-only inputs; post-intervention inputs require explicit opt-in and are tagged in sidecar metadata.
- homeostat hashing canonicalization matches rotation hashing policy (sorted keys, stable float canonicalization, normalized signed zero, deterministic handling for non-finite values).
- `homeostat_outside_domain_l1` is mandatory for adaptive runs and participates in strict cleanliness checks.
- bounded domain expansion gate is mandatory:
  - `domain_radius_max_ratio` declared,
  - `domain_cap_hit_fraction` emitted,
  - persistent cap-hitting is non-claim-grade.

## One-Sentence Gap Closure

Rotations provide reflexive shear, not envelope homeostasis; Paper 17 adds the missing bounded viability feedback loop and tests whether homeostasis alone (`v18`) and with rotations (`v17` v2) can rescue multi-basin imploders under strict claim-grade provenance.
