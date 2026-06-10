from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section9_seal as s9s  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_checklist(path: Path, *, row1: bool = True, row2: bool = True, row3: bool = True, row4: bool = True, row5: bool = True) -> Path:
    marks = [row1, row2, row3, row4, row5]
    rows = list(s9s.REQUIRED_SECTION9_ROWS)
    lines = [
        "# checklist",
        "",
        "## **9) Optional Level-C Bridge Work (Later, Separate Wave)**",
    ]
    for checked, row in zip(marks, rows, strict=True):
        mark = "x" if checked else " "
        lines.append(f"- [{mark}] {row}")
    lines.extend(
        [
            "",
            "## **10) Delivery Artifacts and Development Trace**",
            "- [x] placeholder",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _section8_payload(*, all_pass: bool = True, open_count: int = 0) -> dict:
    return {
        "schema_id": "v21_section8_seal_v1",
        "hard_checks": {"all_pass": all_pass},
        "checklist": {"section8_open_item_count": open_count},
    }


def _scope_payload() -> dict:
    return {
        "schema_id": "v21_section9_levelc_bridge_scope_v1",
        "hard_checks": {"all_pass": True},
        "summary": {"required_evidence_family_count": 5},
    }


def _feas_payload() -> dict:
    return {
        "schema_id": "v21_section9_split_certification_feasibility_v1",
        "hard_checks": {"all_pass": True},
        "inputs": {"output_root": "outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1"},
        "summary": {"feasibility_verdict": "not_feasible_without_new_certification_layer"},
    }


def _topology_payload() -> dict:
    return {
        "schema_id": "v21_section9_topology_transition_scope_v1",
        "hard_checks": {"all_pass": True},
        "inputs": {"output_root": "outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1"},
        "summary": {"topology_scoping_ready": True},
    }


def _critical_payload() -> dict:
    return {
        "schema_id": "v21_section9_critical_point_scope_v1",
        "hard_checks": {"all_pass": True},
        "inputs": {"output_root": "outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1"},
        "summary": {"critical_scoping_ready": True},
    }


def test_build_report_passes_for_complete_section9_mapping(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_payload())
    scope = _write_json(
        repo / "outputs" / "S25" / "v21-section9-levelc-bridge-scope-2026-03-09-r1" / "reports" / "v21_section9_levelc_bridge_scope_v1.json",
        _scope_payload(),
    )
    feas = _write_json(repo / "feas.json", _feas_payload())
    topo = _write_json(repo / "topo.json", _topology_payload())
    crit = _write_json(repo / "crit.json", _critical_payload())
    checklist = _write_checklist(repo / "checklist.md")
    out_dir = repo / "outputs" / "S29" / "v21-levelc-bridge-section9-seal-2026-03-09-r1"

    payload = s9s.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(scope.read_text(encoding="utf-8")),
        section9_scope_report_path=scope,
        section9_feasibility_payload=json.loads(feas.read_text(encoding="utf-8")),
        section9_feasibility_report_path=feas,
        section9_topology_payload=json.loads(topo.read_text(encoding="utf-8")),
        section9_topology_report_path=topo,
        section9_critical_payload=json.loads(crit.read_text(encoding="utf-8")),
        section9_critical_report_path=crit,
        checklist_path=checklist,
        out_dir=out_dir,
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["section9_acceptance_mapping_complete_hard_check_pass"] is True
    assert payload["summary"]["section9_rows_checked"] == 5


def test_build_report_fails_when_checklist_row_unchecked(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_payload())
    scope = _write_json(
        repo / "outputs" / "S25" / "v21-section9-levelc-bridge-scope-2026-03-09-r1" / "reports" / "v21_section9_levelc_bridge_scope_v1.json",
        _scope_payload(),
    )
    feas = _write_json(repo / "feas.json", _feas_payload())
    topo = _write_json(repo / "topo.json", _topology_payload())
    crit = _write_json(repo / "crit.json", _critical_payload())
    checklist = _write_checklist(repo / "checklist.md", row4=False)
    out_dir = repo / "outputs" / "S29" / "v21-levelc-bridge-section9-seal-2026-03-09-r1"

    payload = s9s.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(scope.read_text(encoding="utf-8")),
        section9_scope_report_path=scope,
        section9_feasibility_payload=json.loads(feas.read_text(encoding="utf-8")),
        section9_feasibility_report_path=feas,
        section9_topology_payload=json.loads(topo.read_text(encoding="utf-8")),
        section9_topology_report_path=topo,
        section9_critical_payload=json.loads(crit.read_text(encoding="utf-8")),
        section9_critical_report_path=crit,
        checklist_path=checklist,
        out_dir=out_dir,
    )
    assert payload["hard_checks"]["section9_checklist_rows_complete_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_bridge_output_root_is_not_separated(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_payload())
    bad_scope = _scope_payload()
    scope = _write_json(
        repo / "outputs" / "S25" / "v21-section9-levelc-bridge-scope-2026-03-09-r1" / "reports" / "v21_section9_levelc_bridge_scope_v1.json",
        bad_scope,
    )
    bad_feas = _feas_payload()
    bad_feas["inputs"]["output_root"] = "outputs/S26/v21-section6-overlap-root-2026-03-09-r1"
    feas = _write_json(repo / "feas.json", bad_feas)
    topo = _write_json(repo / "topo.json", _topology_payload())
    crit = _write_json(repo / "crit.json", _critical_payload())
    checklist = _write_checklist(repo / "checklist.md")
    out_dir = repo / "outputs" / "S29" / "v21-levelc-bridge-section9-seal-2026-03-09-r1"

    payload = s9s.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(scope.read_text(encoding="utf-8")),
        section9_scope_report_path=scope,
        section9_feasibility_payload=json.loads(feas.read_text(encoding="utf-8")),
        section9_feasibility_report_path=feas,
        section9_topology_payload=json.loads(topo.read_text(encoding="utf-8")),
        section9_topology_report_path=topo,
        section9_critical_payload=json.loads(crit.read_text(encoding="utf-8")),
        section9_critical_report_path=crit,
        checklist_path=checklist,
        out_dir=out_dir,
    )
    assert payload["hard_checks"]["section9_row5_output_separation_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_section8_precondition_not_met(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_payload(all_pass=False, open_count=1))
    scope = _write_json(
        repo / "outputs" / "S25" / "v21-section9-levelc-bridge-scope-2026-03-09-r1" / "reports" / "v21_section9_levelc_bridge_scope_v1.json",
        _scope_payload(),
    )
    feas = _write_json(repo / "feas.json", _feas_payload())
    topo = _write_json(repo / "topo.json", _topology_payload())
    crit = _write_json(repo / "crit.json", _critical_payload())
    checklist = _write_checklist(repo / "checklist.md")
    out_dir = repo / "outputs" / "S29" / "v21-levelc-bridge-section9-seal-2026-03-09-r1"

    payload = s9s.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(scope.read_text(encoding="utf-8")),
        section9_scope_report_path=scope,
        section9_feasibility_payload=json.loads(feas.read_text(encoding="utf-8")),
        section9_feasibility_report_path=feas,
        section9_topology_payload=json.loads(topo.read_text(encoding="utf-8")),
        section9_topology_report_path=topo,
        section9_critical_payload=json.loads(crit.read_text(encoding="utf-8")),
        section9_critical_report_path=crit,
        checklist_path=checklist,
        out_dir=out_dir,
    )
    assert payload["hard_checks"]["section8_seal_precondition_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
