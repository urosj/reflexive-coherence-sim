# 16G - Rotations User's Guide

Date: 2026-02-23

Companion to:
- `experiments/papers/16-Rotations-GapAndPlan.md`
- `experiments/papers/16A-Rotations-ImplementationChecklist.md`
- `experiments/papers/16B-Rotations-Runbook.md`
- `experiments/papers/16C-Rotations-ComparisonNote-Iteration5.md`
- `experiments/papers/16D-Rotations-ExperimentationLog-Iteration5.md`
- `experiments/papers/16F-Rotations-AgenticParameterExplorationProtocol.md`
- `experiments/papers/16H-Rotations-AgenticGuide.md`

## 1) Purpose and scope

This is the operator guide for Paper-16 rotation experiments in v17.

Use it to:
- run canonical rotation matrix packs,
- interpret strict-clean claim rows,
- distinguish `9.5-A` (single-basin soft acceptance) from strict multi-basin rescue.

Decision scope:
- `9.5-A` accepted for `cell-1` single-basin (`nonlocal=off`) with strict-clean/safe evidence.
- strict multi-basin rescue remains open for v2 geometry-aware rotations.

## 2) Quick map

- Contract and status: `experiments/papers/16A-Rotations-ImplementationChecklist.md`
- Canonical run commands: `experiments/papers/16B-Rotations-Runbook.md`
- Results summary: `experiments/papers/16C-Rotations-ComparisonNote-Iteration5.md`
- Detailed trail: `experiments/papers/16D-Rotations-ExperimentationLog-Iteration5.md`
- Agentic search protocol: `experiments/papers/16F-Rotations-AgenticParameterExplorationProtocol.md`
- Agent execution guide: `experiments/papers/16H-Rotations-AgenticGuide.md`

## 3) Preflight

```bash
pwd
test -x ./venv/bin/python && echo "venv ok" || python -m venv venv
nvidia-smi || true
./venv/bin/python -m pytest -q tests/test_v17_rotation_r1_semantics.py
```

## 4) Canonical commands

Baseline freeze/parity artifact:

```bash
bash experiments/scripts/run_v17_iter1_baselines.sh
```

Canonical Iteration-5 matrix pack:

```bash
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

Rebuild summary from manifest only:

```bash
./venv/bin/python experiments/scripts/summarize_rotation_iteration5.py \
  --manifest-json outputs/v17-iter5-rotation-matrix/matrix_manifest.json \
  --out-dir outputs/v17-iter5-rotation-matrix/summary
```

## 5) Where to read outcomes

Primary table:
- `summary/comparison_metrics.tsv`

Primary narrative:
- `summary/comparison_summary.md`

Primary machine summary:
- `summary/comparison_summary.json`

Claim-check fields to inspect:
- `frg_envelope_clean`
- `forcing_like`
- `rot_cfl_status_rb`
- `non_implosion_pass`
- `decision_strict`
- `rotation_config_hash`

## 6) 9.5-A usage rule (v1)

A row is claim-grade only if:
- `frg_envelope_clean=true`
- `forcing_like=false`
- `rot_cfl_status_rb != fail`
- same-envelope baseline comparison exists

Recommended primary witness:
- `cell-1` `r1a-seed-canonical` vs `baseline-off` from
  - `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_metrics.tsv`

## 7) What not to claim

- Do not claim broad multi-basin rescue from v1 single-seed evidence.
- Do not mix envelope-dirty rows into attributable comparisons.
- Do not treat mismatch-allowed reruns as claim-grade.

## 8) Agent handoff prompt

```text
Use experiments/papers/16H-Rotations-AgenticGuide.md.
Goal: run/interpret a Paper-16 rotation matrix request.
Keep strict envelope policy; no mismatch-allowed claim rows.
Return exact commands, artifact paths, and a strict-clean evidence table.
```
