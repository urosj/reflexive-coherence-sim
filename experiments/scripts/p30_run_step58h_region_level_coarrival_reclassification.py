#!/usr/bin/env python3
"""P30 Step 58H: reclassify spatial co-arrival as region-level context."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCE_58G_SUMMARY = (
    ROOT
    / "outputs/p30/step58g-spatial-synchronized-coarrival-audit-v1"
    / "p30_step58g_spatial_synchronized_coarrival_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step58h-region-level-coarrival-reclassification-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58h_region_level_coarrival_reclassification_summary_v1.json"


INTRO = """\
Step 58H reclassifies the 58G result.

58G did not show that positive references share a cellwise spatial co-arrival
signature. The surplus row was actually unique in the opposite direction: low
mass-weighted/noncollapse overlap in the inner band, while still satisfying
the scalar synchronized-co-arrival condition.

That changes the interpretation. The retained object is not:

  material cells and non-collapsing J cells are the same cells.

It is closer to:

  the local support band contains enough material,
  while the band-level vector context does not collapse.

In other words, robustness may require region-level complementarity rather
than cellwise co-location. The material-bearing cells can be embedded in a
broader support context whose unweighted field phase supplies the condition.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reclassify P30 Step 58G spatial co-arrival evidence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58g-summary", type=Path, default=SOURCE_58G_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58h_region_level_coarrival_reclassification")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _metric_names(rows: list[dict[str, Any]]) -> list[str]:
    return [str(row.get("metric")) for row in rows]


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58g = _load_json(args.source_58g_summary)
    p58g = source_58g.get("post_result_classification") or {}
    spatial_separators = p58g.get("spatial_separators") or []
    surplus_unique_spatial = p58g.get("surplus_unique_spatial") or []
    surplus_lt = [
        row
        for row in surplus_unique_spatial
        if str(row.get("surplus_unique", "")).startswith("surplus_lt")
    ]
    if not spatial_separators and surplus_lt:
        overall_class = "region_level_coarrival_without_cellwise_colocalization"
        verdict = "step58h_region_level_coarrival_without_cellwise_colocalization_non_promoting"
    else:
        overall_class = "spatial_reclassification_unresolved"
        verdict = "step58h_spatial_reclassification_unresolved_non_promoting"

    checks = {
        "source_58g_expected_class": p58g.get("overall_class")
        == "spatial_coarrival_separates_surplus_reference_only",
        "no_positive_reference_spatial_separator": len(spatial_separators) == 0,
        "surplus_unique_spatial_present": len(surplus_unique_spatial) > 0,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step58HRegionLevelCoarrivalReclassificationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "source_58g_class": p58g.get("overall_class"),
            "positive_reference_spatial_separator_count": len(spatial_separators),
            "surplus_unique_spatial_metrics": _metric_names(surplus_unique_spatial),
            "surplus_low_spatial_metrics": _metric_names(surplus_lt),
            "retained_object": {
                "name": "region_level_complementary_coarrival",
                "not_this": "cellwise_material_j_colocalization",
                "working_definition": (
                    "Material is available in the local support band while the wider band-level J context "
                    "remains non-collapsing; the material-bearing cells need not themselves carry the "
                    "noncollapse signal."
                ),
                "why_it_matters": (
                    "This preserves the emergence-condition framing while avoiding a false spatial "
                    "promotion. The condition may be a relation between subregions of the support surface, "
                    "not a pointwise overlap property."
                ),
            },
            "interpretation": (
                "58H blocks the tempting but unsupported reading that robustness requires material/J "
                "co-location at the cell level. The surplus reference passed the scalar co-arrival condition "
                "while being uniquely low on several mass-weighted noncollapse metrics. The next useful audit "
                "is therefore complementary subregions: does ambient or low-material support carry the "
                "band-level J context around the material-bearing cells?"
            ),
            "next_step": {
                "step_id": "58I",
                "title": "Complementary Subregion Context Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Split the local support band into material-bearing and ambient/low-material subregions "
                    "and test whether positives are explained by complementary context rather than cellwise "
                    "co-location."
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_58g_summary": _rel(args.source_58g_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58H - Region-Level Co-Arrival Reclassification",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Positive-reference spatial separators: {len(spatial_separators)}",
                f"- Surplus-only spatial metrics: {len(surplus_unique_spatial)}",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58I",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
