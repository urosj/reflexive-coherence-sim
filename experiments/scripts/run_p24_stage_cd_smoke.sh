#!/usr/bin/env bash
set -euo pipefail

OUT_ROOT="outputs/p24/S009-p24-stage-cd-smoke-2026-03-31-r1"
STARTUP_PACKET_PATH="experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json"

python3 experiments/scripts/p24_startup_replay_helper.py \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --out-report-path "${OUT_ROOT}/reports/p24_startup_parity_report_v1.json"

python3 experiments/scripts/p24_stage_cd_multi_unit_runner.py \
  --campaign-id p24_stage_cd_smoke_multi_s202 \
  --out-root "${OUT_ROOT}" \
  --row-ids "s202_cell1_prepare,s202_cell1_execute_r1,s202_cell4_prepare,s202_cell4_execute_r1,s202_negative_control_execute" \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --activation-evidence-rows-path outputs/p22/S202-e084-i17-appendixje-j7-fielddump-novideo-1000steps-2026-03-30-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json \
  --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json

echo "Smoke run completed: ${OUT_ROOT}"
