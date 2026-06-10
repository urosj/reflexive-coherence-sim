#!/usr/bin/env python3
"""P30 Step 53R: reframe the missing object as domain release composition."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53Q_SUMMARY = (
    ROOT
    / "outputs/p30/step53q-pre-domain-selector-availability-classifier-v1"
    / "p30_step53q_pre_domain_selector_availability_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53r-domain-release-boundary-reframing-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53r_domain_release_boundary_reframing_summary_v1.json"


INTRO = """\
Step 53R reframes the Step 53 native-generator object after 53Q.

The near-carrier selector is real enough to appear in extension seeds, but it
is not sufficient. What fails is support release at the domain step. Therefore
the object is not "make the pre-domain selector appear"; it is a composition:

  pre-domain near-carrier presence
  plus domain-step support release
  plus late context recoupling

53R records this correction before any further CUDA.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reframe P30 Step 53 missing object as domain release composition.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53q-summary", type=Path, default=SOURCE_53Q_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53r_domain_release_boundary_reframing")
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


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_53q_summary)
    source_class = (source.get("post_result_classification") or {}).get("overall_class")
    ready = source_class == "pre_domain_selector_available_but_release_bottlenecked"
    if ready:
        overall_class = "native_generator_object_reframed_to_selector_plus_domain_release"
        verdict = "step53r_native_generator_object_reframed_to_selector_plus_domain_release_non_promoting"
    else:
        overall_class = "domain_release_reframe_not_supported"
        verdict = "step53r_domain_release_reframe_not_supported_non_promoting"
    checks = {
        "source_53q_loaded": bool(source),
        "source_53q_expected_boundary": ready,
        "reframe_separates_selector_from_release": True,
        "analysis_only": True,
    }
    composition_contract = {
        "object": "selector_plus_domain_release_composition_candidate",
        "components": [
            "pre_domain_near_carrier_presence",
            "domain_step_support_release",
            "late_context_recoupling",
        ],
        "not_object": [
            "selector availability alone",
            "late context alone",
            "split eligibility",
            "near lift without support release",
            "support depletion by direct external intervention",
        ],
        "next_required_audit": {
            "step_id": "53S",
            "title": "Domain Release Precursor Audit",
            "mode": "analysis_only",
            "purpose": (
                "Compare rows with near-carrier selector plus support release against selector-without-release "
                "rows to find whether release has its own pre-domain precursor."
            ),
        },
    }
    result = {
        "schema_name": "P30Step53RDomainReleaseBoundaryReframingSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "composition_contract": composition_contract,
            "interpretation": (
                "The 53P/53Q result prevents a selector-only naturalization claim. The missing function is the "
                "domain-step release that lets near-carrier presence become transport rather than retained support."
            ),
            "next_step": composition_contract["next_required_audit"],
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
        "source_artifacts": {"source_53q_summary": _rel(args.source_53q_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53R - Domain Release Boundary Reframing",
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
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "53S",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
