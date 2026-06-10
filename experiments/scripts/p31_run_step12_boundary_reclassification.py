#!/usr/bin/env python3
"""P31 Step 12: reclassify the Step 11 boundary.

Step 12 is analysis-only. It prevents Step 11 from being misread as a failed
voxel hypothesis and records the correct blocker: v4's Q_E lane was not a valid
Q_E-conservative substrate-comparison instrument.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP11_SUMMARY = ROOT / "outputs" / "p31" / "step11-bounded-dx-substrate-comparison-v1" / "summary.json"
OUT = ROOT / "outputs" / "p31" / "step12-boundary-reclassification-v1"


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    step11 = load_json(STEP11_SUMMARY)
    pair_classes = step11["pair_classes"]
    invalid_qe_pairs = [
        item
        for item in pair_classes
        if item["projection_mode"] == "q_e" and item["classification"] == "invalid_mass_or_parity_failure"
    ]
    metric_active_pairs = [
        item
        for item in pair_classes
        if item["projection_mode"] == "metric_mass"
        and item["classification"] == "adaptive_refinement_active_but_no_fixed_dx_limiter_signal"
    ]

    classification = "step12_boundary_reclassification_qe_integrator_contract_failure"
    summary = {
        "schema_id": "p31_step12_boundary_reclassification_summary",
        "status": "completed_analysis_only",
        "classification": classification,
        "source_step": str(STEP11_SUMMARY.relative_to(ROOT)),
        "corrected_interpretation": (
            "Step 11 did not falsify the adaptive voxel hypothesis. It falsified the current v4 "
            "Q_E-conservative v22_core lane as a valid substrate-comparison instrument."
        ),
        "primary_blocker": "q_e_clipping_nonconservation_blocks_voxel_substrate_claim",
        "secondary_observations": [
            "fixed_fine_equivalence_not_beaten",
            "authority_concentration_from_refinement",
            "projection_semantics_split_between_metric_mass_and_q_e",
        ],
        "promotion_status": "blocked",
        "not_promoted": [
            "fixed_dx_material_limiter_candidate",
            "adaptive_support_capacity_signal_with_QE_retention",
            "adaptive_support_capacity_signal_candidate",
        ],
        "valid_observation": (
            "v4 adaptive refinement carries active transport under v22_core-like dynamics, but the current "
            "Q_E lane is not conservative enough to support voxel-substrate claims."
        ),
        "evidence_counts": {
            "invalid_qe_pairs": len(invalid_qe_pairs),
            "metric_active_no_limiter_pairs": len(metric_active_pairs),
        },
        "next_steps": [
            "Step 12A - simulation-voxel-v5 Q_E-conservative transport",
            "Step 12B - Q_E conservation contract tests",
            "Step 12C - flux-limiter telemetry and stability boundary",
            "Step 12D - rerun bounded Step 11 with v5",
        ],
    }

    report = "\n".join(
        [
            "# P31 Step 12 - Step 11 Boundary Reclassification",
            "",
            "Classification:",
            "",
            "```text",
            classification,
            "```",
            "",
            "Corrected interpretation:",
            "",
            "```text",
            summary["corrected_interpretation"],
            "```",
            "",
            "Primary blocker:",
            "",
            "```text",
            summary["primary_blocker"],
            "```",
            "",
            "Secondary observations:",
            "",
            "```text",
            "\n".join(summary["secondary_observations"]),
            "```",
            "",
            "Claim rule:",
            "",
            "```text",
            "No fixed-dx substrate claim until the Q_E lane is genuinely conservative.",
            "```",
            "",
        ]
    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text(report, encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
