#!/usr/bin/env python3
"""Paper-21 Section-9 closure seal report."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section9_seal_v1"
POLICY_ID = "v21_section9_seal_gate_v1"
SECTION8_SEAL_SCHEMA_ID = "v21_section8_seal_v1"
SECTION9_SCOPE_SCHEMA_ID = "v21_section9_levelc_bridge_scope_v1"
SECTION9_FEASIBILITY_SCHEMA_ID = "v21_section9_split_certification_feasibility_v1"
SECTION9_TOPOLOGY_SCHEMA_ID = "v21_section9_topology_transition_scope_v1"
SECTION9_CRITICAL_SCHEMA_ID = "v21_section9_critical_point_scope_v1"
REQUIRED_SECTION9_ROWS = (
    "Define what minimum evidence would count as Level-C bridge work rather than Level-B phenomenology.",
    "Evaluate whether explicit split-certification logic is feasible in the smooth-reflexive lane.",
    "Add basin-count approximation or support-topology transition diagnostics only if they can be versioned honestly.",
    "Add stronger critical-point diagnostics only if their semantics are explicit and testable.",
    "Keep any Level-C bridge outputs separate from the initial `v21` explore packet family.",
)
OUT_ROOT_RE = re.compile(r"^outputs/S\d+/v21-(section9-)?levelc-bridge-[a-z0-9-]+$")
FORBIDDEN_OUTPUT_PATTERNS = (
    "outputs/v21-*",
    "outputs/S*/v21-section6-*",
    "outputs/S*/v21-gic-*",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _as_rel(path: Path, *, repo_root: Path) -> str:
    return path.resolve().relative_to(repo_root.resolve()).as_posix()


def _parse_section9_rows(checklist_path: Path) -> dict[str, bool]:
    lines = checklist_path.read_text(encoding="utf-8").splitlines()
    in_section9 = False
    rows: dict[str, bool] = {}
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## **9)"):
            in_section9 = True
            continue
        if in_section9 and stripped.startswith("## **10)"):
            break
        if not in_section9:
            continue
        if stripped.startswith("- [x] "):
            rows[stripped.removeprefix("- [x] ").strip()] = True
        elif stripped.startswith("- [ ] "):
            rows[stripped.removeprefix("- [ ] ").strip()] = False
    return rows


def _report_root_from_payload_or_path(
    payload: Mapping[str, Any], *, report_path: Path, repo_root: Path
) -> str:
    output_root = str(((payload.get("inputs") or {}).get("output_root") or "")).strip()
    if output_root:
        return output_root
    return _as_rel(report_path.parent.parent, repo_root=repo_root)


def _schema_and_all_pass(payload: Mapping[str, Any], expected_schema_id: str) -> tuple[bool, bool]:
    schema_ok = str(payload.get("schema_id") or "") == expected_schema_id
    all_pass = bool((payload.get("hard_checks") or {}).get("all_pass"))
    return schema_ok, all_pass


def build_report(
    *,
    repo_root: Path,
    section8_seal_payload: Mapping[str, Any],
    section8_seal_report_path: Path,
    section9_scope_payload: Mapping[str, Any],
    section9_scope_report_path: Path,
    section9_feasibility_payload: Mapping[str, Any],
    section9_feasibility_report_path: Path,
    section9_topology_payload: Mapping[str, Any],
    section9_topology_report_path: Path,
    section9_critical_payload: Mapping[str, Any],
    section9_critical_report_path: Path,
    checklist_path: Path,
    out_dir: Path,
) -> dict[str, Any]:
    out_rel = _as_rel(out_dir, repo_root=repo_root)
    out_root_required_pattern_ok = bool(OUT_ROOT_RE.match(out_rel))
    out_root_not_forbidden_ok = not any(fnmatch.fnmatch(out_rel, pat) for pat in FORBIDDEN_OUTPUT_PATTERNS)

    section8_open_count = int(((section8_seal_payload.get("checklist") or {}).get("section8_open_item_count") or 0))
    section8_precondition_ok = bool(
        str(section8_seal_payload.get("schema_id") or "") == SECTION8_SEAL_SCHEMA_ID
        and bool((section8_seal_payload.get("hard_checks") or {}).get("all_pass"))
        and section8_open_count == 0
    )

    scope_schema_ok, scope_all_pass = _schema_and_all_pass(section9_scope_payload, SECTION9_SCOPE_SCHEMA_ID)
    feasibility_schema_ok, feasibility_all_pass = _schema_and_all_pass(
        section9_feasibility_payload, SECTION9_FEASIBILITY_SCHEMA_ID
    )
    topology_schema_ok, topology_all_pass = _schema_and_all_pass(section9_topology_payload, SECTION9_TOPOLOGY_SCHEMA_ID)
    critical_schema_ok, critical_all_pass = _schema_and_all_pass(section9_critical_payload, SECTION9_CRITICAL_SCHEMA_ID)
    all_input_reports_all_pass = scope_all_pass and feasibility_all_pass and topology_all_pass and critical_all_pass

    checklist_rows = _parse_section9_rows(checklist_path)
    row_status = {row: bool(checklist_rows.get(row, False)) for row in REQUIRED_SECTION9_ROWS}
    section9_rows_complete = all(row_status.values())
    section9_open_rows = [row for row, checked in row_status.items() if not checked]

    scope_root = _report_root_from_payload_or_path(
        section9_scope_payload, report_path=section9_scope_report_path, repo_root=repo_root
    )
    feasibility_root = _report_root_from_payload_or_path(
        section9_feasibility_payload, report_path=section9_feasibility_report_path, repo_root=repo_root
    )
    topology_root = _report_root_from_payload_or_path(
        section9_topology_payload, report_path=section9_topology_report_path, repo_root=repo_root
    )
    critical_root = _report_root_from_payload_or_path(
        section9_critical_payload, report_path=section9_critical_report_path, repo_root=repo_root
    )
    inspected_roots = [scope_root, feasibility_root, topology_root, critical_root]
    bridge_root_required_pattern_ok = all(bool(OUT_ROOT_RE.match(root)) for root in inspected_roots)
    bridge_root_forbidden_pattern_ok = all(
        not any(fnmatch.fnmatch(root, pat) for pat in FORBIDDEN_OUTPUT_PATTERNS) for root in inspected_roots
    )

    row1_pass = bool(scope_schema_ok and scope_all_pass and int((section9_scope_payload.get("summary") or {}).get("required_evidence_family_count") or 0) >= 5)
    row2_pass = bool(
        feasibility_schema_ok
        and feasibility_all_pass
        and str((section9_feasibility_payload.get("summary") or {}).get("feasibility_verdict") or "") != ""
    )
    row3_pass = bool(
        topology_schema_ok
        and topology_all_pass
        and bool((section9_topology_payload.get("summary") or {}).get("topology_scoping_ready"))
    )
    row4_pass = bool(
        critical_schema_ok
        and critical_all_pass
        and bool((section9_critical_payload.get("summary") or {}).get("critical_scoping_ready"))
    )
    row5_pass = bool(bridge_root_required_pattern_ok and bridge_root_forbidden_pattern_ok)

    acceptance_rows = [
        {
            "row_index": 1,
            "row_text": REQUIRED_SECTION9_ROWS[0],
            "checklist_checked": row_status[REQUIRED_SECTION9_ROWS[0]],
            "evidence_report_path": str(section9_scope_report_path),
            "evidence_report_schema_id": str(section9_scope_payload.get("schema_id") or ""),
            "evidence_hard_checks_all_pass": scope_all_pass,
            "acceptance_pass": row1_pass,
        },
        {
            "row_index": 2,
            "row_text": REQUIRED_SECTION9_ROWS[1],
            "checklist_checked": row_status[REQUIRED_SECTION9_ROWS[1]],
            "evidence_report_path": str(section9_feasibility_report_path),
            "evidence_report_schema_id": str(section9_feasibility_payload.get("schema_id") or ""),
            "evidence_hard_checks_all_pass": feasibility_all_pass,
            "acceptance_pass": row2_pass,
        },
        {
            "row_index": 3,
            "row_text": REQUIRED_SECTION9_ROWS[2],
            "checklist_checked": row_status[REQUIRED_SECTION9_ROWS[2]],
            "evidence_report_path": str(section9_topology_report_path),
            "evidence_report_schema_id": str(section9_topology_payload.get("schema_id") or ""),
            "evidence_hard_checks_all_pass": topology_all_pass,
            "acceptance_pass": row3_pass,
        },
        {
            "row_index": 4,
            "row_text": REQUIRED_SECTION9_ROWS[3],
            "checklist_checked": row_status[REQUIRED_SECTION9_ROWS[3]],
            "evidence_report_path": str(section9_critical_report_path),
            "evidence_report_schema_id": str(section9_critical_payload.get("schema_id") or ""),
            "evidence_hard_checks_all_pass": critical_all_pass,
            "acceptance_pass": row4_pass,
        },
        {
            "row_index": 5,
            "row_text": REQUIRED_SECTION9_ROWS[4],
            "checklist_checked": row_status[REQUIRED_SECTION9_ROWS[4]],
            "evidence_report_path": "multiple:S25,S26,S27,S28 bridge roots",
            "evidence_report_schema_id": "bridge_output_root_contract",
            "evidence_hard_checks_all_pass": bool(bridge_root_required_pattern_ok and bridge_root_forbidden_pattern_ok),
            "acceptance_pass": row5_pass,
        },
    ]
    acceptance_complete = all(bool(row["acceptance_pass"]) and bool(row["checklist_checked"]) for row in acceptance_rows)

    hard_checks = {
        "section8_seal_precondition_hard_check_pass": section8_precondition_ok,
        "section9_scope_schema_hard_check_pass": scope_schema_ok,
        "section9_feasibility_schema_hard_check_pass": feasibility_schema_ok,
        "section9_topology_schema_hard_check_pass": topology_schema_ok,
        "section9_critical_schema_hard_check_pass": critical_schema_ok,
        "all_input_reports_all_pass_hard_check_pass": all_input_reports_all_pass,
        "section9_checklist_rows_complete_hard_check_pass": section9_rows_complete,
        "section9_row1_minimum_evidence_hard_check_pass": row1_pass,
        "section9_row2_feasibility_hard_check_pass": row2_pass,
        "section9_row3_topology_scoping_hard_check_pass": row3_pass,
        "section9_row4_critical_scoping_hard_check_pass": row4_pass,
        "section9_row5_output_separation_hard_check_pass": row5_pass,
        "bridge_output_root_required_pattern_hard_check_pass": bridge_root_required_pattern_ok,
        "bridge_output_root_forbidden_pattern_hard_check_pass": bridge_root_forbidden_pattern_ok,
        "out_root_required_pattern_hard_check_pass": out_root_required_pattern_ok,
        "out_root_not_forbidden_hard_check_pass": out_root_not_forbidden_ok,
        "section9_acceptance_mapping_complete_hard_check_pass": acceptance_complete,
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
            "section": "section9_bridge_scoping_seal",
        },
        "interpretation_scope": {
            "level": "C",
            "target": 1,
            "scope": "bridge_scoping_only",
            "non_promotion": True,
        },
        "inputs": {
            "section8_seal_report_path": str(section8_seal_report_path),
            "section8_seal_report_hash_sha256": f"sha256:{_sha256_path(section8_seal_report_path)}",
            "section9_scope_report_path": str(section9_scope_report_path),
            "section9_scope_report_hash_sha256": f"sha256:{_sha256_path(section9_scope_report_path)}",
            "section9_feasibility_report_path": str(section9_feasibility_report_path),
            "section9_feasibility_report_hash_sha256": f"sha256:{_sha256_path(section9_feasibility_report_path)}",
            "section9_topology_report_path": str(section9_topology_report_path),
            "section9_topology_report_hash_sha256": f"sha256:{_sha256_path(section9_topology_report_path)}",
            "section9_critical_report_path": str(section9_critical_report_path),
            "section9_critical_report_hash_sha256": f"sha256:{_sha256_path(section9_critical_report_path)}",
            "checklist_path": str(checklist_path),
            "checklist_hash_sha256": f"sha256:{_sha256_path(checklist_path)}",
            "output_root": out_rel,
        },
        "bridge_roots": {
            "inspected_roots": inspected_roots,
            "required_pattern": r"outputs/S\d+/v21-(section9-)?levelc-bridge-[a-z0-9-]+",
            "forbidden_patterns": list(FORBIDDEN_OUTPUT_PATTERNS),
        },
        "checklist": {
            "section9_row_status": row_status,
            "section9_open_rows": section9_open_rows,
            "section9_open_row_count": len(section9_open_rows),
        },
        "acceptance_mapping": acceptance_rows,
        "summary": {
            "section9_rows_total": len(REQUIRED_SECTION9_ROWS),
            "section9_rows_checked": len([v for v in row_status.values() if v]),
            "section9_acceptance_mapping_complete": acceptance_complete,
            "bridge_scoping_only_not_claiming": True,
            "section8_precondition_active": section8_precondition_ok,
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    checklist = payload.get("checklist") or {}
    rows = payload.get("acceptance_mapping") or []
    lines = [
        "# Paper-21 Section-9 Seal",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- section9_rows_checked: `{summary.get('section9_rows_checked')}` / `{summary.get('section9_rows_total')}`",
        f"- section9_acceptance_mapping_complete: `{summary.get('section9_acceptance_mapping_complete')}`",
        f"- bridge_scoping_only_not_claiming: `{summary.get('bridge_scoping_only_not_claiming')}`",
        f"- section8_precondition_active: `{summary.get('section8_precondition_active')}`",
        f"- section9_open_row_count: `{checklist.get('section9_open_row_count')}`",
        "",
        "## Acceptance Mapping",
    ]
    for row in rows:
        lines.append(
            "- row{row_index}: checklist_checked=`{checklist_checked}` acceptance_pass=`{acceptance_pass}` evidence=`{evidence_report_path}`".format(
                **row
            )
        )
    lines.extend(
        [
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
            "- Section-9 seal confirms bridge-scoping closure only; this does not activate claim-lane semantics.",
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
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Build Section-9 seal report.")
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument(
        "--section8-seal-report",
        type=Path,
        default=Path("outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json"),
    )
    p.add_argument(
        "--section9-scope-report",
        type=Path,
        default=Path("outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json"),
    )
    p.add_argument(
        "--section9-feasibility-report",
        type=Path,
        default=Path("outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1/reports/v21_section9_split_certification_feasibility_v1.json"),
    )
    p.add_argument(
        "--section9-topology-report",
        type=Path,
        default=Path("outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1/reports/v21_section9_topology_transition_scope_v1.json"),
    )
    p.add_argument(
        "--section9-critical-report",
        type=Path,
        default=Path("outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1/reports/v21_section9_critical_point_scope_v1.json"),
    )
    p.add_argument(
        "--checklist",
        type=Path,
        default=Path("experiments/papers/21A-Sparks-ImplementationChecklist.md"),
    )
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    section8_seal_report_path = _resolve(args.section8_seal_report, repo_root=repo_root)
    section9_scope_report_path = _resolve(args.section9_scope_report, repo_root=repo_root)
    section9_feasibility_report_path = _resolve(args.section9_feasibility_report, repo_root=repo_root)
    section9_topology_report_path = _resolve(args.section9_topology_report, repo_root=repo_root)
    section9_critical_report_path = _resolve(args.section9_critical_report, repo_root=repo_root)
    checklist_path = _resolve(args.checklist, repo_root=repo_root)
    payload = build_report(
        repo_root=repo_root,
        section8_seal_payload=_load_json(section8_seal_report_path),
        section8_seal_report_path=section8_seal_report_path,
        section9_scope_payload=_load_json(section9_scope_report_path),
        section9_scope_report_path=section9_scope_report_path,
        section9_feasibility_payload=_load_json(section9_feasibility_report_path),
        section9_feasibility_report_path=section9_feasibility_report_path,
        section9_topology_payload=_load_json(section9_topology_report_path),
        section9_topology_report_path=section9_topology_report_path,
        section9_critical_payload=_load_json(section9_critical_report_path),
        section9_critical_report_path=section9_critical_report_path,
        checklist_path=checklist_path,
        out_dir=out_dir,
    )
    _write_json(out_dir / "reports" / "v21_section9_seal_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section9_seal_v1.md", _build_markdown(payload))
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
