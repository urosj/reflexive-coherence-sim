#!/usr/bin/env python3
"""Replay startup helper and compare deterministic startup parity surfaces."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return (ROOT / p).resolve()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _project(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "selected_tier": payload.get("selected_tier"),
        "startup_packet_hash": payload.get("startup_packet_hash"),
        "startup_parity_rows": payload.get("startup_parity_rows"),
        "tier_requirement_checks": payload.get("tier_requirement_checks"),
        "preflight_errors": payload.get("preflight_errors"),
        "all_pass": payload.get("all_pass"),
    }


def run(
    *,
    baseline_report_path: Path,
    replay_command: str,
    replay_report_path: Path,
    out_report_path: Path,
) -> Path:
    proc = subprocess.run(
        replay_command,
        shell=True,
        cwd=str(ROOT),
        text=True,
        capture_output=True,
    )
    baseline = read_json(baseline_report_path)
    replay = read_json(replay_report_path)
    b = _project(baseline)
    r = _project(replay)

    checks = {
        "replay_command_exit_zero": proc.returncode == 0,
        "selected_tier_match": b["selected_tier"] == r["selected_tier"],
        "startup_packet_hash_match": b["startup_packet_hash"] == r["startup_packet_hash"],
        "startup_parity_rows_match": b["startup_parity_rows"] == r["startup_parity_rows"],
        "tier_requirement_checks_match": b["tier_requirement_checks"] == r["tier_requirement_checks"],
        "preflight_errors_match": b["preflight_errors"] == r["preflight_errors"],
        "all_pass_match": b["all_pass"] == r["all_pass"] == True,
    }
    report = {
        "schema_id": "p24_reconstruction_drill_startup_report_v1",
        "generated_at_utc": now_utc_iso(),
        "baseline_report_path": str(baseline_report_path.relative_to(ROOT)),
        "replay_report_path": str(replay_report_path.relative_to(ROOT)),
        "replay_command": replay_command,
        "replay_stdout_tail": proc.stdout[-2000:],
        "replay_stderr_tail": proc.stderr[-2000:],
        "checks": checks,
        "all_pass": all(bool(v) for v in checks.values()),
    }
    write_json(out_report_path, report)
    return out_report_path


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--baseline-report-path", required=True)
    ap.add_argument("--replay-command", required=True)
    ap.add_argument("--replay-report-path", required=True)
    ap.add_argument("--out-report-path", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out = run(
        baseline_report_path=resolve(args.baseline_report_path),
        replay_command=str(args.replay_command),
        replay_report_path=resolve(args.replay_report_path),
        out_report_path=resolve(args.out_report_path),
    )
    payload = read_json(out)
    print(str(out))
    print(f"all_pass={payload.get('all_pass')}")
    raise SystemExit(0 if payload.get("all_pass") else 2)


if __name__ == "__main__":
    main()
