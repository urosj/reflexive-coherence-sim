#!/usr/bin/env python3
"""P30 Step 53C: reframe Step 53 around composite event-local generation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53A_SUMMARY = (
    ROOT
    / "outputs/p30/step53a-event-local-generator-surface-inventory-v1"
    / "p30_step53a_event_local_generator_surface_inventory_summary.json"
)
SOURCE_53B_SUMMARY = (
    ROOT
    / "outputs/p30/step53b-event-local-coupled-context-discriminant-v1"
    / "p30_step53b_event_local_coupled_context_discriminant_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53c-composite-event-local-generator-reframing-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53c_composite_event_local_generator_reframing_summary_v1.json"


INTRO = """\
Step 53C reframes the first Step 53 observations.

53A found two candidate event surfaces. 53B showed that split-eligibility
onset is the first single event-local discriminant, while domain/homeostat
update is stronger but periodic and therefore cannot be the generator by
itself. The result is not a reason to optimize split onset as a proxy. It is a
reason to compose event roles: split onset marks entry into an eligible band,
domain update provides protected cadence/reset context, and later closure
births may mark downstream identity/event recoupling rather than the generator.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reframe Step 53 around composite event-local generator roles.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53a-summary", type=Path, default=SOURCE_53A_SUMMARY)
    parser.add_argument("--source-53b-summary", type=Path, default=SOURCE_53B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53c_composite_event_local_generator_reframing")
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


def _surface(rows: list[dict[str, Any]], surface_id: str) -> dict[str, Any]:
    for row in rows:
        if row.get("surface_id") == surface_id:
            return row
    raise ValueError(f"Surface not found: {surface_id}")


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summary_53a = _load_json(args.source_53a_summary)
    summary_53b = _load_json(args.source_53b_summary)
    surfaces = (summary_53a.get("post_result_classification") or {}).get("surfaces") or []
    discriminants = (summary_53b.get("post_result_classification") or {}).get("surface_discriminants") or []
    split_onset = _surface(discriminants, "split_eligibility_onset")
    domain_update = _surface(discriminants, "domain_homeostat_update")
    late_closure = _surface(surfaces, "late_closure_birth")
    split_pass = split_onset["row_class"] == "event_surface_discriminant_candidate"
    domain_periodic = domain_update["row_class"] == "periodic_event_surface_discriminant_candidate_needs_composition"
    if split_pass and domain_periodic:
        overall_class = "split_onset_discriminant_with_domain_cadence_context"
        verdict = "step53c_split_onset_discriminant_with_domain_cadence_context_non_promoting"
    else:
        overall_class = "composite_event_local_generator_reframing_unresolved"
        verdict = "step53c_composite_event_local_generator_reframing_unresolved_non_promoting"
    role_model = [
        {
            "role": "entry_surface",
            "surface": "split_eligibility_onset",
            "status": "first_single_event_local_discriminant",
            "steps": split_onset["event_steps"],
            "meaning": "Marks entry into split-eligible event bands; needs role resolution across 70, 150, and 260.",
        },
        {
            "role": "protected_cadence_context",
            "surface": "domain_homeostat_update",
            "status": "strong_but_periodic_context_axis",
            "steps": domain_update["event_steps"],
            "meaning": "Supplies protected cadence/reset context but is too periodic to be a generator alone.",
        },
        {
            "role": "downstream_recoupling_marker",
            "surface": "late_closure_birth",
            "status": late_closure["classification"],
            "steps": late_closure["steps"],
            "meaning": "Closure births are event-local but weak as immediate coupled-context transitions; they may mark consequences after the entry surface.",
        },
    ]
    checks = {
        "source_53a_loaded": bool(summary_53a),
        "source_53b_loaded": bool(summary_53b),
        "split_onset_discriminant_passed": split_pass,
        "domain_update_marked_periodic": domain_periodic,
        "late_closure_birth_available": bool(late_closure.get("steps")),
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step53CCompositeEventLocalGeneratorReframingSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "role_model": role_model,
            "interpretation": (
                "The first useful Step 53 object is composite: split onset selects entry, domain cadence "
                "sets protected event timing, and closure births may be downstream recoupling markers."
            ),
            "next_step": {
                "step_id": "53D",
                "title": "Role-Resolved Split-Onset Window Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Compare the three split-onset windows at 70, 150, and 260 to classify which onset role "
                    "is actually relevant to CA1/late-band coupled-context generation."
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
            "source_53a_summary": _rel(args.source_53a_summary),
            "source_53b_summary": _rel(args.source_53b_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53C - Composite Event-Local Generator Reframing",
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
                "next_step": "53D",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
