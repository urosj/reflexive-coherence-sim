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

SIM_SCRIPT="${SIM_SCRIPT:-simulations/active/simulation-v18-cuda.py}"
CANDIDATE_MANIFEST="${CANDIDATE_MANIFEST:-${ROOT_DIR}/experiments/scripts/manifests/homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json}"
CONDITIONS="${CONDITIONS:-cell-4=outputs/landscapes/cell-4-nx512/init_field.npz,cell-1=outputs/landscapes/cell-1-nx512/init_field.npz}"
CASES="${CASES:-}"
USE_DEFAULT_SUBSET="${USE_DEFAULT_SUBSET:-0}"
CUDA_DEVICES="${CUDA_DEVICES:-}"
PARALLEL_WORKERS="${PARALLEL_WORKERS:-1}"
VERIFY_EACH="${VERIFY_EACH:-1}"
OUT_DIR="${OUT_DIR:-outputs/v18-iter4-homeostat-matrix}"
SEED="${SEED:-1}"
NX="${NX:-512}"
NY="${NY:-512}"
DX="${DX:-0.1}"
STEPS="${STEPS:-120}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-50}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
FIELD_INTERVAL="${FIELD_INTERVAL:-1}"
FIELD_DOWNSAMPLE="${FIELD_DOWNSAMPLE:-2}"

CMD=(
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_v18_iteration4_matrix.py"
  --python-bin "${PYTHON_BIN}"
  --sim-script "${SIM_SCRIPT}"
  --candidate-manifest "${CANDIDATE_MANIFEST}"
  --conditions "${CONDITIONS}"
  --out-dir "${OUT_DIR}"
  --seed "${SEED}"
  --nx "${NX}"
  --ny "${NY}"
  --dx "${DX}"
  --steps "${STEPS}"
  --snapshot-interval "${SNAPSHOT_INTERVAL}"
  --storage-mode "${STORAGE_MODE}"
  --field-interval "${FIELD_INTERVAL}"
  --field-downsample "${FIELD_DOWNSAMPLE}"
  --parallel-workers "${PARALLEL_WORKERS}"
)

if [[ -n "${CASES}" ]]; then
  CMD+=(--cases "${CASES}")
fi
if [[ "${USE_DEFAULT_SUBSET}" == "1" ]]; then
  CMD+=(--use-default-subset)
fi
if [[ -n "${CUDA_DEVICES}" ]]; then
  CMD+=(--cuda-devices "${CUDA_DEVICES}")
fi
if [[ "${VERIFY_EACH}" == "1" ]]; then
  CMD+=(--verify-each)
fi

echo "[ITER4-MATRIX] out_dir=${OUT_DIR}"
echo "[ITER4-MATRIX] conditions=${CONDITIONS}"
"${CMD[@]}"
