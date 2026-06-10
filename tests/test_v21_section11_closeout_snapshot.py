from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section11_closeout_snapshot as s11  # noqa: E402


def _write_text(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _payload(schema_id: str, all_pass: bool, *, extra_hard: dict | None = None, scope: dict | None = None) -> dict:
    hard = {"all_pass": all_pass}
    if extra_hard:
        hard.update(extra_hard)
    return {
        "schema_id": schema_id,
        "hard_checks": hard,
        "scope": scope or {"lane": "explore_only", "compatibility_only_not_promotion": True, "non_promotion": True},
    }


def test_build_report_passes_when_section11_and_preconditions_are_closed(tmp_path: Path) -> None:
    checklist = _write_text(
        tmp_path / "21A.md",
        "\n".join(
            [
                "# X",
                "## **11) Priority Order and Phaseable Delivery**",
                "- [x] schema drift and contractual type validation.",
                "- [x] full schema drift checks on consumed shapes.",
                "- [x] performance baseline smoke.",
                "## 12) Something else",
                "- [x] another row",
            ]
        )
        + "\n",
    )
    report = s11.build_report(
        checklist_path=checklist,
        section11_header="## **11) Priority Order and Phaseable Delivery**",
        section8_seal_payload=_payload("v21_section8_seal_v1", True, scope={"lane": "explore_only"}),
        section9_seal_payload=_payload("v21_section9_seal_v1", True, scope={"lane": "explore_only"}),
        section7_consumer_payload=_payload(
            "v21_section7_consumer_compatibility_v1",
            True,
            extra_hard={"consumed_shape_contract_hard_check_pass": True},
            scope={"compatibility_only_not_promotion": True},
        ),
        section11_performance_payload=_payload(
            "v21_section11_performance_baseline_smoke_v1",
            True,
            scope={"non_promotion": True},
        ),
    )
    assert report["hard_checks"]["all_pass"] is True
    assert report["summary"]["section11_unchecked_count"] == 0
    assert report["summary"]["global_unchecked_count"] == 0


def test_build_report_fails_when_section11_has_unchecked_row(tmp_path: Path) -> None:
    checklist = _write_text(
        tmp_path / "21A.md",
        "\n".join(
            [
                "## **11) Priority Order and Phaseable Delivery**",
                "- [x] schema drift and contractual type validation.",
                "- [ ] performance baseline smoke.",
            ]
        )
        + "\n",
    )
    report = s11.build_report(
        checklist_path=checklist,
        section11_header="## **11) Priority Order and Phaseable Delivery**",
        section8_seal_payload=_payload("v21_section8_seal_v1", True, scope={"lane": "explore_only"}),
        section9_seal_payload=_payload("v21_section9_seal_v1", True, scope={"lane": "explore_only"}),
        section7_consumer_payload=_payload(
            "v21_section7_consumer_compatibility_v1",
            True,
            extra_hard={"consumed_shape_contract_hard_check_pass": True},
            scope={"compatibility_only_not_promotion": True},
        ),
        section11_performance_payload=_payload(
            "v21_section11_performance_baseline_smoke_v1",
            True,
            scope={"non_promotion": True},
        ),
    )
    assert report["hard_checks"]["section11_checklist_all_checked_hard_check_pass"] is False
    assert report["hard_checks"]["all_pass"] is False
    assert "performance baseline smoke." in report["summary"]["section11_unchecked_labels"]


def test_build_report_fails_when_section11_performance_precondition_fails(tmp_path: Path) -> None:
    checklist = _write_text(
        tmp_path / "21A.md",
        "\n".join(
            [
                "## **11) Priority Order and Phaseable Delivery**",
                "- [x] schema drift and contractual type validation.",
                "- [x] performance baseline smoke.",
            ]
        )
        + "\n",
    )
    report = s11.build_report(
        checklist_path=checklist,
        section11_header="## **11) Priority Order and Phaseable Delivery**",
        section8_seal_payload=_payload("v21_section8_seal_v1", True, scope={"lane": "explore_only"}),
        section9_seal_payload=_payload("v21_section9_seal_v1", True, scope={"lane": "explore_only"}),
        section7_consumer_payload=_payload(
            "v21_section7_consumer_compatibility_v1",
            True,
            extra_hard={"consumed_shape_contract_hard_check_pass": True},
            scope={"compatibility_only_not_promotion": True},
        ),
        section11_performance_payload=_payload(
            "v21_section11_performance_baseline_smoke_v1",
            False,
            scope={"non_promotion": True},
        ),
    )
    assert report["hard_checks"]["section11_performance_precondition_hard_check_pass"] is False
    assert report["hard_checks"]["all_pass"] is False
