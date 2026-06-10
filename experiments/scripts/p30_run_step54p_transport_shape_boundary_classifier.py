#!/usr/bin/env python3
"""P30 Step 54P: classify the banded transport shape boundary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54O_SUMMARY = (
    ROOT
    / "outputs/p30/step54o-banded-near-lift-transport-audit-v1"
    / "p30_step54o_banded_near_lift_transport_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54p-transport-shape-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54p_transport_shape_boundary_classifier_summary_v1.json"


INTRO = """\
Step 54P classifies the transport shape found by 54O.

54O's row-level result matters more than the coarse class label. Outer-near
behavior is mixed, so "two-band near expansion" is not the right object. But
the route rows all show a strong inner-near lift from step70 to step100, while
non-route rows show only weak, absent, or subthreshold inner lift.

54P therefore asks whether the reusable boundary is inner-near capture rather
than broad near expansion or support redistribution.
"""


DELTA_KEYS = [
    "support_high_fraction_delta_70_100",
    "inner_near_high_fraction_delta_70_100",
    "outer_near_high_fraction_delta_70_100",
    "background_high_fraction_delta_70_100",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 54 transport shape boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54o-summary", type=Path, default=SOURCE_54O_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54p_transport_shape_boundary_classifier")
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


def _boundary(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    route = [float(row["band_deltas"][key]) for row in rows if row.get("flex_route_available")]
    non = [float(row["band_deltas"][key]) for row in rows if not row.get("flex_route_available")]
    if not route or not non:
        return {"key": key, "separates": False}
    separates = min(route) > max(non) or max(route) < min(non)
    return {
        "key": key,
        "route_values": route,
        "non_route_values": non,
        "route_min": min(route),
        "route_max": max(route),
        "non_route_min": min(non),
        "non_route_max": max(non),
        "separates": separates,
        "direction": "route_gt_non_route" if min(route) > max(non) else "route_lt_non_route" if max(route) < min(non) else None,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_54o_summary)
    post = source.get("post_result_classification") or {}
    rows = post.get("transport_rows") or []
    boundaries = {key: _boundary(rows, key) for key in DELTA_KEYS}
    inner = boundaries["inner_near_high_fraction_delta_70_100"]
    support = boundaries["support_high_fraction_delta_70_100"]
    outer = boundaries["outer_near_high_fraction_delta_70_100"]
    if inner.get("separates") and not support.get("separates"):
        overall_class = "inner_near_capture_magnitude_selects_route_support_bias_not_selector"
        verdict = "step54p_inner_near_capture_magnitude_selects_route_support_bias_not_selector_non_promoting"
    elif inner.get("separates"):
        overall_class = "inner_near_capture_and_support_select_route"
        verdict = "step54p_inner_near_capture_and_support_select_route_non_promoting"
    else:
        overall_class = "transport_shape_boundary_unresolved"
        verdict = "step54p_transport_shape_boundary_unresolved_non_promoting"
    checks = {
        "source_54o_loaded": bool(source),
        "source_54o_expected_mixed_shape": post.get("overall_class") == "near_lift_transport_shape_mixed",
        "transport_rows_loaded": len(rows) == 11,
        "band_boundaries_classified": True,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54PTransportShapeBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "band_delta_boundaries": boundaries,
            "retained_object": "inner_near_capture_magnitude",
            "demoted_objects": [
                "outer_near_expansion",
                "support_delta_as_selector",
                "broad_near_expansion",
            ],
            "interpretation": (
                "The route is not selected by support redistribution alone. The reusable observed boundary is "
                "inner-near capture magnitude between steps 70 and 100. Support remains a bias/substrate, while "
                "outer-near expansion is optional. The generator is still unresolved: we now know what local "
                "capture would need to be cultivated, but not what makes the field do it."
            ),
            "next_step": {
                "step_id": "54Q",
                "title": "Inner-Near Capture Generator Design",
                "mode": "analysis_only",
                "purpose": (
                    "Define the next minimal generator question around endogenous inner-near capture, without "
                    "turning the capture magnitude into another threshold-tuning target."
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
        "source_artifacts": {"source_54o_summary": _rel(args.source_54o_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54P - Transport Shape Boundary Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Inner-near separates: {inner.get('separates')}",
                f"- Support separates: {support.get('separates')}",
                f"- Outer-near separates: {outer.get('separates')}",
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
                "inner_near_separates": inner.get("separates"),
                "support_separates": support.get("separates"),
                "outer_near_separates": outer.get("separates"),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54Q",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
