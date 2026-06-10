from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section8_seal as s8s  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_text(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _template_payload(schema_id: str) -> dict:
    return {
        "schema_id": schema_id,
        "template_status": "inactive_template_only",
        "scope": {
            "paper": "paper21",
            "lane": "claim_lane_template",
            "activation_allowed": False,
        },
    }


def _build_context(tmp_path: Path) -> dict[str, Path]:
    repo = tmp_path / "repo"
    gate_r1 = _write_json(
        repo / "outputs" / "s8-r1.json",
        {"schema_id": "v21_section8_claim_lane_boundary_v1", "generated_at_utc": "t1", "hard_checks": {"all_pass": True}},
    )
    gate_r2 = _write_json(
        repo / "outputs" / "s8-r2.json",
        {"schema_id": "v21_section8_claim_lane_boundary_v1", "generated_at_utc": "t2", "hard_checks": {"all_pass": True}},
    )
    base = repo / "experiments" / "policies" / "v21" / "claim_lane_templates"
    policy = _write_json(base / "policy.json", _template_payload("v21_claim_policy_ids_template_v1"))
    thresholds = _write_json(base / "thresholds.json", _template_payload("v21_claim_threshold_bundle_template_v1"))
    calib = _write_json(base / "calib.json", _template_payload("v21_claim_calibration_bundle_template_v1"))
    lineage = _write_json(base / "lineage.json", _template_payload("v21_claim_lineage_freeze_template_v1"))
    nightly = _write_json(base / "nightly.json", _template_payload("v21_claim_nightly_golden_mapping_template_v1"))
    campaign = _write_json(base / "campaign.json", _template_payload("v21_claim_campaign_validation_path_template_v1"))
    index = _write_json(
        base / "index.json",
        {
            "schema_id": "v21_claim_lane_template_index_v1",
            "template_status": "inactive_template_only",
            "scope": {"paper": "paper21", "lane": "claim_lane_template", "activation_allowed": False},
            "artifact_templates": {
                "policy_ids": policy.relative_to(repo).as_posix(),
                "threshold_bundle": thresholds.relative_to(repo).as_posix(),
                "calibration_bundle": calib.relative_to(repo).as_posix(),
                "lineage_freeze": lineage.relative_to(repo).as_posix(),
                "nightly_golden_mapping": nightly.relative_to(repo).as_posix(),
                "campaign_validation_path": campaign.relative_to(repo).as_posix(),
            },
        },
    )
    checklist = _write_text(
        repo / "experiments" / "papers" / "21A.md",
        "\n".join(
            [
                "## **8) Claim-Lane Boundary (Deliberately Deferred)**",
                "- [x] a",
                "- [x] b",
                "## **9) Optional Level-C Bridge Work (Later, Separate Wave)**",
            ]
        )
        + "\n",
    )
    return {
        "repo": repo,
        "gate_r1": gate_r1,
        "gate_r2": gate_r2,
        "index": index,
        "checklist": checklist,
    }


def test_build_report_passes_when_section8_is_fully_sealed(tmp_path: Path) -> None:
    ctx = _build_context(tmp_path)
    payload = s8s.build_report(
        repo_root=ctx["repo"],
        section8_gate_report_path=ctx["gate_r1"],
        section8_gate_report_rerun_path=ctx["gate_r2"],
        claim_template_index_path=ctx["index"],
        checklist_path=ctx["checklist"],
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["section8_checklist_fully_checked_hard_check_pass"] is True
    assert hard["claim_template_files_inactive_hard_check_pass"] is True


def test_build_report_fails_when_section8_checklist_has_open_item(tmp_path: Path) -> None:
    ctx = _build_context(tmp_path)
    ctx["checklist"].write_text(
        "\n".join(
            [
                "## **8) Claim-Lane Boundary (Deliberately Deferred)**",
                "- [x] a",
                "- [ ] still open",
                "## **9) Optional Level-C Bridge Work (Later, Separate Wave)**",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    payload = s8s.build_report(
        repo_root=ctx["repo"],
        section8_gate_report_path=ctx["gate_r1"],
        section8_gate_report_rerun_path=ctx["gate_r2"],
        claim_template_index_path=ctx["index"],
        checklist_path=ctx["checklist"],
    )
    assert payload["hard_checks"]["section8_checklist_fully_checked_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
