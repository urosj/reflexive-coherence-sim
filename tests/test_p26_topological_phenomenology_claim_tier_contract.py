from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p26_topological_phenomenology_claim_tier_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_topological_phenomenology_claim_tier,
)


SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_topological_phenomenology_claim_tier_schema_v1.json"
MINIMUM_PATH = ROOT / "experiments" / "configs" / "p26_topological_phenomenology_claim_tier_minimum_v1.json"
CANONICAL_PATH = ROOT / "experiments" / "configs" / "p26_topological_phenomenology_claim_tier_canonical_spindle_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p26_topological_phenomenology_claim_tier_fixtures_validate() -> None:
    schema = _load_json(SCHEMA_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    for path in (MINIMUM_PATH, CANONICAL_PATH):
        assert validate_p26_topological_phenomenology_claim_tier(_load_json(path)) == []


def test_p26_topological_phenomenology_rejects_allowed_blocked_wording() -> None:
    fixture = _load_json(CANONICAL_PATH)
    fixture["allowed_claim_wording"].append("collapse occurred")
    errors = validate_p26_topological_phenomenology_claim_tier(fixture)
    assert any("allowed_claim_wording contains blocked phrase: collapse occurred" in err for err in errors)


def test_p26_topological_phenomenology_requires_all_predicates_for_support() -> None:
    fixture = _load_json(CANONICAL_PATH)
    fixture["topology_bearing_predicates"]["transition_window_present"] = "missing"
    errors = validate_p26_topological_phenomenology_claim_tier(fixture)
    assert any("supported_non_promoting requires topology_bearing_predicates.transition_window_present=pass" in err for err in errors)


def test_p26_topological_phenomenology_rejects_claim_readiness_boundary() -> None:
    fixture = _load_json(CANONICAL_PATH)
    fixture["paper25_boundary"]["claim_readiness_allowed"] = True
    errors = validate_p26_topological_phenomenology_claim_tier(fixture)
    assert any("claim_readiness_allowed must be false" in err for err in errors)


def test_p26_topological_phenomenology_rejects_missing_rich_runtime_diagnostics() -> None:
    fixture = _load_json(CANONICAL_PATH)
    fixture["lane_evidence"][0]["runtime_geometry_diagnostics_package_ref"] = (
        "experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_positive_v1.json"
    )
    errors = validate_p26_topological_phenomenology_claim_tier(fixture)
    assert any("must include rich_region_descriptor_proxies" in err for err in errors)


def test_p26_topological_phenomenology_rejects_promoting_e2e_status() -> None:
    fixture = _load_json(CANONICAL_PATH)
    fixture["lane_evidence"][0]["e2e_verification_status"] = "pass_claim_ready"
    errors = validate_p26_topological_phenomenology_claim_tier(fixture)
    assert any("e2e_verification_status must be pass_non_promoting" in err for err in errors)
