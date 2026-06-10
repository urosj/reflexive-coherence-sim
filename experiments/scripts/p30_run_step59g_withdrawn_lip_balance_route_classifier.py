#!/usr/bin/env python3
"""P30 Step 59G: classify 59F against the balance-route ladder."""

from __future__ import annotations

import argparse
from statistics import mean
import json
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step58g_spatial_synchronized_coarrival_audit import _dilate_mask, _field, _normal_fields  # noqa: E402


SOURCE_59F_SUMMARY = (
    ROOT
    / "outputs/p30/step59f-withdrawn-interface-lip-coformation-cuda-test-v1"
    / "p30_step59f_withdrawn_interface_lip_coformation_cuda_test_summary.json"
)
SOURCE_59C_SUMMARY = (
    ROOT
    / "outputs/p30/step59c-balance-failure-mode-decomposition-v1"
    / "p30_step59c_balance_failure_mode_decomposition_summary.json"
)
SOURCE_58B_SUMMARY = (
    ROOT
    / "outputs/p30/step58b-emergence-condition-margin-audit-v1"
    / "p30_step58b_emergence_condition_margin_audit_summary.json"
)
SOURCE_56I_SUMMARY = (
    ROOT
    / "outputs/p30/step56i-post90-recovery-boundary-backtest-v1"
    / "p30_step56i_post90_recovery_boundary_backtest_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59g-withdrawn-lip-balance-route-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59g_withdrawn_lip_balance_route_classifier_summary_v1.json"


INTRO = """\
Step 59G classifies the 59F CUDA result through the Step 59 balance ladder.

59F reused the interface-lip execution mechanism with a weaker 0.10 shoulder
transfer. The older 55J ladder can tell whether oriented-material coupling
changed, but Step 59 needs the balance-property question:

  did the candidate co-form material and balance?
  did it remain balance-without-material?
  did it recover material but lose balance?
  did it reach the post90 recovery classifier?

This is analysis-only over the 59F field dumps.
"""


ROUTE_A = "material_led_against_ambient_drag"
ROUTE_B = "ambient_led_against_material_drag"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 59G withdrawn lip balance route.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59f-summary", type=Path, default=SOURCE_59F_SUMMARY)
    parser.add_argument("--source-59c-summary", type=Path, default=SOURCE_59C_SUMMARY)
    parser.add_argument("--source-58b-summary", type=Path, default=SOURCE_58B_SUMMARY)
    parser.add_argument("--source-56i-summary", type=Path, default=SOURCE_56I_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59g_withdrawn_lip_balance_route_classifier")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--balance-epsilon", type=float, default=1e-8)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _thresholds(source_58b: dict[str, Any], source_56i: dict[str, Any]) -> dict[str, float]:
    p58b = source_58b.get("post_result_classification") or {}
    emergence = p58b.get("condition_thresholds_observed_positive_envelope") or {}
    rows = (source_56i.get("post_result_classification") or {}).get("boundary_rows") or []
    positives = [row for row in rows if row.get("post90_material_recovery_pass")]
    post90_floor = min(float(row["mass_at_90"]) for row in positives) if positives else 7.333425045013428
    return {
        "approach_material_available": float(emergence.get("approach_material_available", 6.056342601776123)),
        "turning_approach_noncollapsing": float(emergence.get("turning_approach_noncollapsing", -0.0009435219690203667)),
        "post90_material_floor": float(post90_floor),
    }


def _safe_mean(values: np.ndarray) -> float | None:
    return float(np.mean(values)) if values.size else None


def _classify_run(run: dict[str, Any], thresholds: dict[str, float], args: argparse.Namespace) -> dict[str, Any]:
    with np.load(ROOT / str(run["source_masks_npz"])) as masks:
        union = np.asarray(masks[str(run["loaded_mask_key"])], dtype=bool)
    band = _dilate_mask(union, int(args.inner_radius)) & ~union
    nx, ny = _normal_fields(union)
    with np.load(ROOT / str(run["field_dump"])) as fields:
        c85 = _field(fields, "post_core_pre_closure__C_field", 85)
        c90 = _field(fields, "post_core_pre_closure__C_field", 90)
        jx85 = _field(fields, "post_J_postclamp__Jx_field", 85)
        jy85 = _field(fields, "post_J_postclamp__Jy_field", 85)
        jx90 = _field(fields, "post_J_postclamp__Jx_field", 90)
        jy90 = _field(fields, "post_J_postclamp__Jy_field", 90)
        jx95 = _field(fields, "post_J_postclamp__Jx_field", 95)
        jy95 = _field(fields, "post_J_postclamp__Jy_field", 95)
    high85 = np.clip(c85 - float(args.background), 0.0, None)
    high90 = np.clip(c90 - float(args.background), 0.0, None)
    material85 = band & (high85 > 0.0)
    ambient85 = band & ~material85
    j85 = jx85 * nx + jy85 * ny
    j90 = jx90 * nx + jy90 * ny
    j95 = jx95 * nx + jy95 * ny
    dj85_90 = j90 - j85
    material_dj = _safe_mean(dj85_90[material85])
    ambient_dj = _safe_mean(dj85_90[ambient85])
    material_component = (np.count_nonzero(material85) / max(int(np.count_nonzero(band)), 1)) * float(material_dj or 0.0)
    ambient_component = (np.count_nonzero(ambient85) / max(int(np.count_nonzero(band)), 1)) * float(ambient_dj or 0.0)
    band_dj = float(np.mean(dj85_90[band]))
    mass85 = float(np.sum(high85[band]))
    mass90 = float(np.sum(high90[band]))
    material_available = mass85 >= thresholds["approach_material_available"]
    balance_margin = band_dj - thresholds["turning_approach_noncollapsing"]
    balance_nonnegative = balance_margin >= -float(args.balance_epsilon)
    post90_j90 = float(np.mean(j90[band]))
    post90_j95 = float(np.mean(j95[band]))
    post90_j_delta = post90_j95 - post90_j90
    post90_recovery = bool(mass90 >= thresholds["post90_material_floor"] and post90_j_delta > 0.0)
    if material_dj is not None and ambient_dj is not None:
        if material_dj > 0.0 and ambient_dj < 0.0:
            route_class = ROUTE_A
        elif material_dj < 0.0 and ambient_dj > 0.0:
            route_class = ROUTE_B
        elif material_dj >= 0.0 and ambient_dj >= 0.0:
            route_class = "both_subregions_support_balance"
        else:
            route_class = "both_subregions_drag"
    else:
        route_class = "route_unresolved"
    if material_available and balance_nonnegative and post90_recovery:
        component_class = "material_plus_balance_post90_recovery"
    elif material_available and balance_nonnegative:
        component_class = "material_plus_balance_pre_recovery_candidate"
    elif material_available:
        component_class = "material_without_balance"
    elif balance_nonnegative:
        component_class = "balance_without_material"
    else:
        component_class = "neither_material_nor_balance"
    return {
        "row_id": run["row_id"],
        "seed": int(run["seed"]),
        "cuda_device": str(run.get("cuda_device")),
        "status": run.get("status"),
        "mass85": mass85,
        "mass90": mass90,
        "band_dj_mean_85_90": band_dj,
        "balance_margin": balance_margin,
        "material85_cell_fraction": int(np.count_nonzero(material85)) / max(int(np.count_nonzero(band)), 1),
        "material85_dj_mean": material_dj,
        "ambient85_dj_mean": ambient_dj,
        "material85_component": material_component,
        "ambient85_component": ambient_component,
        "post90_j_outward_mean_90": post90_j90,
        "post90_j_outward_mean_95": post90_j95,
        "post90_j_delta_90_95": post90_j_delta,
        "material_available": bool(material_available),
        "balance_margin_nonnegative": bool(balance_nonnegative),
        "post90_material_recovery_pass": post90_recovery,
        "route_class": route_class,
        "component_class": component_class,
    }


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return out


def _mean(values: list[float]) -> float | None:
    return float(mean(values)) if values else None


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59f = _load_json(args.source_59f_summary)
    source_59c = _load_json(args.source_59c_summary)
    source_58b = _load_json(args.source_58b_summary)
    source_56i = _load_json(args.source_56i_summary)
    p59f = source_59f.get("post_result_classification") or {}
    p59c = source_59c.get("post_result_classification") or {}
    thresholds = _thresholds(source_58b, source_56i)
    runs = [run for run in p59f.get("prepare_runs") or [] if run.get("status") == "pass"]
    rows = [_classify_run(run, thresholds, args) for run in runs]
    component_counts = _counts(rows, "component_class")
    route_counts = _counts(rows, "route_class")
    recovery_count = sum(1 for row in rows if row["post90_material_recovery_pass"])
    material_balance_count = sum(
        1 for row in rows if row["material_available"] and row["balance_margin_nonnegative"]
    )
    if recovery_count:
        overall_class = "withdrawn_lip_reaches_post90_recovery_balance_candidate"
        verdict = "step59g_withdrawn_lip_reaches_post90_recovery_balance_candidate_non_promoting"
    elif material_balance_count:
        overall_class = "withdrawn_lip_forms_material_balance_without_post90_recovery"
        verdict = "step59g_withdrawn_lip_forms_material_balance_without_post90_recovery_non_promoting"
    elif component_counts.get("balance_without_material"):
        overall_class = "withdrawn_lip_remains_balance_without_material"
        verdict = "step59g_withdrawn_lip_remains_balance_without_material_non_promoting"
    elif component_counts.get("material_without_balance"):
        overall_class = "withdrawn_lip_reverts_to_material_without_balance"
        verdict = "step59g_withdrawn_lip_reverts_to_material_without_balance_non_promoting"
    else:
        overall_class = "withdrawn_lip_balance_route_unresolved"
        verdict = "step59g_withdrawn_lip_balance_route_unresolved_non_promoting"

    checks = {
        "source_59f_expected_class": p59f.get("overall_class")
        == "withdrawn_interface_lip_cuda_completed_pending_balance_classifier",
        "source_59c_expected_class": p59c.get("overall_class")
        == "balance_margin_requires_coupled_material_and_balance",
        "three_rows_loaded": len(rows) == 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step59GWithdrawnLipBalanceRouteClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "thresholds": thresholds,
            "balance_rows": rows,
            "component_class_counts": component_counts,
            "route_class_counts": route_counts,
            "recovery_count": recovery_count,
            "material_balance_count": material_balance_count,
            "mean_mass85": _mean([float(row["mass85"]) for row in rows]),
            "mean_mass90": _mean([float(row["mass90"]) for row in rows]),
            "mean_balance_margin": _mean([float(row["balance_margin"]) for row in rows]),
            "interpretation": (
                "59G evaluates the withdrawn-lip candidate against the Step 59 balance property. "
                "This is the relevant classification for the naturalization arc; the older OM lift is secondary."
            ),
            "next_step": {
                "step_id": "59H",
                "title": "Withdrawn Lip Coformation Verdict",
                "mode": "analysis_only",
                "purpose": (
                    "Decide whether the 0.10 withdrawn-lip candidate is a useful coformation route, a control, "
                    "or evidence that lip withdrawal still does not naturalize balance."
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
            "source_59f_summary": _rel(args.source_59f_summary),
            "source_59c_summary": _rel(args.source_59c_summary),
            "source_58b_summary": _rel(args.source_58b_summary),
            "source_56i_summary": _rel(args.source_56i_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_balance_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59G - Withdrawn Lip Balance-Route Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Component counts: `{json.dumps(component_counts, sort_keys=True)}`",
                f"- Route counts: `{json.dumps(route_counts, sort_keys=True)}`",
                f"- Recovery count: {recovery_count}",
                "- CUDA: none; analysis-only over 59F field dumps.",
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
                "component_counts": component_counts,
                "route_counts": route_counts,
                "recovery_count": recovery_count,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "59H",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
