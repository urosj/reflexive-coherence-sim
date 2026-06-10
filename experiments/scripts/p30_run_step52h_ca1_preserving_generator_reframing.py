#!/usr/bin/env python3
"""P30 Step 52H: CA1-preserving generator reframing."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52F_SUMMARY = (
    ROOT
    / "outputs/p30/step52f-fixed-contrast-outcome-classifier-v1"
    / "p30_step52f_fixed_contrast_outcome_classifier_summary.json"
)
SOURCE_52G_SUMMARY = (
    ROOT
    / "outputs/p30/step52g-surface-preserving-generator-criterion-v1"
    / "p30_step52g_surface_preserving_generator_criterion_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52h-ca1-preserving-generator-reframing-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52h_ca1_preserving_generator_reframing_summary_v1.json"


INTRO = """\
Step 52H reframes the generator after the 52E/52F/52G boundary.

The fixed retention contrast answered one question cleanly: adding weak broad
body support did not preserve the component-availability surface. It ejected
the classified surface into early field-rich, selector-weak rows. The CA1
bridge in the baseline is therefore not a generic thing to "feed"; it is a
phase relation that can be destroyed by the wrong support.

The reframing is to ask which function must be generated while preserving CA1.
In the baseline, field support exists before selector competence, a CA1 bridge
appears near the middle, and selector competence appears later after field
support has weakened. This suggests that the next generator should not first
try to add more broad field mass. It should preserve the bridge and either
advance selector resolution into the bridge window or broaden the bridge window
without ejecting the surface.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reframe Step 52 generator around CA1 preservation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52f-summary", type=Path, default=SOURCE_52F_SUMMARY)
    parser.add_argument("--source-52g-summary", type=Path, default=SOURCE_52G_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52h_ca1_preserving_generator_reframing")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _fixed_cell(summary_52e: dict[str, Any], load_id: str, step: int) -> dict[str, Any] | None:
    cells = summary_52e.get("fixed_phase_cells", [])
    for cell in cells:
        if cell.get("load_id") == load_id and int(cell.get("prepare_step", -1)) == int(step):
            return cell
    return None


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52f = args.source_52f_summary if args.source_52f_summary.is_absolute() else ROOT / args.source_52f_summary
    source_52g = args.source_52g_summary if args.source_52g_summary.is_absolute() else ROOT / args.source_52g_summary
    summary_52e = _load_json(source_52e)
    summary_52f = _load_json(source_52f)
    summary_52g = _load_json(source_52g)

    baseline_id = "52E_baseline_exact_c0_ring6_cap30"
    phase_curve = []
    for step in (160, 190, 280):
        cell = _fixed_cell(summary_52e, baseline_id, step) or {}
        phase_curve.append(
            {
                "prepare_step": step,
                "component_class": cell.get("component_class"),
                "field_focus_fraction": cell.get("field_focus_fraction"),
                "selector_fraction": cell.get("selector_fraction"),
                "selector_competent": cell.get("selector_competent"),
                "interpretation": {
                    160: "field present, selector weak",
                    190: "CA1 bridge: near-field support and selector score coavailable but selector not competent",
                    280: "selector competent, field support weakened",
                }[step],
            }
        )

    preferred_function = {
        "function_id": "surface_preserving_selector_resolution_advance",
        "definition": (
            "Preserve the baseline CA1 bridge while making selector competence available in the bridge window, "
            "instead of trying to add broad field support to a later selector phase."
        ),
        "why_preferred": (
            "The observed baseline phase curve says selector competence lags field support. "
            "52E says broad field retention can eject the surface. Advancing selector resolution is therefore "
            "the cleaner next bounded question."
        ),
    }
    secondary_function = {
        "function_id": "ca1_window_broadening_without_early_ejection",
        "definition": (
            "Preserve CA1 and widen its temporal window without compressing the surface into steps 1-10."
        ),
        "why_secondary": "Useful if selector advancement is not expressible without changing the support surface.",
    }
    demoted_function = {
        "function_id": "broad_body_field_retention",
        "definition": "Add weak broad support to carry field focus into the later selector phase.",
        "why_demoted": "52F classified this exact move as SP0 surface ejection.",
    }
    verdict = "step52h_generator_reframed_as_ca1_preserving_selector_resolution_non_promoting"
    classification = "ca1_preserving_selector_resolution_generator_reframed"
    checks = {
        "source_52e_loaded": bool(summary_52e),
        "source_52f_loaded": bool(summary_52f),
        "source_52g_loaded": bool(summary_52g),
        "baseline_ca1_bridge_used_as_anchor": any(cell.get("component_class") == "CA1_bridge_reproduced_without_CA2" for cell in phase_curve),
        "surface_ejection_boundary_respected": summary_52g.get("post_result_classification", {}).get("current_generator_class") == "SP0_surface_ejecting_support",
        "next_cuda_requires_surface_preservation": True,
    }
    result = {
        "schema_name": "P30Step52HCA1PreservingGeneratorReframingSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "baseline_phase_curve": phase_curve,
            "preferred_generator_function": preferred_function,
            "secondary_generator_function": secondary_function,
            "demoted_generator_function": demoted_function,
            "method_decision": (
                "The next CUDA step, if run, should be a fixed minimal contrast for selector-resolution advancement "
                "under CA1 preservation, not a field-retention dose sweep."
            ),
            "next_step": {
                "step_id": "52I",
                "mode": "design_then_small_fixed_validation_only_if_design_is_surface_preserving",
                "title": "Surface-Preserving Selector-Resolution Contrast",
                "purpose": "Define one fixed native prepare contrast that tries to make selector competence available in the CA1 bridge window.",
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52e_summary": _rel(source_52e),
            "source_52f_summary": _rel(source_52f),
            "source_52g_summary": _rel(source_52g),
        },
    }

    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52H - CA1-Preserving Generator Reframing",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Preferred function: `surface_preserving_selector_resolution_advance`",
                "- Demoted function: `broad_body_field_retention`",
                "",
                "## Interpretation",
                "",
                "The baseline curve is not asking first for more broad field support. It is asking whether selector competence can be made available while the CA1 bridge still exists.",
                "",
                "## Next",
                "",
                "52I - Surface-Preserving Selector-Resolution Contrast",
                "",
            ]
        ),
    )
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "preferred_function": preferred_function["function_id"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(out_root / f"{args.artifact_stem}_summary.json"),
                "next_step": "52I",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
