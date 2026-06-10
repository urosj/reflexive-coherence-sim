#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

CELL1_ROOT="outputs/p22/S124-e071-i17-appendixje-j3-video-cell1-initfield-homeostat-off-2026-03-23-r1"
CELL4_ROOT="outputs/p22/S125-e072-i17-appendixje-j3-video-cell4-initfield-homeostat-off-2026-03-23-r1"

run_cell() {
  local root="$1"
  local cell="$2"
  local packet="$3"
  local init_field="$4"
  local slope="$5"
  local force_scale="$6"
  local gpu_p="$7"
  local gpu_r1="$8"
  local gpu_r2="$9"

  echo "[$cell] root=$root"
  mkdir -p "$root/prepare" "$root/execute-r1" "$root/execute-r2" "$root/reports"

  local prepare_log="$root/prepare/run.log"
  local exec1_log="$root/execute-r1/run.log"
  local exec2_log="$root/execute-r2/run.log"

  local -a common_args=(
    ./venv/bin/python simulations/active/simulation-v22-cuda.py
    --headless
    --headless-steps 700
    --storage-mode memory
    --snapshot-interval 5
    --no-vispy
    --seed 1
    --closure-mode soft
    --nonlocal-mode on
    --domain-mode adaptive
    --domain-adapt-strength 0.30
    --domain-adapt-interval 3
    --homeostat-mode off
    --metric-blend 0.05
    --k-iso-eps 0.001
    --spark-softness 0.08
    --spark-threshold-base 0.50
    --spark-threshold-closure-slope "$slope"
    --init-mode field
    --init-field "$init_field"
    --init-field-key C0
    --init-flux-hints off
    --normal-form-witness-enabled
    --normal-form-witness-policy-id p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1
    --normal-form-witness-every-n-steps 10
    --appendix-c-event-enabled
    --appendix-c-event-policy-id p22_appendix_c_event_policy_report_only_v1
    --appendix-c-event-regime-label routeb_legible_split_support
    --appendix-c-action-enabled
    --appendix-c-action-policy-id p22_appendix_c_action_policy_bifurcation_seedable_v1
    --appendix-c-action-policy-path experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_seedable_v1.json
    --appendix-c-action-packet-id "$packet"
    --appendix-c-instrumentation-enabled
    --appendix-c-instrumentation-policy-id p22_appendix_c_instrumentation_policy_split_era_validation_v1
    --appendix-c-instrumentation-policy-path experiments/policies/v22/appendix_c_instrumentation/p22_appendix_c_instrumentation_policy_split_era_validation_v1.json
    --appendix-c-instrumentation-validation-path authoritative_acceptance
    --appendix-c-split-enabled
    --appendix-c-split-policy-id p22_appendix_c_split_execution_policy_v1
    --appendix-c-split-policy-path experiments/policies/v22/appendix_c_split/p22_appendix_c_split_execution_policy_v1.json
    --appendix-c-split-packet-id "$packet"
    --appendix-c-split-feedback-enabled
    --appendix-c-split-feedback-policy-id p22_appendix_c_split_feedback_execution_policy_v1
    --appendix-c-split-feedback-policy-path experiments/policies/v22/appendix_c_split/p22_appendix_c_split_feedback_execution_policy_v1.json
  )

  echo "[$cell] prepare on GPU $gpu_p"
  CUDA_VISIBLE_DEVICES="$gpu_p" RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE="$force_scale" \
    "${common_args[@]}" \
    --appendix-c-split-mode split_execution_prepare_only \
    --video-out "$root/prepare/prepare-${cell}.mp4" \
    > "$prepare_log" 2>&1

  local telem_rel
  telem_rel=$(grep -oP '(?<=\[TELEMETRY\] hook_stream=).*' "$prepare_log" | tail -n1 || true)
  if [[ -z "${telem_rel:-}" ]]; then
    echo "[$cell] ERROR: missing prepare telemetry path" >&2
    tail -n 80 "$prepare_log" >&2 || true
    return 1
  fi

  local telem_abs="$telem_rel"
  [[ "$telem_abs" = /* ]] || telem_abs="$ROOT/$telem_abs"

  local expected_hash
  expected_hash=$(python - "$telem_abs" <<'PY'
import json,sys
path=sys.argv[1]
vals=[]
with open(path) as f:
    for line in f:
        o=json.loads(line)
        if str(o.get('stage',''))!='post_core_pre_closure':
            continue
        h=str(o.get('appendix_c_split_prepare_hash','') or '').strip()
        if h:
            vals.append(h)
print(sorted(set(vals))[0] if vals else '')
PY
)

  if [[ -z "$expected_hash" ]]; then
    echo "[$cell] ERROR: empty expected prepare hash" >&2
    return 1
  fi
  printf '%s\n' "$expected_hash" > "$root/prepare/expected_prepare_hash.txt"
  echo "[$cell] expected_prepare_hash=$expected_hash"

  echo "[$cell] execute r1/r2 on GPU $gpu_r1,$gpu_r2"
  CUDA_VISIBLE_DEVICES="$gpu_r1" RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE="$force_scale" \
    "${common_args[@]}" \
    --appendix-c-split-mode execute_split \
    --appendix-c-split-expected-prepare-hash "$expected_hash" \
    --video-out "$root/execute-r1/${cell}-j3-homeostat-off-execute-r1.mp4" \
    > "$exec1_log" 2>&1 &
  local pid1=$!

  CUDA_VISIBLE_DEVICES="$gpu_r2" RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE="$force_scale" \
    "${common_args[@]}" \
    --appendix-c-split-mode execute_split \
    --appendix-c-split-expected-prepare-hash "$expected_hash" \
    --video-out "$root/execute-r2/${cell}-j3-homeostat-off-execute-r2.mp4" \
    > "$exec2_log" 2>&1 &
  local pid2=$!

  wait "$pid1"
  wait "$pid2"

  local telem1 telem2
  telem1=$(grep -oP '(?<=\[TELEMETRY\] hook_stream=).*' "$exec1_log" | tail -n1 || true)
  telem2=$(grep -oP '(?<=\[TELEMETRY\] hook_stream=).*' "$exec2_log" | tail -n1 || true)

  python - "$root" "$cell" "$expected_hash" "$telem1" "$telem2" <<'PY'
import json,sys,os
root,cell,expected,t1,t2=sys.argv[1:]
base=''

def abspath(p):
    if not p:
        return ''
    return p if p.startswith('/') else base+p

def split_step(tp):
    if not tp or (not os.path.exists(tp)):
        return None
    with open(tp) as f:
        for line in f:
            o=json.loads(line)
            if str(o.get('stage',''))!='post_core_pre_closure':
                continue
            if str(o.get('appendix_c_split_status',''))=='split_executed':
                return o.get('step')
    return None

out={
  'schema_id':'p22_j3_video_run_summary_v1',
  'root':os.path.abspath(root),
  'homeostat_mode':'off',
  'expected_prepare_hash':expected,
  'execute_r1':{
    'telemetry_path':t1,
    'video_mp4':os.path.abspath(f"{root}/execute-r1/{cell}-j3-homeostat-off-execute-r1.mp4"),
    'split_step':split_step(abspath(t1)),
    'video_exists':os.path.exists(f"{root}/execute-r1/{cell}-j3-homeostat-off-execute-r1.mp4"),
  },
  'execute_r2':{
    'telemetry_path':t2,
    'video_mp4':os.path.abspath(f"{root}/execute-r2/{cell}-j3-homeostat-off-execute-r2.mp4"),
    'split_step':split_step(abspath(t2)),
    'video_exists':os.path.exists(f"{root}/execute-r2/{cell}-j3-homeostat-off-execute-r2.mp4"),
  }
}
os.makedirs(f"{root}/reports",exist_ok=True)
with open(f"{root}/reports/p22_j3_video_run_summary_v1.json","w") as f:
    json.dump(out,f,indent=2)
print(json.dumps(out,indent=2))
PY

  echo "[$cell] done"
}

run_cell "$CELL1_ROOT" "cell1" "fs0p00-tb0p50-ss0p08-sl0p35::cell1" "outputs/landscapes/cell-1-nx512/init_field.npz" "0.35" "0.0" "0" "1" "0" &
PID_A=$!
run_cell "$CELL4_ROOT" "cell4" "fs0p10-tb0p50-ss0p08-sl0p50::cell4" "outputs/landscapes/cell-4-nx512/init_field.npz" "0.50" "0.1" "2" "3" "2" &
PID_B=$!

wait "$PID_A"
wait "$PID_B"

echo "DONE_S124_S125"
