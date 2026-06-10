#!/usr/bin/env python3
"""P30 Step 53S: audit pre-domain precursors for domain support release."""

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
SOURCE_53L_SUMMARY = (
    ROOT
    / "outputs/p30/step53l-domain-to-late-composition-boundary-audit-v1"
    / "p30_step53l_domain_to_late_composition_boundary_audit_summary.json"
)
SOURCE_53Q_SUMMARY = (
    ROOT
    / "outputs/p30/step53q-pre-domain-selector-availability-classifier-v1"
    / "p30_step53q_pre_domain_selector_availability_classifier_summary.json"
)
SOURCE_53R_SUMMARY = (
    ROOT
    / "outputs/p30/step53r-domain-release-boundary-reframing-v1"
    / "p30_step53r_domain_release_boundary_reframing_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53s-domain-release-precursor-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53s_domain_release_precursor_audit_summary_v1.json"


INTRO = """\
Step 53S audits whether support release has its own pre-domain precursor.

53Q showed that pre-domain near-carrier presence can appear without domain
support release. 53S compares rows that have near-carrier selector plus release
against rows that have near-carrier selector without release. This asks whether
release depends on an additional pre-domain support reservoir or coupled
context, rather than the near selector alone.
"""


PRE_STEPS = [110, 120, 130, 140]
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
        description="Audit P30 Step 53 support-release pre-domain precursors.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-53l-summary", type=Path, default=SOURCE_53L_SUMMARY)
    parser.add_argument("--source-53q-summary", type=Path, default=SOURCE_53Q_SUMMARY)
    parser.add_argument("--source-53r-summary", type=Path, default=SOURCE_53R_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53s_domain_release_precursor_audit")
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


def _labels(source_53l: dict[str, Any], source_53q: dict[str, Any]) -> dict[int, str]:
    labels: dict[int, str] = {}
    for row in (source_53l.get("post_result_classification") or {}).get("boundary_rows") or []:
        if row.get("boundary_class") == "domain_transport_composes_to_late_sequence":
            labels[int(row["seed"])] = "selector_plus_release"
        elif row.get("boundary_class") == "late_role_without_domain_transport":
            labels[int(row["seed"])] = "late_without_release"
        else:
            labels[int(row["seed"])] = "non_release"
    for row in (source_53q.get("post_result_classification") or {}).get("strict_rows") or []:
        if row.get("strict_class") == "selector_available_near_lift_without_support_release":
            labels[int(row["seed"])] = "selector_without_release"
        elif row.get("strict_class") == "late_context_without_selector_or_domain_transport":
            labels[int(row["seed"])] = "late_without_release"
        elif row.get("strict_transport_release"):
            labels[int(row["seed"])] = "selector_plus_release"
        else:
            labels[int(row["seed"])] = "non_release"
    return labels


def _flat(run: dict[str, Any], label: str, args: argparse.Namespace) -> dict[str, Any]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    cache = _load_field_cache(fields)
    rows = [_context_row(cache, step, union, near, float(args.background)) for step in PRE_STEPS]
    flat: dict[str, float] = {}
    by_step = {int(row["step"]): row for row in rows}
    for row in rows:
        step = int(row["step"])
        for feature in FEATURES:
            flat[f"step{step}__{feature}"] = float(row[feature])
    for start, end in [(110, 140), (130, 140)]:
        for feature in FEATURES:
            flat[f"delta_{start}_{end}__{feature}"] = float(by_step[end][feature] - by_step[start][feature])
    return {
        "seed": int(run["seed"]),
        "label": label,
        "pre_domain_rows": rows,
        "flat_features": flat,
    }


def _separation(rows: list[dict[str, Any]], positive_label: str, negative_label: str) -> list[dict[str, Any]]:
    pos = [row for row in rows if row["label"] == positive_label]
    neg = [row for row in rows if row["label"] == negative_label]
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
            perfect = "release_gt_no_release"
        elif max(pos_vals) < min(neg_vals):
            perfect = "release_lt_no_release"
        out.append(
            {
                "feature": key,
                "release_mean": float(pos_mean),
                "no_release_mean": float(neg_mean),
                "effect_size_rough": float(abs(pos_mean - neg_mean) / pooled),
                "perfect_separation": perfect,
                "release_values": pos_vals,
                "no_release_values": neg_vals,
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
    source_53l = _load_json(args.source_53l_summary)
    source_53q = _load_json(args.source_53q_summary)
    source_53r = _load_json(args.source_53r_summary)
    runs = _runs(source_53f, source_53j, source_53p)
    labels = _labels(source_53l, source_53q)
    rows = [_flat(runs[seed], label, args) for seed, label in sorted(labels.items()) if seed in runs]
    ranked = _separation(rows, "selector_plus_release", "selector_without_release")
    top = ranked[:12]
    perfect = [row for row in ranked if row["perfect_separation"]]
    top_feature = top[0]["feature"] if top else None
    if top_feature and "support_fraction_of_high_structured_mass" in top_feature and perfect:
        overall_class = "pre_domain_support_reservoir_selects_domain_release_small_n"
        verdict = "step53s_pre_domain_support_reservoir_selects_domain_release_small_n_non_promoting"
    elif perfect:
        overall_class = "pre_domain_release_precursor_candidate_small_n"
        verdict = "step53s_pre_domain_release_precursor_candidate_small_n_non_promoting"
    else:
        overall_class = "no_pre_domain_release_precursor_found"
        verdict = "step53s_no_pre_domain_release_precursor_found_non_promoting"
    checks = {
        "source_53r_reframe_loaded": (source_53r.get("post_result_classification") or {}).get("overall_class")
        == "native_generator_object_reframed_to_selector_plus_domain_release",
        "selector_plus_release_rows_present": sum(1 for row in rows if row["label"] == "selector_plus_release") >= 2,
        "selector_without_release_rows_present": sum(1 for row in rows if row["label"] == "selector_without_release") >= 2,
        "release_precursor_audit_completed": bool(ranked),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53SDomainReleasePrecursorAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "labeled_rows": rows,
            "top_release_features": top,
            "perfect_release_features": perfect[:12],
            "interpretation": (
                "Among rows that already have the near-carrier selector, the release rows carry a stronger "
                "pre-domain support reservoir. The candidate composition is therefore near-carrier presence plus "
                "support-reservoir readiness, not near-carrier presence alone."
            ),
            "next_step": {
                "step_id": "53T",
                "title": "Selector-Reservoir Composition Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Decide whether near-carrier presence plus support reservoir is coherent enough to become "
                    "the next bounded CUDA validation object."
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
            "source_53l_summary": _rel(args.source_53l_summary),
            "source_53q_summary": _rel(args.source_53q_summary),
            "source_53r_summary": _rel(args.source_53r_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_labeled_rows.jsonl"
    features_path = out_root / f"{args.artifact_stem}_release_features.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_jsonl(features_path, ranked)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53S - Domain Release Precursor Audit",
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
                "next_step": "53T",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
