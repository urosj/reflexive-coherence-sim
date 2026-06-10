#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
cd "${ROOT_DIR}"

PYTHON_BIN="${PYTHON_BIN:-./venv/bin/python}"
SIM_SCRIPT="${SIM_SCRIPT:-simulations/active/simulation-v16-cuda.py}"
OUT_DIR="${OUT_DIR:-outputs/field-persistence-smoke}"
INCLUDE_ADAPTIVE_STRESS="${INCLUDE_ADAPTIVE_STRESS:-0}"
ADAPTIVE_STRESS_PRESET="${ADAPTIVE_STRESS_PRESET:-default}"
ADAPTIVE_STRESS_ARGS="${ADAPTIVE_STRESS_ARGS:-}"
EXPECTED_MIN_MASK_UPDATE_EVENTS="${EXPECTED_MIN_MASK_UPDATE_EVENTS:-1}"
EXPECTED_MIN_MASK_CHURN_MAX="${EXPECTED_MIN_MASK_CHURN_MAX:-0.01}"
STRICT_STRESS_DYNAMICS="${STRICT_STRESS_DYNAMICS:-0}"

mkdir -p "${OUT_DIR}"

if [[ -z "${ADAPTIVE_STRESS_ARGS}" ]]; then
  case "${ADAPTIVE_STRESS_PRESET}" in
    default)
      ADAPTIVE_STRESS_ARGS="--domain-mode adaptive --nonlocal-mode on --domain-adapt-interval 50 --domain-adapt-strength 0.3 --activity 0.65"
      ;;
    force-contractile)
      ADAPTIVE_STRESS_ARGS="--domain-mode adaptive --nonlocal-mode on --domain-adapt-interval 5 --domain-adapt-strength 1.0 --activity 0.95"
      ;;
    *)
      echo "[ERROR] Unknown ADAPTIVE_STRESS_PRESET='${ADAPTIVE_STRESS_PRESET}'. Use: default, force-contractile."
      exit 2
      ;;
  esac
fi

cmd=(
  "${PYTHON_BIN}" experiments/scripts/run_field_persistence_ablation.py
  --python-bin "${PYTHON_BIN}"
  --sim-script "${SIM_SCRIPT}"
  --out-dir "${OUT_DIR}"
  --steps "${STEPS:-80}"
  --nx "${NX:-128}"
  --ny "${NY:-128}"
  --dx "${DX:-0.1}"
  --seed "${SEED:-1}"
  --snapshot-interval "${SNAPSHOT_INTERVAL:-20}"
  --storage-mode "${STORAGE_MODE:-memory}"
  --field-interval "${FIELD_INTERVAL:-10}"
  --field-downsample "${FIELD_DOWNSAMPLE:-2}"
  --sim-extra-args "${SIM_EXTRA_ARGS:---closure-mode soft}"
  --domain-modes "fixed,adaptive"
  --nonlocal-modes "off,on"
  --continue-on-error
)

if [[ "${INCLUDE_ADAPTIVE_STRESS}" == "1" ]]; then
  echo "[adaptive-stress] preset=${ADAPTIVE_STRESS_PRESET} args='${ADAPTIVE_STRESS_ARGS}'"
  cmd+=(--extra-case "adaptive-stress::${ADAPTIVE_STRESS_ARGS}")
fi

"${cmd[@]}"

if [[ "${INCLUDE_ADAPTIVE_STRESS}" == "1" ]]; then
  "${PYTHON_BIN}" - <<'PY'
import json
import os
import pathlib
import sys

out_dir = pathlib.Path(os.environ["OUT_DIR"])
summary_json = out_dir / "summary.json"
if not summary_json.exists():
    print(f"[WARN] adaptive-stress check skipped: missing {summary_json}")
    sys.exit(0)

rows = json.loads(summary_json.read_text(encoding="utf-8")).get("rows", [])
row = None
for r in rows:
    if str(r.get("case")) == "adaptive-stress":
        row = r
        break

if row is None:
    print("[WARN] adaptive-stress check skipped: no adaptive-stress row in summary.json")
    sys.exit(0)

min_updates = int(float(os.environ.get("EXPECTED_MIN_MASK_UPDATE_EVENTS", "1")))
min_churn = float(os.environ.get("EXPECTED_MIN_MASK_CHURN_MAX", "0.01"))
strict = str(os.environ.get("STRICT_STRESS_DYNAMICS", "0")) == "1"

updates = int(float(row.get("fp_mask_update_events") or 0))
churn_max = float(row.get("mask_churn_max") or 0.0)

ok = (updates >= min_updates) and (churn_max >= min_churn)
if ok:
    print(
        "[adaptive-stress-check] pass "
        f"(fp_mask_update_events={updates} >= {min_updates}, "
        f"mask_churn_max={churn_max:.6g} >= {min_churn:.6g})"
    )
else:
    msg = (
        "[adaptive-stress-check] unmet expected dynamics "
        f"(fp_mask_update_events={updates} vs min {min_updates}, "
        f"mask_churn_max={churn_max:.6g} vs min {min_churn:.6g})"
    )
    if strict:
        raise SystemExit(msg)
    print(f"[WARN] {msg}")
PY
fi

echo "[DONE] Field persistence smoke artifacts at ${OUT_DIR}"
