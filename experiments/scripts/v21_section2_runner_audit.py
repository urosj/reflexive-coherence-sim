#!/usr/bin/env python3
"""Paper-21 Section-2 runner/entrypoint audit for v21 migration compatibility."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section2_runner_audit_v1"
POLICY_ID = "v21_runner_entrypoint_parametric_audit_v1"
REQUIRED_ENTRYPOINTS: tuple[str, ...] = (
    "experiments/scripts/run_v19_readback_persistence_controls.py",
    "experiments/scripts/run_v21_readback_persistence_controls.py",
    "experiments/scripts/v20_section6c_perturb_tranche.py",
)
BLOCKING_V19_ASSIGNMENT_TOKEN = 'sim_script = ROOT / "simulations" / "active" / "simulation-v19-cuda.py"'


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def analyze_entrypoint(path: Path, *, repo_root: Path) -> dict[str, Any]:
    rel = path.resolve().relative_to(repo_root.resolve()).as_posix()
    exists = path.exists()
    row: dict[str, Any] = {
        "entrypoint": rel,
        "exists": bool(exists),
        "has_sim_script_flag": False,
        "contains_v19_script_literal": False,
        "contains_blocking_v19_assignment": False,
        "is_blocking_for_v21": True,
        "status": "fail",
        "status_reason": "missing entrypoint",
    }
    if not exists:
        return row

    text = path.read_text(encoding="utf-8")
    has_sim_script_flag = "--sim-script" in text
    contains_v19_literal = "simulation-v19-cuda.py" in text
    contains_blocking_assignment = BLOCKING_V19_ASSIGNMENT_TOKEN in text

    blocking = contains_blocking_assignment or (contains_v19_literal and not has_sim_script_flag)
    if blocking:
        status = "fail"
        reason = "hardcoded v19 simulator path without parameterized override"
    elif contains_v19_literal and has_sim_script_flag:
        status = "warn"
        reason = "legacy v19 default retained but parametric via --sim-script"
    else:
        status = "pass"
        reason = "no blocking simulator-path assumption detected"

    row.update(
        {
            "has_sim_script_flag": bool(has_sim_script_flag),
            "contains_v19_script_literal": bool(contains_v19_literal),
            "contains_blocking_v19_assignment": bool(contains_blocking_assignment),
            "is_blocking_for_v21": bool(blocking),
            "status": status,
            "status_reason": reason,
        }
    )
    return row


def build_runner_audit(*, repo_root: Path) -> dict[str, Any]:
    required_rows = [
        analyze_entrypoint(_resolve(Path(rel), repo_root=repo_root), repo_root=repo_root)
        for rel in REQUIRED_ENTRYPOINTS
    ]

    v20_rows: list[dict[str, Any]] = []
    for path in sorted((repo_root / "experiments" / "scripts").glob("v20_*.py")):
        row = analyze_entrypoint(path, repo_root=repo_root)
        if row["contains_v19_script_literal"] or row["contains_blocking_v19_assignment"]:
            v20_rows.append(row)

    required_missing = [row["entrypoint"] for row in required_rows if not bool(row["exists"])]
    required_blocking = [row["entrypoint"] for row in required_rows if bool(row["is_blocking_for_v21"])]
    v20_blocking = [row["entrypoint"] for row in v20_rows if bool(row["is_blocking_for_v21"])]

    hard_checks = {
        "required_entrypoints_exist_hard_check_pass": len(required_missing) == 0,
        "required_entrypoints_parametric_hard_check_pass": len(required_blocking) == 0,
        "v20_entrypoints_blocking_count_zero_hard_check_pass": len(v20_blocking) == 0,
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    payload: dict[str, Any] = {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "scope_contract": "v19_sealed_no_claim_surface_mutation",
        },
        "required_entrypoints": list(REQUIRED_ENTRYPOINTS),
        "required_entrypoint_rows": required_rows,
        "v20_entrypoints_with_v19_literals": v20_rows,
        "naming_resolution": {
            "legacy_entrypoint_retained": "experiments/scripts/run_v19_readback_persistence_controls.py",
            "neutral_alias_entrypoint": "experiments/scripts/run_v21_readback_persistence_controls.py",
            "default_for_new_v21_runs": "run_v21_readback_persistence_controls.py",
            "legacy_entrypoint_usage_rule": "Allowed only when --sim-script is explicit for v21 runs.",
        },
        "hard_checks": hard_checks,
    }
    return payload


def _build_markdown(payload: dict[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    lines = [
        "# Paper-21 Section-2 Runner Audit",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(["", "## Required Entrypoints"])
    for row in payload.get("required_entrypoint_rows") or []:
        lines.append(
            f"- `{row.get('entrypoint')}` -> status=`{row.get('status')}`"
            f", has_sim_script_flag=`{row.get('has_sim_script_flag')}`"
            f", blocking=`{row.get('is_blocking_for_v21')}`"
        )
    lines.extend(
        [
            "",
            "## Naming Resolution",
            "- Use `run_v21_readback_persistence_controls.py` for new v21 runs.",
            "- Keep `run_v19_readback_persistence_controls.py` as compatibility entrypoint with explicit `--sim-script`.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run-audit", help="Run Section-2 runner migration audit.")
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "run-audit":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_runner_audit(repo_root=repo_root)
    _write_json(out_dir / "reports" / "v21_section2_runner_audit_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section2_runner_audit_v1.md", _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "out_dir": str(out_dir),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
