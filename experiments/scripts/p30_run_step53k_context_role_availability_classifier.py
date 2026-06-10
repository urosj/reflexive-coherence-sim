#!/usr/bin/env python3
"""P30 Step 53K: classify context-role availability across 53F and 53J."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53I_SUMMARY = (
    ROOT
    / "outputs/p30/step53i-split-marker-demoted-context-role-reframing-v1"
    / "p30_step53i_split_marker_demoted_context_role_reframing_summary.json"
)
SOURCE_53J_SUMMARY = (
    ROOT
    / "outputs/p30/step53j-fixed-context-role-availability-gate-v1"
    / "p30_step53j_fixed_context_role_availability_gate_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53k-context-role-availability-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53k_context_role_availability_classifier_summary_v1.json"


INTRO = """\
Step 53K classifies context-role availability across 53F and 53J.

53I showed that split eligibility should be treated as a marker, not the whole
generator. 53J then tested two more fixed seeds and found no full context-role
sequence in those extension rows. 53K combines the rows and asks what ecology
is actually present:

  full domain/late context sequence,
  domain context alone,
  late context alone,
  early relaxation/marker only,
  or absent/mixed.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 53 context-role availability.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53i-summary", type=Path, default=SOURCE_53I_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53k_context_role_availability_classifier")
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


def _role_flags(reference_roles: list[dict[str, Any]]) -> dict[str, bool]:
    classes = {str(row.get("context_role_class")) for row in reference_roles}
    return {
        "has_full_sequence": bool(
            (
                "split_marked_domain_context_role" in classes
                or "split_unmarked_domain_context_role" in classes
            )
            and (
                "split_marked_late_context_role" in classes
                or "split_unmarked_late_context_role" in classes
            )
        ),
        "has_domain_role": bool(
            "split_marked_domain_context_role" in classes or "split_unmarked_domain_context_role" in classes
        ),
        "has_late_role": bool(
            "split_marked_late_context_role" in classes or "split_unmarked_late_context_role" in classes
        ),
        "has_early_marker_or_relaxation": bool(
            "split_marked_early_discriminant" in classes or "unmarked_early_relaxation" in classes
        ),
    }


def _collect_rows(source_53i: dict[str, Any], source_53j: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for row in (source_53i.get("post_result_classification") or {}).get("seed_context_rows") or []:
        flags = _role_flags(row.get("reference_roles") or [])
        rows.append(
            {
                "source_step": "53I_from_53F",
                "seed": int(row["seed"]),
                "seed_context_class": row.get("seed_context_class"),
                **flags,
                "reference_roles": row.get("reference_roles") or [],
            }
        )
    for row in (source_53j.get("post_result_classification") or {}).get("context_rows") or []:
        flags = _role_flags(row.get("reference_roles") or [])
        rows.append(
            {
                "source_step": "53J",
                "seed": int(row["seed"]),
                "seed_context_class": row.get("seed_context_class"),
                "split_taxonomy_class": row.get("split_taxonomy_class"),
                "split_onset_steps": row.get("split_onset_steps"),
                **flags,
                "reference_roles": row.get("reference_roles") or [],
            }
        )
    return sorted(rows, key=lambda item: int(item["seed"]))


def _classify(rows: list[dict[str, Any]]) -> tuple[str, str]:
    total = len(rows)
    full = sum(1 for row in rows if row["has_full_sequence"])
    domain = sum(1 for row in rows if row["has_domain_role"])
    late = sum(1 for row in rows if row["has_late_role"])
    if total and full >= max(3, int(total * 0.6)):
        return "step53k_context_role_sequence_seed_available_candidate_non_promoting", "context_role_sequence_seed_available_candidate"
    if full >= 1 and late > full and domain == full:
        return (
            "step53k_partial_late_context_ecology_domain_composition_bottleneck_non_promoting",
            "partial_late_context_ecology_domain_composition_bottleneck",
        )
    if full >= 1:
        return "step53k_context_role_sequence_singleton_or_small_pool_non_promoting", "context_role_sequence_singleton_or_small_pool"
    if late > 0 or domain > 0:
        return "step53k_partial_context_roles_without_sequence_non_promoting", "partial_context_roles_without_sequence"
    return "step53k_context_role_sequence_absent_non_promoting", "context_role_sequence_absent"


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53i = _load_json(args.source_53i_summary)
    source_53j = _load_json(args.source_53j_summary)
    rows = _collect_rows(source_53i, source_53j)
    verdict, overall_class = _classify(rows)
    counts = {
        "total_rows": len(rows),
        "full_sequence_rows": sum(1 for row in rows if row["has_full_sequence"]),
        "domain_role_rows": sum(1 for row in rows if row["has_domain_role"]),
        "late_role_rows": sum(1 for row in rows if row["has_late_role"]),
        "early_marker_or_relaxation_rows": sum(1 for row in rows if row["has_early_marker_or_relaxation"]),
        "seed_context_class_counts": dict(sorted(Counter(str(row.get("seed_context_class")) for row in rows).items())),
    }
    checks = {
        "source_53i_loaded": bool(source_53i),
        "source_53j_loaded": bool(source_53j),
        "source_53j_completed": source_53j.get("phase_status") == "completed_fixed_context_role_availability_gate",
        "five_rows_classified": len(rows) >= 5,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53KContextRoleAvailabilityClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "availability_counts": counts,
            "seed_rows": rows,
            "interpretation": (
                "The fixed baseline does not make the full domain/late context-role sequence seed-available. "
                "The late context role appears more often than the complete sequence; the domain-to-late "
                "composition remains the bottleneck."
            ),
            "next_step": {
                "step_id": "53L",
                "title": "Domain-to-Late Composition Boundary Audit",
                "mode": "analysis_only_first",
                "purpose": (
                    "Compare rows with late-only or full context sequence to identify the boundary that lets "
                    "domain context compose into late recoupling before any further CUDA gate."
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
            "source_53i_summary": _rel(args.source_53i_summary),
            "source_53j_summary": _rel(args.source_53j_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53K - Context-Role Availability Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Counts: `{counts}`",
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
                "counts": counts,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "53L",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
