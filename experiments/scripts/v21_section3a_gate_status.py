#!/usr/bin/env python3
"""Paper-21 Section-3A canonical runtime-effect gate status seal."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section3a_gate_status_v1"
POLICY_ID = "v21_section3a_gate_status_policy_v1"
CANONICAL_SCHEMA_ID = "v21_section3a_parameter_effect_witness_dt_v1"
CANONICAL_POLICY_ID = "v21_section3a_parameter_effect_witness_dt_gate_v1"
LEGACY_SCHEMA_ID = "v21_section3a_parameter_effect_witness_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def build_report(
    *,
    canonical_report_path: Path,
    canonical_report: dict[str, Any],
    legacy_report_path: Path,
    legacy_report: dict[str, Any],
) -> dict[str, Any]:
    canonical_hard = canonical_report.get("hard_checks") or {}
    legacy_dep = legacy_report.get("deprecation") or {}

    checks = {
        "canonical_schema_id_match_hard_check_pass": canonical_report.get("schema_id") == CANONICAL_SCHEMA_ID,
        "canonical_policy_id_match_hard_check_pass": canonical_report.get("policy_id") == CANONICAL_POLICY_ID,
        "canonical_all_pass_hard_check_pass": bool(canonical_hard.get("all_pass")) is True,
        "legacy_schema_id_match_hard_check_pass": legacy_report.get("schema_id") == LEGACY_SCHEMA_ID,
        "legacy_deprecation_present_hard_check_pass": isinstance(legacy_dep, dict) and bool(legacy_dep),
        "legacy_marks_noncanonical_hard_check_pass": legacy_dep.get("status") == "deprecated_noncanonical",
        "legacy_superseded_by_canonical_hard_check_pass": legacy_dep.get("superseded_by_schema_id")
        == CANONICAL_SCHEMA_ID,
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "section3a_gate_status",
        },
        "interpretation_scope": {
            "level": "A",
            "target": 1,
            "scope": "runtime_effect_gate_status",
            "non_promotion": True,
        },
        "gate_status": {
            "canonical_runtime_effect_gate_schema_id": CANONICAL_SCHEMA_ID,
            "canonical_runtime_effect_gate_policy_id": CANONICAL_POLICY_ID,
            "legacy_runtime_effect_surface_schema_id": LEGACY_SCHEMA_ID,
            "legacy_runtime_effect_surface_status": "deprecated_noncanonical",
        },
        "inputs": {
            "canonical_report_path": str(canonical_report_path),
            "legacy_report_path": str(legacy_report_path),
        },
        "summary": {
            "status": "canonicalized",
            "statement": (
                "Section-3A canonical runtime-effect gate is the dt-envelope witness surface; "
                "legacy generic witness remains compatibility-only and noncanonical."
            ),
        },
        "hard_checks": checks,
    }


def _build_markdown(payload: dict[str, Any]) -> str:
    summary = payload.get("summary") or {}
    hard = payload.get("hard_checks") or {}
    gate = payload.get("gate_status") or {}
    lines = [
        "# Paper-21 Section-3A Gate Status",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- status: `{summary.get('status')}`",
        f"- statement: {summary.get('statement')}",
        "",
        "## Gate Status",
        f"- canonical_runtime_effect_gate_schema_id: `{gate.get('canonical_runtime_effect_gate_schema_id')}`",
        f"- canonical_runtime_effect_gate_policy_id: `{gate.get('canonical_runtime_effect_gate_policy_id')}`",
        f"- legacy_runtime_effect_surface_schema_id: `{gate.get('legacy_runtime_effect_surface_schema_id')}`",
        f"- legacy_runtime_effect_surface_status: `{gate.get('legacy_runtime_effect_surface_status')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Gate-status seal only; no Level-B/Level-C promotion is performed.",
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
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--canonical-report", type=Path, required=True)
    parser.add_argument("--legacy-report", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    canonical_report_path = _resolve(args.canonical_report, repo_root=repo_root)
    legacy_report_path = _resolve(args.legacy_report, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        canonical_report_path=canonical_report_path,
        canonical_report=_load_json(canonical_report_path),
        legacy_report_path=legacy_report_path,
        legacy_report=_load_json(legacy_report_path),
    )
    _write_json(out_dir / "reports" / "v21_section3a_gate_status_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section3a_gate_status_v1.md", _build_markdown(payload))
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
