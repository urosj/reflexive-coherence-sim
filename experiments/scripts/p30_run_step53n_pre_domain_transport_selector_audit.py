#!/usr/bin/env python3
"""P30 Step 53N: audit pre-domain selectors for domain transport."""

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
SOURCE_53L_SUMMARY = (
    ROOT
    / "outputs/p30/step53l-domain-to-late-composition-boundary-audit-v1"
    / "p30_step53l_domain_to_late_composition_boundary_audit_summary.json"
)
SOURCE_53M_SUMMARY = (
    ROOT
    / "outputs/p30/step53m-domain-transport-native-generator-design-v1"
    / "p30_step53m_domain_transport_native_generator_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53n-pre-domain-transport-selector-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53n_pre_domain_transport_selector_audit_summary_v1.json"


INTRO = """\
Step 53N audits whether the 53L transport boundary has a pre-domain selector.

The selector must be measured before the domain update at step 150. If the only
separating feature is the domain-step transport itself, the branch has no
native generator yet and should not launch another CUDA validation. If a
pre-domain coupled-context feature separates full-sequence rows from non-full
rows, then the next CUDA gate can validate selector availability rather than
tuning transport.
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
        description="Audit pre-domain selector features for Step 53 transport.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53l-summary", type=Path, default=SOURCE_53L_SUMMARY)
    parser.add_argument("--source-53m-summary", type=Path, default=SOURCE_53M_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53n_pre_domain_transport_selector_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _run_by_seed(source_53f: dict[str, Any], source_53j: dict[str, Any]) -> dict[int, dict[str, Any]]:
    runs: dict[int, dict[str, Any]] = {}
    for source_name, source in [("53F", source_53f), ("53J", source_53j)]:
        for run in source.get("prepare_runs") or []:
            if run.get("status") == "pass" and run.get("field_dump"):
                rows = dict(run)
                rows["source_step"] = source_name
                runs[int(run["seed"])] = rows
    return runs


def _outcome_by_seed(source_53l: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {
        int(row["seed"]): row
        for row in (source_53l.get("post_result_classification") or {}).get("boundary_rows") or []
    }


def _seed_pre_rows(run: dict[str, Any], outcome: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    cache = _load_field_cache(fields)
    available_steps = {int(step) for step in fields["post_core_pre_closure__C_field__steps"].tolist()}
    rows = [
        _context_row(cache, step, union, near, float(args.background))
        for step in PRE_STEPS
        if step in available_steps
    ]
    by_step = {int(row["step"]): row for row in rows}
    deltas: dict[str, float] = {}
    for start, end in [(110, 140), (130, 140)]:
        if start in by_step and end in by_step:
            for feature in FEATURES:
                deltas[f"delta_{start}_{end}__{feature}"] = float(by_step[end][feature] - by_step[start][feature])
    flat: dict[str, Any] = {}
    for row in rows:
        step = int(row["step"])
        for feature in FEATURES:
            flat[f"step{step}__{feature}"] = row[feature]
    return {
        "seed": int(run["seed"]),
        "source_step": run.get("source_step"),
        "has_full_sequence": bool(outcome.get("has_full_sequence")),
        "has_domain_role": bool(outcome.get("has_domain_role")),
        "has_late_role": bool(outcome.get("has_late_role")),
        "boundary_class": outcome.get("boundary_class"),
        "pre_domain_rows": rows,
        "flat_features": {**flat, **deltas},
    }


def _separation(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    full = [row for row in rows if row["has_full_sequence"]]
    non_full = [row for row in rows if not row["has_full_sequence"]]
    if not full or not non_full:
        return []
    keys = sorted(set().union(*(row["flat_features"].keys() for row in rows)))
    out = []
    for key in keys:
        full_vals = [float(row["flat_features"][key]) for row in full if key in row["flat_features"]]
        non_vals = [float(row["flat_features"][key]) for row in non_full if key in row["flat_features"]]
        if len(full_vals) != len(full) or len(non_vals) != len(non_full):
            continue
        full_mean = mean(full_vals)
        non_mean = mean(non_vals)
        pooled = (np.std(full_vals) + np.std(non_vals) + 1e-12) / 2.0
        effect = float(abs(full_mean - non_mean) / pooled)
        perfect_direction = None
        if min(full_vals) > max(non_vals):
            perfect_direction = "full_gt_non_full"
        elif max(full_vals) < min(non_vals):
            perfect_direction = "full_lt_non_full"
        out.append(
            {
                "feature": key,
                "full_mean": float(full_mean),
                "non_full_mean": float(non_mean),
                "effect_size_rough": effect,
                "perfect_separation": perfect_direction,
                "full_values": full_vals,
                "non_full_values": non_vals,
            }
        )
    return sorted(
        out,
        key=lambda row: (
            row["perfect_separation"] is None,
            -float(row["effect_size_rough"]),
        ),
    )


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53f = _load_json(args.source_53f_summary)
    source_53j = _load_json(args.source_53j_summary)
    source_53l = _load_json(args.source_53l_summary)
    source_53m = _load_json(args.source_53m_summary)
    runs = _run_by_seed(source_53f, source_53j)
    outcomes = _outcome_by_seed(source_53l)
    rows = [_seed_pre_rows(runs[seed], outcomes[seed], args) for seed in sorted(outcomes) if seed in runs]
    ranked = _separation(rows)
    perfect = [row for row in ranked if row["perfect_separation"]]
    top = ranked[:12]
    if perfect:
        overall_class = "pre_domain_selector_candidate_found_small_n"
        verdict = "step53n_pre_domain_selector_candidate_found_small_n_non_promoting"
    elif top and float(top[0]["effect_size_rough"]) > 3.0:
        overall_class = "pre_domain_selector_suggested_no_perfect_small_n"
        verdict = "step53n_pre_domain_selector_suggested_no_perfect_small_n_non_promoting"
    else:
        overall_class = "no_pre_domain_selector_found_for_transport_boundary"
        verdict = "step53n_no_pre_domain_selector_found_for_transport_boundary_non_promoting"
    checks = {
        "source_53m_design_loaded": (source_53m.get("post_result_classification") or {}).get("overall_class")
        == "domain_transport_native_generator_design_defined",
        "five_seed_rows_loaded": len(rows) >= 5,
        "pre_domain_only": True,
        "separation_audit_completed": bool(ranked),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53NPreDomainTransportSelectorAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "seed_pre_domain_rows": rows,
            "top_selector_features": top,
            "perfect_selector_features": perfect[:12],
            "interpretation": (
                "53N audits only pre-domain fields. A candidate here is not promotion; it is a small-N selector "
                "surface that can guide a bounded availability gate if it is coherent rather than a broad proxy."
            ),
            "next_step": {
                "step_id": "53O",
                "title": "Pre-Domain Selector Coherence Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Decide whether the top 53N selector features are coherent enough to justify a CUDA gate, "
                    "or whether the branch should close as transport outcome without native selector."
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
            "source_53l_summary": _rel(args.source_53l_summary),
            "source_53m_summary": _rel(args.source_53m_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_pre_domain_rows.jsonl"
    features_path = out_root / f"{args.artifact_stem}_selector_features.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_jsonl(features_path, ranked)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53N - Pre-Domain Transport Selector Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Top feature: `{top[0]['feature'] if top else None}`",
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
                "top_feature": top[0]["feature"] if top else None,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "53O",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
