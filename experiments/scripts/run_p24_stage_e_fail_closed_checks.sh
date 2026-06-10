#!/usr/bin/env bash
set -euo pipefail

OUT_ROOT="${1:-outputs/p24/S014-p24-stage-e-failclosed-checks-2026-03-31-r1}"
FIXTURE_ROOT="${OUT_ROOT}/fixtures-source"
REPORTS_DIR="${OUT_ROOT}/reports"
mkdir -p "${REPORTS_DIR}"

# Ensure synthetic fixtures used by fail-closed cases are reproducibly materialized.
python3 experiments/scripts/p24_stage_e_hardening_archetype_matrix.py \
  --out-root "${FIXTURE_ROOT}"

# Case 1: D pass + E insufficient.
python3 experiments/scripts/p24_stage_e_redistribution_runner.py \
  --campaign-id p24_stage_e_failclosed_d_pass_e_insufficient \
  --out-root "${OUT_ROOT}/case1_d_pass_e_insufficient" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
  --taxonomy-rows-path "${FIXTURE_ROOT}/fixtures/tax_mixed_s213_cell1_execute_r1.jsonl" \
  --primitive-rows-path outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --reinforcement-rows-path "${FIXTURE_ROOT}/fixtures/p1fa_mixed_s213_cell1_execute_r1.jsonl" \
  --reinforcement-regime-summary-path "${FIXTURE_ROOT}/fixtures/p1fb_mixed_s213_cell1_execute_r1.json" \
  --persistence-summary-path "${FIXTURE_ROOT}/fixtures/p4_mixed_s213_cell1_execute_r1.json" \
  --stage-d-rows-path outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/adapt50_s213_cell1_execute_r1/p24_stage_rows_v1.jsonl \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite

# Case 2: D pass + E downgrade.
python3 experiments/scripts/p24_stage_e_redistribution_runner.py \
  --campaign-id p24_stage_e_failclosed_d_pass_e_downgrade \
  --out-root "${OUT_ROOT}/case2_d_pass_e_downgrade" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
  --taxonomy-rows-path "${FIXTURE_ROOT}/fixtures/tax_fragmentation_s213_cell1_execute_r1.jsonl" \
  --primitive-rows-path outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --reinforcement-rows-path "${FIXTURE_ROOT}/fixtures/p1fa_fragmentation_s213_cell1_execute_r1.jsonl" \
  --reinforcement-regime-summary-path "${FIXTURE_ROOT}/fixtures/p1fb_fragmentation_s213_cell1_execute_r1.json" \
  --persistence-summary-path "${FIXTURE_ROOT}/fixtures/p4_fragmentation_s213_cell1_execute_r1.json" \
  --stage-d-rows-path outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/adapt50_s213_cell1_execute_r1/p24_stage_rows_v1.jsonl \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite

# Case 3: D non-pass + E blocked.
python3 experiments/scripts/p24_stage_e_redistribution_runner.py \
  --campaign-id p24_stage_e_failclosed_d_nonpass_e_blocked \
  --out-root "${OUT_ROOT}/case3_d_nonpass_e_blocked" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
  --taxonomy-rows-path outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --primitive-rows-path outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --reinforcement-rows-path outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl \
  --reinforcement-regime-summary-path outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json \
  --persistence-summary-path outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json \
  --stage-d-rows-path outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/adapt50_s213_cell4_execute_r1/p24_stage_rows_v1.jsonl \
  --row-id s213_cell4_execute_r1 \
  --allow-overwrite

OUT_ROOT="${OUT_ROOT}" python3 - <<'PY'
import json
import os
from pathlib import Path

root = Path(os.environ["OUT_ROOT"])
cases = [
    ("case1_d_pass_e_insufficient", "insufficient_evidence"),
    ("case2_d_pass_e_downgrade", "downgrade"),
    ("case3_d_nonpass_e_blocked", "blocked"),
]
rows = []
all_pass = True
for case_id, expected in cases:
    stage_path = root / case_id / "p24_stage_rows_v1.jsonl"
    stage_row = [json.loads(x) for x in stage_path.read_text(encoding="utf-8").splitlines() if x.strip()][0]
    observed = str(stage_row.get("stage_status") or "")
    ok = observed == expected
    if not ok:
        all_pass = False
    rows.append(
        {
            "case_id": case_id,
            "expected_stage_status": expected,
            "observed_stage_status": observed,
            "triggered_reason_codes": stage_row.get("triggered_reason_codes") or [],
            "pass": ok,
        }
    )

report = {
    "schema_id": "p24_stage_e_fail_closed_checks_v1",
    "campaign_id": "p24_stage_e_fail_closed_checks",
    "all_pass": all_pass,
    "rows": rows,
}
report_path = root / "reports" / "p24_stage_e_fail_closed_checks_v1.json"
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
if not all_pass:
    raise SystemExit("Stage-E fail-closed checks failed")
print(report_path)
PY

echo "Stage-E fail-closed checks completed: ${OUT_ROOT}"
