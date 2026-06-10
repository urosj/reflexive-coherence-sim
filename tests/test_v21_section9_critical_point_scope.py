from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section9_critical_point_scope as s9c  # noqa: E402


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


def _critical_policy_payload() -> dict:
    return {
        "schema_id": "v21_level_c_bridge_critical_point_scope_v1",
        "policy_id": "v21_level_c_bridge_critical_point_scope_v1",
        "status": "scoping_only_not_claim_capable",
        "scope": {"bridge_scoping_only": True, "non_promotion": True},
        "diagnostic_family_id": "critical_point_or_equivalent_structural_witness",
        "allowed_proxy_surfaces": [
            "critical_point_candidate_count_proxy",
            "critical_point_persistence_score_proxy",
            "critical_transition_indicator_proxy",
        ],
        "required_output_root_pattern": "outputs/S*/v21-levelc-bridge-*",
        "forbidden_output_root_patterns": [
            "outputs/v21-*",
            "outputs/S*/v21-section6-*",
            "outputs/S*/v21-gic-*",
        ],
        "required_report_metadata_fields": [
            "critical_point_diagnostics_policy_id",
            "critical_point_diagnostics_schema_id",
            "critical_point_proxy_semantics",
            "critical_point_non_promotion",
        ],
        "versioning_contract": {
            "schema_versioning_required": True,
            "policy_id_bump_on_semantic_change": True,
            "field_rename_requires_schema_bump": True,
        },
        "non_goals": [
            "Does not certify Level-C by itself.",
            "Does not certify true critical-point existence.",
            "Does not upgrade Level-B verdict semantics.",
        ],
    }


def test_build_report_passes_for_scoping_honest_critical_policy(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload())
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    cp = _write_json(repo / "cp.json", _critical_policy_payload())
    out_dir = repo / "outputs" / "S28" / "v21-levelc-bridge-critical-point-scope-2026-03-09-r1"

    payload = s9c.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        critical_policy_payload=json.loads(cp.read_text(encoding="utf-8")),
        critical_policy_path=cp,
        out_dir=out_dir,
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["section8_seal_precondition_hard_check_pass"] is True
    assert hard["output_root_not_forbidden_hard_check_pass"] is True
    assert payload["summary"]["critical_scoping_ready"] is True


def test_build_report_fails_when_proxy_naming_is_not_strict(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload())
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    bad = _critical_policy_payload()
    bad["allowed_proxy_surfaces"] = [
        "critical_point_candidate_count_proxy",
        "critical_transition_indicator_proxy",
        "equivalent_structural_witness_proxy",
    ]
    cp = _write_json(repo / "cp.json", bad)
    out_dir = repo / "outputs" / "S28" / "v21-levelc-bridge-critical-point-scope-2026-03-09-r1"

    payload = s9c.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        critical_policy_payload=json.loads(cp.read_text(encoding="utf-8")),
        critical_policy_path=cp,
        out_dir=out_dir,
    )
    assert payload["hard_checks"]["critical_proxy_surface_names_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_forbidden_patterns_drift(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload())
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    bad = _critical_policy_payload()
    bad["forbidden_output_root_patterns"] = ["outputs/v21-*", "outputs/S*/v21-section6-*"]
    cp = _write_json(repo / "cp.json", bad)
    out_dir = repo / "outputs" / "S28" / "v21-levelc-bridge-critical-point-scope-2026-03-09-r1"

    payload = s9c.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        critical_policy_payload=json.loads(cp.read_text(encoding="utf-8")),
        critical_policy_path=cp,
        out_dir=out_dir,
    )
    assert payload["hard_checks"]["critical_forbidden_output_patterns_lock_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_markdown_contains_explicit_non_goals_section(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    s8 = _write_json(repo / "s8.json", _section8_seal_payload())
    s9 = _write_json(repo / "s9.json", _section9_scope_payload())
    bp = _write_json(repo / "bp.json", _bridge_policy_payload())
    cp = _write_json(repo / "cp.json", _critical_policy_payload())
    out_dir = repo / "outputs" / "S28" / "v21-levelc-bridge-critical-point-scope-2026-03-09-r1"

    payload = s9c.build_report(
        repo_root=repo,
        section8_seal_payload=json.loads(s8.read_text(encoding="utf-8")),
        section8_seal_report_path=s8,
        section9_scope_payload=json.loads(s9.read_text(encoding="utf-8")),
        section9_scope_report_path=s9,
        bridge_policy_payload=json.loads(bp.read_text(encoding="utf-8")),
        bridge_policy_path=bp,
        critical_policy_payload=json.loads(cp.read_text(encoding="utf-8")),
        critical_policy_path=cp,
        out_dir=out_dir,
    )
    md = s9c._build_markdown(payload)
    assert "## Non-Goals (Scoping Only)" in md
    assert "Does not certify true critical-point existence." in md
