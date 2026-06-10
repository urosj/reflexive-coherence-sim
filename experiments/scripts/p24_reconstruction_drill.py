#!/usr/bin/env python3
"""Replay one logged command and compare deterministic row digests."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = "outputs/p24/S029-p24-reconstruction-drill-2026-03-31-r1/reports/p24_reconstruction_drill_report_v1.json"


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return (ROOT / p).resolve()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _digests(root: Path, case_rel: str) -> dict[str, str]:
    case_root = root / case_rel
    stage = read_jsonl(case_root / "p24_stage_rows_v1.jsonl")[0]
    verdict = read_jsonl(case_root / "p24_verdict_rows_v1.jsonl")[0]
    return {
        "stage_row_digest": str(stage.get("stage_row_digest") or ""),
        "verdict_row_digest": str(verdict.get("verdict_row_digest") or ""),
        "stage_status": str(stage.get("stage_status") or ""),
        "ladder_class": str(verdict.get("ladder_class") or ""),
    }


def run(
    *,
    baseline_root: Path,
    replay_command: str,
    replay_root: Path,
    case_rel: str,
    out_report_path: Path,
) -> Path:
    proc = subprocess.run(
        replay_command,
        shell=True,
        cwd=str(ROOT),
        text=True,
        capture_output=True,
    )

    baseline = _digests(baseline_root, case_rel)
    replay = _digests(replay_root, case_rel)
    checks = {
        "replay_command_exit_zero": proc.returncode == 0,
        "stage_row_digest_match": baseline["stage_row_digest"] == replay["stage_row_digest"],
        "verdict_row_digest_match": baseline["verdict_row_digest"] == replay["verdict_row_digest"],
        "stage_status_match": baseline["stage_status"] == replay["stage_status"],
        "ladder_class_match": baseline["ladder_class"] == replay["ladder_class"],
    }

    report = {
        "schema_id": "p24_reconstruction_drill_report_v1",
        "generated_at_utc": now_utc_iso(),
        "baseline_root": str(baseline_root.relative_to(ROOT)),
        "replay_root": str(replay_root.relative_to(ROOT)),
        "case_rel": case_rel,
        "replay_command": replay_command,
        "replay_stdout_tail": proc.stdout[-2000:],
        "replay_stderr_tail": proc.stderr[-2000:],
        "baseline": baseline,
        "replay": replay,
        "checks": checks,
        "all_pass": all(bool(v) for v in checks.values()),
    }
    write_json(out_report_path, report)
    return out_report_path


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--baseline-root", required=True)
    ap.add_argument("--replay-command", required=True)
    ap.add_argument("--replay-root", required=True)
    ap.add_argument("--case-rel", required=True, help="Case path relative to root (e.g. case3_e_pass_f_downgrade)")
    ap.add_argument("--out-report-path", default=DEFAULT_OUT)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out = run(
        baseline_root=resolve(args.baseline_root),
        replay_command=str(args.replay_command),
        replay_root=resolve(args.replay_root),
        case_rel=str(args.case_rel),
        out_report_path=resolve(args.out_report_path),
    )
    payload = read_json(out)
    print(str(out))
    print(f"all_pass={payload.get('all_pass')}")
    raise SystemExit(0 if payload.get("all_pass") else 2)


if __name__ == "__main__":
    main()
