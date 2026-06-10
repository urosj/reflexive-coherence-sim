#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_ROOT="${ROOT_DIR}/outputs/p15-iter5-diagnostic-tests"
TMP_SIM_DIR="${ROOT_DIR}/simulations/active"
RUNS_ROOT="${OUT_ROOT}/runs"
mkdir -p "${TMP_SIM_DIR}" "${RUNS_ROOT}"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

SEED="${SEED:-1}"
NX="${NX:-128}"
NY="${NY:-128}"
DX="${DX:-0.1}"
BETA_RB="${BETA_RB:-1.0}"
FRG_BETA2="${FRG_BETA2:-2.0}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-20}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
FIELD_INTERVAL="${FIELD_INTERVAL:-1}"
FIELD_DOWNSAMPLE="${FIELD_DOWNSAMPLE:-2}"
CLEANUP_TMP_SIM="${CLEANUP_TMP_SIM:-1}"

BASE_SIM="${ROOT_DIR}/simulations/active/simulation-v16-cuda.py"
INIT_FIELD="${ROOT_DIR}/outputs/p15-iter5-efficacy/compiled-fields/cell-4-nx128-ny128/init_field.npz"
THRESHOLDS_JSON="${THRESHOLDS_JSON:-${ROOT_DIR}/experiments/scripts/landscape_readback_thresholds.json}"
SIM_EXTRA_BASE="${SIM_EXTRA_BASE:---closure-mode soft --nonlocal-mode off --domain-mode fixed}"

if [[ ! -f "${BASE_SIM}" ]]; then
  echo "[ERROR] missing base simulator: ${BASE_SIM}" >&2
  exit 1
fi
if [[ ! -f "${THRESHOLDS_JSON}" ]]; then
  echo "[ERROR] missing thresholds file: ${THRESHOLDS_JSON}" >&2
  exit 1
fi

if [[ ! -f "${INIT_FIELD}" ]]; then
  echo "[RUN] compiling fallback cell-4 init field for diagnostics"
  mkdir -p "${ROOT_DIR}/outputs/p15-iter5-efficacy/compiled-fields/cell-4-nx128-ny128"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/build_coherence_landscape.py" \
    --spec "${ROOT_DIR}/configs/landscapes/cell-4.json" \
    --nx 128 --ny 128 --dx 0.1 \
    --out "${ROOT_DIR}/outputs/p15-iter5-efficacy/compiled-fields/cell-4-nx128-ny128" \
    > "${OUT_ROOT}/compile-cell4.log" 2>&1
fi

if [[ ! -f "${INIT_FIELD}" ]]; then
  echo "[ERROR] missing init field after compile attempt: ${INIT_FIELD}" >&2
  exit 1
fi

VARIANTS_TSV="${OUT_ROOT}/variants.tsv"
echo -e "test\tlabel\tparam\tsteps\tsim_script\tscores_json" > "${VARIANTS_TSV}"

make_kappa_variant() {
  local factor="$1"
  local out_script="${TMP_SIM_DIR}/simulation-v16-cuda-diag-kappa-x${factor}.py"
  cp "${BASE_SIM}" "${out_script}"
  "${PYTHON_BIN}" - <<'PY' "${out_script}" "${factor}"
from pathlib import Path
import re
import sys
p=Path(sys.argv[1])
factor=float(sys.argv[2])
s=p.read_text(encoding='utf-8')
match=re.search(r'(?m)^(\s*kappa_grad\s*=\s*)([-+0-9.eE]+)\s*$', s)
if not match:
    raise SystemExit(f'kappa_grad assignment not found in {p}')
base_kappa=float(match.group(2))
new_kappa=base_kappa*factor
s = s[:match.start(2)] + f'{new_kappa:.12g}' + s[match.end(2):]
p.write_text(s, encoding='utf-8')
PY
  echo "${out_script}"
}

make_dv_variant() {
  local alpha="$1"
  local alpha_tag
  alpha_tag="${alpha//./p}"
  local out_script="${TMP_SIM_DIR}/simulation-v16-cuda-diag-dv-a${alpha_tag}.py"
  cp "${BASE_SIM}" "${out_script}"
  "${PYTHON_BIN}" - <<'PY' "${out_script}" "${alpha}"
from pathlib import Path
import sys
p=Path(sys.argv[1])
alpha=sys.argv[2]
s=p.read_text(encoding='utf-8')
needle='    return dV\n'
if needle not in s:
    raise SystemExit(f'needle not found in {p}: {needle!r}')
s=s.replace(needle, f'    return dV * {alpha}\n', 1)
p.write_text(s, encoding='utf-8')
PY
  echo "${out_script}"
}

run_tierb_case() {
  local test_name="$1"
  local label="$2"
  local param="$3"
  local steps="$4"
  local sim_script="$5"

  local case_out="${RUNS_ROOT}/${label}"
  mkdir -p "${case_out}"

  local sim_stem
  sim_stem="$(basename "${sim_script}" .py)"

  local sim_extra="${SIM_EXTRA_BASE} --init-mode field --init-field ${INIT_FIELD} --init-field-key C0 --init-flux-hints off"

  echo "[RUN] ${label} (steps=${steps})"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_readback_tierB.py" \
    --sim-script "${sim_script}" \
    --python-bin "${PYTHON_BIN}" \
    --seed "${SEED}" \
    --nx "${NX}" --ny "${NY}" --dx "${DX}" \
    --snapshot-interval "${SNAPSHOT_INTERVAL}" \
    --storage-mode "${STORAGE_MODE}" \
    --steps "${steps}" \
    --beta-rb "${BETA_RB}" \
    --frg-beta2 "${FRG_BETA2}" \
    --field-interval "${FIELD_INTERVAL}" \
    --field-downsample "${FIELD_DOWNSAMPLE}" \
    --thresholds-json "${THRESHOLDS_JSON}" \
    --out-dir "${case_out}" \
    --sim-extra-args "${sim_extra}" \
    > "${case_out}/tierb_driver.log" 2>&1

  local scores_json="${case_out}/${sim_stem}/seed-${SEED}/scores.json"
  if [[ ! -f "${scores_json}" ]]; then
    echo "[ERROR] missing scores: ${scores_json}" >&2
    exit 1
  fi

  echo -e "${test_name}\t${label}\t${param}\t${steps}\t${sim_script}\t${scores_json}" >> "${VARIANTS_TSV}"
}

# Test 1: operator sensitivity probe via kappa_grad scaling.
for factor in 1 3 10; do
  sim_script="$(make_kappa_variant "${factor}")"
  run_tierb_case "test1_kappa" "test1-kappa-x${factor}" "${factor}" "200" "${sim_script}"
done

# Test 2: null-reaction diagnostic via dV scaling.
for alpha in 1.0 0.3 0.1; do
  sim_script="$(make_dv_variant "${alpha}")"
  alpha_tag="${alpha}"
  run_tierb_case "test2_dv_scale" "test2-dv-a${alpha//./p}" "${alpha_tag}" "20" "${sim_script}"
done

"${PYTHON_BIN}" - <<'PY' "${VARIANTS_TSV}" "${OUT_ROOT}"
import csv
import json
from pathlib import Path
import numpy as np
import sys

variants_tsv = Path(sys.argv[1])
out_root = Path(sys.argv[2])


def load_stage(path: Path, stage: str, key: str) -> dict[int, float]:
    out = {}
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if row.get("record_type") == "hook_stream_metadata":
                continue
            if row.get("stage") != stage:
                continue
            step = row.get("step")
            val = row.get(key)
            if step is None or val is None:
                continue
            try:
                out[int(step)] = float(val)
            except Exception:
                pass
    return out


def corr_delta(base_series: dict[int, float], rb_series: dict[int, float]) -> float | None:
    steps = sorted(set(base_series.keys()) & set(rb_series.keys()))
    if len(steps) < 3:
        return None
    d = np.asarray([rb_series[s] - base_series[s] for s in steps], dtype=np.float64)
    if np.std(d) <= 1e-15:
        return None
    return float(np.corrcoef(np.arange(len(d)), d)[0, 1])


def corr_pair_delta(
    base_a: dict[int, float], rb_a: dict[int, float],
    base_b: dict[int, float], rb_b: dict[int, float],
) -> float | None:
    steps = sorted(set(base_a.keys()) & set(rb_a.keys()) & set(base_b.keys()) & set(rb_b.keys()))
    if len(steps) < 3:
        return None
    da = np.asarray([rb_a[s] - base_a[s] for s in steps], dtype=np.float64)
    db = np.asarray([rb_b[s] - base_b[s] for s in steps], dtype=np.float64)
    if np.std(da) <= 1e-15 or np.std(db) <= 1e-15:
        return None
    return float(np.corrcoef(da, db)[0, 1])

rows = []
with variants_tsv.open("r", encoding="utf-8") as f:
    reader = csv.DictReader(f, delimiter="\t")
    for rec in reader:
        scores_path = Path(rec["scores_json"])
        scores = json.loads(scores_path.read_text(encoding="utf-8"))
        art = scores.get("artifacts", {})
        base_tele = Path(art.get("baseline_telemetry"))
        rb_tele = Path(art.get("rb_telemetry"))

        phi_base = load_stage(base_tele, "post_phi", "phi_rms")
        phi_rb = load_stage(rb_tele, "post_phi", "phi_rms")
        gpre_base = load_stage(base_tele, "post_g_preblend", "g_new_rms")
        gpre_rb = load_stage(rb_tele, "post_g_preblend", "g_new_rms")
        gpost_base = load_stage(base_tele, "post_g_postblend", "detg_mean")
        gpost_rb = load_stage(rb_tele, "post_g_postblend", "detg_mean")

        rows.append(
            {
                "test": rec["test"],
                "label": rec["label"],
                "param": rec["param"],
                "steps": int(rec["steps"]),
                "frg_suite": scores.get("frg_suite"),
                "OCR_active_median_rb": scores.get("OCR_active_median_rb"),
                "FRG1_median": scores.get("FRG1_median"),
                "FRG2_median": scores.get("FRG2_median"),
                "FRG_saturation_ratio": scores.get("FRG_saturation_ratio"),
                "LCE_C_auc": scores.get("LCE_C_auc"),
                "DeltaRLI_auc": scores.get("DeltaRLI_auc"),
                "decision": scores.get("decision"),
                "corr_delta_phi_vs_delta_g_preblend": corr_pair_delta(phi_base, phi_rb, gpre_base, gpre_rb),
                "corr_delta_phi_vs_delta_g_postblend": corr_pair_delta(phi_base, phi_rb, gpost_base, gpost_rb),
            }
        )

json_path = out_root / "summary.json"
tsv_path = out_root / "summary.tsv"

json_path.write_text(json.dumps({"rows": rows}, indent=2, sort_keys=True), encoding="utf-8")

with tsv_path.open("w", encoding="utf-8") as f:
    f.write(
        "test\tlabel\tparam\tsteps\tfrg_suite\tOCR_active_median_rb\tFRG1_median\tFRG2_median\t"
        "FRG_saturation_ratio\tLCE_C_auc\tDeltaRLI_auc\tdecision\t"
        "corr_delta_phi_vs_delta_g_preblend\tcorr_delta_phi_vs_delta_g_postblend\n"
    )
    for r in rows:
        f.write(
            f"{r['test']}\t{r['label']}\t{r['param']}\t{r['steps']}\t{r['frg_suite']}\t"
            f"{r['OCR_active_median_rb']}\t{r['FRG1_median']}\t{r['FRG2_median']}\t"
            f"{r['FRG_saturation_ratio']}\t{r['LCE_C_auc']}\t{r['DeltaRLI_auc']}\t{r['decision']}\t"
            f"{r['corr_delta_phi_vs_delta_g_preblend']}\t{r['corr_delta_phi_vs_delta_g_postblend']}\n"
        )

print(f"[OK] summary tsv: {tsv_path}")
print(f"[OK] summary json: {json_path}")
PY

echo "[DONE] diagnostic tests output: ${OUT_ROOT}"

if [[ "${CLEANUP_TMP_SIM}" != "0" ]]; then
  rm -f "${TMP_SIM_DIR}"/simulation-v16-cuda-diag-kappa-x*.py
  rm -f "${TMP_SIM_DIR}"/simulation-v16-cuda-diag-dv-a*.py
fi
