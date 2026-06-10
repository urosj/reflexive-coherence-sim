#!/usr/bin/env bash
set -euo pipefail

OUT_ROOT="${1:-outputs/p24/S015-p24-stage-f-smoke-2026-03-31-r1}"
STARTUP_PACKET_PATH="experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json"

python3 experiments/scripts/p24_startup_replay_helper.py \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --out-report-path "${OUT_ROOT}/reports/p24_startup_parity_report_v1.json"

python3 experiments/scripts/p24_stage_f_persistence_autonomy_runner.py \
  --campaign-id p24_stage_f_smoke_daughter_supported \
  --out-root "${OUT_ROOT}" \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --taxonomy-rows-path outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/fixtures/tax_daughter_supported_s213_cell1_execute_r1.jsonl \
  --persistence-summary-path outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json \
  --daughter-localization-summary-path outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json \
  --stage-e-rows-path outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/runs/daughter_supported_redistribution/pass1/p24_stage_rows_v1.jsonl \
  --stage-e-verdict-rows-path outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/runs/daughter_supported_redistribution/pass1/p24_verdict_rows_v1.jsonl \
  --stage-e-campaign-summary-path outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/runs/daughter_supported_redistribution/pass1/p24_campaign_summary_v1.json \
  --stage-e-candidate-vs-rows-path outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/runs/daughter_supported_redistribution/pass1/p24_candidate_vs_nearby_miss_rows_v1.jsonl \
  --redistribution-decision-rows-path outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/runs/daughter_supported_redistribution/pass1/p24_redistribution_decision_rows_v1.jsonl \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite

echo "Stage-F smoke completed: ${OUT_ROOT}"
