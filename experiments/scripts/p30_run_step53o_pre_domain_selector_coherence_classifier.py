#!/usr/bin/env python3
"""P30 Step 53O: classify coherence of the pre-domain selector."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53N_SUMMARY = (
    ROOT
    / "outputs/p30/step53n-pre-domain-transport-selector-audit-v1"
    / "p30_step53n_pre_domain_transport_selector_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53o-pre-domain-selector-coherence-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53o_pre_domain_selector_coherence_classifier_summary_v1.json"


INTRO = """\
Step 53O classifies whether the 53N pre-domain selector is coherent enough for
a bounded CUDA gate.

The guard is important: a selector is useful only if it is a reusable
pre-domain function, not merely a single separating scalar. 53O checks whether
the same class of feature appears across multiple pre-domain steps and whether
it distinguishes the full sequence from the late-only row.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 53N pre-domain selector coherence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53n-summary", type=Path, default=SOURCE_53N_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53o_pre_domain_selector_coherence_classifier")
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


def _near_features(features: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        row
        for row in features
        if "near_fraction_of_high_structured_mass" in str(row.get("feature"))
        and row.get("perfect_separation") == "full_gt_non_full"
    ]


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_53n_summary)
    post = source.get("post_result_classification") or {}
    top = post.get("top_selector_features") or []
    perfect = post.get("perfect_selector_features") or []
    near = _near_features(perfect)
    steps = sorted(
        {
            int(str(row["feature"]).split("__", 1)[0].replace("step", ""))
            for row in near
            if str(row.get("feature", "")).startswith("step")
        }
    )
    deltas = [row for row in near if str(row.get("feature", "")).startswith("delta_")]
    late_only_seed = None
    seed_rows = post.get("seed_pre_domain_rows") or []
    for row in seed_rows:
        if row.get("boundary_class") == "late_role_without_domain_transport":
            late_only_seed = int(row["seed"])
            break
    if len(steps) >= 3 and deltas and late_only_seed is not None:
        overall_class = "pre_domain_near_carrier_selector_coherent_small_n"
        verdict = "step53o_pre_domain_near_carrier_selector_coherent_small_n_non_promoting"
        next_mode = "bounded_cuda_gated"
    elif near:
        overall_class = "pre_domain_near_carrier_selector_suggestive_underpowered"
        verdict = "step53o_pre_domain_near_carrier_selector_suggestive_underpowered_non_promoting"
        next_mode = "analysis_only"
    else:
        overall_class = "pre_domain_selector_not_coherent"
        verdict = "step53o_pre_domain_selector_not_coherent_non_promoting"
        next_mode = "branch_close_or_reframe"
    checks = {
        "source_53n_loaded": bool(source),
        "source_53n_candidate_found": post.get("overall_class") == "pre_domain_selector_candidate_found_small_n",
        "near_selector_features_present": bool(near),
        "multiple_pre_domain_steps_checked": len(steps) >= 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53OPreDomainSelectorCoherenceClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "selector_class": "pre_domain_near_carrier_presence",
            "coherent_steps": steps,
            "delta_features": deltas,
            "top_feature": top[0] if top else None,
            "interpretation": (
                "The selector is not split eligibility and not domain-step transport itself. It is pre-domain "
                "near-carrier presence: high-structured mass is already in the near region before the domain "
                "update in the rows that compose into the full domain/late sequence."
            ),
            "next_step": {
                "step_id": "53P",
                "title": "Pre-Domain Near-Carrier Availability Gate",
                "mode": next_mode,
                "purpose": (
                    "Run a small fixed-seed CUDA gate to test availability of the pre-domain near-carrier selector "
                    "and its relation to the domain/late sequence. Do not tune geometry or support mass."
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
        "source_artifacts": {"source_53n_summary": _rel(args.source_53n_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53O - Pre-Domain Selector Coherence Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Selector class: `pre_domain_near_carrier_presence`",
                f"- Coherent steps: `{steps}`",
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
                "selector_class": "pre_domain_near_carrier_presence",
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "53P",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
