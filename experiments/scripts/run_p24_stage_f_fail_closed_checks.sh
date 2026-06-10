#!/usr/bin/env bash
set -euo pipefail

OUT_ROOT="${1:-outputs/p24/S016-p24-stage-f-failclosed-checks-2026-03-31-r1}"
FIXTURE_ROOT="${OUT_ROOT}/fixtures"
REPORTS_DIR="${OUT_ROOT}/reports"
mkdir -p "${FIXTURE_ROOT}" "${REPORTS_DIR}"

BASE_TAX_DAUGHTER="outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/fixtures/tax_daughter_supported_s213_cell1_execute_r1.jsonl"
BASE_TAX_COLLAPSE="outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/fixtures/tax_collapse_s213_cell1_execute_r1.jsonl"
PERSIST_SUM="outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json"
DAUGHTER_SUM="outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json"
SE_PASS_ROOT="outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/runs/daughter_supported_redistribution/pass1"
SE_BLOCK_ROOT="outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/adapt50_s213_cell4_execute_r1"

FIXTURE_ROOT="${FIXTURE_ROOT}" BASE_TAX_DAUGHTER="${BASE_TAX_DAUGHTER}" PERSIST_SUM="${PERSIST_SUM}" python3 - <<'PY'
import json
import os
from pathlib import Path
out = Path(os.environ["FIXTURE_ROOT"])
out.mkdir(parents=True, exist_ok=True)

src = Path(os.environ["BASE_TAX_DAUGHTER"])
rows = [json.loads(x) for x in src.read_text(encoding="utf-8").splitlines() if x.strip()]
trunc = [r for r in rows if str(r.get("row_id") or "") != "s213_cell1_execute_r1" or int(r.get("step") or 0) <= 180]
(out / "tax_daughter_shorttail_s213_cell1_execute_r1.jsonl").write_text(
    "\n".join(json.dumps(r, sort_keys=True) for r in trunc) + "\n",
    encoding="utf-8",
)

# Daughter-localization ambiguous fixture: keep non-empty list but omit target row.
amb = {
    "schema_id": "p23_daughter_localization_summary_schema_v1",
    "policy_id": "p23_p3_daughter_localization_v1",
    "case_summaries": [
        {
            "row_id": "adapt50_not_target",
            "localization_error_norm_mean_mean": 0.4,
            "soft_axis_alignment_cosine_abs_mean": 0.5
        }
    ]
}
(out / "p3_daughter_localization_ambiguous_s213_cell1_execute_r1.json").write_text(
    json.dumps(amb, indent=2) + "\n", encoding="utf-8"
)

# Empty comparator rows fixture to force comparator fail-closed block.
(out / "stage_e_candidate_vs_empty.jsonl").write_text("", encoding="utf-8")

# Persistence downgrade fixture for case3.
p4 = json.loads(Path(os.environ["PERSIST_SUM"]).read_text(encoding="utf-8"))
for case in p4.get("case_summaries", []):
    if str(case.get("row_id") or "") == "adapt50_cell1_execute_r1":
        case["persistent_rows"] = 120
        case["candidate_rows"] = 950
        case["remerge_rate"] = 0.4
        case["persistent_with_remerge_late_default_non_level_c"] = True
        case["persistence_decision"] = "persistent_with_remerge_late_default_non_level_c"
        case["persistent_with_remerge_late_rows"] = 200
        break
(out / "p4_downgrade_s213_cell1_execute_r1.json").write_text(
    json.dumps(p4, indent=2) + "\n", encoding="utf-8"
)
PY

# Case 1: E pass + F insufficient (short persistence tail)
python3 experiments/scripts/p24_stage_f_persistence_autonomy_runner.py \
  --campaign-id p24_stage_f_failclosed_e_pass_f_insufficient_shorttail \
  --out-root "${OUT_ROOT}/case1_e_pass_f_insufficient_shorttail" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
  --taxonomy-rows-path "${FIXTURE_ROOT}/tax_daughter_shorttail_s213_cell1_execute_r1.jsonl" \
  --persistence-summary-path "${PERSIST_SUM}" \
  --daughter-localization-summary-path "${DAUGHTER_SUM}" \
  --stage-e-rows-path "${SE_PASS_ROOT}/p24_stage_rows_v1.jsonl" \
  --stage-e-verdict-rows-path "${SE_PASS_ROOT}/p24_verdict_rows_v1.jsonl" \
  --stage-e-campaign-summary-path "${SE_PASS_ROOT}/p24_campaign_summary_v1.json" \
  --stage-e-candidate-vs-rows-path "${SE_PASS_ROOT}/p24_candidate_vs_nearby_miss_rows_v1.jsonl" \
  --redistribution-decision-rows-path "${SE_PASS_ROOT}/p24_redistribution_decision_rows_v1.jsonl" \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite

# Case 2: E pass + F insufficient (daughter-localization ambiguous)
python3 experiments/scripts/p24_stage_f_persistence_autonomy_runner.py \
  --campaign-id p24_stage_f_failclosed_e_pass_f_insufficient_ambiguous_loc \
  --out-root "${OUT_ROOT}/case2_e_pass_f_insufficient_ambiguous_loc" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
  --taxonomy-rows-path "${BASE_TAX_DAUGHTER}" \
  --persistence-summary-path "${PERSIST_SUM}" \
  --daughter-localization-summary-path "${FIXTURE_ROOT}/p3_daughter_localization_ambiguous_s213_cell1_execute_r1.json" \
  --stage-e-rows-path "${SE_PASS_ROOT}/p24_stage_rows_v1.jsonl" \
  --stage-e-verdict-rows-path "${SE_PASS_ROOT}/p24_verdict_rows_v1.jsonl" \
  --stage-e-campaign-summary-path "${SE_PASS_ROOT}/p24_campaign_summary_v1.json" \
  --stage-e-candidate-vs-rows-path "${SE_PASS_ROOT}/p24_candidate_vs_nearby_miss_rows_v1.jsonl" \
  --redistribution-decision-rows-path "${SE_PASS_ROOT}/p24_redistribution_decision_rows_v1.jsonl" \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite

# Case 3: E pass + F downgrade
python3 experiments/scripts/p24_stage_f_persistence_autonomy_runner.py \
  --campaign-id p24_stage_f_failclosed_e_pass_f_downgrade \
  --out-root "${OUT_ROOT}/case3_e_pass_f_downgrade" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
  --taxonomy-rows-path "${BASE_TAX_COLLAPSE}" \
  --persistence-summary-path "${FIXTURE_ROOT}/p4_downgrade_s213_cell1_execute_r1.json" \
  --daughter-localization-summary-path "${DAUGHTER_SUM}" \
  --stage-e-rows-path "${SE_PASS_ROOT}/p24_stage_rows_v1.jsonl" \
  --stage-e-verdict-rows-path "${SE_PASS_ROOT}/p24_verdict_rows_v1.jsonl" \
  --stage-e-campaign-summary-path "${SE_PASS_ROOT}/p24_campaign_summary_v1.json" \
  --stage-e-candidate-vs-rows-path "${SE_PASS_ROOT}/p24_candidate_vs_nearby_miss_rows_v1.jsonl" \
  --redistribution-decision-rows-path "${SE_PASS_ROOT}/p24_redistribution_decision_rows_v1.jsonl" \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite

# Case 4: E non-pass + F blocked
python3 experiments/scripts/p24_stage_f_persistence_autonomy_runner.py \
  --campaign-id p24_stage_f_failclosed_e_nonpass_f_blocked \
  --out-root "${OUT_ROOT}/case4_e_nonpass_f_blocked" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
  --taxonomy-rows-path outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --persistence-summary-path "${PERSIST_SUM}" \
  --daughter-localization-summary-path "${DAUGHTER_SUM}" \
  --stage-e-rows-path "${SE_BLOCK_ROOT}/p24_stage_rows_v1.jsonl" \
  --stage-e-verdict-rows-path "${SE_BLOCK_ROOT}/p24_verdict_rows_v1.jsonl" \
  --stage-e-campaign-summary-path "${SE_BLOCK_ROOT}/p24_campaign_summary_v1.json" \
  --stage-e-candidate-vs-rows-path "${SE_BLOCK_ROOT}/p24_candidate_vs_nearby_miss_rows_v1.jsonl" \
  --redistribution-decision-rows-path "${SE_BLOCK_ROOT}/p24_redistribution_decision_rows_v1.jsonl" \
  --row-id s213_cell4_execute_r1 \
  --allow-overwrite

# Case 5: E pass + F blocked (missing comparator evidence)
python3 experiments/scripts/p24_stage_f_persistence_autonomy_runner.py \
  --campaign-id p24_stage_f_failclosed_e_pass_f_blocked_cmp_missing \
  --out-root "${OUT_ROOT}/case5_e_pass_f_blocked_cmp_missing" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
  --taxonomy-rows-path "${BASE_TAX_DAUGHTER}" \
  --persistence-summary-path "${PERSIST_SUM}" \
  --daughter-localization-summary-path "${DAUGHTER_SUM}" \
  --stage-e-rows-path "${SE_PASS_ROOT}/p24_stage_rows_v1.jsonl" \
  --stage-e-verdict-rows-path "${SE_PASS_ROOT}/p24_verdict_rows_v1.jsonl" \
  --stage-e-campaign-summary-path "${SE_PASS_ROOT}/p24_campaign_summary_v1.json" \
  --stage-e-candidate-vs-rows-path "${FIXTURE_ROOT}/stage_e_candidate_vs_empty.jsonl" \
  --redistribution-decision-rows-path "${SE_PASS_ROOT}/p24_redistribution_decision_rows_v1.jsonl" \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite

OUT_ROOT="${OUT_ROOT}" python3 - <<'PY'
import json
import os
from pathlib import Path

root = Path(os.environ["OUT_ROOT"])
cases = [
    ("case1_e_pass_f_insufficient_shorttail", "insufficient_evidence"),
    ("case2_e_pass_f_insufficient_ambiguous_loc", "insufficient_evidence"),
    ("case3_e_pass_f_downgrade", "downgrade"),
    ("case4_e_nonpass_f_blocked", "blocked"),
    ("case5_e_pass_f_blocked_cmp_missing", "blocked"),
]
rows = []
all_pass = True
for case_id, expected in cases:
    stage_path = root / case_id / "p24_stage_rows_v1.jsonl"
    verdict_path = root / case_id / "p24_verdict_rows_v1.jsonl"
    stage_row = [json.loads(x) for x in stage_path.read_text(encoding="utf-8").splitlines() if x.strip()][0]
    verdict_row = [json.loads(x) for x in verdict_path.read_text(encoding="utf-8").splitlines() if x.strip()][0]
    observed = str(stage_row.get("stage_status") or "")
    ladder = str(verdict_row.get("ladder_class") or "")
    pass_stage = observed == expected
    pass_autonomy_guard = ladder != "L7_autonomous_daughter_candidate"
    case_ok = pass_stage and pass_autonomy_guard
    if not case_ok:
        all_pass = False
    rows.append(
        {
            "case_id": case_id,
            "expected_stage_status": expected,
            "observed_stage_status": observed,
            "observed_ladder_class": ladder,
            "autonomy_like_without_f_pass_blocked": pass_autonomy_guard,
            "triggered_reason_codes": stage_row.get("triggered_reason_codes") or [],
            "pass": case_ok,
        }
    )

report = {
    "schema_id": "p24_stage_f_fail_closed_checks_v1",
    "campaign_id": "p24_stage_f_fail_closed_checks",
    "all_pass": all_pass,
    "rows": rows,
}
report_path = root / "reports" / "p24_stage_f_fail_closed_checks_v1.json"
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
if not all_pass:
    raise SystemExit("Stage-F fail-closed checks failed")
print(report_path)
PY

echo "Stage-F fail-closed checks completed: ${OUT_ROOT}"
