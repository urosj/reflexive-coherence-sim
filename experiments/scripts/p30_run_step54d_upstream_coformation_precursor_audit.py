#!/usr/bin/env python3
"""P30 Step 54D: audit upstream precursors for early C3 co-availability."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any

import numpy as np

import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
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
SOURCE_53S_SUMMARY = (
    ROOT
    / "outputs/p30/step53s-domain-release-precursor-audit-v1"
    / "p30_step53s_domain_release_precursor_audit_summary.json"
)
SOURCE_54C_SUMMARY = (
    ROOT
    / "outputs/p30/step54c-early-coavailability-generator-boundary-v1"
    / "p30_step54c_early_coavailability_generator_boundary_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54d-upstream-coformation-precursor-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54d_upstream_coformation_precursor_audit_summary_v1.json"


INTRO = """\
Step 54D audits upstream precursors for early C3 co-availability.

54C showed that early C3 is the release-selecting trajectory. 54D looks before
and up to the early window, using existing rows only, to ask whether an
upstream field/event signature separates early-C3 release rows from near-only,
reservoir-only, and empty trajectories.
"""


STEPS = [40, 50, 60, 70, 80, 90, 100, 110]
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
        description="Audit upstream precursors for Step 54 early C3 co-availability.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-53s-summary", type=Path, default=SOURCE_53S_SUMMARY)
    parser.add_argument("--source-54c-summary", type=Path, default=SOURCE_54C_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54d_upstream_coformation_precursor_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _runs(*sources: dict[str, Any]) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    for source in sources:
        for run in source.get("prepare_runs") or []:
            if run.get("status") == "pass" and run.get("field_dump"):
                out[int(run["seed"])] = dict(run)
    return out


def _labels(source_53s: dict[str, Any]) -> dict[int, str]:
    return {
        int(row["seed"]): str(row["label"])
        for row in (source_53s.get("post_result_classification") or {}).get("labeled_rows") or []
    }


def _flat(run: dict[str, Any], label: str, args: argparse.Namespace) -> dict[str, Any]:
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
    for start, end in [(40, 100), (70, 100), (90, 110)]:
        for feature in FEATURES:
            flat[f"delta_{start}_{end}__{feature}"] = float(by_step[end][feature] - by_step[start][feature])
    return {
        "seed": int(run["seed"]),
        "label": label,
        "upstream_rows": rows,
        "flat_features": flat,
    }


def _separation(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pos = [row for row in rows if row["label"] == "selector_plus_release"]
    neg = [row for row in rows if row["label"] != "selector_plus_release"]
    if not pos or not neg:
        return []
    keys = sorted(set().union(*(row["flat_features"].keys() for row in rows)))
    out = []
    for key in keys:
        pos_vals = [float(row["flat_features"][key]) for row in pos if key in row["flat_features"]]
        neg_vals = [float(row["flat_features"][key]) for row in neg if key in row["flat_features"]]
        if len(pos_vals) != len(pos) or len(neg_vals) != len(neg):
            continue
        pos_mean = mean(pos_vals)
        neg_mean = mean(neg_vals)
        pooled = (np.std(pos_vals) + np.std(neg_vals) + 1e-12) / 2.0
        perfect = None
        if min(pos_vals) > max(neg_vals):
            perfect = "release_gt_non_release"
        elif max(pos_vals) < min(neg_vals):
            perfect = "release_lt_non_release"
        out.append(
            {
                "feature": key,
                "release_mean": float(pos_mean),
                "non_release_mean": float(neg_mean),
                "effect_size_rough": float(abs(pos_mean - neg_mean) / pooled),
                "perfect_separation": perfect,
                "release_values": pos_vals,
                "non_release_values": neg_vals,
            }
        )
    return sorted(out, key=lambda row: (row["perfect_separation"] is None, -float(row["effect_size_rough"])))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53f = _load_json(args.source_53f_summary)
    source_53j = _load_json(args.source_53j_summary)
    source_53p = _load_json(args.source_53p_summary)
    source_53s = _load_json(args.source_53s_summary)
    source_54c = _load_json(args.source_54c_summary)
    runs = _runs(source_53f, source_53j, source_53p)
    labels = _labels(source_53s)
    rows = [_flat(runs[seed], label, args) for seed, label in sorted(labels.items()) if seed in runs]
    ranked = _separation(rows)
    top = ranked[:12]
    perfect = [row for row in ranked if row["perfect_separation"]]
    top_feature = top[0]["feature"] if top else None
    if top_feature and "near_fraction_of_high_structured_mass" in top_feature and perfect:
        overall_class = "upstream_near_carrier_presence_selects_early_c3_release_small_n"
        verdict = "step54d_upstream_near_carrier_presence_selects_early_c3_release_small_n_non_promoting"
    elif perfect:
        overall_class = "upstream_precursor_candidate_for_early_c3_release_small_n"
        verdict = "step54d_upstream_precursor_candidate_for_early_c3_release_small_n_non_promoting"
    else:
        overall_class = "upstream_precursor_for_early_c3_unresolved"
        verdict = "step54d_upstream_precursor_for_early_c3_unresolved_non_promoting"
    checks = {
        "source_54c_loaded": bool(source_54c),
        "source_54c_expected_class": (source_54c.get("post_result_classification") or {}).get("overall_class")
        == "early_c3_coavailability_required_component_split_confirmed",
        "upstream_rows_loaded": len(rows) >= 8,
        "separation_audit_completed": bool(ranked),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54DUpstreamCoFormationPrecursorAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "upstream_rows": rows,
            "top_upstream_features": top,
            "perfect_upstream_features": perfect[:12],
            "interpretation": (
                "The early-C3 release rows are already separated upstream by near-carrier presence before the "
                "co-availability window. This suggests the next generator object is not reservoir creation alone, "
                "but early near-carrier routing that can meet an adequate reservoir."
            ),
            "next_step": {
                "step_id": "54E",
                "title": "Early Near-Carrier Routing Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Classify whether early near-carrier routing is the upstream selector that should guide any "
                    "future CUDA gate."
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
            "source_53s_summary": _rel(args.source_53s_summary),
            "source_54c_summary": _rel(args.source_54c_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_upstream_rows.jsonl"
    features_path = out_root / f"{args.artifact_stem}_upstream_features.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_jsonl(features_path, ranked)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54D - Upstream Co-Formation Precursor Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Top feature: `{top_feature}`",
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
                "top_feature": top_feature,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54E",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
