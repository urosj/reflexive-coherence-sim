# Paper 18 - Parameter Sweep GapAndPlan (Parameter Space Only)

Date: 2026-02-25

Companion inputs:
- `simulations/active/simulation-v18-cuda.py`
- `experiments/papers/17-Homeostasis-GapAndPlan.md`
- `experiments/papers/17A-Homeostasis-ImplementationChecklist.md`
- `experiments/papers/17B-Homeostasis-ExperimentationLog.md`
- `experiments/papers/17C-Homeostasis-ComparisonNote.md`

Note:
- This draft intentionally contains parameter-space mapping only.
- No execution plan is included yet.

## Cross-Generation Traceability Rule (18 <-> 19*)

Paper-18 remains the canonical contract for the v18 parameter-sweep framework and its claim/explore mechanics.

When policy/mechanism changes are introduced in Paper-19 (`19*`) for v19:
1. Full normative specification lives in `19*` documents.
2. `18`/`18A` must still include a short delta pointer in affected sections, containing:
   - what changed (one-line summary),
   - where the normative spec is located (`19*` file + section),
   - whether the change affects claim gates, explore ranking, or artifact identity.
3. No silent semantic drift is allowed: if `18` behavior differs from `19`, both docs must explicitly state the boundary.

## 18 -> 19 Delta Pointer Index (Affected Areas)

This table is a pointer index only. `v18` semantics in this paper remain frozen; normative `v19` behavior is defined in `19*`.

| Affected v18 area | What changed in v19 (one-line) | Normative v19 location | Impact scope |
|---|---|---|---|
| Robustness/operator guard inputs | Binary clamp-hit semantics were replaced by native severity telemetry + bucket valve (`invalid|warning|valid`). | `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` -> "Replace binary clamp gate semantics", "Stiffness valve"; `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` Sections 1-2 | `claim` (primary), `explore` interpretation |
| 1C/2A/2D validity mapping | Single authoritative validity helper is shared across phases; claim-fail input allowlist is enforced (no proxy gates). | `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` -> "Policy and Machinery Updates"; `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` Sections 0-2 | `claim`, artifact integrity |
| Nightly/cross-family compare boundary | Cross-family compare is default-deny; nightly golden is selected by `sim_family` with explicit v19 golden lane. | `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` -> "Auditability Contract"; `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` Sections 5 + 6 | artifact identity/comparability |
| Calibration policy surface | v19 claim defaults resolve to two-axis calibrated policy/bundle (`p19_claim_calibration_policy_v3` -> `v19_claim_calibration_bundle_v5`). | `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` -> "Calibration workflow"; `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` Sections 3-4 | `claim` |

## Scope

This document lists parameters that feed the v18 main loop path responsible for:
- `C` evolution (`rhs_C` and `rk2_step`), and
- geometry/metric evolution (`update_metric_from_K` and regularization),
- plus upstream signals that directly alter those paths (`spark_mask`, `I_sum`, adaptive domain/homeostat remap).

Telemetry-only and UI/export-only flags are excluded.

## Main Loop Usage Map

Runtime order in `update(...)`:
1. `step_events(...)` computes `spark_mask`.
2. `step_core(...)` -> `rk2_step(...)`:
   - `rhs_C(...)` -> `compute_flux(...)` -> `delta_P_over_delta_C(...)`
   - RK2 + clamp + projection
   - `update_metric_from_K(...)`
   - projection again
3. `step_domain(...)` optionally remaps `C`, `g`, `I_cont`, `I_tensor` (adaptive + homeostat).
4. `update_continuous_identity(...)` and `step_closure(...)` update identity fields that feed later `I_sum`.

## Parameter Space (Sorted by Importance + Where Used)

### Rank A - Highest-Effect Theory Couplings (directly shape PDE and tensor terms)

| Parameter | Source | Where used | Effect |
|---|---|---|---|
| `lam_pot` | code constant scaled by env `RC_NEGCTRL_LAM_SCALE` | `Vprime_base`, `update_metric_from_K` (`lam_pot*C*g`) | Core potential slope and metric potential term; first-order effect on both `C` and `g`. |
| `kappa_grad` | code constant | `delta_P_over_delta_C` (`phi = -kappa_grad*laplace_B + dV`) | Gradient-penalty strength in variational drive for flux. |
| `mobility` | code constant | `compute_flux` (`v = -mobility*grad(phi)`) | Transport speed scale before CFL and velocity clamps. |
| `xi_grad` | code constant | `update_metric_from_K` (`xi_grad*gradC outer-product`) | Direct geometry tensor contribution from coherence gradients. |
| `zeta_flux` | code constant | `update_metric_from_K` via `zeta_flux_eff` | Base flux-to-geometry coupling magnitude. |
| `RC_READBACK_BETA_RB` | env | forms `zeta_flux_eff = zeta_flux * RC_READBACK_BETA_RB` | Scales `J⊗J` metric coupling; major branch behavior lever. |
| `alpha_id` | code constant | `rhs_C` (`dCdt += alpha_id*I_sum`) | Identity-source injection into coherence RHS. |
| `eta_id` | code constant | `update_metric_from_K` (`eta_id*I_sum*gradC outer-product`) | Identity-mediated geometry coupling. |
| `nonlocal_mode` | CLI (`--nonlocal-mode`) | `compute_nonlocal_proxy`, `rhs_C` | Enables/disables nonlocal term path. |
| `nonlocal_strength` | CLI (`--nonlocal-strength`) | `rhs_C` (`+ nonlocal_strength*proxy`) | Nonlocal contribution amplitude in `dC/dt`. |
| `nonlocal_kernel_passes` | CLI (`--nonlocal-kernel-passes`) | `_build_nonlocal_kernel_fft` (`NONLOCAL_KERNEL_SIGMA_CELLS`) | Effective nonlocal kernel radius/shape. |

Fixed high-effect constants in same path (not CLI):
- `Vprime_with_sparks_and_identity`: spark deepening coefficient `0.05`, identity tilt coefficient `0.02`.
- Toggles `USE_SPARK_DEEPENING`, `USE_IDENTITY_TILT` gate those terms.

### Rank B - Domain/Homeostat Intervention Couplings (high when adaptive domain is active)

| Parameter | Source | Where used | Effect |
|---|---|---|---|
| `domain_mode` | CLI (`--domain-mode`) | `step_domain` gate | Turns adaptive remap on/off. |
| `domain_adapt_strength` | CLI (`--domain-adapt-strength`) | `step_domain` pressure->scale policy | Adaptive scale authority. |
| `domain_adapt_interval` | CLI (`--domain-adapt-interval`) | `step_domain` cadence gate | How often remap/homeostat can act. |
| `DOMAIN_SCALE_GAIN` | code constant | `step_domain`, `_homeostat_domain_controller` | Global gain from pressure/action to remap scale. |
| `homeostat_mode` | CLI (`--homeostat-mode`) | runtime guard + `step_domain` insertion path | Enables H1 domain controller when `domain`/`domain_plus_balanced`. |
| `homeostat_target` | CLI (`--homeostat-target`) | `_homeostat_measure_target` | Measurement objective (`A_active`, `Rg`, `core_mass_frac`). |
| `homeostat_setpoint` | CLI (`--homeostat-setpoint`) | `_homeostat_resolve_setpoint` | Setpoint policy (`init`, `EMA`, `VALUE`). |
| `homeostat_gain` | CLI (`--homeostat-gain`) | `_homeostat_domain_controller` | Error-to-action gain. |
| `homeostat_cap` | CLI (`--homeostat-cap`) | `_homeostat_domain_controller` | Action clamp bound. |
| `homeostat_ema_gamma` | CLI (`--homeostat-ema-gamma`) | `_homeostat_resolve_setpoint` | EMA update bandwidth. |
| `homeostat_source_shape` | CLI | resolved metadata only in current v18 H1 path | Scaffold-only for balanced mode (not active dynamics yet). |
| `homeostat_source_cap` | CLI | resolved metadata only in current v18 H1 path | Scaffold-only for balanced mode (not active dynamics yet). |
| `homeostat_source_balance` | CLI | resolved metadata only in current v18 H1 path | Scaffold-only for balanced mode (not active dynamics yet). |
| `RC_HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO` | env | `_homeostat_domain_controller` | Minimum allowed scale / max radius expansion limit. |
| `RC_HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH` | env | validity in run summary | Claim invalidation threshold for cap-hit frequency. |
| `RC_HOMEOSTAT_SATURATION_INVALID_THRESH` | env | validity in run summary | Claim invalidation threshold for saturation frequency. |
| `HOMEOSTAT_SATURATION_EPS` | code constant | `_homeostat_domain_controller` | Clamp detection epsilon (`abs(raw-bounded)>eps`). |
| `RC_HOMEOSTAT_A_ACTIVE_THRESHOLD` | env | `_homeostat_measure_target` for `A_active` | Active-mask threshold; directly changes measured error signal. |
| `RC_HOMEOSTAT_CORE_THRESHOLD` | env | `_homeostat_measure_target` for `core_mass_frac` | Core mass threshold for target measurement. |
| `RC_HOMEOSTAT_VALUE_A_ACTIVE` | env | VALUE setpoint default | Fixed VALUE default for `A_active`. |
| `RC_HOMEOSTAT_VALUE_RG` | env | VALUE setpoint default | Fixed VALUE default for `Rg`. |
| `RC_HOMEOSTAT_VALUE_CORE_MASS_FRAC` | env | VALUE setpoint default | Fixed VALUE default for `core_mass_frac`. |

Fixed policy choices in current H1 implementation:
- `HOMEOSTAT_A_ACTIVE_MASK_SOURCE = "current"`
- `HOMEOSTAT_A_ACTIVE_MORPH_CLEANUP = "none"`
- `HOMEOSTAT_A_ACTIVE_POLICY_ID = "A0_postRK2_preRemap_thr0p5_nomorph"`
- `HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID = "domain_remap_interval_gate_v1"`

### Rank C - Upstream Spark/Identity/Closure Drivers (indirect but strong on `spark_mask` and `I_sum`)

| Parameter | Source | Where used | Effect |
|---|---|---|---|
| `closure_mode` | CLI (`--closure-mode`) | `step_events`, `step_closure` | Routes spark and identity update behavior; controls whether closures actively feed `I_sum`. |
| `events_control_in_core` | CLI (`--events-control-in-core`) | `step_events` when `closure_mode=off` | Whether soft spark signal reaches core path in off mode. |
| `closure_softness` | CLI (`--closure-softness`) | `step_events`, `update_identities` | Blend hard/soft spark and birth-collapse gates. |
| `spark_softness` | CLI (`--spark-softness`) | `compute_intrinsic_spark_fields` | Soft detector transition sharpness. |
| `collapse_softness` | CLI (`--collapse-softness`) | `update_identities` | Damping near identity mass collapse threshold. |
| `spark_rel_det_thresh` | code constant | `compute_intrinsic_spark_fields` | Spark hard/soft detector determinant threshold. |
| `spark_rel_grad_thresh` | code constant | `compute_intrinsic_spark_fields` | Spark hard/soft detector gradient threshold. |
| `g_id`, `d_id`, `D_id` | code constants | `update_continuous_identity`, `update_identities`, `estimate_dt` (`dt_diff` via `D_id`) | Identity growth/decay/diffusion dynamics; also enters CFL via diffusion bound. |
| `id_cont_source_scale` | code constant | `update_continuous_identity` | Spark-driven continuous identity source amplitude. |
| `id_birth_amp` | code constant | identity seeding/source scales | Birth amplitude baseline. |
| `id_birth_sigma` | code constant | `seed_identity_at`, `seed_identities_at_batch` | Spatial spread of seeded identities. |
| `id_birth_interval` | code constant | `update_identities`, `compute_closure_observables` | Birth cadence gate. |
| `id_birth_per_step` | code constant | `update_identities`, `compute_closure_observables` | Birth capacity per step. |
| `id_min_mass` | code constant | `update_identities`, collapse diagnostics | Survival/pruning threshold. |
| `max_identities` | code constant | `update_identities` | Capacity ceiling for identity channels. |
| `spark_birth_sparks_min` | code constant | `update_identities`, closure observables | Spark activity gate for births. |
| `identity_cap_fraction` | CLI (`--identity-cap-fraction`) | sets `I_global_mass_cap` | Global cap on total identity mass. |
| `identity_birth_gate_fraction` | CLI (`--identity-birth-gate-fraction`) | `update_identities`, observables | Birth mass gate threshold. |
| `coherence_bg_floor` | CLI (`--coherence-bg-floor`) | initial structured mass, `step_domain` pressure | Background subtraction for structured mass and adapt pressure. |
| `id_cont_collapse_ref` | code constant | `compute_continuous_collapse_scores` | Collapse observability reference level. |
| `activity` | CLI (`--activity`) | pre-run mapping via `map_activity(...)` | Macro control that rewrites `identity_cap_fraction`, `identity_birth_gate_fraction`, `closure_softness`, `spark_softness`, `collapse_softness`. |

### Rank D - PDE/Numerical Stability and Regularization (strong on robustness; medium on qualitative regime)

| Parameter | Source | Where used | Effect |
|---|---|---|---|
| `nx`, `ny` | CLI (`--nx`, `--ny`) | all field ops | Domain resolution and discrete dynamics scale. |
| `dx` (`dy=dx`) | CLI (`--dx`) | gradients/laplacians/CFL/integrals/remap kernels | Spatial discretization and effective stiffness. |
| `cfl_safety` | code constant | `estimate_dt` | Global timestep safety factor. |
| `vel_max_cap` | code constant | `compute_flux` | Velocity clamp before `J` construction. |
| `C_min`, `C_max` | code constants | RK2 clamp + projection correction clamp | Coherence bounds. |
| `target_mass0_value` (derived) | derived from init state | `project_to_invariant` in `rk2_step` and `step_domain` | Mass-invariant projection target for `C` throughout run. |
| `metric_blend` | CLI override (`--metric-blend`) + code default | `update_metric_from_K` | Relaxation rate toward updated metric. |
| `detk_min` | CLI (`--detk-min`) | `update_metric_from_K` | Determinant floor for `K` regularization. |
| `detk_reg_mode` | CLI (`--detk-reg-mode`) | `update_metric_from_K` | Regularization mode (`abs_clamp`, `pos_floor`, `spd_shift`). |
| `eig_min` | CLI (`--eig-min`) | `update_metric_from_K` in `spd_shift` | Target minimum eigenvalue for SPD shift. |
| `eig_shift_max` | CLI (`--eig-shift-max`) | `update_metric_from_K` in `spd_shift` | Cap on per-pixel eigen shift. |
| `k_iso_eps` | CLI (`--k-iso-eps`) | `update_metric_from_K` | Isotropic lift on `K` diagonal before reg. |
| `G_ABS_MAX` | code constant | `regularise_metric` | Component-wise metric clamp. |
| `DETG_MIN`, `DETG_MAX` | code constants | `regularise_metric` | Determinant floor/ceiling regularization for `g`. |
| `eps` | code constant | many denominators | Numeric epsilon guard. |

Fixed numerical clamps worth tracking in sweep notes:
- `torch.clamp_(Jx, Jy, min=-10, max=10)` in `compute_flux`.
- `dt_adv` fallback to `1e-3` for near-zero velocity in `estimate_dt`.
- `step_domain` pressure normalization uses fixed divisors `0.25` (structured density) and `1.0` (grad RMS).

### Rank E - Initialization and Randomness (determine basin entry; not dynamic coupling coefficients)

| Parameter | Source | Where used | Effect |
|---|---|---|---|
| `seed` | CLI (`--seed`) | `np.random.seed`, `torch.manual_seed` | Initial noise and stochastic birth choices (`torch.multinomial`, fractional birth rounding). |
| `init_mode` | CLI | initialization branch | Chooses compiled field vs blob initialization path. |
| `init_field`, `init_field_key` | CLI | `load_compiled_init_field` | External initial condition artifact selection. |
| `init_flux_hints` | CLI | init metadata loading | Affects init metadata; currently not core dynamics in v18. |
| `configs/blobs.json` contents | file input | blob initialization path | Initial geometry/mass distribution when not using compiled fields. |

## Immediate Sweep-Relevant Takeaway

For Paper-18 parameter-space exploration, the highest-value sweep entry points are:
1. Rank A direct couplings (`lam_pot`, `kappa_grad`, `mobility`, `xi_grad`, `zeta_flux_eff`, `alpha_id`, `eta_id`, `nonlocal_strength`).
2. Rank B domain/homeostat couplings when adaptive mode is enabled (`domain_adapt_strength`, cadence, `homeostat_gain/cap/target/setpoint` + threshold semantics).
3. Rank C upstream spark/identity closures when diagnosing `I_sum`/spark-driven regime shifts.

Rank D and E are required controls for stability/comparability and should be pinned unless the experiment explicitly targets numerical-discretization sensitivity.

## Mechanistic Lenses for Core Sweeps (Bridge from Map -> Execution)

To make the parameter map operational, re-index knobs by mechanism lens (what they actually perturb), not only by raw parameter family.

### Lens 1 - Operator mismatch and stiffness

Primary knobs:
- `kappa_grad`, `mobility`, `dx`, `vel_max_cap`, `cfl_safety`.

Where:
- `delta_P_over_delta_C`, `compute_flux`, `estimate_dt`.

Expected signature:
- changes the slope of `Delta(div_over_J)` and long-tail drift behavior, with limited direct impact on event-state counters.

### Lens 2 - Flux -> geometry feedback (metric coupling)

Primary knobs:
- `zeta_flux`, `zeta_flux_eff`, `xi_grad`, `eta_id`, `metric_blend`, `detk_min`, `detk_reg_mode`, `eig_min`, `eig_shift_max`, `k_iso_eps`.

Where:
- `update_metric_from_K`, `regularise_metric`.

Expected signature:
- `Delta(J_over_grad)` and `Delta(div_over_J)` move together, and morphology crossover timing shifts.

Hygiene note:
- `RC_READBACK_BETA_RB` is a multiplier inside the flux->metric coupling path (`zeta_flux_eff`), not a pure core-PDE flux coefficient; treat it as geometry-coupling gain in analysis.

### Lens 3 - Potential and mass-shaping drive

Primary knobs:
- `lam_pot` (and related potential scaling), optionally spark/identity potential tilts if explicitly opened in a separate campaign.

Where:
- `Vprime_base`, `Vprime_with_sparks_and_identity`, `rhs_C`, `update_metric_from_K`.

Expected signature:
- large shifts in morphology crossover timing; `Delta(div_over_J)` tracking may be partial rather than one-to-one.

### Lens 4 - Nonlocal transport geometry

Primary knobs:
- `nonlocal_mode`, `nonlocal_strength`, `nonlocal_kernel_passes`.

Where:
- `compute_nonlocal_proxy`, nonlocal contribution in `rhs_C`.

Expected signature:
- if genuinely stabilizing, should reduce late-window `Delta(div_over_J)` slope and delay morphology crossover, not only smooth instantaneously.

### Lens 5 - Identity forcing into coherence RHS

Primary knobs:
- `alpha_id` and upstream identity controls that materially alter `I_sum` trajectories (`identity_cap_fraction`, closure controls).

Where:
- `rhs_C` (`+ alpha_id * I_sum`), identity update path upstream.

Expected signature:
- strong readback sensitivity with possible persistence cost; can keep `Delta(J_over_grad)` negative while morphology degrades.

## Lens-Indexed Minimal Sweep Set

Use one lens at a time (1-2 knobs each) before mixing lenses.

### Sweep A (Lens 2 first): Flux -> geometry feedback

1. `zeta_flux` around default: multiplier `{0.25, 0.5, 1.0, 2.0, 4.0}`.
2. `metric_blend`: `{0.5x, 1.0x, 2.0x}`.

Primary target:
- later morphology crossover and smaller late-tail `Delta(div_over_J)` slope.

### Sweep B (Lens 4): Nonlocal geometry

1. `nonlocal_strength`: `{0, 0.5x, 1.0x, 2.0x, 4.0x}`.
2. `nonlocal_kernel_passes`: `{1, 3, 5}`.

### Sweep C (Lens 1): Variational stiffness balance

1. `mobility`: `{0.25x, 0.5x, 1.0x, 2.0x, 4.0x}`.
2. `kappa_grad`: `{0.5x, 1.0x, 2.0x}`.

### Sweep D (Lens 3): Potential slope

1. `lam_pot`: `{0.25x, 0.5x, 1.0x, 2.0x, 4.0x}`.

Note:
- treat as basin-shifting sweep; require immediate seed replay for any apparent winner.

### Sweep E (Lens 5): Identity injection strength

1. `alpha_id`: `{0.25x, 0.5x, 1.0x, 2.0x, 4.0x}`.

## Ranking Scalars for Equal-Window Reports

Add two promotion scalars to the standardized equal-window output:

Delta convention (pinned):
- `Delta(x) := candidate - baseline`.
- for `p2r`, lower is better; therefore unfavorable means `Delta(p2r) > 0`.
- if a campaign uses a different delta convention, it must declare a distinct `delta_policy_id` and matching inequality rules in manifest/policy JSON.

1. `t_cross_p2r`
- computed from equal10 window means (`rhs_windowing_v1_equal10_over_total_steps`).
- defined as the first step index of window `w` where mean `Delta(p2r) > 0` and this persists for at least one additional full window (`w+1`), i.e., two consecutive unfavorable windows.
- if no persistent crossover exists, emit `null`.

2. `slope_tail_div_over_J`
- use equal10 window means only (not per-step series).
- compute ordinary least squares slope on the last 3 windows of `Delta(div_over_J)` versus window index.
- emit units as `delta_per_window`; if fewer than 3 windows exist, emit `null`.

Primary stage ranking:
- maximize `t_cross_p2r`, tie-break by minimizing `slope_tail_div_over_J`, then apply validity/strict/readback guards from campaign rules.

Optional joined-run scalar (when P13 is computed):
- `t_cross_score_org` on pack-local `Delta(score_org)` can be tracked separately; do not substitute it for `t_cross_p2r` in pure core-mechanism sweeps.

## Orientation Anchors from Paper-17 (Most-Used Params + Observed Outcomes)

These are reference points repeatedly used in 17B/17C, so Paper-18 sweeps can compare against known regimes instead of starting from unconstrained ranges.

### A) Canonical v18 bridge/harness envelope (most reused)

Pinned envelope (cell-4 imploder harness family):
- `nx=512`, `ny=512`, `dx=0.1`, `steps=600` (or `2000` for long-horizon checks), `seed=1` unless seed sweep.
- `init_field=outputs/landscapes/cell-4-nx512/init_field.npz`.
- `closure_mode=soft`.
- `nonlocal_mode=on`, `nonlocal_strength=0.05`, `nonlocal_kernel_passes=3`.
- `domain_mode=adaptive`, `domain_adapt_strength=0.30`, `domain_adapt_interval=50`.
- homeostat validity semantics pinned: saturation gate `0.10`, cap-hit gate `0.10`, saturation eps `1e-12`.

Common sweep axes on this envelope:
- `setpoint_frac` (VALUE anchored to local `A_active_init`): `{0.5, 0.8, 1.0, 1.2, 2.0, 5.0, 20.0, 100.0, 160.0}`
- `gain`: `{0.0005, 0.001, 0.002, 0.01, 0.1, 1.0, 2.0}`
- `cap`: mostly pinned `0.05` for boundary mapping.

### B) Known regime anchors (use as comparison points)

| Anchor case | Key params | Outcome anchor |
|---|---|---|
| `baseline-off` (cell-4 harness) | homeostat off | `R_tail_over_init=0.8240`, `p2r_tail_over_init=5.7015` |
| Saturated exploder boundary | `setpoint_frac=160`, `gain=2.0`, `cap=0.05` | `saturation_fraction=1.0`, `validity=invalid_for_rc_claims`, `R_tail_over_init=1.2141` |
| Non-saturated high-frac candidate (single-seed) | `f160_cap0p05_g0p01` | strict-clean/sat0; single-seed looked strong (`R=0.9467`, `p2r=5.1483`) but not robust across seeds |
| Non-saturated comparison row | `f100_cap0p05_g0p01` | strict-clean/sat0; `R` often improves but `p2r` is seed-sensitive and frequently worse |
| Fast120 joint-positive row | `homeostat-v-g0p0005-cap0p02-i3` | passes Rule-A in representative fast120 pack on both `cell-1` and `cell-4` |
| Long-horizon reality check | same row at `steps=600`, seeds `1..3` | strict-clean and readback-positive, but `Delta(score_org)<0` on all seeds/cells (Rule-A fails `0/6`) |

### C) Empirical boundaries already established

From the frozen bridge pack (`63` rows, cap `0.05`):
- sat-ok rows (`sat<=0.10`): `31/63`.
- `gain>=0.1` is saturation-invalid across all tested setpoint fractions.
- max sat-ok gain by fraction band:
  - `frac=0.5`: up to `0.001`
  - `frac=0.8..1.2`: up to `0.002`
  - `frac=2..160`: up to `0.01`

Interpretation anchor:
- usable middle ground exists but is narrow and gain-sensitive;
- large morphology moves are easy to obtain in saturation-invalid space, but are non-claim-grade under pinned validity semantics.

### D) Cross-paper orientation (P13 vs P14, strict-clean Iter-5 packs)

Observed stable comparison pattern:
- homeostat-heavy rows (`homeostat_only`, `combined`) often improve Paper-14 readback.
- the same rows often reduce Paper-13 persistence (`score_org`) at longer horizon.
- rotation-only rows are typically less persistence-costly, but may not meet positive-readback thresholds in every pack.

Use this as a comparison baseline in Paper-18:
- if a new parameter family improves morphology/readback, verify it does not repeat the same long-horizon persistence drop profile.

## Active Version Delta Map (v13-v18)

This is a concise lineage/difference view for currently active lanes.

| Version | Inherits from | Main additions vs previous active lane | Primary control surface added/changed | Main claim-risk focus introduced |
|---|---|---|---|---|
| `v13` (`simulation-v13-cuda.py`) | v12 line | paper-aligned strict baseline, geometry-consistent identity mass accounting, stabilized identity budget semantics | baseline closure/identity controls; no soft continuation yet | baseline semantic correctness and RC-III-style closure accounting |
| `v14` (`simulation-v14-cuda.py`) | v13 | soft-closure continuation over v13 reflexive core | `--closure-softness`, `--spark-softness`, `--collapse-softness` | hard-vs-soft gate dependence and closure smoothing artifacts |
| `v15` (`simulation-v15-cuda.py`) | v14/v13 core semantics, architecture reset | explicit layer split (L0 core, L1 events, L2 closure), closure-mode routing and ablation-ready structure | `--closure-mode off|soft|full`, intrinsic/ablation harness controls | closure dependence attribution and architecture-level comparability |
| `v16` (`simulation-v16-cuda.py`) | v15 | PDE-boundary upgrades: nonlocal path, operator diagnostics, adaptive-domain proxy, continuous identity substrate in intrinsic path | `--nonlocal-*`, `--operator-diagnostics*`, `--domain-mode`, `--domain-adapt-*` | PDE-limit stability, operator degeneracy, adaptive-domain side effects |
| `v17` (`simulation-v17-cuda.py`, Paper-16 lane) | v16 | divergence-free rotation channel with strict provenance/audit envelope | canonical `--rot-*` family, `rotation_config_hash` sidecars | forcing-like rotation dominance, provenance drift, strict branch identity |
| `v18` (`simulation-v18-cuda.py`, Paper-17 lane) | v16 (no rotation channel) | bounded H1 domain homeostat lane + strict validity semantics/hashes | canonical `--homeostat-*` family, `homeostat_config_hash` sidecars | rescue-vs-mask discipline (saturation/cap-hit/provenance), off-parity vs frozen v16 |

Notes for interpretation:
- `v17` and `v18` are sibling lanes over the v16 substrate, not sequential replacements of each other.
- `v17` v2 combined studies (rotation + homeostasis) occur in the `v17` lane with both `--rot-*` and `--homeostat-*` surfaces active under strict identity checks.
- For Paper-18 sweeps, keep cross-version comparisons envelope-locked; many apparent improvements are version-surface effects unless dt/hash + morphology comparability is explicitly maintained.

## Cross-Paper Orientation Anchors (13-16) for Additional Checkups

Yes, this is valuable. These anchors provide older, independent reference regimes that help detect when a Paper-18 result is only local to one lane/metric.

### Paper-13 (Field Persistence) anchors

| Anchor | Frozen setup | Expected orientation signal | Artifact/source |
|---|---|---|---|
| P13-LH-Cell1 adaptive long horizon | v16, `cell-1`, `steps=2000`, `seed=1`, adaptive+nonlocal-on style envelope | Mode-2 (`internal_implosion`) with persistence stress despite non-contractile domain driver | `experiments/papers/13C-FieldPersistence-ComparisonNote-Iteration1.md` (`4A`) |
| P13-LH-Cell4 adaptive long horizon | v16, `cell-4`, matched to cell-1 envelope | also Mode-2; generally weaker identity axis than cell-1 in matched envelope | `13C` (`4B`) |
| P13-Fixed-vs-Adaptive ablation | v16, `cell-1` and `cell-4`, `steps=2000` | fixed-domain improves persistence metrics but does not remove Mode-2 classification; adaptive amplifies shrink | `13C` (`4C`) |

Operational checkup from these anchors:
- when Paper-18 candidate looks good on readback/morphology, run P13 scorer (`score_organism_persistence.py`) and compare `score_org`, mode classifier, and failure evidence against these long-horizon references.

### Paper-14 (Readback tiers) anchors

| Anchor | Frozen setup | Expected orientation signal | Artifact/source |
|---|---|---|---|
| P14-TierB smoke | canonical Tier-B wrapper | packet integrity, Suite-A fields, baseline/rb/rb2 comparability | `experiments/scripts/run_readback_iteration4_tierB.sh`, `outputs/readback-baseline/tierB-smoke/...` |
| P14-TierC smoke | canonical Tier-C wrapper | Suite-B gain-stability fields present and auditable (`FRG_ratio_B`, regime/decision fields) | `experiments/scripts/run_readback_tierc_smoke.sh`, `outputs/readback-baseline/tierC-ci-smoke/...` |
| P14-cross-version matrix | v12..v16 matrix wrapper | regression detection across lanes with packet verifier pass (`failed=0`) | `experiments/scripts/run_readback_iteration6_matrix.sh`, `outputs/readback-baseline/tier6-matrix/...` |

Operational checkup from these anchors:
- for any Paper-18 sweep finalist, require a TierB/TierC packet check in the same envelope family before promoting claims.

### Paper-15 (Coherence landscape) anchors

| Anchor | Frozen setup | Expected orientation signal | Artifact/source |
|---|---|---|---|
| P15-I5 fixed-profile efficacy pack | v16, conditions `blob + cell-0..4`, fixed profile (`128^2`, `steps=200`, `seed=1`) | baseline-vs-composed comparison with OCR-limited behavior in fixed profile | `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md` (Scope + Metrics Summary), `outputs/p15-iter5-efficacy/...` |
| P15-regime map (`kappa x10`, blend sweep) | same family, blend micro-sweep | known non-degenerate effective window around blend values (not universal across cells) | `15D` Addendum Regime Map, `outputs/p15-iter5-blend-ablation...` |
| P15 seed robustness table | seeds `1,2,3` over selected blends | strict pass rates vary by cell/profile; confirms fragility of single-seed wins | `15D` Seed Robustness section, `outputs/p15-iter5-seed-robustness/...` |

Operational checkup from these anchors:
- when Paper-18 proposes a “new sweet spot,” perform a small seed robustness check (`>=3` seeds) immediately; do not accept single-seed effectiveness.

### Paper-16 (Rotations, v17 lane) anchors

| Anchor | Frozen setup | Expected orientation signal | Artifact/source |
|---|---|---|---|
| P16-I5 claim matrix | v17, `cell-1` + `cell-4`, matrix families baseline/R1a/R1b/R2/R2B (`128^2`, `steps=120`, `seed=1`) | strict-clean rotation comparison table with envelope/hash traceability | `experiments/papers/16C-Rotations-ComparisonNote-Iteration5.md` (Scope + Matrix Coverage) |
| P16 prior-imploder pairs | v17 dedicated prior-imploder envelopes | baseline-fail reproduced; rotation rescue not automatic in those envelopes | `16C` section “Prior-Implosion Evidence Pair (9.5) - Open”, `outputs/v17-priorimploder-pairs-r2/` |
| P16 adaptive envelope split | v17 adaptive-domain cell-1 vs cell-4 packs | cell-dependent rotation response (cell-1 can pass where cell-4 remains Suite-B-failing) | `16C` Addendum “Adaptive-Domain Implosion Envelopes” |

Operational checkup from these anchors:
- for Paper-18 combined or comparative claims, include one v17 rotation reference row from a matched envelope to distinguish homeostat effects from rotation-era envelope behavior.

## Suggested Minimal Cross-Check Set for Paper-18 Finalists

For each promoted Paper-18 candidate, run this compact cross-check bundle:
1. P13 long-horizon persistence check (`score_org` + mode classifier) on `cell-1` and `cell-4`.
2. P14 TierB/TierC packet/verification check (same envelope family).
3. P15-style mini seed robustness (`>=3` seeds, pack-local deltas).
4. P16 reference comparison row (at least one matched-envelope rotation baseline from v17 where applicable).

This keeps Paper-18 promotion decisions anchored to prior evidence contracts instead of only local sweep metrics.

## Paper-18 Gap Definition (Pre-Plan)

Before execution planning, these are the concrete gaps to close for core parameter sweeps, with rationale.

1. Campaign contract gap (no single frozen run contract)
- What is missing:
  - no universal campaign manifest schema tying envelope, fixed knobs, sweep knobs, thresholds, and policy IDs in one object.
- Why it matters:
  - reproducibility and comparability break when scripts/packs encode assumptions differently.

2. Dependency/validity gap (search space not explicitly constrained)
- What is missing:
  - no machine-readable dependency map for knob applicability and incompatibilities.
- Why it matters:
  - sweeps waste compute on invalid rows and can silently mix incomparable settings.

3. Horizon-gating gap (fast-only selection bias)
- What is missing:
  - no enforced fast-to-long promotion workflow.
- Why it matters:
  - short-horizon winners can fail at claim horizon (already observed in Paper-17 phase checks).

4. Robustness gate gap (seed discipline not universally enforced)
- What is missing:
  - no mandatory seed robustness contract with per-seed pack-local baselines and pass-rate rules.
- Why it matters:
  - fragile single-seed effects get over-promoted.

5. Failure semantics gap (negative outcomes are not normalized)
- What is missing:
  - no single failure taxonomy used across all sweep scripts/reports.
- Why it matters:
  - debugging and cross-pack learning are slower; failure causes are hard to aggregate.

6. Diagnostic-window gap (analysis policy can drift by run)
- What is missing:
  - no frozen default windowing policy across mechanism analyses.
- Why it matters:
  - conclusions can depend on analyst-selected windows instead of robust trends.

7. Boundary-width gap (point winners without neighborhood evidence)
- What is missing:
  - no standard local boundary probes around promoted rows.
- Why it matters:
  - winners may be brittle and non-transferable if basin width is unknown.

8. Cross-paper check gap (promotion not automatically tied to Papers 13-16)
- What is missing:
  - no unified post-promotion bundle that re-checks persistence/readback/strictness anchors from prior papers.
- Why it matters:
  - Paper-18 gains may conflict with established quality gates without immediate detection.

9. Regression-automation gap (drift detection not continuous)
- What is missing:
  - no dedicated nightly/CI contract for Paper-18 manifests, winners, and policy-hash integrity.
- Why it matters:
  - semantic or threshold drift can enter silently between campaigns.

10. Baseline drift gap (pack-local baseline without baseline-health guard)
- What is missing:
  - no required baseline-health check that verifies baseline rows reproduce their own anchor metrics within tolerance before interpreting sweep deltas.
- Why it matters:
  - promotions can appear due to baseline drift (code/init/policy changes), not candidate improvement.

11. Campaign-kind separation gap (core vs non-core knob families)
- What is missing:
  - no hard campaign-kind contract (`core_only`, `domain_only`, `homeostat_only`, `mixed`) enforced by validator/runner against allowed knob families.
- Why it matters:
  - readback/domain/homeostat levers can leak into core campaigns and produce misleading attributions.

12. Operator-attribution gap (clamp/fallback effects not mandatory witnesses)
- What is missing:
  - no mandatory operator diagnostics bundle in core sweeps (clamp hit rates, dt fallback rates, eps/floor trigger rates).
- Why it matters:
  - apparent mechanism improvement can come from different clamp/fallback behavior rather than true dynamics change.

13. Scalar-definition pinning gap (`t_cross_p2r`, `slope_tail_div_over_J`)
- What is missing:
  - no requirement that crossover persistence, tail-window selection, and slope method live in pinned policy/threshold JSON.
- Why it matters:
  - analytic drift can silently change ranking outcomes across campaigns.

14. Resolution comparability gap (`dx`/grid changes)
- What is missing:
  - no contract requiring either dimensionless rescaling notes or explicit non-comparable labeling when `dx`/`nx`/`ny` are swept.
- Why it matters:
  - discretization shifts can be misread as core-parameter wins.

15. Identity leakage gap in core campaigns
- What is missing:
  - no invariance check that identity mass/birth/collapse statistics remain within tolerance when sweeping non-identity core knobs.
- Why it matters:
  - `alpha_id`/`eta_id` and upstream identity shifts can masquerade as core-geometry improvements.

These gaps define the scope that the implementation plan below addresses.

## Acceptance Criteria (Pre-Implementation Gate)

These criteria must be satisfied for Paper-18 sweep infrastructure to be considered operational.

AC-01 Manifest contract:
- campaign manifest validates against schema and includes all required fields (envelope, campaign kind, fixed/swept knobs, thresholds/policies, baseline-health tolerances, comparability mode).

AC-02 Baseline health gate:
- baseline row passes manifest-defined `baseline_health_policy_id` before any candidate row is scored/promoted.
- claim mode (`p18_baseline_health_claim_v1`) requires near-unity morphology/operator anchors (`R_tail_over_init`, `p2r_tail_over_init`, `J_clamp_hit_fraction`, `dt_adv_fallback_fraction`) within tolerance.
- valid-runtime mode (`p18_baseline_health_valid_runtime_v1`) requires validity-clean runtime checks (`homeostat_validity=valid`, saturation below policy threshold, `domain_cap_hit_fraction=0`) and preserves strict identity/lineage checks.
- if baseline health fails, campaign exits `failed_baseline_health` and no promotions are emitted.
- if `baseline_health_policy_id != p18_baseline_health_claim_v1`, campaign is non-claim (`claim_eligible=false`) and taxonomy cannot emit `claim_candidate`.

AC-03 Campaign-kind enforcement:
- `core_only|domain_only|homeostat_only|mixed` is enforced by validator + runner.
- enforcement uses pinned knob-family mapping (`knob_family`) plus per-campaign-kind whitelist.
- rows with out-of-family knobs are rejected or labeled `invalid_campaign_kind`.

AC-04 Core-only anti-footgun:
- `RC_READBACK_BETA_RB` is blocked in `core_only` campaigns unless explicit manifest opt-in is present.

AC-05 Scalar definition pinning:
- `t_cross_p2r` and `slope_tail_div_over_J` definitions are loaded from pinned policy/threshold JSON.
- report metadata emits scalar policy id and parameters used.

AC-06 Window-policy consistency:
- equal-window policy (`rhs_windowing_v1_equal10_over_total_steps`) is present on all mechanism rows.
- optional event-window analytics are clearly marked secondary and never replace equal-window ranking.

AC-07 Two-stage horizon gate:
- stage-2 runs only promoted rows from stage-1.
- promotion decisions are deterministic from manifest + seed + policy bundle.

AC-08 Robustness gate:
- promoted rows must satisfy configured seed success fraction using per-seed pack-local baselines.
- missing per-seed baseline is hard failure.

AC-09 Identity invariance gate (non-identity sweeps):
- when sweeping non-identity core knobs, these diagnostics are required:
  - `I_mass_total_mean_tail`,
  - `births_per_window_tail`,
  - `collapses_per_window_tail`,
  - `max_identities_active_tail`.
- pass/fail/warn status is computed from manifest-pinned absolute + relative tolerances.

AC-10 Operator-attribution diagnostics:
- each core row emits (or explicitly marks unavailable): `J_clamp_hit_fraction`, `dt_adv_fallback_fraction`, and operator floor/eps trigger rates.
- finalist reports summarize these diagnostics.

AC-11 Discretization comparability:
- if `dx`/`nx`/`ny` differ from baseline, run is labeled `discretization_sweep_noncomparable` unless rescaling contract is provided in manifest.
- all rows emit `envelope_hash`; aggregation across differing envelope hashes is blocked unless manifest explicitly allows cross-envelope aggregation.

AC-12 Failure taxonomy completeness:
- every row receives exactly one primary taxonomy label.
- campaign summary includes per-label counts and dominant failure causes.

AC-13 Boundary-width evidence:
- each finalist has an automated local boundary probe report with local pass-width summary.
- probe axes are campaign-kind dependent and must match `probe_policy_id` from manifest.
- `core_only` probes swept core knob(s); homeostat template axes are allowed only in `homeostat_only` or `mixed`.

AC-14 Cross-paper check bundle:
- finalists run the 13/14/15/16 check bundle.
- promotion is blocked (or explicitly `provisional`) when configured cross-paper gates fail.

AC-15 Nightly regression integrity:
- nightly smoke on locked baseline campaign passes and emits manifest hash + winner set + taxonomy counts + cross-paper status.
- semantic/policy drift fails the gate explicitly.

AC-16 Campaign completion gate:
- campaign is considered complete only when `campaign_verdict.json` exists with terminal status.
- missing verdict artifact is a hard failure (`failed_campaign_incomplete`).

AC-17 Nondeterminism audit:
- rerunning the same row (same seed, same `envelope_hash`) must produce byte-identical `row_result.json` and scalar input arrays used for ranking.
- mismatch triggers `failed_nondeterminism_detected`.

AC-18 NaN/Inf scalar policy:
- NaN/Inf handling is pinned by `p18_nan_policy_v1` for window means, crossover, OLS slope, and tie-break vectors.
- NaN/Inf must never silently enter ranking decisions.

AC-19 Missing-metric policy:
- required/optional metrics and missing-metric outcomes are pinned by `p18_missing_metric_policy_v1`.
- missing required metrics must resolve to explicit policy outcomes (`skipped|non_claim_invalid|hard_fail`) with evidence.

AC-20 Cross-paper envelope mapping:
- cross-paper checks must report whether each check used the same `envelope_hash` or a paper-local envelope hash.
- campaign reports must include explicit mapping between campaign envelope identity and cross-paper envelope identity.

AC-21 Replay reproducibility:
- each row has a replay command artifact and replay under a fresh output root reproduces identical `row_result.json`.

AC-22 Analysis lineage separation:
- any change to `analysis_bundle` ids constitutes a new lineage (`analysis_bundle_lineage_id`).
- cross-lineage compare/aggregate is blocked by default unless explicitly allowed in manifest.

AC-23 Promotion reproducibility gate:
- rerunning promotion (or full campaign) on the same locked smoke inputs must produce byte-identical `promotion_report.json` and `campaign_verdict.json`.

AC-24 Stage2 launch discipline:
- stage2 execution is valid only when launched via orchestrator flow that consumes `promotion_report.json`.
- direct/manual stage2 invocation is non-compliant and must fail.

## Paper-18 Implementation Plan (v1)

This is the execution plan for core parameter sweeps.

### Phase 1 - Campaign Contract + Manifest Freeze

Goal:
- make every sweep reproducible and comparable before running large grids.

Deliverables:
- `experiments/scripts/manifests/p18_campaign_manifest_v1.example.json`
- `experiments/scripts/manifests/p18_thresholds_v1.json`
- `experiments/scripts/manifests/p18_policy_ids_v1.json`
- `experiments/scripts/validate_p18_campaign_manifest.py`
- `outputs/<campaign_id>/manifest/envelope_hash_inputs.json` (typed canonical payload used to compute `envelope_hash`)

Contract fields (required):
- envelope identity (`sim_script`, `cell`, `init_field`, `seed`, `nx`, `ny`, `dx`, `steps_fast`, `steps_long`),
- canonical `envelope_hash` derived from canonicalized `envelope_hash_inputs.json`,
- campaign kind (`core_only | domain_only | homeostat_only | mixed`),
- fixed knobs,
- sweep knobs,
- acceptance rule id,
- baseline-health tolerances (`R_tail`, `p2r_tail`, selected window means),
- scalar-definition policy ids for ranking metrics,
- policy ids + thresholds (saturation/cap-hit/etc),
- comparability mode for discretization (`comparable | discretization_sweep_noncomparable`) and optional rescaling note,
- output roots and artifact naming policy.

Done criteria:
- validator fails on malformed manifest and passes canonical example.
- all downstream sweep scripts can load the same manifest structure.
- `envelope_hash` reproduces from `envelope_hash_inputs.json` deterministically.

### Phase 2 - Parameter Dependency Map + Search-Space Guardrails

Goal:
- prevent invalid or meaningless runs.

Deliverables:
- `experiments/scripts/manifests/p18_parameter_dependencies_v1.json`
- `experiments/scripts/manifests/p18_knob_families_v1.json`
- dependency gate in runner (`skip_reason` with explicit code).

Required guard examples:
- homeostat knobs require `homeostat_mode != off`,
- adaptive-domain knobs require `domain_mode=adaptive`,
- balanced-only knobs flagged scaffold-only in current v18 runtime,
- `RC_READBACK_BETA_RB` sweep disabled by default in Paper-18 core-only campaigns; requires explicit manifest opt-in,
- campaign-kind family enforcement:
  - `core_only` rejects domain/homeostat/readback-only levers unless explicitly whitelisted in manifest,
  - non-core families must declare campaign kind accordingly,
  - whitelist is computed from `knob_family` map + campaign-kind policy table,
- known unstable regions flagged but still runnable via explicit opt-in.

Done criteria:
- runner emits `skip_reason` consistently.
- no silent dropping of rows.

### Phase 3 - Two-Stage Horizon Runner (Fast -> Long)

Goal:
- keep compute efficient while avoiding fast-horizon false promotions.

Deliverables:
- `experiments/scripts/run_p18_campaign.py` (new orchestrator)
- stage outputs:
  - `stage1_fast/rows.json|csv`
  - `stage2_long/rows.json|csv`
  - per-row `row_spec.lock.json`
  - `promotion_report.json` (with determinism proof bundle)
  - `determinism_audit.json`
  - `campaign_verdict.json`

Required behavior:
- baseline-health gate runs first; stage aborts if baseline anchors drift beyond tolerance,
- stage-1 runs full grid at `steps_fast`,
- promotion applies manifest rule id,
- promotion report includes proof bundle:
  - `inputs_used` (row-result paths + hashes consumed for ranking),
  - `ranking_vector` per row (`t_cross_p2r`, `slope_tail_div_over_J`, `readback_guard_pass`, `operator_shift_flag`),
  - `tie_break_trace` (deterministic tie resolution evidence),
- determinism audit reruns pinned rows and compares byte-level artifacts.
- stage2 launch is orchestrator-only and must consume `promotion_report.json` from the same campaign root.
- only promoted rows run at `steps_long` (+ required seeds).

Done criteria:
- deterministic promotion list from fixed manifest + seed.
- stage-2 never runs non-promoted rows unless `--force`.
- baseline-health status is emitted and required (`pass`) for promotion.
- stage outputs carry `envelope_hash`; mixed-hash aggregation is refused unless explicitly enabled.
- campaign completion is emitted in `campaign_verdict.json`.
- determinism audit report is clean; nondeterministic mismatches fail campaign.
- after Phase 3 completion, run a micro-campaign engineering smoke (baseline + 3-value 1D sweep); mark results non-claim by default.
- rerunning promotion (or full smoke campaign) yields byte-identical `promotion_report.json` and `campaign_verdict.json`.

### Phase 4 - Robustness Contract (Seeds + Pack-Local Baselines)

Goal:
- formalize fragility checks.

Deliverables:
- robustness section in manifest:
  - `seed_list`,
  - `min_success_fraction`,
  - baseline policy (`per_seed_pack_local`),
  - identity-invariance tolerances for non-identity sweeps (absolute + relative).
- runner output fields:
  - per-seed deltas,
  - aggregate pass rate,
  - promotion verdict,
  - identity invariance diagnostics:
    - `I_mass_total_mean_tail`,
    - `births_per_window_tail`,
    - `collapses_per_window_tail`,
    - `max_identities_active_tail`.

Done criteria:
- promoted rows report explicit `k/n` pass.
- any missing per-seed baseline is a hard error.
- non-identity core sweeps report identity invariance status (`pass|warn|fail`).

### Phase 5 - Failure Taxonomy + Row Labeling

Goal:
- make negatives actionable and comparable across campaigns.

Deliverables:
- taxonomy file: `experiments/scripts/manifests/p18_failure_taxonomy_v1.json`
- labeling in summaries:
  - `claim_candidate`,
  - `strict_clean_non_winner`,
  - `non_claim_invalid`,
  - `mechanism_only_typeA`,
  - `mechanism_only_typeB`,
  - `strict_mismatch`.

Done criteria:
- every row receives exactly one primary label.
- summary tables include label counts and top causes.

### Phase 6 - Diagnostic Window Standardization

Goal:
- avoid hand-tuned window bias while preserving transition diagnostics.

Deliverables:
- default policy id: `rhs_windowing_v1_equal10_over_total_steps` (already used),
- pinned scalar-definition bundle in thresholds/policy JSON:
  - crossover persistence rule (consecutive windows),
  - tail-window selection for slope,
  - slope method (`ols_window_means_last3`),
  - float canonicalization policy for telemetry-derived windows and scalar math (`p18_scalar_float_canonicalization_v1`),
  - NaN/Inf handling policy (`p18_nan_policy_v1`),
  - missing metric policy (`p18_missing_metric_policy_v1`),
- optional secondary event windows:
  - derived from crossover step,
  - emitted as separate view (`event_window_report.json`).

Done criteria:
- all mechanism reports include equal-window output by default.
- event-window view is optional and clearly marked non-primary.
- scalar policy id and parameters are emitted in report metadata.
- telemetry-derived window means and OLS inputs are canonicalized per pinned float policy.
- NaN/Inf and missing metrics are resolved only via pinned policies.
- `analysis_bundle_lineage_id` is emitted and cross-lineage aggregation is blocked unless manifest explicitly opts in.

### Phase 6B - Core Operator Diagnostics Contract

Goal:
- make clamp/fallback attribution mandatory in core campaigns.

Deliverables:
- `outputs/<campaign_id>/reports/2D.operator_series.json` (authoritative operator-series payload),
- `outputs/<campaign_id>/reports/operator_metrics.csv` (compact mirror),
- `outputs/<campaign_id>/reports/2D.operator_regime_verdict.json` (authoritative gate verdict),
- propagated row-level operator regime fields in row results and downstream reports:
  - `operator_regime_status`,
  - `operator_regime_shift_flag`,
  - `operator_regime_detail`.

Done criteria:
- every evaluated row is baseline-compared under pack-local `(pack_id, seed, envelope_hash, analysis_bundle_lineage_id)` mapping.
- required metrics from `p18_operator_regime_policy_v1` are emitted and checked against `threshold_bundle.operator_regime_shift_max`.
- operator tolerance comparisons are pinned to explicit statistic id `tail_mean_equal10_window_means_v1` (`metric_statistic_id` in policy + reports).
- sweep-row regime shifts are gated by policy (`require_stability_for_sweep_rows=true` by default).
- downstream artifacts consume the 2D-produced shift flag (no parallel/stub logic).

### Phase 7 - Boundary Probe Automation

Goal:
- quantify basin width around promoted rows.

Deliverables:
- `experiments/scripts/generate_p18_boundary_probes.py`
- probe policy manifest:
  - `experiments/scripts/manifests/p18_probe_v1.json`
- auto-generated local neighborhood per winner with campaign-kind axis policy:
  - `core_only`: perturb swept core knob(s),
  - `homeostat_only|mixed`: optional homeostat template axes.

Done criteria:
- each promoted winner has a boundary probe mini-pack.
- authoritative row payload + summary are emitted:
  - `reports/3A.boundary_probe_rows.json`,
  - `reports/boundary_probe_summary.json`,
  - plus mirror CSV `reports/boundary_probe_rows.csv`.
- report includes local stability width metrics:
  - `pass_width_count`,
  - `pass_width_fraction`,
  - `max_contiguous_pass_radius`.
- pass definition authority is pinned to 2A seed-matrix status (`status_source` + `status_authority_id` in probe policy).

### Phase 8 - Cross-Paper Check Bundle (13/14/15/16)

Goal:
- ensure Paper-18 promotions remain consistent with prior contracts.

Deliverables:
- `experiments/scripts/run_p18_crosspaper_checks.py`
- policy manifest:
  - `experiments/scripts/manifests/p18_crosspaper_policy_v1.json`
- output:
  - `reports/3B.crosspaper_envelope_mapping.json` (authoritative)
  - `reports/3B.crosspaper_verdict.json` (authoritative)
  - `reports/3B.paper_checks/<row_id>/paper_<paper_id>.json` (per-paper evaluator evidence)
  - compatibility mirrors:
    - `reports/crosspaper_envelope_mapping.json`
    - `reports/crosspaper_report.json`

Bundle checks:
- Paper-13 persistence scorer on `cell-1` and `cell-4`,
- Paper-14 TierB/TierC packet verification,
- Paper-15 style mini seed robustness summary,
- Paper-16 matched reference row comparison (when applicable).

Done criteria:
- promotion is blocked (or marked provisional) when cross-paper checks fail configured gates.
- envelope comparability is explicit per required paper (`comparable|non_comparable|unknown`) with rule-id reasons.
- crosspaper runner is identity-gated against lock/root (`manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`, `row_plan_hash`, lock `bundle_hashes`, normalized `promotion_report_hash`).
- verdict rows include explicit per-paper execution status (`paper_run_status=executed|not_run|evaluator_error`) and evidence pointers to per-paper outputs.
- mapping/verdict include evaluator provenance per paper (`evaluator_policy_id`, `evaluator_policy_hash`) so evaluator-version drift is auditable.
- completion marker contract is enforced (`3B.done.json` on success, `3B.failure.json` on failure).

### Phase 9 - CI/Nightly Regression Hooks

Goal:
- catch semantic drift and regression early.

Deliverables:
- `experiments/scripts/run_p18_nightly_smoke.py`
- `experiments/scripts/run_p18_nightly_smoke.sh`
- `experiments/scripts/manifests/p18_nightly_policy_v1.json`
- `experiments/scripts/manifests/p18_golden_nightly_digest_v1.json`
- nightly artifact set:
  - `nightly_digest.json`,
  - `nightly_digest_diff.json`,
  - `reports/3C.done.json` or `reports/3C.failure.json`.

Done criteria:
- nightly is green on locked baseline campaign.
- policy/threshold drift appears as explicit failure, not silent change.

### Phase 9B - Simulator Binding at Execution Seam (`3C-SIM`)

Goal:
- wire real simulator execution without changing orchestration/policy contracts.

Deliverables:
- backend seam in `run_p18_campaign.py`:
  - `execute_row(...)` dispatch with `backend=synthetic|simulator`.
- simulator backend row artifacts:
  - per-row `row_result.json`, `row_spec.lock.json`,
  - replay artifacts (`replay_row.sh`, `replay_row.cmd.json`),
  - telemetry pointers/sidecars required by analysis pipeline.
- runtime provenance echoed in row results and campaign surfaces:
  - simulator script/version/hash,
  - command/env overrides,
  - RNG policy + seed,
  - backend/device metadata.
- nightly runner support for backend selection:
  - simulator-capable comparison strategy remains policy-pinned (`auto` resolves to simulator stage2-set compare when `simulator_executed=true`).

Done criteria:
- stage-run succeeds with `--execution-backend simulator` on a pinned micro campaign root.
- authoritative artifacts remain schema-compatible for downstream phases (`2A/2B/2C/2D/3A/3B/3C`) without contract changes.
- nightly baseline remains green after normalized golden refresh required by adapter/provenance surface updates.
- baseline-envelope stabilization evidence is tracked separately for strict baseline-health closure:
  - latest timeboxed sweep (`mobility_scale x k_iso_eps`, seed `42`) and strict-horizon confirms are logged in `18A`,
  - current status: strict baseline pass not yet achieved under default threshold surface; exploration remains non-claim via `2C1/2D1`.

## Execution Order (Immediate)

1. Phase 1 + 2 (manifest + dependency guardrails).
2. Phase 3 + 4 (two-stage runner + robustness contract).
3. Phase 5 + 6 + 6B (taxonomy + standardized diagnostics + operator diagnostics contract).
4. Phase 7 + 8 (boundary probes + cross-paper bundle).
5. Phase 9 + 9B (nightly/CI hardening + simulator seam binding).

This order keeps early work focused on reproducibility and comparability before scaling search volume.

## Practical Sub-Iteration Map

For execution management, break the 3 major iterations into smaller closable slices:

Iteration 1 slices:
1. `1A` envelope + manifest lock artifacts
2. `1B` dependency/family guardrails
3. `1C` baseline->stage runner spine + stage2 membership/launch gates
4. `1D` engineering smoke + promotion reproducibility + nondeterminism audit

Iteration 2 slices:
1. `2A` seed robustness contract
2. `2B` failure taxonomy contract
3. `2C1` analysis-stage (row-intrinsic scalar/window materialization; no robustness prerequisite)
4. `2C2` analysis-join (candidate-baseline deltas; requires `2A` + `2C1`)
5. `2D` operator attribution guard

Iteration 3 slices:
1. `3A` boundary probe automation
2. `3B` cross-paper bundle + envelope mapping
3. `3C` nightly regression integrity
4. `3C-SIM` simulator backend binding at row execution seam (no orchestrator phase expansion)
5. `3D` delivery/replay packaging

Implementation note (2026-02-25):
- `3D` delivery packaging is implemented under `experiments/p18/{scripts,docs,manifests}` with claim/explore wrappers and packaged goldens/examples.
- AC evidence bundle is published at `experiments/p18/docs/P18_CAMPAIGN_REPORT_AC01_AC24.md`.

Normative detail and per-slice checkboxes live in:
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`

No-skipping-ahead rule:
- each slice emits `outputs/<campaign_id>/reports/<subiter_id>.done.json` containing:
  - `subiter_id`,
  - `manifest_hash`,
  - `analysis_bundle_lineage_id`,
  - `timestamp`.
- downstream slices require prerequisite `.done.json` artifacts with matching hash/lineage.
- missing prerequisites or hash/lineage mismatch must fail slice start.
- `3C-SIM` is a seam-binding slice (implementation/evidence driven) and does not introduce a new orchestrator phase marker.

## Implementation Plan Hardening (v2 Detail)

This section makes each phase operational with explicit inputs/outputs, invariants, failure modes, and CLI entrypoints.

### Phase 1 hardening (contract + lock)

Inputs:
- `campaign_manifest.json` (user-authored).

Outputs:
- `outputs/<campaign_id>/manifest/campaign_manifest.lock.json`
- `outputs/<campaign_id>/manifest/campaign_manifest_hash.txt`
- `outputs/<campaign_id>/manifest/envelope_hash_inputs.json`
- `outputs/<campaign_id>/manifest/envelope_hash.txt`

Required invariants:
- canonical JSON normalization (sorted keys, stable ordering),
- shorthand sweep expansion uses deterministic row ordering,
- derived defaults are materialized into `campaign_manifest.lock.json`,
- `envelope_hash` is computed as hash of canonical `envelope_hash_inputs.json`,
- append safety: if output root exists with different manifest hash, refuse append.

Failure modes / exit codes:
- `failed_manifest_validation`
- `failed_lock_generation`
- `failed_output_root_safety`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/validate_p18_campaign_manifest.py --manifest <path>`

### Phase 2 hardening (dependency + family enforcement)

Inputs:
- `campaign_manifest.lock.json`
- `experiments/scripts/manifests/p18_parameter_dependencies_v1.json`
- `experiments/scripts/manifests/p18_knob_families_v1.json`

Outputs:
- `outputs/<campaign_id>/manifest/expanded_rows.json`
- `outputs/<campaign_id>/reports/skip_reasons.csv`

Required invariants:
- every expanded row gets exactly one status: `runnable` or `skipped`,
- skipped rows include both `skip_reason_code` and `skip_reason_detail`,
- campaign-kind whitelist enforcement is deterministic from family map.

Required `skip_reason_code` enum:
- `requires_homeostat_mode`
- `requires_domain_mode`
- `requires_nonlocal_mode`
- `invalid_campaign_kind`
- `blocked_core_only_readback_lever`
- `known_unstable_region_requires_opt_in`
- `unknown_parameter`
- `unknown_dependency_rule`

Failure modes / exit codes:
- `failed_dependency_validation`
- `failed_campaign_kind_enforcement`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase dependency-check --out-dir <root>`

### Phase 3 hardening (baseline gate + staged execution)

Inputs:
- `campaign_manifest.lock.json`
- runnable rows from Phase 2.

Outputs:
- `outputs/<campaign_id>/baseline/baseline_row.json`
- `outputs/<campaign_id>/baseline/baseline_health.json`
- `outputs/<campaign_id>/baseline/baseline_health_pass.txt`
- `outputs/<campaign_id>/stage1_fast/rows.json`
- `outputs/<campaign_id>/stage1_fast/<row_id>/row_spec.lock.json`
- `outputs/<campaign_id>/reports/promotion_report.json`
- `outputs/<campaign_id>/reports/determinism_audit.json`
- `outputs/<campaign_id>/stage2_long/rows.json`
- `outputs/<campaign_id>/reports/campaign_verdict.json`

Required invariants:
- baseline job runs first and alone,
- if baseline fails, stage1/stage2 are not created,
- baseline health evaluation is policy-switched by locked `baseline_health_policy_id`,
- baseline health always enforces identity anchors (`manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`) against lock context,
- promotion report must include:
  - `rule_id`
  - `scalar_policy_id`
  - `window_policy_id`
  - `threshold_bundle_hash`
  - `inputs_used` (row result path/hash list),
  - deterministic ranked rows + `ranking_vector` + `tie_break_trace`,
- stage2 rows must be subset of promoted stage1 row hashes,
- determinism audit reruns pinned rows and checks byte-identical:
  - `row_result.json`,
  - scalar input arrays used for ranking,
  - promotion vectors when applicable,
- row aggregation across differing `envelope_hash` is blocked unless manifest allows.

Failure modes / exit codes:
- `failed_baseline_health`
- `failed_stage_transition_invariant`
- `failed_envelope_hash_mismatch`
- `failed_stage2_orphan`
- `failed_stage2_manual_launch`
- `failed_nondeterminism_detected`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase stage-run --out-dir <root>`

### Phase 4 hardening (seed robustness + per-seed baselines)

Inputs:
- promoted rows from Phase 3,
- seed list from manifest.

Outputs:
- `outputs/<campaign_id>/reports/seed_matrix.csv`
- `outputs/<campaign_id>/reports/robustness_report.json`

`seed_matrix.csv` required columns:
- `row_id`
- `seed`
- `baseline_row_id`
- `Delta_p2r_tail`
- `t_cross_p2r`
- `slope_tail_div_over_J`
- `status` (`pass|fail|missing_baseline`)

Required invariants:
- per-seed baseline exists for every required seed,
- robustness pass rate uses configured denominator and policy,
- identity invariance (non-identity sweeps) uses same tail windows as ranking.

Failure modes / exit codes:
- `failed_missing_seed_baseline`
- `failed_robustness_threshold`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase robustness --out-dir <root>`

### Phase 5 hardening (taxonomy determinism)

Inputs:
- stage1/stage2 row outputs + verifier/diagnostic outputs.

Outputs:
- `outputs/<campaign_id>/reports/taxonomy_rows.csv`
- `outputs/<campaign_id>/reports/taxonomy_summary.json`

Required invariants:
- exactly one primary label per row,
- deterministic precedence order:
  1. `strict_mismatch`
  2. `non_claim_invalid`
  3. `mechanism_only_typeA` / `mechanism_only_typeB`
  4. `strict_clean_non_winner`
  5. `claim_candidate`,
- every row includes:
  - `primary_evidence_key`
  - `evidence_paths[]`.

Failure modes / exit codes:
- `failed_taxonomy_assignment`
- `failed_taxonomy_precedence_conflict`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase taxonomy --out-dir <root>`

### Phase 6 hardening (window/scalar analysis bundle)

Inputs:
- telemetry + row metrics.

Outputs:
- `outputs/<campaign_id>/reports/analysis_bundle.json`
- `outputs/<campaign_id>/reports/equal10_metrics.csv`
- optional `outputs/<campaign_id>/reports/event_window_report.json`

Required invariants:
- report emits:
  - `window_policy_id`
  - `scalar_policy_id`
  - `slope_method_id`
  - `crossover_persistence_id`,
- `analysis_bundle` ids are written into `campaign_manifest.lock.json` and echoed unchanged in every `row_result.json`,
- `failed_policy_id_mismatch` if any row echoes mismatched policy ids,
- telemetry-derived window means and OLS slope inputs use pinned float canonicalization policy,
- NaN/Inf handling follows `p18_nan_policy_v1`,
- missing metrics handling follows `p18_missing_metric_policy_v1`,
- event-window report must include:
  - `ranking_eligible=false`
  - `derived_from=t_cross_p2r`.

Failure modes / exit codes:
- `failed_window_policy_mismatch`
- `failed_scalar_policy_mismatch`
- `failed_policy_id_mismatch`
- `failed_nan_policy_violation`
- `failed_missing_required_metric`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase analysis --out-dir <root>`

### Phase 6B hardening (operator-attribution guard)

Inputs:
- `stage1_fast/rows.json`,
- `reports/2A.seed_matrix.json`,
- `reports/2A.robustness_verdict.json`,
- `reports/2B.taxonomy.json`,
- `reports/2C.scalar_series.json`,
- `reports/2C.analysis_bundle_resolved.json`,
- `reports/promotion_report.json`,
- `reports/campaign_verdict.json`,
- `reports/campaign_digest.json`.

Outputs:
- `outputs/<campaign_id>/reports/2D.operator_series.json`
- `outputs/<campaign_id>/reports/operator_metrics.csv`
- `outputs/<campaign_id>/reports/2D.operator_regime_verdict.json`
- `outputs/<campaign_id>/reports/2D.evidence.json`
- `outputs/<campaign_id>/reports/2D.done_marker_checks.json`

Required invariants:
- prerequisite done-marker gate enforced (`1B`, `1C`, `1D`, `2A`, `2B`, `2C`) with matching manifest hash and lineage.
- lock bundle integrity re-checked before operator verdict materialization.
- required diagnostics metrics are baseline-compared with deterministic statuses:
  - `stable`,
  - `shifted`,
  - `missing_metrics`,
  - `missing_baseline`.
- operator regime policy declares the compared statistic explicitly (`metric_statistic_id`) and 2D artifacts echo it.
- `operator_shift_flag` in ranking/scalar/taxonomy views is synchronized from the 2D verdict.
- cross-artifact identity checks remain strict (`campaign_id`, `manifest_hash`, `envelope_hash`, lineage, bundle hashes, row-plan hash, promotion hash).
- post-2D reproducibility uses `reports/2B.digest_consistency.json`; `--phase determinism-audit` remains an Iteration-1 (pre-2D) gate.

Failure modes / exit codes:
- `failed_prerequisite_mismatch_2D`
- `failed_missing_operator_metric`
- `failed_operator_regime_shift`
- `failed_missing_seed_baseline`
- `failed_digest_consistency`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase operator-diagnostics --out-dir <root>`

### Phase 7 hardening (boundary probes)

Inputs:
- finalist rows + `probe_policy_id`.

Outputs:
- `outputs/<campaign_id>/reports/3A.boundary_probe_rows.json`
- `outputs/<campaign_id>/reports/boundary_probe_rows.csv`
- `outputs/<campaign_id>/reports/boundary_probe_summary.json`
- `outputs/<campaign_id>/reports/3A.evidence.json`
- `outputs/<campaign_id>/reports/3A.done_marker_checks.json`

Required invariants:
- 3A preflight requires `1A.done.json` + `2A/2B/2C/2D.done.json` hash/lineage consistency.
- finalists from `--rows` must resolve to stage2-selected sweep rows in `promotion_report.json`.
- deterministic neighborhood generation from `probe_policy_id`,
- axis ordering uses pinned numeric-ascending float policy; duplicate axis values use pinned deterministic tie-break (`lowest_row_id`),
- campaign-kind axis policy:
  - `core_only`: core knob neighborhood,
  - `homeostat_only|mixed`: homeostat template allowed,
- probe-row records echo campaign identity/provenance (`manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`, `row_plan_hash`),
- summary fields:
  - `pass_width_count`
  - `pass_width_fraction`
  - `max_contiguous_pass_radius` (for 1D probes).

Failure modes / exit codes:
- `failed_prerequisite_mismatch_3A`
- `failed_lock_bundle_integrity`
- `failed_boundary_probe_generation`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/generate_p18_boundary_probes.py --manifest <lock.json> --rows <finalists.json> --out-dir <root>`

### Phase 8 hardening (cross-paper bundle)

Inputs:
- finalist rows + cross-paper mode from manifest.

Outputs:
- `outputs/<campaign_id>/reports/3B.crosspaper_envelope_mapping.json`
- `outputs/<campaign_id>/reports/3B.crosspaper_verdict.json`
- `outputs/<campaign_id>/reports/3B.paper_checks/<row_id>/paper_<paper_id>.json`
- compatibility mirrors:
  - `outputs/<campaign_id>/reports/crosspaper_envelope_mapping.json`
  - `outputs/<campaign_id>/reports/crosspaper_report.json`
- `outputs/<campaign_id>/reports/3B.evidence.json`
- `outputs/<campaign_id>/reports/3B.done_marker_checks.json`

Required invariants:
- manifest defines:
  - `crosspaper_mode` (`block|provisional|off`)
  - `required_papers` (subset of `13,14,15,16`),
- output contains per-paper verdicts + artifact links + rolled-up `crosspaper_verdict`.
- output includes envelope-hash comparability mapping for each paper check.
- per-paper verdict includes:
  - `paper_run_status` (`executed|not_run|evaluator_error`),
  - `evaluator_policy_id` + `evaluator_policy_hash`,
  - evidence path(s) to evaluator artifacts.
- lock-bundle integrity is enforced (`threshold_bundle.bundle_hash`, `policy_bundle.bundle_hash`).
- cross-artifact identity consistency is enforced for:
  - `manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`,
  - `row_plan_hash`,
  - `bundle_hashes`,
  - normalized `promotion_report_hash`.

Failure modes / exit codes:
- `failed_prerequisite_mismatch_3B`
- `failed_lock_bundle_integrity`
- `failed_crosspaper_blocked`
- `failed_crosspaper_mapping_incomplete`
- `failed_crosspaper_mixed_envelopes`
- `failed_crosspaper_evaluator_failed`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/run_p18_crosspaper_checks.py --manifest <lock.json> --campaign-root <root>`

### Phase 9 hardening (nightly regression integrity)

Inputs:
- locked baseline campaign manifest,
- pinned nightly policy (`p18_nightly_policy_v1.json`),
- pinned golden digest (`p18_golden_nightly_digest_v1.json`).

Outputs:
- `outputs/p18-nightly/<run_id>/nightly_digest.json`
- `outputs/p18-nightly/<run_id>/nightly_digest_diff.json`
- `outputs/p18-nightly/<run_id>/reports/3C.done.json` on success
- `outputs/p18-nightly/<run_id>/reports/3C.failure.json` + `failure_code.txt` on failure
- `outputs/p18-nightly/<run_id>/reports/3C.done_marker_checks.json`

Required invariants:
- nightly always executes into a fresh run root (no append/repair into existing root),
- nightly compares identity anchors:
  - `campaign_id`, `manifest_hash`, `envelope_hash`,
  - `analysis_bundle_lineage_id`, `row_plan_hash`,
  - lock `bundle_hashes`,
- nightly compare mode is policy-pinned:
  - synthetic mode: strict normalized hash compare for promotion/verdict/digest,
  - simulator mode: stage2 selected row-id set stability (plus optional top1 stability),
- crosspaper compare mode is profile-pinned (`core=off`, `full=mapping_only` default),
- emitted nightly digest/diff must echo resolved compare strategy:
  - `comparison_mode_resolved`,
  - `promotion_compare_strategy`,
  - `crosspaper_compare_strategy`,
- golden digest compatibility is schema-gated:
  - `expected.schema_id` and `expected.normalization_policy_id` must match emitted nightly digest,
- drift fails explicitly with category-specific failure code.

Failure modes / exit codes:
- `failed_nightly_schema_mismatch`
- `failed_identity_drift`
- `failed_execution`
- `failed_analysis_inconsistency`
- `failed_promotion_change`
- `failed_crosspaper_change`
- `failed_regression_integrity`
- `failed_nightly_setup`

CLI entrypoint:
- `./venv/bin/python experiments/scripts/run_p18_nightly_smoke.py --manifest-json <manifest.json> --policy-json <nightly_policy.json> --golden-digest-json <golden_digest.json> [--profile core|full]`
- `bash experiments/scripts/run_p18_nightly_smoke.sh`

## Execution Contract (Schema + Identity Hardening)

This section is normative and part of Paper-18 (no separate authority file).

### Normative policy ids

- `p18_row_identity_policy_v1`
- `p18_row_order_policy_v1`
- `p18_float_canonicalization_v1`
- `p18_json_canonicalization_v1`
- `p18_scalar_float_canonicalization_v1`
- `p18_nan_policy_v1`
- `p18_missing_metric_policy_v1`
- `p18_output_authority_policy_v1`
- `p18_stage2_membership_policy_v1`
- `p18_promotion_determinism_policy_v1`
- `p18_determinism_audit_policy_v1`
- `p18_campaign_completion_policy_v1`
- `p18_analysis_lineage_policy_v1`
- `p18_baseline_health_claim_v1`
- `p18_baseline_health_valid_runtime_v1`

Versioning rule:
- any semantic or serialization change to row identity, ordering, float canonicalization, or required schema fields MUST bump the relevant policy id.

### Canonical row identity and ordering

Row identity payload fields (required):
- `row_spec_canonical`
- `envelope_hash`
- `seed`
- `campaign_kind`
- `analysis_bundle.window_policy_id`
- `analysis_bundle.scalar_policy_id`

Canonicalization requirements:
- JSON keys sorted lexicographically at all object levels.
- Arrays preserved in declared order (no sorting).
- Floats encoded per `p18_float_canonicalization_v1`.
- Signed zero normalized (`-0.0 -> 0.0`).
- Non-finite values encoded deterministically (`NaN`, `+Inf`, `-Inf`) and forbidden in `row_spec` unless explicitly allowed by schema.

Hashing:
- `row_id = sha256(canonical_json(identity_payload))`.

Deterministic row ordering:
1. knob order exactly as listed in manifest `sweep.knob_specs`.
2. value order exactly as listed in each `knob_specs[i].values`.
3. seed order exactly as listed in `sweep.seeds`.

No implicit sorting is allowed.

Float canonicalization:
- `p18_float_canonicalization_v1` uses normalized decimal formatting equivalent to `"{:.12g}"` after signed-zero normalization.

Telemetry/scalar float canonicalization:
- `p18_scalar_float_canonicalization_v1` applies to telemetry-derived window means and scalar computations (including OLS inputs for `slope_tail_div_over_J`) before emission/comparison.

### Typed envelope hash contract

Required artifacts:
- `envelope_hash_inputs.json` (canonical, typed payload)
- `envelope_hash.txt`

Rule:
- `envelope_hash = sha256(canonical_json(envelope_hash_inputs.json))`.
- hash input declaration in manifest is informational; canonical input payload is authoritative.

### Pinned schema skeletons

These skeletons pin structure for validator and runner contracts.

#### `p18_campaign_manifest_v1.json` (skeleton)

```json
{
  "schema_id": "p18_campaign_manifest_v1",
  "campaign_id": "string",
  "campaign_kind": "core_only|homeostat_only|domain_only|mixed",
  "delta_policy_id": "delta_policy_v1_candidate_minus_baseline",
  "analysis_bundle": {
    "window_policy_id": "rhs_windowing_v1_equal10_over_total_steps",
    "scalar_policy_id": "p18_scalars_v1",
    "slope_method_id": "p18_slope_v1_ols_on_window_means",
    "crossover_persistence_id": "p18_crossover_v1_2_consecutive_windows"
  },
  "envelope": {
    "envelope_hash": "hexstring",
    "hash_inputs_declared": ["list", "of", "strings"],
    "allow_mixed_envelopes": false
  },
  "baseline": {
    "row_spec": { "knob": "value" },
    "seeds": [42, 1]
  },
  "sweep": {
    "knob_specs": [
      {
        "knob": "string",
        "family": "core|readback|homeostat|domain|closure|identity|discretization|nonlocal",
        "values": [0.5, 1.0, 2.0]
      }
    ],
    "seeds": [42]
  },
  "promotion": {
    "stage1_horizon_steps": 240,
    "stage2_horizon_steps": 600,
    "max_stage2_rows_per_seed": 2,
    "ranking_rule_id": "p18_rank_v1_tcross_then_tail_slope_then_readback_guard",
    "guards": {
      "readback_invariance_band": { "abs": 0.0, "rel": 0.0 },
      "operator_regime_shift_max": { "abs": 0.0, "rel": 0.0 }
    }
  },
  "boundary_probe": {
    "probe_policy_id": "p18_probe_v1",
    "enabled": true
  },
  "tolerances": {
    "baseline_health": {
      "J_clamp_hit_fraction": { "abs": 0.0, "rel": 0.0 },
      "dt_adv_fallback_fraction": { "abs": 0.0, "rel": 0.0 }
    },
    "identity_leakage": {
      "I_mass_total_mean_tail": { "abs": 0.0, "rel": 0.0 },
      "births_per_window_tail": { "abs": 0.0, "rel": 0.0 },
      "collapses_per_window_tail": { "abs": 0.0, "rel": 0.0 },
      "max_identities_active_tail": { "abs": 0.0, "rel": 0.0 }
    }
  }
}
```

#### `p18_knob_families_v1.json` (skeleton)

```json
{
  "schema_id": "p18_knob_families_v1",
  "families": {
    "core": ["mobility", "kappa_grad", "zeta_flux", "xi_grad", "lam_pot"],
    "readback": ["RC_READBACK_BETA_RB"],
    "homeostat": ["homeostat_*", "A_active_*"],
    "domain": ["nx", "ny", "dx", "domain_*"],
    "nonlocal": ["nonlocal_*"],
    "closure": ["k_iso_eps", "detk_*", "reg_*"],
    "identity": ["alpha_id", "eta_id", "identity_*"]
  },
  "campaign_kind_whitelists": {
    "core_only": ["core", "closure", "nonlocal"],
    "homeostat_only": ["homeostat", "closure", "domain"],
    "domain_only": ["domain", "closure"],
    "mixed": ["core", "closure", "nonlocal", "domain", "homeostat", "identity", "readback"]
  },
  "blocked_in_core_only": ["RC_READBACK_BETA_RB"]
}
```

#### `p18_scalar_policies_v1.json` (skeleton)

```json
{
  "schema_id": "p18_scalars_v1",
  "delta_convention": "candidate_minus_baseline",
  "metrics": {
    "t_cross_p2r": {
      "unfavorable_condition": "Delta(p2r) > 0",
      "window_stat": "mean",
      "persistence": { "consecutive_windows": 2 },
      "returns": "first_window_start_step_or_null"
    },
    "slope_tail_div_over_J": {
      "input_series": "Delta(div_over_J)_window_means",
      "tail_windows": 3,
      "method": "ols",
      "returns": "slope_per_window"
    }
  }
}
```

### Output authority

Primary machine-authoritative outputs (required):
- `row_result.json` (per row)
- `row_spec.lock.json` (per row)
- `baseline_health.json`
- `promotion_report.json`
- `determinism_audit.json`
- `campaign_digest.json`
- `campaign_verdict.json`

Policy:
- markdown summaries (`*.md`) are derived views only.
- any discrepancy between markdown and JSON is resolved in favor of JSON artifacts.
- campaign completion requires `campaign_verdict.json`; without it the campaign is incomplete.

### Promotion determinism proof bundle

`promotion_report.json` MUST include:
- `inputs_used`: explicit `row_result.json` paths/hashes consumed by ranking,
- `ranking_vector`: per-row tuple (`t_cross_p2r`, `slope_tail_div_over_J`, `readback_guard_pass`, `operator_shift_flag`),
- `tie_break_trace`: exact deterministic tie-break resolution trace.

Determinism audit contract:
- pinned replay rows are rerun and compared byte-wise for:
  - `row_result.json`,
  - window-mean arrays used for slope/crossover,
  - ranking vectors when row participates in promotion.
- mismatch is `failed_nondeterminism_detected`.

### CLI phase contract and idempotence

Required entrypoints:
- `p18 lock-manifest`
- `p18 validate-manifest`
- `p18 run-baseline`
- `p18 run-stage1`
- `p18 promote`
- `p18 run-stage2`
- `p18 boundary-probe`
- `p18 summarize`

Idempotence requirements:
- each phase writes `<phase>.done` containing `manifest_hash`, `envelope_hash`, and phase input hash(es).
- rerun with matching hashes is no-op success.
- rerun with hash mismatch fails unless writing to a new output root.

Output-root safety:
- incompatible appends are forbidden.
- incompatibility means mismatched `manifest_hash` or `envelope_hash` unless explicit mixed-envelope mode is enabled in manifest.

### Stage membership integrity

Mandatory acceptance rule:
- no orphan stage2 rows.

Definition:
- every stage2 row MUST reference a promoted `row_id` present in `promotion_report.json`.

Failure code:
- `failed_stage2_orphan`.

Blocking behavior:
- any orphan row is a campaign-failing error.

Stage2 launch policy:
- stage2 must be launched only via orchestrator path consuming `promotion_report.json` from the same campaign root.
- direct/manual stage2 invocation is invalid and must fail with `failed_stage2_manual_launch`.

### Acceptance addendum

Paper-18 acceptance additionally requires:
- deterministic row identity reproducibility across repeated lock/expand runs,
- deterministic row ordering reproducibility,
- schema + campaign-kind family validation from pinned files,
- JSON-authoritative decision artifacts,
- idempotent phase behavior via `.done` sentinels,
- hard fail on stage2 orphan rows.
- policy-id consistency between lock manifest and row outputs (`failed_policy_id_mismatch` on mismatch).
- NaN/Inf and missing-metric handling only through pinned policies.
- deterministic replay audit pass for pinned rows.
- analysis lineage separation: `analysis_bundle` changes create new lineage and are non-comparable by default.
- promotion reproducibility gate on locked smoke inputs (byte-identical `promotion_report.json` and `campaign_verdict.json`).
- stage2 launch discipline (orchestrator-only; manual launch fails).
- non-claim guard when runtime baseline policy is used (`claim_eligible=false`; no `claim_candidate` labels).
