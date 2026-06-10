#!/usr/bin/env python3
"""Build Paper 30 Step 4 report-contract summary."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from p30_coherence_ecology_report_contract import (
    BLOCKED_CLAIMS,
    D_KEYS,
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p30_coherence_ecology_report,
)


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "experiments/schemas/p30_coherence_ecology_report_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments/fixtures/p30_coherence_ecology_report_fixture_v1.json"
OUT_DIR = ROOT / "outputs/p30/step4-report-contract-v1"
CONFIG_OUT = ROOT / "experiments/configs/p30_step4_report_contract_summary_v1.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_md(payload: dict, path: Path) -> None:
    lines = [
        "# P30 Step 4 - Report Contract Summary",
        "",
        f"Date: {payload['created_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        payload["verdict"],
        "```",
        "",
        "## Contract",
        "",
        f"- schema: `{payload['schema_ref']}`",
        f"- fixture: `{payload['fixture_ref']}`",
        f"- validator: `{payload['validator_ref']}`",
        f"- tests: `{payload['test_ref']}`",
        "",
        "## D-Rungs",
        "",
        "```text",
        *payload["d_rungs"],
        "```",
        "",
        "## Required Blocked Claims",
        "",
        "```text",
        *payload["required_blocked_claims"],
        "```",
        "",
        "## Boundary",
        "",
        "```text",
        "The contract can represent D0/D1-only partial reports.",
        "Unavailable/blocked evidence is first-class.",
        "D5 survivability cannot emit from target retention or contrast alone.",
        "D4 cannot emit while target/null relation remains unresolved.",
        "No learning, aftereffect, or global landscape-quality claim is permitted.",
        "```",
        "",
    ]
    path.write_text("\n".join(lines))


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_OUT.parent.mkdir(parents=True, exist_ok=True)
    schema = load_json(SCHEMA_PATH)
    fixture = load_json(FIXTURE_PATH)
    errors = validate_p30_coherence_ecology_report(fixture)
    payload = {
        "schema_name": "p30_step4_report_contract_summary",
        "schema_version": 1,
        "paper_id": "P30",
        "step": "Step 4 - Define Report Contract",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "verdict": "p30_report_contract_locked",
        "schema_id": schema.get("schema_id"),
        "schema_version_declared": schema.get("schema_version"),
        "schema_id_matches_contract": schema.get("schema_id") == SCHEMA_ID,
        "schema_version_matches_contract": schema.get("schema_version") == SCHEMA_VERSION,
        "fixture_validation_errors": errors,
        "fixture_valid": not errors,
        "schema_ref": "experiments/schemas/p30_coherence_ecology_report_schema_v1.json",
        "fixture_ref": "experiments/fixtures/p30_coherence_ecology_report_fixture_v1.json",
        "validator_ref": "experiments/scripts/p30_coherence_ecology_report_contract.py",
        "test_ref": "tests/test_p30_coherence_ecology_report_schema.py",
        "d_rungs": list(D_KEYS),
        "required_blocked_claims": sorted(BLOCKED_CLAIMS),
        "claim_boundary": [
            "contract only",
            "no analyzer evidence emitted",
            "no learning claim",
            "no aftereffect claim",
            "no global landscape quality ranking",
        ],
    }
    text = json.dumps(payload, indent=2, sort_keys=True)
    (OUT_DIR / "p30_step4_report_contract_summary.json").write_text(text)
    CONFIG_OUT.write_text(text)
    write_md(payload, OUT_DIR / "p30_step4_report_contract_summary.md")
    print(OUT_DIR / "p30_step4_report_contract_summary.md")
    print(OUT_DIR / "p30_step4_report_contract_summary.json")
    print(CONFIG_OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
