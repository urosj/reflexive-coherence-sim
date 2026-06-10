#!/usr/bin/env python3
"""P30 Step 52W: late-band residual mechanism classifier."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52V_SUMMARY = (
    ROOT
    / "outputs/p30/step52v-late-band-residual-localization-transport-audit-v1"
    / "p30_step52v_late_band_residual_localization_transport_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52w-late-band-residual-mechanism-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52w_late_band_residual_mechanism_classifier_summary_v1.json"


INTRO = """\
Step 52W classifies what 52V means mechanistically.

52V showed that the late-band residual is localized, but not re-concentrating.
The support peak grows while support mass fraction falls and near-ring mass
fraction rises. That is not a scalar near-pass. It is a local expanding carrier
residual. The next reusable pattern is containment/re-folding of an expanding
carrier, not amplitude lift.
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
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify Step 52 late-band residual mechanism.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52v-summary", type=Path, default=SOURCE_52V_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52w_late_band_residual_mechanism_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52v = args.source_52v_summary if args.source_52v_summary.is_absolute() else ROOT / args.source_52v_summary
    summary_52v = _load_json(source_52v)
    post_52v = summary_52v.get("post_result_classification") or {}
    aggregate = post_52v.get("aggregate") or {}
    mechanism_ladder = [
        {
            "rung": "M0",
            "name": "localized_expanding_residual_carrier",
            "status": "observed",
            "definition": "Late residual remains local but spreads from support into near ring while peak grows.",
        },
        {
            "rung": "M1",
            "name": "containment_boundary_candidate",
            "status": "next_analysis_target",
            "definition": "A boundary/edge function limits near-ring spread without adding support mass.",
        },
        {
            "rung": "M2",
            "name": "carrier_refolding_candidate",
            "status": "future",
            "definition": "Expanding carrier residual folds back into a field/near bridge in the late selector band.",
        },
        {
            "rung": "M3",
            "name": "late_band_ca1_reformation_candidate",
            "status": "future",
            "definition": "Late selector band expresses a CA1-like bridge through native containment/re-folding.",
        },
    ]
    rejected_readings = [
        {
            "reading": "almost_ca1_by_peak_growth",
            "reason": "Support peak grows, but support mass fraction falls while near-ring mass rises.",
        },
        {
            "reading": "diffuse_background_decay",
            "reason": "Local fraction remains high; the residual is local to the support neighborhood.",
        },
        {
            "reading": "selector_lift_problem",
            "reason": "Selector competence is already native from 280 onward.",
        },
    ]
    verdict = "step52w_late_band_carrier_expansion_requires_containment_boundary_non_promoting"
    classification = "late_band_carrier_expansion_requires_containment_boundary"
    checks = {
        "source_52v_loaded": bool(summary_52v),
        "source_52v_expanding_residual_confirmed": post_52v.get("overall_class")
        == "localized_expanding_residual_carrier_not_reconcentrating",
        "support_fraction_declines": float(aggregate.get("support_fraction_delta_260_to_320") or 0.0) < 0.0,
        "near_fraction_rises": float(aggregate.get("near_fraction_delta_260_to_320") or 0.0) > 0.0,
        "containment_ladder_defined": len(mechanism_ladder) == 4,
        "next_step_analysis_only": True,
    }
    result = {
        "schema_name": "P30Step52WLateBandResidualMechanismClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "source_52v_class": post_52v.get("overall_class"),
            "aggregate": aggregate,
            "mechanism_ladder": mechanism_ladder,
            "rejected_readings": rejected_readings,
            "interpretation": (
                "The late-band residual is an expanding local carrier. The field peak is not the limiting factor; "
                "the missing function is a containment or re-folding boundary that would keep the carrier from "
                "spreading into the near ring while selector competence is present."
            ),
            "method_decision": (
                "Before proposing any run, audit existing operator/spark/boundary fields for a late-band containment "
                "precursor. A valid next generator must target boundary formation, not scalar field lift."
            ),
            "next_step": {
                "step_id": "52X",
                "title": "Late-Band Containment Boundary Precursor Audit",
                "mode": "analysis_only_existing_fields",
                "purpose": "Inspect K/g/spark/gradient fields for a native boundary or edge-sharpening precursor around the expanding carrier.",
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
            "source_52v_summary": _rel(source_52v),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52W - Late-Band Residual Mechanism Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Next: 52X containment-boundary precursor audit",
                "",
            ]
        ),
    )
    config_path = args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config
    _write_json(config_path, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52X",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
