#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=experiments/scripts/_reconstruction_common.sh
source "${SCRIPT_DIR}/_reconstruction_common.sh"

REPO_ROOT="$(recon_repo_root)"
cd "$REPO_ROOT"

PYTHON_BIN=""
RUN_ID="$(date +%Y%m%d-%H%M%S)"
OUT_ROOT=""
FROM_STAGE="startup-build"
TO_STAGE="command-plan"
RESUME_MANIFEST=""

P22_ADAPT3_ROOT=""
P22_ADAPT50_ROOT=""
P23_ROOT=""
ROW_ID_ADAPT3=""
ROW_ID_ADAPT50=""
CAMPAIGN_ID_PREFIX="p24-reconstruction"
ALLOW_ENVELOPE_MISMATCH=0
SMOKE_ONLY=1

while [[ $# -gt 0 ]]; do
  case "$1" in
    --python-bin)
      PYTHON_BIN="$2"; shift 2 ;;
    --run-id)
      RUN_ID="$2"; shift 2 ;;
    --out-root)
      OUT_ROOT="$2"; shift 2 ;;
    --from-stage)
      FROM_STAGE="$2"; shift 2 ;;
    --to-stage)
      TO_STAGE="$2"; shift 2 ;;
    --resume-manifest)
      RESUME_MANIFEST="$2"; shift 2 ;;
    --p22-adapt3-root)
      P22_ADAPT3_ROOT="$2"; shift 2 ;;
    --p22-adapt50-root)
      P22_ADAPT50_ROOT="$2"; shift 2 ;;
    --p23-root)
      P23_ROOT="$2"; shift 2 ;;
    --row-id-adapt3)
      ROW_ID_ADAPT3="$2"; shift 2 ;;
    --row-id-adapt50)
      ROW_ID_ADAPT50="$2"; shift 2 ;;
    --campaign-id-prefix)
      CAMPAIGN_ID_PREFIX="$2"; shift 2 ;;
    --allow-envelope-mismatch)
      ALLOW_ENVELOPE_MISMATCH=1; shift ;;
    --smoke-only)
      SMOKE_ONLY=1; shift ;;
    --run-full)
      SMOKE_ONLY=0; shift ;;
    -h|--help)
      cat <<'EOF'
usage: run_p24_reconstruction_from_scratch.sh [options]

Options:
  --python-bin PATH
  --run-id ID
  --out-root PATH                        default: outputs/p24/reconstruction-${run_id}
  --from-stage STAGE                     default: startup-build
  --to-stage STAGE                       default: command-plan
  --resume-manifest PATH                 reconstruction_state.jsonl from prior run

  --p22-adapt3-root PATH                 required
  --p22-adapt50-root PATH                required
  --p23-root PATH                        required (expects adapt3/ and adapt50/ subroots)
  --row-id-adapt3 ID                     optional; auto-selected from taxonomy rows if omitted
  --row-id-adapt50 ID                    optional; auto-selected from taxonomy rows if omitted
  --campaign-id-prefix STR               default: p24-reconstruction

  --allow-envelope-mismatch              do not fail packet build on envelope mismatch checks
  --smoke-only                           default; do not launch governed campaigns/sweeps
  --run-full                             reserved for future full replay mode (currently unsupported)

Stage order:
  startup-build, startup-parity, input-validation, command-smoke, command-plan

Notes:
  - This wrapper intentionally supports smoke/preflight reconstruction only.
  - It validates command wiring, startup parity, and envelope/root consistency.
  - It emits reconstruction state + summary plus a full command plan for later execution.
EOF
      exit 0 ;;
    *)
      recon_die "unknown arg: $1" ;;
  esac
done

if [[ "$SMOKE_ONLY" -ne 1 ]]; then
  recon_die "--run-full is not implemented yet; use --smoke-only (default)."
fi

if [[ -z "$P22_ADAPT3_ROOT" || -z "$P22_ADAPT50_ROOT" || -z "$P23_ROOT" ]]; then
  recon_die "missing required roots: --p22-adapt3-root, --p22-adapt50-root, --p23-root"
fi

if [[ -z "$OUT_ROOT" ]]; then
  if [[ -n "$RESUME_MANIFEST" ]]; then
    OUT_ROOT="$(cd "$(dirname "$RESUME_MANIFEST")" && pwd)"
  else
    OUT_ROOT="outputs/p24/reconstruction-${RUN_ID}"
  fi
fi

PYTHON_BIN="$(recon_resolve_python_bin "$REPO_ROOT" "$PYTHON_BIN")"

if [[ -n "$RESUME_MANIFEST" ]]; then
  STATE_FILE="$RESUME_MANIFEST"
  [[ -f "$STATE_FILE" ]] || recon_die "resume manifest not found: $STATE_FILE"
else
  STATE_FILE="${OUT_ROOT}/reconstruction_state.jsonl"
fi
SUMMARY_FILE="${OUT_ROOT}/reconstruction_summary.json"
mkdir -p "$OUT_ROOT"

STAGES=(startup-build startup-parity input-validation command-smoke command-plan)

stage_index() {
  local target="$1"
  local i=0
  for s in "${STAGES[@]}"; do
    if [[ "$s" == "$target" ]]; then
      echo "$i"
      return 0
    fi
    i=$((i + 1))
  done
  return 1
}

FROM_IDX="$(stage_index "$FROM_STAGE")" || recon_die "invalid --from-stage: $FROM_STAGE"
TO_IDX="$(stage_index "$TO_STAGE")" || recon_die "invalid --to-stage: $TO_STAGE"
if (( FROM_IDX > TO_IDX )); then
  recon_die "from-stage must be <= to-stage"
fi

stage_enabled() {
  local s="$1"
  local idx
  idx="$(stage_index "$s")" || return 1
  (( idx >= FROM_IDX && idx <= TO_IDX ))
}

run_stage_bundle() {
  local stage="$1"
  local root="$2"
  local fn="$3"

  if ! stage_enabled "$stage"; then
    return 0
  fi
  if recon_stage_completed "$STATE_FILE" "$stage"; then
    recon_info "skip completed stage: $stage"
    return 0
  fi

  recon_assert_immutable_root "$root"
  recon_info "start stage: $stage"
  recon_log_event "$STATE_FILE" "$stage" "started" "$root" "running"
  if "$fn" "$root"; then
    recon_log_event "$STATE_FILE" "$stage" "completed" "$root" "ok"
    recon_info "completed stage: $stage"
  else
    recon_log_event "$STATE_FILE" "$stage" "failed" "$root" "command_failed"
    recon_write_summary "$STATE_FILE" "$SUMMARY_FILE"
    recon_die "stage failed: $stage"
  fi
}

require_path() {
  local p="$1"
  [[ -e "$p" ]] || recon_die "required path missing: $p"
}

assert_report_all_pass() {
  local report_path="$1"
  local label="$2"
  [[ -f "$report_path" ]] || recon_die "missing report for ${label}: ${report_path}"
  python3 - "$report_path" "$label" <<'PY'
import json
import sys

report_path, label = sys.argv[1:]
with open(report_path, "r", encoding="utf-8") as f:
    payload = json.load(f)

all_pass = bool(payload.get("all_pass"))
if all_pass:
    raise SystemExit(0)
print(f"[reconstruction][error] {label} report not all-pass: {report_path}", file=sys.stderr)
print(json.dumps({"all_pass": payload.get("all_pass"), "errors": payload.get("errors") or payload.get("preflight_errors")}, sort_keys=True), file=sys.stderr)
raise SystemExit(1)
PY
}

assert_startup_parity_report_ok() {
  local report_path="$1"
  local label="$2"
  [[ -f "$report_path" ]] || recon_die "missing report for ${label}: ${report_path}"
  python3 - "$report_path" "$label" <<'PY'
import json
import sys

report_path, label = sys.argv[1:]
with open(report_path, "r", encoding="utf-8") as f:
    payload = json.load(f)

if bool(payload.get("all_pass")):
    raise SystemExit(0)

errors = [str(e) for e in (payload.get("preflight_errors") or [])]
allowed = {"TIER_REQUIREMENT_FAILED:tier_root_contains:S22"}
unknown = [e for e in errors if e not in allowed]
if errors and not unknown:
    # Reconstruction-specific tolerance:
    # legacy tier check expects historical root substring `S22`.
    print(f"[reconstruction][warn] {label} tolerated startup parity mismatch: {errors}", file=sys.stderr)
    raise SystemExit(0)

print(f"[reconstruction][error] {label} startup parity report failed: {report_path}", file=sys.stderr)
print(json.dumps({"all_pass": payload.get("all_pass"), "preflight_errors": errors}, sort_keys=True), file=sys.stderr)
raise SystemExit(1)
PY
}

first_row_id_from_taxonomy() {
  local taxonomy_rows_path="$1"
  python3 - "$taxonomy_rows_path" <<'PY'
import json
import sys

p = sys.argv[1]
with open(p, "r", encoding="utf-8") as f:
    for raw in f:
        line = raw.strip()
        if not line:
            continue
        row = json.loads(line)
        rid = str(row.get("row_id") or "").strip()
        if rid:
            print(rid)
            raise SystemExit(0)
raise SystemExit(1)
PY
}

assert_row_id_exists() {
  local taxonomy_rows_path="$1"
  local row_id="$2"
  python3 - "$taxonomy_rows_path" "$row_id" <<'PY'
import json
import sys

p, target = sys.argv[1:]
with open(p, "r", encoding="utf-8") as f:
    for raw in f:
        line = raw.strip()
        if not line:
            continue
        row = json.loads(line)
        if str(row.get("row_id") or "") == target:
            raise SystemExit(0)
raise SystemExit(1)
PY
}

A3_ENV_ROOT="${P23_ROOT%/}/adapt3"
A50_ENV_ROOT="${P23_ROOT%/}/adapt50"

A3_TAX_ROWS="${A3_ENV_ROOT}/p1d-taxonomy-readout/reports/p23_taxonomy_readout_rows_v1.jsonl"
A3_PRIM_ROWS="${A3_ENV_ROOT}/p1e-v3-primitive-composition-observer/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl"
A3_REINF_ROWS="${A3_ENV_ROOT}/p1f-a-reinforcement-observer/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl"
A3_REINF_SUM="${A3_ENV_ROOT}/p1f-b-reinforcement-regime/reports/p23_p1f_reinforcement_regime_summary_v1.json"
A3_PERSIST_SUM="${A3_ENV_ROOT}/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json"
A3_DAUGHTER_SUM="${A3_ENV_ROOT}/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json"
A3_ACT_ROWS="${P22_ADAPT3_ROOT%/}/reports/p22_j7_conservation_observer_closure_rows_v1.json"

A50_TAX_ROWS="${A50_ENV_ROOT}/p1d-taxonomy-readout/reports/p23_taxonomy_readout_rows_v1.jsonl"
A50_PRIM_ROWS="${A50_ENV_ROOT}/p1e-v3-primitive-composition-observer/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl"
A50_REINF_ROWS="${A50_ENV_ROOT}/p1f-a-reinforcement-observer/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl"
A50_REINF_SUM="${A50_ENV_ROOT}/p1f-b-reinforcement-regime/reports/p23_p1f_reinforcement_regime_summary_v1.json"
A50_PERSIST_SUM="${A50_ENV_ROOT}/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json"
A50_DAUGHTER_SUM="${A50_ENV_ROOT}/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json"
A50_ACT_ROWS="${P22_ADAPT50_ROOT%/}/reports/p22_j7_conservation_observer_closure_rows_v1.json"

A3_STARTUP_PACKET="${OUT_ROOT}/startup/startup_packet_adapt3_v1.json"
A50_STARTUP_PACKET="${OUT_ROOT}/startup/startup_packet_adapt50_v1.json"
A3_BUILD_REPORT="${OUT_ROOT}/reports/p24_startup_build_adapt3_v1.json"
A50_BUILD_REPORT="${OUT_ROOT}/reports/p24_startup_build_adapt50_v1.json"
A3_PARITY_REPORT="${OUT_ROOT}/reports/p24_startup_parity_adapt3_v1.json"
A50_PARITY_REPORT="${OUT_ROOT}/reports/p24_startup_parity_adapt50_v1.json"
INPUT_INDEX_REPORT="${OUT_ROOT}/reports/p24_reconstruction_input_index_v1.json"
COMMAND_PLAN_JSON="${OUT_ROOT}/reports/p24_reconstruction_command_plan_v1.json"
COMMAND_PLAN_SH="${OUT_ROOT}/reports/p24_reconstruction_command_plan_v1.sh"

run_stage_startup_build() {
  local _root="$1"
  mkdir -p "${OUT_ROOT}/startup" "${OUT_ROOT}/reports"

  local a3_cmd=(
    "$PYTHON_BIN" experiments/scripts/p24_build_startup_packet_from_roots.py
    --envelope adapt3
    --p22-root "$P22_ADAPT3_ROOT"
    --p23-envelope-root "$A3_ENV_ROOT"
    --out-packet-path "$A3_STARTUP_PACKET"
    --out-report-path "$A3_BUILD_REPORT"
  )
  local a50_cmd=(
    "$PYTHON_BIN" experiments/scripts/p24_build_startup_packet_from_roots.py
    --envelope adapt50
    --p22-root "$P22_ADAPT50_ROOT"
    --p23-envelope-root "$A50_ENV_ROOT"
    --out-packet-path "$A50_STARTUP_PACKET"
    --out-report-path "$A50_BUILD_REPORT"
  )
  if [[ "$ALLOW_ENVELOPE_MISMATCH" -eq 1 ]]; then
    a3_cmd+=(--allow-envelope-mismatch)
    a50_cmd+=(--allow-envelope-mismatch)
  fi

  "${a3_cmd[@]}"
  "${a50_cmd[@]}"

  require_path "$A3_STARTUP_PACKET"
  require_path "$A50_STARTUP_PACKET"
  assert_report_all_pass "$A3_BUILD_REPORT" "startup-build-adapt3"
  assert_report_all_pass "$A50_BUILD_REPORT" "startup-build-adapt50"
}

run_stage_startup_parity() {
  local _root="$1"
  "$PYTHON_BIN" experiments/scripts/p24_startup_replay_helper.py \
    --startup-packet-path "$A3_STARTUP_PACKET" \
    --out-report-path "$A3_PARITY_REPORT"
  "$PYTHON_BIN" experiments/scripts/p24_startup_replay_helper.py \
    --startup-packet-path "$A50_STARTUP_PACKET" \
    --out-report-path "$A50_PARITY_REPORT"

  assert_startup_parity_report_ok "$A3_PARITY_REPORT" "startup-parity-adapt3"
  assert_startup_parity_report_ok "$A50_PARITY_REPORT" "startup-parity-adapt50"
}

run_stage_input_validation() {
  local _root="$1"

  local required=(
    "$P22_ADAPT3_ROOT" "$P22_ADAPT50_ROOT" "$P23_ROOT" "$A3_ENV_ROOT" "$A50_ENV_ROOT"
    "$A3_TAX_ROWS" "$A3_PRIM_ROWS" "$A3_REINF_ROWS" "$A3_REINF_SUM" "$A3_PERSIST_SUM" "$A3_DAUGHTER_SUM" "$A3_ACT_ROWS"
    "$A50_TAX_ROWS" "$A50_PRIM_ROWS" "$A50_REINF_ROWS" "$A50_REINF_SUM" "$A50_PERSIST_SUM" "$A50_DAUGHTER_SUM" "$A50_ACT_ROWS"
  )
  for p in "${required[@]}"; do
    require_path "$p"
  done

  if [[ -z "$ROW_ID_ADAPT3" ]]; then
    ROW_ID_ADAPT3="$(first_row_id_from_taxonomy "$A3_TAX_ROWS")" || recon_die "could not auto-select adapt3 row_id"
  fi
  if [[ -z "$ROW_ID_ADAPT50" ]]; then
    ROW_ID_ADAPT50="$(first_row_id_from_taxonomy "$A50_TAX_ROWS")" || recon_die "could not auto-select adapt50 row_id"
  fi

  assert_row_id_exists "$A3_TAX_ROWS" "$ROW_ID_ADAPT3" || recon_die "row id not found in adapt3 taxonomy rows: $ROW_ID_ADAPT3"
  assert_row_id_exists "$A50_TAX_ROWS" "$ROW_ID_ADAPT50" || recon_die "row id not found in adapt50 taxonomy rows: $ROW_ID_ADAPT50"

  python3 - "$INPUT_INDEX_REPORT" <<PY
import json
from datetime import datetime, timezone

payload = {
  "schema_id": "p24_reconstruction_input_index_v1",
  "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
  "roots": {
    "p22_adapt3_root": "${P22_ADAPT3_ROOT}",
    "p22_adapt50_root": "${P22_ADAPT50_ROOT}",
    "p23_root": "${P23_ROOT}",
    "p23_adapt3_root": "${A3_ENV_ROOT}",
    "p23_adapt50_root": "${A50_ENV_ROOT}",
  },
  "row_ids": {
    "adapt3": "${ROW_ID_ADAPT3}",
    "adapt50": "${ROW_ID_ADAPT50}",
  },
  "inputs": {
    "adapt3": {
      "taxonomy_rows": "${A3_TAX_ROWS}",
      "primitive_rows": "${A3_PRIM_ROWS}",
      "reinforcement_rows": "${A3_REINF_ROWS}",
      "reinforcement_regime_summary": "${A3_REINF_SUM}",
      "activation_evidence_rows": "${A3_ACT_ROWS}",
      "persistence_summary": "${A3_PERSIST_SUM}",
      "daughter_localization_summary": "${A3_DAUGHTER_SUM}",
      "startup_packet": "${A3_STARTUP_PACKET}",
    },
    "adapt50": {
      "taxonomy_rows": "${A50_TAX_ROWS}",
      "primitive_rows": "${A50_PRIM_ROWS}",
      "reinforcement_rows": "${A50_REINF_ROWS}",
      "reinforcement_regime_summary": "${A50_REINF_SUM}",
      "activation_evidence_rows": "${A50_ACT_ROWS}",
      "persistence_summary": "${A50_PERSIST_SUM}",
      "daughter_localization_summary": "${A50_DAUGHTER_SUM}",
      "startup_packet": "${A50_STARTUP_PACKET}",
    }
  }
}
with open("${INPUT_INDEX_REPORT}", "w", encoding="utf-8") as f:
  json.dump(payload, f, indent=2, sort_keys=False)
  f.write("\n")
PY
}

run_stage_command_smoke() {
  local _root="$1"

  # Shell syntax checks for sweep launchers.
  bash -n experiments/scripts/p24f_a2_run_prepare_sweep.sh
  bash -n experiments/scripts/p24f_c_run_prepare_sweep.sh
  bash -n experiments/scripts/p24f_c_run_execute_sweep.sh

  # Python CLI contract checks (no experiments launched).
  "$PYTHON_BIN" experiments/scripts/run_p24_governed_campaign.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24_build_startup_packet_from_roots.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24_startup_replay_helper.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24_verdict_rederivation_check.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24_log_lint.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24_last_mile_audit.py --help >/dev/null

  "$PYTHON_BIN" experiments/scripts/p24f_b1_build_integrated_gate_read.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24f_b1_build_18_18_internal_dynamics_synthesis.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24f_d_build_d0_tuple_ledger.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24f_d_build_readback_influence_atlas.py --help >/dev/null

  "$PYTHON_BIN" experiments/scripts/p24f_predictive_build_feature_dataset.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24f_predictive_train_execute_behavior_predictor.py --help >/dev/null
  "$PYTHON_BIN" experiments/scripts/p24f_predictive_train_organism_lead_scorer.py --help >/dev/null
}

run_stage_command_plan() {
  local _root="$1"
  require_path "$INPUT_INDEX_REPORT"

  cat > "$COMMAND_PLAN_SH" <<EOF
#!/usr/bin/env bash
set -euo pipefail

# Generated by run_p24_reconstruction_from_scratch.sh (smoke-only planning stage).
# This plan is explicit-path and fresh-root oriented; execute selectively when budget is available.

PYTHON_BIN="${PYTHON_BIN}"
OUT_ROOT="${OUT_ROOT}"
RUN_ID="${RUN_ID}"

# Governed campaign replay: adapt3
"\${PYTHON_BIN}" experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id "${CAMPAIGN_ID_PREFIX}-${RUN_ID}-adapt3" \
  --out-root "\${OUT_ROOT}/campaign-adapt3" \
  --mode campaign \
  --target-stage-depth F \
  --startup-packet-path "${A3_STARTUP_PACKET}" \
  --row-id "${ROW_ID_ADAPT3}" \
  --taxonomy-rows-path "${A3_TAX_ROWS}" \
  --primitive-rows-path "${A3_PRIM_ROWS}" \
  --reinforcement-rows-path "${A3_REINF_ROWS}" \
  --reinforcement-regime-summary-path "${A3_REINF_SUM}" \
  --activation-evidence-rows-path "${A3_ACT_ROWS}" \
  --persistence-summary-path "${A3_PERSIST_SUM}" \
  --daughter-localization-summary-path "${A3_DAUGHTER_SUM}"

# Governed campaign replay: adapt50
"\${PYTHON_BIN}" experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id "${CAMPAIGN_ID_PREFIX}-${RUN_ID}-adapt50" \
  --out-root "\${OUT_ROOT}/campaign-adapt50" \
  --mode campaign \
  --target-stage-depth F \
  --startup-packet-path "${A50_STARTUP_PACKET}" \
  --row-id "${ROW_ID_ADAPT50}" \
  --taxonomy-rows-path "${A50_TAX_ROWS}" \
  --primitive-rows-path "${A50_PRIM_ROWS}" \
  --reinforcement-rows-path "${A50_REINF_ROWS}" \
  --reinforcement-regime-summary-path "${A50_REINF_SUM}" \
  --activation-evidence-rows-path "${A50_ACT_ROWS}" \
  --persistence-summary-path "${A50_PERSIST_SUM}" \
  --daughter-localization-summary-path "${A50_DAUGHTER_SUM}"

# Minimum 24F + 24G replay surfaces (explicit commands to run later):
# bash experiments/scripts/p24f_a2_run_prepare_sweep.sh YYYY-MM-DD
# bash experiments/scripts/p24f_c_run_prepare_sweep.sh YYYY-MM-DD
# bash experiments/scripts/p24f_c_run_execute_sweep.sh YYYY-MM-DD
# "\${PYTHON_BIN}" experiments/scripts/p24f_b1_build_integrated_gate_read.py ...
# "\${PYTHON_BIN}" experiments/scripts/p24f_b1_build_18_18_internal_dynamics_synthesis.py ...
# "\${PYTHON_BIN}" experiments/scripts/p24f_d_build_d0_tuple_ledger.py ...
# "\${PYTHON_BIN}" experiments/scripts/p24f_d_build_readback_influence_atlas.py ...
# "\${PYTHON_BIN}" experiments/scripts/p24f_predictive_build_feature_dataset.py ...
# "\${PYTHON_BIN}" experiments/scripts/p24f_predictive_train_execute_behavior_predictor.py ...
# "\${PYTHON_BIN}" experiments/scripts/p24f_predictive_train_organism_lead_scorer.py ...
EOF
  chmod +x "$COMMAND_PLAN_SH"

  python3 - "$COMMAND_PLAN_JSON" <<PY
import json
from datetime import datetime, timezone

payload = {
  "schema_id": "p24_reconstruction_command_plan_v1",
  "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
  "smoke_only": True,
  "commands": {
    "campaign_adapt3": [
      "${PYTHON_BIN}", "experiments/scripts/run_p24_governed_campaign.py",
      "--campaign-id", "${CAMPAIGN_ID_PREFIX}-${RUN_ID}-adapt3",
      "--out-root", "${OUT_ROOT}/campaign-adapt3",
      "--mode", "campaign",
      "--target-stage-depth", "F",
      "--startup-packet-path", "${A3_STARTUP_PACKET}",
      "--row-id", "${ROW_ID_ADAPT3}",
      "--taxonomy-rows-path", "${A3_TAX_ROWS}",
      "--primitive-rows-path", "${A3_PRIM_ROWS}",
      "--reinforcement-rows-path", "${A3_REINF_ROWS}",
      "--reinforcement-regime-summary-path", "${A3_REINF_SUM}",
      "--activation-evidence-rows-path", "${A3_ACT_ROWS}",
      "--persistence-summary-path", "${A3_PERSIST_SUM}",
      "--daughter-localization-summary-path", "${A3_DAUGHTER_SUM}",
    ],
    "campaign_adapt50": [
      "${PYTHON_BIN}", "experiments/scripts/run_p24_governed_campaign.py",
      "--campaign-id", "${CAMPAIGN_ID_PREFIX}-${RUN_ID}-adapt50",
      "--out-root", "${OUT_ROOT}/campaign-adapt50",
      "--mode", "campaign",
      "--target-stage-depth", "F",
      "--startup-packet-path", "${A50_STARTUP_PACKET}",
      "--row-id", "${ROW_ID_ADAPT50}",
      "--taxonomy-rows-path", "${A50_TAX_ROWS}",
      "--primitive-rows-path", "${A50_PRIM_ROWS}",
      "--reinforcement-rows-path", "${A50_REINF_ROWS}",
      "--reinforcement-regime-summary-path", "${A50_REINF_SUM}",
      "--activation-evidence-rows-path", "${A50_ACT_ROWS}",
      "--persistence-summary-path", "${A50_PERSIST_SUM}",
      "--daughter-localization-summary-path", "${A50_DAUGHTER_SUM}",
    ],
  },
  "plan_shell_path": "${COMMAND_PLAN_SH}",
  "input_index_path": "${INPUT_INDEX_REPORT}",
}
with open("${COMMAND_PLAN_JSON}", "w", encoding="utf-8") as f:
  json.dump(payload, f, indent=2, sort_keys=False)
  f.write("\n")
PY

  require_path "$COMMAND_PLAN_JSON"
  require_path "$COMMAND_PLAN_SH"
}

run_stage_bundle "startup-build" "${OUT_ROOT}/stages/startup-build" run_stage_startup_build
run_stage_bundle "startup-parity" "${OUT_ROOT}/stages/startup-parity" run_stage_startup_parity
run_stage_bundle "input-validation" "${OUT_ROOT}/stages/input-validation" run_stage_input_validation
run_stage_bundle "command-smoke" "${OUT_ROOT}/stages/command-smoke" run_stage_command_smoke
run_stage_bundle "command-plan" "${OUT_ROOT}/stages/command-plan" run_stage_command_plan

recon_write_summary "$STATE_FILE" "$SUMMARY_FILE"
recon_info "reconstruction smoke complete"
recon_info "state: ${STATE_FILE}"
recon_info "summary: ${SUMMARY_FILE}"
recon_info "command plan: ${COMMAND_PLAN_JSON}"
