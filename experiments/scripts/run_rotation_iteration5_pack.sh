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
SEED="${SEED:-1}"
NX="${NX:-512}"
NY="${NY:-512}"
DX="${DX:-0.1}"
STEPS="${STEPS:-200}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-20}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
FIELD_INTERVAL="${FIELD_INTERVAL:-1}"
FIELD_DOWNSAMPLE="${FIELD_DOWNSAMPLE:-2}"
BETA_STAR="${BETA_STAR:-1.0}"
BETA_DELTA="${BETA_DELTA:-0.1}"
OCR_MASK_Q="${OCR_MASK_Q:-5.0}"

OUT_DIR="${OUT_DIR:-outputs/v17-iter5-rotation-matrix}"
CONDITIONS="${CONDITIONS:-blob,cell-4=outputs/landscapes/cell-4-nx512/init_field.npz,cell-1=outputs/landscapes/cell-1-nx512/init_field.npz}"
COMMON_SIM_EXTRA_ARGS="${COMMON_SIM_EXTRA_ARGS:---closure-mode soft --nonlocal-mode off --domain-mode fixed}"

WARMUP_STEPS="${WARMUP_STEPS:-100,200}"
OMEGAS="${OMEGAS:-0.5}"
SIGMAS="${SIGMAS:-0.05,0.08}"
MEMORY_GAMMAS="${MEMORY_GAMMAS:-0.05,0.10}"

INCLUDE_R2B="${INCLUDE_R2B:-0}"
ROTATION_MODE_MISMATCH_ALLOWED="${ROTATION_MODE_MISMATCH_ALLOWED:-0}"
SKIP_SUMMARIZE="${SKIP_SUMMARIZE:-0}"
DRY_RUN="${DRY_RUN:-0}"

if [[ ! -f "${ROOT_DIR}/${SIM_SCRIPT}" ]]; then
  echo "[ERROR] Missing simulator script: ${SIM_SCRIPT}" >&2
  exit 1
fi

IFS=',' read -r -a CONDITION_TOKENS <<<"${CONDITIONS}"
for token in "${CONDITION_TOKENS[@]}"; do
  token="${token#"${token%%[![:space:]]*}"}"
  token="${token%"${token##*[![:space:]]}"}"
  if [[ -z "${token}" || "${token}" == "blob" || "${token}" != *=* ]]; then
    continue
  fi
  path_part="${token#*=}"
  if [[ "${path_part}" == /* ]]; then
    check_path="${path_part}"
  else
    check_path="${ROOT_DIR}/${path_part}"
  fi
  if [[ ! -f "${check_path}" ]]; then
    echo "[ERROR] Missing condition init field: ${path_part}" >&2
    echo "        Build canonical compiled fields first (Paper-15 runbook), or override CONDITIONS." >&2
    exit 1
  fi
done

CMD=(
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_rotation_iteration5_matrix.py"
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
  --beta-star "${BETA_STAR}"
  --beta-delta "${BETA_DELTA}"
  --ocr-mask-q "${OCR_MASK_Q}"
  --conditions "${CONDITIONS}"
  --warmup-steps "${WARMUP_STEPS}"
  --omegas "${OMEGAS}"
  --sigmas "${SIGMAS}"
  --memory-gammas "${MEMORY_GAMMAS}"
  --common-sim-extra-args "${COMMON_SIM_EXTRA_ARGS}"
  --out-dir "${OUT_DIR}"
)

if [[ "${INCLUDE_R2B}" == "1" ]]; then
  CMD+=(--include-r2b)
fi
if [[ "${ROTATION_MODE_MISMATCH_ALLOWED}" == "1" ]]; then
  CMD+=(--rotation-mode-mismatch-allowed)
fi
if [[ "${SKIP_SUMMARIZE}" == "1" ]]; then
  CMD+=(--skip-summarize)
fi
if [[ "${DRY_RUN}" == "1" ]]; then
  CMD+=(--dry-run)
fi

echo "[RUN] Paper-16 Iteration-5 rotation matrix"
"${CMD[@]}"
echo "[DONE] output root: ${ROOT_DIR}/${OUT_DIR}"
