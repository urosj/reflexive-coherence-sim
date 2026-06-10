#!/usr/bin/env python3
"""Paper-21 S39 Section-9 follow-on precondition gate."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section9_followon_precondition_v1"
POLICY_ID = "v21_section9_followon_precondition_gate_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _json_all_pass(payload: Mapping[str, Any]) -> bool:
    return bool((payload.get("hard_checks") or {}).get("all_pass"))


def build_report(
    *,
    section8_seal_payload: Mapping[str, Any],
    section8_followon_payload: Mapping[str, Any],
    section9_seal_payload: Mapping[str, Any],
) -> dict[str, Any]:
    section8_open_count = int(((section8_seal_payload.get("checklist") or {}).get("section8_open_item_count") or 0))
    section9_open_count = int(((section9_seal_payload.get("checklist") or {}).get("section9_open_row_count") or 0))

    section8_scope = section8_followon_payload.get("scope") or {}
    section9_scope = section9_seal_payload.get("scope") or {}
    section9_interp = section9_seal_payload.get("interpretation_scope") or {}
    section9_summary = section9_seal_payload.get("summary") or {}

    hard_checks = {
        "section8_seal_schema_hard_check_pass": str(section8_seal_payload.get("schema_id") or "") == "v21_section8_seal_v1",
        "section8_seal_all_pass_hard_check_pass": _json_all_pass(section8_seal_payload),
        "section8_seal_open_item_zero_hard_check_pass": section8_open_count == 0,
        "section8_followon_schema_hard_check_pass": (
            str(section8_followon_payload.get("schema_id") or "") == "v21_section8_claim_lane_boundary_v1"
        ),
        "section8_followon_all_pass_hard_check_pass": _json_all_pass(section8_followon_payload),
        "section8_followon_explore_scope_hard_check_pass": (
            isinstance(section8_scope, Mapping)
            and str(section8_scope.get("lane") or "") == "explore_only"
            and bool(section8_scope.get("claim_surface_change_allowed") is False)
        ),
        "section9_seal_schema_hard_check_pass": str(section9_seal_payload.get("schema_id") or "") == "v21_section9_seal_v1",
        "section9_seal_all_pass_hard_check_pass": _json_all_pass(section9_seal_payload),
        "section9_seal_open_row_zero_hard_check_pass": section9_open_count == 0,
        "section9_bridge_scoping_only_hard_check_pass": bool(section9_summary.get("bridge_scoping_only_not_claiming")),
        "section9_non_promotion_scope_hard_check_pass": (
            isinstance(section9_scope, Mapping)
            and isinstance(section9_interp, Mapping)
            and str(section9_scope.get("lane") or "") == "explore_only"
            and bool(section9_interp.get("non_promotion"))
            and str(section9_interp.get("scope") or "") == "bridge_scoping_only"
        ),
    }
    hard_checks["active_preconditions_hard_check_pass"] = all(bool(v) for v in hard_checks.values())
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "section9_followon_precondition_gate",
        },
        "summary": {
            "section8_open_item_count": section8_open_count,
            "section9_open_row_count": section9_open_count,
            "section9_bridge_scoping_only_not_claiming": bool(section9_summary.get("bridge_scoping_only_not_claiming")),
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 S39 Section-9 Follow-On Preconditions",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- section8_open_item_count: `{summary.get('section8_open_item_count')}`",
        f"- section9_open_row_count: `{summary.get('section9_open_row_count')}`",
        (
            "- section9_bridge_scoping_only_not_claiming: "
            f"`{summary.get('section9_bridge_scoping_only_not_claiming')}`"
        ),
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Section-9 follow-on preconditions only; no claim-lane activation.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--section8-seal-report", type=Path, required=True)
    parser.add_argument("--section8-followon-boundary-report", type=Path, required=True)
    parser.add_argument("--section9-seal-report", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        section8_seal_payload=_load_json(_resolve(args.section8_seal_report, repo_root=repo_root)),
        section8_followon_payload=_load_json(_resolve(args.section8_followon_boundary_report, repo_root=repo_root)),
        section9_seal_payload=_load_json(_resolve(args.section9_seal_report, repo_root=repo_root)),
    )
    out_json = out_dir / "reports" / f"{SCHEMA_ID}.json"
    out_md = out_dir / "reports" / f"{SCHEMA_ID}.md"
    _write_json(out_json, payload)
    _write_text(out_md, _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
