from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section9_levelc_bridge_scope as s9  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _policy_payload() -> dict:
    return {
        "schema_id": "v21_level_c_bridge_min_evidence_v1",
        "policy_id": "v21_level_c_bridge_min_evidence_v1",
        "status": "scoping_only_not_claim_capable",
        "scope": {
            "paper": "paper21",
            "source_level": "level_b_effective_split_phenomenology",
            "target_level": "level_c_formal_spark_split",
            "non_promotion": True,
        },
        "required_evidence_families": [
            "formal_split_certification_logic_specified",
            "multi_packet_reproducibility_with_locked_thresholds",
            "topology_or_basin_count_transition_witness",
            "critical_point_or_equivalent_structural_witness",
            "independent_falsification_and_negative_controls",
        ],
        "minimum_packet_count": 3,
        "minimum_seed_count": 3,
        "required_output_root_pattern": "outputs/S*/v21-levelc-bridge-*",
        "forbidden_output_root_patterns": ["outputs/v21-*"],
    }


def test_build_report_passes_for_valid_scoping_policy(tmp_path: Path) -> None:
    policy = _write_json(tmp_path / "policy.json", _policy_payload())
    payload = s9.build_report(
        bridge_policy_payload=json.loads(policy.read_text(encoding="utf-8")),
        bridge_policy_path=policy,
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["required_evidence_families_complete_hard_check_pass"] is True
    assert hard["bridge_output_separation_pattern_hard_check_pass"] is True


def test_build_report_fails_when_missing_required_family(tmp_path: Path) -> None:
    bad = _policy_payload()
    bad["required_evidence_families"] = bad["required_evidence_families"][:-1]
    policy = _write_json(tmp_path / "policy.json", bad)
    payload = s9.build_report(
        bridge_policy_payload=json.loads(policy.read_text(encoding="utf-8")),
        bridge_policy_path=policy,
    )
    assert payload["hard_checks"]["required_evidence_families_complete_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
