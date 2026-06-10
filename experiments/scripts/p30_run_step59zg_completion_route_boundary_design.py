#!/usr/bin/env python3
"""P30 Step 59ZG: define the bounded completion-route test."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zg-completion-route-boundary-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59zg_completion_route_boundary_design_summary_v1.json"
SOURCE_59ZF = (
    ROOT
    / "outputs/p30/step59zf-near-family-completion-route-selection-v1"
    / "p30_step59zf_near_family_completion_route_selection_summary.json"
)


INTRO = """\
Step 59ZG turns 59ZF's route selection into a bounded test contract.

The primary route is not a direct attempt to force the endpoint selector.
It asks whether a lane that already supplies:

  preloaded band
  sufficient 80->85 material arrival
  retained margin

can naturally also produce gate opposition under fresh seeds.

The secondary comparator is the 53P margin-stress route, which already
supplies:

  preloaded band
  sufficient 80->85 material arrival
  gate opposition

but loses margin retention. The comparator is included to prevent us from
mistaking any one-component completion route for a universal solution.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 59ZG completion-route boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59zf", type=Path, default=SOURCE_59ZF)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zg_completion_route_boundary_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59zf = _load_json(args.source_59zf)
    p59zf = _post(source_59zf)
    primary = p59zf.get("primary_route") or {}
    secondary = p59zf.get("secondary_route") or {}
    test_contract = {
        "step_id": "59ZH",
        "title": "Fresh Completion Route Availability Gate",
        "mode": "bounded_cuda_then_immediate_classifier",
        "fixed_backchain_condition": "59ZD",
        "primary_route": {
            "name": "opposition_completion_route",
            "component_scripts": [
                {
                    "component": "52e_retention",
                    "script": "p30_run_step52e_fixed_phase_retention_contrast.py",
                    "load_ids": ["52E_phase_retention_body_reflux_support"],
                    "fresh_seeds": [2767, 2768, 2769],
                    "purpose": "test whether retention-support route can produce gate opposition while retaining preload/arrival/margin",
                },
                {
                    "component": "53j_context",
                    "script": "p30_run_step53j_fixed_context_role_availability_gate.py",
                    "fresh_seeds": [2770, 2771, 2772],
                    "purpose": "test whether context-role route can produce gate opposition while retaining preload/arrival/margin",
                },
            ],
            "success_shape": "at least one fresh row passes the full 59ZD backchain and primary rows still mostly retain preload/arrival/margin",
        },
        "secondary_comparator": {
            "name": "53p_margin_stress_route",
            "component_scripts": [
                {
                    "component": "53p_margin_stress",
                    "script": "p30_run_step53p_pre_domain_near_carrier_availability_gate.py",
                    "fresh_seeds": [2773, 2774, 2775],
                    "purpose": "test whether arrival/opposition route can retain margin under fresh seeds",
                }
            ],
            "success_shape": "classified as margin-retained completion only if full 59ZD backchain appears; otherwise remains stress comparator",
        },
        "allowed": [
            "fresh seeds",
            "existing scripts and fixed existing route geometries",
            "fixed 59ZD thresholds",
            "immediate 59ZD-style backchain classification",
            "row family comparison by missing component",
        ],
        "forbidden": [
            "directly forcing gate opposition",
            "directly adding or clamping edge margin",
            "directly adding material mass",
            "changing v22/v23 PDE logic",
            "threshold tuning after output",
            "claiming naturalization from one passing row",
        ],
    }
    overall_class = "completion_route_boundary_defined_primary_opposition_with_53p_margin_stress_comparator"
    verdict = "step59zg_completion_route_boundary_defined_non_promoting"
    checks = {
        "analysis_only": True,
        "source_59zf_expected_class": p59zf.get("overall_class")
        == "near_family_reuse_selects_opposition_completion_primary_and_53p_margin_stress_secondary",
        "primary_route_present": bool(primary),
        "secondary_route_present": bool(secondary),
        "cuda_contract_defined": True,
        "direct_feature_forcing_forbidden": True,
    }
    result = {
        "schema_name": "P30Step59ZGCompletionRouteBoundaryDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_completion_route_boundary",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "source_primary_route": primary,
            "source_secondary_route": secondary,
            "test_contract": test_contract,
            "interpretation": (
                "59ZG defines a fresh test that asks whether observed near-component lanes can complete the "
                "missing component without directly forcing it. The primary route tests opposition completion "
                "because it preserves the harder material-arrival and margin parts; 53P is retained as a "
                "secondary margin-stress comparator."
            ),
            "next_step": test_contract,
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
        "source_artifacts": {"source_59zf": _rel(args.source_59zf)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59ZG - Completion Route Boundary Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Next",
                "",
                "Step 59ZH - Fresh Completion Route Availability Gate",
                "",
                "CUDA: none in 59ZG; design only.",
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
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "59ZH",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
