#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_DIR="${ROOT_DIR}/outputs/v17-iter1-baseline"
mkdir -p "${OUT_DIR}/v17-off"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

SIM_V17_SCRIPT="${SIM_V17_SCRIPT:-simulations/active/simulation-v17-cuda.py}"
if [[ ! -f "${ROOT_DIR}/${SIM_V17_SCRIPT}" ]]; then
  echo "[ERROR] Missing v17 script: ${SIM_V17_SCRIPT}" >&2
  exit 1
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

ROTATION_MODE="${ROTATION_MODE:-off}"
ROT_OMEGA="${ROT_OMEGA:-0.5}"
ROT_SIGMA="${ROT_SIGMA:-0.05}"
ROT_CAP_SPEED="${ROT_CAP_SPEED:-auto}"
ROT_CORE_RADIUS="${ROT_CORE_RADIUS:-0.0}"
ROT_WARMUP_STEPS="${ROT_WARMUP_STEPS:-0}"
ROT_WARMUP_RAMP="${ROT_WARMUP_RAMP:-0}"
ROT_WARMUP_DECAY="${ROT_WARMUP_DECAY:-0}"
ROT_MEMORY_GAMMA="${ROT_MEMORY_GAMMA:-0.05}"
ROT_SEED_KIND="${ROT_SEED_KIND:-ring}"
ROT_SEED_CENTER="${ROT_SEED_CENTER:-auto_com}"
ROT_SEED_STRENGTH="${ROT_SEED_STRENGTH:-1.0}"
ROT_SEED_RADIUS="${ROT_SEED_RADIUS:-0.32}"
ROT_SEED_WIDTH="${ROT_SEED_WIDTH:-0.03}"
ROT_VORTEX_JSON="${ROT_VORTEX_JSON:-}"
V17_BASELINE_EXTRA_ARGS="${V17_BASELINE_EXTRA_ARGS:-}"

if [[ "${ROTATION_MODE}" != "off" ]]; then
  echo "[ERROR] Iteration-1 baseline freeze requires ROTATION_MODE=off." >&2
  exit 1
fi

V17_EXTRA_ARGS=()
if [[ -n "${V17_BASELINE_EXTRA_ARGS}" ]]; then
  read -r -a V17_EXTRA_ARGS <<<"${V17_BASELINE_EXTRA_ARGS}"
fi

ROT_JSON_ARGS=()
if [[ -n "${ROT_VORTEX_JSON}" ]]; then
  ROT_JSON_ARGS=(--rot-vortex-json "${ROT_VORTEX_JSON}")
  ROT_VORTEX_JSON_JSON="\"${ROT_VORTEX_JSON}\""
else
  ROT_VORTEX_JSON_JSON="null"
fi

echo "[RUN] v17 rotation-off baseline freeze"
(cd "${ROOT_DIR}" && "${PYTHON_BIN}" "${SIM_V17_SCRIPT}" \
  --headless \
  --headless-steps "${HEADLESS_STEPS}" \
  --nx "${NX}" --ny "${NY}" --dx "${DX}" \
  --seed "${SEED}" \
  --snapshot-interval "${SNAPSHOT_INTERVAL}" \
  --storage-mode "${STORAGE_MODE}" \
  --fps "${FPS}" \
  --animate-interval "${ANIMATE_INTERVAL}" \
  --closure-mode soft \
  --nonlocal-mode off \
  --domain-mode fixed \
  --rotation-mode "${ROTATION_MODE}" \
  --rot-omega "${ROT_OMEGA}" \
  --rot-sigma "${ROT_SIGMA}" \
  --rot-cap-speed "${ROT_CAP_SPEED}" \
  --rot-core-radius "${ROT_CORE_RADIUS}" \
  --rot-warmup-steps "${ROT_WARMUP_STEPS}" \
  --rot-warmup-ramp "${ROT_WARMUP_RAMP}" \
  --rot-warmup-decay "${ROT_WARMUP_DECAY}" \
  --rot-memory-gamma "${ROT_MEMORY_GAMMA}" \
  --rot-seed-kind "${ROT_SEED_KIND}" \
  --rot-seed-center "${ROT_SEED_CENTER}" \
  --rot-seed-strength "${ROT_SEED_STRENGTH}" \
  --rot-seed-radius "${ROT_SEED_RADIUS}" \
  --rot-seed-width "${ROT_SEED_WIDTH}" \
  "${ROT_JSON_ARGS[@]}" \
  "${V17_EXTRA_ARGS[@]}") >"${OUT_DIR}/v17-off/run.log" 2>&1

if [[ -f "${ROOT_DIR}/simulation_output.mp4" ]]; then
  mv "${ROOT_DIR}/simulation_output.mp4" "${OUT_DIR}/v17-off/simulation_output.mp4"
elif [[ -f "${ROOT_DIR}/simulation_output.gif" ]]; then
  mv "${ROOT_DIR}/simulation_output.gif" "${OUT_DIR}/v17-off/simulation_output.gif"
else
  echo "[WARN] v17-off: no animation output file found" >>"${OUT_DIR}/v17-off/run.log"
fi
tail -n 8 "${OUT_DIR}/v17-off/run.log" >"${OUT_DIR}/v17-off/tail.txt"

cat >"${OUT_DIR}/envelope_lock.json" <<JSON
{
  "iteration": "v17-iter1",
  "sim_script": "${SIM_V17_SCRIPT}",
  "seed": ${SEED},
  "nx": ${NX},
  "ny": ${NY},
  "dx": ${DX},
  "headless_steps": ${HEADLESS_STEPS},
  "snapshot_interval": ${SNAPSHOT_INTERVAL},
  "storage_mode": "${STORAGE_MODE}",
  "closure_mode": "soft",
  "nonlocal_mode": "off",
  "domain_mode": "fixed",
  "rotation_mode": "${ROTATION_MODE}",
  "rotation_cli_contract": {
    "canonical_prefix": "--rot-*",
    "flags": [
      "--rotation-mode",
      "--rot-omega",
      "--rot-sigma",
      "--rot-cap-speed",
      "--rot-core-radius",
      "--rot-warmup-steps",
      "--rot-warmup-ramp",
      "--rot-warmup-decay",
      "--rot-memory-gamma",
      "--rot-seed-kind",
      "--rot-seed-center",
      "--rot-seed-strength",
      "--rot-seed-radius",
      "--rot-seed-width",
      "--rot-vortex-json"
    ]
  },
  "rotation_defaults_locked": {
    "rot_omega": ${ROT_OMEGA},
    "rot_sigma": ${ROT_SIGMA},
    "rot_cap_speed": "${ROT_CAP_SPEED}",
    "rot_core_radius": ${ROT_CORE_RADIUS},
    "rot_warmup_steps": ${ROT_WARMUP_STEPS},
    "rot_warmup_ramp": ${ROT_WARMUP_RAMP},
    "rot_warmup_decay": ${ROT_WARMUP_DECAY},
    "rot_memory_gamma": ${ROT_MEMORY_GAMMA},
    "rot_seed_kind": "${ROT_SEED_KIND}",
    "rot_seed_center": "${ROT_SEED_CENTER}",
    "rot_seed_strength": ${ROT_SEED_STRENGTH},
    "rot_seed_radius": ${ROT_SEED_RADIUS},
    "rot_seed_width": ${ROT_SEED_WIDTH},
    "rot_vortex_json": ${ROT_VORTEX_JSON_JSON}
  }
}
JSON

echo "[DONE] v17 baseline artifacts stored under ${OUT_DIR}"
