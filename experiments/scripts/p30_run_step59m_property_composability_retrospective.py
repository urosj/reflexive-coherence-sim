#!/usr/bin/env python3
"""P30 Step 59M: historical audit of property composability assumptions."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59m-property-composability-retrospective-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59m_property_composability_retrospective_summary_v1.json"


INTRO = """\
Step 59M pauses the Step 59 continuation and audits a broader methodological
assumption across the P30 lineage.

The risk is additive composability: we observe property A, observe property B,
then design as if A+B should express AB. Step 59K/59L showed the problem in a
clean form. Preserving a material anchor in C0 and adding external lip context
did not produce material/balance coformation. It produced a different class:
ambient-led balance-only conversion.

59M therefore asks whether this was an isolated Step 59 issue or a recurring
RC/PDE pattern in the historical evidence.
"""


SOURCE_SPECS = {
    "50F": (
        ROOT
        / "outputs/p30/step50f-naturalization-gap-classifier-v1"
        / "p30_step50f_naturalization_gap_classifier_summary.json"
    ),
    "50P": (
        ROOT
        / "outputs/p30/step50p-composition-outcome-classifier-v1"
        / "p30_step50p_composition_outcome_classifier_summary.json"
    ),
    "50AJ": (
        ROOT
        / "outputs/p30/step50aj-selector-focus-decoupling-classifier-v1"
        / "p30_step50aj_selector_focus_decoupling_classifier_summary.json"
    ),
    "50Y": (
        ROOT
        / "outputs/p30/step50y-native-precondition-boundary-arc-classifier-v1"
        / "p30_step50y_native_precondition_boundary_arc_classifier_summary.json"
    ),
    "53P": (
        ROOT
        / "outputs/p30/step53p-pre-domain-near-carrier-availability-gate-v1"
        / "p30_step53p_pre_domain_near_carrier_availability_gate_summary.json"
    ),
    "53T": (
        ROOT
        / "outputs/p30/step53t-selector-reservoir-composition-classifier-v1"
        / "p30_step53t_selector_reservoir_composition_classifier_summary.json"
    ),
    "55K": (
        ROOT
        / "outputs/p30/step55k-interface-capture-lip-probe-classifier-v1"
        / "p30_step55k_interface_capture_lip_probe_classifier_summary.json"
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
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit historical evidence for non-additive property composition in P30.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59m_property_composability_retrospective")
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


def _verdict(summary: dict[str, Any]) -> str | None:
    return summary.get("verdict") or _post(summary).get("verdict")


def _evidence_rows(sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "evidence_id": "E1_step50_selector_focus_decoupling",
            "steps": ["50F", "50P", "50AJ", "50Y"],
            "component_a": "native or source-specific selector competence",
            "component_b": "field/source high-focus or concentration",
            "projected_composite": "native selector-field aligned precondition",
            "actual_class": "native_components_available_without_native_composition",
            "conversion_class": "component_coavailability_without_native_composition",
            "supporting_classes": {
                "50F": _class(sources["50F"]),
                "50P": _class(sources["50P"]),
                "50AJ": _class(sources["50AJ"]),
                "50Y": _class(sources["50Y"]),
            },
            "why_it_matters": (
                "The system could express selector rows and high-focus rows, but the components "
                "separated by dose/phase and did not compose into the strict aligned object."
            ),
            "composition_outcome": "non_additive_conversion",
        },
        {
            "evidence_id": "E2_step53_selector_reservoir_conditional_composition",
            "steps": ["53P", "53T"],
            "component_a": "near-carrier selector availability",
            "component_b": "pre-domain support reservoir",
            "projected_composite": "domain release / transport-release boundary",
            "actual_class": "selector_reservoir_composition_selects_release_small_n",
            "conversion_class": "conditional_relational_composition_small_n",
            "supporting_classes": {
                "53P": _class(sources["53P"]),
                "53T": _class(sources["53T"]),
            },
            "why_it_matters": (
                "This is the main nuance: composition is not impossible. It appears when the PDE "
                "already carries a relation between selector and reservoir. Either component alone "
                "was insufficient, and the positive class remained rare/diagnostic."
            ),
            "composition_outcome": "conditional_composition_not_additive_composition",
        },
        {
            "evidence_id": "E3_steps55_56_material_turn_tradeoff",
            "steps": ["55K", "55Q", "56C"],
            "component_a": "material floor / inner-near capture",
            "component_b": "outward-J turn or lip-induced orientation",
            "projected_composite": "material-retaining turn coformation",
            "actual_class": "lip_family_demoted_static_geometry_not_material_retaining_turn_generator",
            "conversion_class": "property_tradeoff_conversion",
            "supporting_classes": {
                "55K": _class(sources["55K"]),
                "55Q": _class(sources["55Q"]),
                "56C": _class(sources["56C"]),
            },
            "why_it_matters": (
                "Adding the lip/orientation support did not simply join turn to material. It often "
                "bought turn by spending the material floor, or preserved the core while losing the route."
            ),
            "composition_outcome": "non_additive_tradeoff",
        },
        {
            "evidence_id": "E4_step58_balance_relation_not_scalar_sum",
            "steps": ["58J"],
            "component_a": "material presence in the support band",
            "component_b": "local vector/balance context",
            "projected_composite": "robust co-arrival by adding material and context",
            "actual_class": "coarrival_is_subregion_balance_with_route_plurality",
            "conversion_class": "relation_property_not_sum_property",
            "supporting_classes": {
                "58J": _class(sources["58J"]),
            },
            "why_it_matters": (
                "The reusable object was not one route or a scalar sum. Material without net balance "
                "and balance without material were controls; the positive set was a subregion relation "
                "with route plurality."
            ),
            "composition_outcome": "relational_condition_of_emergence",
        },
        {
            "evidence_id": "E5_step59_material_balance_conversion",
            "steps": ["59L"],
            "component_a": "material anchor preserved in designed C0",
            "component_b": "externally funded balance lip/context",
            "projected_composite": "material/balance coformation",
            "actual_class": "external_funded_lip_converts_material_anchor_to_ambient_led_balance_only",
            "conversion_class": "static_preservation_to_dynamic_conversion",
            "supporting_classes": {
                "59L": _class(sources["59L"]),
            },
            "why_it_matters": (
                "The latest result is the cleanest example. C0 contained the apparent ingredients, "
                "but evolution routed them into balance-only ambient compensation while material collapsed."
            ),
            "composition_outcome": "non_additive_conversion",
        },
        {
            "evidence_id": "E6_step49_probe_pair_threshold",
            "steps": ["49ZR", "49ZT"],
            "component_a": "scalar/local polarity pair proxy",
            "component_b": "probe amplitude or support threshold",
            "projected_composite": "pair multiplication / recurrent polarity generation",
            "actual_class": "source_pair_class_has_support_threshold",
            "conversion_class": "probe_thresholded_expression_not_native_composition",
            "supporting_classes": {
                "49ZR": _class(sources["49ZR"]),
                "49ZT": _class(sources["49ZT"]),
            },
            "why_it_matters": (
                "The probe ladder showed a real thresholded pair-like response, but that did not by "
                "itself become native recurrent polarity generation. The threshold named susceptibility, "
                "not endogenous composition."
            ),
            "composition_outcome": "probe_exposed_not_native_composition",
        },
    ]


def _classify(rows: list[dict[str, Any]]) -> dict[str, Any]:
    non_additive = [
        row
        for row in rows
        if row["composition_outcome"]
        in {
            "non_additive_conversion",
            "non_additive_tradeoff",
            "probe_exposed_not_native_composition",
        }
    ]
    conditional = [row for row in rows if row["composition_outcome"] == "conditional_composition_not_additive_composition"]
    relational = [row for row in rows if row["composition_outcome"] == "relational_condition_of_emergence"]
    if len(non_additive) >= 4 and conditional and relational:
        overall_class = "non_additive_property_composability_with_relational_exceptions"
        verdict = "step59m_non_additive_property_composability_validated_with_relational_exceptions_non_promoting"
    else:
        overall_class = "property_composability_audit_inconclusive"
        verdict = "step59m_property_composability_audit_inconclusive_non_promoting"
    return {
        "overall_class": overall_class,
        "verdict": verdict,
        "non_additive_evidence_count": len(non_additive),
        "conditional_composition_count": len(conditional),
        "relational_condition_count": len(relational),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    sources = {name: _load_json(path) for name, path in SOURCE_SPECS.items()}
    rows = _evidence_rows(sources)
    classification = _classify(rows)
    missing_sources = [name for name, path in SOURCE_SPECS.items() if not path.exists()]
    checks = {
        "analysis_only": True,
        "all_sources_present": not missing_sources,
        "historical_steps_covered": len(rows) >= 6,
        "non_additive_pattern_repeated": classification["non_additive_evidence_count"] >= 4,
        "conditional_counterexample_retained": classification["conditional_composition_count"] >= 1,
        "relation_property_retained": classification["relational_condition_count"] >= 1,
    }
    result = {
        "schema_name": "P30Step59MPropertyComposabilityRetrospectiveSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_retrospective",
        "verdict": classification["verdict"],
        "post_result_classification": {
            "overall_class": classification["overall_class"],
            "non_additive_evidence_count": classification["non_additive_evidence_count"],
            "conditional_composition_count": classification["conditional_composition_count"],
            "relational_condition_count": classification["relational_condition_count"],
            "evidence_rows": rows,
            "interpretation": (
                "The historical evidence supports the composability hypothesis with an important correction. "
                "P30 repeatedly shows that property A plus property B does not generally express AB in the "
                "PDE-RC substrate. It often expresses a third class C through route conversion, component "
                "decoupling, material depletion, probe-thresholded susceptibility, or balance-only compensation. "
                "Composition can happen, but the successful cases look relational and dynamic: the PDE must carry "
                "a compatible relation over time, not merely contain the apparent ingredients in the initial state."
            ),
            "method_guard": {
                "name": "no_additive_composability_assumption",
                "rule": (
                    "Do not assume observed property A and observed property B will compose into AB. "
                    "Before a composed-property run, declare A, B, expected AB, likely conversion classes C, "
                    "and the dynamic carrier relation that would make AB endogenous rather than projected."
                ),
                "future_step_contract": [
                    "declare component A",
                    "declare component B",
                    "declare projected AB",
                    "declare plausible C conversion classes",
                    "define the required dynamic compatibility relation",
                    "include a retrospective check against historical C classes before CUDA expansion",
                ],
            },
            "next_step": {
                "step_id": "59N",
                "title": "Dynamic Material-Retention Boundary, Composability-Aware",
                "mode": "analysis_first",
                "purpose": (
                    "Resume the material/balance question only after treating it as a dynamic compatibility "
                    "problem, not as material anchor plus balance context."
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
                "universal non-composability",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {name: _rel(path) for name, path in SOURCE_SPECS.items()},
        "source_verdicts": {name: _verdict(summary) for name, summary in sources.items()},
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_evidence_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59M - Property Composability Retrospective",
                "",
                "## Verdict",
                "",
                classification["verdict"],
                "",
                "## Class",
                "",
                classification["overall_class"],
                "",
                "## Guard",
                "",
                "Do not assume observed property A and observed property B will compose into AB.",
                "Treat composition as a dynamic compatibility claim to be audited against possible C classes.",
                "",
                "## Counts",
                "",
                f"- Non-additive evidence rows: {classification['non_additive_evidence_count']}",
                f"- Conditional composition rows: {classification['conditional_composition_count']}",
                f"- Relational condition rows: {classification['relational_condition_count']}",
                "- CUDA: none; retrospective over existing P30 artifacts.",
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
                "next_step": "59N",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
