#!/usr/bin/env python3
"""P30 Step 55G: audit orientation/material coupling as capture maturation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
import shutil
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54R_SUMMARY = (
    ROOT
    / "outputs/p30/step54r-inner-near-capture-availability-classifier-v1"
    / "p30_step54r_inner_near_capture_availability_classifier_summary.json"
)
SOURCE_54S_SUMMARY = (
    ROOT
    / "outputs/p30/step54s-inner-near-capture-availability-gate-v1"
    / "p30_step54s_inner_near_capture_availability_gate_summary.json"
)
SOURCE_55C_SUMMARY = (
    ROOT
    / "outputs/p30/step55c-existing-inner-near-flux-orientation-audit-v1"
    / "p30_step55c_existing_inner_near_flux_orientation_audit_summary.json"
)
SOURCE_55E_SUMMARY = (
    ROOT
    / "outputs/p30/step55e-orientation-boundary-fresh-gate-backtest-v1"
    / "p30_step55e_orientation_boundary_fresh_gate_backtest_summary.json"
)
SOURCE_55F_SUMMARY = (
    ROOT
    / "outputs/p30/step55f-orientation-boundary-evidence-classifier-v1"
    / "p30_step55f_orientation_boundary_evidence_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55g-orientation-capture-maturation-coupling-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55g_orientation_capture_maturation_coupling_audit_summary_v1.json"


INTRO = """\
Step 55G audits whether orientation becomes useful only when coupled to
material availability.

55F demoted outward J turn from a binary generator gate. A fresh non-capture
row passed the orientation threshold. But that does not mean orientation is
irrelevant; it means orientation alone is not enough.

55G therefore asks whether the maturation object is coupled:

  outward J turn
  times inner-near material already present in the capture window.

This is still a classifier over existing and fresh rows, not a CUDA search.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 55 orientation/capture maturation coupling.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54r-summary", type=Path, default=SOURCE_54R_SUMMARY)
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55c-summary", type=Path, default=SOURCE_55C_SUMMARY)
    parser.add_argument("--source-55e-summary", type=Path, default=SOURCE_55E_SUMMARY)
    parser.add_argument("--source-55f-summary", type=Path, default=SOURCE_55F_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55g_orientation_capture_maturation_coupling_audit")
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


def _ladder_map(*sources: dict[str, Any]) -> dict[int, dict[str, Any]]:
    out = {}
    for source in sources:
        for row in (source.get("post_result_classification") or {}).get("ladder_rows") or []:
            out[int(row["seed"])] = row
    return out


def _orientation_rows(*sources: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for source in sources:
        post = source.get("post_result_classification") or {}
        rows.extend(post.get("orientation_rows") or [])
        rows.extend(post.get("fresh_orientation_rows") or [])
    return rows


def _feature_row(row: dict[str, Any], ladder: dict[str, Any], candidate_feature: str) -> dict[str, Any]:
    flat = row.get("flat_orientation_features") or {}
    orientation = float(flat.get(candidate_feature) or 0.0)
    step90_mass = float(flat.get("step90__inner_high_mass") or 0.0)
    step80_mass = float(flat.get("step80__inner_high_mass") or 0.0)
    coupled90 = orientation * step90_mass
    coupled80 = orientation * step80_mass
    return {
        "seed": int(row["seed"]),
        "ladder_rung": ladder.get("ladder_rung") or row.get("ladder_rung"),
        "inner_capture": bool(ladder.get("inner_capture") or row.get("inner_capture")),
        "flex_route_available": bool(ladder.get("flex_route_available") or row.get("flex_route_available")),
        "strict_domain_release": bool(ladder.get("strict_domain_release") or row.get("strict_domain_release")),
        "orientation_value": orientation,
        "step90_inner_high_mass": step90_mass,
        "step80_inner_high_mass": step80_mass,
        "orientation_material_coupling_step90": coupled90,
        "orientation_material_coupling_step80": coupled80,
        "inner_near_delta_70_100": float(ladder.get("inner_near_delta_70_100") or 0.0),
        "support_delta_70_100": float(ladder.get("support_delta_70_100") or 0.0),
    }


def _boundary(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    pos = [float(row[key]) for row in rows if row["inner_capture"]]
    neg = [float(row[key]) for row in rows if not row["inner_capture"]]
    if not pos or not neg:
        return {"feature": key, "separates": False}
    separates = min(pos) > max(neg) or max(pos) < min(neg)
    return {
        "feature": key,
        "positive_mean": float(mean(pos)),
        "negative_mean": float(mean(neg)),
        "positive_values": pos,
        "negative_values": neg,
        "positive_min": min(pos),
        "negative_max": max(neg),
        "separates": separates,
        "direction": "positive_gt_negative" if min(pos) > max(neg) else "positive_lt_negative" if max(pos) < min(neg) else None,
        "effect_size_rough": float(abs(mean(pos) - mean(neg)) / ((np.std(pos) + np.std(neg) + 1e-12) / 2.0)),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_54r = _load_json(args.source_54r_summary)
    source_54s = _load_json(args.source_54s_summary)
    source_55c = _load_json(args.source_55c_summary)
    source_55e = _load_json(args.source_55e_summary)
    source_55f = _load_json(args.source_55f_summary)
    candidate_feature = str((source_55f.get("post_result_classification") or {}).get("candidate_feature") or "")
    ladder = _ladder_map(source_54r, source_54s)
    rows = [
        _feature_row(row, ladder[int(row["seed"])], candidate_feature)
        for row in _orientation_rows(source_55c, source_55e)
        if int(row["seed"]) in ladder
    ]
    boundaries = {
        key: _boundary(rows, key)
        for key in [
            "orientation_value",
            "step90_inner_high_mass",
            "step80_inner_high_mass",
            "orientation_material_coupling_step90",
            "orientation_material_coupling_step80",
            "inner_near_delta_70_100",
            "support_delta_70_100",
        ]
    }
    coupled90 = boundaries["orientation_material_coupling_step90"]
    orientation = boundaries["orientation_value"]
    if coupled90.get("separates") and not orientation.get("separates"):
        overall_class = "orientation_material_coupling_selects_inner_capture_after_orientation_gate_fails"
        verdict = "step55g_orientation_material_coupling_selects_inner_capture_after_orientation_gate_fails_non_promoting"
    elif coupled90.get("separates"):
        overall_class = "orientation_material_coupling_selects_inner_capture"
        verdict = "step55g_orientation_material_coupling_selects_inner_capture_non_promoting"
    else:
        overall_class = "orientation_material_coupling_unresolved"
        verdict = "step55g_orientation_material_coupling_unresolved_non_promoting"
    checks = {
        "source_55f_expected_demotion": (source_55f.get("post_result_classification") or {}).get("overall_class")
        == "orientation_turn_demoted_to_maturation_axis_not_generator_gate",
        "fourteen_rows_combined": len(rows) == 14,
        "candidate_feature_loaded": bool(candidate_feature),
        "coupling_boundaries_computed": bool(boundaries),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55GOrientationCaptureMaturationCouplingAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "candidate_feature": candidate_feature,
            "maturation_rows": rows,
            "feature_boundaries": boundaries,
            "interpretation": (
                "The outward J turn alone failed as a gate. Coupling it to inner-near material tests a more "
                "physical object: oriented carrier motion with material available to be captured. If this separates "
                "N4 while orientation alone does not, the next generator target is oriented material coupling, not "
                "raw orientation."
            ),
            "next_step": {
                "step_id": "55H",
                "title": "Oriented Material Coupling Boundary Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Classify whether oriented material coupling is a reusable generator-boundary candidate or "
                    "still only a retrospective marker."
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
            "source_54r_summary": _rel(args.source_54r_summary),
            "source_54s_summary": _rel(args.source_54s_summary),
            "source_55c_summary": _rel(args.source_55c_summary),
            "source_55e_summary": _rel(args.source_55e_summary),
            "source_55f_summary": _rel(args.source_55f_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55G - Orientation-Capture Maturation Coupling Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Coupled step90 separates: {coupled90.get('separates')}",
                f"- Orientation alone separates: {orientation.get('separates')}",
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
                "coupled_step90_separates": coupled90.get("separates"),
                "orientation_alone_separates": orientation.get("separates"),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55H",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
