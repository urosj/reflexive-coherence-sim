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

SIM_SCRIPT="${SIM_SCRIPT:-simulations/active/simulation-v17-cuda.py}"
CONDITIONS="${CONDITIONS:-cell-4=outputs/landscapes/cell-4-nx512/init_field.npz,cell-1=outputs/landscapes/cell-1-nx512/init_field.npz}"
CASES="${CASES:-}"
CUDA_DEVICES="${CUDA_DEVICES:-}"
PARALLEL_WORKERS="${PARALLEL_WORKERS:-1}"
VERIFY_EACH="${VERIFY_EACH:-1}"
OUT_DIR="${OUT_DIR:-outputs/v17-v2-iter5-rotation-homeostat-matrix}"
SEED="${SEED:-1}"
NX="${NX:-512}"
NY="${NY:-512}"
DX="${DX:-0.1}"
STEPS="${STEPS:-120}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-50}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
BETA_STAR="${BETA_STAR:-1.0}"
BETA_DELTA="${BETA_DELTA:-0.1}"
OCR_MASK_Q="${OCR_MASK_Q:-5.0}"
FIELD_INTERVAL="${FIELD_INTERVAL:-1}"
FIELD_DOWNSAMPLE="${FIELD_DOWNSAMPLE:-2}"
HOMEOSTAT_VALUE_A_ACTIVE="${HOMEOSTAT_VALUE_A_ACTIVE:-0.15}"

CMD=(
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_v17_iteration5_matrix.py"
  --python-bin "${PYTHON_BIN}"
  --sim-script "${SIM_SCRIPT}"
  --conditions "${CONDITIONS}"
  --out-dir "${OUT_DIR}"
  --seed "${SEED}"
  --nx "${NX}"
  --ny "${NY}"
  --dx "${DX}"
  --steps "${STEPS}"
  --snapshot-interval "${SNAPSHOT_INTERVAL}"
  --storage-mode "${STORAGE_MODE}"
  --beta-star "${BETA_STAR}"
  --beta-delta "${BETA_DELTA}"
  --ocr-mask-q "${OCR_MASK_Q}"
  --field-interval "${FIELD_INTERVAL}"
  --field-downsample "${FIELD_DOWNSAMPLE}"
  --parallel-workers "${PARALLEL_WORKERS}"
  --homeostat-value-a-active "${HOMEOSTAT_VALUE_A_ACTIVE}"
)

if [[ -n "${CASES}" ]]; then
  CMD+=(--cases "${CASES}")
fi
if [[ -n "${CUDA_DEVICES}" ]]; then
  CMD+=(--cuda-devices "${CUDA_DEVICES}")
fi
if [[ "${VERIFY_EACH}" == "1" ]]; then
  CMD+=(--verify-each)
fi

echo "[ITER5-MATRIX] out_dir=${OUT_DIR}"
echo "[ITER5-MATRIX] conditions=${CONDITIONS}"
"${CMD[@]}"
