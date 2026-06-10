#!/usr/bin/env bash

set -euo pipefail

recon_now_utc() {
  date -u +"%Y-%m-%dT%H:%M:%SZ"
}

recon_die() {
  echo "[reconstruction][error] $*" >&2
  exit 1
}

recon_info() {
  echo "[reconstruction] $*"
}

recon_repo_root() {
  local script_dir
  script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  cd "${script_dir}/../.." && pwd
}

recon_assert_immutable_root() {
  local path="$1"
  if [[ -e "$path" ]]; then
    recon_die "immutable-root violation: path already exists: $path"
  fi
}

recon_resolve_python_bin() {
  local repo_root="$1"
  local requested="$2"
  if [[ -n "$requested" ]]; then
    echo "$requested"
    return
  fi
  echo "${repo_root}/venv/bin/python"
}

recon_log_event() {
  local state_file="$1"
  local stage="$2"
  local status="$3"
  local root="$4"
  local note="$5"
  mkdir -p "$(dirname "$state_file")"
  python3 - "$state_file" "$stage" "$status" "$root" "$note" <<'PY'
import json
import sys
from datetime import datetime, timezone

state_file, stage, status, root, note = sys.argv[1:]
row = {
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "stage": stage,
    "status": status,
    "root": root,
    "note": note,
}
with open(state_file, "a", encoding="utf-8") as f:
    f.write(json.dumps(row, sort_keys=True) + "\n")
PY
}

recon_stage_completed() {
  local state_file="$1"
  local stage="$2"
  if [[ ! -f "$state_file" ]]; then
    return 1
  fi
  python3 - "$state_file" "$stage" <<'PY'
import json
import sys

state_file, stage = sys.argv[1:]
completed = False
with open(state_file, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("stage") == stage and row.get("status") == "completed":
            completed = True
if completed:
    raise SystemExit(0)
raise SystemExit(1)
PY
}

recon_write_summary() {
  local state_file="$1"
  local summary_path="$2"
  python3 - "$state_file" "$summary_path" <<'PY'
import json
import sys
from collections import OrderedDict

state_file, summary_path = sys.argv[1:]
rows = []
try:
    with open(state_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
except FileNotFoundError:
    rows = []

latest_by_stage = OrderedDict()
for row in rows:
    stage = str(row.get("stage") or "")
    if not stage:
        continue
    latest_by_stage[stage] = row

payload = {
    "schema_id": "reconstruction_state_summary_v1",
    "event_count": len(rows),
    "stage_count": len(latest_by_stage),
    "stages": list(latest_by_stage.values()),
}
with open(summary_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
PY
}
