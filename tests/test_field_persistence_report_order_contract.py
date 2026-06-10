from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ORGANISM_SCORER = ROOT / "experiments" / "scripts" / "score_organism_persistence.py"


def test_organism_report_sections_follow_required_order() -> None:
    text = ORGANISM_SCORER.read_text(encoding="utf-8")
    i1 = text.find("## 1) Identity Persistence")
    i2 = text.find("## 2) Field Persistence")
    i3 = text.find("## 3) Failure Mode Classifier")
    i4 = text.find("## 4) Composite Decision")
    assert i1 != -1 and i2 != -1 and i3 != -1 and i4 != -1
    assert i1 < i2 < i3 < i4
