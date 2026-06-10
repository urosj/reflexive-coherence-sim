#!/usr/bin/env bash
set -euo pipefail

P18_COMMON_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
P18_ROOT_DIR="$(cd "${P18_COMMON_DIR}/../../.." && pwd)"

if [[ -x "${P18_ROOT_DIR}/venv/bin/python" ]]; then
  P18_PYTHON_BIN_DEFAULT="${P18_ROOT_DIR}/venv/bin/python"
else
  P18_PYTHON_BIN_DEFAULT="python"
fi

P18_NIGHTLY_RUNNER="${P18_ROOT_DIR}/experiments/scripts/run_p18_nightly_smoke.py"
P18_MANIFESTS_DIR="${P18_ROOT_DIR}/experiments/p18/manifests"

P18_POLICY_JSON_DEFAULT="${P18_MANIFESTS_DIR}/p18_nightly_policy_v1.json"
P18_GOLDEN_CLAIM_DEFAULT="${P18_MANIFESTS_DIR}/p18_golden_nightly_digest_v1.json"
P18_GOLDEN_SIM_MICRO_DEFAULT="${P18_MANIFESTS_DIR}/p18_golden_nightly_digest_sim_micro_v1.json"
P18_GOLDEN_EXPLORE_DEFAULT="${P18_MANIFESTS_DIR}/p18_golden_nightly_digest_explore_runtime_v1.json"

P18_EXAMPLE_CLAIM_SYNTH="${P18_MANIFESTS_DIR}/examples/p18_claim_synthetic_demo.json"
P18_EXAMPLE_CLAIM_SIM_MICRO="${P18_MANIFESTS_DIR}/examples/p18_sim_micro_claim_demo.json"
P18_EXAMPLE_EXPLORE_SIM="${P18_MANIFESTS_DIR}/examples/p18_sim_explore_demo.json"

p18_die() {
  echo "[P18][ERROR] $*" >&2
  exit 2
}

p18_campaign_id_from_manifest() {
  local manifest_path="$1"
  if [[ ! -f "${manifest_path}" ]]; then
    p18_die "Manifest path not found: ${manifest_path}"
  fi
  "${P18_PYTHON_BIN_DEFAULT}" - "${manifest_path}" <<'PY'
import json
import pathlib
import sys

path = pathlib.Path(sys.argv[1]).resolve()
try:
    payload = json.loads(path.read_text(encoding='utf-8'))
except Exception:
    print(path.stem)
    raise SystemExit(0)
if isinstance(payload, dict) and str(payload.get('campaign_id') or '').strip():
    print(str(payload.get('campaign_id')).strip())
else:
    print(path.stem)
PY
}

p18_make_run_id() {
  local source_path="$1"
  local stamp
  local short_hash
  stamp="$(date -u +%Y%m%d-%H%M%S)"
  if [[ -f "${source_path}" ]]; then
    short_hash="$(sha256sum "${source_path}" | awk '{print substr($1,1,8)}')"
  else
    short_hash="$(printf '%s' "${source_path}" | sha256sum | awk '{print substr($1,1,8)}')"
  fi
  echo "${stamp}-${short_hash}"
}

p18_default_out_root() {
  local mode="$1"
  local campaign_id="$2"
  echo "${P18_ROOT_DIR}/outputs/p18-delivery/${mode}/${campaign_id}"
}

p18_print_nightly_artifacts() {
  local run_root="$1"
  echo "[P18] run_root=${run_root}"
  echo "[P18] campaign_root=${run_root}/campaign"
  echo "[P18] nightly_done=${run_root}/reports/3C.done.json"
  echo "[P18] nightly_digest=${run_root}/nightly_digest.json"
  echo "[P18] nightly_diff=${run_root}/nightly_digest_diff.json"
  echo "[P18] crosspaper_done=${run_root}/campaign/reports/3B.done.json"
  echo "[P18] campaign_digest=${run_root}/campaign/reports/campaign_digest.json"
  echo "[P18] promotion_report=${run_root}/campaign/reports/promotion_report.json"
}
