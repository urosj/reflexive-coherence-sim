#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_ROOT="${ROOT_DIR}/outputs/p15-iter4-k-diagnostics"
mkdir -p "${OUT_ROOT}"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

NX="${NX:-256}"
NY="${NY:-256}"
DX="${DX:-0.1}"
HOTSPOT_QUANTILE="${HOTSPOT_QUANTILE:-0.93}"
XI_OVERLAP_MIN="${XI_OVERLAP_MIN:-0.80}"

SUMMARY_TSV="${OUT_ROOT}/k_terms_summary_nx${NX}_ny${NY}.tsv"
echo -e "family\tlambda_rms\txi_rms\tzeta_available\txi_hotspot_overlap\txi_gate_pass" > "${SUMMARY_TSV}"

for family in cell-0 cell-1 cell-2 cell-3 cell-4; do
  spec="${ROOT_DIR}/configs/landscapes/${family}.json"
  cell_dir="${OUT_ROOT}/${family}-nx${NX}-ny${NY}"
  mkdir -p "${cell_dir}"

  echo "[RUN] compile ${family}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/build_coherence_landscape.py" \
    --spec "${spec}" --nx "${NX}" --ny "${NY}" --dx "${DX}" --out "${cell_dir}" \
    > "${cell_dir}/compile.log" 2>&1

  echo "[RUN] k-diagnostics ${family}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/analyze_landscape_k_terms.py" \
    --init-field "${cell_dir}/init_field.npz" \
    --spec "${spec}" \
    --out "${cell_dir}" \
    --hotspot-quantile "${HOTSPOT_QUANTILE}" \
    --xi-overlap-min "${XI_OVERLAP_MIN}" \
    --strict \
    > "${cell_dir}/k_terms.log" 2>&1

  metrics="$(${PYTHON_BIN} - <<'PY' "${cell_dir}/k_terms_summary.json"
import json
import sys

summary = json.load(open(sys.argv[1], encoding='utf-8'))
print(
    f"{summary['lambda']['rms']}\t{summary['xi']['rms']}\t"
    f"{int(bool(summary['zeta']['available']))}\t"
    f"{summary['xi']['hotspot_overlap_with_ridge']}\t"
    f"{int(bool(summary['xi']['overlap_gate_pass']))}"
)
PY
)"

  echo -e "${family}\t${metrics}" >> "${SUMMARY_TSV}"
done

cp "${SUMMARY_TSV}" "${OUT_ROOT}/k_terms_summary.tsv"

echo "[DONE] k diagnostics artifacts: ${OUT_ROOT}"
echo "[DONE] summary: ${SUMMARY_TSV}"
