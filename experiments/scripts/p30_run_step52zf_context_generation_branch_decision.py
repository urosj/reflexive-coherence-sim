#!/usr/bin/env python3
"""P30 Step 52ZF: decide the branch after broad coupled-context matching."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52ZE_SUMMARY = (
    ROOT
    / "outputs/p30/step52ze-native-coupled-context-recurrence-audit-v1"
    / "p30_step52ze_native_coupled_context_recurrence_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52zf-context-generation-branch-decision-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52zf_context_generation_branch_decision_summary_v1.json"


INTRO = """\
Step 52ZF decides what Step 52 learned after the coupled-context recurrence
audit.

52ZD reframed the object as live coupled-context generation. 52ZE then tested
a direct static signature and found it was too broad: it matched much of the
trajectory, including many non-late steps. That is not recurrence evidence.

The correction is methodological. If the state signature is broadly present,
the property may live in a transition: how C, flux, operator, and readback
change together around event-band formation. Step 52 should therefore move
from static context matching to transition-context matching, not threshold
tuning.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decide Step 52 branch after broad coupled-context matching.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52ze-summary", type=Path, default=SOURCE_52ZE_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52zf_context_generation_branch_decision")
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
    source = _load_json(args.source_52ze_summary)
    post = source.get("post_result_classification") or {}
    aggregate = post.get("aggregate") or {}
    broad_static_signature = post.get("overall_class") == "coupled_context_signature_too_broad_not_recurrence_discriminant"
    if broad_static_signature:
        overall_class = "static_context_matching_rejected_transition_discriminant_required"
        verdict = "step52zf_static_context_matching_rejected_transition_discriminant_required_non_promoting"
    else:
        overall_class = "context_generation_branch_unresolved"
        verdict = "step52zf_context_generation_branch_unresolved_non_promoting"
    checks = {
        "source_52ze_loaded": bool(source),
        "source_52ze_completed": source.get("phase_status") == "completed_analysis_only",
        "broad_static_signature_detected": broad_static_signature,
        "state_threshold_tuning_rejected": broad_static_signature,
        "transition_discriminant_selected": broad_static_signature,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52ZFContextGenerationBranchDecisionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "source_52ze_aggregate": aggregate,
            "method_lesson": (
                "Broad state matching is not recurrence. For self-defining PDE-RC objects, "
                "the reusable class may be the transition that generates a state, not the state itself."
            ),
            "next_step": {
                "step_id": "52ZG",
                "title": "Coupled-Context Transition Discriminant Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Use the existing 52ZE rows to compare step-to-step changes in the coupled context and ask "
                    "whether event-band transitions are more discriminative than static context levels."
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
        "source_artifacts": {"source_52ze_summary": _rel(args.source_52ze_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52ZF - Context-Generation Branch Decision",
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
                "next_step": "52ZG",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
