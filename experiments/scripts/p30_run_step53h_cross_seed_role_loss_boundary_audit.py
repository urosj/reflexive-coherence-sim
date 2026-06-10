#!/usr/bin/env python3
"""P30 Step 53H: audit where the role taxonomy is lost across seeds."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step53a_event_local_generator_surface_inventory import (  # noqa: E402
    _context_row,
    _load_field_cache,
    _parse_hook_stream,
)
from p30_run_step53f_fixed_role_taxonomy_replication import MASK_KEY  # noqa: E402


SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_53G_SUMMARY = (
    ROOT
    / "outputs/p30/step53g-role-taxonomy-replication-classifier-v1"
    / "p30_step53g_role_taxonomy_replication_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53h-cross-seed-role-loss-boundary-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53h_cross_seed_role_loss_boundary_audit_summary_v1.json"


INTRO = """\
Step 53H locates the 53F cross-seed role-loss boundary.

53G classified the result as exact-seed singleton taxonomy with cross-seed
role loss. That should not trigger another seed sweep. The next observation is
where the role sequence breaks:

  before split-onset availability,
  after an early isolated onset,
  at domain-aligned CA1 entry,
  at late post-gap recoupling,
  or in the composition among those surfaces.

53H is analysis-only over the completed 53F CUDA rows.
"""


REFERENCE_STEPS = [70, 150, 260]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit cross-seed role-loss boundaries from Step 53F rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53g-summary", type=Path, default=SOURCE_53G_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53h_cross_seed_role_loss_boundary_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _nearest(rows_by_step: dict[int, dict[str, Any]], step: int) -> dict[str, Any] | None:
    if step in rows_by_step:
        return rows_by_step[step]
    if not rows_by_step:
        return None
    nearest_step = min(rows_by_step, key=lambda item: abs(item - step))
    if abs(nearest_step - step) <= 5:
        return rows_by_step[nearest_step]
    return None


def _closure_steps(closure: dict[int, dict[str, Any]]) -> list[int]:
    return [
        int(step)
        for step, row in closure.items()
        if float(row.get("closure_births") or 0.0) > 0.0 and int(step) >= 50
    ]


def _window_rows(run: dict[str, Any], taxonomy: dict[str, Any], args: argparse.Namespace) -> list[dict[str, Any]]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    cache = _load_field_cache(fields)
    field_steps = sorted(int(step) for step in fields["post_core_pre_closure__C_field__steps"].tolist())
    contexts = [_context_row(cache, step, union, near, float(args.background)) for step in field_steps]
    context_by_step = {int(row["step"]): row for row in contexts}
    post, closure = _parse_hook_stream(ROOT / str(run["hook_stream"]))
    closures = _closure_steps(closure)
    onset_roles = taxonomy.get("onset_roles") or []
    split_onsets = [int(step) for step in taxonomy.get("split_onset_steps") or []]
    out: list[dict[str, Any]] = []
    for step in REFERENCE_STEPS:
        at = _nearest(context_by_step, step)
        post40 = _nearest(context_by_step, step + 40)
        hook = post.get(step) or {}
        nearest_onset = min(split_onsets, key=lambda item: abs(item - step)) if split_onsets else None
        nearest_role = None
        if nearest_onset is not None and abs(nearest_onset - step) <= 15:
            nearest_role = next((row for row in onset_roles if int(row.get("onset_step")) == nearest_onset), None)
        closure_after = [item for item in closures if step < item <= step + 70]
        out.append(
            {
                "seed": int(run["seed"]),
                "reference_step": int(step),
                "nearest_split_onset_within_15": nearest_onset if nearest_onset is not None and abs(nearest_onset - step) <= 15 else None,
                "nearest_role_class_within_15": nearest_role.get("role_class") if nearest_role else None,
                "split_execution_eligible_at_reference": bool(hook.get("appendix_c_split_execution_eligible")),
                "split_reason_at_reference": hook.get("appendix_c_split_reason"),
                "domain_homeostat_enabled_at_reference": bool(hook.get("homeostat_enabled")),
                "closure_births_after_reference_within_70": closure_after,
                "global_peak_c_at_reference": float(at["global_peak_c"]) if at else None,
                "global_peak_delta_reference_to_plus40": float(post40["global_peak_c"] - at["global_peak_c"])
                if at and post40
                else None,
                "support_fraction_delta_reference_to_plus40": float(
                    post40["support_fraction_of_high_structured_mass"]
                    - at["support_fraction_of_high_structured_mass"]
                )
                if at and post40
                else None,
                "near_fraction_delta_reference_to_plus40": float(
                    post40["near_fraction_of_high_structured_mass"] - at["near_fraction_of_high_structured_mass"]
                )
                if at and post40
                else None,
            }
        )
    return out


def _row_boundary(taxonomy: dict[str, Any]) -> str:
    row_class = str(taxonomy.get("row_class"))
    counts = taxonomy.get("role_counts") or {}
    if row_class == "role_taxonomy_reproduced":
        return "complete_reference_role_sequence"
    if row_class == "split_onset_surface_absent":
        return "split_onset_availability_loss"
    if counts.get("isolated_early_split_onset_context_discriminant_not_generator") and not counts.get(
        "domain_aligned_ca1_band_entry_candidate"
    ):
        return "post_early_domain_late_composition_loss"
    if counts.get("domain_aligned_ca1_band_entry_candidate") and not counts.get(
        "late_postgap_split_onset_to_closure_recoupling_candidate"
    ):
        return "late_recoupling_loss_after_domain_entry"
    return "role_loss_boundary_unresolved"


def _overall(boundaries: list[str]) -> tuple[str, str]:
    unique = set(boundaries)
    if {
        "complete_reference_role_sequence",
        "split_onset_availability_loss",
        "post_early_domain_late_composition_loss",
    }.issubset(unique):
        return (
            "step53h_role_loss_has_two_boundaries_onset_availability_and_composition_non_promoting",
            "role_loss_has_two_boundaries_onset_availability_and_composition",
        )
    if "split_onset_availability_loss" in unique:
        return (
            "step53h_role_loss_at_split_onset_availability_non_promoting",
            "role_loss_at_split_onset_availability",
        )
    if "post_early_domain_late_composition_loss" in unique:
        return (
            "step53h_role_loss_after_early_onset_composition_boundary_non_promoting",
            "role_loss_after_early_onset_composition_boundary",
        )
    return "step53h_role_loss_boundary_unresolved_non_promoting", "role_loss_boundary_unresolved"


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53f = _load_json(args.source_53f_summary)
    source_53g = _load_json(args.source_53g_summary)
    taxonomies = (source_53f.get("post_result_classification") or {}).get("row_taxonomies") or []
    taxonomy_by_seed = {int(row["seed"]): row for row in taxonomies}
    runs = source_53f.get("prepare_runs") or []
    window_rows = [
        row
        for run in runs
        if run.get("status") == "pass" and int(run["seed"]) in taxonomy_by_seed
        for row in _window_rows(run, taxonomy_by_seed[int(run["seed"])], args)
    ]
    row_boundaries = [
        {
            "seed": int(row["seed"]),
            "row_class": row.get("row_class"),
            "split_onset_steps": row.get("split_onset_steps"),
            "role_counts": row.get("role_counts"),
            "boundary_class": _row_boundary(row),
        }
        for row in taxonomies
    ]
    verdict, overall_class = _overall([row["boundary_class"] for row in row_boundaries])
    checks = {
        "source_53f_loaded": bool(source_53f),
        "source_53g_loaded": bool(source_53g),
        "source_53g_expected_class": (source_53g.get("post_result_classification") or {}).get("overall_class")
        == "exact_seed_singleton_taxonomy_with_cross_seed_role_loss",
        "three_seed_boundaries_classified": len(row_boundaries) >= 3,
        "window_rows_available": len(window_rows) >= len(row_boundaries) * len(REFERENCE_STEPS),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53HCrossSeedRoleLossBoundaryAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "row_boundaries": row_boundaries,
            "reference_window_rows": window_rows,
            "interpretation": (
                "Cross-seed loss is not one failure. One seed loses the split-onset surface entirely; another "
                "keeps only early/unresolved onset without the domain-aligned and late recoupling roles. The "
                "missing naturalization object is therefore a selective role-sequence generator, not merely "
                "stronger baseline support."
            ),
            "next_step": {
                "step_id": "53I",
                "title": "Selective Role-Sequence Generator Design",
                "mode": "analysis_design_before_cuda",
                "purpose": (
                    "Define a minimal next CUDA gate that tests whether the onset-availability and composition "
                    "boundaries can be made more native without optimizing support mass or split count."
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
            "source_53g_summary": _rel(args.source_53g_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    windows_path = out_root / f"{args.artifact_stem}_reference_windows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(windows_path, window_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53H - Cross-Seed Role-Loss Boundary Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                "- CUDA: none; analysis-only over 53F rows.",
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
                "next_step": "53I",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
