#!/usr/bin/env python3
"""P30 Step 57F: reconcile local historical handle with broad precursor failure."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402


SOURCE_57E_SUMMARY = (
    ROOT
    / "outputs/p30/step57e-pre-step90-recovery-handle-backcast-v1"
    / "p30_step57e_pre_step90_recovery_handle_backcast_summary.json"
)
SOURCE_56K_SUMMARY = (
    ROOT
    / "outputs/p30/step56k-pre-recovery-precursor-audit-v1"
    / "p30_step56k_pre_recovery_precursor_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step57f-local-handle-general-precursor-reconciliation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step57f_local_handle_general_precursor_reconciliation_summary_v1.json"


INTRO = """\
Step 57F reconciles the local Step 52 handle with the broader Step 56K result.

57E found a small-slice pre90 material-growth handle in the fixed Step 52
contrast. That is useful integration evidence, but it is not yet a generator
handle. Step 56K already showed that no single pre90 scalar separates post90
recovery across the broader 55M surface.

57F therefore asks:

  is the Step 52 pre90 handle a general precursor,
  or a local support-context indicator that leaks on the broader surface?

This is the anti-proxy rule applied concretely. A local feature may be real
inside one support ecology and still fail as a reusable naturalization handle.
"""


FEATURE_MAP = {
    "step70__inner_high_mass": "step70__mass",
    "step80__inner_high_mass": "step80__mass",
    "step85__inner_high_mass": "step85__mass",
    "delta_70_80__inner_high_mass": "delta_70_80__mass",
    "delta_80_85__inner_high_mass": "delta_80_85__mass",
    "step70__j_outward_mean": "step70__j_out",
    "step80__j_outward_mean": "step80__j_out",
    "step85__j_outward_mean": "step85__j_out",
    "delta_70_80__j_outward_mean": "delta_70_80__j_out",
    "delta_80_85__j_outward_mean": "delta_80_85__j_out",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reconcile P30 Step 57F local historical handle with broad precursor audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-57e-summary", type=Path, default=SOURCE_57E_SUMMARY)
    parser.add_argument("--source-56k-summary", type=Path, default=SOURCE_56K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step57f_local_handle_general_precursor_reconciliation")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _full_feature_rows(source_56k: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for row in (source_56k.get("post_result_classification") or {}).get("pre90_top_features") or []:
        out[str(row["feature"])] = row
    for row in (source_56k.get("post_result_classification") or {}).get("at90_top_features") or []:
        out.setdefault(str(row["feature"]), row)
    return out


def _leak_rows(source_56k: dict[str, Any], feature: str, direction: str, local_positive_values: list[float]) -> list[dict[str, Any]]:
    rows = (source_56k.get("post_result_classification") or {}).get("precursor_rows") or []
    if not rows:
        return []
    if direction == "positive_gt_negative":
        threshold = min(local_positive_values)
        return [
            {
                "row_id": row.get("row_id"),
                "coformation_class": row.get("coformation_class"),
                "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
                "feature_value": row.get("features", {}).get(feature),
                "leak_threshold": threshold,
            }
            for row in rows
            if not row.get("post90_material_recovery_pass") and float(row.get("features", {}).get(feature, float("-inf"))) >= threshold
        ]
    threshold = max(local_positive_values)
    return [
        {
            "row_id": row.get("row_id"),
            "coformation_class": row.get("coformation_class"),
            "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
            "feature_value": row.get("features", {}).get(feature),
            "leak_threshold": threshold,
        }
        for row in rows
        if not row.get("post90_material_recovery_pass") and float(row.get("features", {}).get(feature, float("inf"))) <= threshold
    ]


def _reconcile_features(source_57e: dict[str, Any], source_56k: dict[str, Any]) -> list[dict[str, Any]]:
    p57e = source_57e.get("post_result_classification") or {}
    full_by_feature = _full_feature_rows(source_56k)
    reconciled = []
    for local in p57e.get("pre90_perfect_features") or []:
        local_feature = str(local["feature"])
        full_feature = FEATURE_MAP.get(local_feature)
        if not full_feature:
            continue
        full = full_by_feature.get(full_feature)
        if not full:
            continue
        local_direction = str(local.get("perfect_separation"))
        positive_values = [float(value) for value in local.get("positive_values") or []]
        leaks = _leak_rows(source_56k, full_feature, local_direction, positive_values)
        reconciled.append(
            {
                "local_feature": local_feature,
                "full_feature": full_feature,
                "feature_family": "material" if "mass" in full_feature else "j_outward",
                "local_perfect_direction": local_direction,
                "local_positive_values": positive_values,
                "local_negative_values": local.get("negative_values") or [],
                "full_positive_mean": full.get("positive_mean"),
                "full_negative_mean": full.get("negative_mean"),
                "full_effect_size_rough": full.get("effect_size_rough"),
                "full_perfect_separation": full.get("perfect_separation"),
                "full_negative_leak_count_against_local_threshold": len(leaks),
                "full_negative_leak_examples": leaks[:8],
            }
        )
    return reconciled


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_57e = _load_json(args.source_57e_summary)
    source_56k = _load_json(args.source_56k_summary)
    p57e = source_57e.get("post_result_classification") or {}
    p56k = source_56k.get("post_result_classification") or {}
    reconciled = _reconcile_features(source_57e, source_56k)
    material_rows = [row for row in reconciled if row["feature_family"] == "material"]
    j_rows = [row for row in reconciled if row["feature_family"] == "j_outward"]
    material_leaky = [row for row in material_rows if row["full_negative_leak_count_against_local_threshold"] > 0]
    full_perfect = [row for row in reconciled if row.get("full_perfect_separation")]

    if material_rows and material_leaky and not full_perfect:
        overall_class = "pre90_material_growth_is_local_handle_but_general_non_specific"
        verdict = "step57f_pre90_material_growth_is_local_handle_but_general_non_specific_non_promoting"
        next_title = "Bounded Composite Handle Audit"
        next_purpose = (
            "Test only a bounded composite over existing rows: pre90 material growth plus turning-readiness, "
            "because material alone leaks on the broad surface."
        )
    elif full_perfect:
        overall_class = "local_handle_reconciles_as_general_precursor_candidate"
        verdict = "step57f_local_handle_reconciles_as_general_precursor_candidate_non_promoting"
        next_title = "General Precursor Validation"
        next_purpose = "Validate the general precursor candidate without adding a broad parameter panel."
    else:
        overall_class = "local_handle_reconciliation_unresolved"
        verdict = "step57f_local_handle_reconciliation_unresolved_non_promoting"
        next_title = "Recovery Boundary Reclassification"
        next_purpose = "Reclassify the local handle before deciding whether any CUDA run is justified."

    checks = {
        "source_57e_expected_class": p57e.get("overall_class")
        == "small_slice_pre90_material_growth_handle_for_historical_recovery_axis",
        "source_56k_expected_class": p56k.get("overall_class") == "post90_recovery_precursor_unresolved",
        "mapped_features_reconciled": bool(reconciled),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step57FLocalHandleGeneralPrecursorReconciliationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "reconciled_feature_rows": reconciled,
            "material_feature_rows": material_rows,
            "j_outward_feature_rows": j_rows,
            "full_surface_perfect_rows": full_perfect,
            "reconciliation_read": {
                "local_pre90_handle_present": True,
                "broad_56k_has_no_pre90_perfect_feature": p56k.get("overall_class") == "post90_recovery_precursor_unresolved",
                "material_growth_leaks_on_broad_surface": bool(material_leaky),
                "material_growth_remains_high_signal": bool(material_rows),
                "missing_object": "turning_readiness_or_context_coupling_beyond_material_growth",
            },
            "interpretation": (
                "57F keeps the Step 57 method honest. The Step 52 contrast contains a clear local pre90 material "
                "growth handle, and the same material family is high-signal in 56K. But it leaks on the broader "
                "55M surface: several non-recovery rows also have high pre90 material. Material growth is therefore "
                "a permissive support-context indicator, not a general precursor by itself. The missing reusable "
                "object is the coupling that turns material growth into post90 recovery."
            ),
            "next_step": {
                "step_id": "57G",
                "title": next_title,
                "mode": "analysis_only",
                "purpose": next_purpose,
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
            "source_57e_summary": _rel(args.source_57e_summary),
            "source_56k_summary": _rel(args.source_56k_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_reconciled_feature_rows.jsonl", reconciled)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 57F - Local Handle / General Precursor Reconciliation",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Reconciled features: {len(reconciled)}",
                f"- Material features: {len(material_rows)}",
                f"- Full-surface perfect features: {len(full_perfect)}",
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
                "reconciled_features": len(reconciled),
                "material_features": len(material_rows),
                "full_surface_perfect": len(full_perfect),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "57G",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
