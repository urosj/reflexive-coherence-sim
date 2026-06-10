#!/usr/bin/env python3
"""P30 Step 59L: classify the external-funded context-lip result."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
import shutil
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402


SOURCE_59K_SUMMARY = (
    ROOT
    / "outputs/p30/step59k-external-funded-context-lip-cuda-gate-v1"
    / "p30_step59k_external_funded_context_lip_cuda_gate_summary.json"
)
SOURCE_59C_SUMMARY = (
    ROOT
    / "outputs/p30/step59c-balance-failure-mode-decomposition-v1"
    / "p30_step59c_balance_failure_mode_decomposition_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59l-external-funded-context-lip-verdict-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59l_external_funded_context_lip_verdict_summary_v1.json"


INTRO = """\
Step 59L closes the external-funded context-lip CUDA gate.

59K preserved the material anchor in the initial C0 and moved the lip funding
outside the material-support shoulder. If the Step 59 problem were only
"do not drain the shoulder directly", 59K should have restored material while
retaining balance.

The CUDA result did not do that. It remained balance-without-material in all
three rows. 59L therefore asks where the boundary is:

  did external funding preserve material dynamically?
  did it restore balance at the cost of material?
  did it change route class?
  what function is still missing?
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 59L external-funded context-lip verdict.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59k-summary", type=Path, default=SOURCE_59K_SUMMARY)
    parser.add_argument("--source-59c-summary", type=Path, default=SOURCE_59C_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59l_external_funded_context_lip_verdict")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _seed(row: dict[str, Any]) -> int:
    if row.get("seed") is not None:
        return int(row["seed"])
    match = re.search(r"seed(\d+)", str(row.get("row_id") or ""))
    if not match:
        raise ValueError(f"Cannot infer seed from row: {row.get('row_id')}")
    return int(match.group(1))


def _index_53p_rows(source_59c: dict[str, Any]) -> dict[int, dict[str, Any]]:
    rows = ((source_59c.get("post_result_classification") or {}).get("mode_rows") or [])
    out: dict[int, dict[str, Any]] = {}
    for row in rows:
        if row.get("family") == "53P_pre_domain_near_carrier_availability":
            out[_seed(row)] = row
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59k = _load_json(args.source_59k_summary)
    source_59c = _load_json(args.source_59c_summary)
    p59k = source_59k.get("post_result_classification") or {}
    p59c = source_59c.get("post_result_classification") or {}
    baseline_by_seed = _index_53p_rows(source_59c)
    rows = []
    for row in p59k.get("balance_rows") or []:
        seed = _seed(row)
        baseline = baseline_by_seed.get(seed, {})
        rows.append(
            {
                "seed": seed,
                "row_id_59k": row.get("row_id"),
                "baseline_53p_row_id": baseline.get("row_id"),
                "baseline_component_class": baseline.get("component_class"),
                "baseline_route_class": baseline.get("route_class"),
                "baseline_mass85": baseline.get("mass85"),
                "baseline_balance_margin": baseline.get("band_dj_margin_to_positive_envelope"),
                "step59k_component_class": row.get("component_class"),
                "step59k_route_class": row.get("route_class"),
                "step59k_mass85": row.get("mass85"),
                "step59k_balance_margin": row.get("balance_margin"),
                "mass85_delta_vs_53p": None
                if baseline.get("mass85") is None
                else float(row.get("mass85")) - float(baseline.get("mass85")),
                "balance_margin_delta_vs_53p": None
                if baseline.get("band_dj_margin_to_positive_envelope") is None
                else float(row.get("balance_margin")) - float(baseline.get("band_dj_margin_to_positive_envelope")),
                "route_changed": bool(baseline.get("route_class") and baseline.get("route_class") != row.get("route_class")),
            }
        )

    material_preserved_count = sum(1 for row in rows if (row.get("mass85_delta_vs_53p") or 0.0) >= 0.0)
    balance_improved_count = sum(1 for row in rows if (row.get("balance_margin_delta_vs_53p") or 0.0) > 0.0)
    route_changed_count = sum(1 for row in rows if row.get("route_changed"))
    if p59k.get("overall_class") == "external_funded_context_lip_remains_balance_without_material":
        overall_class = "external_funded_lip_converts_material_anchor_to_ambient_led_balance_only"
        verdict = "step59l_external_funded_lip_converts_material_anchor_to_ambient_led_balance_only_non_promoting"
    else:
        overall_class = "external_funded_lip_verdict_unresolved"
        verdict = "step59l_external_funded_lip_verdict_unresolved_non_promoting"

    checks = {
        "source_59k_expected_class": p59k.get("overall_class")
        == "external_funded_context_lip_remains_balance_without_material",
        "source_59c_expected_class": p59c.get("overall_class")
        == "balance_margin_requires_coupled_material_and_balance",
        "three_rows_compared": len(rows) == 3,
        "material_not_preserved": material_preserved_count == 0,
        "balance_improved": balance_improved_count == 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step59LExternalFundedContextLipVerdictSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_verdict",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "seed_comparisons": rows,
            "material_preserved_count": material_preserved_count,
            "balance_improved_count": balance_improved_count,
            "route_changed_count": route_changed_count,
            "interpretation": (
                "External funding preserved the material anchor only at the initial-field design level. "
                "During PDE evolution, the local material floor still collapsed while balance improved and the "
                "route moved to ambient-led compensation. The missing object is therefore dynamic material "
                "retention coupled to balance context, not merely a different funding source for the lip."
            ),
            "next_step": {
                "step_id": "59M",
                "title": "Dynamic Material-Retention Boundary",
                "mode": "analysis_first",
                "purpose": (
                    "Identify observed rows or existing trajectories where material remains available while "
                    "balance context improves, without adding another lip/funding sweep."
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
            "source_59k_summary": _rel(args.source_59k_summary),
            "source_59c_summary": _rel(args.source_59c_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_seed_comparisons.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59L - External-Funded Context Lip Verdict",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Material preserved count: {material_preserved_count} / {len(rows)}",
                f"- Balance improved count: {balance_improved_count} / {len(rows)}",
                f"- Route changed count: {route_changed_count} / {len(rows)}",
                "- CUDA: none; analysis-only over 59K.",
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
                "material_preserved_count": material_preserved_count,
                "balance_improved_count": balance_improved_count,
                "route_changed_count": route_changed_count,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "59M",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
