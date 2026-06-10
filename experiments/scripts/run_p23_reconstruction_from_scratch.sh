#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=experiments/scripts/_reconstruction_common.sh
source "${SCRIPT_DIR}/_reconstruction_common.sh"

REPO_ROOT="$(recon_repo_root)"
cd "$REPO_ROOT"

PYTHON_BIN=""
RUN_ID="$(date +%Y%m%d-%H%M%S)"
OUT_ROOT=""
FROM_STAGE="prelock"
TO_STAGE="cross"
RESUME_MANIFEST=""
PRELOCK_SUMMARY_PATH=""

ADAPT3_P22_ROOT="outputs/p22/S202-e084-i17-appendixje-j7-fielddump-novideo-1000steps-2026-03-30-r1"
ADAPT50_P22_ROOT="outputs/p22/S213-e088-i17-appendixje-j7-fielddump-novideo-1000steps-adapt50-2026-03-30-r1"
P22_SOURCE_ROOT=""
P22_CUDA_DEVICES=""
P22_HEADLESS_STEPS="1000"
P22_READBACK_FIELD_INTERVAL="1"
ADAPT3_PLAN_TEMPLATE="experiments/configs/p23_import_plan_v1.adapt3_s202_bothcells_1000.json"
ADAPT50_PLAN_TEMPLATE="experiments/configs/p23_import_plan_v1.adapt50_s213_bothcells_1000.json"
ADAPT3_ROW_PREFIX="adapt3"
ADAPT50_ROW_PREFIX="adapt50"
VIZ_STEPS="0,1,10,100,700,1000"
ADAPT3_IDENTITY_SUMMARY=""
ADAPT50_IDENTITY_SUMMARY=""
EVIDENCE_TIER="extended"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --python-bin)
      PYTHON_BIN="$2"; shift 2 ;;
    --run-id)
      RUN_ID="$2"; shift 2 ;;
    --out-root)
      OUT_ROOT="$2"; shift 2 ;;
    --from-stage)
      FROM_STAGE="$2"; shift 2 ;;
    --to-stage)
      TO_STAGE="$2"; shift 2 ;;
    --resume-manifest)
      RESUME_MANIFEST="$2"; shift 2 ;;
    --prelock-summary-path)
      PRELOCK_SUMMARY_PATH="$2"; shift 2 ;;
    --adapt3-p22-root)
      ADAPT3_P22_ROOT="$2"; shift 2 ;;
    --adapt50-p22-root)
      ADAPT50_P22_ROOT="$2"; shift 2 ;;
    --p22-source-root)
      P22_SOURCE_ROOT="$2"; shift 2 ;;
    --p22-cuda-devices)
      P22_CUDA_DEVICES="$2"; shift 2 ;;
    --p22-headless-steps)
      P22_HEADLESS_STEPS="$2"; shift 2 ;;
    --p22-readback-field-interval)
      P22_READBACK_FIELD_INTERVAL="$2"; shift 2 ;;
    --adapt3-plan-template)
      ADAPT3_PLAN_TEMPLATE="$2"; shift 2 ;;
    --adapt50-plan-template)
      ADAPT50_PLAN_TEMPLATE="$2"; shift 2 ;;
    --adapt3-row-prefix)
      ADAPT3_ROW_PREFIX="$2"; shift 2 ;;
    --adapt50-row-prefix)
      ADAPT50_ROW_PREFIX="$2"; shift 2 ;;
    --viz-steps)
      VIZ_STEPS="$2"; shift 2 ;;
    --adapt3-identity-summary-path)
      ADAPT3_IDENTITY_SUMMARY="$2"; shift 2 ;;
    --adapt50-identity-summary-path)
      ADAPT50_IDENTITY_SUMMARY="$2"; shift 2 ;;
    --evidence-tier)
      EVIDENCE_TIER="$2"; shift 2 ;;
    -h|--help)
      cat <<'EOF'
usage: run_p23_reconstruction_from_scratch.sh [options]

Options:
  --python-bin PATH
  --run-id ID                           default: UTC timestamp
  --out-root PATH                       default: outputs/p23/reconstruction-${run_id}
  --from-stage STAGE                    default: prelock
  --to-stage STAGE                      default: cross
  --resume-manifest PATH                reconstruction_state.jsonl from prior run
  --prelock-summary-path PATH           optional external prelock summary
  --adapt3-p22-root PATH                default: S202 root
  --adapt50-p22-root PATH               default: S213 root
  --p22-source-root PATH                default: <out-root>/p22-sources
  --p22-cuda-devices CSV                optional, forwarded to P22 J7 runs
  --p22-headless-steps N                default: 1000
  --p22-readback-field-interval N       default: 1
  --adapt3-plan-template PATH           default: p23 adapt3 S202 plan template
  --adapt50-plan-template PATH          default: p23 adapt50 S213 plan template
  --adapt3-row-prefix STR               default: adapt3
  --adapt50-row-prefix STR              default: adapt50
  --viz-steps CSV                       default: 0,1,10,100,700,1000
  --adapt3-identity-summary-path PATH   optional; enables adapt3 P7/P8
  --adapt50-identity-summary-path PATH  optional; enables adapt50 P7/P8
  --evidence-tier TIER                  one of: core, closure, extended
                                        default: extended

Stage order:
  p22-sources, prelock, adapt3, adapt50, cross

Notes:
  - this wrapper reconstructs the main P23 stacks from supplied P22 roots.
  - if stage `p22-sources` is included, the wrapper first generates fresh P22
    source roots (adapt interval 3 and 50) and then uses those for P23 stages.
  - P22 roots must contain 1000-step J7 summaries/rows; direct-surface runs are
    required for full P1e-v3/P1viz provenance parity.
  - P7/P8 are optional and run per-envelope only when identity summary paths are
    provided.
  - evidence tiers:
      core     = P0..P5 (paper spine)
      closure  = core + P6 (+ optional P7/P8)
      extended = closure + P1e-v3 + P1viz + P1f + cross comparison
EOF
      exit 0 ;;
    *)
      recon_die "unknown arg: $1" ;;
  esac
done

case "$EVIDENCE_TIER" in
  core|closure|extended) ;;
  *)
    recon_die "invalid --evidence-tier: $EVIDENCE_TIER (expected core|closure|extended)"
    ;;
esac

if [[ -z "$OUT_ROOT" ]]; then
  if [[ -n "$RESUME_MANIFEST" ]]; then
    OUT_ROOT="$(cd "$(dirname "$RESUME_MANIFEST")" && pwd)"
  else
    OUT_ROOT="outputs/p23/reconstruction-${RUN_ID}"
  fi
fi
PYTHON_BIN="$(recon_resolve_python_bin "$REPO_ROOT" "$PYTHON_BIN")"

if [[ -n "$RESUME_MANIFEST" ]]; then
  STATE_FILE="$RESUME_MANIFEST"
  [[ -f "$STATE_FILE" ]] || recon_die "resume manifest not found: $STATE_FILE"
else
  STATE_FILE="${OUT_ROOT}/reconstruction_state.jsonl"
fi
SUMMARY_FILE="${OUT_ROOT}/reconstruction_summary.json"
mkdir -p "$OUT_ROOT"

if [[ -z "$P22_SOURCE_ROOT" ]]; then
  P22_SOURCE_ROOT="${OUT_ROOT}/p22-sources"
fi

STAGES=(p22-sources prelock adapt3 adapt50 cross)

stage_index() {
  local target="$1"
  local i=0
  for s in "${STAGES[@]}"; do
    if [[ "$s" == "$target" ]]; then
      echo "$i"
      return 0
    fi
    i=$((i + 1))
  done
  return 1
}

FROM_IDX="$(stage_index "$FROM_STAGE")" || recon_die "invalid --from-stage: $FROM_STAGE"
TO_IDX="$(stage_index "$TO_STAGE")" || recon_die "invalid --to-stage: $TO_STAGE"
if (( FROM_IDX > TO_IDX )); then
  recon_die "from-stage must be <= to-stage"
fi

stage_enabled() {
  local s="$1"
  local idx
  idx="$(stage_index "$s")" || return 1
  (( idx >= FROM_IDX && idx <= TO_IDX ))
}

assert_summary_all_pass() {
  local summary_path="$1"
  local label="$2"
  [[ -f "$summary_path" ]] || recon_die "missing summary for ${label}: $summary_path"
  python3 - "$summary_path" "$label" <<'PY'
import json
import sys

summary_path, label = sys.argv[1:]
with open(summary_path, "r", encoding="utf-8") as f:
    payload = json.load(f)

checks = payload.get("checks") if isinstance(payload, dict) else None
checks_all = None
if isinstance(checks, dict):
    checks_all = checks.get("all_pass")
top_all = payload.get("all_pass") if isinstance(payload, dict) else None

if checks_all is True or top_all is True:
    raise SystemExit(0)
print(f"[reconstruction][error] {label} summary not all-pass: {summary_path}", file=sys.stderr)
print(json.dumps({"checks.all_pass": checks_all, "all_pass": top_all}, sort_keys=True), file=sys.stderr)
raise SystemExit(1)
PY
}

assert_summary_nonempty_rows() {
  local summary_path="$1"
  local label="$2"
  [[ -f "$summary_path" ]] || recon_die "missing summary for ${label}: $summary_path"
  python3 - "$summary_path" "$label" <<'PY'
import json
import sys

summary_path, label = sys.argv[1:]
with open(summary_path, "r", encoding="utf-8") as f:
    payload = json.load(f)

rows_count = int(payload.get("rows_count") or 0) if isinstance(payload, dict) else 0
case_summaries = payload.get("case_summaries") if isinstance(payload, dict) else []
if rows_count > 0 and isinstance(case_summaries, list) and len(case_summaries) > 0:
    raise SystemExit(0)

print(f"[reconstruction][error] {label} summary missing row/case evidence: {summary_path}", file=sys.stderr)
print(json.dumps({"rows_count": rows_count, "case_summaries_count": len(case_summaries) if isinstance(case_summaries, list) else -1}, sort_keys=True), file=sys.stderr)
raise SystemExit(1)
PY
}

require_path() {
  local p="$1"
  [[ -e "$p" ]] || recon_die "required path missing: $p"
}

build_import_plan() {
  local template_path="$1"
  local out_path="$2"
  local plan_id="$3"
  local source_root="$4"
  local row_prefix="$5"
  python3 - "$template_path" "$out_path" "$plan_id" "$source_root" "$row_prefix" <<'PY'
import json
import pathlib
import re
import sys

template_path, out_path, plan_id, source_root, row_prefix = sys.argv[1:]
with open(template_path, "r", encoding="utf-8") as f:
    payload = json.load(f)

payload["plan_id"] = plan_id
payload["required_decisive_roots"] = [source_root]

imports = payload.get("imports") or []
for row in imports:
    old_row_id = str(row.get("row_id") or "")
    if old_row_id:
        new_row_id = re.sub(r"^s[0-9]+_", f"{row_prefix}_", old_row_id)
        if new_row_id == old_row_id:
            new_row_id = f"{row_prefix}_{old_row_id}"
        row["row_id"] = new_row_id
    row["source_root"] = source_root

out = pathlib.Path(out_path)
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=False)
    f.write("\n")
PY
}

run_stage_bundle() {
  local stage="$1"
  local root="$2"
  local fn="$3"

  if ! stage_enabled "$stage"; then
    return 0
  fi
  if recon_stage_completed "$STATE_FILE" "$stage"; then
    recon_info "skip completed stage: $stage"
    return 0
  fi

  recon_assert_immutable_root "$root"
  recon_info "start stage: $stage"
  recon_log_event "$STATE_FILE" "$stage" "started" "$root" "running"
  if "$fn" "$root"; then
    recon_log_event "$STATE_FILE" "$stage" "completed" "$root" "ok"
    recon_info "completed stage: $stage"
  else
    recon_log_event "$STATE_FILE" "$stage" "failed" "$root" "command_failed"
    recon_write_summary "$STATE_FILE" "$SUMMARY_FILE"
    recon_die "stage failed: $stage"
  fi
}

resolve_prelock_summary_path() {
  if [[ -n "$PRELOCK_SUMMARY_PATH" ]]; then
    echo "$PRELOCK_SUMMARY_PATH"
  else
    echo "${OUT_ROOT}/prelock/reports/p23_p1_prelock_closure_summary_v1.json"
  fi
}

run_stage_prelock() {
  local stage_root="$1"
  "$PYTHON_BIN" experiments/scripts/p23_p1_prelock_closure_runner.py \
    --out-root "$stage_root"
  assert_summary_all_pass \
    "$stage_root/reports/p23_p1_prelock_closure_summary_v1.json" \
    "prelock"
}

run_stage_p22_sources() {
  local stage_root="$1"
  local adapt3_root="${stage_root}/adapt3-1000"
  local adapt50_root="${stage_root}/adapt50-1000"

  local cmd_a3=(
    "$PYTHON_BIN" experiments/scripts/p22_j7_conservation_observer_closure_runner.py
    --out-root "$adapt3_root"
    --headless-steps "$P22_HEADLESS_STEPS"
    --domain-adapt-interval 3
    --readback-field-dump
    --readback-field-interval "$P22_READBACK_FIELD_INTERVAL"
    --no-video
  )
  if [[ -n "$P22_CUDA_DEVICES" ]]; then
    cmd_a3+=(--cuda-devices "$P22_CUDA_DEVICES")
  fi
  "${cmd_a3[@]}"
  assert_summary_all_pass \
    "$adapt3_root/reports/p22_j7_conservation_observer_closure_summary_v1.json" \
    "p22-sources-adapt3"

  local cmd_a50=(
    "$PYTHON_BIN" experiments/scripts/p22_j7_conservation_observer_closure_runner.py
    --out-root "$adapt50_root"
    --headless-steps "$P22_HEADLESS_STEPS"
    --domain-adapt-interval 50
    --readback-field-dump
    --readback-field-interval "$P22_READBACK_FIELD_INTERVAL"
    --no-video
  )
  if [[ -n "$P22_CUDA_DEVICES" ]]; then
    cmd_a50+=(--cuda-devices "$P22_CUDA_DEVICES")
  fi
  "${cmd_a50[@]}"
  assert_summary_all_pass \
    "$adapt50_root/reports/p22_j7_conservation_observer_closure_summary_v1.json" \
    "p22-sources-adapt50"

  ADAPT3_P22_ROOT="$adapt3_root"
  ADAPT50_P22_ROOT="$adapt50_root"
}

run_envelope_main() {
  local stage_root="$1"
  local label="$2"
  local p22_root="$3"
  local plan_template="$4"
  local row_prefix="$5"
  local identity_summary_path="$6"

  local plan_path="${stage_root}/plans/p23_import_plan_${label}_generated_v1.json"
  local plan_id="p23_reconstruction_import_plan_${label}_${RUN_ID}"
  local prelock_summary
  prelock_summary="$(resolve_prelock_summary_path)"

  require_path "$p22_root"
  require_path "$plan_template"
  require_path "$prelock_summary"
  require_path "$p22_root/reports/p22_j7_conservation_observer_closure_summary_v1.json"

  build_import_plan "$plan_template" "$plan_path" "$plan_id" "$p22_root" "$row_prefix"

  local p0_root="${stage_root}/p0-baseline-import-lock"
  local p1_root="${stage_root}/p1-basin-observer"
  local p1b_root="${stage_root}/p1b-topological-element-observer"
  local p1c_root="${stage_root}/p1c-topology-relation"
  local p1d_root="${stage_root}/p1d-taxonomy-readout"
  local p2_root="${stage_root}/p2-degeneracy-witness"
  local p3_root="${stage_root}/p3-daughter-localization"
  local p4_root="${stage_root}/p4-persistence-remerge"
  local p5_root="${stage_root}/p5-level-decision"
  local p6_root="${stage_root}/p6-reinforcement-lens"
  local p1e_v3_root="${stage_root}/p1e-v3-primitive-composition-observer"
  local p1viz_root="${stage_root}/p1viz-ab-checkpoint-and-plate"
  local p1f_a_root="${stage_root}/p1f-a-reinforcement-observer"
  local p1f_b_root="${stage_root}/p1f-b-reinforcement-regime"
  local p7_root="${stage_root}/p7-identity-basin-sidecar"
  local p8_root="${stage_root}/p8-data-schema-safety-closure"
  local row_ids="${row_prefix}_cell1_execute_r1,${row_prefix}_cell4_execute_r1"

  "$PYTHON_BIN" experiments/scripts/p23_p0_baseline_import_lock_runner.py \
    --out-root "$p0_root" \
    --import-plan-path "$plan_path"
  assert_summary_all_pass "$p0_root/reports/p23_import_summary_v1.json" "${label}-p0"

  "$PYTHON_BIN" experiments/scripts/p23_p1_basin_observer_runner.py \
    --out-root "$p1_root" \
    --p0-root "$p0_root" \
    --prelock-summary "$prelock_summary"
  assert_summary_all_pass "$p1_root/reports/p23_basin_observer_summary_v1.json" "${label}-p1"

  "$PYTHON_BIN" experiments/scripts/p23_p1b_topological_element_observer_runner.py \
    --out-root "$p1b_root" \
    --p1-root "$p1_root"
  assert_summary_all_pass "$p1b_root/reports/p23_topological_element_observer_summary_v1.json" "${label}-p1b"

  "$PYTHON_BIN" experiments/scripts/p23_p1c_topology_relation_runner.py \
    --out-root "$p1c_root" \
    --p1b-root "$p1b_root"
  assert_summary_all_pass "$p1c_root/reports/p23_topology_relation_summary_v1.json" "${label}-p1c"

  "$PYTHON_BIN" experiments/scripts/p23_p1d_taxonomy_readout_runner.py \
    --out-root "$p1d_root" \
    --p1-root "$p1_root" \
    --p1b-root "$p1b_root" \
    --p1c-root "$p1c_root"
  assert_summary_all_pass "$p1d_root/reports/p23_taxonomy_readout_summary_v1.json" "${label}-p1d"

  "$PYTHON_BIN" experiments/scripts/p23_p2_degeneracy_witness_runner.py \
    --out-root "$p2_root" \
    --p1-root "$p1_root"
  assert_summary_all_pass "$p2_root/reports/p23_degeneracy_witness_summary_v1.json" "${label}-p2"

  "$PYTHON_BIN" experiments/scripts/p23_p3_daughter_localization_comparator_runner.py \
    --out-root "$p3_root" \
    --p1-root "$p1_root" \
    --p2-root "$p2_root"
  assert_summary_all_pass "$p3_root/reports/p23_daughter_localization_summary_v1.json" "${label}-p3"

  "$PYTHON_BIN" experiments/scripts/p23_p4_persistence_remerge_runner.py \
    --out-root "$p4_root" \
    --p1-root "$p1_root" \
    --p2-root "$p2_root" \
    --p3-root "$p3_root"
  assert_summary_all_pass "$p4_root/reports/p23_persistence_remerge_summary_v1.json" "${label}-p4"

  "$PYTHON_BIN" experiments/scripts/p23_p5_integrated_level_decision_runner.py \
    --out-root "$p5_root" \
    --p1-root "$p1_root" \
    --p2-root "$p2_root" \
    --p3-root "$p3_root" \
    --p4-root "$p4_root"
  assert_summary_all_pass "$p5_root/reports/p23_level_decision_summary_v1.json" "${label}-p5"

  if [[ "$EVIDENCE_TIER" == "core" ]]; then
    recon_info "${label}: evidence-tier=core; stop after P5"
    return 0
  fi

  "$PYTHON_BIN" experiments/scripts/p23_p6_reinforcement_lens_runner.py \
    --out-root "$p6_root" \
    --p5-root "$p5_root" \
    --j7-summary-path "$p22_root/reports/p22_j7_conservation_observer_closure_summary_v1.json"
  assert_summary_all_pass "$p6_root/reports/p23_reinforcement_lens_summary_v1.json" "${label}-p6"

  if [[ "$EVIDENCE_TIER" == "closure" ]]; then
    if [[ -n "$identity_summary_path" ]]; then
      require_path "$identity_summary_path"
      "$PYTHON_BIN" experiments/scripts/p23_p7_identity_basin_sidecar_runner.py \
        --out-root "$p7_root" \
        --p1-root "$p1_root" \
        --p5-root "$p5_root" \
        --identity-summary-path "$identity_summary_path"
      assert_summary_all_pass \
        "$p7_root/reports/p23_identity_basin_sidecar_summary_v1.json" \
        "${label}-p7"

      "$PYTHON_BIN" experiments/scripts/p23_p8_data_schema_safety_closure_runner.py \
        --out-root "$p8_root" \
        --p0-root "$p0_root" \
        --p1-root "$p1_root" \
        --p2-root "$p2_root" \
        --p3-root "$p3_root" \
        --p4-root "$p4_root" \
        --p5-root "$p5_root" \
        --p6-root "$p6_root" \
        --p7-root "$p7_root"
      assert_summary_all_pass \
        "$p8_root/reports/p23_data_schema_safety_closure_summary_v1.json" \
        "${label}-p8"
    else
      recon_info "${label}: evidence-tier=closure; skip P7/P8 (no identity summary path provided)"
    fi
    return 0
  fi

  "$PYTHON_BIN" experiments/scripts/p23_p1e_v3_primitive_composition_observer_runner.py \
    --out-root "$p1e_v3_root" \
    --p0-root "$p0_root" \
    --p1-root "$p1_root" \
    --p1d-root "$p1d_root"
  assert_summary_all_pass \
    "$p1e_v3_root/reports/p23_primitive_composition_observer_v3_summary_v1.json" \
    "${label}-p1e-v3"

  "$PYTHON_BIN" experiments/scripts/p23_p1viz_b_checkpoint_panel_runner.py \
    --out-root "$p1viz_root" \
    --p0-root "$p0_root" \
    --p1-root "$p1_root" \
    --p1d-root "$p1d_root" \
    --p1ev3-root "$p1e_v3_root" \
    --row-ids "$row_ids" \
    --steps "$VIZ_STEPS"
  assert_summary_all_pass \
    "$p1viz_root/reports/p23_p1viz_b_checkpoint_panel_summary_v1.json" \
    "${label}-p1viz"

  "$PYTHON_BIN" experiments/scripts/p23_p1f_a_reinforcement_observer_runner.py \
    --out-root "$p1f_a_root" \
    --p1-root "$p1_root" \
    --p1d-root "$p1d_root" \
    --p1e-root "$p1e_v3_root"
  assert_summary_all_pass \
    "$p1f_a_root/reports/p23_p1f_reinforcement_observer_summary_v1.json" \
    "${label}-p1f-a"

  "$PYTHON_BIN" experiments/scripts/p23_p1f_b_reinforcement_regime_runner.py \
    --out-root "$p1f_b_root" \
    --p1fa-root "$p1f_a_root"
  assert_summary_all_pass \
    "$p1f_b_root/reports/p23_p1f_reinforcement_regime_summary_v1.json" \
    "${label}-p1f-b"

  if [[ -n "$identity_summary_path" ]]; then
    require_path "$identity_summary_path"
    "$PYTHON_BIN" experiments/scripts/p23_p7_identity_basin_sidecar_runner.py \
      --out-root "$p7_root" \
      --p1-root "$p1_root" \
      --p5-root "$p5_root" \
      --identity-summary-path "$identity_summary_path"
    assert_summary_all_pass \
      "$p7_root/reports/p23_identity_basin_sidecar_summary_v1.json" \
      "${label}-p7"

    "$PYTHON_BIN" experiments/scripts/p23_p8_data_schema_safety_closure_runner.py \
      --out-root "$p8_root" \
      --p0-root "$p0_root" \
      --p1-root "$p1_root" \
      --p2-root "$p2_root" \
      --p3-root "$p3_root" \
      --p4-root "$p4_root" \
      --p5-root "$p5_root" \
      --p6-root "$p6_root" \
      --p7-root "$p7_root"
    assert_summary_all_pass \
      "$p8_root/reports/p23_data_schema_safety_closure_summary_v1.json" \
      "${label}-p8"
  else
    recon_info "${label}: skip P7/P8 (no identity summary path provided)"
  fi
}

run_stage_adapt3() {
  local stage_root="$1"
  run_envelope_main \
    "$stage_root" \
    "adapt3" \
    "$ADAPT3_P22_ROOT" \
    "$ADAPT3_PLAN_TEMPLATE" \
    "$ADAPT3_ROW_PREFIX" \
    "$ADAPT3_IDENTITY_SUMMARY"
}

run_stage_adapt50() {
  local stage_root="$1"
  run_envelope_main \
    "$stage_root" \
    "adapt50" \
    "$ADAPT50_P22_ROOT" \
    "$ADAPT50_PLAN_TEMPLATE" \
    "$ADAPT50_ROW_PREFIX" \
    "$ADAPT50_IDENTITY_SUMMARY"
}

run_stage_cross() {
  local stage_root="$1"
  if [[ "$EVIDENCE_TIER" != "extended" ]]; then
    recon_info "cross: skipped for evidence-tier=${EVIDENCE_TIER}"
    return 0
  fi
  local out_cmp="${stage_root}/p1-full-checkpoint-comparison"

  local a3_root="${OUT_ROOT}/adapt3"
  local a50_root="${OUT_ROOT}/adapt50"

  require_path "$a3_root/p1-basin-observer/reports/p23_basin_observer_summary_v1.json"
  require_path "$a50_root/p1-basin-observer/reports/p23_basin_observer_summary_v1.json"

  "$PYTHON_BIN" experiments/scripts/p23_p1_full_checkpoint_comparison_runner.py \
    --out-root "$out_cmp" \
    --adapt3-p1-root "$a3_root/p1-basin-observer" \
    --adapt3-p1b-root "$a3_root/p1b-topological-element-observer" \
    --adapt3-p1c-root "$a3_root/p1c-topology-relation" \
    --adapt3-p1d-root "$a3_root/p1d-taxonomy-readout" \
    --adapt3-row-cell1 "${ADAPT3_ROW_PREFIX}_cell1_execute_r1" \
    --adapt3-row-cell4 "${ADAPT3_ROW_PREFIX}_cell4_execute_r1" \
    --adapt50-p1-root "$a50_root/p1-basin-observer" \
    --adapt50-p1b-root "$a50_root/p1b-topological-element-observer" \
    --adapt50-p1c-root "$a50_root/p1c-topology-relation" \
    --adapt50-p1d-root "$a50_root/p1d-taxonomy-readout" \
    --adapt50-row-cell1 "${ADAPT50_ROW_PREFIX}_cell1_execute_r1" \
    --adapt50-row-cell4 "${ADAPT50_ROW_PREFIX}_cell4_execute_r1"
  assert_summary_nonempty_rows \
    "$out_cmp/reports/p23_p1_full_checkpoint_comparison_summary_v1.json" \
    "cross-p1-full-checkpoint-comparison"
}

if stage_enabled "adapt3" || stage_enabled "cross"; then
  if ! stage_enabled "p22-sources"; then
    require_path "$ADAPT3_P22_ROOT"
  fi
fi
if stage_enabled "adapt50" || stage_enabled "cross"; then
  if ! stage_enabled "p22-sources"; then
    require_path "$ADAPT50_P22_ROOT"
  fi
fi

run_stage_bundle "p22-sources" "$P22_SOURCE_ROOT" run_stage_p22_sources
run_stage_bundle "prelock" "${OUT_ROOT}/prelock" run_stage_prelock
run_stage_bundle "adapt3" "${OUT_ROOT}/adapt3" run_stage_adapt3
run_stage_bundle "adapt50" "${OUT_ROOT}/adapt50" run_stage_adapt50
run_stage_bundle "cross" "${OUT_ROOT}/cross" run_stage_cross

recon_write_summary "$STATE_FILE" "$SUMMARY_FILE"
recon_info "reconstruction flow complete"
recon_info "state: $STATE_FILE"
recon_info "summary: $SUMMARY_FILE"
