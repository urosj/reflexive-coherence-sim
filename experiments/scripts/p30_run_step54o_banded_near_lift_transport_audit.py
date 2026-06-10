#!/usr/bin/env python3
"""P30 Step 54O: banded audit of near-lift transport/capture."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step53a_event_local_generator_surface_inventory import _cached_field, _load_field_cache  # noqa: E402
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
SOURCE_54N_SUMMARY = (
    ROOT
    / "outputs/p30/step54n-near-lift-generator-boundary-reframe-v1"
    / "p30_step54n_near_lift_generator_boundary_reframe_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54o-banded-near-lift-transport-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54o_banded_near_lift_transport_audit_summary_v1.json"


INTRO = """\
Step 54O measures the near-lift as a banded spatial process.

54N reframed the missing generator as local carrier routing or capture. 54O
therefore stops asking for one more scalar threshold and asks where the
structured mass moves between steps 70 and 100:

  support mask,
  inner-near band,
  outer-near band,
  far ring,
  background.

This remains analysis-only. The purpose is to classify the observed transport
shape before deciding whether a later CUDA validation is justified.
"""


STEPS = [70, 80, 90, 100]
BANDS = ["support", "inner_near", "outer_near", "far_ring", "background"]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 54O banded near-lift transport audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-54f-summary", type=Path, default=SOURCE_54F_SUMMARY)
    parser.add_argument("--source-54h-summary", type=Path, default=SOURCE_54H_SUMMARY)
    parser.add_argument("--source-54n-summary", type=Path, default=SOURCE_54N_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54o_banded_near_lift_transport_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--outer-radius", type=int, default=20)
    parser.add_argument("--far-radius", type=int, default=40)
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
            "strict_domain_release": bool(row.get("strict_domain_release")),
        }
    return labels


def _band_masks(union: np.ndarray, args: argparse.Namespace) -> dict[str, np.ndarray]:
    inner = np.asarray(_dilate_mask(union, int(args.inner_radius)), dtype=bool)
    outer = np.asarray(_dilate_mask(union, int(args.outer_radius)), dtype=bool)
    far = np.asarray(_dilate_mask(union, int(args.far_radius)), dtype=bool)
    return {
        "support": union,
        "inner_near": inner & ~union,
        "outer_near": outer & ~inner,
        "far_ring": far & ~outer,
        "background": ~far,
    }


def _band_row(cache: dict[str, Any], masks: dict[str, np.ndarray], step: int, background: float) -> dict[str, Any]:
    c = _cached_field(cache, "post_core_pre_closure__C_field", step)
    high = np.clip(c - background, 0.0, None)
    total = float(np.sum(high)) + 1e-12
    row: dict[str, Any] = {"step": int(step)}
    for name, mask in masks.items():
        row[f"{name}_high_fraction"] = float(np.sum(high[mask]) / total)
        row[f"{name}_mean_c"] = float(np.mean(c[mask]))
        row[f"{name}_peak_c"] = float(np.max(c[mask])) if np.any(mask) else 0.0
    return row


def _audit_run(run: dict[str, Any], label: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks_npz = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks_npz[MASK_KEY], dtype=bool)
    bands = _band_masks(union, args)
    cache = _load_field_cache(fields)
    rows = [_band_row(cache, bands, step, float(args.background)) for step in STEPS]
    by_step = {int(row["step"]): row for row in rows}
    deltas = {
        f"{band}_high_fraction_delta_70_100": float(
            by_step[100][f"{band}_high_fraction"] - by_step[70][f"{band}_high_fraction"]
        )
        for band in BANDS
    }
    support_delta = deltas["support_high_fraction_delta_70_100"]
    inner_delta = deltas["inner_near_high_fraction_delta_70_100"]
    outer_delta = deltas["outer_near_high_fraction_delta_70_100"]
    far_delta = deltas["far_ring_high_fraction_delta_70_100"]
    background_delta = deltas["background_high_fraction_delta_70_100"]
    if inner_delta > 0 and outer_delta > 0 and support_delta > 0 and background_delta <= 0:
        transport_class = "support_near_coamplification_local_capture"
    elif inner_delta > 0 and outer_delta > 0 and support_delta < 0:
        transport_class = "support_to_near_spillover"
    elif inner_delta > 0 and outer_delta > 0 and (far_delta > 0 or background_delta > 0):
        transport_class = "broad_or_global_near_lift"
    elif inner_delta > 0 or outer_delta > 0:
        transport_class = "partial_near_band_lift"
    else:
        transport_class = "near_band_lift_absent"
    return {
        "seed": int(run["seed"]),
        "row_id": run.get("row_id"),
        "flex_route_class": label["flex_route_class"],
        "flex_route_available": label["flex_route_available"],
        "strict_domain_release": label["strict_domain_release"],
        "band_rows": rows,
        "band_deltas": deltas,
        "transport_class": transport_class,
    }


def _mean_delta(rows: list[dict[str, Any]], key: str) -> float:
    return float(np.mean([float(row["band_deltas"][key]) for row in rows])) if rows else 0.0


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
    source_54n = _load_json(args.source_54n_summary)
    runs = _runs(source_53f, source_53j, source_53p, source_54f)
    labels = _labels(source_54h)
    rows = [_audit_run(runs[seed], labels[seed], args) for seed in sorted(labels) if seed in runs]
    route_rows = [row for row in rows if row["flex_route_available"]]
    non_route = [row for row in rows if not row["flex_route_available"]]
    class_counts: dict[str, int] = {}
    for row in rows:
        class_counts[row["transport_class"]] = class_counts.get(row["transport_class"], 0) + 1
    route_classes = {row["transport_class"] for row in route_rows}
    if route_rows and route_classes == {"support_near_coamplification_local_capture"}:
        overall_class = "near_lift_local_capture_candidate"
        verdict = "step54o_near_lift_local_capture_candidate_non_promoting"
    elif route_rows and any("spillover" in row["transport_class"] for row in route_rows):
        overall_class = "near_lift_spillover_candidate"
        verdict = "step54o_near_lift_spillover_candidate_non_promoting"
    elif route_rows:
        overall_class = "near_lift_transport_shape_mixed"
        verdict = "step54o_near_lift_transport_shape_mixed_non_promoting"
    else:
        overall_class = "near_lift_transport_unresolved"
        verdict = "step54o_near_lift_transport_unresolved_non_promoting"
    checks = {
        "source_54n_expected_reframe": (source_54n.get("post_result_classification") or {}).get("overall_class")
        == "near_lift_generator_reframed_to_local_carrier_routing",
        "band_rows_loaded": len(rows) == 11,
        "route_rows_have_transport_class": len(route_rows) == 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54OBandedNearLiftTransportAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "transport_rows": rows,
            "transport_class_counts": dict(sorted(class_counts.items())),
            "route_mean_deltas": {
                key: _mean_delta(route_rows, key)
                for key in [
                    "support_high_fraction_delta_70_100",
                    "inner_near_high_fraction_delta_70_100",
                    "outer_near_high_fraction_delta_70_100",
                    "far_ring_high_fraction_delta_70_100",
                    "background_high_fraction_delta_70_100",
                ]
            },
            "non_route_mean_deltas": {
                key: _mean_delta(non_route, key)
                for key in [
                    "support_high_fraction_delta_70_100",
                    "inner_near_high_fraction_delta_70_100",
                    "outer_near_high_fraction_delta_70_100",
                    "far_ring_high_fraction_delta_70_100",
                    "background_high_fraction_delta_70_100",
                ]
            },
            "interpretation": (
                "The banded audit distinguishes local capture/co-amplification from simple support-to-near "
                "spillover. This tells us whether the missing generator should be treated as a local carrier "
                "capture process or a broader support redistribution problem."
            ),
            "next_step": {
                "step_id": "54P",
                "title": "Transport Shape Boundary Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Classify whether the banded transport shape is specific enough to define a naturalization "
                    "target, or whether Step 54 should close as a diagnostic ladder."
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
            "source_54n_summary": _rel(args.source_54n_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_transport_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54O - Banded Near-Lift Transport Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Transport class counts: {dict(sorted(class_counts.items()))}",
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
                "transport_class_counts": dict(sorted(class_counts.items())),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54P",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
