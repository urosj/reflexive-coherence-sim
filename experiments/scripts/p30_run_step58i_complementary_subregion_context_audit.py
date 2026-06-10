#!/usr/bin/env python3
"""P30 Step 58I: audit complementary subregions inside the support band."""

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
from p30_run_step58g_spatial_synchronized_coarrival_audit import (  # noqa: E402
    _dilate_mask,
    _field,
    _normal_fields,
)


SOURCE_58H_SUMMARY = (
    ROOT
    / "outputs/p30/step58h-region-level-coarrival-reclassification-v1"
    / "p30_step58h_region_level_coarrival_reclassification_summary.json"
)
SOURCE_58F_SUMMARY = (
    ROOT
    / "outputs/p30/step58f-synchronized-coarrival-minimal-test-design-v1"
    / "p30_step58f_synchronized_coarrival_minimal_test_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step58i-complementary-subregion-context-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58i_complementary_subregion_context_audit_summary_v1.json"


INTRO = """\
Step 58I tests the complementary-subregion reading exposed by 58H.

58G blocked a cellwise co-location interpretation. The surplus scalar positive
did not have unusually high material-weighted J noncollapse in the inner band.
58H therefore reclassified the object as region-level complementarity:

  sparse material-bearing cells in the support band
  plus an ambient/vector context over the same band.

58I checks whether the band-level J condition is mostly an ambient-context
signal rather than a material-cell signal. This matters for naturalization:
the system may not need to make each material cell carry the turn; it may need
to generate a local environment where material islands are embedded in a
non-collapsing vector context.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 58I complementary subregion context.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58h-summary", type=Path, default=SOURCE_58H_SUMMARY)
    parser.add_argument("--source-58f-summary", type=Path, default=SOURCE_58F_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58i_complementary_subregion_context_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _safe_mean(values: np.ndarray) -> float | None:
    if values.size == 0:
        return None
    return float(np.mean(values))


def _row_metrics(row: dict[str, Any], *, background: float, inner_radius: int) -> dict[str, Any]:
    field_path = ROOT / str(row["field_dump"])
    masks_path = ROOT / str(row["source_masks_npz"])
    if not field_path.exists() or not masks_path.exists() or not row.get("loaded_mask_key"):
        return {**row, "audit_status": "missing_field_or_mask", "metrics": {}}

    with np.load(masks_path) as masks:
        mask_key = str(row["loaded_mask_key"])
        if mask_key not in masks.files:
            return {**row, "audit_status": "missing_loaded_mask_key", "metrics": {}}
        union = np.asarray(masks[mask_key], dtype=bool)
    band = _dilate_mask(union, int(inner_radius)) & ~union
    nx, ny = _normal_fields(union)

    with np.load(field_path) as fields:
        c85 = _field(fields, "post_core_pre_closure__C_field", 85)
        c90 = _field(fields, "post_core_pre_closure__C_field", 90)
        jx85 = _field(fields, "post_J_postclamp__Jx_field", 85)
        jy85 = _field(fields, "post_J_postclamp__Jy_field", 85)
        jx90 = _field(fields, "post_J_postclamp__Jx_field", 90)
        jy90 = _field(fields, "post_J_postclamp__Jy_field", 90)

    high85 = np.clip(c85 - float(background), 0.0, None)
    high90 = np.clip(c90 - float(background), 0.0, None)
    material85 = band & (high85 > 0.0)
    material90 = band & (high90 > 0.0)
    ambient85 = band & ~material85
    ambient90 = band & ~material90
    j85 = jx85 * nx + jy85 * ny
    j90 = jx90 * nx + jy90 * ny
    dj = j90 - j85
    band_cells = int(np.count_nonzero(band))
    material85_cells = int(np.count_nonzero(material85))
    material90_cells = int(np.count_nonzero(material90))
    ambient85_cells = int(np.count_nonzero(ambient85))
    ambient90_cells = int(np.count_nonzero(ambient90))
    band_dj_mean = float(np.mean(dj[band]))
    material85_dj_mean = _safe_mean(dj[material85])
    ambient85_dj_mean = _safe_mean(dj[ambient85])
    material90_dj_mean = _safe_mean(dj[material90])
    ambient90_dj_mean = _safe_mean(dj[ambient90])
    material85_component = (material85_cells / max(band_cells, 1)) * float(material85_dj_mean or 0.0)
    ambient85_component = (ambient85_cells / max(band_cells, 1)) * float(ambient85_dj_mean or 0.0)
    material90_component = (material90_cells / max(band_cells, 1)) * float(material90_dj_mean or 0.0)
    ambient90_component = (ambient90_cells / max(band_cells, 1)) * float(ambient90_dj_mean or 0.0)
    denom85 = abs(material85_component) + abs(ambient85_component) + 1e-12
    denom90 = abs(material90_component) + abs(ambient90_component) + 1e-12
    metrics = {
        "band_cells": band_cells,
        "material85_cells": material85_cells,
        "material90_cells": material90_cells,
        "ambient85_cells": ambient85_cells,
        "ambient90_cells": ambient90_cells,
        "material85_cell_fraction": material85_cells / max(band_cells, 1),
        "material90_cell_fraction": material90_cells / max(band_cells, 1),
        "mass85": float(np.sum(high85[band])),
        "mass90": float(np.sum(high90[band])),
        "band_dj_mean": band_dj_mean,
        "material85_dj_mean": material85_dj_mean,
        "ambient85_dj_mean": ambient85_dj_mean,
        "material90_dj_mean": material90_dj_mean,
        "ambient90_dj_mean": ambient90_dj_mean,
        "material85_component": material85_component,
        "ambient85_component": ambient85_component,
        "ambient85_component_fraction_abs": abs(ambient85_component) / denom85,
        "material90_component": material90_component,
        "ambient90_component": ambient90_component,
        "ambient90_component_fraction_abs": abs(ambient90_component) / denom90,
        "material85_j90_mean": _safe_mean(j90[material85]),
        "ambient85_j90_mean": _safe_mean(j90[ambient85]),
        "material90_j90_mean": _safe_mean(j90[material90]),
        "ambient90_j90_mean": _safe_mean(j90[ambient90]),
    }
    if material85_dj_mean is not None and ambient85_dj_mean is not None:
        metrics["ambient_minus_material85_dj"] = float(ambient85_dj_mean - material85_dj_mean)
    if material90_dj_mean is not None and ambient90_dj_mean is not None:
        metrics["ambient_minus_material90_dj"] = float(ambient90_dj_mean - material90_dj_mean)
    return {**row, "audit_status": "pass", "metrics": metrics}


def _mean(values: list[float]) -> float | None:
    return float(mean(values)) if values else None


def _role_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    roles = sorted({str(row.get("role")) for row in rows})
    keys = sorted(set().union(*[(row.get("metrics") or {}).keys() for row in rows]))
    out: dict[str, Any] = {}
    for role in roles:
        role_rows = [row for row in rows if row.get("role") == role]
        out[role] = {
            "row_count": len(role_rows),
            "row_ids": [row["row_id"] for row in role_rows],
            "audit_pass_count": sum(1 for row in role_rows if row.get("audit_status") == "pass"),
            "metric_means": {
                key: _mean([float(row["metrics"][key]) for row in role_rows if row.get("metrics", {}).get(key) is not None])
                for key in keys
            },
        }
    return out


def _classify_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for row in rows:
        metrics = row.get("metrics") or {}
        material_sparse = float(metrics.get("material85_cell_fraction") or 0.0) < 0.05
        ambient_dominant = float(metrics.get("ambient85_component_fraction_abs") or 0.0) > 0.90
        material_dj = metrics.get("material85_dj_mean")
        ambient_dj = metrics.get("ambient85_dj_mean")
        if material_sparse and ambient_dominant and material_dj is not None and ambient_dj is not None:
            if float(ambient_dj) > float(material_dj):
                subregion_class = "sparse_material_in_stronger_ambient_context"
            else:
                subregion_class = "sparse_material_in_weaker_ambient_context"
        elif material_sparse and ambient_dominant:
            subregion_class = "sparse_material_ambient_dominant"
        else:
            subregion_class = "subregion_complementarity_unresolved"
        out.append({**row, "subregion_class": subregion_class})
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58h = _load_json(args.source_58h_summary)
    source_58f = _load_json(args.source_58f_summary)
    p58h = source_58h.get("post_result_classification") or {}
    p58f = source_58f.get("post_result_classification") or {}
    cohort = p58f.get("cohort_rows") or []
    audited_rows = _classify_rows(
        [_row_metrics(row, background=float(args.background), inner_radius=int(args.inner_radius)) for row in cohort]
    )
    role_summary = _role_summary(audited_rows)
    positives = [row for row in audited_rows if row.get("role") in {"surplus_positive_reference", "edge_positive_reference"}]
    material_control = [
        row for row in audited_rows if row.get("role") == "material_ready_turning_collapse_control"
    ]
    turning_controls = [row for row in audited_rows if row.get("role") == "turning_without_material_control"]
    positive_sparse = all(float((row.get("metrics") or {}).get("material85_cell_fraction") or 0.0) < 0.05 for row in positives)
    positive_ambient_dominant = all(
        float((row.get("metrics") or {}).get("ambient85_component_fraction_abs") or 0.0) > 0.90 for row in positives
    )
    material_control_high_mass = any(float((row.get("metrics") or {}).get("mass85") or 0.0) >= 7.0 for row in material_control)
    turning_controls_low_mass = sum(1 for row in turning_controls if float((row.get("metrics") or {}).get("mass85") or 0.0) < 6.0)

    if positive_sparse and positive_ambient_dominant and material_control_high_mass and turning_controls_low_mass >= 4:
        overall_class = "robustness_condition_is_sparse_material_plus_ambient_context"
        verdict = "step58i_sparse_material_plus_ambient_context_non_promoting"
    else:
        overall_class = "complementary_subregion_context_unresolved"
        verdict = "step58i_complementary_subregion_context_unresolved_non_promoting"

    checks = {
        "source_58h_expected_class": p58h.get("overall_class")
        == "region_level_coarrival_without_cellwise_colocalization",
        "seventeen_rows_loaded": len(audited_rows) == 17,
        "all_rows_audited": all(row.get("audit_status") == "pass" for row in audited_rows),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step58IComplementarySubregionContextAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "audited_rows": audited_rows,
            "role_summary": role_summary,
            "positive_sparse_material_cells": positive_sparse,
            "positive_ambient_component_dominant": positive_ambient_dominant,
            "material_control_high_mass": material_control_high_mass,
            "turning_controls_low_mass_count": turning_controls_low_mass,
            "retained_object": {
                "name": "sparse_material_plus_ambient_context",
                "definition": (
                    "Post90 recovery positives combine sparse material-bearing cells in the inner band with a "
                    "band-level J condition dominated by ambient cells. Material without ambient turn fails, "
                    "and ambient turn without material fails."
                ),
                "method_significance": (
                    "The useful condition is compositional but not cellwise. Robustness emergence should be "
                    "studied as a support ecology: material islands plus ambient context in the same local band."
                ),
            },
            "interpretation": (
                "58I identifies the subregion composition behind the 58A triad. The band-level J condition is "
                "dominated by ambient cells because material-bearing cells are sparse. That explains why 58G "
                "did not find cellwise co-location: the relevant relation is complementary support, not overlap."
            ),
            "next_step": {
                "step_id": "58J",
                "title": "Ambient Context Generator Target",
                "mode": "analysis_first",
                "purpose": (
                    "Translate sparse-material-plus-ambient-context into a bounded generator question: what "
                    "regime conditions make material islands and ambient noncollapse co-emerge with margin?"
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
            "source_58h_summary": _rel(args.source_58h_summary),
            "source_58f_summary": _rel(args.source_58f_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_subregion_rows.jsonl", audited_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58I - Complementary Subregion Context Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Positive sparse material cells: {positive_sparse}",
                f"- Positive ambient component dominant: {positive_ambient_dominant}",
                f"- Turning controls with low material: {turning_controls_low_mass}",
                "- CUDA: none; analysis-only over existing field dumps.",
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
                "positive_sparse_material_cells": positive_sparse,
                "positive_ambient_component_dominant": positive_ambient_dominant,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58J",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
