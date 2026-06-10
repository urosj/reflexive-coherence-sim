#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_DIR="${ROOT_DIR}/outputs/p15-iter1-baseline"
mkdir -p "${OUT_DIR}"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

SEED="${SEED:-1}"
NX="${NX:-512}"
NY="${NY:-512}"
DX="${DX:-0.1}"
HEADLESS_STEPS="${HEADLESS_STEPS:-2000}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-50}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
FPS="${FPS:-10}"
ANIMATE_INTERVAL="${ANIMATE_INTERVAL:-100}"

THRESHOLDS_FILE="${ROOT_DIR}/experiments/scripts/landscape_readback_thresholds.json"
if [[ ! -f "${THRESHOLDS_FILE}" ]]; then
  echo "[ERROR] Missing thresholds file: ${THRESHOLDS_FILE}" >&2
  exit 1
fi
cp "${THRESHOLDS_FILE}" "${OUT_DIR}/readback_thresholds_locked.json"

cat > "${OUT_DIR}/run_manifest.json" <<EOF
{
  "paper": "15",
  "iteration": 1,
  "profile": {
    "seed": ${SEED},
    "nx": ${NX},
    "ny": ${NY},
    "dx": ${DX},
    "headless_steps": ${HEADLESS_STEPS},
    "snapshot_interval": ${SNAPSHOT_INTERVAL},
    "storage_mode": "${STORAGE_MODE}",
    "fps": ${FPS},
    "animate_interval": ${ANIMATE_INTERVAL}
  },
  "thresholds_file": "experiments/scripts/landscape_readback_thresholds.json"
}
EOF

run_lane() {
  local lane="$1"
  shift
  local lane_dir="${OUT_DIR}/${lane}"
  mkdir -p "${lane_dir}"
  local log_file="${lane_dir}/run.log"

  echo "[RUN] ${lane}"
  (cd "${ROOT_DIR}" && "$@") >"${log_file}" 2>&1

  if [[ -f "${ROOT_DIR}/simulation_output.mp4" ]]; then
    mv "${ROOT_DIR}/simulation_output.mp4" "${lane_dir}/simulation_output.mp4"
  elif [[ -f "${ROOT_DIR}/simulation_output.gif" ]]; then
    mv "${ROOT_DIR}/simulation_output.gif" "${lane_dir}/simulation_output.gif"
  fi

  grep "\[HEADLESS DONE\]" "${log_file}" | tail -n 1 > "${lane_dir}/headless_done.txt" || true
  tail -n 20 "${log_file}" > "${lane_dir}/tail.txt"
}

BASE_ARGS=(
  --headless
  --headless-steps "${HEADLESS_STEPS}"
  --nx "${NX}" --ny "${NY}" --dx "${DX}"
  --seed "${SEED}"
  --snapshot-interval "${SNAPSHOT_INTERVAL}"
  --storage-mode "${STORAGE_MODE}"
  --fps "${FPS}"
  --animate-interval "${ANIMATE_INTERVAL}"
)

run_lane "v12-cuda" "${PYTHON_BIN}" simulations/active/simulation-v12-cuda.py "${BASE_ARGS[@]}"
run_lane "v13-cuda" "${PYTHON_BIN}" simulations/active/simulation-v13-cuda.py "${BASE_ARGS[@]}"
run_lane "v14-cuda" "${PYTHON_BIN}" simulations/active/simulation-v14-cuda.py "${BASE_ARGS[@]}" \
  --closure-softness 0.6 --spark-softness 0.08 --collapse-softness 0.5
run_lane "v15-cuda" "${PYTHON_BIN}" simulations/active/simulation-v15-cuda.py "${BASE_ARGS[@]}" \
  --closure-mode soft --closure-softness 0.6 --spark-softness 0.08 --collapse-softness 0.5
run_lane "v16-cuda" "${PYTHON_BIN}" simulations/active/simulation-v16-cuda.py "${BASE_ARGS[@]}" \
  --closure-mode soft --nonlocal-mode off --domain-mode fixed

{
  echo "lane|headless_done"
  for lane in v12-cuda v13-cuda v14-cuda v15-cuda v16-cuda; do
    summary=""
    if [[ -f "${OUT_DIR}/${lane}/headless_done.txt" ]]; then
      summary="$(cat "${OUT_DIR}/${lane}/headless_done.txt")"
    fi
    echo "${lane}|${summary}"
  done
} > "${OUT_DIR}/baseline_summary.tsv"

echo "[DONE] Paper-15 Iteration-1 baseline artifacts: ${OUT_DIR}"
