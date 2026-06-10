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

usage() {
  cat <<'EOF'
Usage:
  bash experiments/scripts/run_landscape_agent_request.sh [options]

Required:
  --mode visualize|analyze
  --input-type spec|init_field
  --input-path <path>
  --nx <int> --ny <int> --dx <float>

Common options:
  --steps <int>                   (default: 200)
  --seed <int>                    (default: 1)
  --out-root <path>               (default: outputs/p15-agent-request)
  --sim-script <path>             (default: simulations/active/simulation-v16-cuda-sweetspot.py)
  --solver-flags "<flags>"        (default: --closure-mode soft --nonlocal-mode off --domain-mode fixed)
  --snapshot-interval <int>       (default: 20)
  --storage-mode memory|disk      (default: memory)

Analysis options:
  --thresholds-json <path>        (default: experiments/scripts/landscape_readback_thresholds.json)
  --beta-rb <float>               (default: 1.0)
  --frg-beta2 <float>             (default: 2.0)
  --field-interval <int>          (default: 1)
  --field-downsample <int>        (default: 2)

Detectability options:
  --family <cell-0..cell-4>
  --spec-path <path>              (optional, for init_field detectability)
  --run-detect auto|0|1           (default: auto)
  --strict-detect 0|1             (default: 1)

Spec compile options:
  --preview 0|1                   (default: 1 for visualize, 0 for analyze)

Request file:
  --request-json <path>
    JSON keys can include:
    mode,input_type,input_path,nx,ny,dx,steps,seed,sim_script,out_root,family,spec_path,
    thresholds_json,solver_flags,snapshot_interval,storage_mode,beta_rb,frg_beta2,
    field_interval,field_downsample,run_detect,strict_detect,preview

Examples:
  bash experiments/scripts/run_landscape_agent_request.sh \
    --mode visualize \
    --input-type spec \
    --input-path configs/landscapes/cell-4.json \
    --nx 512 --ny 512 --dx 0.1 \
    --steps 200 \
    --out-root outputs/p15-agent-vis-cell4

  bash experiments/scripts/run_landscape_agent_request.sh \
    --mode analyze \
    --input-type init_field \
    --input-path outputs/p15-iter5-efficacy/compiled-fields/cell-3-nx128-ny128/init_field.npz \
    --nx 128 --ny 128 --dx 0.1 \
    --steps 200 \
    --seed 1 \
    --out-root outputs/p15-agent-analysis-cell3
EOF
}

MODE=""
INPUT_TYPE=""
INPUT_PATH=""
SPEC_PATH=""
FAMILY=""
NX=""
NY=""
DX=""
STEPS="200"
SEED="1"
SIM_SCRIPT="simulations/active/simulation-v16-cuda-sweetspot.py"
OUT_ROOT="outputs/p15-agent-request"
THRESHOLDS_JSON="experiments/scripts/landscape_readback_thresholds.json"
SOLVER_FLAGS="--closure-mode soft --nonlocal-mode off --domain-mode fixed"
SNAPSHOT_INTERVAL="20"
STORAGE_MODE="memory"
BETA_RB="1.0"
FRG_BETA2="2.0"
FIELD_INTERVAL="1"
FIELD_DOWNSAMPLE="2"
RUN_DETECT="auto"
STRICT_DETECT="1"
PREVIEW=""

resolve_path() {
  local p="$1"
  if [[ "$p" = /* ]]; then
    echo "$p"
  else
    echo "${ROOT_DIR}/$p"
  fi
}

load_request_json() {
  local path="$1"
  local abs_path
  abs_path="$(resolve_path "$path")"
  if [[ ! -f "$abs_path" ]]; then
    echo "[ERROR] --request-json not found: $abs_path" >&2
    exit 1
  fi
  eval "$(
    "${PYTHON_BIN}" - "$abs_path" <<'PY'
import json
import shlex
import sys
from pathlib import Path

path = Path(sys.argv[1])
cfg = json.loads(path.read_text(encoding="utf-8"))
if not isinstance(cfg, dict):
    raise SystemExit("request-json must contain a JSON object")

mapping = {
    "mode": "MODE",
    "input_type": "INPUT_TYPE",
    "input_path": "INPUT_PATH",
    "spec_path": "SPEC_PATH",
    "family": "FAMILY",
    "nx": "NX",
    "ny": "NY",
    "dx": "DX",
    "steps": "STEPS",
    "seed": "SEED",
    "sim_script": "SIM_SCRIPT",
    "out_root": "OUT_ROOT",
    "thresholds_json": "THRESHOLDS_JSON",
    "solver_flags": "SOLVER_FLAGS",
    "snapshot_interval": "SNAPSHOT_INTERVAL",
    "storage_mode": "STORAGE_MODE",
    "beta_rb": "BETA_RB",
    "frg_beta2": "FRG_BETA2",
    "field_interval": "FIELD_INTERVAL",
    "field_downsample": "FIELD_DOWNSAMPLE",
    "run_detect": "RUN_DETECT",
    "strict_detect": "STRICT_DETECT",
    "preview": "PREVIEW",
}

for key, var in mapping.items():
    if key not in cfg:
        continue
    val = cfg[key]
    if isinstance(val, bool):
        sval = "1" if val else "0"
    else:
        sval = str(val)
    print(f"{var}={shlex.quote(sval)}")
PY
  )"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --help|-h)
      usage
      exit 0
      ;;
    --request-json)
      load_request_json "$2"
      shift 2
      ;;
    --mode) MODE="$2"; shift 2 ;;
    --input-type) INPUT_TYPE="$2"; shift 2 ;;
    --input-path) INPUT_PATH="$2"; shift 2 ;;
    --spec-path) SPEC_PATH="$2"; shift 2 ;;
    --family) FAMILY="$2"; shift 2 ;;
    --nx) NX="$2"; shift 2 ;;
    --ny) NY="$2"; shift 2 ;;
    --dx) DX="$2"; shift 2 ;;
    --steps) STEPS="$2"; shift 2 ;;
    --seed) SEED="$2"; shift 2 ;;
    --sim-script) SIM_SCRIPT="$2"; shift 2 ;;
    --out-root) OUT_ROOT="$2"; shift 2 ;;
    --thresholds-json) THRESHOLDS_JSON="$2"; shift 2 ;;
    --solver-flags) SOLVER_FLAGS="$2"; shift 2 ;;
    --snapshot-interval) SNAPSHOT_INTERVAL="$2"; shift 2 ;;
    --storage-mode) STORAGE_MODE="$2"; shift 2 ;;
    --beta-rb) BETA_RB="$2"; shift 2 ;;
    --frg-beta2) FRG_BETA2="$2"; shift 2 ;;
    --field-interval) FIELD_INTERVAL="$2"; shift 2 ;;
    --field-downsample) FIELD_DOWNSAMPLE="$2"; shift 2 ;;
    --run-detect) RUN_DETECT="$2"; shift 2 ;;
    --strict-detect) STRICT_DETECT="$2"; shift 2 ;;
    --preview) PREVIEW="$2"; shift 2 ;;
    *)
      echo "[ERROR] unknown argument: $1" >&2
      usage
      exit 1
      ;;
  esac
done

if [[ -z "$MODE" || -z "$INPUT_TYPE" || -z "$INPUT_PATH" || -z "$NX" || -z "$NY" || -z "$DX" ]]; then
  echo "[ERROR] missing required fields. Need mode, input-type, input-path, nx, ny, dx." >&2
  usage
  exit 1
fi

if [[ "$MODE" != "visualize" && "$MODE" != "analyze" ]]; then
  echo "[ERROR] --mode must be visualize|analyze, got: $MODE" >&2
  exit 1
fi
if [[ "$INPUT_TYPE" != "spec" && "$INPUT_TYPE" != "init_field" ]]; then
  echo "[ERROR] --input-type must be spec|init_field, got: $INPUT_TYPE" >&2
  exit 1
fi
if [[ "$RUN_DETECT" != "auto" && "$RUN_DETECT" != "0" && "$RUN_DETECT" != "1" ]]; then
  echo "[ERROR] --run-detect must be auto|0|1, got: $RUN_DETECT" >&2
  exit 1
fi
if [[ "$STRICT_DETECT" != "0" && "$STRICT_DETECT" != "1" ]]; then
  echo "[ERROR] --strict-detect must be 0|1, got: $STRICT_DETECT" >&2
  exit 1
fi
if [[ "$STORAGE_MODE" != "memory" && "$STORAGE_MODE" != "disk" ]]; then
  echo "[ERROR] --storage-mode must be memory|disk, got: $STORAGE_MODE" >&2
  exit 1
fi

if [[ -z "$PREVIEW" ]]; then
  if [[ "$MODE" == "visualize" ]]; then
    PREVIEW="1"
  else
    PREVIEW="0"
  fi
fi

OUT_ROOT_ABS="$(resolve_path "$OUT_ROOT")"
mkdir -p "$OUT_ROOT_ABS"

SIM_SCRIPT_ABS="$(resolve_path "$SIM_SCRIPT")"
if [[ ! -f "$SIM_SCRIPT_ABS" ]]; then
  echo "[ERROR] sim script not found: $SIM_SCRIPT_ABS" >&2
  exit 1
fi

INPUT_PATH_ABS="$(resolve_path "$INPUT_PATH")"
SPEC_PATH_ABS=""
if [[ -n "$SPEC_PATH" ]]; then
  SPEC_PATH_ABS="$(resolve_path "$SPEC_PATH")"
fi

if [[ "$INPUT_TYPE" == "spec" ]]; then
  if [[ ! -f "$INPUT_PATH_ABS" ]]; then
    echo "[ERROR] spec file not found: $INPUT_PATH_ABS" >&2
    exit 1
  fi
else
  if [[ ! -f "$INPUT_PATH_ABS" ]]; then
    echo "[ERROR] init-field file not found: $INPUT_PATH_ABS" >&2
    exit 1
  fi
fi

THRESHOLDS_JSON_ABS="$(resolve_path "$THRESHOLDS_JSON")"
if [[ "$MODE" == "analyze" && ! -f "$THRESHOLDS_JSON_ABS" ]]; then
  echo "[ERROR] thresholds file not found: $THRESHOLDS_JSON_ABS" >&2
  exit 1
fi

read -r -a solver_flags_arr <<< "$SOLVER_FLAGS"

COMPILED_DIR="${OUT_ROOT_ABS}/compiled"
VIS_DIR="${OUT_ROOT_ABS}/visualization"
ANALYSIS_DIR="${OUT_ROOT_ABS}/analysis"
mkdir -p "$VIS_DIR"

INIT_FIELD_ABS=""
SPEC_FOR_DETECT=""

if [[ "$INPUT_TYPE" == "spec" ]]; then
  mkdir -p "$COMPILED_DIR"
  echo "[RUN] validate spec"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/validate_landscape_spec.py" \
    --spec "$INPUT_PATH_ABS" > "${OUT_ROOT_ABS}/validate_spec.log" 2>&1

  echo "[RUN] compile field"
  compile_cmd=(
    "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/build_coherence_landscape.py"
    --spec "$INPUT_PATH_ABS"
    --nx "$NX" --ny "$NY" --dx "$DX"
    --out "$COMPILED_DIR"
  )
  if [[ "$PREVIEW" == "1" ]]; then
    compile_cmd+=(--preview)
  fi
  "${compile_cmd[@]}" > "${OUT_ROOT_ABS}/compile.log" 2>&1

  INIT_FIELD_ABS="${COMPILED_DIR}/init_field.npz"
  SPEC_FOR_DETECT="$INPUT_PATH_ABS"
else
  INIT_FIELD_ABS="$INPUT_PATH_ABS"
  if [[ -n "$SPEC_PATH_ABS" ]]; then
    SPEC_FOR_DETECT="$SPEC_PATH_ABS"
  fi
fi

run_detect_now=0
if [[ "$RUN_DETECT" == "1" ]]; then
  run_detect_now=1
elif [[ "$RUN_DETECT" == "auto" ]]; then
  if [[ -n "$FAMILY" && -n "$SPEC_FOR_DETECT" ]]; then
    run_detect_now=1
  fi
fi

if [[ "$run_detect_now" == "1" ]]; then
  if [[ -z "$FAMILY" || -z "$SPEC_FOR_DETECT" ]]; then
    echo "[ERROR] detectability requested but missing --family or spec path." >&2
    exit 1
  fi
  detect_cmd=(
    "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/check_landscape_detectability.py"
    --init-field "$INIT_FIELD_ABS"
    --spec "$SPEC_FOR_DETECT"
    --family "$FAMILY"
    --report-out "${OUT_ROOT_ABS}/detectability_report.json"
  )
  if [[ "$STRICT_DETECT" == "1" ]]; then
    detect_cmd+=(--strict)
  fi
  echo "[RUN] detectability gate"
  "${detect_cmd[@]}" > "${OUT_ROOT_ABS}/detectability.log" 2>&1
elif [[ "$RUN_DETECT" != "0" ]]; then
  echo "[WARN] detectability skipped (missing family/spec for detect assertions)." | tee "${OUT_ROOT_ABS}/detectability_skip.warn"
fi

SIM_STEM="$(basename "$SIM_SCRIPT_ABS" .py)"

if [[ "$MODE" == "visualize" ]]; then
  echo "[RUN] visualize"
  viz_cmd=(
    "${PYTHON_BIN}" "$SIM_SCRIPT_ABS"
    --headless
    --headless-steps "$STEPS"
    --nx "$NX" --ny "$NY" --dx "$DX"
    --seed "$SEED"
    --snapshot-interval "$SNAPSHOT_INTERVAL"
    --storage-mode "$STORAGE_MODE"
  )
  viz_cmd+=("${solver_flags_arr[@]}")
  viz_cmd+=(
    --init-mode field
    --init-field "$INIT_FIELD_ABS"
    --init-field-key C0
    --init-flux-hints off
  )
  (cd "$ROOT_DIR" && "${viz_cmd[@]}") > "${OUT_ROOT_ABS}/visualize.log" 2>&1

  if [[ -f "${ROOT_DIR}/simulation_output.mp4" ]]; then
    mv "${ROOT_DIR}/simulation_output.mp4" "${VIS_DIR}/simulation_output.mp4"
  elif [[ -f "${ROOT_DIR}/simulation_output.gif" ]]; then
    mv "${ROOT_DIR}/simulation_output.gif" "${VIS_DIR}/simulation_output.gif"
  else
    echo "[WARN] simulation animation output not found in repo root." | tee "${OUT_ROOT_ABS}/visualize_output.warn"
  fi
else
  echo "[RUN] analyze (Tier-B)"
  mkdir -p "$ANALYSIS_DIR"
  sim_extra_args="${SOLVER_FLAGS} --init-mode field --init-field ${INIT_FIELD_ABS} --init-field-key C0 --init-flux-hints off"
  "${PYTHON_BIN}" "${ROOT_DIR}/experiments/scripts/run_readback_tierB.py" \
    --sim-script "$SIM_SCRIPT_ABS" \
    --python-bin "$PYTHON_BIN" \
    --seed "$SEED" \
    --nx "$NX" --ny "$NY" --dx "$DX" \
    --steps "$STEPS" \
    --snapshot-interval "$SNAPSHOT_INTERVAL" \
    --storage-mode "$STORAGE_MODE" \
    --beta-rb "$BETA_RB" \
    --frg-beta2 "$FRG_BETA2" \
    --field-interval "$FIELD_INTERVAL" \
    --field-downsample "$FIELD_DOWNSAMPLE" \
    --thresholds-json "$THRESHOLDS_JSON_ABS" \
    --out-dir "$ANALYSIS_DIR" \
    --sim-extra-args "$sim_extra_args" \
    > "${OUT_ROOT_ABS}/analyze.log" 2>&1

  SCORES_JSON="${ANALYSIS_DIR}/${SIM_STEM}/seed-${SEED}/scores.json"
  if [[ ! -f "$SCORES_JSON" ]]; then
    echo "[ERROR] missing scores after analysis: $SCORES_JSON" >&2
    exit 1
  fi

  "${PYTHON_BIN}" - "$SCORES_JSON" "${OUT_ROOT_ABS}/analysis_interpretation.md" <<'PY'
import json
import sys
from pathlib import Path

scores_path = Path(sys.argv[1])
out_path = Path(sys.argv[2])
s = json.loads(scores_path.read_text(encoding="utf-8"))

def g(key):
    return s.get(key)

fails = list(g("strict_failed_thresholds") or [])
strict_ok = bool(g("paper15_effective"))

hints = {
    "OCR_active": "Insufficient rb dominance in active mask; tune blend/kappa.",
    "FRG_ratio": "Saturation/conditioning regime issue; adjust blend away from failure edge.",
    "|DeltaRLI_auc|": "Weak loop-shift visibility; try longer horizon.",
}

lines = [
    "# Agent Analysis Interpretation",
    "",
    f"- scores_json: `{scores_path}`",
    f"- decision_loose: `{g('decision_loose')}`",
    f"- decision_strict: `{g('decision_strict')}`",
    f"- paper15_effective: `{g('paper15_effective')}`",
    f"- thresholds_source: `{g('thresholds_source')}`",
    "",
    "## Core Metrics",
    "",
    f"- OCR_active_median_rb: `{g('OCR_active_median_rb')}`",
    f"- FRG1_median: `{g('FRG1_median')}`",
    f"- FRG2_median: `{g('FRG2_median')}`",
    f"- FRG_saturation_ratio: `{g('FRG_saturation_ratio')}`",
    f"- LCE_C_auc: `{g('LCE_C_auc')}`",
    f"- DeltaRLI_auc: `{g('DeltaRLI_auc')}`",
    "",
]

if strict_ok:
    lines.extend([
        "## Interpretation",
        "",
        "Strict Paper-15 gates are satisfied. This run is claim-grade under the locked threshold profile.",
        "",
    ])
else:
    lines.extend([
        "## Interpretation",
        "",
        "Strict Paper-15 gates are not fully satisfied.",
        f"- strict_failed_thresholds: `{fails}`",
        "",
        "Failure hints:",
    ])
    for gate in fails:
        if gate in hints:
            lines.append(f"- `{gate}`: {hints[gate]}")
    lines.append("")

margins = {
    "strict_margin_OCR": g("strict_margin_OCR"),
    "strict_margin_FRG1": g("strict_margin_FRG1"),
    "strict_margin_FRG2": g("strict_margin_FRG2"),
    "strict_margin_FRG_ratio": g("strict_margin_FRG_ratio"),
    "strict_margin_LCE": g("strict_margin_LCE"),
    "strict_margin_abs_DeltaRLI": g("strict_margin_abs_DeltaRLI"),
}
lines.extend(["## Strict Margins", ""])
for k, v in margins.items():
    lines.append(f"- {k}: `{v}`")
lines.append("")

out_path.write_text("\n".join(lines), encoding="utf-8")
PY
fi

"${PYTHON_BIN}" - "${OUT_ROOT_ABS}/request_manifest.json" \
  "$MODE" "$INPUT_TYPE" "$INPUT_PATH_ABS" "$SPEC_FOR_DETECT" "$FAMILY" \
  "$NX" "$NY" "$DX" "$STEPS" "$SEED" "$SIM_SCRIPT_ABS" "$OUT_ROOT_ABS" \
  "$THRESHOLDS_JSON_ABS" "$SOLVER_FLAGS" "$SNAPSHOT_INTERVAL" "$STORAGE_MODE" \
  "$BETA_RB" "$FRG_BETA2" "$FIELD_INTERVAL" "$FIELD_DOWNSAMPLE" "$RUN_DETECT" "$STRICT_DETECT" "$PREVIEW" <<'PY'
import json
import sys
from datetime import datetime, timezone

(
    out,
    mode,
    input_type,
    input_path,
    spec_path,
    family,
    nx,
    ny,
    dx,
    steps,
    seed,
    sim_script,
    out_root,
    thresholds_json,
    solver_flags,
    snapshot_interval,
    storage_mode,
    beta_rb,
    frg_beta2,
    field_interval,
    field_downsample,
    run_detect,
    strict_detect,
    preview,
) = sys.argv[1:]

payload = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "mode": mode,
    "input_type": input_type,
    "input_path": input_path,
    "spec_path": spec_path,
    "family": family,
    "nx": int(nx),
    "ny": int(ny),
    "dx": float(dx),
    "steps": int(steps),
    "seed": int(seed),
    "sim_script": sim_script,
    "out_root": out_root,
    "thresholds_json": thresholds_json,
    "solver_flags": solver_flags,
    "snapshot_interval": int(snapshot_interval),
    "storage_mode": storage_mode,
    "beta_rb": beta_rb,
    "frg_beta2": frg_beta2,
    "field_interval": field_interval,
    "field_downsample": field_downsample,
    "run_detect": run_detect,
    "strict_detect": strict_detect,
    "preview": preview,
}
with open(out, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
PY

echo "[DONE] mode=${MODE}"
echo "[DONE] out_root=${OUT_ROOT_ABS}"
echo "[DONE] manifest=${OUT_ROOT_ABS}/request_manifest.json"
if [[ "$MODE" == "visualize" ]]; then
  echo "[DONE] visualization_dir=${VIS_DIR}"
else
  echo "[DONE] scores=${ANALYSIS_DIR}/${SIM_STEM}/seed-${SEED}/scores.json"
  echo "[DONE] interpretation=${OUT_ROOT_ABS}/analysis_interpretation.md"
fi
