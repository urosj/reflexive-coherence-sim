#!/usr/bin/env python3
"""P30 Step 54J: audit upstream origins of the flexible route class."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
import shutil
import sys
from typing import Any, Callable

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step53a_event_local_generator_surface_inventory import _context_row, _load_field_cache  # noqa: E402
from p30_run_step53f_fixed_role_taxonomy_replication import MASK_KEY  # noqa: E402


SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_53J_SUMMARY = (
    ROOT
    / "outputs/p30/step53j-fixed-context-role-availability-gate-v1"
    / "p30_step53j_fixed_context_role_availability_gate_summary.json"
)
SOURCE_53P_SUMMARY = (
    ROOT
    / "outputs/p30/step53p-pre-domain-near-carrier-availability-gate-v1"
    / "p30_step53p_pre_domain_near_carrier_availability_gate_summary.json"
)
SOURCE_54F_SUMMARY = (
    ROOT
    / "outputs/p30/step54f-early-route-availability-gate-v1"
    / "p30_step54f_early_route_availability_gate_summary.json"
)
SOURCE_54H_SUMMARY = (
    ROOT
    / "outputs/p30/step54h-flexible-route-window-classifier-v1"
    / "p30_step54h_flexible_route_window_classifier_summary.json"
)
SOURCE_54I_SUMMARY = (
    ROOT
    / "outputs/p30/step54i-flexible-route-availability-boundary-v1"
    / "p30_step54i_flexible_route_availability_boundary_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54j-flexible-route-origin-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54j_flexible_route_origin_audit_summary_v1.json"


INTRO = """\
Step 54J audits the origin of the flexible route.

54I showed that the route-window class is specific but low-abundance. The next
question is not how to make more release rows by tuning the release gate. It is
what upstream field condition makes the route itself appear:

  near route by step100
  plus reservoir catch-up by step120

54J therefore treats the flexible route as the target class and compares it
against near-only, reservoir-only, and absent trajectories using existing rows.
The pre-window audit is the important part: if only the defining window
features separate the class, the route is observable but its generator is not
yet resolved.
"""


STEPS = [40, 50, 60, 70, 80, 90, 100, 110, 120]
PRE_WINDOW_STEPS = [40, 50, 60, 70, 80, 90]
FEATURES = [
    "global_peak_c",
    "support_peak_c",
    "global_mean_c",
    "support_mean_c",
    "high_structured_mass",
    "high_pixel_count",
    "support_fraction_of_high_structured_mass",
    "near_fraction_of_high_structured_mass",
    "jmag_support_mean",
    "grad_support_mean",
    "k_trace_support_mean",
    "rb_trace_support_mean",
    "g_frob_support_mean",
    "spark_interface_support_fraction",
    "spark_interface_near_fraction",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit upstream origins of P30 Step 54 flexible route.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-54f-summary", type=Path, default=SOURCE_54F_SUMMARY)
    parser.add_argument("--source-54h-summary", type=Path, default=SOURCE_54H_SUMMARY)
    parser.add_argument("--source-54i-summary", type=Path, default=SOURCE_54I_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54j_flexible_route_origin_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _runs(*sources: dict[str, Any]) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    for source in sources:
        for run in source.get("prepare_runs") or []:
            if run.get("status") == "pass" and run.get("field_dump") and run.get("source_masks_npz"):
                out[int(run["seed"])] = dict(run)
    return out


def _labels(source_54h: dict[str, Any]) -> dict[int, dict[str, Any]]:
    labels: dict[int, dict[str, Any]] = {}
    for row in (source_54h.get("post_result_classification") or {}).get("route_rows") or []:
        labels[int(row["seed"])] = {
            "flex_route_class": row.get("flex_route_class"),
            "flex_route_available": bool(row.get("flex_route_available")),
            "near_by100": bool(row.get("near_by100")),
            "reservoir_by120": bool(row.get("reservoir_by120")),
            "strict_domain_release": bool(row.get("strict_domain_release")),
        }
    return labels


def _flat(run: dict[str, Any], label: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    cache = _load_field_cache(fields)
    rows = [_context_row(cache, step, union, near, float(args.background)) for step in STEPS]
    by_step = {int(row["step"]): row for row in rows}
    flat: dict[str, float] = {}
    for row in rows:
        step = int(row["step"])
        for feature in FEATURES:
            flat[f"step{step}__{feature}"] = float(row[feature])
    for start, end in [(40, 90), (40, 100), (70, 100), (90, 120)]:
        for feature in FEATURES:
            flat[f"delta_{start}_{end}__{feature}"] = float(by_step[end][feature] - by_step[start][feature])
    return {
        "seed": int(run["seed"]),
        "row_id": run.get("row_id"),
        "flex_route_class": label["flex_route_class"],
        "flex_route_available": label["flex_route_available"],
        "near_by100": label["near_by100"],
        "reservoir_by120": label["reservoir_by120"],
        "strict_domain_release": label["strict_domain_release"],
        "origin_rows": rows,
        "flat_features": flat,
    }


def _feature_allowed(feature: str, *, pre_window_only: bool) -> bool:
    if not pre_window_only:
        return True
    if feature.startswith("delta_"):
        return feature.startswith("delta_40_90")
    for step in PRE_WINDOW_STEPS:
        if feature.startswith(f"step{step}__"):
            return True
    return False


def _separation(
    rows: list[dict[str, Any]],
    predicate: Callable[[dict[str, Any]], bool],
    *,
    pre_window_only: bool,
) -> list[dict[str, Any]]:
    pos = [row for row in rows if predicate(row)]
    neg = [row for row in rows if not predicate(row)]
    if not pos or not neg:
        return []
    keys = sorted(set().union(*(row["flat_features"].keys() for row in rows)))
    out = []
    for key in keys:
        if not _feature_allowed(key, pre_window_only=pre_window_only):
            continue
        pos_vals = [float(row["flat_features"][key]) for row in pos if key in row["flat_features"]]
        neg_vals = [float(row["flat_features"][key]) for row in neg if key in row["flat_features"]]
        if len(pos_vals) != len(pos) or len(neg_vals) != len(neg):
            continue
        pos_mean = mean(pos_vals)
        neg_mean = mean(neg_vals)
        pooled = (np.std(pos_vals) + np.std(neg_vals) + 1e-12) / 2.0
        perfect = None
        if min(pos_vals) > max(neg_vals):
            perfect = "positive_gt_negative"
        elif max(pos_vals) < min(neg_vals):
            perfect = "positive_lt_negative"
        out.append(
            {
                "feature": key,
                "positive_mean": float(pos_mean),
                "negative_mean": float(neg_mean),
                "effect_size_rough": float(abs(pos_mean - neg_mean) / pooled),
                "perfect_separation": perfect,
                "positive_values": pos_vals,
                "negative_values": neg_vals,
            }
        )
    return sorted(out, key=lambda row: (row["perfect_separation"] is None, -float(row["effect_size_rough"])))


def _top(rows: list[dict[str, Any]], predicate: Callable[[dict[str, Any]], bool]) -> dict[str, Any]:
    pre = _separation(rows, predicate, pre_window_only=True)
    full = _separation(rows, predicate, pre_window_only=False)
    return {
        "pre_window_top": pre[:12],
        "pre_window_perfect": [row for row in pre if row["perfect_separation"]][:12],
        "full_window_top": full[:12],
        "full_window_perfect": [row for row in full if row["perfect_separation"]][:12],
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53f = _load_json(args.source_53f_summary)
    source_53j = _load_json(args.source_53j_summary)
    source_53p = _load_json(args.source_53p_summary)
    source_54f = _load_json(args.source_54f_summary)
    source_54h = _load_json(args.source_54h_summary)
    source_54i = _load_json(args.source_54i_summary)
    runs = _runs(source_53f, source_53j, source_53p, source_54f)
    labels = _labels(source_54h)
    rows = [_flat(runs[seed], labels[seed], args) for seed in sorted(labels) if seed in runs]
    route = _top(rows, lambda row: bool(row["flex_route_available"]))
    near = _top(rows, lambda row: bool(row["near_by100"]))
    reservoir = _top(rows, lambda row: bool(row["reservoir_by120"]))
    release = _top(rows, lambda row: bool(row["strict_domain_release"]))
    pre_route_perfect = route["pre_window_perfect"]
    full_route_perfect = route["full_window_perfect"]
    if pre_route_perfect:
        overall_class = "pre_window_route_origin_candidate_found_small_n"
        verdict = "step54j_pre_window_route_origin_candidate_found_small_n_non_promoting"
    elif full_route_perfect:
        overall_class = "route_origin_only_resolved_at_definition_window"
        verdict = "step54j_route_origin_only_resolved_at_definition_window_non_promoting"
    else:
        overall_class = "flexible_route_origin_unresolved"
        verdict = "step54j_flexible_route_origin_unresolved_non_promoting"
    checks = {
        "source_54i_expected_boundary": (source_54i.get("post_result_classification") or {}).get("overall_class")
        == "flexible_route_specific_but_low_abundance_boundary",
        "eleven_rows_loaded": len(rows) == 11,
        "route_origin_audit_completed": bool(route["full_window_top"]),
        "component_origin_axes_completed": bool(near["full_window_top"]) and bool(reservoir["full_window_top"]),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54JFlexibleRouteOriginAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "origin_rows": rows,
            "route_origin": route,
            "near_by100_origin": near,
            "reservoir_by120_origin": reservoir,
            "strict_release_origin_reference": release,
            "interpretation": (
                "54J treats the route-window as the object and asks what precedes it. A pre-window origin "
                "candidate would point toward a natural generator. If separation appears only inside the defining "
                "window, then the route is a good classifier but its generator remains unresolved."
            ),
            "next_step": {
                "step_id": "54K",
                "title": "Route Origin Boundary Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Classify whether the origin audit gives a generative upstream object, a definition-window "
                    "classifier only, or a component-composition boundary."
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
            "source_53f_summary": _rel(args.source_53f_summary),
            "source_53j_summary": _rel(args.source_53j_summary),
            "source_53p_summary": _rel(args.source_53p_summary),
            "source_54f_summary": _rel(args.source_54f_summary),
            "source_54h_summary": _rel(args.source_54h_summary),
            "source_54i_summary": _rel(args.source_54i_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_origin_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54J - Flexible Route Origin Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Rows: {len(rows)}",
                f"- Pre-window route separators: {len(pre_route_perfect)}",
                f"- Full-window route separators: {len(full_route_perfect)}",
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
                "pre_window_route_separator_count": len(pre_route_perfect),
                "full_window_route_separator_count": len(full_route_perfect),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54K",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
