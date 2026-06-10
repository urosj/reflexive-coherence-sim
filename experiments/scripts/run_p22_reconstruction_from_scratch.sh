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
FROM_STAGE="f"
TO_STAGE="j"
RESUME_MANIFEST=""
PHASEC_ROOT="outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1"
I18_ROOT="outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1"
J_HEADLESS_STEPS="700"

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
    --phasec-root)
      PHASEC_ROOT="$2"; shift 2 ;;
    --i18-root)
      I18_ROOT="$2"; shift 2 ;;
    --j-headless-steps)
      J_HEADLESS_STEPS="$2"; shift 2 ;;
    -h|--help)
      cat <<'EOF'
usage: run_p22_reconstruction_from_scratch.sh [options]

Options:
  --python-bin PATH
  --cuda-devices CSV            e.g. 0,1,2,3
  --run-id ID                   default: UTC timestamp
  --out-root PATH               default: outputs/p22/reconstruction-${run_id}
  --from-stage STAGE            default: f
  --to-stage STAGE              default: j
  --resume-manifest PATH        reconstruction_state.jsonl from prior run
  --phasec-root PATH            required only if running stage e
  --i18-root PATH               required only if running stage e
  --j-headless-steps N          default: 700

Stage order:
  e, f, g, h, i, j

Notes:
  - default flow starts at stage f because stage e depends on prior Phase-C/I18 roots.
  - all stages write fresh immutable roots under --out-root.
EOF
      exit 0 ;;
    *)
      recon_die "unknown arg: $1" ;;
  esac
done

if [[ -z "$OUT_ROOT" ]]; then
  if [[ -n "$RESUME_MANIFEST" ]]; then
    OUT_ROOT="$(cd "$(dirname "$RESUME_MANIFEST")" && pwd)"
  else
    OUT_ROOT="outputs/p22/reconstruction-${RUN_ID}"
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

STAGES=(e f g h i j)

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

assert_summary_all_pass() {
  local summary_path="$1"
  local label="$2"
  [[ -f "$summary_path" ]] || recon_die "missing summary for ${label}: $summary_path"
  python3 - "$summary_path" "$label" <<'PY'
import json
import sys

summary_path, label = sys.argv[1:]
with open(summary_path, "r", encoding="utf-8") as f:
    payload = json.load(f)

checks = payload.get("checks") if isinstance(payload, dict) else None
checks_all = None
if isinstance(checks, dict):
    checks_all = checks.get("all_pass")
top_all = payload.get("all_pass") if isinstance(payload, dict) else None

if checks_all is True or top_all is True:
    raise SystemExit(0)
print(f"[reconstruction][error] {label} summary not all-pass: {summary_path}", file=sys.stderr)
print(json.dumps({"checks.all_pass": checks_all, "all_pass": top_all}, sort_keys=True), file=sys.stderr)
raise SystemExit(1)
PY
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

run_stage_e() {
  local stage_root="$1"
  local e0_root="${stage_root}/e0-policy-lock"
  local e1_root="${stage_root}/e1-event-pilot"
  local e2_root="${stage_root}/e2-cuda-parity"
  local e3_root="${stage_root}/e3-final-closure"

  "$PYTHON_BIN" experiments/scripts/p22_e0_appendix_c_event_policy_lock.py \
    --out-root "$e0_root"

  "$PYTHON_BIN" experiments/scripts/p22_appendix_e_event_pilot_runner.py \
    --out-root "$e1_root" \
    --phasec-root "$PHASEC_ROOT" \
    --i18-root "$I18_ROOT"

  local cmd_e2=(
    "$PYTHON_BIN" experiments/scripts/p22_e0_cuda_event_parity_runner.py
    --out-root "$e2_root"
    --i18-root "$I18_ROOT"
    --expected-root "$e1_root"
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    cmd_e2+=(--cuda-devices "$CUDA_DEVICES")
  fi
  "${cmd_e2[@]}"

  "$PYTHON_BIN" experiments/scripts/p22_appendix_ea_final_closure_runner.py \
    --out-root "$e3_root" \
    --source-rows "$e2_root/reports/p22_e0_cuda_event_parity_rows_v1.json" \
    --expected-rows "$e1_root/reports/p22_appendix_e_event_pilot_rows_v1.json"
}

run_stage_f() {
  local stage_root="$1"
  local f0_root="${stage_root}/f0-semantic-layering-lock"
  local f1_root="${stage_root}/f1-action-policy-lock"
  local f2_root="${stage_root}/f2-strict-gate"
  local f3_root="${stage_root}/f3-preview-runner"
  local f4_root="${stage_root}/f4-packet-reducer-lock"
  local f5_root="${stage_root}/f5-invariance"

  "$PYTHON_BIN" experiments/scripts/p22_f0_semantic_layering_lock.py \
    --out-root "$f0_root"

  "$PYTHON_BIN" experiments/scripts/p22_f0_appendix_c_action_policy_lock.py \
    --out-root "$f1_root"

  "$PYTHON_BIN" experiments/scripts/p22_w1_strict_gate_validation.py \
    --out-root "$f2_root"

  local cmd_f3=(
    "$PYTHON_BIN" experiments/scripts/p22_appendix_f_preview_runner.py
    --out-root "$f3_root"
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    cmd_f3+=(--cuda-devices "$CUDA_DEVICES")
  fi
  "${cmd_f3[@]}"

  "$PYTHON_BIN" experiments/scripts/p22_f0_appendix_c_action_packet_reducer_lock.py \
    --out-root "$f4_root" \
    --w2-root "$f3_root"

  local cmd_f5=(
    "$PYTHON_BIN" experiments/scripts/p22_appendix_f_w3_invariance_runner.py
    --out-root "$f5_root"
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    cmd_f5+=(--cuda-devices "$CUDA_DEVICES")
  fi
  "${cmd_f5[@]}"
}

run_stage_g() {
  local stage_root="$1"
  local g0_root="${stage_root}/g0-boundary-lock"
  local g1_root="${stage_root}/g1-action-policy-lock"
  local g2_root="${stage_root}/g2-runtime-wiring"
  local g3_root="${stage_root}/g3-strict-seedable-gate"
  local g4_root="${stage_root}/g4-observer-dual-track"
  local g5_root="${stage_root}/g5-mechanical-boundedness"
  local g6_root="${stage_root}/g6-closure"

  "$PYTHON_BIN" experiments/scripts/p22_g0_semantic_boundary_lock.py \
    --out-root "$g0_root"

  "$PYTHON_BIN" experiments/scripts/p22_g0_appendix_c_action_policy_lock.py \
    --out-root "$g1_root"

  "$PYTHON_BIN" experiments/scripts/p22_g1_runtime_wiring_validation.py \
    --out-root "$g2_root"
  assert_summary_all_pass \
    "$g2_root/reports/p22_g1_runtime_wiring_validation_summary_v1.json" \
    "g2-runtime-wiring"

  "$PYTHON_BIN" experiments/scripts/p22_g2_strict_seedable_gate_validation.py \
    --out-root "$g3_root"
  assert_summary_all_pass \
    "$g3_root/reports/p22_g2_strict_seedable_gate_validation_summary_v1.json" \
    "g3-strict-seedable-gate"

  "$PYTHON_BIN" experiments/scripts/p22_g3_observer_dual_track_validation.py \
    --out-root "$g4_root"
  assert_summary_all_pass \
    "$g4_root/reports/p22_g3_observer_dual_track_validation_summary_v1.json" \
    "g4-observer-dual-track"

  local cmd_g5=(
    "$PYTHON_BIN" experiments/scripts/p22_g4_mechanical_boundedness_validation.py
    --out-root "$g5_root"
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    cmd_g5+=(--cuda-devices "$CUDA_DEVICES")
  fi
  "${cmd_g5[@]}"

  "$PYTHON_BIN" experiments/scripts/p22_g5_appendix_ga_closure_runner.py \
    --g3-root "$g4_root" \
    --g4-root "$g5_root" \
    --out-root "$g6_root"
}

run_stage_h() {
  local stage_root="$1"
  local h0_root="${stage_root}/h0-boundary-lock"
  local h1_root="${stage_root}/h1-policy-lock"
  local h2_root="${stage_root}/h2-runtime-wiring"
  local h3_root="${stage_root}/h3-strict-dual-track"
  local h4_cell4_r1_root="${stage_root}/h4-cell4-r1"
  local h4_cell4_r2_root="${stage_root}/h4-cell4-r2"
  local h4_cell1_r1_root="${stage_root}/h4-cell1-r1"
  local h4_cell1_r2_root="${stage_root}/h4-cell1-r2"
  local h4_closure_root="${stage_root}/h4-closure"
  local h4_det_root="${stage_root}/h4-determinism-boundedness"
  local h5_root="${stage_root}/h5-closure"

  "$PYTHON_BIN" experiments/scripts/p22_h0_split_era_instrumentation_boundary_lock.py \
    --out-root "$h0_root"

  "$PYTHON_BIN" experiments/scripts/p22_h1_instrumentation_policy_lock.py \
    --out-root "$h1_root"

  "$PYTHON_BIN" experiments/scripts/p22_h2_runtime_wiring_validation.py \
    --out-root "$h2_root"

  local cmd_h3=(
    "$PYTHON_BIN" experiments/scripts/p22_h3_strict_dual_track_validation.py
    --out-root "$h3_root"
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    cmd_h3+=(--cuda-devices "$CUDA_DEVICES")
  fi
  "${cmd_h3[@]}"

  local h4_common=(
    "$PYTHON_BIN" experiments/scripts/p22_h4_semantic_reinterpretation_runner.py
    --cadences 5,10
    --headless-steps 700
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    h4_common+=(--cuda-devices "$CUDA_DEVICES")
  fi

  "${h4_common[@]}" --packet-id "fs0p10-tb0p50-ss0p08-sl0p50::cell4" --out-root "$h4_cell4_r1_root"
  "${h4_common[@]}" --packet-id "fs0p10-tb0p50-ss0p08-sl0p50::cell4" --out-root "$h4_cell4_r2_root"
  "${h4_common[@]}" --packet-id "fs0p00-tb0p50-ss0p08-sl0p35::cell1" --out-root "$h4_cell1_r1_root"
  "${h4_common[@]}" --packet-id "fs0p00-tb0p50-ss0p08-sl0p35::cell1" --out-root "$h4_cell1_r2_root"

  "$PYTHON_BIN" experiments/scripts/p22_h4_semantic_reinterpretation_closure.py \
    --h3-root "$h3_root" \
    --h4-cell4-root "$h4_cell4_r1_root" \
    --h4-cell1-root "$h4_cell1_r1_root" \
    --out-root "$h4_closure_root"

  "$PYTHON_BIN" experiments/scripts/p22_h4_determinism_boundedness_runner.py \
    --h2-root "$h2_root" \
    --r1-cell4-root "$h4_cell4_r1_root" \
    --r2-cell4-root "$h4_cell4_r2_root" \
    --r1-cell1-root "$h4_cell1_r1_root" \
    --r2-cell1-root "$h4_cell1_r2_root" \
    --out-root "$h4_det_root"

  "$PYTHON_BIN" experiments/scripts/p22_h5_appendix_ha_closure_runner.py \
    --h0-root "$h0_root" \
    --h1-root "$h1_root" \
    --h2-root "$h2_root" \
    --h3-root "$h3_root" \
    --h4-root "$h4_closure_root" \
    --h4-cell1-root "$h4_cell1_r1_root" \
    --h4-cell4-root "$h4_cell4_r1_root" \
    --h4-det-root "$h4_det_root" \
    --out-root "$h5_root"
}

run_stage_i() {
  local stage_root="$1"
  local i0_root="${stage_root}/i0-boundary-lock"
  local i1_root="${stage_root}/i1-policy-lock"
  local i2_root="${stage_root}/i2-runtime-wiring"
  local i3_root="${stage_root}/i3-prepare-only-validation"
  local i4_root="${stage_root}/i4-bounded-execution"
  local i5_root="${stage_root}/i5-continuity-boundedness"
  local i6_root="${stage_root}/i6-post-exec-observer"
  local i7_root="${stage_root}/i7-long-horizon"

  "$PYTHON_BIN" experiments/scripts/p22_i0_true_split_boundary_lock.py \
    --out-root "$i0_root"

  "$PYTHON_BIN" experiments/scripts/p22_i1_split_execution_policy_lock.py \
    --out-root "$i1_root"

  "$PYTHON_BIN" experiments/scripts/p22_i2_runtime_wiring_validation.py \
    --out-root "$i2_root"
  assert_summary_all_pass \
    "$i2_root/reports/p22_i2_runtime_wiring_validation_summary_v1.json" \
    "i2-runtime-wiring"

  "$PYTHON_BIN" experiments/scripts/p22_i3_prepare_only_execution_validation.py \
    --out-root "$i3_root"

  "$PYTHON_BIN" experiments/scripts/p22_i4_bounded_execution_runner.py \
    --out-root "$i4_root"

  "$PYTHON_BIN" experiments/scripts/p22_i5_continuity_boundedness_checks.py \
    --out-root "$i5_root"

  "$PYTHON_BIN" experiments/scripts/p22_i6_post_execution_observer_validation.py \
    --out-root "$i6_root"

  local cmd_i7=(
    "$PYTHON_BIN" experiments/scripts/p22_i7_authoritative_execution_long_horizon.py
    --out-root "$i7_root"
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    cmd_i7+=(--gpu-ids "$CUDA_DEVICES")
  fi
  "${cmd_i7[@]}"
}

run_stage_j() {
  local stage_root="$1"
  local j0_root="${stage_root}/j0-boundary-lock"
  local j1_root="${stage_root}/j1-policy-lock"
  local j2_root="${stage_root}/j2-runtime-wiring"
  local j3_root="${stage_root}/j3-core-coupling"
  local j4_root="${stage_root}/j4-sampled-vs-persistent"
  local j5_root="${stage_root}/j5-bounded-feedback"
  local j6_root="${stage_root}/j6-post-feedback-divergence"
  local j7_root="${stage_root}/j7-conservation-observer"
  local j8_root="${stage_root}/j8-identity-impact"

  "$PYTHON_BIN" experiments/scripts/p22_j0_split_feedback_geometry_boundary_lock.py \
    --out-root "$j0_root"

  "$PYTHON_BIN" experiments/scripts/p22_j1_split_feedback_execution_policy_lock.py \
    --out-root "$j1_root"

  "$PYTHON_BIN" experiments/scripts/p22_j2_runtime_wiring_validation.py \
    --out-root "$j2_root"

  "$PYTHON_BIN" experiments/scripts/p22_j3_core_coupling_validation.py \
    --out-root "$j3_root"

  "$PYTHON_BIN" experiments/scripts/p22_j4_sampled_certification_persistent_state_validation.py \
    --out-root "$j4_root"

  local cmd_j5=(
    "$PYTHON_BIN" experiments/scripts/p22_j5_bounded_feedback_execution_runner.py
    --out-root "$j5_root"
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    cmd_j5+=(--cuda-devices "$CUDA_DEVICES")
  fi
  "${cmd_j5[@]}"

  "$PYTHON_BIN" experiments/scripts/p22_j6_post_feedback_divergence_validation.py \
    --out-root "$j6_root"

  local cmd_j7=(
    "$PYTHON_BIN" experiments/scripts/p22_j7_conservation_observer_closure_runner.py
    --out-root "$j7_root"
    --headless-steps "$J_HEADLESS_STEPS"
  )
  if [[ -n "$CUDA_DEVICES" ]]; then
    cmd_j7+=(--cuda-devices "$CUDA_DEVICES")
  fi
  "${cmd_j7[@]}"

  "$PYTHON_BIN" experiments/scripts/p22_j_identity_impact_analysis.py \
    --j7-summary "$j7_root/reports/p22_j7_conservation_observer_closure_summary_v1.json" \
    --out-root "$j8_root"
}

run_stage_bundle "e" "${OUT_ROOT}/e" run_stage_e
run_stage_bundle "f" "${OUT_ROOT}/f" run_stage_f
run_stage_bundle "g" "${OUT_ROOT}/g" run_stage_g
run_stage_bundle "h" "${OUT_ROOT}/h" run_stage_h
run_stage_bundle "i" "${OUT_ROOT}/i" run_stage_i
run_stage_bundle "j" "${OUT_ROOT}/j" run_stage_j

recon_write_summary "$STATE_FILE" "$SUMMARY_FILE"
recon_info "reconstruction flow complete"
recon_info "state: $STATE_FILE"
recon_info "summary: $SUMMARY_FILE"
