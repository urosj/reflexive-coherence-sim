#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_ROOT="${OUT_ROOT:-${ROOT_DIR}/outputs/p15-iter5-blend-ablation}"
TMP_SIM_DIR="${ROOT_DIR}/simulations/active"
RUNS_ROOT="${OUT_ROOT}/runs"
mkdir -p "${RUNS_ROOT}"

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
STEPS="${STEPS:-200}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-20}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
BETA_RB="${BETA_RB:-1.0}"
FRG_BETA2="${FRG_BETA2:-2.0}"
FIELD_INTERVAL="${FIELD_INTERVAL:-1}"
FIELD_DOWNSAMPLE="${FIELD_DOWNSAMPLE:-2}"
CLEANUP_TMP_SIM="${CLEANUP_TMP_SIM:-1}"
ACTIVE_Q_PCT="${ACTIVE_Q_PCT:-5.0}"
OPERATOR_DIAG="${OPERATOR_DIAG:-1}"
OPERATOR_DIAG_INTERVAL="${OPERATOR_DIAG_INTERVAL:-10}"
SKIP_RUNS="${SKIP_RUNS:-0}"

BASE_SIM="${ROOT_DIR}/simulations/active/simulation-v16-cuda.py"
INIT_FIELD="${INIT_FIELD:-${ROOT_DIR}/outputs/p15-iter5-efficacy/compiled-fields/cell-4-nx128-ny128/init_field.npz}"
THRESHOLDS_JSON="${THRESHOLDS_JSON:-${ROOT_DIR}/experiments/scripts/landscape_readback_thresholds.json}"
SIM_EXTRA_BASE="${SIM_EXTRA_BASE:---closure-mode soft --nonlocal-mode off --domain-mode fixed}"
BLENDS_CSV="${BLENDS_CSV:-0.00,0.02,0.05,0.10,0.20}"
IFS=',' read -r -a BLENDS <<< "${BLENDS_CSV}"

if [[ ! -f "${BASE_SIM}" ]]; then
  echo "[ERROR] missing base simulator: ${BASE_SIM}" >&2
  exit 1
fi
if [[ ! -f "${THRESHOLDS_JSON}" ]]; then
  echo "[ERROR] missing thresholds file: ${THRESHOLDS_JSON}" >&2
  exit 1
fi
if [[ ! -f "${INIT_FIELD}" ]]; then
  echo "[ERROR] missing init field: ${INIT_FIELD}" >&2
  exit 1
fi

VARIANTS_TSV="${OUT_ROOT}/variants.tsv"
mkdir -p "${OUT_ROOT}"
if [[ "${SKIP_RUNS}" == "0" ]]; then
  echo -e "label\tblend\tsim_script\tscores_json" > "${VARIANTS_TSV}"
else
  if [[ ! -f "${VARIANTS_TSV}" ]]; then
    echo "[ERROR] SKIP_RUNS=1 but missing variants file: ${VARIANTS_TSV}" >&2
    exit 1
  fi
fi

make_variant() {
  local blend="$1"
  local blend_tag
  blend_tag="${blend//./p}"
  local out_script="${TMP_SIM_DIR}/simulation-v16-cuda-diag-kappa10-blend-${blend_tag}.py"
  cp "${BASE_SIM}" "${out_script}"
  "${PYTHON_BIN}" - <<'PY' "${out_script}" "${blend}"
from pathlib import Path
import re
import sys
p=Path(sys.argv[1])
blend=sys.argv[2]
s=p.read_text(encoding='utf-8')
kappa_match = re.search(r'(?m)^(\s*kappa_grad\s*=\s*)([-+0-9.eE]+)\s*$', s)
if not kappa_match:
    raise SystemExit('kappa_grad assignment not found')
s = s[:kappa_match.start(2)] + '2.0' + s[kappa_match.end(2):]
blend_match = re.search(r'(?m)^(\s*metric_blend\s*=\s*)([-+0-9.eE]+)\s*$', s)
if not blend_match:
    raise SystemExit('metric_blend assignment not found')
s = s[:blend_match.start(2)] + f'{blend}' + s[blend_match.end(2):]
# Add post-phi field dumps for active-mask correlation diagnostics.
if 'phi_field=phi' not in s:
    if 'L_proxy_scalar=l_proxy_scalar,' not in s:
        raise SystemExit('post_phi hook anchor not found')
    s = s.replace(
        'L_proxy_scalar=l_proxy_scalar,',
        'L_proxy_scalar=l_proxy_scalar,\n        phi_field=phi,',
        1,
    )
# Extend dumped stages to include post_phi.
if 'stages={"post_gradC", "post_phi", "post_J_postclamp", "post_K_raw", "post_g_postblend", "post_core_pre_closure"}' not in s:
    anchor = 'every_n_steps=int(os.environ.get("RC_READBACK_FIELD_INTERVAL", "10")),'
    if anchor not in s:
        raise SystemExit('field-dump anchor not found')
    s = s.replace(
        anchor,
        anchor + '\n                    stages={"post_gradC", "post_phi", "post_J_postclamp", "post_K_raw", "post_g_postblend", "post_core_pre_closure"},',
        1,
    )
p.write_text(s, encoding='utf-8')
PY
  echo "${out_script}"
}

run_case() {
  local blend="$1"
  local label="$2"
  local sim_script="$3"

  local out_dir="${RUNS_ROOT}/${label}"
  mkdir -p "${out_dir}"
  local sim_extra="${SIM_EXTRA_BASE} --init-mode field --init-field ${INIT_FIELD} --init-field-key C0 --init-flux-hints off"
  if [[ "${OPERATOR_DIAG}" != "0" ]]; then
    sim_extra="${sim_extra} --operator-diagnostics --operator-diagnostics-interval ${OPERATOR_DIAG_INTERVAL}"
  fi

  echo "[RUN] ${label}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_readback_tierB.py" \
    --sim-script "${sim_script}" \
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
    --thresholds-json "${THRESHOLDS_JSON}" \
    --out-dir "${out_dir}" \
    --sim-extra-args "${sim_extra}" \
    > "${out_dir}/tierb_driver.log" 2>&1

  local sim_stem
  sim_stem="$(basename "${sim_script}" .py)"
  local scores_json="${out_dir}/${sim_stem}/seed-${SEED}/scores.json"
  if [[ ! -f "${scores_json}" ]]; then
    echo "[ERROR] missing scores: ${scores_json}" >&2
    exit 1
  fi
  echo -e "${label}\t${blend}\t${sim_script}\t${scores_json}" >> "${VARIANTS_TSV}"
}

if [[ "${SKIP_RUNS}" == "0" ]]; then
  for blend in "${BLENDS[@]}"; do
    tag="${blend//./p}"
    label="kappa10-blend-${tag}"
    sim_script="$(make_variant "${blend}")"
    run_case "${blend}" "${label}" "${sim_script}"
  done
fi

"${PYTHON_BIN}" - <<'PY' "${VARIANTS_TSV}" "${OUT_ROOT}" "${ACTIVE_Q_PCT}" "${THRESHOLDS_JSON}"
import csv
import json
import re
from pathlib import Path
import numpy as np
import sys

variants = Path(sys.argv[1])
out_root = Path(sys.argv[2])
active_q_pct = float(sys.argv[3])
thresholds_json = Path(sys.argv[4])
thresholds_raw = json.loads(thresholds_json.read_text(encoding="utf-8"))
thresholds = {
    "OCR_active_min": float(thresholds_raw["OCR_active_min"]),
    "FRG1_min": float(thresholds_raw.get("FRG1_min", thresholds_raw.get("FRG_min", 0.005))),
    "FRG2_min": float(thresholds_raw.get("FRG2_min", thresholds_raw.get("FRG_min", 0.005))),
    "FRG_saturation_ratio_min": float(thresholds_raw["FRG_saturation_ratio_min"]),
    "LCE_auc_min": float(thresholds_raw["LCE_auc_min"]),
    "DeltaRLI_auc_abs_min": float(thresholds_raw.get("DeltaRLI_auc_abs_min", 0.01)),
}


def as_bool(v):
    if isinstance(v, bool):
        return v
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return bool(v)
    if isinstance(v, str):
        w = v.strip().lower()
        if w in {"1", "true", "yes", "y"}:
            return True
        if w in {"0", "false", "no", "n"}:
            return False
    return None


def strict_eval_from_metrics(row: dict) -> tuple[dict[str, bool], list[str], bool]:
    ocr = row.get("OCR_active_median_rb")
    frg1 = row.get("FRG1_median")
    frg2 = row.get("FRG2_median")
    frgr = row.get("FRG_saturation_ratio")
    lce = row.get("LCE_C_auc")
    drli = row.get("DeltaRLI_auc")
    gates = {
        "OCR_active": (ocr is not None and float(ocr) >= thresholds["OCR_active_min"]),
        "FRG1": (frg1 is not None and float(frg1) >= thresholds["FRG1_min"]),
        "FRG2": (frg2 is not None and float(frg2) >= thresholds["FRG2_min"]),
        "FRG_ratio": (frgr is not None and float(frgr) >= thresholds["FRG_saturation_ratio_min"]),
        "LCE_auc": (lce is not None and float(lce) >= thresholds["LCE_auc_min"]),
        "|DeltaRLI_auc|": (drli is not None and abs(float(drli)) >= thresholds["DeltaRLI_auc_abs_min"]),
    }
    failed = [k for k, ok in gates.items() if not ok]
    return gates, failed, bool(all(gates.values()))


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


def corr_delta(a_base, a_rb, b_base, b_rb):
    steps = sorted(set(a_base) & set(a_rb) & set(b_base) & set(b_rb))
    if len(steps) < 3:
        return None
    da = np.asarray([a_rb[s] - a_base[s] for s in steps], dtype=np.float64)
    db = np.asarray([b_rb[s] - b_base[s] for s in steps], dtype=np.float64)
    if np.std(da) <= 1e-15 or np.std(db) <= 1e-15:
        return None
    return float(np.corrcoef(da, db)[0, 1])


def load_field_series(npz_path: Path, key: str) -> dict[int, np.ndarray]:
    out = {}
    step_key = f"{key}__steps"
    with np.load(npz_path) as data:
        if key not in data or step_key not in data:
            return out
        vals = np.asarray(data[key], dtype=np.float64)
        steps = np.asarray(data[step_key], dtype=np.int64)
        for i, step in enumerate(steps):
            out[int(step)] = vals[i]
    return out


def corr_active_delta_phi_vs_delta_g_postblend(
    *,
    base_fields: Path,
    rb_fields: Path,
    q_pct: float,
) -> tuple[float | None, float | None]:
    phi_b = load_field_series(base_fields, "post_phi__phi_field")
    phi_r = load_field_series(rb_fields, "post_phi__phi_field")
    g_b = load_field_series(base_fields, "post_g_postblend__G_frob_field")
    g_r = load_field_series(rb_fields, "post_g_postblend__G_frob_field")
    j_b = load_field_series(base_fields, "post_J_postclamp__J_mag_field")

    common = sorted(set(phi_b) & set(phi_r) & set(g_b) & set(g_r) & set(j_b))
    if len(common) < 3:
        return None, None

    global_x = []
    global_y = []
    active_x = []
    active_y = []
    for step in common:
        dphi = (phi_r[step] - phi_b[step]).ravel()
        dg = (g_r[step] - g_b[step]).ravel()
        global_x.append(dphi)
        global_y.append(dg)

        mask_src = np.abs(j_b[step])
        thr = np.percentile(mask_src, 100.0 - q_pct)
        mask = mask_src >= thr
        if np.any(mask):
            active_x.append((phi_r[step] - phi_b[step])[mask].ravel())
            active_y.append((g_r[step] - g_b[step])[mask].ravel())

    gx = np.concatenate(global_x) if global_x else np.asarray([], dtype=np.float64)
    gy = np.concatenate(global_y) if global_y else np.asarray([], dtype=np.float64)
    ax = np.concatenate(active_x) if active_x else np.asarray([], dtype=np.float64)
    ay = np.concatenate(active_y) if active_y else np.asarray([], dtype=np.float64)

    def _corr(x: np.ndarray, y: np.ndarray) -> float | None:
        if x.size < 3 or y.size < 3:
            return None
        if np.std(x) <= 1e-15 or np.std(y) <= 1e-15:
            return None
        return float(np.corrcoef(x, y)[0, 1])

    return _corr(gx, gy), _corr(ax, ay)


_re_cond = re.compile(r"deg_condK_frac=([-+0-9.eE]+)")
_re_detk = re.compile(r"deg_detK_frac=([-+0-9.eE]+)")
_re_detg = re.compile(r"deg_detg_frac=([-+0-9.eE]+)")
_re_ckmax = re.compile(r"condK_max=([-+0-9.eE]+)")


def parse_operator_medians(run_log: Path) -> dict[str, float | None]:
    if not run_log.exists():
        return {
            "op_deg_condK_frac_median": None,
            "op_deg_detK_frac_median": None,
            "op_deg_detg_frac_median": None,
            "op_condK_max_median": None,
        }
    cond_vals = []
    detk_vals = []
    detg_vals = []
    ckmax_vals = []
    for line in run_log.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "[OPERATOR]" not in line:
            continue
        m = _re_cond.search(line)
        if m:
            cond_vals.append(float(m.group(1)))
        m = _re_detk.search(line)
        if m:
            detk_vals.append(float(m.group(1)))
        m = _re_detg.search(line)
        if m:
            detg_vals.append(float(m.group(1)))
        m = _re_ckmax.search(line)
        if m:
            ckmax_vals.append(float(m.group(1)))
    def med(v):
        return float(np.median(v)) if v else None
    return {
        "op_deg_condK_frac_median": med(cond_vals),
        "op_deg_detK_frac_median": med(detk_vals),
        "op_deg_detg_frac_median": med(detg_vals),
        "op_condK_max_median": med(ckmax_vals),
    }


def parse_j_clamp_activity(telemetry: Path) -> dict[str, float | None]:
    pre_max = {}
    post_max = {}
    pre_rms = {}
    post_rms = {}
    with telemetry.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if row.get("record_type") == "hook_stream_metadata":
                continue
            stage = row.get("stage")
            step = row.get("step")
            if stage is None or step is None:
                continue
            step = int(step)
            if stage == "post_J_preclamp":
                if row.get("J_max_pre") is not None:
                    pre_max[step] = float(row["J_max_pre"])
                if row.get("J_rms_pre") is not None:
                    pre_rms[step] = float(row["J_rms_pre"])
            elif stage == "post_J_postclamp":
                if row.get("J_max") is not None:
                    post_max[step] = float(row["J_max"])
                if row.get("J_rms") is not None:
                    post_rms[step] = float(row["J_rms"])

    common = sorted(set(pre_max) & set(post_max) & set(pre_rms) & set(post_rms))
    if not common:
        return {
            "j_clamp_changed_step_frac": None,
            "j_clamp_delta_jmax_median": None,
            "j_clamp_delta_jrms_median": None,
        }
    dmax = np.asarray([abs(post_max[s] - pre_max[s]) for s in common], dtype=np.float64)
    drms = np.asarray([abs(post_rms[s] - pre_rms[s]) for s in common], dtype=np.float64)
    changed = np.asarray([(dm > 1e-12) or (dr > 1e-12) for dm, dr in zip(dmax, drms)], dtype=np.float64)
    return {
        "j_clamp_changed_step_frac": float(np.mean(changed)),
        "j_clamp_delta_jmax_median": float(np.median(dmax)),
        "j_clamp_delta_jrms_median": float(np.median(drms)),
    }

rows=[]
with variants.open("r", encoding="utf-8") as f:
    reader=csv.DictReader(f, delimiter="\t")
    for rec in reader:
        scores_path=Path(rec['scores_json'])
        scores=json.loads(scores_path.read_text(encoding='utf-8'))
        cai=scores.get('CAI',{})
        pre=float(cai.get('DeltaG_preBlend') or 0.0)
        post=float(cai.get('DeltaG_postBlend') or 0.0)
        att=(post/(pre+1e-12)) if pre!=0 else None
        dk_raw = float(cai.get('DeltaK_raw') or 0.0)
        dk_reg = float(cai.get('DeltaK_reg') or 0.0)
        dk_ratio = (dk_reg / (dk_raw + 1e-12)) if dk_raw != 0.0 else None

        art=scores.get('artifacts',{})
        base_tele=Path(art['baseline_telemetry'])
        rb_tele=Path(art['rb_telemetry'])
        base_fields=Path(art['baseline_fields'])
        rb_fields=Path(art['rb_fields'])
        rb_run_log=rb_tele.parent / "run.log"

        phi_b=load_stage(base_tele,'post_phi','phi_rms')
        phi_r=load_stage(rb_tele,'post_phi','phi_rms')
        gpre_b=load_stage(base_tele,'post_g_preblend','g_new_rms')
        gpre_r=load_stage(rb_tele,'post_g_preblend','g_new_rms')
        gpost_b=load_stage(base_tele,'post_g_postblend','detg_mean')
        gpost_r=load_stage(rb_tele,'post_g_postblend','detg_mean')
        corr_phi_g_global, corr_phi_g_active = corr_active_delta_phi_vs_delta_g_postblend(
            base_fields=base_fields,
            rb_fields=rb_fields,
            q_pct=active_q_pct,
        )
        op_meds = parse_operator_medians(rb_run_log)
        clamp_stats = parse_j_clamp_activity(rb_tele)

        rows.append({
            'label': rec['label'],
            'blend': float(rec['blend']),
            'frg_suite': scores.get('frg_suite'),
            'OCR_active_median_rb': scores.get('OCR_active_median_rb'),
            'FRG1_median': scores.get('FRG1_median'),
            'FRG2_median': scores.get('FRG2_median'),
            'FRG_saturation_ratio': scores.get('FRG_saturation_ratio'),
            'LCE_C_auc': scores.get('LCE_C_auc'),
            'DeltaRLI_auc': scores.get('DeltaRLI_auc'),
            'decision_loose': scores.get('decision_loose', scores.get('decision')),
            'decision_strict': scores.get('decision_strict'),
            'paper15_effective': scores.get('paper15_effective'),
            'strict_failed_thresholds': ",".join(scores.get('strict_failed_thresholds', [])),
            'CAI_DeltaG_preBlend': pre,
            'CAI_DeltaG_postBlend': post,
            'CAI_G_post_over_pre': att,
            'CAI_DeltaK_raw': dk_raw,
            'CAI_DeltaK_reg': dk_reg,
            'CAI_K_reg_over_raw': dk_ratio,
            'corr_delta_phi_vs_delta_g_preblend': corr_delta(phi_b,phi_r,gpre_b,gpre_r),
            'corr_delta_phi_vs_delta_g_postblend': corr_delta(phi_b,phi_r,gpost_b,gpost_r),
            'corr_delta_phi_vs_delta_g_postblend_global_field': corr_phi_g_global,
            'corr_delta_phi_vs_delta_g_postblend_active_field': corr_phi_g_active,
            **op_meds,
            **clamp_stats,
        })

# Fill strict fields when older scores artifacts do not include explicit strict outputs.
for r in rows:
    strict_gates, strict_failed, strict_pass = strict_eval_from_metrics(r)
    strict_recorded = as_bool(r.get("paper15_effective"))
    if strict_recorded is None:
        r["paper15_effective"] = strict_pass
    else:
        r["paper15_effective"] = strict_recorded
    if not r.get("decision_strict"):
        r["decision_strict"] = "Effective" if bool(r["paper15_effective"]) else "Not-effective"
    if not r.get("strict_failed_thresholds"):
        r["strict_failed_thresholds"] = ",".join(strict_failed)
    r["strict_failed_thresholds_count"] = len(
        [x for x in str(r.get("strict_failed_thresholds", "")).split(",") if x]
    )

dedup = {}
for row in rows:
    dedup[row["label"]] = row
rows = list(dedup.values())
rows.sort(key=lambda r: r['blend'])

passing = [r for r in rows if bool(r.get("paper15_effective"))]
for r in rows:
    if bool(r.get("paper15_effective")):
        r["nearest_pass_blend"] = r["blend"]
        r["nearest_pass_delta_blend"] = 0.0
        r["nearest_pass_note"] = "already_strict_pass"
        continue
    if not passing:
        r["nearest_pass_blend"] = None
        r["nearest_pass_delta_blend"] = None
        r["nearest_pass_note"] = "no_strict_pass_blend_in_sweep"
        continue
    near = min(passing, key=lambda p: (abs(float(p["blend"]) - float(r["blend"])), float(p["blend"])))
    r["nearest_pass_blend"] = near["blend"]
    r["nearest_pass_delta_blend"] = float(near["blend"]) - float(r["blend"])
    failed = [x for x in str(r.get("strict_failed_thresholds", "")).split(",") if x]
    flips = ",".join(failed) if failed else "none"
    r["nearest_pass_note"] = f"try_blend={near['blend']} flips={flips}"

strict_failed_counts = {}
for g in ("OCR_active", "FRG1", "FRG2", "FRG_ratio", "LCE_auc", "|DeltaRLI_auc|"):
    strict_failed_counts[g] = int(sum(1 for r in rows if g in str(r.get("strict_failed_thresholds", "")).split(",")))

json_path=out_root/'summary.json'
tsv_path=out_root/'summary.tsv'
json_path.write_text(
    json.dumps(
        {
            'rows': rows,
            'strict_failed_counts': strict_failed_counts,
            'thresholds_source': str(thresholds_json),
        },
        indent=2,
        sort_keys=True,
    ),
    encoding='utf-8',
)

with tsv_path.open('w', encoding='utf-8') as f:
    f.write(
        'label\tblend\tfrg_suite\tOCR_active_median_rb\tFRG1_median\tFRG2_median\tFRG_saturation_ratio\t'
        'LCE_C_auc\tDeltaRLI_auc\tdecision_loose\tdecision_strict\tpaper15_effective\tstrict_failed_thresholds\t'
        'strict_failed_thresholds_count\tnearest_pass_blend\tnearest_pass_delta_blend\tnearest_pass_note\t'
        'CAI_DeltaG_preBlend\tCAI_DeltaG_postBlend\t'
        'CAI_G_post_over_pre\tCAI_DeltaK_raw\tCAI_DeltaK_reg\tCAI_K_reg_over_raw\t'
        'corr_delta_phi_vs_delta_g_preblend\tcorr_delta_phi_vs_delta_g_postblend\t'
        'corr_delta_phi_vs_delta_g_postblend_global_field\tcorr_delta_phi_vs_delta_g_postblend_active_field\t'
        'op_deg_condK_frac_median\top_deg_detK_frac_median\top_deg_detg_frac_median\top_condK_max_median\t'
        'j_clamp_changed_step_frac\tj_clamp_delta_jmax_median\tj_clamp_delta_jrms_median\n'
    )
    for r in rows:
        f.write(
            f"{r['label']}\t{r['blend']}\t{r['frg_suite']}\t{r['OCR_active_median_rb']}\t{r['FRG1_median']}\t{r['FRG2_median']}\t"
            f"{r['FRG_saturation_ratio']}\t{r['LCE_C_auc']}\t{r['DeltaRLI_auc']}\t{r['decision_loose']}\t"
            f"{r['decision_strict']}\t{r['paper15_effective']}\t{r['strict_failed_thresholds']}\t"
            f"{r['strict_failed_thresholds_count']}\t{r['nearest_pass_blend']}\t{r['nearest_pass_delta_blend']}\t{r['nearest_pass_note']}\t"
            f"{r['CAI_DeltaG_preBlend']}\t{r['CAI_DeltaG_postBlend']}\t{r['CAI_G_post_over_pre']}\t"
            f"{r['CAI_DeltaK_raw']}\t{r['CAI_DeltaK_reg']}\t{r['CAI_K_reg_over_raw']}\t"
            f"{r['corr_delta_phi_vs_delta_g_preblend']}\t{r['corr_delta_phi_vs_delta_g_postblend']}\t"
            f"{r['corr_delta_phi_vs_delta_g_postblend_global_field']}\t{r['corr_delta_phi_vs_delta_g_postblend_active_field']}\t"
            f"{r['op_deg_condK_frac_median']}\t{r['op_deg_detK_frac_median']}\t{r['op_deg_detg_frac_median']}\t{r['op_condK_max_median']}\t"
            f"{r['j_clamp_changed_step_frac']}\t{r['j_clamp_delta_jmax_median']}\t{r['j_clamp_delta_jrms_median']}\n"
        )

print(f"[OK] summary tsv: {tsv_path}")
print(f"[OK] summary json: {json_path}")
PY

if [[ "${CLEANUP_TMP_SIM}" != "0" ]]; then
  rm -f "${TMP_SIM_DIR}"/simulation-v16-cuda-diag-kappa10-blend-*.py
fi

echo "[DONE] blend ablation output: ${OUT_ROOT}"
