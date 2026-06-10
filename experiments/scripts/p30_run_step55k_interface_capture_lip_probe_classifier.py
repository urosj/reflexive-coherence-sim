#!/usr/bin/env python3
"""P30 Step 55K: classify the interface capture lip design probe."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54S_SUMMARY = (
    ROOT
    / "outputs/p30/step54s-inner-near-capture-availability-gate-v1"
    / "p30_step54s_inner_near_capture_availability_gate_summary.json"
)
SOURCE_55J_SUMMARY = (
    ROOT
    / "outputs/p30/step55j-interface-capture-lip-design-probe-v1"
    / "p30_step55j_interface_capture_lip_design_probe_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55k-interface-capture-lip-probe-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55k_interface_capture_lip_probe_classifier_summary_v1.json"


INTRO = """\
Step 55K classifies the 55J design probe.

55J tested a tempting design: move a small amount of shoulder material into an
interface lip while preserving total mass. The result did not move the fresh
rows beyond the 54S N-rungs. That matters: material placement alone is not the
missing generator.

The detailed row values are still useful. The lip can soften the negative row
and raise weak inner lift, but it does not create the oriented-material
coupling floor needed for N4.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 55J interface capture lip design probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55j-summary", type=Path, default=SOURCE_55J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55k_interface_capture_lip_probe_classifier")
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


def _rows_by_seed(source: dict[str, Any], key: str) -> dict[int, dict[str, Any]]:
    return {
        int(row["seed"]): row
        for row in (source.get("post_result_classification") or {}).get(key) or []
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_54s = _load_json(args.source_54s_summary)
    source_55j = _load_json(args.source_55j_summary)
    baseline = _rows_by_seed(source_54s, "ladder_rows")
    design = _rows_by_seed(source_55j, "design_ladder_rows")
    comparisons = []
    for seed in sorted(set(baseline) & set(design)):
        b = baseline[seed]
        d = design[seed]
        comparisons.append(
            {
                "seed": seed,
                "baseline_rung": b.get("ladder_rung"),
                "design_rung": d.get("ladder_rung"),
                "baseline_inner_delta": b.get("inner_near_delta_70_100"),
                "design_inner_delta": d.get("inner_near_delta_70_100"),
                "inner_delta_lift": float(d.get("inner_near_delta_70_100") or 0.0)
                - float(b.get("inner_near_delta_70_100") or 0.0),
                "baseline_support_delta": b.get("support_delta_70_100"),
                "design_support_delta": d.get("support_delta_70_100"),
                "design_om_class": d.get("om_class"),
                "design_orientation_value": d.get("orientation_value"),
                "design_coupling": d.get("orientation_material_coupling_step90"),
            }
        )
    lifted = [row for row in comparisons if float(row["inner_delta_lift"]) > 0.0]
    design_counts = (source_55j.get("post_result_classification") or {}).get("design_ladder_counts") or {}
    baseline_counts = (source_55j.get("post_result_classification") or {}).get("baseline_54s_ladder_counts") or {}
    om_counts = (source_55j.get("post_result_classification") or {}).get("design_om_counts") or {}
    if design_counts == baseline_counts and lifted:
        overall_class = "interface_lip_adds_weak_lift_without_maturity_transition"
        verdict = "step55k_interface_lip_adds_weak_lift_without_maturity_transition_non_promoting"
    elif design_counts != baseline_counts:
        overall_class = "interface_lip_changes_n_ladder"
        verdict = "step55k_interface_lip_changes_n_ladder_non_promoting"
    else:
        overall_class = "interface_lip_no_effect_on_capture_ladder"
        verdict = "step55k_interface_lip_no_effect_on_capture_ladder_non_promoting"
    checks = {
        "source_55j_completed": source_55j.get("phase_status") == "completed_interface_capture_lip_design_probe",
        "baseline_and_design_rows_compared": len(comparisons) == 3,
        "design_probe_non_promoting": source_55j.get("promotion_status") == "bounded_cuda_design_probe_non_promoting",
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55KInterfaceCaptureLipProbeClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "baseline_ladder_counts": baseline_counts,
            "design_ladder_counts": design_counts,
            "design_om_counts": om_counts,
            "seed_comparisons": comparisons,
            "interpretation": (
                "The interface lip supplies some weak lift, but it does not create the maturity transition. "
                "The missing function is not material placement alone. The next object should be the dynamic "
                "outward-J turn / phase relation that converts available material into oriented material coupling."
            ),
            "next_step": {
                "step_id": "55L",
                "title": "Outward-J Turn Formation Reframe",
                "mode": "analysis_only",
                "purpose": (
                    "Reframe the retained generator after material-lip design fails: classify the missing function "
                    "as dynamic outward-J turn formation under material substrate, not material substrate alone."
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
            "source_54s_summary": _rel(args.source_54s_summary),
            "source_55j_summary": _rel(args.source_55j_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55K - Interface Capture Lip Probe Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Baseline counts: {baseline_counts}",
                f"- Design counts: {design_counts}",
                f"- Design OM counts: {om_counts}",
                "- CUDA: none in this step.",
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
                "next_step": "55L",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
