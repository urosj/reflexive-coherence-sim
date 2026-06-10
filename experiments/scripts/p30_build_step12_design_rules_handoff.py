#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP11 = ROOT / "outputs/p30/step11-landscape-survivability-scorecard-v1/p30_step11_landscape_survivability_scorecard.json"
OUT_DIR = ROOT / "outputs/p30/step12-design-rules-and-handoff-v1"
SUMMARY_JSON = OUT_DIR / "p30_step12_design_rules_and_handoff.json"
SUMMARY_MD = OUT_DIR / "p30_step12_design_rules_and_handoff.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step12_design_rules_and_handoff_v1.json"
HANDOFF_MD = ROOT / "experiments/papers/30-Handoff.md"


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _candidate(scorecard: dict[str, Any], candidate_id: str) -> dict[str, Any]:
    for candidate in scorecard["candidates"]:
        if candidate["candidate_id"] == candidate_id:
            return candidate
    raise KeyError(candidate_id)


def build_summary() -> dict[str, Any]:
    scorecard = _load_json(STEP11)
    selected = _candidate(scorecard, "selected_baffle_bg0p25_ratio0p10")
    high_bg = _candidate(scorecard, "high_background_bg0p45_ratio0p10")
    pressure = _candidate(scorecard, "current_p29_pressure_branch")
    reservoir = _candidate(scorecard, "reservoir_buffered_basin")

    return {
        "schema_name": "P30Step12DesignRulesAndHandoff",
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": "current_boundary_handoff_continue_P30_design_loop",
        "source_refs": [str(STEP11.relative_to(ROOT))],
        "current_boundary": {
            "existing_artifacts_sufficient_for_interim_design_rules": True,
            "existing_artifacts_sufficient_for_p29_readiness": False,
            "same_mask_positive_reinforcement_found": False,
            "p30_complete": False,
            "reason": (
                "No tested configuration has shown same-mask retained scaffold support, "
                "local/null specificity, and positive reinforcement/aftereffect readiness together."
            ),
        },
        "design_rules": {
            "retention_rules": [
                "Do not start future P29-style tests from empty-grid assumptions by default.",
                "Treat selected_baffle_bg0p25_ratio0p10 as a calibration anchor because it retains positive contrast across tested envelopes.",
                "Do not equate positive target retention with retained scaffold support; migration/spill lanes remain blockers.",
            ],
            "basin_and_pocket_rules": [
                "Separate authored-mask support from evolved pocket support.",
                "A pocket can be behaviorally meaningful without proving same-mask survivability.",
                "If coherence concentrates into a smaller pocket, same-mask P29 claims remain blocked unless the pocket is redefined and null-tested as the target.",
            ],
            "mask_definition_rules": [
                "Record whether a mask is source-defined, evolved-pocket, same-area authored subregion, shifted/local null, or active null.",
                "Same-mask claims require the authored mask to remain the relevant coherence carrier, not only a source label.",
                "Fingerprint-compatible or evolved subregions must not be silently treated as the original authored mask.",
            ],
            "null_selection_rules": [
                "Active-null-positive evidence is necessary context but cannot override shifted/local-null blockers.",
                "Local nulls must be audited for support-regime comparability before G3/G4-style promotion.",
                "A null that is stronger than the target is not a nuisance; it is evidence that the support ecology is not yet target-specific.",
            ],
            "envelope_selection_rules": [
                "Declare the runtime envelope before using a target/null pair.",
                "Do not collapse E1/E2 adaptive-i3 behavior with E0/E3/E4 fixed or slow-adaptive behavior.",
                "Use high_background_bg0p45_ratio0p10 only as an envelope-conditioned comparator.",
            ],
            "cadence_resolution_rules": [
                "Use 120-step runs only as screens; 600-step windows are needed for survivability interpretation.",
                "Do not transfer operating ranges across resolution by local ratio or total mass alone.",
                "Record resolution, total mass, mask support size, foreground delta, and background level for every candidate.",
            ],
            "p29_readiness_rules": [
                "A P29 substrate must show same-mask retained scaffold support or explicitly redefine the target to a pocket and re-run null controls.",
                "A P29 substrate must pass local/null support-regime specificity before aftereffect/reinforcement interpretation.",
                "No current tested configuration is P29-ready.",
            ],
            "operating_regime_calibration_rules": [
                "Never choose by local foreground/background ratio alone.",
                "Never choose by total mass alone.",
                "Never choose by target retention or contrast alone.",
                "Require lane audit and envelope check before promotion.",
            ],
        },
        "candidate_disposition": {
            "selected_baffle_bg0p25_ratio0p10": {
                "status": selected["candidate_status"],
                "allowed_use": "calibration_anchor_only",
                "blocked_use": "same_mask_positive_reinforcement_or_p29_readiness",
                "same_mask_interpretation": (
                    "The same authored mask retains elevated coherence often enough to calibrate, "
                    "but does not consistently remain the uniquely relevant coherence carrier."
                ),
                "metrics": selected["metrics"],
            },
            "high_background_bg0p45_ratio0p10": {
                "status": high_bg["candidate_status"],
                "allowed_use": "envelope_conditioned_comparator_only",
                "blocked_use": "universal_suppression_or_global_background_rule",
                "metrics": high_bg["metrics"],
            },
            "current_p29_pressure_branch": {
                "status": pressure["candidate_status"],
                "allowed_use": "diagnostic_warning_case",
                "blocked_use": "p29_ready_substrate",
                "metrics": pressure["metrics"],
            },
            "reservoir_buffered_basin": {
                "status": reservoir["candidate_status"],
                "allowed_use": "leading_next_design_prior",
                "blocked_use": "pde_evidence_until_constructed_and_calibrated",
                "metrics": reservoir["metrics"],
            },
        },
        "next_design_loop": {
            "outcome": "continue_P30_design_loop",
            "next_primary_target": "reservoir_buffered_basin_pde_translation",
            "required_next_checks": [
                "construct PDE reservoir/buffered-basin landscape or mask family",
                "run operating-regime calibration around the selected-baffle prior, adjusted for mask support size",
                "audit target, reservoir, spill, pocket, shifted/local null, and active-null lanes",
                "run E0/E1/E2/E3/E4 envelope screen before P29 use",
                "only then decide whether a P29 aftereffect branch is allowed",
            ],
            "optional_parallel_track": [
                "use selected_baffle_bg0p25_ratio0p10 as a calibration control in new runs",
                "use high_background_bg0p45_ratio0p10 as an envelope-conditioned comparator",
            ],
        },
        "claim_boundary": {
            "no_learning_claim": True,
            "no_aftereffect_claim": True,
            "no_p29_readiness_claim": True,
            "no_p30_closeout": True,
            "no_global_landscape_quality_scalar": True,
            "pygrc_motifs_are_design_priors_only": True,
        },
    }


def _rules_block(summary: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    for group, rules in summary["design_rules"].items():
        lines.extend([f"### {group}", ""])
        for rule in rules:
            lines.append(f"- {rule}")
        lines.append("")
    return lines


def write_markdown(summary: dict[str, Any], path: Path) -> None:
    boundary = summary["current_boundary"]
    disposition = summary["candidate_disposition"]
    next_loop = summary["next_design_loop"]
    lines = [
        "# P30 Step 12 - Design Rules and Current-Boundary Handoff",
        "",
        f"Date: {summary['generated_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Current Boundary",
        "",
        "```text",
        f"existing_artifacts_sufficient_for_interim_design_rules: {boundary['existing_artifacts_sufficient_for_interim_design_rules']}",
        f"existing_artifacts_sufficient_for_p29_readiness: {boundary['existing_artifacts_sufficient_for_p29_readiness']}",
        f"same_mask_positive_reinforcement_found: {boundary['same_mask_positive_reinforcement_found']}",
        f"p30_complete: {boundary['p30_complete']}",
        "```",
        "",
        boundary["reason"],
        "",
        "## Candidate Disposition",
        "",
        "| candidate | allowed use | blocked use |",
        "|---|---|---|",
    ]
    for candidate_id, item in disposition.items():
        lines.append(f"| {candidate_id} | {item['allowed_use']} | {item['blocked_use']} |")
    lines.extend(["", "## Design Rules", ""])
    lines.extend(_rules_block(summary))
    lines.extend(
        [
            "## Next P30 Design Loop",
            "",
            "```text",
            f"outcome: {next_loop['outcome']}",
            f"next_primary_target: {next_loop['next_primary_target']}",
            "```",
            "",
            "Required next checks:",
            "",
        ]
    )
    for check in next_loop["required_next_checks"]:
        lines.append(f"- {check}")
    lines.extend(
        [
            "",
            "Optional parallel track:",
            "",
        ]
    )
    for check in next_loop["optional_parallel_track"]:
        lines.append(f"- {check}")
    lines.extend(
        [
            "",
            "## Claim Boundary",
            "",
            "```text",
            "No learning claim.",
            "No aftereffect claim.",
            "No P29-readiness claim.",
            "No Paper-30 closeout.",
            "No global landscape-quality scalar.",
            "PyGRC motifs remain design priors only.",
            "```",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = build_summary()
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(summary, SUMMARY_MD)
    write_markdown(summary, HANDOFF_MD)
    print(SUMMARY_MD)
    print(SUMMARY_JSON)
    print(SUMMARY_CONFIG)
    print(HANDOFF_MD)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
