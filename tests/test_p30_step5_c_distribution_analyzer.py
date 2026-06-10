from __future__ import annotations

from experiments.scripts.p30_analyze_step5_c_distribution import collect_reports
from experiments.scripts.p30_coherence_ecology_report_contract import validate_p30_coherence_ecology_report


def test_step5_collects_contract_valid_d0_d3_reports() -> None:
    reports, skipped = collect_reports()

    assert reports, f"expected at least one Step 5 report, skipped={skipped[:3]}"

    report = reports[0]
    assert validate_p30_coherence_ecology_report(report) == []
    for rung in ("D0", "D1", "D2", "D3"):
        assert report["diagnostic_ladder_status"][rung]["status"] == "emitted"
        assert report["diagnostic_ladder_status"][rung]["evidence_refs"]
    for rung in ("D4", "D5", "D6", "D7"):
        assert report["diagnostic_ladder_status"][rung]["status"] == "unavailable"
        assert report["diagnostic_ladder_status"][rung]["reason_codes"]


def test_step5_reports_do_not_promote_survivability_or_learning() -> None:
    reports, _ = collect_reports()
    report = reports[0]

    assert report["claim_ceiling"] == "diagnostic_coherence_ecology_only"
    assert report["D5_landscape_survivability"]["status"] == "unavailable"
    assert "learning" in report["blocked_claims"]
    assert "candidate_geometric_learning" in report["blocked_claims"]
    assert "global_landscape_quality_ranking" in report["blocked_claims"]
