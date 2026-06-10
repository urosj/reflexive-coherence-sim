from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section4_semantic_naming_audit as s4  # noqa: E402


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_build_audit_passes_for_current_defaults() -> None:
    scan = [
        ROOT / "simulations" / "active" / "simulation-v21-cuda.py",
        ROOT / "experiments" / "scripts" / "v21_dt_collapse_routeb_evaluability.py",
        ROOT / "experiments" / "scripts" / "v21_dt_collapse_routeb_window_stability.py",
        ROOT / "experiments" / "scripts" / "v21_section7_consumer_compat.py",
    ]
    payload = s4.build_audit(repo_root=ROOT, scan_files=scan)
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["no_banned_claim_like_identifiers_hard_check_pass"] is True
    assert hard["bare_spark_identifier_decisions_complete_hard_check_pass"] is True
    assert hard["three_way_semantics_tokens_present_hard_check_pass"] is True
    assert hard["interpretation_scope_level_target_present_hard_check_pass"] is True
    assert payload["three_way_semantics_required_files_missing"] == []
    assert payload["three_way_semantics_optional_files"] == [
        "experiments/scripts/v21_section7_consumer_compat.py"
    ]


def test_build_audit_fails_on_banned_claim_identifier(tmp_path: Path) -> None:
    repo = tmp_path
    f = _write(repo / "x.py", '{"spark_event": 1}\n')
    payload = s4.build_audit(repo_root=repo, scan_files=[f])
    hard = payload["hard_checks"]
    assert hard["no_banned_claim_like_identifiers_hard_check_pass"] is False
    assert "spark_event" in payload["banned_identifier_hits"]


def test_build_audit_fails_on_unresolved_bare_spark_identifier(tmp_path: Path) -> None:
    repo = tmp_path
    f = _write(repo / "y.py", '{"spark_mystery_scale": 0.9}\n')
    payload = s4.build_audit(repo_root=repo, scan_files=[f])
    hard = payload["hard_checks"]
    assert hard["bare_spark_identifier_decisions_complete_hard_check_pass"] is False
    unresolved = [
        row["identifier"]
        for row in payload["bare_spark_identifier_decisions"]
        if row["decision"] == "unresolved"
    ]
    assert "spark_mystery_scale" in unresolved


def test_build_audit_fails_when_required_interpretation_scope_tokens_missing(tmp_path: Path) -> None:
    repo = tmp_path
    f = _write(
        repo / "experiments" / "scripts" / "v21_section7_consumer_compat.py",
        '{"schema_id": "v21_section7_consumer_compatibility_v1"}\n',
    )
    payload = s4.build_audit(repo_root=repo, scan_files=[f])
    hard = payload["hard_checks"]
    assert hard["interpretation_scope_level_target_present_hard_check_pass"] is False
    missing = payload["interpretation_scope_missing_files"]
    assert len(missing) == 1
    assert missing[0]["path"] == "experiments/scripts/v21_section7_consumer_compat.py"
    assert set(missing[0]["missing_tokens"]) == {"interpretation_scope", "level", "target"}


def test_build_audit_fails_when_required_three_way_tokens_missing(tmp_path: Path) -> None:
    repo = tmp_path
    f = _write(
        repo / "experiments" / "scripts" / "v21_dt_collapse_routeb_evaluability.py",
        '{"interpretation_scope": {"level": "A", "target": 1}}\n',
    )
    payload = s4.build_audit(repo_root=repo, scan_files=[f])
    hard = payload["hard_checks"]
    assert hard["three_way_semantics_tokens_present_hard_check_pass"] is False
    assert payload["three_way_semantics_required_files_missing"] == [
        "experiments/scripts/v21_dt_collapse_routeb_evaluability.py"
    ]
