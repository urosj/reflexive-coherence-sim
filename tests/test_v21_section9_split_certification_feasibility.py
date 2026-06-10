from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section9_split_certification_feasibility as s9f  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _bridge_policy_payload() -> dict:
    return {
        "schema_id": "v21_level_c_bridge_min_evidence_v1",
        "status": "scoping_only_not_claim_capable",
        "required_evidence_families": [
            "formal_split_certification_logic_specified",
            "multi_packet_reproducibility_with_locked_thresholds",
            "topology_or_basin_count_transition_witness",
            "critical_point_or_equivalent_structural_witness",
            "independent_falsification_and_negative_controls",
        ],
        "non_goals": [
            "Does not certify Level-C by itself.",
        ],
    }


def _section8_seal_payload(*, all_pass: bool = True, open_count: int = 0) -> dict:
    return {
        "schema_id": "v21_section8_seal_v1",
        "hard_checks": {"all_pass": all_pass},
        "checklist": {"section8_open_item_count": open_count},
    }


def _section9_scope_payload(*, all_pass: bool = True) -> dict:
    return {
        "schema_id": "v21_section9_levelc_bridge_scope_v1",
        "hard_checks": {"all_pass": all_pass},
    }


def _sim_source() -> str:
    return '\n'.join(
        [
            'SPARK_SEMANTICS = "proxy_instability"',
            'SPLIT_SEMANTICS = "none"',
            'V_GUARD_CLAIM_GATE_POLICY_ID = "v21_v_guard_claim_gate_disabled_explore_v1"',
        ]
    )


def test_build_report_passes_when_preconditions_and_output_separation_hold(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload())
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    sim = _write_json(repo / "sim.json", {"x": 1})
    sim.write_text(_sim_source(), encoding="utf-8")
    out_dir = repo / "outputs" / "S26" / "v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1"

    payload = s9f.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        sim_source_text=sim.read_text(encoding="utf-8"),
        sim_source_path=sim,
        out_dir=out_dir,
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["section8_seal_precondition_hard_check_pass"] is True
    assert hard["output_root_separation_hard_check_pass"] is True
    assert payload["summary"]["feasibility_verdict"] == "not_feasible_without_new_certification_layer"
    assert "explicit_split_certification_logic_not_implemented" in payload["summary"]["blockers"]


def test_build_report_fails_when_section8_precondition_not_met(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload(all_pass=False, open_count=1))
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    sim = _write_json(repo / "sim.json", {"x": 1})
    sim.write_text(_sim_source(), encoding="utf-8")
    out_dir = repo / "outputs" / "S26" / "v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1"

    payload = s9f.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        sim_source_text=sim.read_text(encoding="utf-8"),
        sim_source_path=sim,
        out_dir=out_dir,
    )
    assert payload["hard_checks"]["section8_seal_precondition_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_output_root_not_separated(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload())
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    sim = _write_json(repo / "sim.json", {"x": 1})
    sim.write_text(_sim_source(), encoding="utf-8")
    out_dir = repo / "outputs" / "S26" / "v21-section9-bad-root-2026-03-09-r1"

    payload = s9f.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        sim_source_text=sim.read_text(encoding="utf-8"),
        sim_source_path=sim,
        out_dir=out_dir,
    )
    assert payload["hard_checks"]["output_root_separation_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
