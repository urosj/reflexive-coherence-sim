#!/usr/bin/env python3
"""P30 Step 57A: plan bounded integration for post90 recovery evidence."""

from __future__ import annotations

import argparse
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


SOURCE_56J_SUMMARY = (
    ROOT
    / "outputs/p30/step56j-post90-recovery-evidence-classifier-v1"
    / "p30_step56j_post90_recovery_evidence_classifier_summary.json"
)
SOURCE_56L_SUMMARY = (
    ROOT
    / "outputs/p30/step56l-precursor-evidence-classifier-v1"
    / "p30_step56l_precursor_evidence_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step57a-post90-recovery-evidence-integration-plan-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step57a_post90_recovery_evidence_integration_plan_summary_v1.json"


SOURCE_SURFACE_PREFIXES = ("53f_", "53j_", "53p_", "54f_", "54s_", "55j_")
POST_CLASSIFIER_PROBE_PREFIXES = ("55p_", "56b_")


INTRO = """\
Step 57A applies the bounded integration gate introduced after Step 56.

The post90 material-recovery classifier reached reuse grade, so the next move
is not another probe. 57A inventories current outputs/* evidence and defines a
fixed historical slice for backcast:

  rows must have a recorded field dump,
  a source mask / loaded mask,
  C and J fields at steps 90 and 95,
  and must not already be part of the 55M source surface or later lip probes.

This keeps integration bounded: if there is usable old evidence, 57B backcasts
only that slice. If not, 57B should become the Step90 boundary interrogation.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Plan P30 Step 57A post90 recovery evidence integration.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--outputs-root", type=Path, default=ROOT / "outputs/p30")
    parser.add_argument("--source-56j-summary", type=Path, default=SOURCE_56J_SUMMARY)
    parser.add_argument("--source-56l-summary", type=Path, default=SOURCE_56L_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step57a_post90_recovery_evidence_integration_plan")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _summary_paths(outputs_root: Path) -> list[Path]:
    return sorted(outputs_root.glob("step*/**/*_summary.json"))


def _row_bucket(row_id: str) -> str:
    lowered = row_id.lower()
    if lowered.startswith(SOURCE_SURFACE_PREFIXES):
        return "source_surface_55m"
    if lowered.startswith(POST_CLASSIFIER_PROBE_PREFIXES):
        return "post_classifier_probe"
    return "historical_candidate"


def _field_has_required_steps(field_dump: Path) -> tuple[bool, str]:
    try:
        with np.load(field_dump) as fields:
            required_keys = [
                "post_core_pre_closure__C_field__steps",
                "post_J_postclamp__Jx_field__steps",
                "post_J_postclamp__Jy_field__steps",
            ]
            for key in required_keys:
                if key not in fields.files:
                    return False, f"missing_{key}"
            required = {90, 95}
            for key in required_keys:
                steps = {int(value) for value in np.asarray(fields[key]).tolist()}
                if not required.issubset(steps):
                    return False, f"missing_steps_90_95_for_{key}"
    except Exception as exc:  # pragma: no cover - diagnostic script
        return False, f"npz_open_failed:{exc}"
    return True, "required_fields_present"


def _mask_ready(run: dict[str, Any]) -> tuple[bool, str]:
    mask_path = ROOT / str(run.get("source_masks_npz") or "")
    key = run.get("loaded_mask_key")
    if not mask_path.exists():
        return False, "source_masks_missing"
    if not key:
        return False, "loaded_mask_key_missing"
    try:
        with np.load(mask_path) as masks:
            if key not in masks.files:
                return False, "loaded_mask_key_absent_from_npz"
    except Exception as exc:  # pragma: no cover - diagnostic script
        return False, f"mask_open_failed:{exc}"
    return True, "loaded_mask_available"


def _rows_from_summaries(paths: list[Path]) -> list[dict[str, Any]]:
    rows = []
    for summary_path in paths:
        try:
            summary = _load_json(summary_path)
        except Exception:
            continue
        for run in summary.get("prepare_runs") or []:
            if not run.get("row_id"):
                continue
            if not run.get("field_dump") or not run.get("source_masks_npz"):
                continue
            field_path = ROOT / str(run["field_dump"])
            field_ready, field_reason = _field_has_required_steps(field_path) if field_path.exists() else (False, "field_dump_missing")
            mask_ready, mask_reason = _mask_ready(run)
            row_id = str(run["row_id"])
            rows.append(
                {
                    "row_id": row_id,
                    "seed": run.get("seed"),
                    "row_family": run.get("row_family"),
                    "row_role": run.get("row_role"),
                    "load_id": run.get("load_id"),
                    "summary_path": _rel(summary_path),
                    "field_dump": run.get("field_dump"),
                    "source_masks_npz": run.get("source_masks_npz"),
                    "loaded_mask_key": run.get("loaded_mask_key"),
                    "status": run.get("status"),
                    "bucket": _row_bucket(row_id),
                    "field_ready": field_ready,
                    "field_reason": field_reason,
                    "mask_ready": mask_ready,
                    "mask_reason": mask_reason,
                    "integration_eligible": bool(field_ready and mask_ready and _row_bucket(row_id) == "historical_candidate"),
                }
            )
    return rows


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_56j = _load_json(args.source_56j_summary)
    source_56l = _load_json(args.source_56l_summary)
    rows = _rows_from_summaries(_summary_paths(args.outputs_root))
    eligible = [row for row in rows if row["integration_eligible"]]
    buckets: dict[str, int] = {}
    for row in rows:
        buckets[row["bucket"]] = buckets.get(row["bucket"], 0) + 1
    if eligible:
        overall_class = "bounded_historical_backcast_slice_available"
        verdict = "step57a_bounded_historical_backcast_slice_available_non_promoting"
        next_step = "57B_targeted_historical_backcast"
    else:
        overall_class = "historical_backcast_telemetry_absent_step90_interrogation_next"
        verdict = "step57a_historical_backcast_telemetry_absent_step90_interrogation_next_non_promoting"
        next_step = "57B_step90_boundary_interrogation"
    checks = {
        "source_56j_reuse_grade_classifier": (source_56j.get("post_result_classification") or {}).get("overall_class")
        == "post90_material_recovery_reusable_local_phase_classifier",
        "source_56l_expected_boundary": (source_56l.get("post_result_classification") or {}).get("overall_class")
        == "post90_recovery_reusable_classifier_without_pre90_generator_handle",
        "field_inventory_completed": bool(rows),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step57APost90RecoveryEvidenceIntegrationPlanSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "bucket_counts": buckets,
            "total_field_rows": len(rows),
            "eligible_historical_rows": eligible,
            "all_field_rows": rows,
            "integration_contract": {
                "classifier": "post90_material_recovery",
                "required_fields": [
                    "post_core_pre_closure__C_field at steps 90 and 95",
                    "post_J_postclamp__Jx_field at steps 90 and 95",
                    "post_J_postclamp__Jy_field at steps 90 and 95",
                    "loaded mask available in source_masks_npz",
                ],
                "excluded_rows": [
                    "55M source surface rows already used to define/backtest classifier",
                    "later 55P/56B lip probes used after classifier definition",
                ],
                "fixed_slice_policy": "apply to all eligible historical rows currently visible under outputs/p30",
                "no_legacy_path_reference": True,
            },
            "interpretation": (
                "57A makes the integration gate concrete. Current outputs contain a small historical slice, so "
                "the next step should backcast that fixed slice before any Step90 probe."
            ),
            "next_step": {
                "step_id": "57B",
                "title": "Targeted Historical Backcast" if eligible else "Step90 Boundary Interrogation",
                "mode": "analysis_only" if eligible else "analysis_first_probe_design",
                "purpose": next_step,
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
            "source_56j_summary": _rel(args.source_56j_summary),
            "source_56l_summary": _rel(args.source_56l_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_field_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 57A - Post90 Recovery Evidence Integration Plan",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Total field rows: {len(rows)}",
                f"- Eligible historical rows: {len(eligible)}",
                f"- Bucket counts: {buckets}",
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
                "total_field_rows": len(rows),
                "eligible_historical_rows": len(eligible),
                "bucket_counts": buckets,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "57B",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
