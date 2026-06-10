# 17G - Homeostasis User's Guide

Date: 2026-02-24

Companion to:
- `experiments/papers/17-Homeostasis-GapAndPlan.md`
- `experiments/papers/17A-Homeostasis-ImplementationChecklist.md`
- `experiments/papers/17B-Homeostasis-ExperimentationLog.md`
- `experiments/papers/17C-Homeostasis-ComparisonNote.md`
- `experiments/papers/17F-Homeostasis-AgenticParameterExplorationProtocol.md`
- `experiments/papers/17E-Homeostasis-AgenticGuide.md`

## 1) Purpose and scope

Operator guide for Paper-17 homeostasis experiments.

Use it to:
- run canonical `v18` homeostasis experiments and strict checks,
- run `v17` v2 rotation+homeostasis matrix packs,
- interpret claim-grade rows under strict-clean discipline,
- navigate diagnostic exploration without overclaiming.

Current scope:
- H1 domain homeostat is active.
- H2 is not yet part of claim-grade runtime.
- core geometry/coherence tuning is out of this phase scope.

## 2) Quick map

- Contract/status: `experiments/papers/17A-Homeostasis-ImplementationChecklist.md`
- Experiment trail: `experiments/papers/17B-Homeostasis-ExperimentationLog.md`
- Comparison interpretation: `experiments/papers/17C-Homeostasis-ComparisonNote.md`
- Agentic exploration protocol: `experiments/papers/17F-Homeostasis-AgenticParameterExplorationProtocol.md`
- Agent execution guide: `experiments/papers/17E-Homeostasis-AgenticGuide.md`

## 3) Preflight

```bash
pwd
test -x ./venv/bin/python && echo "venv ok" || python -m venv venv
nvidia-smi || true
./venv/bin/python -m pytest -q tests/test_v18_homeostat_iter1_scaffold_contract.py
```

## 4) Canonical commands

### 4.1 v18 imploder harness (baseline-off vs H1)

```bash
bash experiments/scripts/run_v18_iter2_imploder_harness.sh
```

Primary artifact:
- `outputs/v18-iter2-imploder-harness/imploder_harness_report.json`

### 4.2 v18 VALUE sweep (cell-4 envelope)

```bash
./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4
```

### 4.3 v18 transfer/harm-check replay

```bash
./venv/bin/python experiments/scripts/run_v18_iter2_candidate_generalization.py \
  --conditions cell-0,cell-1 \
  --setpoint-anchor source_init \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4
```

### 4.4 v18 Iteration-4 matrix (strict TierC path)

```bash
bash experiments/scripts/run_v18_iteration4_matrix.sh
```

### 4.5 v18 nightly semantic/hash smoke

```bash
bash experiments/scripts/run_v18_homeostat_nightly_smoke.sh
```

### 4.6 v17 v2 matrix (rotation-only / homeostat-only / combined)

```bash
bash experiments/scripts/run_v17_iteration5_matrix.sh
```

### 4.7 Paper-13/14 comparison join for v17 Iteration-5 matrix

```bash
./venv/bin/python experiments/scripts/run_v17_iteration5_p13_p14_compare.py \
  --matrix-root <ITER5_MATRIX_ROOT>
```

### 4.8 Mechanism diagnostics (equal10 windows, optional)

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_phase_core1_sweep.py \
  --family kiso \
  --kiso-scales 1.0,1.1,1.2,1.3 \
  --window-count 10
```

## 5) Where to read outcomes

For each run root, read in this order:

1. machine summary:
- `*matrix_rows.json`, `*report.json`, `scores.json`, `verification.json`

2. comparison table:
- `comparison_metrics.tsv`, `comparison_note.md`, `comparison_summary.json`

3. strict identity/safety:
- `frg_envelope_clean`
- `homeostat_envelope_clean`
- `homeostat_validity`
- `homeostat_invalid_reason`
- `homeostat_saturation_fraction`
- `domain_cap_hit_fraction`
- `homeostat_config_hash`

4. policy identity:
- `homeostat_semantics_manifest`
- policy IDs and threshold manifest values

## 6) Claim-grade discipline (must hold)

A row is claim-grade only if all are true:
- strict-clean envelopes (`frg_envelope_clean=true`, `homeostat_envelope_clean=true`)
- `homeostat_validity=valid`
- saturation/cap-hit policy gates pass (`sat<=0.10`, `domain_cap_hit_fraction==0` unless stricter campaign threshold is declared)
- same-envelope baseline comparison exists in the same pack

Do not mix:
- claim rows and mismatch-allowed diagnostics,
- cross-pack absolute baseline comparisons.

## 7) Frozen policy/semantics IDs (current baseline)

- `A_active_policy_id=A0_postRK2_preRemap_thr0p5_nomorph`
- `homeostat_saturation_step_policy_id=clamp_delta_action_eps1e-12_v1`
- `homeostat_validity_precedence_policy_id=homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10`
- `low_bandwidth_policy_id=domain_remap_interval_gate_v1`
- `candidate_set_policy_id=iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1`
- `setpoint_anchor_policy_id=value_anchor_source_init_v1` (where applicable)
- `morph_proxy_policy_id=morph_proxy_v1_p2r_down_and_r_toward_1`
- init-probe degeneracy:
  - `init_probe_degeneracy_policy_id=init_probe_degeneracy_v1_a_active_init_empty_mask`
  - `init_probe_precedence_policy_id=init_probe_precedence_v1_degenerate_then_anchor`
  - `init_probe_action_policy_id=init_probe_action_v1_fail_fast`
- mechanism diagnostics:
  - `windowing_policy_id=rhs_windowing_v1_equal10_over_total_steps`

## 8) Common mistakes

- Treating visually stable videos as persistence success without metric evidence.
- Promoting saturation-invalid runs as rescue evidence.
- Mixing rows from different horizons/packs in one delta claim.
- Running broad sweeps when a compact targeted sweep is enough.
- Continuing into core geometry/coherence tuning in this phase.

## 9) Agent handoff prompt

```text
Use experiments/papers/17E-Homeostasis-AgenticGuide.md.
Goal: run or inspect a Paper-17 homeostasis request with strict-clean policy.
Keep claim rows strict (no mismatch-allowed overrides).
Return exact commands, artifact paths, key policy IDs, and a compact evidence table.
Update 17B and 17C for significant new results.
```
