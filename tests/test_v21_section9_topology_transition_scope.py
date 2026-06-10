from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section9_topology_transition_scope as s9t  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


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
        "non_goals": ["Does not certify Level-C by itself."],
    }


def _topology_policy_payload() -> dict:
    return {
        "schema_id": "v21_level_c_bridge_topology_transition_scope_v1",
        "policy_id": "v21_level_c_bridge_topology_transition_scope_v1",
        "status": "scoping_only_not_claim_capable",
        "scope": {"bridge_scoping_only": True, "non_promotion": True},
        "diagnostic_family_id": "topology_or_basin_count_transition_witness",
        "allowed_proxy_surfaces": [
            "support_topology_component_count_proxy",
            "support_topology_transition_event_count_proxy",
            "support_connectivity_change_proxy",
        ],
        "required_output_root_pattern": "outputs/S*/v21-levelc-bridge-*",
        "required_report_metadata_fields": [
            "topology_diagnostics_policy_id",
            "topology_diagnostics_schema_id",
            "topology_proxy_semantics",
            "topology_non_promotion",
        ],
        "versioning_contract": {
            "schema_versioning_required": True,
            "policy_id_bump_on_semantic_change": True,
            "field_rename_requires_schema_bump": True,
        },
        "non_goals": [
            "Does not certify Level-C by itself.",
            "Does not assert formal basin birth counts.",
            "Does not upgrade Level-B verdict semantics.",
        ],
    }


def test_build_report_passes_for_scoping_honest_topology_policy(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload())
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    tp = _write_json(repo / "tp.json", _topology_policy_payload())
    out_dir = repo / "outputs" / "S27" / "v21-levelc-bridge-topology-transition-scope-2026-03-09-r1"

    payload = s9t.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        topology_policy_payload=json.loads(tp.read_text(encoding="utf-8")),
        topology_policy_path=tp,
        out_dir=out_dir,
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["section8_seal_precondition_hard_check_pass"] is True
    assert hard["output_root_separation_hard_check_pass"] is True
    assert payload["summary"]["topology_scoping_ready"] is True


def test_build_report_fails_when_topology_non_goals_are_incomplete(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload())
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    bad = _topology_policy_payload()
    bad["non_goals"] = ["Does not certify Level-C by itself."]
    tp = _write_json(repo / "tp.json", bad)
    out_dir = repo / "outputs" / "S27" / "v21-levelc-bridge-topology-transition-scope-2026-03-09-r1"

    payload = s9t.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        topology_policy_payload=json.loads(tp.read_text(encoding="utf-8")),
        topology_policy_path=tp,
        out_dir=out_dir,
    )
    assert payload["hard_checks"]["topology_non_goals_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_topology_surfaces_are_not_proxy_named(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload())
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    bad = _topology_policy_payload()
    bad["allowed_proxy_surfaces"] = [
        "support_topology_component_count_proxy",
        "support_topology_transition_event_count_proxy",
        "formal_basin_birth_count",
    ]
    tp = _write_json(repo / "tp.json", bad)
    out_dir = repo / "outputs" / "S27" / "v21-levelc-bridge-topology-transition-scope-2026-03-09-r1"

    payload = s9t.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        topology_policy_payload=json.loads(tp.read_text(encoding="utf-8")),
        topology_policy_path=tp,
        out_dir=out_dir,
    )
    assert payload["hard_checks"]["topology_proxy_surface_names_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
