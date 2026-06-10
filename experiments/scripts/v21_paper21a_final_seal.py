#!/usr/bin/env python3
"""Paper-21 S44 final seal report."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_paper21a_final_seal_v1"
POLICY_ID = "v21_paper21a_final_seal_policy_v1"
CHECKBOX_RE = re.compile(r"^\s*-\s+\[(?P<mark>[ xX])\]\s+(?P<label>.+?)\s*$")
EXIT_GUARD_SECTION_PREFIXES: tuple[str, ...] = (
    "## **Exit Guard",
    "## **Initial Exit Criteria",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _json_all_pass(payload: Mapping[str, Any]) -> bool:
    return bool((payload.get("hard_checks") or {}).get("all_pass"))


def _parse_exit_guard(checklist_path: Path) -> tuple[int, int]:
    lines = checklist_path.read_text(encoding="utf-8").splitlines()
    in_section = False
    checked = 0
    unchecked = 0
    for line in lines:
        stripped = line.strip()
        if any(stripped.startswith(prefix) for prefix in EXIT_GUARD_SECTION_PREFIXES):
            in_section = True
            continue
        if in_section and stripped.startswith("## **"):
            break
        if not in_section:
            continue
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
    s40_payload: Mapping[str, Any],
    s41_payload: Mapping[str, Any],
    s42_payload: Mapping[str, Any],
    s43_payload: Mapping[str, Any],
    s8_payload: Mapping[str, Any],
    s9_payload: Mapping[str, Any],
    evidence_paths: Mapping[str, str],
) -> dict[str, Any]:
    exit_checked, exit_unchecked = _parse_exit_guard(checklist_path)
    seal_mode = "acceptance_mapping_only"

    hard_checks = {
        "s40_cross_section_seal_hard_check_pass": (
            str(s40_payload.get("schema_id") or "") == "v21_cross_section_seal_gate_v1" and _json_all_pass(s40_payload)
        ),
        "s41_paper20_integrity_hard_check_pass": (
            str(s41_payload.get("schema_id") or "") == "v21_paper20_integrity_freeze_check_v1"
            and _json_all_pass(s41_payload)
        ),
        "s42_e2e_consumer_replay_hard_check_pass": (
            str(s42_payload.get("schema_id") or "") == "v21_section42_e2e_consumer_replay_v1"
            and _json_all_pass(s42_payload)
        ),
        "s43_final_determinism_hard_check_pass": (
            str(s43_payload.get("schema_id") or "") == "v21_final_determinism_audit_v1" and _json_all_pass(s43_payload)
        ),
        "s8_seal_active_hard_check_pass": str(s8_payload.get("schema_id") or "") == "v21_section8_seal_v1" and _json_all_pass(s8_payload),
        "s9_seal_active_hard_check_pass": str(s9_payload.get("schema_id") or "") == "v21_section9_seal_v1" and _json_all_pass(s9_payload),
        "exit_guard_rows_present_hard_check_pass": exit_checked + exit_unchecked > 0,
        "exit_guard_rows_all_checked_hard_check_pass": exit_unchecked == 0,
        "non_promotion_scope_lock_hard_check_pass": (
            str((s40_payload.get("scope") or {}).get("lane") or "") == "explore_only"
            and str((s41_payload.get("scope") or {}).get("lane") or "") == "explore_only"
            and str((s42_payload.get("scope") or {}).get("lane") or "") == "explore_only"
            and str((s43_payload.get("scope") or {}).get("lane") or "") == "explore_only"
            and bool(((s40_payload.get("scope") or {}).get("claim_surface_change_allowed") is False))
            and bool(((s41_payload.get("scope") or {}).get("claim_surface_change_allowed") is False))
            and bool(((s42_payload.get("scope") or {}).get("claim_surface_change_allowed") is False))
            and bool(((s43_payload.get("scope") or {}).get("claim_surface_change_allowed") is False))
        ),
        "final_seal_aggregation_only_hard_check_pass": seal_mode == "acceptance_mapping_only",
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    acceptance_mapping = [
        {
            "criterion_id": "s40_cross_section_seal",
            "evidence_report_path": str(evidence_paths.get("s40_report") or ""),
            "hard_check_pass": bool(hard_checks["s40_cross_section_seal_hard_check_pass"]),
        },
        {
            "criterion_id": "s41_paper20_integrity",
            "evidence_report_path": str(evidence_paths.get("s41_report") or ""),
            "hard_check_pass": bool(hard_checks["s41_paper20_integrity_hard_check_pass"]),
        },
        {
            "criterion_id": "s42_e2e_consumer_replay",
            "evidence_report_path": str(evidence_paths.get("s42_report") or ""),
            "hard_check_pass": bool(hard_checks["s42_e2e_consumer_replay_hard_check_pass"]),
        },
        {
            "criterion_id": "s43_final_determinism",
            "evidence_report_path": str(evidence_paths.get("s43_report") or ""),
            "hard_check_pass": bool(hard_checks["s43_final_determinism_hard_check_pass"]),
        },
        {
            "criterion_id": "s8_boundary_seal_active",
            "evidence_report_path": str(evidence_paths.get("s8_seal_report") or ""),
            "hard_check_pass": bool(hard_checks["s8_seal_active_hard_check_pass"]),
        },
        {
            "criterion_id": "s9_bridge_scope_seal_active",
            "evidence_report_path": str(evidence_paths.get("s9_seal_report") or ""),
            "hard_check_pass": bool(hard_checks["s9_seal_active_hard_check_pass"]),
        },
    ]

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "paper21a_final_seal",
        },
        "summary": {
            "exit_guard_checked_count": exit_checked,
            "exit_guard_unchecked_count": exit_unchecked,
            "paper21a_initial_wave_sealed": bool(hard_checks.get("all_pass")),
            "seal_mode": seal_mode,
            "acceptance_mapping": acceptance_mapping,
            "closure_statement": {
                "what_is_complete": [
                    "Paper-21A explore-lane compatibility and control-surface gate stack is sealed.",
                    "Section-8/Section-9 boundary prerequisites are active and passing.",
                    "Paper-20 canonical integrity freeze check and final determinism audit are passing.",
                ],
                "what_remains_intentionally_not_activated": [
                    "claim-lane activation for v21",
                    "Level-C certification semantics",
                    "retroactive mutation of canonical v20 roots",
                ],
                "future_work_guard": (
                    "Further parameter exploration is allowed only under existing explore-only seals "
                    "unless an explicit contract/policy revision is introduced."
                ),
            },
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21A Final Seal",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- exit_guard_checked_count: `{summary.get('exit_guard_checked_count')}`",
        f"- exit_guard_unchecked_count: `{summary.get('exit_guard_unchecked_count')}`",
        f"- paper21a_initial_wave_sealed: `{summary.get('paper21a_initial_wave_sealed')}`",
        f"- seal_mode: `{summary.get('seal_mode')}`",
        "",
        "## Acceptance Mapping",
    ]
    for row in summary.get("acceptance_mapping") or []:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- {row.get('criterion_id')}: pass=`{row.get('hard_check_pass')}` evidence=`{row.get('evidence_report_path')}`"
        )
    closure = summary.get("closure_statement") or {}
    lines.extend(
        [
            "",
            "## Closure Statement",
            f"- what_is_complete: `{closure.get('what_is_complete')}`",
            (
                "- what_remains_intentionally_not_activated: "
                f"`{closure.get('what_remains_intentionally_not_activated')}`"
            ),
            f"- future_work_guard: `{closure.get('future_work_guard')}`",
            "",
            "## Hard Checks",
        ]
    )
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Final seal is explore-only and non-promoting; claim-lane remains deliberately deferred.",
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
    parser.add_argument("--s40-report", type=Path, required=True)
    parser.add_argument("--s41-report", type=Path, required=True)
    parser.add_argument("--s42-report", type=Path, required=True)
    parser.add_argument("--s43-report", type=Path, required=True)
    parser.add_argument("--s8-seal-report", type=Path, required=True)
    parser.add_argument("--s9-seal-report", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        checklist_path=_resolve(args.checklist, repo_root=repo_root),
        s40_payload=_load_json(_resolve(args.s40_report, repo_root=repo_root)),
        s41_payload=_load_json(_resolve(args.s41_report, repo_root=repo_root)),
        s42_payload=_load_json(_resolve(args.s42_report, repo_root=repo_root)),
        s43_payload=_load_json(_resolve(args.s43_report, repo_root=repo_root)),
        s8_payload=_load_json(_resolve(args.s8_seal_report, repo_root=repo_root)),
        s9_payload=_load_json(_resolve(args.s9_seal_report, repo_root=repo_root)),
        evidence_paths={
            "s40_report": str(_resolve(args.s40_report, repo_root=repo_root)),
            "s41_report": str(_resolve(args.s41_report, repo_root=repo_root)),
            "s42_report": str(_resolve(args.s42_report, repo_root=repo_root)),
            "s43_report": str(_resolve(args.s43_report, repo_root=repo_root)),
            "s8_seal_report": str(_resolve(args.s8_seal_report, repo_root=repo_root)),
            "s9_seal_report": str(_resolve(args.s9_seal_report, repo_root=repo_root)),
        },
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
