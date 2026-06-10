#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_ROOT="${ROOT_DIR}/outputs/p15-iter5-efficacy"
RUNS_ROOT="${OUT_ROOT}/runs"
FIELDS_ROOT="${OUT_ROOT}/compiled-fields"
SUMMARY_ROOT="${OUT_ROOT}/summary"
mkdir -p "${RUNS_ROOT}" "${FIELDS_ROOT}" "${SUMMARY_ROOT}"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

SIM_SCRIPT="${SIM_SCRIPT:-simulations/active/simulation-v16-cuda.py}"
SIM_STEM="$(basename "${SIM_SCRIPT}" .py)"
SEED="${SEED:-1}"
NX="${NX:-128}"
NY="${NY:-128}"
DX="${DX:-0.1}"
STEPS="${STEPS:-200}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-20}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
BETA_RB="${BETA_RB:-1.0}"
FRG_BETA2="${FRG_BETA2:-2.0}"
FIELD_INTERVAL="${FIELD_INTERVAL:-1}"
FIELD_DOWNSAMPLE="${FIELD_DOWNSAMPLE:-2}"

READBACK_THRESHOLDS="${READBACK_THRESHOLDS:-${ROOT_DIR}/experiments/scripts/landscape_readback_thresholds.json}"
LANDSCAPE_THRESHOLDS="${LANDSCAPE_THRESHOLDS:-${ROOT_DIR}/experiments/scripts/landscape_readback_thresholds.json}"
if [[ ! -f "${READBACK_THRESHOLDS}" ]]; then
  echo "[ERROR] Missing readback thresholds: ${READBACK_THRESHOLDS}" >&2
  exit 1
fi
if [[ ! -f "${LANDSCAPE_THRESHOLDS}" ]]; then
  echo "[ERROR] Missing landscape thresholds: ${LANDSCAPE_THRESHOLDS}" >&2
  exit 1
fi

# Keep solver policy fixed across conditions.
SIM_EXTRA_BASE="${SIM_EXTRA_BASE:---closure-mode soft --nonlocal-mode off --domain-mode fixed}"
CONDITIONS=(blob cell-0 cell-1 cell-2 cell-3 cell-4)

cat > "${OUT_ROOT}/run_manifest.json" <<EOF
{
  "paper": "15",
  "iteration": 5,
  "sim_script": "${SIM_SCRIPT}",
  "sim_stem": "${SIM_STEM}",
  "seed": ${SEED},
  "nx": ${NX},
  "ny": ${NY},
  "dx": ${DX},
  "steps": ${STEPS},
  "snapshot_interval": ${SNAPSHOT_INTERVAL},
  "storage_mode": "${STORAGE_MODE}",
  "beta_rb": ${BETA_RB},
  "frg_beta2": ${FRG_BETA2},
  "field_interval": ${FIELD_INTERVAL},
  "field_downsample": ${FIELD_DOWNSAMPLE},
  "conditions": ["blob", "cell-0", "cell-1", "cell-2", "cell-3", "cell-4"],
  "solver_constants_policy": "fixed across all conditions; only init source changes",
  "sim_extra_base": "${SIM_EXTRA_BASE}",
  "readback_thresholds_file": "experiments/scripts/landscape_readback_thresholds.json",
  "landscape_thresholds_file": "experiments/scripts/landscape_readback_thresholds.json"
}
EOF

compile_cell_if_needed() {
  local family="$1"
  local out_dir="${FIELDS_ROOT}/${family}-nx${NX}-ny${NY}"
  if [[ -f "${out_dir}/init_field.npz" ]]; then
    return 0
  fi
  mkdir -p "${out_dir}"
  echo "[RUN] compile ${family}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/build_coherence_landscape.py" \
    --spec "${ROOT_DIR}/configs/landscapes/${family}.json" \
    --nx "${NX}" --ny "${NY}" --dx "${DX}" \
    --out "${out_dir}" \
    > "${out_dir}/compile.log" 2>&1
}

run_condition() {
  local condition="$1"
  local out_dir="${RUNS_ROOT}/${condition}"
  mkdir -p "${out_dir}"

  local sim_extra
  if [[ "${condition}" == "blob" ]]; then
    sim_extra="${SIM_EXTRA_BASE} --init-mode blob"
  else
    compile_cell_if_needed "${condition}"
    local init_field="${FIELDS_ROOT}/${condition}-nx${NX}-ny${NY}/init_field.npz"
    sim_extra="${SIM_EXTRA_BASE} --init-mode field --init-field ${init_field} --init-field-key C0 --init-flux-hints off"
  fi

  echo "[RUN] tierB ${condition}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_readback_tierB.py" \
    --sim-script "${SIM_SCRIPT}" \
    --python-bin "${PYTHON_BIN}" \
    --seed "${SEED}" \
    --nx "${NX}" --ny "${NY}" --dx "${DX}" \
    --snapshot-interval "${SNAPSHOT_INTERVAL}" \
    --storage-mode "${STORAGE_MODE}" \
    --steps "${STEPS}" \
    --beta-rb "${BETA_RB}" \
    --frg-beta2 "${FRG_BETA2}" \
    --field-interval "${FIELD_INTERVAL}" \
    --field-downsample "${FIELD_DOWNSAMPLE}" \
    --thresholds-json "${READBACK_THRESHOLDS}" \
    --out-dir "${out_dir}" \
    --sim-extra-args "${sim_extra}" \
    > "${out_dir}/tierb_driver.log" 2>&1

  local scores_path="${out_dir}/${SIM_STEM}/seed-${SEED}/scores.json"
  if [[ ! -f "${scores_path}" ]]; then
    echo "[ERROR] Missing scores for ${condition}: ${scores_path}" >&2
    exit 1
  fi
}

for condition in "${CONDITIONS[@]}"; do
  run_condition "${condition}"
done

"${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/summarize_landscape_efficacy.py" \
  --runs-root "${RUNS_ROOT}" \
  --sim-stem "${SIM_STEM}" \
  --seed "${SEED}" \
  --conditions "blob,cell-0,cell-1,cell-2,cell-3,cell-4" \
  --thresholds-json "${LANDSCAPE_THRESHOLDS}" \
  --out-dir "${SUMMARY_ROOT}" \
  > "${SUMMARY_ROOT}/summarize.log" 2>&1

cp "${LANDSCAPE_THRESHOLDS}" "${SUMMARY_ROOT}/landscape_thresholds_locked.json"
cp "${READBACK_THRESHOLDS}" "${SUMMARY_ROOT}/readback_thresholds_locked.json"

echo "[DONE] iteration5 efficacy artifacts: ${OUT_ROOT}"
echo "[DONE] summary: ${SUMMARY_ROOT}/comparison_summary.md"
