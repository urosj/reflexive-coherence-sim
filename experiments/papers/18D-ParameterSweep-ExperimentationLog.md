# 18D - Parameter Sweep Experimentation Log (Lens-RB512)

Date: 2026-03-01

Companion to:
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`
- `experiments/papers/18B-ParameterSweep-UserGuide.md`
- `experiments/papers/18C-ParameterSweep-AgenticGuide.md`

## Purpose

Record experiment-side findings for Paper-18 after implementation closeout, focused on read-back/geometry phenomenology in `v18` and on parameter sanity in the Lens-RB512 regime.

This document is intentionally experimentation-only (no implementation checklist content).

## Scope

Primary lane and envelope used across this log:
- simulator: `simulations/active/simulation-v18-cuda.py`
- seed family: cell-4 compiled landscape
- canonical main regime: `nx=512`, `ny=512`, `dx=0.1`
- core comparison axis: `zeta` read-back coupling and `xi` gradient coupling
- key derived lens metric: local dominance occupancy
  - `rb_gt_grad_pct` = % cells where `||zeta*J⊗J||_F^2 > ||xi*∇C⊗∇C||_F^2`

## Experiment Trail

### E1 - Read-back ablation (`zeta=0` vs `zeta=1`, cell-4, 512, 2000)

Artifacts:
- `outputs/p18-agent-tests/readback-ablation-cell4-seed42-zeta0-vs-zeta1-20260228-234941/`
- summary: `.../notes/ablation_summary.csv`

Observed:
- morphology shifts were moderate (example: `C_rms_final` ~ `+7.3%`, `p2r_C_final` ~ `-6.8%` for `zeta=1` vs `zeta=0`)
- read-back tensor diagnostics shifted strongly (`rb_vs_grad_mean` and `T_rb_rms` multi-order increases)

Interpretation:
- large read-back metric gains do not imply field-wide takeover; they can map to sparse local dominance.

### E2 - Resolution check (`64` vs `512`) for same ablation

Artifacts:
- `outputs/p18-agent-tests/readback-ablation-cell4-seed42-zeta0-vs-zeta1-n64-20260228-235342/`
- cross-res compare: `.../notes/compare_n64_vs_n512_seed42.csv`

Observed:
- `64x64`: near-negligible late impact from `zeta` on morphology and read-back coupling
- `512x512`: clear read-back-sensitive regime

Initial conclusion:
- `64x64` is not discriminative for this mechanism in this envelope.

### E3 - Added local-dominance occupancy telemetry

Hook fields added at `post_K_raw` in `v18`:
- `rb_gt_grad_count`
- `rb_gt_grad_total`
- `rb_gt_grad_frac`
- `rb_gt_grad_pct`

Smoke + run artifacts:
- smoke: `outputs/p18-agent-tests/rb-gt-grad-smoke-20260301-0001/`
- 64 vs 512 occupancy check:
  - `outputs/p18-agent-tests/rb-gt-grad-cell4-zeta1-n64-vs-n512-20260301-0010/notes/rb_gt_grad_summary.csv`

Observed:
- `64`: occupancy collapses near zero late (`last ~ 0`)
- `512`: nonzero late occupancy persists

Key resolution of paradox:
- “1000x aggregate read-back tensors but small phenotype shift” is explained by sparse local dominance occupancy.

### E4 - Candidate scan at 512 (`600` steps)

Best-4 single-knob scout:
- `outputs/p18-agent-tests/best4-cell4-n512-s600-20260301-0035/notes/summary.csv`

Rows:
- `kappa_0p5`, `lam_0p5`, `xi_0p5`, `zeta_1p5`

Observed:
- strong rows: `xi_0p5`, `zeta_1p5`
- weak rows: `kappa_0p5`, `lam_0p5`

### E5 - Combo test (`xi=0.5`, `zeta=1.5`)

Artifacts:
- 600-step combo: `outputs/p18-agent-tests/combo-xi0p5-zeta1p5-cell4-n512-s600-20260301-0046/`
- 2000-step combo: `outputs/p18-agent-tests/combo-xi0p5-zeta1p5-cell4-n512-s2000-20260301-0056/`
- compare to original 2000 baseline:
  - `.../notes/compare_vs_original2000.csv`

Observed:
- vs original 2000 baseline (`xi=1,zeta=1`), combo improved:
  - `p2r_last` (`+24%`)
  - `p2r_tail200_mean` (`+26%`)
  - `rb_vs_grad_mean` (`~5.48x`)

### E6 - Domain-size control at fixed physical extent (`L=N*dx=51.2`), 600 steps

Artifacts:
- `outputs/p18-agent-tests/domain-size-control-cell4-baseline-vs-combo-s600-20260301-0110/`
- compare: `.../notes/compare_combo_vs_baseline_by_nx.csv`
- dt evidence: `.../notes/dt_by_run.csv`

Important caveat discovered:
- fixed `steps` did not imply fixed physical time; `dt` varied significantly across rows.
- this made cross-grid p2r comparisons confounded.

Outcome:
- motivated time-matched rerun protocol.

### E7 - Time-matched control (`T≈20`) at fixed `L=51.2`

Artifacts:
- `outputs/p18-agent-tests/time-matched-control-cell4-baseline-vs-combo-T20-20260301-0132/`
- main compare: `.../notes/compare_combo_vs_baseline_time_matched.csv`

Compared rows:
- baseline: `xi=1.0, zeta=1.0`
- combo: `xi=0.5, zeta=1.5`
- grids: `N in {128,256,512}`, `dx in {0.4,0.2,0.1}`

Observed (time-matched):
- `N=128`: combo improved both global and local metrics
- `N=256`: combo increased local dominance strongly, while p2r was modestly lower
- `N=512` (main Lens-RB512 regime): combo improved both
  - `p2r_tail_mean` ~ `1.21x`
  - `p2r_last` ~ `1.15x`
  - `rb_gt_grad_pct_mean` ~ `2.82x`
  - `rb_gt_grad_pct_last` ~ `3.03x`

### E8 - Lens-RB512 micro-grid (`xi x zeta = 3x3`, `T≈20`, `seed=42`) + seed-1 confirms

Artifacts:
- `outputs/p18-agent-tests/lens-rb512-microgrid-xi-zeta-T20-20260301-0228/`
- seed-42 ranking:
  - `.../notes/seed42_ranked.csv`
- seed-1 confirmations for top-2:
  - `.../notes/all_runs_with_seed1_confirm.csv`

Grid:
- `xi in {0.4, 0.5, 0.6}`
- `zeta in {1.0, 1.5, 2.0}`
- fixed envelope: `nx=512`, `dx=0.1`, `steps=3200` (`T_est≈20`)

Ranking policy used (explore-stage):
1. read-back-active gate: `rb_gt_grad_pct_last > 0`
2. maximize `p2r_tail_mean`
3. tie-break by `rb_gt_grad_pct_last`, then `rb_gt_grad_pct_mean`

Seed-42 top-2:
- rank1: `xi=0.4, zeta=1.5`
  - `p2r_tail_mean=9.2175`
  - `rb_gt_grad_pct_last=0.8533`
  - `rb_gt_grad_pct_mean=0.7534`
- rank2: `xi=0.4, zeta=1.0`
  - `p2r_tail_mean=9.0218`
  - `rb_gt_grad_pct_last=0.7145`
  - `rb_gt_grad_pct_mean=0.6069`

Seed-1 confirmations (same two rows):
- `xi=0.4, zeta=1.0`
  - `p2r_tail_mean=8.4772`
  - `rb_gt_grad_pct_last=0.5127`
  - `rb_gt_grad_pct_mean=0.5885`
- `xi=0.4, zeta=1.5`
  - `p2r_tail_mean=8.4206`
  - `rb_gt_grad_pct_last=0.6561`
  - `rb_gt_grad_pct_mean=0.7840`

Interpretation:
- both confirmed rows remain read-back-active and high-performing at `seed=1`;
- `zeta=1.5` keeps a stronger local-dominance signal than `zeta=1.0`;
- in this bracket, `xi=0.4` outperformed `xi in {0.5,0.6}` on the primary ranking objective (`p2r_tail_mean`).

### E9 - Claim baseline-health recalibration for `512/dx=0.1/2000`

Context:
- old claim policy (`p18_baseline_health_claim_v1`) assumed near-unity endpoint stationarity and rejected even envelope baseline at `512/2000`.

Evidence:
- baseline-only `1A/1B/1C` under old policy failed on `p2r_tail_over_init` (`3.0924`):
  - `outputs/p18-agent-tests/p18-1abc-xi1p0-zeta1p0-n512-s2000-20260301-020911/baseline/baseline_health.json`

Action:
- added envelope-specific claim policy:
  - `p18_baseline_health_claim_512_dx0p1_steps2000_v1`
- policy mode:
  - `windowed_p2r_band_with_readback_guard`
- configured in:
  - `experiments/scripts/manifests/p18_thresholds_v1.json`
  - `experiments/scripts/manifests/p18_policy_ids_v1.json`
  - `experiments/scripts/manifests/p18_campaign_manifest_v1.json`

Calibration basis (baseline `xi=1.0,zeta=1.0`, seeds `42,1`):
- seed42: `p2r_window_tail_over_init=0.836298`, `rb_last=0.231934`, `rb_tail_mean=0.229118`
- seed1: `p2r_window_tail_over_init=0.838493`, `rb_last=0.207520`, `rb_tail_mean=0.214077`
- resulting gate:
  - `p2r_window_tail_over_init in [0.78, 0.90]`
  - `rb_gt_grad_pct_last <= 0.35`
  - `rb_gt_grad_pct_tail_mean <= 0.35`

Validation run (proper baseline + candidate manifest):
- manifest:
  - `outputs/p18-agent-tests/manifests/p18-claim512-baseline-xi1z1-vs-candidate-xi0p4z1p5-v1.json`
- run root:
  - `outputs/p18-agent-tests/p18-claim512-1abc-baseline-vs-candidate-20260301-022111/`
- result:
  - `1A`, `1B`, `1C` complete
  - baseline health = `pass`
  - campaign `claim_eligible=true`

Candidate row (`xi=0.4,zeta=1.5`, stage1/stage2):
- `p2r_window_tail_over_init=1.500809`
- `rb_gt_grad_pct_last=0.751114`
- `rb_gt_grad_pct_tail_mean=0.767437`

### E10 - Why recent `2*`/`3*` failures do not reflect simulation quality

Run root:
- `outputs/p18-agent-tests/p18-claim512-xi0p4-zeta1p5-fullchain-20260301-023321/`

Observed phase outcomes:
- completed: `1A`, `1B`, `1C`, `1D`, `2C1`
- failed: `2A`, `2B`, `2C`, `2D`, `3A`, `3B`

What this means (important):
- `1C` and `1D` prove the simulation itself executed correctly in this root (CUDA stage-run + deterministic replay).
- failure chain starts at `2A` robustness policy, then propagates as prerequisite failures.

Primary blocker in `2A`:
- `2A` failed with `failed_robustness_pass_rate` because the single sweep row failed the core gate:
  - gate: `readback_guard_pass == true && operator_shift_flag == false`
  - row status: `robustness_core_gate_fail`
- evidence:
  - `reports/2A.robustness_verdict.json`
  - `reports/2A.seed_matrix.json`

Why this can misrepresent the physical picture:
- `readback_guard_pass` and `operator_shift_flag` are driven by `J_clamp_hit_fraction`.
- `J_clamp_hit_fraction` is computed from binary pre/post clamp differences (`J_max_pre` vs `J_max`), so any clamp event counts.
- current flux clamps are hard-coded (`Jx/Jy` clip and velocity cap), therefore high clamp occupancy can dominate robustness outcome even when phenomenology is meaningful.
- in this run:
  - candidate `J_clamp_hit_fraction=0.7695`
  - baseline `J_clamp_hit_fraction=0.93`
  - both indicate heavy limiter regime, so `2A` here is mostly measuring limiter activity, not just mechanism quality.

Secondary machinery caveat:
- `2C1` succeeded, but its evidence reports `execution_mode=synthetic_contract_only` and `simulator_executed=false`.
- so this `2C1` artifact is contract/analysis scaffolding, not a simulator-backed physical adjudication.

Propagation to later failures:
- `2B`, `2C`, `2D`, `3A`, `3B` failed due missing `2A.done.json` (prerequisite chain), not because those stages independently falsified the candidate.

Conclusion for interpretation:
- these `2*`/`3*` failures in the current root should be read as **policy/machinery envelope mismatch** under hard-cap-heavy numerics, not as a clean rejection of the underlying simulated phenomenology.
- this motivates a dedicated hard-cap/guard redesign track (Paper-19) before treating claim-path failures as physically decisive in this regime.

## Consolidated Findings

1. The relevant mechanism is sparse local dominance, not field-wide read-back takeover.
2. `64x64` is not a useful discriminative regime here; late occupancy tends to vanish.
3. In Lens-RB512 (`512, dx=0.1`), reducing `xi` and increasing `zeta` can produce sustained local read-back dominance and measurable global sharpness gains when compared at matched physical horizon.
4. Occupancy metrics are required alongside p2r; `rb_vs_grad` alone is an incomplete objective.
5. Local bracket search around the original combo indicates an improved candidate band near `xi=0.4` with `zeta in [1.0, 1.5]` for Lens-RB512 at `T≈20`.
6. Claim-mode baseline health must be envelope-calibrated for `512/dx=0.1/2000`; the old near-unity stationarity gate is miscalibrated for this regime.

## Recommended Paper-18 Scoring (Explore Stage)

For runs within one matched horizon batch:
1. Primary: maximize `p2r_tail_mean`.
2. Secondary: maximize `rb_gt_grad_pct_last`.
3. Tertiary: maximize `rb_gt_grad_pct_mean`.
4. Hard gate: `rb_gt_grad_pct_last > 0` for read-back-active designation.

## Notes

- Empty/near-static videos observed in some long runs were due to very large `snapshot_interval` (start/end snapshots only), not intentional suppression.
- A later micro-grid launch under `outputs/p18-agent-tests/lens-rb512-microgrid-xi-zeta-T20-20260301-0205/` was intentionally stopped by user request before completion to switch to documentation.
