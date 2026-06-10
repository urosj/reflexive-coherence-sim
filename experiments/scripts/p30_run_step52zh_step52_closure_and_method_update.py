#!/usr/bin/env python3
"""P30 Step 52ZH: close Step 52 and record the method update."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52ZG_SUMMARY = (
    ROOT
    / "outputs/p30/step52zg-coupled-context-transition-discriminant-audit-v1"
    / "p30_step52zg_coupled_context_transition_discriminant_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52zh-step52-closure-and-method-update-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52zh_step52_closure_and_method_update_summary_v1.json"


INTRO = """\
Step 52ZH closes the current Step 52 branch.

Step 52 began by asking whether the system could naturally generate the
support/boundary that Step 49 probes had supplied externally. It made progress
only while it preserved the distinction between naturalization and proxy
optimization. The later 52Z* sequence showed the strongest boundary:

  - the late-band surface is not a C-only replay object;
  - it is coupled to live runtime context;
  - static coupled-context signatures are too broad;
  - transition signatures are also too broad.

That means Step 52 does not promote a naturalized support generator. It does
produce a reusable method correction: naturalization evidence must identify a
selective event-local generator, not a broadly present state or broad first
derivative.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Close Step 52 and record method update.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52zg-summary", type=Path, default=SOURCE_52ZG_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52zh_step52_closure_and_method_update")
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

    source = _load_json(args.source_52zg_summary)
    post = source.get("post_result_classification") or {}
    transition_broad = post.get("overall_class") == "transition_signature_still_too_broad"
    if transition_broad:
        overall_class = "step52_closed_selective_event_local_generator_missing"
        verdict = "step52zh_step52_closed_selective_event_local_generator_missing_non_promoting"
    else:
        overall_class = "step52_closure_unresolved"
        verdict = "step52zh_step52_closure_unresolved_non_promoting"
    method_update = {
        "closed_objects": [
            {
                "object": "scalar_C_snapshot_continuation",
                "status": "rejected_for_late_surface",
                "reason": "C-only restart lost high-surface structure before first dump.",
            },
            {
                "object": "static_coupled_context_signature",
                "status": "rejected_as_recurrence_discriminant",
                "reason": "Signature matched most of the native trajectory.",
            },
            {
                "object": "first_difference_transition_signature",
                "status": "rejected_as_recurrence_discriminant",
                "reason": "Transition signature also matched too broadly.",
            },
        ],
        "retained_object": {
            "object": "selective_event_local_coupled_context_generator",
            "status": "missing_next_object",
            "meaning": (
                "A naturalization claim needs a narrow event-local generator that creates the coupled context, "
                "not merely the presence of broadly available C/flux/operator/readback conditions."
            ),
        },
        "protocol_guard": (
            "Do not cultivate the proxy. Cultivate the function. If a proxy becomes broad enough to match most "
            "of the trajectory, it is no longer an explanatory class."
        ),
    }
    checks = {
        "source_52zg_loaded": bool(source),
        "source_52zg_completed": source.get("phase_status") == "completed_analysis_only",
        "transition_signature_rejected_as_broad": transition_broad,
        "no_naturalization_claim": True,
        "next_object_defined_without_cuda": True,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52ZHStep52ClosureAndMethodUpdateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "method_update": method_update,
            "interpretation": (
                "Step 52 reached a useful boundary but not a promoted naturalization result. "
                "The next wave should search for selective event-local generators in live runs, not for "
                "better static or broad transition signatures."
            ),
            "suggested_next_arc": {
                "step_id": "53",
                "title": "Selective Event-Local Generator Search",
                "entry_mode": "analysis_first",
                "purpose": (
                    "Define event-local discriminants from sparks/splits/domain updates/local threshold crossings, "
                    "then run CUDA only after a bounded generator class exists."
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
        "source_artifacts": {"source_52zg_summary": _rel(args.source_52zg_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52ZH - Step 52 Closure and Method Update",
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
                "suggested_next_arc": "53",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
