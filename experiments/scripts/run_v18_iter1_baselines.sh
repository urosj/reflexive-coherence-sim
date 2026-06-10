#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_DIR="${ROOT_DIR}/outputs/v18-iter1-baseline"
mkdir -p "${OUT_DIR}/v16-ref" "${OUT_DIR}/v18-off"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

SIM_V16_SCRIPT="${SIM_V16_SCRIPT:-simulations/active/simulation-v16-cuda.py}"
SIM_V18_SCRIPT="${SIM_V18_SCRIPT:-simulations/active/simulation-v18-cuda.py}"
if [[ ! -f "${ROOT_DIR}/${SIM_V16_SCRIPT}" ]]; then
  echo "[ERROR] Missing v16 script: ${SIM_V16_SCRIPT}" >&2
  exit 1
fi
if [[ ! -f "${ROOT_DIR}/${SIM_V18_SCRIPT}" ]]; then
  echo "[ERROR] Missing v18 script: ${SIM_V18_SCRIPT}" >&2
  exit 1
fi

SEED="${SEED:-1}"
NX="${NX:-64}"
NY="${NY:-64}"
DX="${DX:-0.1}"
HEADLESS_STEPS="${HEADLESS_STEPS:-120}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-30}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
FPS="${FPS:-10}"
ANIMATE_INTERVAL="${ANIMATE_INTERVAL:-100}"

CLOSURE_MODE="${CLOSURE_MODE:-soft}"
NONLOCAL_MODE="${NONLOCAL_MODE:-off}"
DOMAIN_MODE="${DOMAIN_MODE:-fixed}"
OPERATOR_DIAGNOSTICS="${OPERATOR_DIAGNOSTICS:-1}"
OPERATOR_DIAGNOSTICS_INTERVAL="${OPERATOR_DIAGNOSTICS_INTERVAL:-10}"

HOMEOSTAT_MODE="${HOMEOSTAT_MODE:-off}"
HOMEOSTAT_TARGET="${HOMEOSTAT_TARGET:-A_active}"
HOMEOSTAT_SETPOINT="${HOMEOSTAT_SETPOINT:-init}"
HOMEOSTAT_GAIN="${HOMEOSTAT_GAIN:-0.0}"
HOMEOSTAT_CAP="${HOMEOSTAT_CAP:-0.0}"
HOMEOSTAT_EMA_GAMMA="${HOMEOSTAT_EMA_GAMMA:-0.05}"
HOMEOSTAT_SOURCE_SHAPE="${HOMEOSTAT_SOURCE_SHAPE:-mask_high}"
HOMEOSTAT_SOURCE_CAP="${HOMEOSTAT_SOURCE_CAP:-0.0}"
HOMEOSTAT_SOURCE_BALANCE="${HOMEOSTAT_SOURCE_BALANCE:-global}"
MORPH_TOL="${MORPH_TOL:-1e-12}"

V16_BASELINE_EXTRA_ARGS="${V16_BASELINE_EXTRA_ARGS:-}"
V18_BASELINE_EXTRA_ARGS="${V18_BASELINE_EXTRA_ARGS:-}"

if [[ "${HOMEOSTAT_MODE}" != "off" ]]; then
  echo "[ERROR] Iteration-1 baseline freeze requires HOMEOSTAT_MODE=off." >&2
  exit 1
fi

V16_EXTRA_ARGS=()
if [[ -n "${V16_BASELINE_EXTRA_ARGS}" ]]; then
  read -r -a V16_EXTRA_ARGS <<<"${V16_BASELINE_EXTRA_ARGS}"
fi

V18_EXTRA_ARGS=()
if [[ -n "${V18_BASELINE_EXTRA_ARGS}" ]]; then
  read -r -a V18_EXTRA_ARGS <<<"${V18_BASELINE_EXTRA_ARGS}"
fi

OP_ARGS=()
if [[ "${OPERATOR_DIAGNOSTICS}" != "0" ]]; then
  OP_ARGS+=(--operator-diagnostics --operator-diagnostics-interval "${OPERATOR_DIAGNOSTICS_INTERVAL}")
fi

extract_telemetry_path() {
  local log_file="$1"
  local out
  out="$(grep -E '^\[TELEMETRY\] hook_stream=' "${log_file}" | tail -n 1 | cut -d'=' -f2- || true)"
  if [[ -z "${out}" ]]; then
    return 1
  fi
  if [[ "${out}" = /* ]]; then
    printf '%s\n' "${out}"
  else
    printf '%s\n' "${ROOT_DIR}/${out}"
  fi
}

run_lane() {
  local lane_name="$1"
  local log_file="$2"
  shift 2

  echo "[RUN] ${lane_name}"
  (cd "${ROOT_DIR}" && RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=0 "$@") >"${log_file}" 2>&1

  if [[ -f "${ROOT_DIR}/simulation_output.mp4" ]]; then
    mv "${ROOT_DIR}/simulation_output.mp4" "${OUT_DIR}/${lane_name}/simulation_output.mp4"
  elif [[ -f "${ROOT_DIR}/simulation_output.gif" ]]; then
    mv "${ROOT_DIR}/simulation_output.gif" "${OUT_DIR}/${lane_name}/simulation_output.gif"
  else
    echo "[WARN] ${lane_name}: no animation output file found" >>"${log_file}"
  fi

  tail -n 12 "${log_file}" >"${OUT_DIR}/${lane_name}/tail.txt"
}

run_lane \
  "v16-ref" \
  "${OUT_DIR}/v16-ref/run.log" \
  "${PYTHON_BIN}" "${SIM_V16_SCRIPT}" \
  --headless \
  --no-vispy \
  --headless-steps "${HEADLESS_STEPS}" \
  --nx "${NX}" --ny "${NY}" --dx "${DX}" \
  --seed "${SEED}" \
  --snapshot-interval "${SNAPSHOT_INTERVAL}" \
  --storage-mode "${STORAGE_MODE}" \
  --fps "${FPS}" \
  --animate-interval "${ANIMATE_INTERVAL}" \
  --closure-mode "${CLOSURE_MODE}" \
  --nonlocal-mode "${NONLOCAL_MODE}" \
  --domain-mode "${DOMAIN_MODE}" \
  "${OP_ARGS[@]}" \
  "${V16_EXTRA_ARGS[@]}"

run_lane \
  "v18-off" \
  "${OUT_DIR}/v18-off/run.log" \
  "${PYTHON_BIN}" "${SIM_V18_SCRIPT}" \
  --headless \
  --no-vispy \
  --headless-steps "${HEADLESS_STEPS}" \
  --nx "${NX}" --ny "${NY}" --dx "${DX}" \
  --seed "${SEED}" \
  --snapshot-interval "${SNAPSHOT_INTERVAL}" \
  --storage-mode "${STORAGE_MODE}" \
  --fps "${FPS}" \
  --animate-interval "${ANIMATE_INTERVAL}" \
  --closure-mode "${CLOSURE_MODE}" \
  --nonlocal-mode "${NONLOCAL_MODE}" \
  --domain-mode "${DOMAIN_MODE}" \
  "${OP_ARGS[@]}" \
  --homeostat-mode "${HOMEOSTAT_MODE}" \
  --homeostat-target "${HOMEOSTAT_TARGET}" \
  --homeostat-setpoint "${HOMEOSTAT_SETPOINT}" \
  --homeostat-gain "${HOMEOSTAT_GAIN}" \
  --homeostat-cap "${HOMEOSTAT_CAP}" \
  --homeostat-ema-gamma "${HOMEOSTAT_EMA_GAMMA}" \
  --homeostat-source-shape "${HOMEOSTAT_SOURCE_SHAPE}" \
  --homeostat-source-cap "${HOMEOSTAT_SOURCE_CAP}" \
  --homeostat-source-balance "${HOMEOSTAT_SOURCE_BALANCE}" \
  "${V18_EXTRA_ARGS[@]}"

V16_TELEMETRY="$(extract_telemetry_path "${OUT_DIR}/v16-ref/run.log" || true)"
V18_TELEMETRY="$(extract_telemetry_path "${OUT_DIR}/v18-off/run.log" || true)"

if [[ -z "${V16_TELEMETRY}" || ! -f "${V16_TELEMETRY}" ]]; then
  echo "[ERROR] Could not resolve v16 telemetry path from run.log" >&2
  exit 1
fi
if [[ -z "${V18_TELEMETRY}" || ! -f "${V18_TELEMETRY}" ]]; then
  echo "[ERROR] Could not resolve v18 telemetry path from run.log" >&2
  exit 1
fi

cp "${V16_TELEMETRY}" "${OUT_DIR}/v16-ref/hook_stream.jsonl"
cp "${V18_TELEMETRY}" "${OUT_DIR}/v18-off/hook_stream.jsonl"

"${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/homeostat_iter1_parity.py" \
  --v16-telemetry "${OUT_DIR}/v16-ref/hook_stream.jsonl" \
  --v18-telemetry "${OUT_DIR}/v18-off/hook_stream.jsonl" \
  --out-dir "${OUT_DIR}" \
  --morph-tol "${MORPH_TOL}"

cat >"${OUT_DIR}/v16-ref/command.txt" <<CMD
${PYTHON_BIN} ${SIM_V16_SCRIPT} --headless --no-vispy --headless-steps ${HEADLESS_STEPS} --nx ${NX} --ny ${NY} --dx ${DX} --seed ${SEED} --snapshot-interval ${SNAPSHOT_INTERVAL} --storage-mode ${STORAGE_MODE} --fps ${FPS} --animate-interval ${ANIMATE_INTERVAL} --closure-mode ${CLOSURE_MODE} --nonlocal-mode ${NONLOCAL_MODE} --domain-mode ${DOMAIN_MODE} ${OP_ARGS[*]} ${V16_BASELINE_EXTRA_ARGS}
CMD

cat >"${OUT_DIR}/v18-off/command.txt" <<CMD
${PYTHON_BIN} ${SIM_V18_SCRIPT} --headless --no-vispy --headless-steps ${HEADLESS_STEPS} --nx ${NX} --ny ${NY} --dx ${DX} --seed ${SEED} --snapshot-interval ${SNAPSHOT_INTERVAL} --storage-mode ${STORAGE_MODE} --fps ${FPS} --animate-interval ${ANIMATE_INTERVAL} --closure-mode ${CLOSURE_MODE} --nonlocal-mode ${NONLOCAL_MODE} --domain-mode ${DOMAIN_MODE} ${OP_ARGS[*]} --homeostat-mode ${HOMEOSTAT_MODE} --homeostat-target ${HOMEOSTAT_TARGET} --homeostat-setpoint ${HOMEOSTAT_SETPOINT} --homeostat-gain ${HOMEOSTAT_GAIN} --homeostat-cap ${HOMEOSTAT_CAP} --homeostat-ema-gamma ${HOMEOSTAT_EMA_GAMMA} --homeostat-source-shape ${HOMEOSTAT_SOURCE_SHAPE} --homeostat-source-cap ${HOMEOSTAT_SOURCE_CAP} --homeostat-source-balance ${HOMEOSTAT_SOURCE_BALANCE} ${V18_BASELINE_EXTRA_ARGS}
CMD

"${PYTHON_BIN}" - <<PY
import json
from pathlib import Path

out_dir = Path(${OUT_DIR@Q})
v16_pack = json.loads((out_dir / "v16_summary_pack.json").read_text(encoding="utf-8"))
v18_pack = json.loads((out_dir / "v18_off_summary_pack.json").read_text(encoding="utf-8"))
parity = json.loads((out_dir / "off_parity_report.json").read_text(encoding="utf-8"))

manifest = {
    "iteration": "paper17-iter1",
    "purpose": "v18 scaffold + off-parity freeze",
    "scripts": {
        "v16_sim": ${SIM_V16_SCRIPT@Q},
        "v18_sim": ${SIM_V18_SCRIPT@Q},
        "parity_summary_script": "experiments/scripts/homeostat_iter1_parity.py",
    },
    "envelope": {
        "seed": int(${SEED}),
        "nx": int(${NX}),
        "ny": int(${NY}),
        "dx": float(${DX}),
        "headless_steps": int(${HEADLESS_STEPS}),
        "snapshot_interval": int(${SNAPSHOT_INTERVAL}),
        "storage_mode": ${STORAGE_MODE@Q},
        "fps": int(${FPS}),
        "animate_interval": int(${ANIMATE_INTERVAL}),
        "closure_mode": ${CLOSURE_MODE@Q},
        "nonlocal_mode": ${NONLOCAL_MODE@Q},
        "domain_mode": ${DOMAIN_MODE@Q},
        "operator_diagnostics": (${OPERATOR_DIAGNOSTICS@Q} != "0"),
        "operator_diagnostics_interval": int(${OPERATOR_DIAGNOSTICS_INTERVAL}),
    },
    "homeostat_contract": {
        "required_mode_for_baseline": "off",
        "mode": ${HOMEOSTAT_MODE@Q},
        "target": ${HOMEOSTAT_TARGET@Q},
        "setpoint": ${HOMEOSTAT_SETPOINT@Q},
        "gain": float(${HOMEOSTAT_GAIN}),
        "cap": float(${HOMEOSTAT_CAP}),
        "ema_gamma": float(${HOMEOSTAT_EMA_GAMMA}),
        "source_shape": ${HOMEOSTAT_SOURCE_SHAPE@Q},
        "source_cap": float(${HOMEOSTAT_SOURCE_CAP}),
        "source_balance": ${HOMEOSTAT_SOURCE_BALANCE@Q},
    },
    "dt_witness": {
        "v16": {
            "policy": v16_pack.get("dt_policy"),
            "summary": v16_pack.get("dt_summary"),
        },
        "v18": {
            "policy": v18_pack.get("dt_policy"),
            "summary": v18_pack.get("dt_summary"),
        },
    },
    "artifacts": {
        "v16_run_log": str((out_dir / "v16-ref" / "run.log").resolve()),
        "v18_run_log": str((out_dir / "v18-off" / "run.log").resolve()),
        "v16_telemetry": str((out_dir / "v16-ref" / "hook_stream.jsonl").resolve()),
        "v18_telemetry": str((out_dir / "v18-off" / "hook_stream.jsonl").resolve()),
        "v16_summary_pack": str((out_dir / "v16_summary_pack.json").resolve()),
        "v18_off_summary_pack": str((out_dir / "v18_off_summary_pack.json").resolve()),
        "off_parity_report": str((out_dir / "off_parity_report.json").resolve()),
    },
    "off_parity_checks": parity.get("checks", {}),
}

(out_dir / "envelope_lock.json").write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
print(f"[LOCK] envelope_lock={out_dir / 'envelope_lock.json'}")
PY

echo "[DONE] v18 Iteration-1 baseline artifacts stored under ${OUT_DIR}"
