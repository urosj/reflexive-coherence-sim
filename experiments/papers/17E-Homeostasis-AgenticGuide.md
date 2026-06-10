# 17H - Homeostasis Agentic Guide

Date: 2026-02-24

Companion to:
- `experiments/papers/17D-Homeostasis-UsersGuide.md`
- `experiments/papers/17F-Homeostasis-AgenticParameterExplorationProtocol.md`
- `experiments/papers/17A-Homeostasis-ImplementationChecklist.md`
- `experiments/papers/17B-Homeostasis-ExperimentationLog.md`
- `experiments/papers/17C-Homeostasis-ComparisonNote.md`

## Purpose

Execution guide for agent requests such as:
- run a Paper-17 matrix pack (`v18` or `v17` v2),
- inspect strict-clean claim evidence from existing artifacts,
- run a compact parameter probe and summarize outcomes.

## Agent input contract

Collect/infer before running:
- `mode`: `matrix`, `summarize`, `inspect`, or `explore`
- `lane`: `v18` or `v17-v2`
- `out_dir`
- `conditions`
- envelope controls (`seed`, `nx`, `ny`, `dx`, `steps`, `snapshot_interval`)
- script choices (`python_bin`, `sim_script`)
- policy intent:
  - strict claim rows only, or
  - diagnostic-only exploration
- exploration budget:
  - targeted compact sweep (default) or explicit expanded sweep

## Agent rules

1. Use canonical scripts and manifests:
- `run_v18_iter2_*`, `run_v18_iteration4_matrix.*`, `run_v18_homeostat_nightly_smoke.*`
- `run_v17_iteration5_matrix.*`, `run_v17_iteration5_p13_p14_compare.py`
- `run_v18_phase_core1_sweep.py` for mechanism diagnostics

2. Keep strict policy by default:
- do not use mismatch-allowed overrides for claim rows.

3. Preserve frozen semantics:
- report key policy IDs and `homeostat_config_hash` for claim candidates.

4. Keep campaigns compact by default:
- prefer 6-10 targeted runs for new probes unless user explicitly asks for larger grids.

5. Keep comparisons pack-local:
- do not compare absolute baselines across different packs/horizons.

6. Keep phase boundary:
- do not start core geometry/coherence tuning in this phase unless user explicitly opens a new experiment track.

7. Documentation requirement:
- update 17B and 17C for each significant run set (commands, artifact paths, findings, scope notes).

## Mode A - Matrix execution

### A1) v18 matrix (homeostasis-only)

```bash
bash experiments/scripts/run_v18_iteration4_matrix.sh
```

### A2) v17 v2 matrix (rotation + homeostasis)

```bash
bash experiments/scripts/run_v17_iteration5_matrix.sh
```

Return:
- command used,
- output root,
- row counts,
- strict-clean/validity summary.

## Mode B - Summarize existing outputs

Inspect existing output roots and return:
1. strict-clean eligible rows,
2. baseline-vs-candidate pairs by `envelope_hash`,
3. claim decision with exact reasons for exclusions.

Minimum fields to report:
- `cell_id`, `case_id`, `envelope_hash`
- `homeostat_mode`, `homeostat_config_hash`
- `frg_envelope_clean`, `homeostat_envelope_clean`
- `homeostat_validity`, `homeostat_invalid_reason`
- `homeostat_saturation_fraction`, `domain_cap_hit_fraction`
- morphology/readback decision fields used for the request

## Mode C - Targeted exploration

Use compact sweeps first. Example:

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_phase_core1_sweep.py \
  --family flux_nonlocal_combo \
  --fluxbeta-values 0.85,1.0,1.15 \
  --nonlocal-values 0.04,0.05,0.06 \
  --window-count 10
```

Interpretation requirements:
- separate claim outcome from mechanism outcome,
- classify Type A / Type B negatives when applicable,
- report crossover timing when requested.

## Mode D - Cross-paper join (P13/P14 on v17 matrix)

```bash
./venv/bin/python experiments/scripts/run_v17_iteration5_p13_p14_compare.py \
  --matrix-root <ITER5_MATRIX_ROOT>
```

Return:
- readback deltas,
- persistence deltas,
- strict-clean status,
- explicit objective pass/fail rule used.

## Interpretation template (agent response)

1. Run identity:
- output root, lane, envelope controls.

2. Completeness:
- artifacts present/missing, row count.

3. Strict/safety:
- envelope cleanliness, validity, saturation/cap-hit.

4. Outcome table:
- compact baseline vs candidate evidence rows.

5. Decision:
- accepted/rejected for the requested objective.

6. Scope caveat:
- claim scope boundary and deferred items.

## Prompt templates

Matrix run:

```text
Use experiments/papers/17E-Homeostasis-AgenticGuide.md.
Mode: matrix.
Run v17-v2 matrix with strict verifier defaults.
Return commands, output root, strict-clean summary, and top evidence rows.
Update 17B and 17C.
```

Inspection-only:

```text
Use experiments/papers/17E-Homeostasis-AgenticGuide.md.
Mode: inspect.
Evaluate <OUTPUT_ROOT> for claim-grade rows under sat<=0.10 and strict-clean rules.
Return exclusions with exact reasons and policy IDs.
```

Compact exploration:

```text
Use experiments/papers/17E-Homeostasis-AgenticGuide.md.
Mode: explore.
Run a compact 9-case fluxbeta x nonlocal probe on v18 with equal10 window diagnostics.
Keep strict-clean defaults, classify Type A/Type B, and update 17B/17C.
```

## Notes

- For heavy jobs, prefer CUDA execution and keep artifact contract unchanged.
- `v18` claim lane has no rotation channel; `v17` v2 does.
- H2 remains out of current claim-grade runtime scope.
