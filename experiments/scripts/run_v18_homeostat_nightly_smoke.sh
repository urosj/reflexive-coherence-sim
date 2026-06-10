#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

MANIFEST_JSON="${MANIFEST_JSON:-${ROOT_DIR}/experiments/scripts/manifests/homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json}"
CASES="${CASES:-}"
OUT_DIR="${OUT_DIR:-${ROOT_DIR}/outputs/v18-homeostat-nightly-smoke}"
SIM_SCRIPT="${SIM_SCRIPT:-simulations/active/simulation-v18-cuda.py}"
SEED="${SEED:-1}"
NX="${NX:-32}"
NY="${NY:-32}"
DX="${DX:-0.1}"
STEPS="${STEPS:-8}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-100}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
FIELD_INTERVAL="${FIELD_INTERVAL:-1}"
FIELD_DOWNSAMPLE="${FIELD_DOWNSAMPLE:-2}"
RUN_TIERC="${RUN_TIERC:-1}"

CMD=(
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_v18_homeostat_nightly_smoke.py"
  --manifest-json "${MANIFEST_JSON}"
  --out-dir "${OUT_DIR}"
  --python-bin "${PYTHON_BIN}"
  --sim-script "${SIM_SCRIPT}"
  --seed "${SEED}"
  --nx "${NX}"
  --ny "${NY}"
  --dx "${DX}"
  --steps "${STEPS}"
  --snapshot-interval "${SNAPSHOT_INTERVAL}"
  --storage-mode "${STORAGE_MODE}"
  --field-interval "${FIELD_INTERVAL}"
  --field-downsample "${FIELD_DOWNSAMPLE}"
)

if [[ -n "${CASES}" ]]; then
  CMD+=(--cases "${CASES}")
fi
if [[ "${RUN_TIERC}" == "0" ]]; then
  CMD+=(--no-tierc)
fi

echo "[HOMEOSTAT-NIGHTLY] manifest=${MANIFEST_JSON}"
echo "[HOMEOSTAT-NIGHTLY] out_dir=${OUT_DIR}"
"${CMD[@]}"
