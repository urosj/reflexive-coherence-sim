#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=experiments/scripts/_reconstruction_common.sh
source "${SCRIPT_DIR}/_reconstruction_common.sh"

REPO_ROOT="$(recon_repo_root)"
cd "$REPO_ROOT"

PYTHON_BIN=""
CUDA_DEVICES=""
RUN_ID="$(date +%Y%m%d-%H%M%S)"
OUT_ROOT=""
FROM_STAGE="e001-contract"
TO_STAGE="e018"
RESUME_MANIFEST=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --python-bin)
      PYTHON_BIN="$2"; shift 2 ;;
    --cuda-devices)
      CUDA_DEVICES="$2"; shift 2 ;;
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
    -h|--help)
      cat <<'EOF'
usage: run_p21e_reconstruction_from_scratch.sh [options]

Options:
  --python-bin PATH
  --cuda-devices CSV            e.g. 0,1,2,3
  --run-id ID                   default: UTC timestamp
  --out-root PATH               default: outputs/p21e/reconstruction-${run_id}
  --from-stage STAGE            default: e001-contract
  --to-stage STAGE              default: e018
  --resume-manifest PATH        reconstruction_state.jsonl from prior run

Stage order:
  e001-contract, e001-baseline, e001-determinism, e002, e003, e004,
  e005, e006, e007, e008, e009, e010, s84, e012, e013,
  e014-phasea, e014-phaseb, e015, e016, e017, e018
EOF
      exit 0 ;;
    *)
      recon_die "unknown arg: $1" ;;
  esac
done

if [[ -z "$OUT_ROOT" ]]; then
  OUT_ROOT="outputs/p21e/reconstruction-${RUN_ID}"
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

STAGES=(
  e001-contract
  e001-baseline
  e001-determinism
  e002
  e003
  e004
  e005
  e006
  e007
  e008
  e009
  e010
  s84
  e012
  e013
  e014-phasea
  e014-phaseb
  e015
  e016
  e017
  e018
)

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

if [[ -n "$CUDA_DEVICES" ]]; then
  export CUDA_VISIBLE_DEVICES="$CUDA_DEVICES"
fi

E001_CONTRACT_ROOT="${OUT_ROOT}/e001-contract"
E001_BASELINE_R1_ROOT="${OUT_ROOT}/e001-baseline-r1"
E001_BASELINE_R2_ROOT="${OUT_ROOT}/e001-baseline-r2"
E001_DETERMINISM_ROOT="${OUT_ROOT}/e001-determinism"
E002_ROOT="${OUT_ROOT}/e002-cell1-grid"
E003_ROOT="${OUT_ROOT}/e003-cell4-grid"
E004_ROOT="${OUT_ROOT}/e004-crosscell-matrix-triage"
E005_ROOT="${OUT_ROOT}/e005-stageb-promoted-dossiers"
E006_ROOT="${OUT_ROOT}/e006-stageb-replay-determinism"
E007_ROOT="${OUT_ROOT}/e007-stagec-sweep2"
E008_ROOT="${OUT_ROOT}/e008-stagec-sweep3"
E009_ROOT="${OUT_ROOT}/e009-candidate-regime-report"
E010_ROOT="${OUT_ROOT}/e010-unresolved-replay-gate"
S84_ROOT="${OUT_ROOT}/s84-video-examples"
E012_ROOT="${OUT_ROOT}/e012-interface-sheet"
E013_ROOT="${OUT_ROOT}/e013-routeb-interface-addendum"
E014_PHASEA_ROOT="${OUT_ROOT}/e014-phasea-schema-lock"
E014_PHASEB_ROOT="${OUT_ROOT}/e014-phaseb-anchor-packets"
E015_ROOT="${OUT_ROOT}/e015-interpretation-audit"
E016_ROOT="${OUT_ROOT}/e016-reasoncode-directionality"
E017_ROOT="${OUT_ROOT}/e017-shadow-semantic-partition"
E018_ROOT="${OUT_ROOT}/e018-shadow-adjudication"

stage_enabled() {
  local s="$1"
  local idx
  idx="$(stage_index "$s")" || return 1
  (( idx >= FROM_IDX && idx <= TO_IDX ))
}

run_stage() {
  local stage="$1"
  local root="$2"
  shift 2

  if ! stage_enabled "$stage"; then
    return 0
  fi

  if recon_stage_completed "$STATE_FILE" "$stage"; then
    recon_info "skip completed stage: $stage"
    return 0
  fi

  if [[ -n "$root" ]]; then
    recon_assert_immutable_root "$root"
  fi

  recon_info "start stage: $stage"
  recon_log_event "$STATE_FILE" "$stage" "started" "$root" "running"
  if "$@"; then
    recon_log_event "$STATE_FILE" "$stage" "completed" "$root" "ok"
    recon_info "completed stage: $stage"
  else
    recon_log_event "$STATE_FILE" "$stage" "failed" "$root" "command_failed"
    recon_write_summary "$STATE_FILE" "$SUMMARY_FILE"
    recon_die "stage failed: $stage"
  fi
}

run_stage "e001-contract" "$E001_CONTRACT_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i0_contract_lock_builder.py \
  --out-root "$E001_CONTRACT_ROOT"

if stage_enabled "e001-baseline" && ! recon_stage_completed "$STATE_FILE" "e001-baseline"; then
  recon_assert_immutable_root "$E001_BASELINE_R1_ROOT"
  recon_assert_immutable_root "$E001_BASELINE_R2_ROOT"
  recon_info "start stage: e001-baseline"
  recon_log_event "$STATE_FILE" "e001-baseline" "started" "${E001_BASELINE_R1_ROOT},${E001_BASELINE_R2_ROOT}" "running"
  cmd=(
    "$PYTHON_BIN" experiments/scripts/p21e_i1_baseline_envelope_runner.py
    --out-root-r1 "$E001_BASELINE_R1_ROOT"
    --out-root-r2 "$E001_BASELINE_R2_ROOT"
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    cmd+=(--cuda-devices "$CUDA_DEVICES")
  fi
  if "${cmd[@]}"; then
    recon_log_event "$STATE_FILE" "e001-baseline" "completed" "${E001_BASELINE_R1_ROOT},${E001_BASELINE_R2_ROOT}" "ok"
    recon_info "completed stage: e001-baseline"
  else
    recon_log_event "$STATE_FILE" "e001-baseline" "failed" "${E001_BASELINE_R1_ROOT},${E001_BASELINE_R2_ROOT}" "command_failed"
    recon_write_summary "$STATE_FILE" "$SUMMARY_FILE"
    recon_die "stage failed: e001-baseline"
  fi
fi

run_stage "e001-determinism" "$E001_DETERMINISM_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i1_determinism_audit_runner.py \
  --r1-root "$E001_BASELINE_R1_ROOT" \
  --r2-root "$E001_BASELINE_R2_ROOT" \
  --projection-contract "$E001_CONTRACT_ROOT/reports/p21e_deterministic_projection_contract_v1.json" \
  --out-root "$E001_DETERMINISM_ROOT"

CMD_E002=(
  "$PYTHON_BIN" experiments/scripts/p21e_stagea_grid_runner.py
  --cell cell1
  --baseline-root "$E001_BASELINE_R1_ROOT"
  --out-root "$E002_ROOT"
)
if [[ -n "$CUDA_DEVICES" ]]; then
  CMD_E002+=(--cuda-devices "$CUDA_DEVICES")
fi
run_stage "e002" "$E002_ROOT" "${CMD_E002[@]}"

CMD_E003=(
  "$PYTHON_BIN" experiments/scripts/p21e_stagea_grid_runner.py
  --cell cell4
  --baseline-root "$E001_BASELINE_R1_ROOT"
  --out-root "$E003_ROOT"
)
if [[ -n "$CUDA_DEVICES" ]]; then
  CMD_E003+=(--cuda-devices "$CUDA_DEVICES")
fi
run_stage "e003" "$E003_ROOT" "${CMD_E003[@]}"

run_stage "e004" "$E004_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i4_matrix_triage_builder.py \
  --cell1-root "$E002_ROOT" \
  --cell4-root "$E003_ROOT" \
  --out-root "$E004_ROOT"

run_stage "e005" "$E005_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i5_stageb_dossier_builder.py \
  --e004-root "$E004_ROOT" \
  --cell1-root "$E002_ROOT" \
  --cell4-root "$E003_ROOT" \
  --out-root "$E005_ROOT"

CMD_E006=(
  "$PYTHON_BIN" experiments/scripts/p21e_i6_replay_determinism_runner.py
  --e005-root "$E005_ROOT"
  --out-root "$E006_ROOT"
)
if [[ -n "$CUDA_DEVICES" ]]; then
  CMD_E006+=(--cuda-devices "$CUDA_DEVICES")
fi
run_stage "e006" "$E006_ROOT" "${CMD_E006[@]}"

CMD_E007=(
  "$PYTHON_BIN" experiments/scripts/p21e_i7_stagec_sweep2_runner.py
  --e006-root "$E006_ROOT"
  --out-root "$E007_ROOT"
)
if [[ -n "$CUDA_DEVICES" ]]; then
  CMD_E007+=(--cuda-devices "$CUDA_DEVICES")
fi
run_stage "e007" "$E007_ROOT" "${CMD_E007[@]}"

CMD_E008=(
  "$PYTHON_BIN" experiments/scripts/p21e_i8_stagec_sweep3_runner.py
  --e006-root "$E006_ROOT"
  --out-root "$E008_ROOT"
)
if [[ -n "$CUDA_DEVICES" ]]; then
  CMD_E008+=(--cuda-devices "$CUDA_DEVICES")
fi
run_stage "e008" "$E008_ROOT" "${CMD_E008[@]}"

run_stage "e009" "$E009_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i9_candidate_regime_report_runner.py \
  --e004-root "$E004_ROOT" \
  --e005-root "$E005_ROOT" \
  --e006-root "$E006_ROOT" \
  --e008-root "$E008_ROOT" \
  --out-root "$E009_ROOT"

CMD_E010=(
  "$PYTHON_BIN" experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py
  --e009-root "$E009_ROOT"
  --out-root "$E010_ROOT"
)
if [[ -n "$CUDA_DEVICES" ]]; then
  CMD_E010+=(--cuda-devices "$CUDA_DEVICES")
fi
run_stage "e010" "$E010_ROOT" "${CMD_E010[@]}"

CMD_S84=(
  "$PYTHON_BIN" experiments/scripts/p21e_i10_video_examples_runner.py
  --out-root "$S84_ROOT"
)
if [[ -n "$CUDA_DEVICES" ]]; then
  CMD_S84+=(--cuda-devices "$CUDA_DEVICES")
fi
run_stage "s84" "$S84_ROOT" "${CMD_S84[@]}"

run_stage "e012" "$E012_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i10_interface_sheet_builder.py \
  --source-root "$S84_ROOT" \
  --out-root "$E012_ROOT"

run_stage "e013" "$E013_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i10_routeb_interface_addendum_builder.py \
  --e010-root "$E010_ROOT" \
  --e012-root "$E012_ROOT" \
  --video-root "$S84_ROOT" \
  --out-root "$E013_ROOT"

run_stage "e014-phasea" "$E014_PHASEA_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i11_phasea_definition_builder.py \
  --source-root "$S84_ROOT" \
  --out-root "$E014_PHASEA_ROOT"

CMD_E014B=(
  "$PYTHON_BIN" experiments/scripts/p21e_i11_phaseb_anchor_runner.py
  --out-root "$E014_PHASEB_ROOT"
)
if [[ -n "$CUDA_DEVICES" ]]; then
  CMD_E014B+=(--cuda-devices "$CUDA_DEVICES")
fi
run_stage "e014-phaseb" "$E014_PHASEB_ROOT" "${CMD_E014B[@]}"

run_stage "e015" "$E015_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i11_e015_interpretation_builder.py \
  --source-root "$E014_PHASEB_ROOT" \
  --out-root "$E015_ROOT"

run_stage "e016" "$E016_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i16_reasoncode_directionality_builder.py \
  --e014-root "$E014_PHASEB_ROOT" \
  --e015-root "$E015_ROOT" \
  --out-root "$E016_ROOT"

run_stage "e017" "$E017_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py \
  --e015-root "$E015_ROOT" \
  --e016-root "$E016_ROOT" \
  --out-root "$E017_ROOT"

run_stage "e018" "$E018_ROOT" \
  "$PYTHON_BIN" experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py \
  --e017-root "$E017_ROOT" \
  --e010-root "$E010_ROOT" \
  --out-root "$E018_ROOT"

recon_write_summary "$STATE_FILE" "$SUMMARY_FILE"
recon_info "reconstruction flow complete"
recon_info "state: $STATE_FILE"
recon_info "summary: $SUMMARY_FILE"
