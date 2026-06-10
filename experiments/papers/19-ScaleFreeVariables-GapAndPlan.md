# Paper 19 - Scale-Free Variables GapAndPlan (v19 Generation)

Date: 2026-03-01

Companion inputs:
- `simulations/active/simulation-v18-cuda.py`
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`
- `experiments/papers/18D-ParameterSweep-ExperimentationLog.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19B-ScaleFreeVariables-UserGuide.md`
- `experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md`

## Purpose

Define a new simulator generation (`v19`) that removes or replaces hard, absolute caps/floors that are not scale-free across:
- spatial resolution/domain size, and
- coherence/identity mass regimes.

The target is not a cosmetic cleanup. The target is to make numerical guard behavior:
1. physically interpretable,
2. comparable across envelopes, and
3. non-dominant in claim gating.

## Gap Statement

Current `v18` behavior demonstrates a concrete mismatch:
- simulation phenomenology can be meaningful, while
- claim machinery (`2A` and downstream prerequisites) fails mainly because hard guards are triggered often.

Observed in practice:
- clamp-heavy regimes can fail `2A` due to binary guard flags,
- even when morphology/read-back trends are strong and consistent.

Conclusion:
- the system is not currently scale-free in high-impact numeric controls,
- and robustness policy over-weights hard-guard activation.

## Direction (Locked)

1. Treat this as a new simulator generation: `simulation-v19-cuda.py`.
2. Do not add new runtime "mode explosion" inside `v18`.
3. Keep `v18` semantics frozen for auditability.
4. Rebuild guard/policy semantics around severity metrics, not binary hit counting.
5. Treat `v19` outputs as a separate result family; cross-generation comparisons are opt-in and explicit.

## Scope

In scope:
- v19 fork from v18,
- replacement of high-impact absolute guards with scale/mass-invariant formulations,
- telemetry and policy updates needed for `2A/2D` and claim-path robustness interpretation.

Out of scope:
- changing RC theory terms,
- retroactively reinterpreting old `v18` results,
- forcing direct comparability between `v18` and `v19` winners.

## Invariance Principles

P1. Prefer dimensionless controls:
- thresholds should be relative to local/global statistics or physically normalized quantities.

P2. Preserve direction when guarding vectors:
- use radial scaling for vector clamps (`v`, `J`), not per-component clipping.

P3. Track severity, not only occurrence:
- record continuous attenuation metrics (`mean`, `p95`) instead of binary "any clamp" hit flags.

P4. Separate physics from numerics in policy:
- claim gates should fail on numerical pathology severity, not on harmless micro-clips.

P5. Preserve provenance:
- simulator generation and policy IDs must be explicit in all artifacts.

## Scale-Free Definition (Testable)

For Paper-19, "scale-free" means guard behavior and pass/fail interpretation should remain stable under:
1. Domain-size changes at fixed `dx` (vary `L` by changing `nx,ny`).
2. Resolution refinement at fixed physical `L` (vary `dx` with matched domain size).
3. Global coherence-mass scaling regimes (different initial `C` mass levels).

This does not require identical fields pointwise. It requires that:
- guard severity statistics remain in comparable bands,
- mechanism metrics (`p2r` trajectory class, `rb_gt_grad_*` occupancy class) retain qualitative ordering,
- claim gates do not flip solely due to unit-dependent hard limits.

Terminology boundary:
- scale-free controls: operator semantics and guard telemetry definitions stay dimensionless and consistent across envelopes.
- comparable outcomes: morphology/read-back outcomes are compared only under time-matched horizon and aligned seed policy; they are not required to be invariant pointwise.

## High-Impact Variables and v19 Treatment

### 1) Metric hard caps/floors (`G_ABS_MAX`, `DETG_MIN`, `DETG_MAX`)

Current:
- absolute component clamp and determinant floor/ceiling (`v18` `regularise_metric()`).

Problem:
- absolute bounds are grid/domain/mass dependent and can alter regime behavior across envelopes.

v19 approach:
- remove component-wise hard cap as primary mechanism.
- use SPD-consistent regularization with relative thresholds:
  - determinant floor relative to a running reference (`detg_ref`) rather than fixed absolute constant,
  - optional trace/eigenvalue-based stabilization with dimensionless epsilon.
- keep emergency absolute fallback only as last-resort NaN/Inf containment, with explicit telemetry.

Telemetry:
- `metric_reg_severity_mean`, `metric_reg_severity_p95`,
- `metric_reg_fallback_frac`.

### 2) Velocity and flux hard clips (`vel_max_cap`, `Jx/Jy clip [-10,10]`)

Current:
- `v` component-wise clip, then `J` component-wise clip.

Problem:
- axis bias, direction distortion, envelope-unit dependence, and binary clamp inflation in policy.

v19 approach:
- replace axis clip with radial clamp:
  - `v <- s_v * v`, `J <- s_J * J`, where `s in (0,1]`.
- clamp scale derived from adaptive (dimensionless) reference:
  - robust percentile or robust RMS-based envelope per step/window.
- no fixed per-axis hard limits as primary control.

Telemetry:
- `v_guard_scale_mean`, `v_guard_scale_p95`,
- `J_guard_scale_mean`, `J_guard_scale_p95`,
- derived severity: `1 - scale`.

### Optional fallback: smooth rational radial saturation for `J`

Use this only if hard radial clamp (`scale = min(1, J_max/r)`) shows boundary-kink artifacts
(for example cap-sticking or boundary-local oscillations) in v19 validation runs.

Definition (`J in R^d`, `r = |J|`, `J_max > 0`, `p >= 1`):
- `scale(r) = (1 + (r/J_max)^p)^(-1/p)`
- `J_sat = scale(r) * J`

Recommended default:
- `p = 2` (smooth transition, bounded output, direction preserved).
- `p -> inf` recovers hard radial clamp behavior.

Properties:
- for `r << J_max`, `scale ~ 1` (minimal effect),
- for `r >> J_max`, `scale ~ J_max/r` and `|J_sat| ~ J_max`,
- smooth (no hard kink) and direction-preserving.

Native telemetry contract (authoritative):
- `J_guard_scale = scale(r)` with `scale in (0,1]`,
- `J_guard_severity = 1 - J_guard_scale`,
- claim gates may fail only on native severity aggregates (`mean`, `p95`), not on inferred hit proxies.

Numerical requirements:
- compute `r = sqrt(|J|^2 + eps)` for stability near zero,
- clip `scale` to `(0,1]` if float noise causes overshoot,
- prefer FP32 for `r/scale` computation under mixed precision and cast back if needed.

Calibration/provenance requirements:
- `J_max` must be explicit and reproducible (envelope-calibrated or dimensionless-derived),
- log `J_max` (or derivation inputs) in row metadata,
- recalibrate severity thresholds if saturation is adopted (distribution shift is expected),
- keep hit-fraction metrics diagnostic-only, with tolerance (`scale < 1 - tol`) if reported.

Versioning rule:
- if this fallback replaces hard radial clamp semantics in production claim runs, keep simulator family as `v19`, record the guard-semantics delta explicitly in metadata/docs, record evidence in the v19 trace log, and freeze new policy IDs.

### 3) Coherence field bounds (`C_min/C_max`, hard cap at `C_max=5`)

Current:
- repeated hard clamp to `[0,5]`.

Problem:
- fixed upper bound is not scale/mass invariant and can suppress legitimate high-density local states.

v19 approach:
- keep non-negativity guard (`C >= 0`) as hard safety.
- remove fixed absolute upper cap from primary path.
- enforce stability via:
  - CFL-controlled stepping,
  - mass projection,
  - optional soft saturation with dimensionless reference (if needed), logged as severity.

Telemetry:
- `C_nonneg_corrections_frac`,
- `C_softsat_severity_mean` (if soft saturation is used).

Safety replacement contract:
- hard failure conditions are explicit: NaN/Inf propagation, non-finite operator metrics, or emergency fallback overuse.
- emergency containment remains allowed only as last resort and must be counted:
  - `C_emergency_fallback_frac`,
  - `C_emergency_fallback_severity_mean`.
- claim policy must enforce ceiling thresholds on fallback usage (versioned policy IDs).
- any nonzero emergency fallback must be non-silent in row-level status/evidence (`fallback_triggered=true` or equivalent), even when below claim-fail threshold.

### 4) `K` regularization floors/shifts (`DETK_MIN`, `EIG_MIN`, `EIG_SHIFT_MAX`)

Current:
- mostly absolute floors/shift thresholds.

Problem:
- absolute floors change effective operator behavior across magnitude regimes.

v19 approach:
- reparameterize regularization in relative form:
  - determinant floor relative to local/global `K` scale,
  - eigenfloor proportional to local trace magnitude (dimensionless epsilon),
  - eigen-shift limit expressed as fraction of local scale.
- keep mode identity explicit in metadata (single v19 semantics, no user-facing mode combinatorics).

Telemetry:
- `K_reg_severity_mean`, `K_reg_severity_p95`,
- `eig_shift_rel_mean`, `eig_shift_rel_max`.

### 5) Domain/homeostat clipping (`homeostat_cap`, domain scale clamp)

Current:
- hard cap in controller action and hard clamp on scale.

Problem:
- static caps can be envelope-sensitive and may create artificial saturation signatures.

v19 approach:
- control in normalized domain:
  - action as bounded fractional scale-rate,
  - cap defined in dimensionless step-rate space.
- keep hard safety bounds, but move policy interpretation to saturation severity over time.

Telemetry:
- `homeostat_sat_severity_mean`, `homeostat_sat_severity_p95`,
- `domain_scale_cap_severity_mean`.

### 6) Identity mass caps/scales (global cap and birth-gate fractions)

Current:
- cap tied to initialization-derived mass with hard clipping/scaling.

Problem:
- can be brittle across changes in initial mass distribution and envelope scaling.

v19 approach:
- normalize identity caps against explicit coherence mass references:
  - either dynamic `M_C(t)` or pinned baseline reference from run start, policy-selected.
- preserve gate semantics as dimensionless fractions.

Telemetry:
- `I_cap_severity_mean`,
- `I_birth_gate_pressure_mean`.

## Policy and Machinery Updates (Paper-18 stack compatibility)

## v19 Concrete Deltas (Implementation Handoff)

This section is the scope lock for simulator/machinery changes that define v19 semantics.

1. Flux guard delta (`J`):
- replace axis hard-clip (`Jx/Jy` component clipping) with radial magnitude clamp.
- emit native guard telemetry per step:
  - `J_guard_scale_*`,
  - `J_guard_severity_*` (`severity = 1 - scale`).

2. Velocity guard delta (`v`):
- replace fixed absolute velocity cap semantics with v19 guard semantics (radial/adaptive policy as specified by implementation).
- emit native telemetry:
  - `v_guard_scale_*`,
  - `v_guard_severity_*`.

3. Coherence cap delta (`C`):
- remove fixed hard upper cap as primary runtime behavior.
- preserve hard non-negativity.
- add explicit emergency fallback accounting:
  - `C_emergency_fallback_frac`,
  - `C_emergency_fallback_severity_*`,
  - row-level non-silent flag when fallback is nonzero.

4. Claim/robustness gate delta (`2A`/`2D` semantics):
- claim gates use native severity aggregates and stability witnesses only.
- inferred clamp proxies (for example pre/post peak-drop hit counting) are diagnostic-only.
- `operator_shift_flag` in claim contexts is severity-derived, not hit-fraction-derived.

### Replace binary clamp gate semantics

Current `2A` core gate:
- `readback_guard_pass == true && operator_shift_flag == false`,
- with strong dependence on binary clamp-hit fraction.

v19 policy change:
- define `readback_guard_pass` and `operator_shift_flag` using severity thresholds:
  - `J_guard_severity_mean <= threshold_mean`,
  - `J_guard_severity_p95 <= threshold_p95`,
  - keep `dt_adv_fallback_fraction` as independent stability witness.
- define `operator_shift_flag` from severity thresholds only; legacy `hit_frac` remains diagnostic-only.

Guard observability contract:
- claim-path policy must consume native guard telemetry fields (`*_guard_scale_*`, `*_severity_*`).
- inferred guard proxies (for example pre/post peak-drop hit counting) are not allowed as claim-fail inputs.

Severity units contract:
- severity is defined from attenuation scale as `severity = 1 - scale`, with `scale in (0,1]`.
- aggregations used by policy are explicitly named (`severity_mean`, `severity_p95`) and must be computed from the same per-step definition in simulator and campaign machinery.

### Baseline-health policy recalibration

For long 512/2000 claim envelopes:
- baseline-health should emphasize validity + operator stability,
- morphology drift (e.g. `p2r` drift) should be informational/warn unless explicitly configured otherwise.

### Stiffness valve (strict claims, flexible learning)

Use two policy buckets so v19 does not block exploration while still protecting claim meaning.

Bucket A (hard, claim-integrity rules; non-negotiable):
- native telemetry only for claim-fail inputs,
- non-silent fallback witnesses,
- claim-gate allowlist enforcement,
- versioned policy IDs for threshold changes,
- strict cross-family boundary by default.

Bucket B (soft, exploration guidance; non-blocking):
- morphology drift metrics such as `p2r_*`,
- sub-threshold severity elevations,
- partial calibration coverage flags (for example low seed count).

Validity levels contract:
1. `valid`:
   - claim-eligible path may proceed.
2. `warning`:
   - run may proceed through full analysis chain, but `claim_eligible=false`.
3. `invalid`:
   - stop condition (for example NaN/Inf, missing required native telemetry, hard identity mismatch).

Operational rule:
- do not block learning on Bucket-B warnings; block only claim promotion when required.

### Calibration workflow (severity thresholds)

Minimum reproducible recipe:
1. Select calibration envelopes on both invariance axes:
   - fixed `dx`, varying `L` (e.g. `nx=128,256,512` at same `dx`),
   - fixed `L`, varying `dx` (matched physical size).
2. Run baseline (`xi=1.0`, `zeta=1.0`) with seeds `{1, 42, 2}` where feasible.
3. Compute threshold candidates from robust statistics:
   - center by median,
   - spread by MAD or percentile bands (`p90/p95`).
4. Freeze thresholds into versioned policy IDs and manifests.
5. Record calibration envelope/seeds/stats in policy payload for audit.
6. Threshold-tightening rule:
   - do not tighten any claim threshold without publishing baseline distribution evidence (at minimum median + `p95`) and explicit cutoff rationale.

Golden calibration bundle contract:
- use one canonical repository path for claim-calibration bundles:
  - `experiments/policies/calibration/v19/golden/`.
- policy builder writes one canonical JSON bundle per policy ID containing:
  - envelope set, seeds, robust-stat method, thresholds, and source hashes.
- every claim campaign copies the exact bundle JSON into reports so calibration provenance is one-hop auditable.

### Analysis stage consistency

`2C1/2C` must consume simulator-backed severity fields in v19 claim runs.
- avoid synthetic fallback semantics for claim adjudication roots.

### Metrics to trust (Claim vs Explore)

| Context | Allowed as primary decision inputs | Diagnostic-only / not allowed to fail claims |
|---|---|---|
| Claim gating (`2A`/`2D`/claim verdict path) | native severity metrics (`*_guard_severity_mean/p95`), determinism status, emergency fallback usage (`*_fallback_frac/severity`), NaN/Inf validity checks, `dt_adv_fallback_fraction`, severity-derived `operator_shift_flag` | endpoint-only morphology ratios (for example `p2r_tail_over_init`) as hard fail, inferred clamp proxies (for example pre/post peak-drop hit counts), non-time-matched cross-envelope metric comparisons |
| Explore ranking (`2C1`/scoreboards) | `p2r_tail_mean`, `rb_gt_grad_pct_last`, `rb_gt_grad_pct_mean`, lens-specific ranking metrics | none (explore may inspect any metric), but outputs must be labeled non-claim and must not override claim gate policy |

### Mechanical enforcement checks (must-fail rules)

1. Claim-gate input allowlist:
- claim gate evaluator must enforce a metric allowlist for claim-fail decisions.
- any claim-fail metric marked `source=inferred_proxy` is a hard error.
- any `p2r_*` metric used as claim-fail input is a hard error unless policy marks it `warn_only=true`.

2. Required telemetry presence:
- for v19 claim runs, fail before gate evaluation if required native telemetry is missing:
  - `J_*_severity_*`,
  - `v_*_severity_*` (when velocity guard is active),
  - `C_emergency_fallback_*`.
- missing required telemetry yields explicit failure code (`failed_missing_guard_telemetry` or equivalent).

3. Cross-family identity boundary:
- simulator family identity (`sim_version`, script identity hash/commit) must be present in:
  - stage-run row artifacts (`1C` row outputs),
  - robustness outputs (`2A`),
  - cross-paper/nightly compare inputs (`3B`/`3C`).
- cross-generation comparisons are disallowed by default and require explicit opt-in policy (`allow_cross_sim_family=true` or equivalent) with evidence.

4. Validity-level semantics:
- Bucket-A violations produce `invalid` and stop claim progression.
- Bucket-B issues produce `warning` and force `claim_eligible=false` without blocking explore-chain execution.

5. Single-source validity mapping:
- implement one authoritative mapping helper used by `1C` baseline health, `2A`, and `2D`.
- inputs: native telemetry aggregates + missing-telemetry/identity/NaN flags.
- outputs (canonical): `validity_level`, reason code, and `claim_eligible`.
- `claim_eligible=true` only when `validity_level=valid`.

6. Pipeline control-flow contract:
- stop pipeline only on `invalid`.
- continue downstream analysis on `warning`, but enforce `claim_eligible=false`.
- do not treat `warning` as terminal failure in explore/diagnostic tracks.

### Implementation watchlist (semantic drift prevention)

During implementation, prioritize these checks to avoid reintroducing v18 failure modes under new names:
1. Simulator-native severity is authoritative:
   - compute and emit `scale`/`severity` inside guard operators only.
2. Hit-fraction is diagnostic-only:
   - if present, tolerance-based (`scale < 1 - tol`) and never claim-fail.
3. Emergency containment is non-silent:
   - any fallback usage must surface row-level witness status.
4. Guard caps remain scale-free in provenance:
   - `J_max`/`v` guard derivation is explicit, reproducible, and logged.
5. Claim gate allowlist is mechanical:
   - inferred proxies and non-allowlisted metrics hard-fail evaluation setup.
6. Missing telemetry fails early:
   - no claim-gate execution without required native severity fields.
7. Family boundary is strict:
   - `v19` identity must be carried through all authoritative artifacts.
8. Guard does not become the model:
   - sustained high severity is treated as guarded-regime risk, not an automatic success.
9. Migration checkpoint is qualitative:
   - do not tune to match v18 numeric values.
10. Trace log records reversals:
    - failed attempts and abandoned thresholds remain visible.

## Auditability Contract

Must hold throughout v19 rollout:

1. `v18` remains frozen and valid for prior claims.
2. `v19` artifacts must include explicit simulator identity:
   - `sim_version`, script path/hash (or commit-derived identity).
3. Cross-generation comparability is opt-in only:
   - default: `v18` and `v19` are separate result families.
4. Policy IDs must version-bump where semantics change:
   - robustness, baseline-health, operator-regime policies.
5. Policy freeze rule:
   - once a `*_claim_*_vK` policy ID is used in any claim artifact, thresholds are frozen.
   - any threshold change requires a new policy ID version.

## Implementation Plan (v19)

### Phase 0 - Migration checkpoint (before broad sweeps)

Deliverables:
- one checkpoint run showing v19 reproduces v18 baseline qualitatively on a small legacy envelope (for example `64x64`) while exposing new native guard severity telemetry.
- checkpoint note declaring v19 ready for Lens-RB512 campaign use.
- `v19_guard_schema_smoke` test implemented and passing, with negative fixture coverage for allowlist hard-error and missing telemetry failure.
- bucket-valve smoke test implemented with three enforced cases:
  - missing native telemetry -> `invalid` (hard stop),
  - nonzero fallback below threshold -> `warning` + `fallback_triggered=true` + pipeline continues with `claim_eligible=false`,
  - clean run -> `valid` + `claim_eligible=true`.

Exit checks:
- qualitative baseline behavior parity (non-claim, sanity-level only),
- guard telemetry availability and schema completeness,
- no early numerical regressions in smoke.

### Phase 1 - Simulator fork and core numeric replacement

Deliverables:
- `simulations/active/simulation-v19-cuda.py` from v18 baseline.
- radial vector guards for `v` and `J`.
- removal/replacement of fixed `C_max` hard cap.
- relative (scale-aware) metric/`K` regularization.
- optional fallback branch documented: smooth rational radial `J` saturation (activate only with evidence + policy-ID recalibration and explicit guard-semantics delta documentation).

Exit checks:
- no runtime regressions in smoke runs (`64`, `128`, `512`),
- deterministic replay still passes under same seed+envelope.

### Phase 2 - Telemetry schema update

Deliverables:
- per-step severity fields for velocity/flux/metric/K/homeostat/identity guards.
- summary fields emitted into row result metrics.

Exit checks:
- telemetry present in headless runs,
- extraction layer (`run_p18_campaign.py`) parses all new fields.

### Phase 3 - Policy recalibration

Deliverables:
- new baseline-health policy IDs for v19 claim envelopes.
- new robustness core gate based on severity metrics.
- updated operator-regime policy thresholds for v19.

Exit checks:
- `2A` no longer fails due to micro-clip inflation alone,
- clearly clamp-dominated runs still fail.

### Phase 4 - Campaign integration and docs

Deliverables:
- v19 manifests/examples,
- Paper-19 implementation checklist and user/agent guides (if split like 18A/18B/18C),
- migration note explaining v18/v19 semantics separation.

Exit checks:
- full chain (`1A` to `3B`) on a reference v19 claim root,
- nightly digest includes v19 provenance fields.

## Validation Matrix

Minimum validation set:
1. Envelope parity run (v18 vs v19) on same seed and initial field.
2. Time-matched run on Lens-RB512 (`nx=512`, `dx=0.1`, `steps=2000`).
3. Multi-seed (`>=3`) robustness check for top v19 candidate rows.
4. Determinism audit with simulator backend (`1D`).
5. Fixed `dx`, varying `L` invariance check (domain-size axis).
6. Fixed `L`, varying `dx` invariance check (resolution axis).
7. If saturation fallback is evaluated: hard-radial vs rational-saturation A/B on same seed/envelope, comparing:
   - `J_guard_severity_mean/p95`,
   - `rb_gt_grad_pct_last`,
   - `p2r` tail metrics,
   - determinism status.

Required comparison outputs:
- phenotype metrics (`p2r`, tail stats),
- local dominance metrics (`rb_gt_grad_*`),
- guard severity metrics,
- pass/fail outcomes for `2A/2D`.

## Risks and Mitigations

R1. Under-guarding after removing hard caps:
- mitigate with staged rollout and emergency fallback counters.

R2. Policy overfitting to one envelope:
- mitigate by calibrating thresholds on multiple seeds and at least two grid scales.

R3. Migration confusion (`v18` vs `v19`):
- mitigate with strict provenance labeling and non-comparable-by-default rule.

R4. Silent synthetic-path usage in claim contexts:
- mitigate with explicit claim-mode requirement: simulator-executed analysis artifacts.

R5. Hard radial clamp boundary-kink artifacts:
- mitigate with optional rational radial saturation fallback plus A/B evidence, policy-ID recalibration, and explicit guard-semantics delta documentation (still within `v19` family).

## v2 Extension (after v19 baseline)

If rotations are reintroduced for combined studies:
- fork a `v19-rot` line from `v17` rotation substrate (or equivalent),
- keep Paper-19 scale-free guard semantics consistent across both non-rotation and rotation lanes,
- preserve separate lineage IDs and policy IDs per lane.

## Paper-19 Acceptance Criteria

AC-01:
- v19 uses no primary axis-wise hard clip for `v`/`J`; radial/smooth guard semantics are active.

AC-02:
- `2A` uses severity-based guard criteria (not binary clamp-hit fraction).

AC-03:
- baseline-health claim policy for 512/2000 is calibrated for v19 envelope and documented.

AC-04:
- claim-path full chain is runnable with v19 and produces `1A..3B` artifacts without synthetic-only substitution in claim analysis.

AC-05:
- v18 and v19 provenance and comparability boundaries are explicit and enforced.

AC-06:
- claim gates use native severity telemetry; inferred hit-proxy metrics are diagnostic-only.

AC-07:
- emergency fallback usage remains below policy thresholds in claim-eligible runs.

AC-08:
- if rational saturation is adopted for claim paths, version/provenance/policy recalibration evidence is present and claim gates remain severity-native.

AC-09:
- Bucket-A/B policy split and `valid|warning|invalid` semantics are enforced:
  - Bucket-A violations invalidate claims,
  - Bucket-B issues remain non-blocking for exploration and demote claim eligibility.

AC-10:
- A single authoritative validity-mapping function is used across `1C`, `2A`, and `2D`, and bucket-valve smoke tests pass for `invalid|warning|valid` control-flow behavior.
