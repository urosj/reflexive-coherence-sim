#!/usr/bin/env python3
"""P30 Step 55L: reframe the generator after the interface-lip probe."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_55K_SUMMARY = (
    ROOT
    / "outputs/p30/step55k-interface-capture-lip-probe-classifier-v1"
    / "p30_step55k_interface_capture_lip_probe_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55l-outward-j-turn-formation-reframe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55l_outward_j_turn_formation_reframe_summary_v1.json"


INTRO = """\
Step 55L reframes the retained generator after 55J/55K.

The interface lip design supplied material but did not create the maturity
transition. That means the missing function is not simply inner-near material
placement. The retained object becomes dynamic:

  outward-J turn formation
  under a material-capable interface substrate.

This is closer to a native regime question because it asks what the PDE flow
does, not only where material is initially placed.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reframe P30 Step 55 outward-J turn formation after 55K.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55k-summary", type=Path, default=SOURCE_55K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55l_outward_j_turn_formation_reframe")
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
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_55k_summary)
    post = source.get("post_result_classification") or {}
    expected = post.get("overall_class") == "interface_lip_adds_weak_lift_without_maturity_transition"
    result = {
        "schema_name": "P30Step55LOutwardJTurnFormationReframeSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": "step55l_outward_j_turn_formation_under_material_substrate_reframed_non_promoting",
        "post_result_classification": {
            "overall_class": "outward_j_turn_formation_under_material_substrate_reframed",
            "retained_object": "dynamic_outward_j_turn_formation_under_material_capable_interface",
            "demoted_objects": [
                "material_lip_alone",
                "support_mass_alone",
                "raw_orientation_midpoint_gate",
            ],
            "interpretation": (
                "The first design probe is valuable because it failed cleanly. It shows that material placement "
                "can create weak lift without oriented-material maturity. The next generator must explain how the "
                "outward J turn forms strongly enough in the 80-to-100 window."
            ),
            "next_step": {
                "step_id": "55M",
                "title": "Outward-J Turn Formation Driver Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Use existing, fresh, and lip-design rows to classify what precedes the strong outward-J turn: "
                    "phase, support release, inner material, tensor/readback context, or unresolved flow state."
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
        "checks": {
            "source_55k_loaded": bool(source),
            "source_55k_expected_boundary": expected,
            "reframe_completed": True,
            "analysis_only": True,
        },
        "source_artifacts": {"source_55k_summary": _rel(args.source_55k_summary)},
    }
    result["check_pass_count"] = sum(1 for value in result["checks"].values() if value)
    result["check_total_count"] = len(result["checks"])
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55L - Outward-J Turn Formation Reframe",
                "",
                "## Verdict",
                "",
                result["verdict"],
                "",
                "## Classification",
                "",
                "- Overall class: `outward_j_turn_formation_under_material_substrate_reframed`",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": result["verdict"],
                "class": result["post_result_classification"]["overall_class"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "55M",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
