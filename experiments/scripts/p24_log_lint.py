#!/usr/bin/env python3
"""Lint P24 experimentation log sessions for required sections and traceability."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LOG = "experiments/papers/24D-CoherenceLoops-ExperimentationLog.md"
DEFAULT_CONTRACT = "experiments/policies/p24/p24_log_reconstruction_contract_v1.json"
DEFAULT_OUT = "outputs/p24/S028-p24-log-lint-2026-03-31-r1/reports/p24_log_lint_report_v1.json"


SESSION_HEADER_RE = re.compile(r"^## Session S(\d+)\b.*$")
REASON_CODE_RE = re.compile(r"\b[A-Z][A-Z0-9]+(?:_[A-Z0-9]+)+\b")

SECTION_PATTERNS = {
    "goal": re.compile(r"^### Goal\s*$", re.M),
    "changed_files": re.compile(r"^### Changed Files\s*$", re.M),
    "exact_commands": re.compile(r"^### Exact Commands\s*$", re.M),
    "key_outcomes": re.compile(r"^### Key Outcomes\s*$", re.M),
    "failed_attempts_or_reversals": re.compile(r"^### Failed Attempt / Reversal \(Mandatory Trace\)\s*$", re.M),
    "persistent_artifact_paths": re.compile(r"^### Persistent Artifact Evidence Paths\s*$", re.M),
}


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


def _split_sessions(md: str) -> list[tuple[int, str]]:
    lines = md.splitlines()
    starts: list[tuple[int, int]] = []
    for i, line in enumerate(lines):
        m = SESSION_HEADER_RE.match(line.strip())
        if m:
            starts.append((int(m.group(1)), i))
    sessions: list[tuple[int, str]] = []
    for idx, (sid, start_line) in enumerate(starts):
        end_line = starts[idx + 1][1] if idx + 1 < len(starts) else len(lines)
        block = "\n".join(lines[start_line:end_line]).strip() + "\n"
        sessions.append((sid, block))
    return sessions


def _extract_artifact_paths(session_block: str) -> list[str]:
    paths: list[str] = []
    in_paths = False
    for raw in session_block.splitlines():
        line = raw.strip()
        if line.startswith("### Persistent Artifact Evidence Paths"):
            in_paths = True
            continue
        if in_paths and line.startswith("### "):
            break
        if in_paths and line.startswith("- `") and line.endswith("`"):
            paths.append(line[3:-1])
    return paths


def run(
    *,
    log_path: Path,
    contract_path: Path,
    out_report_path: Path,
    min_session_id_for_reason_excerpt: int,
) -> Path:
    md = log_path.read_text(encoding="utf-8")
    contract = read_json(contract_path)
    required_sections = [str(v) for v in (contract.get("contract", {}).get("required_log_sections") or [])]
    sessions = _split_sessions(md)

    rows: list[dict[str, Any]] = []
    all_ok = True
    for sid, block in sessions:
        checks: dict[str, bool] = {}
        for key in required_sections:
            pattern = SECTION_PATTERNS.get(key)
            checks[f"section:{key}"] = bool(pattern.search(block)) if pattern else False

        artifact_paths = _extract_artifact_paths(block)
        missing_paths = []
        for rel_path in artifact_paths:
            p = resolve(rel_path)
            if not p.exists():
                missing_paths.append(rel_path)
        checks["artifact_paths_exist"] = len(missing_paths) == 0
        checks["artifact_paths_non_empty"] = len(artifact_paths) > 0

        if sid >= min_session_id_for_reason_excerpt:
            checks["reason_code_excerpt_present"] = bool(REASON_CODE_RE.search(block))
        else:
            checks["reason_code_excerpt_present"] = True

        row_ok = all(bool(v) for v in checks.values())
        all_ok = all_ok and row_ok
        rows.append(
            {
                "session_id": sid,
                "checks": checks,
                "artifact_path_count": len(artifact_paths),
                "missing_artifact_paths": missing_paths,
                "pass": row_ok,
            }
        )

    report = {
        "schema_id": "p24_log_lint_report_v1",
        "policy_id": "p24_log_reconstruction_contract_v1",
        "generated_at_utc": now_utc_iso(),
        "log_path": str(log_path.relative_to(ROOT)),
        "min_session_id_for_reason_excerpt": min_session_id_for_reason_excerpt,
        "session_count": len(rows),
        "all_pass": all_ok,
        "rows": rows,
    }
    write_json(out_report_path, report)
    return out_report_path


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--log-path", default=DEFAULT_LOG)
    ap.add_argument("--contract-path", default=DEFAULT_CONTRACT)
    ap.add_argument("--out-report-path", default=DEFAULT_OUT)
    ap.add_argument("--min-session-id-for-reason-excerpt", type=int, default=39)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out = run(
        log_path=resolve(args.log_path),
        contract_path=resolve(args.contract_path),
        out_report_path=resolve(args.out_report_path),
        min_session_id_for_reason_excerpt=int(args.min_session_id_for_reason_excerpt),
    )
    payload = read_json(out)
    print(str(out))
    print(f"all_pass={payload.get('all_pass')}")
    raise SystemExit(0 if payload.get("all_pass") else 2)


if __name__ == "__main__":
    main()
