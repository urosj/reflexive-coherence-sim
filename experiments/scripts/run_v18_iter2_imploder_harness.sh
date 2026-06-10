#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
OUT_DIR="${OUT_DIR:-${ROOT_DIR}/outputs/v18-iter2-imploder-harness}"
mkdir -p "${OUT_DIR}/baseline-off" "${OUT_DIR}/h1-domain"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "${PYTHON_BIN}" ]]; then
  if [[ -x "${ROOT_DIR}/venv/bin/python" ]]; then
    PYTHON_BIN="${ROOT_DIR}/venv/bin/python"
  else
    PYTHON_BIN="python"
  fi
fi

SIM_V18_SCRIPT="${SIM_V18_SCRIPT:-simulations/active/simulation-v18-cuda.py}"
if [[ ! -f "${ROOT_DIR}/${SIM_V18_SCRIPT}" ]]; then
  echo "[ERROR] Missing v18 script: ${SIM_V18_SCRIPT}" >&2
  exit 1
fi

LANDSCAPE_SPEC="${LANDSCAPE_SPEC:-${ROOT_DIR}/configs/landscapes/cell-4.json}"
if [[ ! -f "${LANDSCAPE_SPEC}" ]]; then
  echo "[ERROR] Missing landscape spec: ${LANDSCAPE_SPEC}" >&2
  exit 1
fi

SEED="${SEED:-1}"
NX="${NX:-512}"
NY="${NY:-512}"
DX="${DX:-0.1}"
HEADLESS_STEPS="${HEADLESS_STEPS:-600}"
SNAPSHOT_INTERVAL="${SNAPSHOT_INTERVAL:-50}"
STORAGE_MODE="${STORAGE_MODE:-memory}"
FPS="${FPS:-10}"
ANIMATE_INTERVAL="${ANIMATE_INTERVAL:-100}"
CLOSURE_MODE="${CLOSURE_MODE:-soft}"
NONLOCAL_MODE="${NONLOCAL_MODE:-on}"
DOMAIN_MODE="${DOMAIN_MODE:-adaptive}"
DOMAIN_ADAPT_STRENGTH="${DOMAIN_ADAPT_STRENGTH:-0.30}"
DOMAIN_ADAPT_INTERVAL="${DOMAIN_ADAPT_INTERVAL:-50}"
OPERATOR_DIAGNOSTICS="${OPERATOR_DIAGNOSTICS:-1}"
OPERATOR_DIAGNOSTICS_INTERVAL="${OPERATOR_DIAGNOSTICS_INTERVAL:-10}"
METRIC_BLEND="${METRIC_BLEND:-0.0225}"
DETK_REG_MODE="${DETK_REG_MODE:-abs_clamp}"
DETK_MIN="${DETK_MIN:-1e-6}"
K_ISO_EPS="${K_ISO_EPS:-1e-3}"

# H1 lane defaults are intentionally conservative and canonical for Iteration-2 harnessing.
H1_TARGET="${H1_TARGET:-A_active}"
H1_SETPOINT="${H1_SETPOINT:-VALUE}"
H1_GAIN="${H1_GAIN:-2.0}"
H1_CAP="${H1_CAP:-0.05}"
H1_EMA_GAMMA="${H1_EMA_GAMMA:-0.05}"

IMPL_R_MAX="${IMPL_R_MAX:-0.90}"
IMPL_P2R_MIN="${IMPL_P2R_MIN:-2.0}"
H1_MIN_DELTA_R="${H1_MIN_DELTA_R:-0.10}"
H1_MAX_P2R_RATIO="${H1_MAX_P2R_RATIO:-0.75}"

INIT_FIELD="${INIT_FIELD:-${ROOT_DIR}/outputs/landscapes/cell-4-nx${NX}-ny${NY}/init_field.npz}"
if [[ "${NX}" == "${NY}" ]]; then
  INIT_FIELD_ALT="${ROOT_DIR}/outputs/landscapes/cell-4-nx${NX}/init_field.npz"
  if [[ -f "${INIT_FIELD_ALT}" ]]; then
    INIT_FIELD="${INIT_FIELD_ALT}"
  fi
fi

if [[ ! -f "${INIT_FIELD}" ]]; then
  echo "[INFO] Compiling fallback init field for cell-4 (${NX}x${NY})"
  OUT_FIELD_DIR="$(dirname "${INIT_FIELD}")"
  mkdir -p "${OUT_FIELD_DIR}"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/build_coherence_landscape.py" \
    --spec "${LANDSCAPE_SPEC}" \
    --nx "${NX}" \
    --ny "${NY}" \
    --dx "${DX}" \
    --out "${OUT_FIELD_DIR}"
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

run_case() {
  local case_name="$1"
  shift
  local case_dir="${OUT_DIR}/${case_name}"
  local log_file="${case_dir}/run.log"
  mkdir -p "${case_dir}"

  local cmd=("${PYTHON_BIN}" "${SIM_V18_SCRIPT}" "$@")
  echo "[RUN] ${case_name}"
  (
    cd "${ROOT_DIR}"
    RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=0 "${cmd[@]}"
  ) >"${log_file}" 2>&1

  local telemetry_path
  telemetry_path="$(extract_telemetry_path "${log_file}" || true)"
  if [[ -z "${telemetry_path}" || ! -f "${telemetry_path}" ]]; then
    echo "[ERROR] Could not resolve telemetry path for ${case_name}" >&2
    exit 1
  fi
  cp "${telemetry_path}" "${case_dir}/hook_stream.jsonl"

  printf 'RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=0 ' >"${case_dir}/command.txt"
  printf '%q ' "${cmd[@]}" >>"${case_dir}/command.txt"
  printf '\n' >>"${case_dir}/command.txt"

  if [[ -f "${ROOT_DIR}/simulation_output.mp4" ]]; then
    mv "${ROOT_DIR}/simulation_output.mp4" "${case_dir}/simulation_output.mp4"
  elif [[ -f "${ROOT_DIR}/simulation_output.gif" ]]; then
    mv "${ROOT_DIR}/simulation_output.gif" "${case_dir}/simulation_output.gif"
  fi

  tail -n 12 "${log_file}" >"${case_dir}/tail.txt"
}

COMMON_ARGS=(
  --headless
  --no-vispy
  --headless-steps "${HEADLESS_STEPS}"
  --nx "${NX}"
  --ny "${NY}"
  --dx "${DX}"
  --seed "${SEED}"
  --snapshot-interval "${SNAPSHOT_INTERVAL}"
  --storage-mode "${STORAGE_MODE}"
  --fps "${FPS}"
  --animate-interval "${ANIMATE_INTERVAL}"
  --closure-mode "${CLOSURE_MODE}"
  --nonlocal-mode "${NONLOCAL_MODE}"
  --domain-mode "${DOMAIN_MODE}"
  --domain-adapt-strength "${DOMAIN_ADAPT_STRENGTH}"
  --domain-adapt-interval "${DOMAIN_ADAPT_INTERVAL}"
  --init-mode field
  --init-field "${INIT_FIELD}"
  --init-field-key C0
  --init-flux-hints off
  --metric-blend "${METRIC_BLEND}"
  --detk-reg-mode "${DETK_REG_MODE}"
  --detk-min "${DETK_MIN}"
  --k-iso-eps "${K_ISO_EPS}"
)
if [[ "${OPERATOR_DIAGNOSTICS}" != "0" ]]; then
  COMMON_ARGS+=(--operator-diagnostics --operator-diagnostics-interval "${OPERATOR_DIAGNOSTICS_INTERVAL}")
fi

run_case baseline-off \
  "${COMMON_ARGS[@]}" \
  --homeostat-mode off \
  --homeostat-target A_active \
  --homeostat-setpoint init \
  --homeostat-gain 0.0 \
  --homeostat-cap 0.0 \
  --homeostat-ema-gamma "${H1_EMA_GAMMA}" \
  --homeostat-source-shape mask_high \
  --homeostat-source-cap 0.0 \
  --homeostat-source-balance global

run_case h1-domain \
  "${COMMON_ARGS[@]}" \
  --homeostat-mode domain \
  --homeostat-target "${H1_TARGET}" \
  --homeostat-setpoint "${H1_SETPOINT}" \
  --homeostat-gain "${H1_GAIN}" \
  --homeostat-cap "${H1_CAP}" \
  --homeostat-ema-gamma "${H1_EMA_GAMMA}" \
  --homeostat-source-shape mask_high \
  --homeostat-source-cap 0.0 \
  --homeostat-source-balance global

"${PYTHON_BIN}" - <<PY
import json
import sys
from pathlib import Path

ROOT = Path(${ROOT_DIR@Q})
OUT_DIR = Path(${OUT_DIR@Q})
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.scripts.homeostat_iter1_parity import build_summary_pack

def read_run_summary(path: Path):
    last = None
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("stage") == "run_summary":
                last = row
    return last or {}

def f(value):
    return float(value) if value is not None else None

off_tel = OUT_DIR / "baseline-off" / "hook_stream.jsonl"
h1_tel = OUT_DIR / "h1-domain" / "hook_stream.jsonl"
off_pack = build_summary_pack(telemetry_path=off_tel)
h1_pack = build_summary_pack(telemetry_path=h1_tel)
off_summary = read_run_summary(off_tel)
h1_summary = read_run_summary(h1_tel)

off_ratios = off_pack.get("morphology_summary", {}).get("ratios", {})
h1_ratios = h1_pack.get("morphology_summary", {}).get("ratios", {})
off_R = f(off_ratios.get("R_tail_over_init"))
off_p2r = f(off_ratios.get("p2r_tail_over_init"))
h1_R = f(h1_ratios.get("R_tail_over_init"))
h1_p2r = f(h1_ratios.get("p2r_tail_over_init"))

imploder_proxy = (
    off_R is not None
    and off_p2r is not None
    and off_R <= float(${IMPL_R_MAX})
    and off_p2r >= float(${IMPL_P2R_MIN})
)
h1_shift_proxy = (
    imploder_proxy
    and h1_R is not None
    and h1_p2r is not None
    and (h1_R - off_R) >= float(${H1_MIN_DELTA_R})
    and h1_p2r <= (off_p2r * float(${H1_MAX_P2R_RATIO}))
)

report = {
    "iteration": "paper17-iter2",
    "purpose": "Pinned imploder reproduction harness (v18 homeostasis-only, pre/post H1)",
    "scripts": {
        "sim_v18": ${SIM_V18_SCRIPT@Q},
        "summary_helper": "experiments/scripts/homeostat_iter1_parity.py",
    },
    "envelope": {
        "seed": int(${SEED}),
        "nx": int(${NX}),
        "ny": int(${NY}),
        "dx": float(${DX}),
        "headless_steps": int(${HEADLESS_STEPS}),
        "snapshot_interval": int(${SNAPSHOT_INTERVAL}),
        "storage_mode": ${STORAGE_MODE@Q},
        "closure_mode": ${CLOSURE_MODE@Q},
        "nonlocal_mode": ${NONLOCAL_MODE@Q},
        "domain_mode": ${DOMAIN_MODE@Q},
        "domain_adapt_strength": float(${DOMAIN_ADAPT_STRENGTH}),
        "domain_adapt_interval": int(${DOMAIN_ADAPT_INTERVAL}),
        "metric_blend": float(${METRIC_BLEND}),
        "detk_reg_mode": ${DETK_REG_MODE@Q},
        "detk_min": float(${DETK_MIN}),
        "k_iso_eps": float(${K_ISO_EPS}),
        "init_field": str(Path(${INIT_FIELD@Q}).resolve()),
    },
    "cases": {
        "baseline_off": {
            "model_class": off_pack.get("model_class"),
            "homeostat_mode": off_pack.get("homeostat_mode"),
            "dt_policy": off_pack.get("dt_policy"),
            "dt_summary": off_pack.get("dt_summary"),
            "morphology_ratios": off_ratios,
            "run_summary": {
                "homeostat_engaged_fraction": off_summary.get("homeostat_engaged_fraction"),
                "homeostat_saturation_fraction": off_summary.get("homeostat_saturation_fraction"),
                "homeostat_saturation_invalid_threshold": off_summary.get("homeostat_saturation_invalid_threshold"),
                "homeostat_saturation_step_policy_id": off_summary.get("homeostat_saturation_step_policy_id"),
                "homeostat_validity_precedence_policy_id": off_summary.get("homeostat_validity_precedence_policy_id"),
                "domain_scale_ratio_median": off_summary.get("domain_scale_ratio_median"),
                "domain_cap_hit_fraction": off_summary.get("domain_cap_hit_fraction"),
                "homeostat_validity": off_summary.get("homeostat_validity"),
                "homeostat_invalid_reason": off_summary.get("homeostat_invalid_reason"),
            },
            "artifacts": {
                "log": str((OUT_DIR / "baseline-off" / "run.log").resolve()),
                "telemetry": str(off_tel.resolve()),
                "command": str((OUT_DIR / "baseline-off" / "command.txt").resolve()),
            },
        },
        "h1_domain": {
            "model_class": h1_pack.get("model_class"),
            "homeostat_mode": h1_pack.get("homeostat_mode"),
            "dt_policy": h1_pack.get("dt_policy"),
            "dt_summary": h1_pack.get("dt_summary"),
            "morphology_ratios": h1_ratios,
            "run_summary": {
                "homeostat_engaged_fraction": h1_summary.get("homeostat_engaged_fraction"),
                "homeostat_saturation_fraction": h1_summary.get("homeostat_saturation_fraction"),
                "homeostat_saturation_invalid_threshold": h1_summary.get("homeostat_saturation_invalid_threshold"),
                "homeostat_saturation_step_policy_id": h1_summary.get("homeostat_saturation_step_policy_id"),
                "homeostat_validity_precedence_policy_id": h1_summary.get("homeostat_validity_precedence_policy_id"),
                "domain_scale_ratio_median": h1_summary.get("domain_scale_ratio_median"),
                "domain_cap_hit_fraction": h1_summary.get("domain_cap_hit_fraction"),
                "homeostat_validity": h1_summary.get("homeostat_validity"),
                "homeostat_invalid_reason": h1_summary.get("homeostat_invalid_reason"),
            },
            "artifacts": {
                "log": str((OUT_DIR / "h1-domain" / "run.log").resolve()),
                "telemetry": str(h1_tel.resolve()),
                "command": str((OUT_DIR / "h1-domain" / "command.txt").resolve()),
            },
        },
    },
    "proxy_thresholds": {
        "baseline_imploder_r_tail_max": float(${IMPL_R_MAX}),
        "baseline_imploder_p2r_tail_min": float(${IMPL_P2R_MIN}),
        "h1_r_tail_delta_min": float(${H1_MIN_DELTA_R}),
        "h1_p2r_ratio_max": float(${H1_MAX_P2R_RATIO}),
    },
    "proxy_checks": {
        "baseline_imploder_proxy": bool(imploder_proxy),
        "h1_shift_proxy": bool(h1_shift_proxy),
    },
}

(OUT_DIR / "baseline_off_summary_pack.json").write_text(
    json.dumps(off_pack, indent=2, sort_keys=True), encoding="utf-8"
)
(OUT_DIR / "h1_domain_summary_pack.json").write_text(
    json.dumps(h1_pack, indent=2, sort_keys=True), encoding="utf-8"
)
(OUT_DIR / "imploder_harness_report.json").write_text(
    json.dumps(report, indent=2, sort_keys=True), encoding="utf-8"
)

print(f"[HARNESS] report={OUT_DIR / 'imploder_harness_report.json'}")
print(
    "[HARNESS] baseline_imploder_proxy="
    f"{report['proxy_checks']['baseline_imploder_proxy']} "
    "h1_shift_proxy="
    f"{report['proxy_checks']['h1_shift_proxy']}"
)
if not report["proxy_checks"]["baseline_imploder_proxy"]:
    raise SystemExit(
        "[HARNESS] baseline imploder proxy did not trigger; check envelope pinning."
    )
PY

echo "[DONE] v18 Iteration-2 imploder harness artifacts stored under ${OUT_DIR}"
