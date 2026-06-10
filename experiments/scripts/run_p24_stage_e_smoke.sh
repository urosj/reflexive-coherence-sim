#!/usr/bin/env bash
set -euo pipefail

OUT_ROOT="${1:-outputs/p24/S013-p24-stage-e-smoke-2026-03-31-r1}"
STARTUP_PACKET_PATH="experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json"

python3 experiments/scripts/p24_startup_replay_helper.py \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --out-report-path "${OUT_ROOT}/reports/p24_startup_parity_report_v1.json"

python3 experiments/scripts/p24_stage_e_multi_unit_runner.py \
  --campaign-id p24_stage_e_smoke_multi_s202 \
  --out-root "${OUT_ROOT}" \
  --row-ids "s202_cell1_prepare,s202_cell1_execute_r1,s202_cell4_prepare,s202_cell4_execute_r1,s202_negative_control_execute" \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl \
  --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json \
  --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json \
  --stage-d-rows-path-pattern "outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/adapt3_{row_id}/p24_stage_rows_v1.jsonl"

echo "Stage-E smoke run completed: ${OUT_ROOT}"
