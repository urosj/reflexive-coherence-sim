from __future__ import annotations

import json
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section9_followon_precondition as s39  # noqa: E402
import v21_cross_section_seal_gate as s40  # noqa: E402
import v21_paper20_integrity_freeze_check as s41  # noqa: E402
import v21_section42_e2e_consumer_replay as s42  # noqa: E402
import v21_final_determinism_audit as s43  # noqa: E402
import v21_paper21a_final_seal as s44  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def test_s39_pass_and_fail() -> None:
    s8 = {"schema_id": "v21_section8_seal_v1", "checklist": {"section8_open_item_count": 0}, "hard_checks": {"all_pass": True}}
    s8f = {
        "schema_id": "v21_section8_claim_lane_boundary_v1",
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False},
        "hard_checks": {"all_pass": True},
    }
    s9 = {
        "schema_id": "v21_section9_seal_v1",
        "checklist": {"section9_open_row_count": 0},
        "summary": {"bridge_scoping_only_not_claiming": True},
        "scope": {"lane": "explore_only"},
        "interpretation_scope": {"scope": "bridge_scoping_only", "non_promotion": True},
        "hard_checks": {"all_pass": True},
    }
    report = s39.build_report(section8_seal_payload=s8, section8_followon_payload=s8f, section9_seal_payload=s9)
    assert report["hard_checks"]["all_pass"] is True

    s9_bad = dict(s9)
    s9_bad["checklist"] = {"section9_open_row_count": 1}
    report_bad = s39.build_report(section8_seal_payload=s8, section8_followon_payload=s8f, section9_seal_payload=s9_bad)
    assert report_bad["hard_checks"]["all_pass"] is False


def test_s40_pass_and_fail(tmp_path: Path) -> None:
    checklist = tmp_path / "21A.md"
    checklist.write_text("## A\n- [x] one\n", encoding="utf-8")

    s8 = {
        "schema_id": "v21_section8_seal_v1",
        "scope": {
            "paper": "paper21",
            "section": "section8_claim_lane_boundary_seal",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
        },
        "hard_checks": {"all_pass": True},
    }
    s9f = {
        "schema_id": "v21_section9_followon_precondition_v1",
        "scope": {
            "paper": "paper21",
            "section": "section9_followon_precondition_gate",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
        },
        "hard_checks": {"all_pass": True},
    }
    s11 = {
        "schema_id": "v21_section11_closeout_snapshot_v1",
        "scope": {
            "paper": "paper21",
            "closeout_surface": "section11_priority_order_snapshot",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
        },
        "summary": {"global_unchecked_count": 0, "section11_unchecked_count": 0},
        "hard_checks": {"all_pass": True},
    }
    s8f = {
        "schema_id": "v21_section8_claim_lane_boundary_v1",
        "scope": {
            "paper": "paper21",
            "section": "section8_claim_lane_boundary_deferred",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
        },
        "hard_checks": {"all_pass": True},
    }

    report = s40.build_report(
        checklist_path=checklist,
        section8_seal_payload=s8,
        section9_followon_payload=s9f,
        section11_closeout_payload=s11,
        section8_followon_payload=s8f,
    )
    assert report["hard_checks"]["all_pass"] is True

    checklist.write_text("## A\n- [ ] one\n", encoding="utf-8")
    report_bad = s40.build_report(
        checklist_path=checklist,
        section8_seal_payload=s8,
        section9_followon_payload=s9f,
        section11_closeout_payload=s11,
        section8_followon_payload=s8f,
    )
    assert report_bad["hard_checks"]["all_pass"] is False

    checklist.write_text("## A\n- [x] one\n", encoding="utf-8")
    s8_bad = dict(s8)
    s8_bad["scope"] = dict(s8["scope"])
    s8_bad["scope"]["section"] = "wrong_section"
    report_scope_bad = s40.build_report(
        checklist_path=checklist,
        section8_seal_payload=s8_bad,
        section9_followon_payload=s9f,
        section11_closeout_payload=s11,
        section8_followon_payload=s8f,
    )
    assert report_scope_bad["hard_checks"]["all_pass"] is False


def test_s41_pass_and_fail(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    root = repo / "outputs" / "v20-a"
    f = root / "reports" / "x.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text('{"x":1}\n', encoding="utf-8")

    h = hashlib.sha256(f.read_bytes()).hexdigest()
    encoded = json.dumps([("reports/x.json", h)], separators=(",", ":")).encode("utf-8")
    tree = hashlib.sha256(encoded).hexdigest()

    lock = {
        "schema_id": "v21_paper20_canonical_roots_lock_v1",
        "policy_id": "v21_paper20_canonical_roots_lock_v1",
        "canonical_roots": [{"root": "outputs/v20-a", "tree_hash_sha256": f"sha256:{tree}", "file_count": 1}],
    }
    lock_path = _write_json(repo / "lock.json", lock)
    report = s41.build_report(repo_root=repo, lock_payload=lock, lock_path=lock_path)
    assert report["hard_checks"]["all_pass"] is True
    assert report["summary"]["noncanonical_v20_out_of_scope_count"] == 0

    f.write_text('{"x":2}\n', encoding="utf-8")
    report_bad = s41.build_report(repo_root=repo, lock_payload=lock, lock_path=lock_path)
    assert report_bad["hard_checks"]["all_pass"] is False

    lock_noncanonical = dict(lock)
    lock_noncanonical["canonical_roots"] = [{"root": "outputs/v21-a", "tree_hash_sha256": f"sha256:{tree}", "file_count": 1}]
    report_scope_bad = s41.build_report(repo_root=repo, lock_payload=lock_noncanonical, lock_path=lock_path)
    assert report_scope_bad["hard_checks"]["all_pass"] is False


def test_s42_pass_and_fail(tmp_path: Path) -> None:
    hook = tmp_path / "hook.jsonl"
    hook.write_text("{}\n", encoding="utf-8")

    s1 = {
        "schema_id": "v21_explore_compatibility_gate_v1",
        "inputs": {"hook_stream_paths": [str(hook)]},
        "cross_family_compare": {"cross_family_opt_in_effective": True, "cross_family_detected": True, "reference_family_set": ["v20", "v21"]},
        "scope_guard": "Compatibility/control-surface correctness only; not phenomenological equivalence to v19.",
        "intent": "Section-1 compatibility gate over proven v21 packet/report surfaces; validates contract compatibility and consumer readability only.",
        "packet_contract_checks": [{"sim_family": "v21", "spark_semantics": "proxy_instability", "split_semantics": "none"}],
        "hard_checks": {"all_pass": True},
    }
    s7 = {
        "schema_id": "v21_section7_consumer_compatibility_v1",
        "scope": {"lane": "explore_only", "compatibility_only_not_promotion": True},
        "interpretation_scope": {
            "non_promotion": True,
            "scope": "compatibility_control_surface_carryover_check",
            "level": "A",
        },
        "hard_checks": {"all_pass": True, "consumed_shape_contract_hard_check_pass": True},
    }
    report = s42.build_report(fresh_hook_stream=hook, section1_gate_payload=s1, section7_payload=s7)
    assert report["hard_checks"]["all_pass"] is True

    report_bad = s42.build_report(fresh_hook_stream=tmp_path / "other.jsonl", section1_gate_payload=s1, section7_payload=s7)
    assert report_bad["hard_checks"]["all_pass"] is False


def test_s43_pass_and_fail(tmp_path: Path) -> None:
    a = _write_json(tmp_path / "a.json", {"schema_id": "x", "generated_at_utc": "1", "v": 1})
    b = _write_json(tmp_path / "b.json", {"schema_id": "x", "generated_at_utc": "2", "v": 1})
    report = s43.build_report(
        repo_root=tmp_path,
        pair_rows=[("p", a, b)],
        volatile_keys={"generated_at_utc"},
        projection_id="v21_determinism_projection_v1",
    )
    assert report["hard_checks"]["all_pass"] is True

    c = _write_json(tmp_path / "c.json", {"schema_id": "x", "generated_at_utc": "3", "v": 2})
    report_bad = s43.build_report(
        repo_root=tmp_path,
        pair_rows=[("p", a, c)],
        volatile_keys={"generated_at_utc"},
        projection_id="v21_determinism_projection_v1",
    )
    assert report_bad["hard_checks"]["all_pass"] is False


def test_s44_pass_and_fail(tmp_path: Path) -> None:
    checklist = tmp_path / "21A.md"
    checklist.write_text("## **Initial Exit Criteria**\n- [x] a\n", encoding="utf-8")

    def ok(schema: str) -> dict:
        return {"schema_id": schema, "scope": {"lane": "explore_only", "claim_surface_change_allowed": False}, "hard_checks": {"all_pass": True}}

    report = s44.build_report(
        checklist_path=checklist,
        s40_payload=ok("v21_cross_section_seal_gate_v1"),
        s41_payload=ok("v21_paper20_integrity_freeze_check_v1"),
        s42_payload=ok("v21_section42_e2e_consumer_replay_v1"),
        s43_payload=ok("v21_final_determinism_audit_v1"),
        s8_payload=ok("v21_section8_seal_v1"),
        s9_payload=ok("v21_section9_seal_v1"),
        evidence_paths={"s40_report": "a", "s41_report": "b", "s42_report": "c", "s43_report": "d", "s8_seal_report": "e", "s9_seal_report": "f"},
    )
    assert report["hard_checks"]["all_pass"] is True
    assert report["summary"]["seal_mode"] == "acceptance_mapping_only"
    assert report["summary"]["paper21a_initial_wave_sealed"] is True

    checklist.write_text("## **Exit Guard (before declaring Paper-21A initial wave complete)**\n- [ ] a\n", encoding="utf-8")
    report_bad = s44.build_report(
        checklist_path=checklist,
        s40_payload=ok("v21_cross_section_seal_gate_v1"),
        s41_payload=ok("v21_paper20_integrity_freeze_check_v1"),
        s42_payload=ok("v21_section42_e2e_consumer_replay_v1"),
        s43_payload=ok("v21_final_determinism_audit_v1"),
        s8_payload=ok("v21_section8_seal_v1"),
        s9_payload=ok("v21_section9_seal_v1"),
        evidence_paths={"s40_report": "a", "s41_report": "b", "s42_report": "c", "s43_report": "d", "s8_seal_report": "e", "s9_seal_report": "f"},
    )
    assert report_bad["hard_checks"]["all_pass"] is False
