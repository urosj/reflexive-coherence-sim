#!/usr/bin/env bash
set -u

# 24F-C execute sweep dispatcher.
# Safety contract: one active task per GPU (0/1/2/3).
# For each run-cell: build executehash config from prepare telemetry, then execute only if non-empty hashes exist.

DATE_TAG="${1:-2026-04-09}"
PLAN_PATH="experiments/configs/p24f_c_source_sweep_plan_v1.json"
LOG_ROOT="outputs/p22/S24f-c-execute-dispatch-${DATE_TAG}-r1/logs"
SUMMARY_PATH="${LOG_ROOT}/dispatch_summary.tsv"

mkdir -p "${LOG_ROOT}"

if [[ ! -f "${PLAN_PATH}" ]]; then
  echo "missing_plan ${PLAN_PATH}" >&2
  exit 2
fi

mapfile -t RUN_CELLS < <(
  jq -r '.run_cells[] | [
    .cell_slug,
    .executehash_template_config_path,
    .executehash_config_path,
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
  echo -e "timestamp\tgpu\tcell_slug\tpolicy_cell\tanchor\tstatus\texit_code\tnon_empty_hash_rows\tprepare_root\texecute_root"
} > "${SUMMARY_PATH}"

run_worker() {
  local gpu="$1"
  local worker_log="${LOG_ROOT}/gpu${gpu}.log"
  local i cell_slug tpl_cfg exec_cfg da dmode dstrength policy anchor
  local prepare_root execute_root hash_map non_empty_hash rc ts

  {
    echo "worker_start gpu=${gpu} total_cells=${#RUN_CELLS[@]} date_tag=${DATE_TAG}"
    for i in "${!RUN_CELLS[@]}"; do
      if (( i % 4 != gpu )); then
        continue
      fi

      IFS=$'\t' read -r cell_slug tpl_cfg exec_cfg da dmode dstrength policy anchor <<< "${RUN_CELLS[$i]}"
      prepare_root="outputs/p22/S24f-c-prepare-${cell_slug}-1000steps-${DATE_TAG}-r1"
      execute_root="outputs/p22/S24f-c-execute-${cell_slug}-1000steps-${DATE_TAG}-r1"
      hash_map="${execute_root}/reports/p24f_c_prepare_hash_map_${cell_slug}_v1.json"

      ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
      echo "${ts} build_hash gpu=${gpu} idx=${i} cell=${cell_slug} prepare=${prepare_root}"

      ./venv/bin/python experiments/scripts/p24f_a1_build_executehash_pack.py \
        --prepare-root "${prepare_root}" \
        --execute-template-config "${tpl_cfg}" \
        --out-execute-config "${exec_cfg}" \
        --out-hash-map "${hash_map}"
      rc="$?"
      if [[ "${rc}" -ne 0 ]]; then
        ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
        echo "${ts} hash_build_fail gpu=${gpu} idx=${i} cell=${cell_slug} rc=${rc}"
        echo -e "${ts}\t${gpu}\t${cell_slug}\t${policy}\t${anchor}\thash_build_fail\t${rc}\t-1\t${prepare_root}\t${execute_root}" >> "${SUMMARY_PATH}"
        continue
      fi

      non_empty_hash="$(jq -r '(.hash_rows | length) - (.missing_hashes | length)' "${hash_map}")"
      ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
      echo "${ts} hash_ready gpu=${gpu} idx=${i} cell=${cell_slug} non_empty_hash_rows=${non_empty_hash}"

      if [[ "${non_empty_hash}" -le 0 ]]; then
        echo -e "${ts}\t${gpu}\t${cell_slug}\t${policy}\t${anchor}\tskip_no_hash\t0\t${non_empty_hash}\t${prepare_root}\t${execute_root}" >> "${SUMMARY_PATH}"
        continue
      fi

      RC_CORE_XI_SCALE="1.000" \
      RC_CORE_ZETA_SCALE="1.000" \
      RC_READBACK_BETA_RB="1.0" \
      ./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py \
        --out-root "${execute_root}" \
        --case-config-path "${exec_cfg}" \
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
        echo -e "${ts}\t${gpu}\t${cell_slug}\t${policy}\t${anchor}\tpass\t0\t${non_empty_hash}\t${prepare_root}\t${execute_root}" >> "${SUMMARY_PATH}"
      else
        echo "${ts} fail gpu=${gpu} idx=${i} cell=${cell_slug} rc=${rc}"
        echo -e "${ts}\t${gpu}\t${cell_slug}\t${policy}\t${anchor}\tfail\t${rc}\t${non_empty_hash}\t${prepare_root}\t${execute_root}" >> "${SUMMARY_PATH}"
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
