# 17F - Homeostasis Agentic Parameter Exploration Protocol

Date: 2026-02-24

Companion to:
- `experiments/papers/17-Homeostasis-GapAndPlan.md`
- `experiments/papers/17A-Homeostasis-ImplementationChecklist.md`
- `experiments/papers/17B-Homeostasis-ExperimentationLog.md`
- `experiments/papers/17C-Homeostasis-ComparisonNote.md`
- `experiments/papers/17D-Homeostasis-UsersGuide.md`
- `experiments/papers/17E-Homeostasis-AgenticGuide.md`

## Purpose

Define a strict, agent-executable exploration protocol for Paper-17 homeostasis in:
- `v18` homeostasis-only lane (`simulation-v18-cuda.py`), and
- `v17` v2 rotation+homeostasis lane (`simulation-v17-cuda.py`).

This protocol defines what to run next and how to decide, not a historical log.

## Locked Contract (Do Not Change Mid-Campaign)

1. Lane identity:
- `v18` is derived from `v16` and has no rotation channel.
- `v17` v2 keeps Paper-16 rotation semantics and adds H1 homeostasis.

2. Runtime scope:
- CLI/runtime only; no DSL/compiler changes.

3. Mechanism scope:
- H1 domain homeostat only for claim-grade campaigns.
- H2 remains disabled (`no H2 insertion`) unless a new campaign explicitly enables and versions it.

4. Strict identity/provenance is mandatory for claim rows:
- `frg_envelope_clean=true`
- `homeostat_envelope_clean=true`
- branch-equal `homeostat_mode`, `homeostat_params_resolved`, `homeostat_config_hash`, `dt_policy`, `dt_hash`.

5. Validity semantics are pinned:
- `homeostat_saturation_step_policy_id=clamp_delta_action_eps1e-12_v1`
- `homeostat_validity_precedence_policy_id=homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10`
- `homeostat_threshold_manifest.saturation_invalid_threshold=0.10`
- `low_bandwidth_policy_id=domain_remap_interval_gate_v1`

6. Target/anchor semantics are pinned:
- `A_active_policy_id=A0_postRK2_preRemap_thr0p5_nomorph`
- degeneracy handling IDs:
  - `init_probe_degeneracy_policy_id=init_probe_degeneracy_v1_a_active_init_empty_mask`
  - `init_probe_precedence_policy_id=init_probe_precedence_v1_degenerate_then_anchor`
  - `init_probe_action_policy_id=init_probe_action_v1_fail_fast`

7. Comparability rule:
- use pack-local deltas only; do not compare absolute baselines across different packs/horizons.

8. Current phase boundary:
- stop before core geometry/coherence parameter changes.
- geometry/coherence tuning starts a new experiment track.

## Search Scope

Claim lane (default):
- H1 knobs: `homeostat_setpoint`, `setpoint_frac` (VALUE mode), `homeostat_gain`, `homeostat_cap`, optional `homeostat_ema_gamma`.
- primary envelope: cell-4 imploder family.
- transfer/harm-check envelope: cell-1 (and optional cell-0 where needed).

Mechanism lane (diagnostic, non-claim by itself):
- `run_v18_phase_core1_sweep.py` with fixed-window diagnostics (`windowing_policy_id=rhs_windowing_v1_equal10_over_total_steps`).
- knob families:
  - `kiso` proxy (`--kiso-scales`, `--kiso-base`)
  - readback coupling (`RC_READBACK_BETA_RB` via `--fluxbeta-values`)
  - nonlocal strength (`--nonlocal-values`)
  - compact joint probe (`--family flux_nonlocal_combo`)

## Objective Function (Priority Order)

1. Claim validity gates:
- strict-clean envelopes and verifier pass,
- `homeostat_validity=valid`,
- `homeostat_saturation_fraction<=0.10`,
- `domain_cap_hit_fraction==0`.

2. Anti-mask discipline:
- no cap-hit-driven rescue,
- domain-scale drift stays within declared anti-mask sentinels for the campaign.

3. Efficacy objective (declare before run):
- readback-first objective, or
- joint P13/P14 objective:
  - Rule A: `delta_score_org>=0` and `delta_readback_score>0.05`
  - optional Rule B (diagnostic): `delta_score_org>=-0.05` and `delta_readback_score>0.05`

4. Morphology proxy objective:
- prefer `delta_p2r_tail<=0` with stable/improved `R_tail` behavior relative to baseline.

5. Mechanism objective (secondary):
- reduce late-window `delta(div/J)` drift without degrading phenotype.

## Phase Plan

### Phase 0 - Freeze Envelope and Manifest

Pin manifests and presets:
- `experiments/scripts/manifests/homeostat_cli_presets_v1_v2.json`
- `experiments/scripts/manifests/homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json`

Baseline/harness sanity:

```bash
bash experiments/scripts/run_v18_iter2_imploder_harness.sh
```

### Phase 1 - Coarse H1 Claim-Lane Sweep (v18)

Run VALUE-setpoint sweep on frozen cell-4 envelope:

```bash
./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4
```

### Phase 2 - Representative Transfer/Harm Check

Run compact candidate transfer:

```bash
./venv/bin/python experiments/scripts/run_v18_iter2_candidate_generalization.py \
  --conditions cell-0,cell-1 \
  --setpoint-anchor source_init \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4
```

### Phase 3 - Horizon and Seed Robustness

Use small pinned manifests for robustness:
- `experiments/scripts/manifests/phase2_manifest_v1.json`
- `experiments/scripts/manifests/phase2_neighborhood_manifest_v1.json`

```bash
./venv/bin/python experiments/scripts/run_v17_iteration5_phase2_step1.py \
  --manifest experiments/scripts/manifests/phase2_manifest_v1.json \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4
```

### Phase 4 - v17 v2 Matrix + P13/P14 Join

```bash
bash experiments/scripts/run_v17_iteration5_matrix.sh

./venv/bin/python experiments/scripts/run_v17_iteration5_p13_p14_compare.py \
  --matrix-root <ITER5_MATRIX_ROOT>
```

### Phase 5 - Mechanism Deep-Dive (Equal10 Windows)

Only after claim-lane behavior is characterized:

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_phase_core1_sweep.py \
  --family flux_nonlocal_combo \
  --fluxbeta-values 0.85,1.0,1.15 \
  --nonlocal-values 0.04,0.05,0.06 \
  --window-count 10
```

Classify rows:
- Type A: mechanism moved (`div/J` reduced materially), phenotype worse.
- Type B: mechanism did not move materially, phenotype worse.

### Phase 6 - Phase Closeout Gate

If no strict-clean phenotype winners are found in allowed knobs:
- close phase with explicit endpoint marker in 17B/17C,
- defer core geometry/coherence tuning to next experiment.

## Output Contract (Per Campaign)

Required artifacts:
- `manifest.json` (locked contract + policy IDs + thresholds + manifests),
- row table (`*.json` and `*.tsv` or `*.csv`) with one row per run,
- summary note with claim scope and non-claim diagnostics,
- explicit policy IDs and hashes for claim rows.

Required row fields:
- run identity: `run_id`, `case_id`, `cell_id`, `envelope_hash`
- homeostasis identity: `homeostat_mode`, `homeostat_config_hash`, `homeostat_params_resolved`
- strictness/safety: `frg_envelope_clean`, `homeostat_envelope_clean`, `homeostat_validity`, `homeostat_invalid_reason`, `homeostat_saturation_fraction`, `domain_cap_hit_fraction`
- morphology/readback: `R_tail_over_init`, `p2r_tail_over_init`, readback decision fields
- diagnostics (if Phase 5): fixed-window `delta(div/J)` and `delta(J/grad)` series with window policy ID

## Decision Policy

Use explicit labels:
- `claim_candidate`: strict-clean + valid + objective pass.
- `strict_clean_non_winner`: strict-clean and valid, but objective fails.
- `non_claim_invalid`: fails validity or strict-clean gates.
- `mechanism_only`: diagnostic signal without phenotype success.

Do not claim:
- rescue from saturation-invalid or envelope-dirty rows,
- cross-pack absolute-baseline conclusions,
- geometry/coherence improvements in this phase (out of scope).

## Failure-to-Action Map

- Saturation-invalid:
  - reduce `gain` and/or `cap`, adjust setpoint fraction closer to achievable range.
- Degenerate init probe (`A_active_init=0`):
  - respect fail-fast policy IDs; do not silently change threshold semantics.
- Strict hash/dt mismatch:
  - exclude from claim set; treat as comparability failure.
- Type A negatives (mechanism moved, phenotype worse):
  - keep as mechanism evidence; do not promote as claim candidates.
- Persistent late drift with equal10 windows:
  - close phase if allowed knobs exhausted; defer core tuning.

## Agent Checklist

1. Confirm locked contract and policy IDs before running.
2. Use pinned scripts/manifests only; keep strict verifier default.
3. Keep campaigns compact (targeted sweeps) unless user explicitly expands.
4. Separate claim-lane and mechanism-lane outputs.
5. Update 17B and 17C after each significant campaign segment.
6. Add phase endpoint marker when stop gate is reached.
