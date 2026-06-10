#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_ROOT="${ROOT_DIR}/outputs/p15-iter2-compiled-pack"
mkdir -p "${OUT_ROOT}"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

NX="${NX:-512}"
NY="${NY:-512}"
DX="${DX:-0.1}"
STRICT_DETECT="${STRICT_DETECT:-1}"

summary_tsv="${OUT_ROOT}/compile_detect_summary_nx${NX}_ny${NY}.tsv"
echo -e "family\tnx\tny\tcompile_seconds\tdetectability_pass" > "${summary_tsv}"

for family in cell-0 cell-1 cell-2 cell-3 cell-4; do
  spec="${ROOT_DIR}/configs/landscapes/${family}.json"
  out_dir="${OUT_ROOT}/${family}-nx${NX}-ny${NY}"
  mkdir -p "${out_dir}"

  echo "[RUN] compile ${family}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/build_coherence_landscape.py" \
    --spec "${spec}" --nx "${NX}" --ny "${NY}" --dx "${DX}" --out "${out_dir}" \
    > "${out_dir}/compile.log" 2>&1

  strict_arg=()
  if [[ "${STRICT_DETECT}" != "0" ]]; then
    strict_arg+=(--strict)
  fi

  echo "[RUN] detect ${family}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/check_landscape_detectability.py" \
    --init-field "${out_dir}/init_field.npz" \
    --spec "${spec}" \
    --family "${family}" \
    --report-out "${out_dir}/detectability_report.json" \
    "${strict_arg[@]}" \
    > "${out_dir}/detectability.log" 2>&1

  compile_seconds="$(${PYTHON_BIN} -c "import json,sys;print(json.load(open(sys.argv[1]))['compile_seconds'])" "${out_dir}/meta.json")"
  detect_pass="$(${PYTHON_BIN} -c "import json,sys;print('1' if json.load(open(sys.argv[1]))['passed'] else '0')" "${out_dir}/detectability_report.json")"
  echo -e "${family}\t${NX}\t${NY}\t${compile_seconds}\t${detect_pass}" >> "${summary_tsv}"
done

cp "${summary_tsv}" "${OUT_ROOT}/compile_detect_summary.tsv"

echo "[DONE] compiled pack: ${OUT_ROOT}"
echo "[DONE] summary: ${summary_tsv}"
