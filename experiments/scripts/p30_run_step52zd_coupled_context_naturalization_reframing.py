#!/usr/bin/env python3
"""P30 Step 52ZD: reframe naturalization around coupled runtime context."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52ZC_SUMMARY = (
    ROOT
    / "outputs/p30/step52zc-runtime-context-dependency-contrast-v1"
    / "p30_step52zc_runtime_context_dependency_contrast_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52zd-coupled-context-naturalization-reframing-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52zd_coupled_context_naturalization_reframing_summary_v1.json"


INTRO = """\
Step 52ZD reframes the Step 52 naturalization object after the C-initialized
continuation boundary.

52Z/52ZA tested a tempting bridge: export the native late-band C surface and
restart from it. 52ZB/52ZC showed that this does not carry the property. The
late-band surface is not a scalar C object that persists under staged C-only
replay. It is a coupled runtime expression: C, flux, gradient/operator,
readback, and adaptive-domain phase are jointly part of the object.

This means the naturalization question changes. We should not ask whether a
C snapshot can be chained into recurrence. We should ask whether the live PDE
regime can regenerate the coupled context that makes the surface appear.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reframe Step 52 naturalization around coupled runtime context.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52zc-summary", type=Path, default=SOURCE_52ZC_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52zd_coupled_context_naturalization_reframing")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    actual = path if path.is_absolute() else ROOT / path
    return json.loads(actual.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_52zc_summary)
    post = source.get("post_result_classification") or {}
    aggregate = post.get("ratio_aggregate") or {}
    context_class = post.get("overall_class")
    coupled_context_detected = context_class == "late_surface_c_scalar_and_runtime_context_dependent"
    ratios_show_nonuniform_reset = (
        (aggregate.get("mean_global_peak_c_ratio") or 1.0) < 0.5
        and (aggregate.get("mean_jmag_support_mean_ratio") or 0.0) > 2.0
        and (aggregate.get("mean_k_trace_support_mean_ratio") or 1.0) < 0.5
    )
    if coupled_context_detected and ratios_show_nonuniform_reset:
        overall_class = "naturalization_object_is_live_coupled_context_generation"
        verdict = "step52zd_naturalization_object_is_live_coupled_context_generation_non_promoting"
    else:
        overall_class = "coupled_context_naturalization_reframing_unresolved"
        verdict = "step52zd_coupled_context_naturalization_reframing_unresolved_non_promoting"
    reframed_ladder = [
        {
            "rung": "N0",
            "name": "scalar_snapshot_dependent",
            "status": "rejected_for_late_surface",
            "meaning": "C-only export/restart does not carry the observed high-surface property.",
        },
        {
            "rung": "N1",
            "name": "runtime_context_dependent_expression",
            "status": "observed",
            "meaning": "The property depends on live C/flux/operator/readback/domain coupling.",
        },
        {
            "rung": "N2",
            "name": "native_coupled_context_recurrence",
            "status": "next_observation_target",
            "meaning": "The same run regenerates a similar coupled context without explicit probe support.",
        },
        {
            "rung": "N3",
            "name": "abundant_context_pool",
            "status": "future",
            "meaning": "Many seeds or regions form eligible coupled contexts, not one hand-selected phase.",
        },
        {
            "rung": "N4",
            "name": "context_to_consequence_transform",
            "status": "future",
            "meaning": "The native coupled context supports a meaningful downstream event or geometry change.",
        },
    ]
    checks = {
        "source_52zc_loaded": bool(source),
        "source_52zc_completed": source.get("phase_status") == "completed_analysis_only",
        "coupled_context_dependency_detected": coupled_context_detected,
        "nonuniform_context_reset_detected": ratios_show_nonuniform_reset,
        "scalar_snapshot_chain_demoted": True,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52ZDCoupledContextNaturalizationReframingSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "reframed_ladder": reframed_ladder,
            "ratio_evidence": aggregate,
            "method_lesson": (
                "For this property, naturalization means live coupled-context generation, not replaying C. "
                "The object to search for is recurrence of a coupled phase signature inside the native run."
            ),
            "next_step": {
                "step_id": "52ZE",
                "title": "Native Coupled-Context Recurrence Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Use the existing native field dump to ask whether a coupled C/flux/operator/readback "
                    "signature recurs across the live trajectory, especially around the CA1 and late selector bands."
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
        "source_artifacts": {"source_52zc_summary": _rel(args.source_52zc_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52ZD - Coupled Context Naturalization Reframing",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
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
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52ZE",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
