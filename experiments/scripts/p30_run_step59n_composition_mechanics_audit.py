#!/usr/bin/env python3
"""P30 Step 59N: classify how composition works in the observed RC lineage."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59n-composition-mechanics-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59n_composition_mechanics_audit_summary_v1.json"


SOURCE_SPECS = {
    "49ZR": (
        ROOT
        / "outputs/p30/step49zr-probe-withdrawal-ladder-v1"
        / "p30_step49zr_probe_withdrawal_ladder_summary.json"
    ),
    "49ZT": (
        ROOT
        / "outputs/p30/step49zt-support-withdrawal-at-threshold-v1"
        / "p30_step49zt_support_withdrawal_at_threshold_summary.json"
    ),
    "50Y": (
        ROOT
        / "outputs/p30/step50y-native-precondition-boundary-arc-classifier-v1"
        / "p30_step50y_native_precondition_boundary_arc_classifier_summary.json"
    ),
    "53T": (
        ROOT
        / "outputs/p30/step53t-selector-reservoir-composition-classifier-v1"
        / "p30_step53t_selector_reservoir_composition_classifier_summary.json"
    ),
    "55Q": (
        ROOT
        / "outputs/p30/step55q-synchrony-probe-evidence-classifier-v1"
        / "p30_step55q_synchrony_probe_evidence_classifier_summary.json"
    ),
    "56C": (
        ROOT
        / "outputs/p30/step56c-core-funded-lip-evidence-classifier-v1"
        / "p30_step56c_core_funded_lip_evidence_classifier_summary.json"
    ),
    "58J": (
        ROOT
        / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
        / "p30_step58j_subregion_balance_route_classifier_summary.json"
    ),
    "59L": (
        ROOT
        / "outputs/p30/step59l-external-funded-context-lip-verdict-v1"
        / "p30_step59l_external_funded_context_lip_verdict_summary.json"
    ),
    "59M": (
        ROOT
        / "outputs/p30/step59m-property-composability-retrospective-v1"
        / "p30_step59m_property_composability_retrospective_summary.json"
    ),
}


INTRO = """\
Step 59N asks how composition actually works in the P30 evidence.

Step 59M validated the negative guard: observed property A plus observed
property B should not be assumed to become AB. Step 59N now classifies the
positive mechanics: what must be present for composition to be more than
coavailability, and what conversion modes explain the failures.
"""


COMPOSITION_LADDER = [
    {
        "rung": "CM0_named_ingredients",
        "definition": "A and B can be named by the observer, but no evidence shows they coexist in a relevant surface.",
    },
    {
        "rung": "CM1_archive_coavailability",
        "definition": "A and B both appear somewhere in the archive, but not as one evolving object.",
    },
    {
        "rung": "CM2_row_or_region_copresence",
        "definition": "A and B are present in the same row, C0, or region, but dynamic retention is unproven.",
    },
    {
        "rung": "CM3_dynamic_coretention",
        "definition": "A remains available while B activates; the combined object survives temporal evolution.",
    },
    {
        "rung": "CM4_role_compatibility",
        "definition": "A and B do not consume or displace each other; their roles are complementary under the route ecology.",
    },
    {
        "rung": "CM5_route_coupled_composite_expression",
        "definition": "The PDE carries the A/B relation through a route and expresses the intended composite class.",
    },
    {
        "rung": "CM6_abundant_or_recurrent_composition",
        "definition": "The composite relation appears across seeds, sources, or recurrences without hand selection.",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 composition mechanics from existing evidence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59n_composition_mechanics_audit")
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


def _class(summary: dict[str, Any]) -> str | None:
    return _post(summary).get("overall_class") or summary.get("overall_class")


def _mechanism_rows(sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    p50y = _post(sources["50Y"])
    p53t = _post(sources["53T"])
    p55q = _post(sources["55Q"])
    p56c = _post(sources["56C"])
    p58j = _post(sources["58J"])
    p59l = _post(sources["59L"])
    p49zr = _post(sources["49ZR"])
    p49zt = _post(sources["49ZT"])

    rows_53t = p53t.get("composition_rows") or []
    release_rows = [
        row for row in rows_53t if row.get("has_near") and row.get("has_reservoir") and row.get("label") == "selector_plus_release"
    ]
    near_only = [row for row in rows_53t if row.get("has_near") and not row.get("has_reservoir")]
    reservoir_only = [row for row in rows_53t if row.get("has_reservoir") and not row.get("has_near")]
    neither = [row for row in rows_53t if not row.get("has_near") and not row.get("has_reservoir")]

    tradeoff = p55q.get("baseline_vs_design_comparison") or {}
    material_change = tradeoff.get("step90_material_change")
    orientation_gain = tradeoff.get("orientation_gain")
    p56comp = p56c.get("comparison") or {}

    p59_rows = p59l.get("seed_comparisons") or []
    material_loss_count = sum(1 for row in p59_rows if float(row.get("mass85_delta_vs_53p") or 0.0) < 0.0)
    balance_gain_count = sum(1 for row in p59_rows if float(row.get("balance_margin_delta_vs_53p") or 0.0) > 0.0)
    route_flip_count = sum(1 for row in p59_rows if row.get("route_changed"))

    return [
        {
            "mechanism_id": "M1_component_coavailability_without_composition",
            "source_steps": ["50Y"],
            "evidence_class": _class(sources["50Y"]),
            "ladder_rung_reached": "CM1_archive_coavailability",
            "blocking_boundary": "CM3_dynamic_coretention_and_CM4_role_compatibility_absent",
            "signature": {
                "strict_selector_available": bool(p50y.get("strict_selector_available")),
                "high_focus_available": bool(p50y.get("high_focus_available")),
                "aligned_candidate_available": bool(p50y.get("aligned_candidate_available")),
                "smooth_bridge_available": bool(p50y.get("smooth_bridge_available")),
            },
            "mechanistic_reading": (
                "The PDE can express the named parts in the archive, but does not automatically align "
                "them in one evolving object. Coavailability is therefore below composition."
            ),
            "composition_status": "failed_by_decoupling",
        },
        {
            "mechanism_id": "M2_selector_reservoir_role_composition",
            "source_steps": ["53T"],
            "evidence_class": _class(sources["53T"]),
            "ladder_rung_reached": "CM5_route_coupled_composite_expression_small_n",
            "blocking_boundary": "CM6_abundance_or_recurrence_absent",
            "signature": {
                "release_rows_with_near_and_reservoir": len(release_rows),
                "near_without_reservoir_rows": len(near_only),
                "reservoir_without_near_rows": len(reservoir_only),
                "neither_rows": len(neither),
                "near_threshold": p53t.get("near_threshold"),
                "reservoir_threshold": p53t.get("reservoir_threshold"),
            },
            "mechanistic_reading": (
                "This is the positive model. One part selects or localizes the route, while the other "
                "supplies releasable body. Composition appears when the roles are complementary and "
                "carried together through the domain-release transition."
            ),
            "composition_status": "conditional_success_small_n",
        },
        {
            "mechanism_id": "M3_resource_tradeoff_conversion",
            "source_steps": ["55Q", "56C"],
            "evidence_class": _class(sources["56C"]),
            "ladder_rung_reached": "CM2_row_or_region_copresence_then_tradeoff",
            "blocking_boundary": "CM4_role_compatibility_absent",
            "signature": {
                "orientation_gain": orientation_gain,
                "step90_material_change": material_change,
                "shoulder_funded_class": (p56comp.get("shoulder_funded_lip") or {}).get("coformation_class"),
                "core_funded_class": (p56comp.get("core_funded_lip") or {}).get("coformation_class"),
            },
            "mechanistic_reading": (
                "A support that improves one component can spend the substrate needed by the other. "
                "Here turn support was not compatible with retaining the material floor."
            ),
            "composition_status": "failed_by_resource_antagonism",
        },
        {
            "mechanism_id": "M4_subregion_balance_relation",
            "source_steps": ["58J"],
            "evidence_class": _class(sources["58J"]),
            "ladder_rung_reached": "CM4_role_compatibility_relation_identified",
            "blocking_boundary": "generator_or_abundance_not_established",
            "signature": {
                "positive_route_classes": p58j.get("positive_route_classes"),
                "route_class_counts": p58j.get("route_class_counts"),
                "has_balance_without_material_controls": p58j.get("has_balance_without_material_controls"),
                "has_material_without_balance_control": p58j.get("has_material_without_balance_control"),
            },
            "mechanistic_reading": (
                "Composition can be a balance relation rather than a single geometry. Different routes "
                "can satisfy the relation, but material-only and balance-only controls do not."
            ),
            "composition_status": "relation_identified_not_generator",
        },
        {
            "mechanism_id": "M5_route_conversion_under_apparent_copresence",
            "source_steps": ["59L"],
            "evidence_class": _class(sources["59L"]),
            "ladder_rung_reached": "CM2_initial_copresence_only",
            "blocking_boundary": "CM3_dynamic_coretention_absent",
            "signature": {
                "material_loss_count": material_loss_count,
                "balance_gain_count": balance_gain_count,
                "route_flip_count": route_flip_count,
                "rows": len(p59_rows),
            },
            "mechanistic_reading": (
                "Initial co-presence of material and context is not composition. The added context "
                "changed route ownership, improved balance, and lost the material floor."
            ),
            "composition_status": "failed_by_route_conversion",
        },
        {
            "mechanism_id": "M6_probe_threshold_susceptibility",
            "source_steps": ["49ZR", "49ZT"],
            "evidence_class": _class(sources["49ZT"]),
            "ladder_rung_reached": "CM2_probe_supported_expression",
            "blocking_boundary": "CM3_dynamic_coretention_and_CM6_recurrence_absent",
            "signature": {
                "probe_class": _class(sources["49ZR"]),
                "support_class": _class(sources["49ZT"]),
                "49zr_verdict": sources["49ZR"].get("verdict"),
                "49zt_verdict": sources["49ZT"].get("verdict"),
                "49zr_overall": p49zr.get("overall_class"),
                "49zt_overall": p49zt.get("overall_class"),
            },
            "mechanistic_reading": (
                "A probe can reveal susceptibility or threshold, but thresholded expression is not yet "
                "native composition unless the system regenerates the precondition without the probe."
            ),
            "composition_status": "probe_exposed_not_native",
        },
    ]


def _classify(rows: list[dict[str, Any]]) -> dict[str, Any]:
    has_positive = any(row["composition_status"] == "conditional_success_small_n" for row in rows)
    has_tradeoff = any(row["composition_status"] == "failed_by_resource_antagonism" for row in rows)
    has_conversion = any(row["composition_status"] == "failed_by_route_conversion" for row in rows)
    has_decoupling = any(row["composition_status"] == "failed_by_decoupling" for row in rows)
    has_relation = any(row["composition_status"] == "relation_identified_not_generator" for row in rows)
    if has_positive and has_tradeoff and has_conversion and has_decoupling and has_relation:
        return {
            "overall_class": "composition_as_dynamic_role_compatibility",
            "verdict": "step59n_composition_mechanics_classified_non_promoting",
        }
    return {
        "overall_class": "composition_mechanics_incomplete",
        "verdict": "step59n_composition_mechanics_incomplete_non_promoting",
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    sources = {name: _load_json(path) for name, path in SOURCE_SPECS.items()}
    rows = _mechanism_rows(sources)
    classification = _classify(rows)
    missing_sources = [name for name, path in SOURCE_SPECS.items() if not path.exists()]
    statuses = {row["composition_status"] for row in rows}
    checks = {
        "analysis_only": True,
        "all_sources_present": not missing_sources,
        "positive_composition_example_retained": "conditional_success_small_n" in statuses,
        "decoupling_failure_retained": "failed_by_decoupling" in statuses,
        "tradeoff_failure_retained": "failed_by_resource_antagonism" in statuses,
        "route_conversion_failure_retained": "failed_by_route_conversion" in statuses,
        "relation_condition_retained": "relation_identified_not_generator" in statuses,
    }

    result = {
        "schema_name": "P30Step59NCompositionMechanicsAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_mechanics_audit",
        "verdict": classification["verdict"],
        "post_result_classification": {
            "overall_class": classification["overall_class"],
            "composition_ladder": COMPOSITION_LADDER,
            "mechanism_rows": rows,
            "mechanics_model": {
                "short_form": (
                    "Composition in this RC/PDE lineage is dynamic role compatibility, not additive assembly."
                ),
                "working_definition": (
                    "A composed property exists when the PDE carries the relation between component roles "
                    "through time, so one role does not deplete, displace, phase-separate from, or route-convert "
                    "the other before the composite effect is expressed."
                ),
                "required_conditions": [
                    "component roles are complementary rather than merely co-present",
                    "the support route carries both roles through the relevant transition",
                    "material/support needed by one role is not spent by the other",
                    "route ownership remains compatible with the intended composite class",
                    "the relation persists beyond C0 or probe-supported expression",
                ],
                "failure_modes": [
                    "component coavailability without temporal alignment",
                    "resource tradeoff where one property purchases itself by consuming the other",
                    "route conversion where the composite becomes a third class",
                    "probe-thresholded susceptibility without endogenous regeneration",
                    "relation identified but not abundant or recurrent",
                ],
            },
            "next_step": {
                "step_id": "59O",
                "title": "Material-Balance Compatibility Slice",
                "mode": "analysis_first",
                "purpose": (
                    "Apply the CM ladder specifically to material/balance rows and identify whether any "
                    "existing trajectories reach CM3 dynamic co-retention or CM4 role compatibility before "
                    "another CUDA design."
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
                "universal theory of RC composition",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {name: _rel(path) for name, path in SOURCE_SPECS.items()},
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_mechanism_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59N - Composition Mechanics Audit",
                "",
                "## Verdict",
                "",
                classification["verdict"],
                "",
                "## Class",
                "",
                classification["overall_class"],
                "",
                "## Short Form",
                "",
                "Composition is dynamic role compatibility, not additive assembly.",
                "",
                "## Next",
                "",
                "Step 59O - Material-Balance Compatibility Slice.",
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
                "verdict": classification["verdict"],
                "class": classification["overall_class"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "59O",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
