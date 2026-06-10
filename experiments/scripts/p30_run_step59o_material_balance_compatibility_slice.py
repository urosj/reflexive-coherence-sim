#!/usr/bin/env python3
"""P30 Step 59O: apply the composition ladder to material/balance evidence."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59o-material-balance-compatibility-slice-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59o_material_balance_compatibility_slice_summary_v1.json"

SOURCE_58J = (
    ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json"
)
SOURCE_59L = (
    ROOT
    / "outputs/p30/step59l-external-funded-context-lip-verdict-v1"
    / "p30_step59l_external_funded_context_lip_verdict_summary.json"
)
SOURCE_59N = (
    ROOT
    / "outputs/p30/step59n-composition-mechanics-audit-v1"
    / "p30_step59n_composition_mechanics_audit_summary.json"
)


INTRO = """\
Step 59O applies the 59N composition mechanics ladder to the specific Step 59
material/balance object.

The question is no longer whether material plus balance should compose. The
question is whether existing trajectories show dynamic material/balance
compatibility: material remains available while balance context is active and
the route does not convert the object into balance-only compensation.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify material/balance compatibility rows from existing P30 evidence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58j", type=Path, default=SOURCE_58J)
    parser.add_argument("--source-59l", type=Path, default=SOURCE_59L)
    parser.add_argument("--source-59n", type=Path, default=SOURCE_59N)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59o_material_balance_compatibility_slice")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _classify_archive_row(row: dict[str, Any]) -> dict[str, Any]:
    condition = str(row.get("condition_class") or "")
    pass_recovery = bool(row.get("post90_material_recovery_pass"))
    mass85 = float(row.get("mass85") or 0.0)
    margin = float(row.get("band_dj_margin_to_positive_envelope") or 0.0)
    route = row.get("route_class")
    if condition == "E3_recovery_emergence_observed" and pass_recovery:
        compat_class = "CM4_material_balance_compatible_edge"
        explanation = "material recovery and balance relation coexist through the observed transition"
    elif condition in {"E2_material_ready_turning_missing", "E1_material_without_full_context"}:
        compat_class = "CM2_material_without_full_balance_context"
        explanation = "material is available, but the balance/context relation is missing or subthreshold"
    elif condition == "E1_turning_without_material":
        compat_class = "CM2_balance_or_turning_without_material_retention"
        explanation = "balance/turning context is present without material retention"
    else:
        compat_class = "CM0_or_CM1_absent_or_subthreshold"
        explanation = "neither dynamic compatibility nor a clean single component is available"
    return {
        "row_id": row.get("row_id"),
        "source_role": row.get("role"),
        "condition_class": condition,
        "route_class": route,
        "compatibility_class": compat_class,
        "compatibility_explanation": explanation,
        "mass85": mass85,
        "band_dj_margin_to_positive_envelope": margin,
        "post90_material_recovery_pass": pass_recovery,
        "material85_component": row.get("material85_component"),
        "ambient85_component": row.get("ambient85_component"),
    }


def _classify_conversion_row(row: dict[str, Any]) -> dict[str, Any]:
    material_delta = float(row.get("mass85_delta_vs_53p") or 0.0)
    balance_delta = float(row.get("balance_margin_delta_vs_53p") or 0.0)
    if material_delta < 0.0 and balance_delta > 0.0 and row.get("route_changed"):
        compat_class = "CM2_to_C_route_conversion_balance_only"
    else:
        compat_class = "conversion_row_unresolved"
    return {
        "seed": row.get("seed"),
        "baseline_row_id": row.get("baseline_53p_row_id"),
        "conversion_row_id": row.get("row_id_59k"),
        "baseline_component_class": row.get("baseline_component_class"),
        "step59k_component_class": row.get("step59k_component_class"),
        "baseline_route_class": row.get("baseline_route_class"),
        "step59k_route_class": row.get("step59k_route_class"),
        "compatibility_class": compat_class,
        "mass85_delta_vs_53p": material_delta,
        "balance_margin_delta_vs_53p": balance_delta,
        "route_changed": row.get("route_changed"),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58j = _load_json(args.source_58j)
    source_59l = _load_json(args.source_59l)
    source_59n = _load_json(args.source_59n)
    p58j = _post(source_58j)
    p59l = _post(source_59l)
    p59n = _post(source_59n)
    archive_rows = [_classify_archive_row(row) for row in p58j.get("route_rows") or []]
    conversion_rows = [_classify_conversion_row(row) for row in p59l.get("seed_comparisons") or []]

    compatible_rows = [row for row in archive_rows if row["compatibility_class"] == "CM4_material_balance_compatible_edge"]
    material_only_rows = [
        row for row in archive_rows if row["compatibility_class"] == "CM2_material_without_full_balance_context"
    ]
    balance_only_rows = [
        row for row in archive_rows if row["compatibility_class"] == "CM2_balance_or_turning_without_material_retention"
    ]
    conversion_count = sum(
        1 for row in conversion_rows if row["compatibility_class"] == "CM2_to_C_route_conversion_balance_only"
    )
    compatible_routes = sorted({str(row.get("route_class")) for row in compatible_rows})
    if compatible_rows and material_only_rows and balance_only_rows and conversion_count == len(conversion_rows):
        overall_class = "material_balance_composition_exists_as_route_plural_compatible_edge"
        verdict = "step59o_material_balance_compatibility_slice_classified_non_promoting"
    else:
        overall_class = "material_balance_compatibility_slice_incomplete"
        verdict = "step59o_material_balance_compatibility_slice_incomplete_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59n_mechanics_loaded": p59n.get("overall_class") == "composition_as_dynamic_role_compatibility",
        "compatible_edge_rows_present": len(compatible_rows) >= 3,
        "material_only_controls_present": len(material_only_rows) >= 1,
        "balance_only_controls_present": len(balance_only_rows) >= 1,
        "conversion_rows_classified": conversion_count == len(conversion_rows) and bool(conversion_rows),
        "route_plurality_in_compatible_edges": len(compatible_routes) >= 2,
    }
    result = {
        "schema_name": "P30Step59OMaterialBalanceCompatibilitySliceSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_material_balance_slice",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "compatible_edge_count": len(compatible_rows),
            "material_only_count": len(material_only_rows),
            "balance_only_count": len(balance_only_rows),
            "conversion_count": conversion_count,
            "compatible_routes": compatible_routes,
            "archive_rows": archive_rows,
            "conversion_rows": conversion_rows,
            "interpretation": (
                "The archive does contain material/balance compatibility, but not as additive assembly. "
                "The compatible rows are route-plural edges where material recovery and balance relation "
                "coexist through the observed transition. The 59K/59L intervention did not move material-only "
                "anchors into that class; it converted them into balance-only compensation. Therefore the next "
                "generator question should preserve or reproduce the compatible edge relation, not add balance "
                "context to a material anchor."
            ),
            "next_step": {
                "step_id": "59P",
                "title": "Compatibility-Preserving Generator Question",
                "mode": "analysis_first",
                "purpose": (
                    "Define a bounded test around the compatible-edge relation itself: what preserves CM4 "
                    "material/balance compatibility through evolution, and can it be made more available "
                    "without converting to material-only or balance-only classes?"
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
            "source_58j": _rel(args.source_58j),
            "source_59l": _rel(args.source_59l),
            "source_59n": _rel(args.source_59n),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    archive_path = out_root / f"{args.artifact_stem}_archive_rows.jsonl"
    conversion_path = out_root / f"{args.artifact_stem}_conversion_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(archive_path, archive_rows)
    _write_jsonl(conversion_path, conversion_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59O - Material-Balance Compatibility Slice",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Counts",
                "",
                f"- Compatible edges: {len(compatible_rows)}",
                f"- Material-only controls: {len(material_only_rows)}",
                f"- Balance-only controls: {len(balance_only_rows)}",
                f"- Route-conversion rows: {conversion_count}",
                f"- Compatible routes: {', '.join(compatible_routes)}",
                "",
                "CUDA: none; analysis-only over existing P30 artifacts.",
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
                "compatible_edge_count": len(compatible_rows),
                "conversion_count": conversion_count,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "59P",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
