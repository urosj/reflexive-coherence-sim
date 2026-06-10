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

SIMS_CSV="${SIMS_CSV:-simulations/active/simulation-v12-cuda.py,simulations/active/simulation-v13-cuda.py,simulations/active/simulation-v14-cuda.py,simulations/active/simulation-v15-cuda.py,simulations/active/simulation-v16-cuda.py}"
IFS=',' read -r -a SIMS <<< "${SIMS_CSV}"

SEED="${SEED:-1}"
NX="${NX:-32}"
NY="${NY:-32}"
DX="${DX:-0.1}"
STEPS="${STEPS:-8}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-50}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
FIELD_INTERVAL="${FIELD_INTERVAL:-1}"
FIELD_DOWNSAMPLE="${FIELD_DOWNSAMPLE:-2}"
SIM_EXTRA_ARGS="${SIM_EXTRA_ARGS:-}"
THRESHOLDS_JSON="${THRESHOLDS_JSON:-${ROOT_DIR}/experiments/scripts/readback_thresholds.json}"

OUT_ROOT="${OUT_ROOT:-outputs/readback-baseline/frg-suites-matrix-smoke}"
OUT_A="${OUT_ROOT}/suiteA"
OUT_B="${OUT_ROOT}/suiteB"
SUMMARY_TSV="${ROOT_DIR}/${OUT_ROOT}/summary.tsv"

mkdir -p "${ROOT_DIR}/${OUT_ROOT}"
echo -e "sim\tfrg_suite\tpacket_root\tscores_json" > "${SUMMARY_TSV}"

echo "[FRG-SUITES-MATRIX] Running Suite A (TierB) + Suite B (TierC) smokes."
for sim in "${SIMS[@]}"; do
  sim_stem="$(basename "${sim}" .py)"

  echo "[FRG-SUITES-MATRIX] Suite A ${sim_stem}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_readback_tierB.py" \
    --sim-script "${sim}" \
    --seed "${SEED}" \
    --nx "${NX}" \
    --ny "${NY}" \
    --dx "${DX}" \
    --steps "${STEPS}" \
    --snapshot-interval "${SNAPSHOT_INTERVAL}" \
    --storage-mode "${STORAGE_MODE}" \
    --field-interval "${FIELD_INTERVAL}" \
    --field-downsample "${FIELD_DOWNSAMPLE}" \
    --thresholds-json "${THRESHOLDS_JSON}" \
    --sim-extra-args "${SIM_EXTRA_ARGS}" \
    --out-dir "${OUT_A}"
  score_a="${ROOT_DIR}/${OUT_A}/${sim_stem}/seed-${SEED}/scores.json"
  echo -e "${sim_stem}\tA\t${OUT_A}/${sim_stem}/seed-${SEED}\t${score_a}" >> "${SUMMARY_TSV}"

  echo "[FRG-SUITES-MATRIX] Suite B ${sim_stem}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_readback_tierC.py" \
    --sim-script "${sim}" \
    --seed "${SEED}" \
    --nx "${NX}" \
    --ny "${NY}" \
    --dx "${DX}" \
    --steps "${STEPS}" \
    --snapshot-interval "${SNAPSHOT_INTERVAL}" \
    --storage-mode "${STORAGE_MODE}" \
    --field-interval "${FIELD_INTERVAL}" \
    --field-downsample "${FIELD_DOWNSAMPLE}" \
    --thresholds-json "${THRESHOLDS_JSON}" \
    --sim-extra-args "${SIM_EXTRA_ARGS}" \
    --out-dir "${OUT_B}"
  score_b="${ROOT_DIR}/${OUT_B}/${sim_stem}/seed-${SEED}/tierC_scores.json"
  echo -e "${sim_stem}\tB\t${OUT_B}/${sim_stem}/seed-${SEED}\t${score_b}" >> "${SUMMARY_TSV}"
done

echo "[FRG-SUITES-MATRIX] Verifying Suite A packets"
"${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/verify_readback_audit_packet.py" \
  --packets-root "${ROOT_DIR}/${OUT_A}" \
  --out-json "${ROOT_DIR}/${OUT_A}/verification.json" \
  --out-md "${ROOT_DIR}/${OUT_A}/verification.md"

echo "[FRG-SUITES-MATRIX] Verifying Suite B packets"
"${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/verify_readback_audit_packet.py" \
  --packets-root "${ROOT_DIR}/${OUT_B}" \
  --out-json "${ROOT_DIR}/${OUT_B}/verification.json" \
  --out-md "${ROOT_DIR}/${OUT_B}/verification.md"

echo "[FRG-SUITES-MATRIX DONE] ${ROOT_DIR}/${OUT_ROOT}"
