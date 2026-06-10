#!/usr/bin/env bash
set -u

# 24F-C prepare sweep dispatcher.
# Safety contract: one active task per GPU (0/1/2/3).

DATE_TAG="${1:-2026-04-09}"
PLAN_PATH="experiments/configs/p24f_c_source_sweep_plan_v1.json"
LOG_ROOT="outputs/p22/S24f-c-prepare-dispatch-${DATE_TAG}-r1/logs"
SUMMARY_PATH="${LOG_ROOT}/dispatch_summary.tsv"

mkdir -p "${LOG_ROOT}"

if [[ ! -f "${PLAN_PATH}" ]]; then
  echo "missing_plan ${PLAN_PATH}" >&2
  exit 2
fi

mapfile -t RUN_CELLS < <(
  jq -r '.run_cells[] | [
    .cell_slug,
    .prepare_config_path,
    .domain_adapt_interval,
    .domain_mode,
    .domain_adapt_strength,
    .policy_cell_id,
    .anchor_id
  ] | @tsv' "${PLAN_PATH}" | sort
)

if [[ "${#RUN_CELLS[@]}" -eq 0 ]]; then
  echo "no_run_cells_in_plan ${PLAN_PATH}" >&2
  exit 3
fi

{
  echo -e "timestamp\tgpu\tcell_slug\tpolicy_cell\tanchor\tstatus\texit_code\tout_root"
} > "${SUMMARY_PATH}"

run_worker() {
  local gpu="$1"
  local worker_log="${LOG_ROOT}/gpu${gpu}.log"
  local i cell_slug config_path da dmode dstrength policy anchor out_root rc ts

  {
    echo "worker_start gpu=${gpu} total_cells=${#RUN_CELLS[@]} date_tag=${DATE_TAG}"
    for i in "${!RUN_CELLS[@]}"; do
      if (( i % 4 != gpu )); then
        continue
      fi

      IFS=$'\t' read -r cell_slug config_path da dmode dstrength policy anchor <<< "${RUN_CELLS[$i]}"
      out_root="outputs/p22/S24f-c-prepare-${cell_slug}-1000steps-${DATE_TAG}-r1"

      ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
      echo "${ts} start gpu=${gpu} idx=${i} cell=${cell_slug} policy=${policy} anchor=${anchor} da=${da} mode=${dmode} strength=${dstrength} out=${out_root}"

      RC_CORE_XI_SCALE="1.000" \
      RC_CORE_ZETA_SCALE="1.000" \
      RC_READBACK_BETA_RB="1.0" \
      ./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py \
        --out-root "${out_root}" \
        --case-config-path "${config_path}" \
        --cuda-devices "${gpu}" \
        --headless-steps 1000 \
        --domain-adapt-interval "${da}" \
        --domain-mode "${dmode}" \
        --domain-adapt-strength "${dstrength}" \
        --homeostat-mode domain \
        --no-video \
        --allow-overwrite
      rc="$?"

      ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
      if [[ "${rc}" -eq 0 ]]; then
        echo "${ts} done gpu=${gpu} idx=${i} cell=${cell_slug} rc=0"
        echo -e "${ts}\t${gpu}\t${cell_slug}\t${policy}\t${anchor}\tpass\t0\t${out_root}" >> "${SUMMARY_PATH}"
      else
        echo "${ts} fail gpu=${gpu} idx=${i} cell=${cell_slug} rc=${rc}"
        echo -e "${ts}\t${gpu}\t${cell_slug}\t${policy}\t${anchor}\tfail\t${rc}\t${out_root}" >> "${SUMMARY_PATH}"
      fi
    done
    echo "worker_done gpu=${gpu}"
  } >> "${worker_log}" 2>&1
}

run_worker 0 &
PID0=$!
run_worker 1 &
PID1=$!
run_worker 2 &
PID2=$!
run_worker 3 &
PID3=$!

wait "${PID0}" "${PID1}" "${PID2}" "${PID3}"

echo "dispatch_done summary=${SUMMARY_PATH}"
