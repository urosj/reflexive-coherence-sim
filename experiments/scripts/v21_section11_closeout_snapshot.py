#!/usr/bin/env python3
"""Paper-21 Section-11 closeout snapshot gate."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section11_closeout_snapshot_v1"
POLICY_ID = "v21_section11_closeout_snapshot_policy_v1"

CHECKBOX_RE = re.compile(r"^\s*-\s+\[(?P<mark>[ xX])\]\s+(?P<label>.+?)\s*$")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _parse_checkboxes(lines: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in lines:
        m = CHECKBOX_RE.match(line)
        if m is None:
            continue
        mark = str(m.group("mark") or " ")
        label = str(m.group("label") or "").strip()
        rows.append(
            {
                "line": line.rstrip("\n"),
                "label": label,
                "checked": mark.lower() == "x",
            }
        )
    return rows


def _extract_section_lines(markdown_lines: list[str], *, section_header: str) -> tuple[bool, list[str]]:
    start = -1
    for idx, line in enumerate(markdown_lines):
        if line.strip() == section_header.strip():
            start = idx
            break
    if start < 0:
        return False, []
    end = len(markdown_lines)
    for idx in range(start + 1, len(markdown_lines)):
        if markdown_lines[idx].startswith("## "):
            end = idx
            break
    return True, markdown_lines[start:end]


def _json_all_pass(payload: Mapping[str, Any]) -> bool:
    return bool((payload.get("hard_checks") or {}).get("all_pass"))


def build_report(
    *,
    checklist_path: Path,
    section11_header: str,
    section8_seal_payload: Mapping[str, Any],
    section9_seal_payload: Mapping[str, Any],
    section7_consumer_payload: Mapping[str, Any],
    section11_performance_payload: Mapping[str, Any],
) -> dict[str, Any]:
    checklist_text = checklist_path.read_text(encoding="utf-8")
    lines = checklist_text.splitlines()

    section11_present, section11_lines = _extract_section_lines(lines, section_header=section11_header)
    section11_rows = _parse_checkboxes(section11_lines)
    section11_unchecked = [row["label"] for row in section11_rows if not row["checked"]]

    all_rows = _parse_checkboxes(lines)
    global_unchecked = [row["label"] for row in all_rows if not row["checked"]]

    section8_ok = bool(
        str(section8_seal_payload.get("schema_id") or "") == "v21_section8_seal_v1"
        and _json_all_pass(section8_seal_payload)
    )
    section9_ok = bool(
        str(section9_seal_payload.get("schema_id") or "") == "v21_section9_seal_v1"
        and _json_all_pass(section9_seal_payload)
    )
    section7_ok = bool(
        str(section7_consumer_payload.get("schema_id") or "") == "v21_section7_consumer_compatibility_v1"
        and _json_all_pass(section7_consumer_payload)
        and bool((section7_consumer_payload.get("hard_checks") or {}).get("consumed_shape_contract_hard_check_pass"))
    )
    section11_perf_ok = bool(
        str(section11_performance_payload.get("schema_id") or "") == "v21_section11_performance_baseline_smoke_v1"
        and _json_all_pass(section11_performance_payload)
    )

    section7_scope = section7_consumer_payload.get("scope") or {}
    section11_perf_scope = section11_performance_payload.get("scope") or {}
    section8_scope = section8_seal_payload.get("scope") or {}
    section9_scope = section9_seal_payload.get("scope") or {}
    non_promotion_scope_ok = bool(
        isinstance(section7_scope, Mapping)
        and isinstance(section11_perf_scope, Mapping)
        and isinstance(section8_scope, Mapping)
        and isinstance(section9_scope, Mapping)
        and bool(section7_scope.get("compatibility_only_not_promotion"))
        and bool(section11_perf_scope.get("non_promotion"))
        and str(section8_scope.get("lane") or "") == "explore_only"
        and str(section9_scope.get("lane") or "") == "explore_only"
    )

    hard_checks = {
        "section11_header_present_hard_check_pass": section11_present,
        "section11_checklist_rows_present_hard_check_pass": len(section11_rows) > 0,
        "section11_checklist_all_checked_hard_check_pass": len(section11_rows) > 0 and len(section11_unchecked) == 0,
        "global_checklist_no_unchecked_rows_hard_check_pass": len(global_unchecked) == 0,
        "section8_seal_active_precondition_hard_check_pass": section8_ok,
        "section9_seal_active_precondition_hard_check_pass": section9_ok,
        "section7_consumed_shape_precondition_hard_check_pass": section7_ok,
        "section11_performance_precondition_hard_check_pass": section11_perf_ok,
        "non_promotion_scope_active_hard_check_pass": non_promotion_scope_ok,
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
            "closeout_surface": "section11_priority_order_snapshot",
        },
        "inputs": {
            "checklist_path": str(checklist_path),
            "section11_header": section11_header,
            "section8_seal_schema_id": str(section8_seal_payload.get("schema_id") or ""),
            "section9_seal_schema_id": str(section9_seal_payload.get("schema_id") or ""),
            "section7_consumer_schema_id": str(section7_consumer_payload.get("schema_id") or ""),
            "section11_performance_schema_id": str(section11_performance_payload.get("schema_id") or ""),
        },
        "summary": {
            "section11_checkbox_count": len(section11_rows),
            "section11_unchecked_count": len(section11_unchecked),
            "global_checkbox_count": len(all_rows),
            "global_unchecked_count": len(global_unchecked),
            "section11_unchecked_labels": section11_unchecked,
            "global_unchecked_labels": global_unchecked,
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 Section-11 Closeout Snapshot",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Checklist Summary",
        f"- section11_checkbox_count: `{summary.get('section11_checkbox_count')}`",
        f"- section11_unchecked_count: `{summary.get('section11_unchecked_count')}`",
        f"- global_checkbox_count: `{summary.get('global_checkbox_count')}`",
        f"- global_unchecked_count: `{summary.get('global_unchecked_count')}`",
        "",
        "## Hard Checks",
    ]
    if isinstance(hard, Mapping):
        for key in sorted(hard.keys()):
            lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Snapshot is explore-lane closure bookkeeping; not claim-lane or Level-C promotion evidence.",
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
    parser.add_argument("--section11-header", type=str, default="## **11) Priority Order and Phaseable Delivery**")
    parser.add_argument("--section8-seal-report", type=Path, required=True)
    parser.add_argument("--section9-seal-report", type=Path, required=True)
    parser.add_argument("--section7-consumer-report", type=Path, required=True)
    parser.add_argument("--section11-performance-report", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    checklist_path = _resolve(args.checklist, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        checklist_path=checklist_path,
        section11_header=str(args.section11_header),
        section8_seal_payload=_load_json(_resolve(args.section8_seal_report, repo_root=repo_root)),
        section9_seal_payload=_load_json(_resolve(args.section9_seal_report, repo_root=repo_root)),
        section7_consumer_payload=_load_json(_resolve(args.section7_consumer_report, repo_root=repo_root)),
        section11_performance_payload=_load_json(_resolve(args.section11_performance_report, repo_root=repo_root)),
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
