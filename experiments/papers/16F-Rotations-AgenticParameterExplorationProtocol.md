# 16F - Rotations Agentic Parameter Exploration Protocol

Date: 2026-02-23

Companion to:
- `experiments/papers/16-Rotations-GapAndPlan.md`
- `experiments/papers/16A-Rotations-ImplementationChecklist.md`
- `experiments/papers/16B-Rotations-Runbook.md`
- `experiments/papers/16C-Rotations-ComparisonNote-Iteration5.md`
- `experiments/papers/16D-Rotations-ExperimentationLog-Iteration5.md`
- `experiments/papers/16G-Rotations-UsersGuide.md`
- `experiments/papers/16H-Rotations-AgenticGuide.md`

## Purpose

Define a strict, agent-executable search protocol for rotation settings in `simulation-v17-cuda.py` with two lanes:
- claim lane (`9.5-A`): single-basin `cell-1`, strict-clean attributable improvement.
- exploration lane (v2-prep): prior-imploder multi-basin envelopes (`cell-4`) without relaxing provenance/safety.

This protocol defines what to run next, not historical results.

## Locked Contract (Do Not Change Mid-Campaign)

1. Use v17 rotation lane only:
- `simulations/active/simulation-v17-cuda.py`

2. Keep Paper-16 v1 provenance/safety contracts fixed:
- strict branch envelope matching on baseline/rb/rb2 (default strict verifier policy),
- `psi_builder_source=J_RC` for reflexive-J2 family,
- `frg_envelope_clean` required for attributable claims,
- no forcing-like acceptance (`forcing_like=false`),
- no CFL fail acceptance (`rot_cfl_status_rb != fail`).

3. Do not change scoring/threshold definitions during one campaign:
- keep `experiments/scripts/landscape_readback_thresholds.json` fixed,
- keep morphology gates and validity precedence fixed.

4. Do not use mismatch-allowed overrides in claim lane:
- `--rotation-mode-mismatch-allowed` is diagnostic-only and non-claim.

## Search Scope

Primary families:
- `seed_only` (R1a),
- `warmup_vortex` (R1b),
- `reflexive_gradC` (R2),
- `reflexive_J2` / `reflexive_J2_memory` (R2/R2B).

Primary knobs:
- `rot_seed_kind`, `rot_seed_radius`, `rot_seed_width`, `rot_seed_strength`,
- `rot_warmup_steps`, `rot_omega`, `rot_sigma`, `rot_cap_speed`,
- `rot_memory_gamma` (memory mode only).

Secondary knobs (after primary converges):
- step horizon, seed robustness (`seed=1,2,3`), resolution stress.

## Objective Function (Priority Order)

1. Pass claim-grade validity:
- `frg_envelope_clean=true`,
- `forcing_like=false`,
- `rot_cfl_status_rb in {ok,warn}` (prefer `ok`),
- `non_implosion_pass=true`.

2. Improve strict effectiveness vs baseline in same envelope:
- `decision_strict` baseline `Not-effective` to rotation `Effective`, or
- explicit strict-margin improvement if both are `Effective`.

3. Improve readback gain stability where targeted:
- higher `FRG_ratio_B` toward Suite-B band, without violating #1.

4. Preserve morphology consistency:
- avoid adverse tail-ratio/peakiness collapse.

5. For prior-imploder lane:
- seek `baseline non_implosion_pass=false` to rotation `non_implosion_pass=true` without forcing/CFL fail.

## Phase Plan

### Phase 0 - Freeze Envelope and Artifacts

Run canonical pack once and lock manifest:

```bash
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

Archive:
- `matrix_manifest.json`
- `iteration5_run_ledger.json`
- `summary/comparison_metrics.tsv`
- `summary/threshold_default_manifest.json`

### Phase 1 - Claim-Lane Search (`cell-1`, single-basin)

Use:
- `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/`

Required candidate evidence:
- baseline row and rotation row from same envelope hash,
- strict-clean attribution and safety fields present.

### Phase 2 - Local Refinement Around Winners

Refine around winning modes:
- seed-only: radius/strength/kind,
- reflexive: `omega x sigma`,
- warmup: `warmup_steps x omega x cap`.

Stop refinement when:
- no strict-label improvement for two rounds, and
- readback ratio gain is marginal (<0.02) in two rounds.

### Phase 3 - Seed Robustness

Run finalists at `seed=1,2,3` with unchanged envelope and thresholds.

Accept finalist if:
- >= 2/3 seeds preserve claim-grade validity and strict label.

### Phase 4 - Prior-Imploder Exploration (`cell-4`, multi-basin)

Keep strict-clean policy; run conservative sweeps aimed at:
- `non_implosion_pass=true`,
- `forcing_like=false`,
- `rot_cfl_status_rb != fail`.

If no rescue appears, record as v2 requirement (not v1 failure).

### Phase 5 - Stress Confirmation

Run finalists with one harder condition:
- longer horizon and/or higher resolution.

## Output Contract (Per Campaign)

Use one output root, for example:
- `outputs/v17-iter6-rotation-agentic-search/`

Required files:
- `manifest.json` (fixed contract + search space),
- `rows.tsv` (all executed rows),
- `summary.md` (claim lane and exploration lane separated),
- `recommendation.md` (primary + fallback profiles),
- sidecar/hash references for every claim row.

Required row fields:
- `cell_id`, `envelope_hash`, `rotation_mode`, `rotation_config_hash`,
- `frg_envelope_clean`, `forcing_like`, `rot_cfl_status_rb`,
- `decision_strict`, `FRG_ratio_B`,
- morphology gate fields (`non_implosion_pass`, tail ratios).

## Decision Policy

Use explicit labels:
- claim lane: `decision_strict` + validity/safety gates.
- diagnostic lane: Suite-B `decision_gain_stability` and margins.

Do not claim:
- broad multi-basin rescue unless prior-imploder baseline-fail to rotation-pass is demonstrated in strict-clean lane.

## Agent Checklist

1. Confirm locked contract and thresholds provenance.
2. Run/refresh matrix pack.
3. Produce strict-clean comparison rows (baseline vs rotation) per target cell.
4. Run robustness seeds on finalists.
5. Run prior-imploder exploration lane.
6. Publish recommendation with explicit claim scope and open items.
