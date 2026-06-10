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

MANIFEST_JSON="${MANIFEST_JSON:-${ROOT_DIR}/experiments/scripts/manifests/p18_campaign_manifest_v1.iter2a.example.json}"
POLICY_JSON="${POLICY_JSON:-${ROOT_DIR}/experiments/scripts/manifests/p18_nightly_policy_v1.json}"
GOLDEN_DIGEST_JSON="${GOLDEN_DIGEST_JSON:-${ROOT_DIR}/experiments/scripts/manifests/p18_golden_nightly_digest_v1.json}"
OUT_ROOT="${OUT_ROOT:-${ROOT_DIR}/outputs/p18-nightly}"
RUN_ID="${RUN_ID:-}"
PROFILE="${PROFILE:-core}"
COMPARISON_MODE="${COMPARISON_MODE:-auto}"
COMPARE_CROSSPAPER_MODE="${COMPARE_CROSSPAPER_MODE:-}"
RETAIN_LAST="${RETAIN_LAST:-}"
EXECUTION_BACKEND="${EXECUTION_BACKEND:-synthetic}"
SIM_PYTHON_BIN="${SIM_PYTHON_BIN:-}"
SIMULATOR_STORAGE_MODE="${SIMULATOR_STORAGE_MODE:-memory}"
SIMULATOR_SNAPSHOT_INTERVAL="${SIMULATOR_SNAPSHOT_INTERVAL:-100}"
SIMULATOR_TIMEOUT_SECONDS="${SIMULATOR_TIMEOUT_SECONDS:-0}"
SIMULATOR_REQUIRE_KNOB_APPLICATION="${SIMULATOR_REQUIRE_KNOB_APPLICATION:-0}"

CMD=(
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_p18_nightly_smoke.py"
  --manifest-json "${MANIFEST_JSON}"
  --policy-json "${POLICY_JSON}"
  --golden-digest-json "${GOLDEN_DIGEST_JSON}"
  --out-root "${OUT_ROOT}"
  --python-bin "${PYTHON_BIN}"
  --profile "${PROFILE}"
  --comparison-mode "${COMPARISON_MODE}"
  --execution-backend "${EXECUTION_BACKEND}"
)

if [[ -n "${RUN_ID}" ]]; then
  CMD+=(--run-id "${RUN_ID}")
fi
if [[ -n "${COMPARE_CROSSPAPER_MODE}" ]]; then
  CMD+=(--compare-crosspaper-mode "${COMPARE_CROSSPAPER_MODE}")
fi
if [[ -n "${RETAIN_LAST}" ]]; then
  CMD+=(--retain-last "${RETAIN_LAST}")
fi
if [[ -n "${SIM_PYTHON_BIN}" ]]; then
  CMD+=(--sim-python-bin "${SIM_PYTHON_BIN}")
fi
if [[ "${EXECUTION_BACKEND}" == "simulator" ]]; then
  CMD+=(--simulator-storage-mode "${SIMULATOR_STORAGE_MODE}")
  CMD+=(--simulator-snapshot-interval "${SIMULATOR_SNAPSHOT_INTERVAL}")
  CMD+=(--simulator-timeout-seconds "${SIMULATOR_TIMEOUT_SECONDS}")
  if [[ "${SIMULATOR_REQUIRE_KNOB_APPLICATION}" == "1" ]]; then
    CMD+=(--simulator-require-knob-application)
  fi
fi

echo "[P18-NIGHTLY] manifest=${MANIFEST_JSON}"
echo "[P18-NIGHTLY] policy=${POLICY_JSON}"
echo "[P18-NIGHTLY] golden=${GOLDEN_DIGEST_JSON}"
echo "[P18-NIGHTLY] out_root=${OUT_ROOT}"
echo "[P18-NIGHTLY] profile=${PROFILE}"
echo "[P18-NIGHTLY] execution_backend=${EXECUTION_BACKEND}"
if [[ -n "${RETAIN_LAST}" ]]; then
  echo "[P18-NIGHTLY] retain_last=${RETAIN_LAST}"
fi
"${CMD[@]}"
