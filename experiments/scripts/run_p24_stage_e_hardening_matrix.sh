#!/usr/bin/env bash
set -euo pipefail

OUT_ROOT="${1:-outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1}"

python3 experiments/scripts/p24_stage_e_hardening_archetype_matrix.py \
  --out-root "${OUT_ROOT}"

echo "Stage-E hardening matrix completed: ${OUT_ROOT}"
