#!/usr/bin/env bash
set -euo pipefail

cat >&2 <<'EOF'
[p24-legacy-manual-chain] diagnostic/probe pathway.
Authoritative P24 campaigns should use:
  ./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --mode campaign ...
EOF

PYTHON_BIN="${PYTHON_BIN:-./venv/bin/python}"
if [[ ! -x "${PYTHON_BIN}" ]]; then
  PYTHON_BIN="python3"
fi
if ! "${PYTHON_BIN}" - <<'PY' >/dev/null 2>&1
import jsonschema
PY
then
  if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python3"
  fi
fi

OUT_ROOT="outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1"
CAMPAIGN_ID="p24_integrated_campaign_from_p23"
ROW_ID="s213_cell1_execute_r1"

STARTUP_PACKET_PATH="experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json"
TAXONOMY_ROWS_PATH="outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl"
PRIMITIVE_ROWS_PATH="outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl"
REINFORCEMENT_ROWS_PATH="outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl"
REINFORCEMENT_REGIME_SUMMARY_PATH="outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json"
ACTIVATION_EVIDENCE_ROWS_PATH="outputs/p22/S213-e088-i17-appendixje-j7-fielddump-novideo-1000steps-adapt50-2026-03-30-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
PERSISTENCE_SUMMARY_PATH="outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json"
DAUGHTER_LOCALIZATION_SUMMARY_PATH="outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json"

ALLOW_OVERWRITE=1

while [[ $# -gt 0 ]]; do
  case "$1" in
    --out-root) OUT_ROOT="$2"; shift 2 ;;
    --campaign-id) CAMPAIGN_ID="$2"; shift 2 ;;
    --row-id) ROW_ID="$2"; shift 2 ;;
    --startup-packet-path) STARTUP_PACKET_PATH="$2"; shift 2 ;;
    --taxonomy-rows-path) TAXONOMY_ROWS_PATH="$2"; shift 2 ;;
    --primitive-rows-path) PRIMITIVE_ROWS_PATH="$2"; shift 2 ;;
    --reinforcement-rows-path) REINFORCEMENT_ROWS_PATH="$2"; shift 2 ;;
    --reinforcement-regime-summary-path) REINFORCEMENT_REGIME_SUMMARY_PATH="$2"; shift 2 ;;
    --activation-evidence-rows-path) ACTIVATION_EVIDENCE_ROWS_PATH="$2"; shift 2 ;;
    --persistence-summary-path) PERSISTENCE_SUMMARY_PATH="$2"; shift 2 ;;
    --daughter-localization-summary-path) DAUGHTER_LOCALIZATION_SUMMARY_PATH="$2"; shift 2 ;;
    --no-overwrite) ALLOW_OVERWRITE=0; shift ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

mkdir -p "${OUT_ROOT}/reports"

"${PYTHON_BIN}" experiments/scripts/p24_startup_replay_helper.py \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --out-report-path "${OUT_ROOT}/reports/p24_startup_parity_report_v1.json"

AB_ROOT="${OUT_ROOT}/stage_ab"
CD_ROOT="${OUT_ROOT}/stage_cd"
E_ROOT="${OUT_ROOT}/stage_e"
F_ROOT="${OUT_ROOT}/stage_f"

stage_status() {
  local path="$1"
  local stage_id="$2"
  jq -r "select(.stage_id==\"${stage_id}\") | .stage_status" "${path}" | head -n 1
}

if [[ "${ALLOW_OVERWRITE}" -eq 1 ]]; then
  AB_OVERWRITE=(--allow-overwrite)
else
  AB_OVERWRITE=()
fi

# Stage A/B
"${PYTHON_BIN}" experiments/scripts/p24_stage_ab_growth_maturation_runner.py \
  --campaign-id "${CAMPAIGN_ID}__ab" \
  --out-root "${AB_ROOT}" \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --taxonomy-rows-path "${TAXONOMY_ROWS_PATH}" \
  --primitive-rows-path "${PRIMITIVE_ROWS_PATH}" \
  --reinforcement-rows-path "${REINFORCEMENT_ROWS_PATH}" \
  --reinforcement-regime-summary-path "${REINFORCEMENT_REGIME_SUMMARY_PATH}" \
  --row-id "${ROW_ID}" \
  "${AB_OVERWRITE[@]}"

AB_A_STATUS="$(stage_status "${AB_ROOT}/p24_stage_rows_v1.jsonl" "A_growth")"
AB_B_STATUS="$(stage_status "${AB_ROOT}/p24_stage_rows_v1.jsonl" "B_maturation")"

# Stage C/D
"${PYTHON_BIN}" experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py \
  --campaign-id "${CAMPAIGN_ID}__cd" \
  --out-root "${CD_ROOT}" \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --taxonomy-rows-path "${TAXONOMY_ROWS_PATH}" \
  --primitive-rows-path "${PRIMITIVE_ROWS_PATH}" \
  --activation-evidence-rows-path "${ACTIVATION_EVIDENCE_ROWS_PATH}" \
  --reinforcement-regime-summary-path "${REINFORCEMENT_REGIME_SUMMARY_PATH}" \
  --row-id "${ROW_ID}" \
  "${AB_OVERWRITE[@]}"

CD_C_STATUS="$(stage_status "${CD_ROOT}/p24_stage_rows_v1.jsonl" "C_differentiation")"
CD_D_STATUS="$(stage_status "${CD_ROOT}/p24_stage_rows_v1.jsonl" "D_bifurcation_activation")"

GATE_C_TO_D_PASSED=false
GATE_D_TO_E_PASSED=false
GATE_E_TO_F_PASSED=false
PIPELINE_STATE="blocked_before_e"

if [[ "${CD_C_STATUS}" == "pass" ]]; then
  GATE_C_TO_D_PASSED=true
fi

# Enforce: no Stage-D pass without Stage-C pass.
if [[ "${CD_C_STATUS}" != "pass" && "${CD_D_STATUS}" == "pass" ]]; then
  echo "Gate violation: Stage-D pass while Stage-C is ${CD_C_STATUS}" >&2
  exit 1
fi

E_STATUS="not_run"
E_CLASS="not_run"
E_INSUFFICIENT="not_run"
F_STATUS="not_run"

if [[ "${CD_D_STATUS}" == "pass" ]]; then
  GATE_D_TO_E_PASSED=true

  # Stage E
  "${PYTHON_BIN}" experiments/scripts/p24_stage_e_redistribution_runner.py \
    --campaign-id "${CAMPAIGN_ID}__e" \
    --out-root "${E_ROOT}" \
    --startup-packet-path "${STARTUP_PACKET_PATH}" \
    --taxonomy-rows-path "${TAXONOMY_ROWS_PATH}" \
    --primitive-rows-path "${PRIMITIVE_ROWS_PATH}" \
    --reinforcement-rows-path "${REINFORCEMENT_ROWS_PATH}" \
    --reinforcement-regime-summary-path "${REINFORCEMENT_REGIME_SUMMARY_PATH}" \
    --persistence-summary-path "${PERSISTENCE_SUMMARY_PATH}" \
    --stage-d-rows-path "${CD_ROOT}/p24_stage_rows_v1.jsonl" \
    --row-id "${ROW_ID}" \
    "${AB_OVERWRITE[@]}"

  E_STATUS="$(stage_status "${E_ROOT}/p24_stage_rows_v1.jsonl" "E_redistribution_outcome")"
  E_CLASS="$(jq -r '.redistribution_class' "${E_ROOT}/p24_redistribution_decision_rows_v1.jsonl" | head -n 1)"
  E_INSUFFICIENT="$(jq -r '.insufficient_evidence_flag' "${E_ROOT}/p24_redistribution_decision_rows_v1.jsonl" | head -n 1)"

  if [[ "${E_STATUS}" == "pass" && ( "${E_CLASS}" == "redistribution_success" || "${E_CLASS}" == "daughter_supported_redistribution" ) ]]; then
    GATE_E_TO_F_PASSED=true

    # Stage F
    "${PYTHON_BIN}" experiments/scripts/p24_stage_f_persistence_autonomy_runner.py \
      --campaign-id "${CAMPAIGN_ID}__f" \
      --out-root "${F_ROOT}" \
      --startup-packet-path "${STARTUP_PACKET_PATH}" \
      --taxonomy-rows-path "${TAXONOMY_ROWS_PATH}" \
      --persistence-summary-path "${PERSISTENCE_SUMMARY_PATH}" \
      --daughter-localization-summary-path "${DAUGHTER_LOCALIZATION_SUMMARY_PATH}" \
      --stage-e-rows-path "${E_ROOT}/p24_stage_rows_v1.jsonl" \
      --stage-e-verdict-rows-path "${E_ROOT}/p24_verdict_rows_v1.jsonl" \
      --stage-e-campaign-summary-path "${E_ROOT}/p24_campaign_summary_v1.json" \
      --stage-e-candidate-vs-rows-path "${E_ROOT}/p24_candidate_vs_nearby_miss_rows_v1.jsonl" \
      --redistribution-decision-rows-path "${E_ROOT}/p24_redistribution_decision_rows_v1.jsonl" \
      --row-id "${ROW_ID}" \
      "${AB_OVERWRITE[@]}"

    F_STATUS="$(stage_status "${F_ROOT}/p24_stage_rows_v1.jsonl" "F_strong_persistence_autonomy")"
    PIPELINE_STATE="completed_through_f"
  else
    PIPELINE_STATE="blocked_before_f"
  fi
fi

TRACE_PATH="${OUT_ROOT}/reports/p24_integrated_campaign_trace_v1.json"

AB_ROOT="${AB_ROOT}" CD_ROOT="${CD_ROOT}" E_ROOT="${E_ROOT}" F_ROOT="${F_ROOT}" TRACE_PATH="${TRACE_PATH}" \
CAMPAIGN_ID="${CAMPAIGN_ID}" ROW_ID="${ROW_ID}" PIPELINE_STATE="${PIPELINE_STATE}" \
AB_A_STATUS="${AB_A_STATUS}" AB_B_STATUS="${AB_B_STATUS}" \
CD_C_STATUS="${CD_C_STATUS}" CD_D_STATUS="${CD_D_STATUS}" \
E_STATUS="${E_STATUS}" E_CLASS="${E_CLASS}" E_INSUFFICIENT="${E_INSUFFICIENT}" \
F_STATUS="${F_STATUS}" \
GATE_C_TO_D_PASSED="${GATE_C_TO_D_PASSED}" GATE_D_TO_E_PASSED="${GATE_D_TO_E_PASSED}" GATE_E_TO_F_PASSED="${GATE_E_TO_F_PASSED}" \
"${PYTHON_BIN}" - <<'PY'
import json
import os
from datetime import datetime, timezone
from pathlib import Path

def _b(v: str) -> bool:
    return str(v).lower() == "true"

payload = {
    "schema_id": "p24_integrated_campaign_trace_v1",
    "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
    "campaign_id": os.environ["CAMPAIGN_ID"],
    "row_id": os.environ["ROW_ID"],
    "pipeline_state": os.environ["PIPELINE_STATE"],
    "stage_statuses": {
        "A_growth": os.environ["AB_A_STATUS"],
        "B_maturation": os.environ["AB_B_STATUS"],
        "C_differentiation": os.environ["CD_C_STATUS"],
        "D_bifurcation_activation": os.environ["CD_D_STATUS"],
        "E_redistribution_outcome": os.environ["E_STATUS"],
        "F_strong_persistence_autonomy": os.environ["F_STATUS"],
    },
    "gate_enforcement": {
        "no_d_without_c_pass": _b(os.environ["GATE_C_TO_D_PASSED"]) or os.environ["CD_D_STATUS"] != "pass",
        "no_e_without_d_candidate": _b(os.environ["GATE_D_TO_E_PASSED"]),
        "no_f_without_e_redistribution_success_candidate": _b(os.environ["GATE_E_TO_F_PASSED"]),
        "gate_c_to_d_passed": _b(os.environ["GATE_C_TO_D_PASSED"]),
        "gate_d_to_e_passed": _b(os.environ["GATE_D_TO_E_PASSED"]),
        "gate_e_to_f_passed": _b(os.environ["GATE_E_TO_F_PASSED"]),
    },
    "stage_e_decision_surface": {
        "redistribution_class": os.environ["E_CLASS"],
        "insufficient_evidence_flag": os.environ["E_INSUFFICIENT"],
    },
    "artifacts": {
        "stage_ab_root": os.environ["AB_ROOT"],
        "stage_cd_root": os.environ["CD_ROOT"],
        "stage_e_root": os.environ["E_ROOT"],
        "stage_f_root": os.environ["F_ROOT"],
    },
}

trace_path = Path(os.environ["TRACE_PATH"])
trace_path.parent.mkdir(parents=True, exist_ok=True)
trace_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
print(trace_path)
PY

SEARCH_GOV_REPORT="${OUT_ROOT}/reports/p24_search_budget_governance_report_v1.json"
SEARCH_GOV_TRACE="${OUT_ROOT}/p24_expansion_trace_rows_v1.jsonl"
SEARCH_GOV_BRANCH="${OUT_ROOT}/p24_branch_summary_v1.json"
SEARCH_GOV_NEXT_CTX="${OUT_ROOT}/reports/p24_next_expansion_context_v1.json"
SEARCH_GOV_HISTORY="${OUT_ROOT}/reports/p24_search_budget_governor_history_v1.json"

"${PYTHON_BIN}" experiments/scripts/p24_search_budget_governor.py \
  --startup-packet-path "${STARTUP_PACKET_PATH}" \
  --stage-ab-root "${AB_ROOT}" \
  --stage-cd-root "${CD_ROOT}" \
  --stage-e-root "${E_ROOT}" \
  --stage-f-root "${F_ROOT}" \
  --out-report-path "${SEARCH_GOV_REPORT}" \
  --out-expansion-trace-path "${SEARCH_GOV_TRACE}" \
  --out-branch-summary-path "${SEARCH_GOV_BRANCH}" \
  --out-next-expansion-context-path "${SEARCH_GOV_NEXT_CTX}" \
  --history-path "${SEARCH_GOV_HISTORY}"

echo "Integrated campaign completed: ${OUT_ROOT}" \
  "(pipeline_state=${PIPELINE_STATE}, C=${CD_C_STATUS}, D=${CD_D_STATUS}, E=${E_STATUS}/${E_CLASS}, F=${F_STATUS}, search_gov=${SEARCH_GOV_REPORT})"
