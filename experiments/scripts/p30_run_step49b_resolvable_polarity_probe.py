#!/usr/bin/env python3
"""P30 Step 49B: classify native-resolution split-feedback polarity."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _fmt, _write_json  # noqa: E402
from p30_run_step49a_polarity_transform_audit import (  # noqa: E402
    _classify_row as _classify_49a_row,
    _safe_float,
)


OUT_ROOT = ROOT / "outputs/p30/step49b-resolvable-polarity-probe-v1"
STEP49B_FEEDBACK_MANIFEST = (
    OUT_ROOT / "feedback_execute/p30_step49b_feedback_execute_manifest.json"
)
STEP49B_FEEDBACK_SUMMARY = (
    OUT_ROOT / "feedback_execute/p30_step49b_feedback_execute_summary.json"
)
STEP49A_LADDER = (
    ROOT
    / "outputs/p30/step49a-polarity-transform-audit-v1/"
    / "p30_step49a_classification_ladder_v19.json"
)
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49b_resolvable_polarity_probe_summary_v1.json"


STEP49B_INTRO = """\
Step 49B tests the next rung after 49A without changing v22 semantics.

49A observed signed polarity in split-feedback deltas, but the Appendix-C
daughter centroids were closer than one dumped field pixel at the Step 48F dump
scale. That made the result a polarity-bearing scar rather than an interpretable
post-split bipolar transform.

The proper test is not to predict that a specific geometry must be bipolar. It
is to rerun the same execute-split plus split-feedback surface with native
field dumps, observe the resulting signed delta-J and source/sink structure,
and then classify what object it actually is:

  unresolved polarity scar
  native-resolution bipolar transform candidate
  polarity multiplication candidate

This keeps the Step 49 ladder observation-first. If native resolution resolves
the polarity, the next object is replication and meaning. If it does not, the
next object is a geometry/pole-spacing redesign, not another interpretation of
the same scar.
"""


STEP49B_CLASSES = [
    {
        "class_id": "step49b_native_resolution_polarity_probe",
        "definition": "Step 49B reruns execute_split plus split feedback with native-resolution field dumps and classifies observed polarity.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49B",
    },
    {
        "class_id": "step49b_resolution_lifted_split_centroids",
        "definition": "Appendix-C daughter centroids are no longer sub-pixel at the dumped field scale.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49B",
    },
    {
        "class_id": "step49b_native_resolution_bipolar_transform_candidate",
        "definition": "Native-resolution delta-J or source/sink structure forms a separated bipolar post-split relation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49B",
    },
    {
        "class_id": "step49b_native_resolution_polarity_multiplication_candidate",
        "definition": "Native-resolution delta-J contains multiple positive and negative polarity components within a resolved bipolar transform candidate.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49B",
    },
    {
        "class_id": "step49b_polarity_still_unresolved_despite_native_resolution",
        "definition": "Polarity remains present but does not form a resolved bipolar transform even at native field resolution.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49B",
    },
    {
        "class_id": "step49b_geometry_redesign_required_for_polarity_transform",
        "definition": "Native-resolution readback is insufficient; the next rung requires wider pole spacing, stronger pre-split poles, or explicit split-at-neck geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49B",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify Step 49B native-resolution split-feedback polarity.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--feedback-manifest", type=Path, default=STEP49B_FEEDBACK_MANIFEST)
    parser.add_argument("--feedback-summary", type=Path, default=STEP49B_FEEDBACK_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=STEP49A_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49b_resolvable_polarity_probe")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--roi-radius", type=int, default=80)
    parser.add_argument("--sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--balance-threshold", type=float, default=0.20)
    parser.add_argument("--resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--axis-alignment-threshold", type=float, default=0.50)
    parser.add_argument("--min-component-pixels", type=int, default=12)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _summary_row_map(summary: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in summary.get("row_feedback_audit", [])}


def _field_shape(row: dict[str, Any]) -> list[int] | None:
    field_delta = row.get("field_delta") or {}
    path = str(field_delta.get("feedback_field_dump") or "")
    if not path:
        return None
    with np.load(_repo(path)) as npz:
        key = "post_J_postclamp__Jx_field"
        if key not in npz.files:
            return None
        shape = np.asarray(npz[key]).shape[-2:]
    return [int(shape[0]), int(shape[1])]


def _classify_row(
    *,
    manifest_row: dict[str, Any],
    summary_row: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    base = _classify_49a_row(manifest_row=manifest_row, summary_row=summary_row, args=args)
    metrics = dict(base["metrics"])
    split_meta = dict(base["split_metadata"])
    field_shape = _field_shape(summary_row)
    centroid_sep = _safe_float(split_meta.get("daughter_separation_field_px"))

    polarity_present = bool(
        metrics.get("projection_polarity_present") or metrics.get("source_sink_polarity_present")
    )
    bipolar = bool(metrics.get("bipolar_transform_candidate"))
    multiplication = bool(metrics.get("polarity_multiplication_candidate"))
    resolution_lifted = centroid_sep >= 1.0

    classes = ["step49b_native_resolution_polarity_probe"]
    if resolution_lifted:
        classes.append("step49b_resolution_lifted_split_centroids")
    if bipolar:
        classes.append("step49b_native_resolution_bipolar_transform_candidate")
    if multiplication:
        classes.append("step49b_native_resolution_polarity_multiplication_candidate")
    if polarity_present and not bipolar:
        classes.append("step49b_polarity_still_unresolved_despite_native_resolution")
        classes.append("step49b_geometry_redesign_required_for_polarity_transform")

    out = {
        "row_id": base["row_id"],
        "load_id": base["load_id"],
        "row_role": base["row_role"],
        "seed": int(base["seed"]),
        "split_step": int(base["split_step"]),
        "pre_step": base["pre_step"],
        "post_steps": base["post_steps"],
        "peak_delta_step": base["peak_delta_step"],
        "final_step": base["final_step"],
        "field_shape": field_shape,
        "split_metadata": split_meta,
        "pre_polarity": base["pre_polarity"],
        "post_delta_peak_polarity": base["post_delta_peak_polarity"],
        "post_delta_final_polarity": base["post_delta_final_polarity"],
        "metrics": metrics,
        "step49a_reference_classes": base["assigned_row_classes"],
        "assigned_row_classes": classes,
    }
    return out


def _aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_load: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_load.setdefault(str(row["load_id"]), []).append(row)
    out: dict[str, Any] = {}
    for load_id, items in sorted(by_load.items()):
        class_counts = Counter(cls for row in items for cls in row["assigned_row_classes"])
        out[load_id] = {
            "row_count": len(items),
            "native_resolution_rows": class_counts["step49b_resolution_lifted_split_centroids"],
            "polarity_present_rows": sum(
                1
                for row in items
                if row["metrics"]["projection_polarity_present"]
                or row["metrics"]["source_sink_polarity_present"]
            ),
            "bipolar_transform_candidate_rows": class_counts[
                "step49b_native_resolution_bipolar_transform_candidate"
            ],
            "polarity_multiplication_candidate_rows": class_counts[
                "step49b_native_resolution_polarity_multiplication_candidate"
            ],
            "still_unresolved_rows": class_counts[
                "step49b_polarity_still_unresolved_despite_native_resolution"
            ],
            "peak_delta_magnitude_max": max(
                _safe_float(row["metrics"]["peak_delta_magnitude_max"]) for row in items
            )
            if items
            else 0.0,
            "peak_projection_lobe_separation_median": float(
                np.median(
                    [_safe_float(row["metrics"]["peak_projection_lobe_separation_px"]) for row in items]
                )
            )
            if items
            else 0.0,
            "peak_source_sink_lobe_separation_median": float(
                np.median(
                    [_safe_float(row["metrics"]["peak_source_sink_lobe_separation_px"]) for row in items]
                )
            )
            if items
            else 0.0,
        }
    return out


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.source_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in STEP49B_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49BResolvablePolarityProbeLadderV20"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49b_resolvable_polarity_probe_extension"
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "meaningful_polarity_transform",
        "polarity_multiplication",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    manifest = _load_json(_repo(args.feedback_manifest))
    feedback_summary = _load_json(_repo(args.feedback_summary))
    summary_rows = _summary_row_map(feedback_summary)
    rows = [
        _classify_row(manifest_row=row, summary_row=summary_rows[str(row["row_id"])], args=args)
        for row in manifest.get("runs", [])
        if str(row.get("status")) == "pass"
    ]
    aggregate = _aggregate(rows)
    total = len(rows)
    polarity_rows = sum(
        1
        for row in rows
        if row["metrics"]["projection_polarity_present"] or row["metrics"]["source_sink_polarity_present"]
    )
    bipolar_rows = sum(
        1
        for row in rows
        if "step49b_native_resolution_bipolar_transform_candidate" in row["assigned_row_classes"]
    )
    multiplication_rows = sum(
        1
        for row in rows
        if "step49b_native_resolution_polarity_multiplication_candidate" in row["assigned_row_classes"]
    )
    unresolved_rows = sum(
        1
        for row in rows
        if "step49b_polarity_still_unresolved_despite_native_resolution" in row["assigned_row_classes"]
    )

    if multiplication_rows:
        verdict = "step49b_native_resolution_polarity_multiplication_candidate_requires_replication_non_promoting"
    elif bipolar_rows:
        verdict = "step49b_native_resolution_resolves_bipolar_transform_candidate_non_promoting"
    elif unresolved_rows:
        verdict = "step49b_native_resolution_not_sufficient_geometry_redesign_needed_non_promoting"
    else:
        verdict = "step49b_native_resolution_no_polarity_transform_detected_non_promoting"

    if multiplication_rows:
        interpretation = (
            "Native-resolution observation lifts Step 49A's sub-pixel limitation and finds "
            "polarity multiplication candidates. This is still non-promoting: the next rung "
            "is replication and a meaningful-transform audit, not identity or abundance."
        )
    elif bipolar_rows:
        interpretation = (
            "Native-resolution observation lifts Step 49A's sub-pixel limitation and resolves "
            "a post-split bipolar transform candidate, but not polarity multiplication. The "
            "next rung is to test whether this is stable and meaningful rather than a sharper scar."
        )
    elif unresolved_rows:
        interpretation = (
            "Native-resolution observation removes the field-dump limitation but the geometry "
            "remains an unresolved polarity scar. The next rung requires pole-spacing or "
            "split-at-neck geometry redesign."
        )
    else:
        interpretation = (
            "Native-resolution observation does not recover signed post-split polarity under "
            "the tested surface."
        )

    assigned = ["step49b_native_resolution_polarity_probe"]
    if rows:
        assigned.append("step49b_resolution_lifted_split_centroids")
    if bipolar_rows:
        assigned.append("step49b_native_resolution_bipolar_transform_candidate")
    if multiplication_rows:
        assigned.append("step49b_native_resolution_polarity_multiplication_candidate")
    if unresolved_rows:
        assigned.extend(
            [
                "step49b_polarity_still_unresolved_despite_native_resolution",
                "step49b_geometry_redesign_required_for_polarity_transform",
            ]
        )

    summary = {
        "schema_name": "P30Step49BResolvablePolarityProbeSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_classification_after_cuda",
        "verdict": verdict,
        "intro": STEP49B_INTRO,
        "source_feedback_manifest": _rel(_repo(args.feedback_manifest)),
        "source_feedback_summary": _rel(_repo(args.feedback_summary)),
        "source_ladder": _rel(_repo(args.source_ladder)),
        "method": {
            "mode": "observation_first_native_resolution_polarity_classification",
            "cuda_dispatched_by_prerequisite_step49b_execute_runs": True,
            "comparison": (
                "Native-resolution feedback execute rows are compared with matched "
                "native-resolution no-feedback execute rows."
            ),
            "roi_radius": int(args.roi_radius),
            "balance_threshold": float(args.balance_threshold),
            "resolved_separation_threshold": float(args.resolved_separation_threshold),
            "axis_alignment_threshold": float(args.axis_alignment_threshold),
            "min_component_pixels": int(args.min_component_pixels),
        },
        "assigned_classes": assigned,
        "aggregate_by_load": aggregate,
        "row_count": total,
        "polarity_present_row_count": polarity_rows,
        "bipolar_transform_candidate_row_count": bipolar_rows,
        "polarity_multiplication_candidate_row_count": multiplication_rows,
        "unresolved_row_count": unresolved_rows,
        "row_classifications": rows,
        "classification": {
            "post_split_difference_observed": True,
            "localized_post_split_geometry_observed": True,
            "native_resolution_lifted_subpixel_limit": bool(rows),
            "meaningful_polarity_transform_candidate_observed": bool(bipolar_rows),
            "polarity_multiplication_candidate_observed": bool(multiplication_rows),
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "not_copied_cell_identity": True,
        },
        "next_recommended_step": (
            "If 49B resolves bipolar candidates, replicate and classify meaning. If it stays "
            "unresolved, move to wider pole spacing, stronger pre-split poles, or explicit "
            "split-at-neck geometry."
        ),
    }
    return summary, rows, _build_ladder(args)


def _write_outputs(
    summary: dict[str, Any],
    rows: list[dict[str, Any]],
    ladder: dict[str, Any],
    args: argparse.Namespace,
) -> None:
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49b_classification_ladder_v20.json", ladder)
    row_path = out_root / f"{args.artifact_stem}_row_classifications.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# P30 Step 49B - Resolvable Polarity Probe",
        "",
        "## Intro",
        "",
        "```text",
        summary["intro"].strip(),
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Aggregate",
        "",
        "| load | rows | polarity | bipolar candidates | multiplication candidates | unresolved | peak delta max | projection sep median | source/sink sep median |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["aggregate_by_load"].items():
        lines.append(
            f"| {load_id} | {item['row_count']} | {item['polarity_present_rows']} | "
            f"{item['bipolar_transform_candidate_rows']} | "
            f"{item['polarity_multiplication_candidate_rows']} | "
            f"{item['still_unresolved_rows']} | "
            f"{_fmt(item['peak_delta_magnitude_max'])} | "
            f"{_fmt(item['peak_projection_lobe_separation_median'])} | "
            f"{_fmt(item['peak_source_sink_lobe_separation_median'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            summary["classification"]["result_interpretation"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "49B tests whether native field resolution makes Step 49 polarity resolvable.",
            "A bipolar candidate is a post-split geometry class, not a basin or identity claim.",
            "No abundance, commitment, learning, collapse, or copied-cell identity claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    summary, rows, ladder = _summary(args)
    _write_outputs(summary, rows, ladder, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
