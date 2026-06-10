#!/usr/bin/env python3
"""P30 Step 59J: define one material-preserving balance-context candidate."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any
import re


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCE_59I_SUMMARY = (
    ROOT
    / "outputs/p30/step59i-material-supply-preserving-balance-design-v1"
    / "p30_step59i_material_supply_preserving_balance_design_summary.json"
)
SOURCE_59C_SUMMARY = (
    ROOT
    / "outputs/p30/step59c-balance-failure-mode-decomposition-v1"
    / "p30_step59c_balance_failure_mode_decomposition_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59j-material-preserving-balance-context-candidate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59j_material_preserving_balance_context_candidate_summary_v1.json"


INTRO = """\
Step 59J defines the first concrete candidate after the withdrawn-lip
classification.

59F/59G showed that moving shoulder material into an interface lip produces a
balance-context surface but drains the material side of the relation. 59I
therefore blocked a lip-dose sweep and required the next candidate to preserve
material supply while adding balance context.

59J keeps that boundary strict. The candidate is not a larger support mask and
not another shoulder-transfer fraction:

  preserve the 53F/53P material anchor,
  add the same small lip-context mass scale used by 59F,
  fund that context from a far ambient reservoir,
  leave the material core and shoulder untouched.

This tests the missing function, not the failed surface: can balance context
be introduced without paying for it by weakening material supply?
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 59J material-preserving balance-context candidate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59i-summary", type=Path, default=SOURCE_59I_SUMMARY)
    parser.add_argument("--source-59c-summary", type=Path, default=SOURCE_59C_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59j_material_preserving_balance_context_candidate")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rows_by_component(source_59c: dict[str, Any], component_class: str) -> list[dict[str, Any]]:
    rows = ((source_59c.get("post_result_classification") or {}).get("mode_rows") or [])
    return [row for row in rows if row.get("component_class") == component_class]


def _seed(row: dict[str, Any]) -> int:
    if row.get("seed") is not None:
        return int(row["seed"])
    match = re.search(r"seed(\d+)", str(row.get("row_id") or ""))
    if not match:
        raise ValueError(f"Cannot infer seed from row: {row.get('row_id')}")
    return int(match.group(1))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59i = _load_json(args.source_59i_summary)
    source_59c = _load_json(args.source_59c_summary)
    p59i = source_59i.get("post_result_classification") or {}
    p59c = source_59c.get("post_result_classification") or {}
    material_without_balance = _rows_by_component(source_59c, "material_without_balance")
    balance_without_material = _rows_by_component(source_59c, "balance_without_material")
    positives = _rows_by_component(source_59c, "material_plus_balance_positive")
    candidate_seeds = [
        _seed(row)
        for row in material_without_balance
        if row.get("family") == "53P_pre_domain_near_carrier_availability"
    ]
    sentinel_seed = 2747
    if sentinel_seed not in candidate_seeds:
        candidate_seeds.append(sentinel_seed)
    candidate_seeds = sorted(candidate_seeds)

    candidate_id = "59J_external_funded_context_lip_on_material_anchor"
    overall_class = "material_preserving_balance_context_candidate_defined_not_run"
    verdict = "step59j_material_preserving_balance_context_candidate_defined_not_run_non_promoting"
    checks = {
        "source_59i_expected_class": p59i.get("overall_class")
        == "material_supply_preserving_balance_design_defined_not_run",
        "source_59c_expected_class": p59c.get("overall_class")
        == "balance_margin_requires_coupled_material_and_balance",
        "material_without_balance_anchor_rows_present": len(material_without_balance) >= 2,
        "balance_without_material_controls_present": len(balance_without_material) >= 2,
        "positive_reference_rows_present": len(positives) >= 2,
        "analysis_only_design": True,
    }

    candidate = {
        "candidate_id": candidate_id,
        "candidate_title": "External-Funded Context Lip on Material Anchor",
        "candidate_status": "specified_not_run",
        "starting_anchor": {
            "geometry_family": "53F_baseline_exact_c0_ring6_cap30",
            "material_anchor_rows": [
                {
                    "row_id": row.get("row_id"),
                    "seed": _seed(row),
                    "mass85": float(row.get("mass85")),
                    "balance_margin": float(row.get("band_dj_margin_to_positive_envelope")),
                    "route_class": row.get("route_class"),
                }
                for row in material_without_balance
                if row.get("family") == "53P_pre_domain_near_carrier_availability"
            ],
            "sentinel_control_seed": sentinel_seed,
            "reason": (
                "53P contains material-available rows that miss balance. This is the right anchor because "
                "the missing function is balance context, not more material."
            ),
        },
        "geometry_operation": {
            "base_c0": "53F baseline exact C0 source field",
            "material_supply_region": "53F union/core/shoulder masks preserved unchanged",
            "balance_context_region": "thin interface lip around the 53F union mask",
            "balance_context_lip_radius": 4,
            "funding_region": "far ambient reservoir annulus around the same union mask",
            "funding_region_definition_for_implementation": "dilate(union, 60) & ~dilate(union, 40)",
            "excluded_from_funding": [
                "core material mask",
                "shoulder material mask",
                "union material-supply mask",
                "inner near-carrier band",
            ],
            "mass_policy": "mass_neutral_external_funding_no_total_support_increase",
            "context_mass_scale": "same as 59F: 0.10 * baseline shoulder component mass",
            "reason": (
                "Keep the context amount fixed from the failed withdrawn-lip test and change only the funding "
                "source, so the next run tests material preservation rather than lip dose."
            ),
        },
        "future_cuda_contract": {
            "step_id": "59K",
            "title": "External-Funded Context Lip CUDA Gate",
            "mode": "bounded_cuda_single_candidate",
            "seeds": candidate_seeds,
            "row_count": len(candidate_seeds),
            "expected_controls": {
                "material_without_balance_baseline": [
                    row.get("row_id")
                    for row in material_without_balance
                    if row.get("family") == "53P_pre_domain_near_carrier_availability"
                ],
                "balance_without_material_controls": [
                    row.get("row_id")
                    for row in balance_without_material
                    if row.get("family") in {
                        "55J_interface_capture_lip_mass_preserving",
                        "54S_inner_near_capture_availability",
                    }
                ],
                "positive_references": [row.get("row_id") for row in positives],
            },
            "classification_after_run": [
                "material supply preserved?",
                "balance margin nonnegative?",
                "post90 material recovery?",
                "route class observed, not forced",
                "comparison to 53P material-only rows and 59F balance-only rows",
            ],
            "promotion_gate": "none; diagnostic/naturalization-boundary evidence only",
        },
        "blocked_interpretations": [
            "support generator promoted",
            "naturalization",
            "abundance",
            "identity",
            "learning",
            "support mass increase",
            "lip dose optimization",
            "single-route optimization",
        ],
    }

    result = {
        "schema_name": "P30Step59JMaterialPreservingBalanceContextCandidateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_candidate_design",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "candidate": candidate,
            "interpretation": (
                "59J defines a candidate that changes the funding source, not the balance-context dose. "
                "This preserves the Step 59 method: use the lip family as a balance control, start from "
                "material-available rows, and ask whether balance context can be added without draining "
                "the material floor."
            ),
            "next_step": {
                "step_id": "59K",
                "title": "External-Funded Context Lip CUDA Gate",
                "mode": "bounded_cuda_single_candidate",
                "purpose": (
                    "Implement and run the single 59J candidate, then classify it against the Step 59 "
                    "material/balance ladder. Do not expand to a parameter sweep unless the class appears."
                ),
            },
            "not_claimed": candidate["blocked_interpretations"],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_59i_summary": _rel(args.source_59i_summary),
            "source_59c_summary": _rel(args.source_59c_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59J - Material-Preserving Balance Context Candidate",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Candidate",
                "",
                f"- Candidate id: `{candidate_id}`",
                "- Anchor: 53P material-without-balance rows on the 53F baseline geometry.",
                "- Operation: add a thin context lip while funding it from a far ambient reservoir.",
                "- CUDA: not run in this step.",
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
                "candidate_id": candidate_id,
                "future_step": "59K",
                "candidate_seeds": candidate_seeds,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
