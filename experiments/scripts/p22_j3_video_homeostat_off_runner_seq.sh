#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

CELL1_ROOT="outputs/p22/S124-e071-i17-appendixje-j3-video-cell1-initfield-homeostat-off-2026-03-23-r1"
CELL4_ROOT="outputs/p22/S125-e072-i17-appendixje-j3-video-cell4-initfield-homeostat-off-2026-03-23-r1"

COMMON_PREFIX=(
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
  --init-mode field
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
  --appendix-c-instrumentation-enabled
  --appendix-c-instrumentation-policy-id p22_appendix_c_instrumentation_policy_split_era_validation_v1
  --appendix-c-instrumentation-policy-path experiments/policies/v22/appendix_c_instrumentation/p22_appendix_c_instrumentation_policy_split_era_validation_v1.json
  --appendix-c-instrumentation-validation-path authoritative_acceptance
  --appendix-c-split-enabled
  --appendix-c-split-policy-id p22_appendix_c_split_execution_policy_v1
  --appendix-c-split-policy-path experiments/policies/v22/appendix_c_split/p22_appendix_c_split_execution_policy_v1.json
  --appendix-c-split-feedback-enabled
  --appendix-c-split-feedback-policy-id p22_appendix_c_split_feedback_execution_policy_v1
  --appendix-c-split-feedback-policy-path experiments/policies/v22/appendix_c_split/p22_appendix_c_split_feedback_execution_policy_v1.json
)

prepare_cell() {
  local root="$1" cell="$2" packet="$3" init_field="$4" slope="$5" force_scale="$6" gpu="$7"
  mkdir -p "$root/prepare" "$root/execute-r1" "$root/execute-r2" "$root/reports"
  local log="$root/prepare/run.log"
  echo "[$cell] PREPARE gpu=$gpu"
  CUDA_VISIBLE_DEVICES="$gpu" RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE="$force_scale" \
    "${COMMON_PREFIX[@]}" \
    --spark-threshold-closure-slope "$slope" \
    --init-field "$init_field" \
    --appendix-c-action-packet-id "$packet" \
    --appendix-c-split-packet-id "$packet" \
    --appendix-c-split-mode split_execution_prepare_only \
    --video-out "$root/prepare/prepare-${cell}.mp4" \
    > "$log" 2>&1

  local telem_rel
  telem_rel=$(grep -oP '(?<=\[TELEMETRY\] hook_stream=).*' "$log" | tail -n1 || true)
  if [[ -z "$telem_rel" ]]; then
    echo "[$cell] ERROR no telemetry in prepare" >&2
    tail -n 120 "$log" >&2 || true
    return 1
  fi
  local telem_abs="$telem_rel"
  [[ "$telem_abs" = /* ]] || telem_abs="$ROOT/$telem_abs"

  local hash
  hash=$(python - "$telem_abs" <<'PY'
import json,sys
vals=[]
with open(sys.argv[1]) as f:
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
  if [[ -z "$hash" ]]; then
    echo "[$cell] ERROR empty prepare hash" >&2
    return 1
  fi
  printf '%s\n' "$hash" > "$root/prepare/expected_prepare_hash.txt"
  echo "[$cell] PREPARE hash=$hash"
}

run_exec() {
  local root="$1" cell="$2" packet="$3" init_field="$4" slope="$5" force_scale="$6" gpu="$7" lane="$8" hash="$9"
  local log="$root/execute-${lane}/run.log"
  CUDA_VISIBLE_DEVICES="$gpu" RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE="$force_scale" \
    "${COMMON_PREFIX[@]}" \
    --spark-threshold-closure-slope "$slope" \
    --init-field "$init_field" \
    --appendix-c-action-packet-id "$packet" \
    --appendix-c-split-packet-id "$packet" \
    --appendix-c-split-mode execute_split \
    --appendix-c-split-expected-prepare-hash "$hash" \
    --video-out "$root/execute-${lane}/${cell}-j3-homeostat-off-execute-${lane}.mp4" \
    > "$log" 2>&1
}

make_summary() {
  local root="$1" cell="$2" hash="$3"
  local log1="$root/execute-r1/run.log"
  local log2="$root/execute-r2/run.log"
  local t1 t2
  t1=$(grep -oP '(?<=\[TELEMETRY\] hook_stream=).*' "$log1" | tail -n1 || true)
  t2=$(grep -oP '(?<=\[TELEMETRY\] hook_stream=).*' "$log2" | tail -n1 || true)

  python - "$root" "$cell" "$hash" "$t1" "$t2" <<'PY'
import json,sys,os
root,cell,h,t1,t2=sys.argv[1:]
base=''

def abspath(p):
    if not p: return ''
    return p if p.startswith('/') else base+p

def split_step(path):
    if not path or not os.path.exists(path): return None
    with open(path) as f:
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
 'expected_prepare_hash':h,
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
}

CELL1_PACKET="fs0p00-tb0p50-ss0p08-sl0p35::cell1"
CELL4_PACKET="fs0p10-tb0p50-ss0p08-sl0p50::cell4"
CELL1_INIT="outputs/landscapes/cell-1-nx512/init_field.npz"
CELL4_INIT="outputs/landscapes/cell-4-nx512/init_field.npz"

prepare_cell "$CELL1_ROOT" cell1 "$CELL1_PACKET" "$CELL1_INIT" "0.35" "0.0" "0"
prepare_cell "$CELL4_ROOT" cell4 "$CELL4_PACKET" "$CELL4_INIT" "0.50" "0.1" "2"

H1=$(cat "$CELL1_ROOT/prepare/expected_prepare_hash.txt")
H4=$(cat "$CELL4_ROOT/prepare/expected_prepare_hash.txt")

echo "[exec] launching four lanes"
run_exec "$CELL1_ROOT" cell1 "$CELL1_PACKET" "$CELL1_INIT" "0.35" "0.0" "0" "r1" "$H1" & P1=$!
run_exec "$CELL1_ROOT" cell1 "$CELL1_PACKET" "$CELL1_INIT" "0.35" "0.0" "1" "r2" "$H1" & P2=$!
run_exec "$CELL4_ROOT" cell4 "$CELL4_PACKET" "$CELL4_INIT" "0.50" "0.1" "2" "r1" "$H4" & P3=$!
run_exec "$CELL4_ROOT" cell4 "$CELL4_PACKET" "$CELL4_INIT" "0.50" "0.1" "3" "r2" "$H4" & P4=$!

wait "$P1" "$P2" "$P3" "$P4"

echo "[summary] cell1"
make_summary "$CELL1_ROOT" cell1 "$H1"
echo "[summary] cell4"
make_summary "$CELL4_ROOT" cell4 "$H4"

echo "DONE_S124_S125"
