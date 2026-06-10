#!/usr/bin/env bash
set -euo pipefail

OUT_ROOT="${1:-outputs/p24/S017-p24-stage-f-hardening-matrix-2026-03-31-r1}"
mkdir -p "${OUT_ROOT}" "${OUT_ROOT}/reports" "${OUT_ROOT}/units"

# Batch 1: adapt3 envelope
python3 experiments/scripts/p24_stage_f_multi_unit_runner.py \
  --campaign-id p24_stage_f_hardening_adapt3 \
  --out-root "${OUT_ROOT}/adapt3_batch" \
  --row-ids s202_cell1_prepare,s202_cell1_execute_r1,s202_cell4_prepare,s202_cell4_execute_r1,s202_negative_control_execute \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json \
  --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json \
  --daughter-localization-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json \
  --stage-e-rows-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt3_{row_id}/p24_stage_rows_v1.jsonl \
  --stage-e-verdict-rows-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt3_{row_id}/p24_verdict_rows_v1.jsonl \
  --stage-e-campaign-summary-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt3_{row_id}/p24_campaign_summary_v1.json \
  --stage-e-candidate-vs-rows-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt3_{row_id}/p24_candidate_vs_nearby_miss_rows_v1.jsonl \
  --redistribution-decision-rows-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt3_{row_id}/p24_redistribution_decision_rows_v1.jsonl

# Batch 2: adapt50 envelope
python3 experiments/scripts/p24_stage_f_multi_unit_runner.py \
  --campaign-id p24_stage_f_hardening_adapt50 \
  --out-root "${OUT_ROOT}/adapt50_batch" \
  --row-ids s213_cell1_prepare,s213_cell1_execute_r1,s213_cell4_prepare,s213_cell4_execute_r1,s213_negative_control_execute \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
  --taxonomy-rows-path outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --persistence-summary-path outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json \
  --daughter-localization-summary-path outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json \
  --stage-e-rows-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt50_{row_id}/p24_stage_rows_v1.jsonl \
  --stage-e-verdict-rows-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt50_{row_id}/p24_verdict_rows_v1.jsonl \
  --stage-e-campaign-summary-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt50_{row_id}/p24_campaign_summary_v1.json \
  --stage-e-candidate-vs-rows-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt50_{row_id}/p24_candidate_vs_nearby_miss_rows_v1.jsonl \
  --redistribution-decision-rows-path-pattern outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt50_{row_id}/p24_redistribution_decision_rows_v1.jsonl

# Merge envelope batches into one parity-ready units tree.
for d in "${OUT_ROOT}"/adapt3_batch/units/*; do
  [ -d "$d" ] || continue
  cp -R "$d" "${OUT_ROOT}/units/adapt3_$(basename "$d")"
done
for d in "${OUT_ROOT}"/adapt50_batch/units/*; do
  [ -d "$d" ] || continue
  cp -R "$d" "${OUT_ROOT}/units/adapt50_$(basename "$d")"
done

python3 experiments/scripts/p24_stage_f_parity_report.py \
  --matrix-root "${OUT_ROOT}"

echo "Stage-F hardening matrix completed: ${OUT_ROOT}"
