#!/usr/bin/env python3
"""Paper-21 S40 cross-section seal gate."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_cross_section_seal_gate_v1"
POLICY_ID = "v21_cross_section_seal_gate_policy_v1"
CHECKBOX_RE = re.compile(r"^\s*-\s+\[(?P<mark>[ xX])\]\s+(?P<label>.+?)\s*$")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _json_all_pass(payload: Mapping[str, Any]) -> bool:
    return bool((payload.get("hard_checks") or {}).get("all_pass"))


def _parse_checkboxes(markdown_path: Path) -> tuple[int, int]:
    checked = 0
    unchecked = 0
    for line in markdown_path.read_text(encoding="utf-8").splitlines():
        m = CHECKBOX_RE.match(line)
        if not m:
            continue
        if str(m.group("mark") or " ").lower() == "x":
            checked += 1
        else:
            unchecked += 1
    return checked, unchecked


def build_report(
    *,
    checklist_path: Path,
    section8_seal_payload: Mapping[str, Any],
    section9_followon_payload: Mapping[str, Any],
    section11_closeout_payload: Mapping[str, Any],
    section8_followon_payload: Mapping[str, Any],
) -> dict[str, Any]:
    checked_count, unchecked_count = _parse_checkboxes(checklist_path)

    s8_scope = section8_seal_payload.get("scope") or {}
    s9_scope = section9_followon_payload.get("scope") or {}
    s11_scope = section11_closeout_payload.get("scope") or {}
    s8f_scope = section8_followon_payload.get("scope") or {}

    s11_summary = section11_closeout_payload.get("summary") or {}
    s8_section = str(s8_scope.get("section") or "")
    s9_section = str(s9_scope.get("section") or "")
    s11_section = str(s11_scope.get("section") or "")
    s8f_section = str(s8f_scope.get("section") or "")
    s11_closeout_surface = str(s11_scope.get("closeout_surface") or "")

    hard_checks = {
        "section8_seal_schema_hard_check_pass": str(section8_seal_payload.get("schema_id") or "") == "v21_section8_seal_v1",
        "section8_seal_all_pass_hard_check_pass": _json_all_pass(section8_seal_payload),
        "section9_followon_schema_hard_check_pass": (
            str(section9_followon_payload.get("schema_id") or "") == "v21_section9_followon_precondition_v1"
        ),
        "section9_followon_all_pass_hard_check_pass": _json_all_pass(section9_followon_payload),
        "section11_closeout_schema_hard_check_pass": (
            str(section11_closeout_payload.get("schema_id") or "") == "v21_section11_closeout_snapshot_v1"
        ),
        "section11_closeout_all_pass_hard_check_pass": _json_all_pass(section11_closeout_payload),
        "section8_followon_schema_hard_check_pass": (
            str(section8_followon_payload.get("schema_id") or "") == "v21_section8_claim_lane_boundary_v1"
        ),
        "section8_followon_all_pass_hard_check_pass": _json_all_pass(section8_followon_payload),
        "checklist_no_unchecked_rows_hard_check_pass": unchecked_count == 0,
        "section11_summary_no_unchecked_rows_hard_check_pass": (
            int(s11_summary.get("global_unchecked_count") or 0) == 0
            and int(s11_summary.get("section11_unchecked_count") or 0) == 0
        ),
        "non_promotion_scope_lock_hard_check_pass": (
            isinstance(s8_scope, Mapping)
            and isinstance(s9_scope, Mapping)
            and isinstance(s11_scope, Mapping)
            and isinstance(s8f_scope, Mapping)
            and str(s8_scope.get("lane") or "") == "explore_only"
            and str(s9_scope.get("lane") or "") == "explore_only"
            and str(s11_scope.get("lane") or "") == "explore_only"
            and str(s8f_scope.get("lane") or "") == "explore_only"
            and bool(s8_scope.get("claim_surface_change_allowed") is False)
            and bool(s9_scope.get("claim_surface_change_allowed") is False)
            and bool(s11_scope.get("claim_surface_change_allowed") is False)
            and bool(s8f_scope.get("claim_surface_change_allowed") is False)
        ),
        "prerequisite_scope_schema_contract_hard_check_pass": (
            str(s8_scope.get("paper") or "") == "paper21"
            and str(s9_scope.get("paper") or "") == "paper21"
            and str(s11_scope.get("paper") or "") == "paper21"
            and str(s8f_scope.get("paper") or "") == "paper21"
            and s8_section in {"section8_claim_lane_boundary_seal"}
            and s9_section in {"section9_followon_precondition_gate"}
            and (
                s11_section in {"section11_closeout_snapshot"}
                or s11_closeout_surface in {"section11_priority_order_snapshot"}
            )
            and s8f_section in {"section8_claim_lane_boundary_deferred"}
        ),
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "cross_section_seal_gate",
        },
        "summary": {
            "checklist_checked_count": checked_count,
            "checklist_unchecked_count": unchecked_count,
            "section11_global_unchecked_count": int(s11_summary.get("global_unchecked_count") or 0),
            "section11_section_unchecked_count": int(s11_summary.get("section11_unchecked_count") or 0),
            "prerequisite_scope_sections": {
                "section8_seal": s8_section or None,
                "section9_followon": s9_section or None,
                "section11_closeout": s11_section or None,
                "section11_closeout_surface": s11_closeout_surface or None,
                "section8_followon": s8f_section or None,
            },
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 S40 Cross-Section Seal Gate",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- checklist_checked_count: `{summary.get('checklist_checked_count')}`",
        f"- checklist_unchecked_count: `{summary.get('checklist_unchecked_count')}`",
        f"- section11_global_unchecked_count: `{summary.get('section11_global_unchecked_count')}`",
        f"- section11_section_unchecked_count: `{summary.get('section11_section_unchecked_count')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Cross-section closure bookkeeping only; not claim-lane activation.",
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
    parser.add_argument("--checklist", type=Path, default=Path("experiments/papers/21A-Sparks-ImplementationChecklist.md"))
    parser.add_argument("--section8-seal-report", type=Path, required=True)
    parser.add_argument("--section9-followon-report", type=Path, required=True)
    parser.add_argument("--section11-closeout-report", type=Path, required=True)
    parser.add_argument("--section8-followon-boundary-report", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        checklist_path=_resolve(args.checklist, repo_root=repo_root),
        section8_seal_payload=_load_json(_resolve(args.section8_seal_report, repo_root=repo_root)),
        section9_followon_payload=_load_json(_resolve(args.section9_followon_report, repo_root=repo_root)),
        section11_closeout_payload=_load_json(_resolve(args.section11_closeout_report, repo_root=repo_root)),
        section8_followon_payload=_load_json(_resolve(args.section8_followon_boundary_report, repo_root=repo_root)),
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
