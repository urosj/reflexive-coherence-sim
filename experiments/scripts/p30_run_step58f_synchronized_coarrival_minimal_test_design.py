#!/usr/bin/env python3
"""P30 Step 58F: design the minimal synchronized co-arrival test."""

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


SOURCE_58E_SUMMARY = (
    ROOT
    / "outputs/p30/step58e-emergence-conditions-arc-closure-v1"
    / "p30_step58e_emergence_conditions_arc_closure_summary.json"
)
SOURCE_58B_SUMMARY = (
    ROOT
    / "outputs/p30/step58b-emergence-condition-margin-audit-v1"
    / "p30_step58b_emergence_condition_margin_audit_summary.json"
)
SOURCE_58D_SUMMARY = (
    ROOT
    / "outputs/p30/step58d-condition-synchronization-trajectory-audit-v1"
    / "p30_step58d_condition_synchronization_trajectory_audit_summary.json"
)
SOURCE_57A_FIELD_ROWS = (
    ROOT
    / "outputs/p30/step57a-post90-recovery-evidence-integration-plan-v1"
    / "p30_step57a_post90_recovery_evidence_integration_plan_field_rows.jsonl"
)
OUT_ROOT = ROOT / "outputs/p30/step58f-synchronized-coarrival-minimal-test-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58f_synchronized_coarrival_minimal_test_design_summary_v1.json"


INTRO = """\
Step 58F defines the smallest next test for synchronized co-arrival.

58A-E reframed robustness as condition co-arrival with sparse surplus:

  material availability,
  step90 material floor,
  and non-collapsing local J_outward
  arrive together during the 85-to-90 approach window.

The method guard is important. The next test must not tune those scalar
thresholds. That would repeat the Step 50 proxy-localization trap. Instead,
58F asks whether the co-arrival has a more reusable geometric signature:

  are material-bearing cells and non-collapsing/outward local J cells
  spatially co-localized in the local support band?

If yes, the next object is not a higher threshold; it is a condition geometry
that helps material and turning meet in the same place and phase. If no, the
co-arrival remains a scalar/temporal boundary and should not be promoted.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Design P30 Step 58F synchronized co-arrival minimal test.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58e-summary", type=Path, default=SOURCE_58E_SUMMARY)
    parser.add_argument("--source-58b-summary", type=Path, default=SOURCE_58B_SUMMARY)
    parser.add_argument("--source-58d-summary", type=Path, default=SOURCE_58D_SUMMARY)
    parser.add_argument("--source-57a-field-rows", type=Path, default=SOURCE_57A_FIELD_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58f_synchronized_coarrival_minimal_test_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if stripped:
                rows.append(json.loads(stripped))
    return rows


def _by_row_id(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in rows if row.get("row_id")}


def _cohort_row(
    *,
    row_id: str,
    margin: dict[str, Any],
    sync: dict[str, Any],
    field: dict[str, Any] | None,
) -> dict[str, Any]:
    return {
        "row_id": row_id,
        "margin_class": margin.get("margin_class"),
        "condition_class": margin.get("condition_class"),
        "sync_class": sync.get("sync_class"),
        "post90_material_recovery_pass": bool(margin.get("post90_material_recovery_pass")),
        "field_dump": field.get("field_dump") if field else None,
        "source_masks_npz": field.get("source_masks_npz") if field else None,
        "loaded_mask_key": field.get("loaded_mask_key") if field else None,
        "field_ready": bool(field and field.get("field_ready") and field.get("mask_ready")),
        "role": _role(margin, sync),
    }


def _role(margin: dict[str, Any], sync: dict[str, Any]) -> str:
    margin_class = str(margin.get("margin_class"))
    condition_class = str(margin.get("condition_class"))
    sync_class = str(sync.get("sync_class"))
    if margin_class == "positive_surplus_condition_candidate":
        return "surplus_positive_reference"
    if margin_class == "positive_boundary_edge":
        return "edge_positive_reference"
    if condition_class == "E2_material_ready_turning_missing":
        return "material_ready_turning_collapse_control"
    if condition_class == "E1_turning_without_material":
        return "turning_without_material_control"
    if condition_class == "E1_material_without_full_context":
        return "partial_material_context_control"
    if sync_class == "subthreshold_or_absent":
        return "subthreshold_control"
    return "other_control"


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58e = _load_json(args.source_58e_summary)
    source_58b = _load_json(args.source_58b_summary)
    source_58d = _load_json(args.source_58d_summary)
    p58e = source_58e.get("post_result_classification") or {}
    p58b = source_58b.get("post_result_classification") or {}
    p58d = source_58d.get("post_result_classification") or {}
    margin_rows = _by_row_id(p58b.get("margin_rows") or [])
    sync_rows = _by_row_id(p58d.get("trajectory_rows") or [])
    field_rows = _by_row_id(_load_jsonl(args.source_57a_field_rows))

    cohort = [
        _cohort_row(
            row_id=row_id,
            margin=margin,
            sync=sync_rows.get(row_id, {}),
            field=field_rows.get(row_id),
        )
        for row_id, margin in sorted(margin_rows.items())
    ]
    fixed_roles = {
        "surplus_positive_reference": 1,
        "edge_positive_reference": 2,
        "material_ready_turning_collapse_control": 1,
    }
    role_counts = _counts(cohort, "role")
    all_fixed_roles_present = all(role_counts.get(role) == count for role, count in fixed_roles.items())
    fields_available = all(row["field_ready"] for row in cohort)

    checks = {
        "source_58e_expected_class": p58e.get("overall_class")
        == "robustness_reframed_as_synchronized_condition_coarrival",
        "seventeen_margin_rows_loaded": len(cohort) == 17,
        "fixed_reference_roles_present": all_fixed_roles_present,
        "all_fields_available": fields_available,
        "analysis_only": True,
    }
    overall_class = "minimal_spatial_coarrival_test_ready" if all(checks.values()) else "minimal_test_design_incomplete"
    verdict = (
        "step58f_minimal_spatial_coarrival_test_ready_non_promoting"
        if overall_class == "minimal_spatial_coarrival_test_ready"
        else "step58f_minimal_test_design_incomplete_non_promoting"
    )
    result = {
        "schema_name": "P30Step58FSynchronizedCoarrivalMinimalTestDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_design",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "cohort_rows": cohort,
            "role_counts": role_counts,
            "minimal_test": {
                "name": "spatial_synchronized_coarrival_audit",
                "mode": "analysis_only_over_existing_field_dumps",
                "local_surface": "inner support band around loaded_mask_key",
                "steps": [85, 90],
                "question": (
                    "Do material-bearing cells co-localize with non-collapsing/outward local J cells "
                    "during the approach window?"
                ),
                "positive_references": [
                    "positive_surplus_condition_candidate",
                    "positive_boundary_edge",
                ],
                "controls": [
                    "material_ready_turning_collapse_control",
                    "turning_without_material_control",
                    "partial_material_context_control",
                    "subthreshold_control",
                ],
                "promotion_guard": (
                    "Do not optimize the 58A scalar thresholds. Use the audit only to decide whether a "
                    "reusable spatial co-arrival condition exists."
                ),
                "decision_classes": [
                    "spatial_coarrival_separates_surplus_reference",
                    "spatial_coarrival_selects_edge_and_surplus_but_not_controls",
                    "scalar_coarrival_without_spatial_discriminant",
                    "field_evidence_incomplete",
                ],
            },
            "interpretation": (
                "58F turns the retained Step 58 object into a bounded discriminant. If robustness is an "
                "emergent co-arrival condition, the smallest next question is whether the co-arrival is "
                "also local in space. This tests a reusable condition geometry without starting another "
                "parameter search."
            ),
            "next_step": {
                "step_id": "58G",
                "title": "Spatial Synchronized Co-Arrival Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Measure material/J co-localization in the existing 55M field rows and classify whether "
                    "the synchronized co-arrival object has spatial content."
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
            "source_58e_summary": _rel(args.source_58e_summary),
            "source_58b_summary": _rel(args.source_58b_summary),
            "source_58d_summary": _rel(args.source_58d_summary),
            "source_57a_field_rows": _rel(args.source_57a_field_rows),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_cohort_rows.jsonl", cohort)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58F - Synchronized Co-Arrival Minimal Test Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Cohort rows: {len(cohort)}",
                f"- Role counts: `{json.dumps(role_counts, sort_keys=True)}`",
                "- CUDA: none; analysis-only design.",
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
                "cohort_rows": len(cohort),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58G",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
