#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
# shellcheck source=experiments/p18/scripts/_common.sh
source "${SCRIPT_DIR}/_common.sh"

usage() {
  cat <<USAGE
Usage: $(basename "$0") [options]

Claim pipeline wrapper:
  1A -> 1B -> 1C -> 1D -> 2A -> 2C2 -> 2B -> 2D -> 3A -> 3B(claim) -> 3C(claim)

Options:
  --manifest PATH                 Campaign manifest JSON (default: claim synthetic demo)
  --manifest-lock PATH            Pre-locked campaign_manifest.lock.json (mutually exclusive with --manifest)
  --run-id ID                     Explicit run id (default: UTC timestamp + short hash)
  --out-root PATH                 Override run-root parent (default: outputs/p18-delivery/claim/<campaign_id>)
  --profile core|full             Nightly profile (default: full)
  --execution-backend synthetic|simulator
                                  Backend for stage-run (default: synthetic)
  --policy PATH                   Nightly policy JSON (default: experiments/p18/manifests/p18_nightly_policy_v1.json)
  --golden PATH                   Golden nightly digest JSON override (default: policy/sim-family selector)
  --comparison-mode MODE          auto|synthetic_strict_hash|simulator_stage2_set (default: auto)
  --compare-crosspaper-mode MODE  off|mapping_only|verdict_hash (default: policy)
  --python-bin PATH               Python executable (default: venv python)
  --sim-python-bin PATH           Simulator python executable
  --simulator-storage-mode MODE   memory|disk (default: memory)
  --simulator-snapshot-interval N (default: 100)
  --simulator-timeout-seconds N   (default: 0)
  --simulator-require-knob-application
  --retain-last N                 Nightly retention
  --help
USAGE
}

MANIFEST_JSON="${P18_EXAMPLE_CLAIM_SYNTH}"
MANIFEST_LOCK_JSON=""
MANIFEST_SET="0"
MANIFEST_LOCK_SET="0"
RUN_ID=""
OUT_ROOT=""
PROFILE="full"
EXECUTION_BACKEND="synthetic"
POLICY_JSON="${P18_POLICY_JSON_DEFAULT}"
GOLDEN_DIGEST_JSON=""
GOLDEN_SET="0"
COMPARISON_MODE="auto"
COMPARE_CROSSPAPER_MODE=""
PYTHON_BIN="${P18_PYTHON_BIN_DEFAULT}"
SIM_PYTHON_BIN=""
SIMULATOR_STORAGE_MODE="memory"
SIMULATOR_SNAPSHOT_INTERVAL="100"
SIMULATOR_TIMEOUT_SECONDS="0"
SIMULATOR_REQUIRE_KNOB_APPLICATION="0"
RETAIN_LAST=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      MANIFEST_JSON="$2"
      MANIFEST_SET="1"
      shift 2
      ;;
    --manifest-lock)
      MANIFEST_LOCK_JSON="$2"
      MANIFEST_LOCK_SET="1"
      shift 2
      ;;
    --run-id)
      RUN_ID="$2"
      shift 2
      ;;
    --out-root)
      OUT_ROOT="$2"
      shift 2
      ;;
    --profile)
      PROFILE="$2"
      shift 2
      ;;
    --execution-backend)
      EXECUTION_BACKEND="$2"
      shift 2
      ;;
    --policy)
      POLICY_JSON="$2"
      shift 2
      ;;
    --golden)
      GOLDEN_DIGEST_JSON="$2"
      GOLDEN_SET="1"
      shift 2
      ;;
    --comparison-mode)
      COMPARISON_MODE="$2"
      shift 2
      ;;
    --compare-crosspaper-mode)
      COMPARE_CROSSPAPER_MODE="$2"
      shift 2
      ;;
    --python-bin)
      PYTHON_BIN="$2"
      shift 2
      ;;
    --sim-python-bin)
      SIM_PYTHON_BIN="$2"
      shift 2
      ;;
    --simulator-storage-mode)
      SIMULATOR_STORAGE_MODE="$2"
      shift 2
      ;;
    --simulator-snapshot-interval)
      SIMULATOR_SNAPSHOT_INTERVAL="$2"
      shift 2
      ;;
    --simulator-timeout-seconds)
      SIMULATOR_TIMEOUT_SECONDS="$2"
      shift 2
      ;;
    --simulator-require-knob-application)
      SIMULATOR_REQUIRE_KNOB_APPLICATION="1"
      shift
      ;;
    --retain-last)
      RETAIN_LAST="$2"
      shift 2
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      p18_die "Unknown option: $1"
      ;;
  esac
done

if [[ "${MANIFEST_SET}" == "1" && "${MANIFEST_LOCK_SET}" == "1" ]]; then
  p18_die "Use either --manifest-lock or --manifest, not both."
fi

SOURCE_MANIFEST="${MANIFEST_JSON}"
if [[ "${MANIFEST_LOCK_SET}" == "1" ]]; then
  SOURCE_MANIFEST="${MANIFEST_LOCK_JSON}"
fi
CAMPAIGN_ID="$(p18_campaign_id_from_manifest "${SOURCE_MANIFEST}")"

if [[ -z "${OUT_ROOT}" ]]; then
  OUT_ROOT="$(p18_default_out_root "claim" "${CAMPAIGN_ID}")"
fi
if [[ -z "${RUN_ID}" ]]; then
  RUN_ID="$(p18_make_run_id "${SOURCE_MANIFEST}")"
fi

CMD=(
  "${PYTHON_BIN}" "${P18_NIGHTLY_RUNNER}"
  --mode claim
  --policy-json "${POLICY_JSON}"
  --out-root "${OUT_ROOT}"
  --run-id "${RUN_ID}"
  --python-bin "${PYTHON_BIN}"
  --profile "${PROFILE}"
  --comparison-mode "${COMPARISON_MODE}"
  --execution-backend "${EXECUTION_BACKEND}"
)
if [[ "${GOLDEN_SET}" == "1" ]]; then
  CMD+=(--golden-digest-json "${GOLDEN_DIGEST_JSON}")
fi

if [[ "${MANIFEST_LOCK_SET}" == "1" ]]; then
  CMD+=(--manifest-lock-json "${MANIFEST_LOCK_JSON}")
else
  CMD+=(--manifest-json "${MANIFEST_JSON}")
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

echo "[P18-CLAIM] campaign_id=${CAMPAIGN_ID}"
echo "[P18-CLAIM] source_manifest=${SOURCE_MANIFEST}"
echo "[P18-CLAIM] out_root=${OUT_ROOT}"
echo "[P18-CLAIM] run_id=${RUN_ID}"
"${CMD[@]}"

RUN_ROOT="${OUT_ROOT}/${RUN_ID}"
p18_print_nightly_artifacts "${RUN_ROOT}"
