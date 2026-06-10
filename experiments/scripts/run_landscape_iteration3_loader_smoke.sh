#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_DIR="${ROOT_DIR}/outputs/p15-iter3-loader-smoke"
FIELD_DIR="${OUT_DIR}/compiled-cell0"
mkdir -p "${OUT_DIR}" "${FIELD_DIR}"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

"${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/build_coherence_landscape.py" \
  --spec "${ROOT_DIR}/configs/landscapes/cell-0.json" \
  --nx 64 --ny 64 --dx 0.1 \
  --out "${FIELD_DIR}" \
  > "${OUT_DIR}/build.log" 2>&1

INIT_FIELD="${FIELD_DIR}/init_field.npz"
if [[ ! -f "${INIT_FIELD}" ]]; then
  echo "[ERROR] Missing compiled field: ${INIT_FIELD}" >&2
  exit 1
fi

BASE_ARGS=(
  --headless
  --headless-steps 2
  --nx 64 --ny 64 --dx 0.1
  --seed 1
  --storage-mode memory
  --snapshot-interval 100
  --fps 10
  --animate-interval 100
)

run_case() {
  local lane="$1"
  local mode="$2"
  shift 2
  local log_file="${OUT_DIR}/${lane}-${mode}.log"
  echo "[RUN] ${lane} ${mode}"
  (cd "${ROOT_DIR}" && "${PYTHON_BIN}" "$@") >"${log_file}" 2>&1
  grep "\[HEADLESS DONE\]" "${log_file}" | tail -n 1 > "${OUT_DIR}/${lane}-${mode}.headless.txt"
}

run_lane_triplet() {
  local lane="$1"
  local sim_script="$2"

  run_case "${lane}" "default" "${sim_script}" "${BASE_ARGS[@]}"
  run_case "${lane}" "blob" "${sim_script}" "${BASE_ARGS[@]}" --init-mode blob
  run_case "${lane}" "field" "${sim_script}" "${BASE_ARGS[@]}" --init-mode field --init-field "${INIT_FIELD}" --init-field-key C0 --init-flux-hints off

  local default_line blob_line field_line
  default_line="$(cat "${OUT_DIR}/${lane}-default.headless.txt")"
  blob_line="$(cat "${OUT_DIR}/${lane}-blob.headless.txt")"
  field_line="$(cat "${OUT_DIR}/${lane}-field.headless.txt")"

  if [[ "${default_line}" != "${blob_line}" ]]; then
    echo "[ERROR] ${lane}: default vs --init-mode blob mismatch" >&2
    echo "  default: ${default_line}" >&2
    echo "  blob:    ${blob_line}" >&2
    exit 1
  fi

  echo "${lane}|${default_line}|${field_line}" >> "${OUT_DIR}/summary.tsv"
}

echo "lane|blob_default_headless_done|field_headless_done" > "${OUT_DIR}/summary.tsv"

run_lane_triplet "v12-cuda" "simulations/active/simulation-v12-cuda.py"
run_lane_triplet "v13-cuda" "simulations/active/simulation-v13-cuda.py"
run_lane_triplet "v14-cuda" "simulations/active/simulation-v14-cuda.py"
run_lane_triplet "v15-cuda" "simulations/active/simulation-v15-cuda.py"
run_lane_triplet "v16-cuda" "simulations/active/simulation-v16-cuda.py"

echo "[DONE] loader smoke artifacts: ${OUT_DIR}"
