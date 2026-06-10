#!/usr/bin/env python3
"""P30 Step 51C: inventory carrier-ecology support functions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51B_SUMMARY = (
    ROOT
    / "outputs/p30/step51b-endogenous-support-generator-taxonomy-v1"
    / "p30_step51b_endogenous_support_generator_taxonomy_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51c-carrier-ecology-support-function-inventory-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51c_carrier_ecology_support_function_inventory_summary_v1.json"


INTRO = """\
Step 51C inventories what "carrier ecology as endogenous support generator"
could mean.

The point is not to select a geometry or metric. The point is to name support
functions that carrier ecology might supply natively, then decide which of
those functions can become a reusable/generative audit object.

No CUDA should run in Step 51C.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inventory carrier-ecology support functions for P30 Step 51C.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51b-summary", type=Path, default=SOURCE_51B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51c_carrier_ecology_support_function_inventory")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _support_functions() -> list[dict[str, Any]]:
    return [
        {
            "function_id": "localization_support",
            "description": (
                "Carrier body or coherence concentration supplies a local region where later perturbation/consequence can be read as "
                "localized rather than globally diffuse."
            ),
            "native_signal": [
                "body/peak/ghost object appears before explicit intervention",
                "object is not only the authored target mask",
                "object has persistent spatial support over a declared interval",
            ],
            "anti_proxy_guard": "Do not replace this with a fixed mask pass/fail; the support object must be observed as evolving carrier structure.",
            "generativity": "creates a localization ladder before source-specific consequence is tested",
            "status": "candidate_support_function",
        },
        {
            "function_id": "contrast_support",
            "description": (
                "Carrier ecology supplies foreground/background contrast or peak/body separation that lets a later event perturb a structured "
                "surface rather than a uniform field."
            ),
            "native_signal": [
                "peak/body relation appears without explicit local probe",
                "background level and foreground delta are both tracked",
                "contrast survives weak perturbation or readback",
            ],
            "anti_proxy_guard": "Do not reduce this to a single ratio; absolute background, mass, body size, and envelope remain part of the class.",
            "generativity": "creates a regime-level contrast ladder for abundance/collapse questions",
            "status": "candidate_support_function",
        },
        {
            "function_id": "phase_timing_support",
            "description": (
                "Carrier ecology supplies the timing window in which support is available before the event or perturbation, instead of the "
                "observer selecting a privileged phase."
            ),
            "native_signal": [
                "support-bearing object enters an eligible phase without hand-selected timing",
                "phase is detectable before consequence",
                "phase does not collapse into one device-specific near-critical row",
            ],
            "anti_proxy_guard": "Do not optimize the timestamp; classify whether the regime generates eligible phases abundantly.",
            "generativity": "turns Step 49/50 phase sensitivity into an availability question",
            "status": "candidate_support_function",
        },
        {
            "function_id": "polarity_support",
            "description": (
                "Carrier ecology supplies signed or directional asymmetry that the local C/polarity probe previously supplied directly."
            ),
            "native_signal": [
                "signed asymmetry appears before explicit probe support",
                "asymmetry is local enough to be distinguishable from broad body response",
                "asymmetry survives active/local null comparison",
            ],
            "anti_proxy_guard": "Do not count probe-injected polarity or broad split-feedback scar as native polarity support.",
            "generativity": "connects Step 49 probe evidence to a reusable native-polarity ladder",
            "status": "candidate_support_function",
        },
        {
            "function_id": "abundance_support",
            "description": (
                "The regime generates many eligible support objects rather than one hand-selected candidate, making recurrence or cultivation "
                "plausible."
            ),
            "native_signal": [
                "eligible support objects appear across seeds/sources/load families",
                "local nulls and active nulls are classified as ecology, not discarded",
                "support objects can be selected after observation without changing the class claim",
            ],
            "anti_proxy_guard": "Do not search for one winner; classify the support pool and its availability.",
            "generativity": "restores the P30 abundance/collapse question at the regime level",
            "status": "preferred_support_function_for_next_audit",
        },
    ]


def _classify(rows: list[dict[str, Any]]) -> dict[str, Any]:
    preferred = [row["function_id"] for row in rows if row["status"] == "preferred_support_function_for_next_audit"]
    candidates = [row["function_id"] for row in rows if row["status"] == "candidate_support_function"]
    return {
        "overall_class": "carrier_ecology_support_function_inventory_defined",
        "candidate_support_functions": candidates,
        "preferred_support_functions": preferred,
        "next_step": {
            "step_id": "51D",
            "title": "Existing-Evidence Carrier Support Pool Audit",
            "mode": "analysis_only",
            "purpose": (
                "Audit existing P24-P30 records for whether carrier support objects were rare selected winners or available pools."
            ),
            "reason": (
                "Abundance support is the most generative next object because naturalization cannot be claimed from a single local candidate."
            ),
            "cuda_gate": "No CUDA until existing evidence shows which support-pool class is missing.",
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51C - Carrier-Ecology Support Function Inventory",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Preferred Support Function",
        "",
        ", ".join(f"`{item}`" for item in post["preferred_support_functions"]),
        "",
        "## Next",
        "",
        f"{post['next_step']['step_id']} - {post['next_step']['title']}",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)
    source = _load_json(args.source_51b_summary if args.source_51b_summary.is_absolute() else ROOT / args.source_51b_summary)
    rows = _support_functions()
    post = _classify(rows)
    checks = {
        "source_51b_loaded": source.get("verdict") == "step51b_endogenous_support_generator_taxonomy_defined_non_promoting",
        "preferred_support_function_exists": bool(post["preferred_support_functions"]),
        "all_rows_have_anti_proxy_guard": all(bool(row.get("anti_proxy_guard")) for row in rows),
        "next_step_defined": post["next_step"]["step_id"] == "51D",
        "cuda_blocked": "No CUDA" in post["next_step"]["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51CCarrierEcologySupportFunctionInventorySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51C",
        "phase_status": "completed_carrier_ecology_support_function_inventory"
        if check_pass == len(checks)
        else "incomplete_carrier_ecology_support_function_inventory",
        "promotion_status": "analysis_only_support_function_inventory",
        "verdict": "step51c_carrier_ecology_support_function_inventory_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51b_summary": _rel(args.source_51b_summary if args.source_51b_summary.is_absolute() else ROOT / args.source_51b_summary)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "support_function_rows": rows,
        "post_result_classification": post,
        "interpretation": (
            "51C shifts the next object from a proxy gate to a support function. The most generative next audit is abundance support: "
            "whether the regime creates pools of eligible carrier support objects, not whether one selected object can be tuned to pass."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "inventory_not_evidence": True,
            "no_native_generator_claim": True,
            "no_naturalization_claim": True,
            "step50_closed": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51CCarrierEcologySupportFunctionInventoryConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "verdict": summary["verdict"],
            "post_result_classification": post,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "preferred_support_functions": post["preferred_support_functions"],
                "next_step": post["next_step"]["step_id"],
                "checks": f"{check_pass}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
