from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import statistics
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP7D = ROOT / "experiments/configs/p28_step7d_l0_diagnostic_boundary_synthesis_v1.json"
DEFAULT_STEP8 = ROOT / "experiments/configs/p28_step8_evidence_inference_labeling_summary_v1.json"
DEFAULT_STEP13 = ROOT / "experiments/configs/p28_step13_curvature_estimator_revision_summary_v1.json"
DEFAULT_STEP14 = ROOT / "experiments/configs/p28_step14_l1d_structure_tensor_diagnostic_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step15-l0-l1d-ladder-synthesis-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step15_l0_l1d_ladder_synthesis_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build P28 Step 15 L0/L1d diagnostic ladder synthesis.")
    parser.add_argument("--step7d", default=str(DEFAULT_STEP7D))
    parser.add_argument("--step8", default=str(DEFAULT_STEP8))
    parser.add_argument("--step13", default=str(DEFAULT_STEP13))
    parser.add_argument("--step14", default=str(DEFAULT_STEP14))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    return parser.parse_args()


def _rel(path: Path | str) -> str:
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _stats(values: list[float | int | None]) -> dict[str, Any]:
    xs = [float(value) for value in values if value is not None and math.isfinite(float(value))]
    if not xs:
        return {"n": 0, "mean": None, "std": None, "min": None, "max": None}
    return {
        "n": len(xs),
        "mean": statistics.fmean(xs),
        "std": statistics.pstdev(xs) if len(xs) > 1 else 0.0,
        "min": min(xs),
        "max": max(xs),
    }


def _group_rows(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[str(row["group_id"])].append(row)
    return groups


def _compare_groups(rows: list[dict[str, Any]], left_groups: set[str], right_groups: set[str]) -> dict[str, Any]:
    left = [row for row in rows if row["group_id"] in left_groups and row["l1d_emission_status"] == "emitted"]
    right = [row for row in rows if row["group_id"] in right_groups and row["l1d_emission_status"] == "emitted"]
    return {
        "left_n": len(left),
        "right_n": len(right),
        "left_l1d_alignment": _stats([row["l1d_tensor_direction_alignment_mean"] for row in left]),
        "right_l1d_alignment": _stats([row["l1d_tensor_direction_alignment_mean"] for row in right]),
        "left_region_specific_over_l0_count": sum(1 for row in left if row["l1d_adds_region_specific_signal_over_l0"]),
        "right_region_specific_over_l0_count": sum(1 for row in right if row["l1d_adds_region_specific_signal_over_l0"]),
    }


def _region_class_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_class: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if row["region_id"] == "whole_field" or row["l1d_emission_status"] != "emitted":
            continue
        by_class[str(row["region_class"])].append(row)
    out: dict[str, Any] = {}
    for region_class, items in sorted(by_class.items()):
        out[region_class] = {
            "n": len(items),
            "region_specific_over_l0_count": sum(1 for item in items if item["l1d_adds_region_specific_signal_over_l0"]),
            "l1d_alignment": _stats([item["l1d_tensor_direction_alignment_mean"] for item in items]),
            "l1d_real_minus_null_delta": _stats(
                [item["l1d_real_minus_null_delta"] for item in items if item["l1d_real_minus_null_delta"] is not None]
            ),
            "anisotropy_confidence": _stats([item["l1d_anisotropy_confidence_mean"] for item in items]),
        }
    return out


def _envelope_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    # P26H groups encode the envelope in the run_id. Preserve only broad E0-E4
    # comparison here; Step 7C remains authoritative for detailed L0 envelope
    # mechanism decomposition.
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        run_id = str(row["run_id"])
        for env in ("E0_", "E1_", "E2_", "E3_", "E4_"):
            if f"__{env}" in run_id:
                buckets[env[:2]].append(row)
                break
    out: dict[str, Any] = {}
    for env, items in sorted(buckets.items()):
        emitted = [row for row in items if row["l1d_emission_status"] == "emitted"]
        out[env] = {
            "n": len(items),
            "emitted_count": len(emitted),
            "l1d_alignment": _stats([row["l1d_tensor_direction_alignment_mean"] for row in emitted]),
            "anisotropy_confidence": _stats([row["l1d_anisotropy_confidence_mean"] for row in emitted]),
            "region_specific_over_l0_count": sum(1 for row in emitted if row["l1d_adds_region_specific_signal_over_l0"]),
        }
    return out


def _findings(step7d: dict[str, Any], step13: dict[str, Any], step14: dict[str, Any], rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    stable = {"stable_control_30ac_screen"}
    leaky = {"leaky_control_30w_screen", "leaky_control_30p_screen"}
    transit = {"b17_transit_cell3_probe", "b21_transit_cell4_probe"}
    transit_baseline = {"b8_stable_cell3_screen", "b10_stable_cell4_screen"}
    leakage_cmp = _compare_groups(rows, stable, leaky)
    transit_cmp = _compare_groups(rows, transit, transit_baseline)
    summary = step14["summary"]
    return [
        {
            "finding_id": "working_ladder_has_two_bounded_rungs",
            "status": "frozen_current_state",
            "summary": "P28 now has L0 flux-gradient diagnostics and L1d structure-tensor direction diagnostics.",
            "details": {
                "L0": "runtime-pressure-sensitive flux-gradient geometry-use diagnostic",
                "L1d": "flux-channel orientation alignment with adjacent-scale tensor stability and anisotropy gates",
                "blocked": ["Hessian L1 principal-curvature", "L2 curvature classes", "L3 curvature update", "L4 induced geometry"],
            },
        },
        {
            "finding_id": "l1d_adds_region_specific_signal_beyond_l0",
            "status": "positive_bounded_result",
            "summary": "L1d adds real/null regional signal beyond L0 in a bounded emitted subset.",
            "details": {
                "emitted_region_count": summary["emitted_region_count"],
                "region_specific_l1d_over_l0_count": summary["region_specific_l1d_over_l0_count"],
                "emitted_l1d_alignment_mean": summary["l1d_alignment_mean"]["mean"],
                "adjacent_stability_mean": summary["l1d_adjacent_stability_mean"]["mean"],
                "anisotropy_confidence_mean": summary["l1d_anisotropy_confidence_mean"]["mean"],
            },
        },
        {
            "finding_id": "l1d_does_not_rescue_hessian_curvature_claims",
            "status": "blocked_claim_preserved",
            "summary": "Step 13 and Step 14 preserve the Hessian L1/L2 block.",
            "details": {
                "step13_verdict": step13["verdict"]["status"],
                "hessian_conservative_pass_count": step13["verdict"]["hessian_conservative_pass_count"],
                "hessian_adjacent_pass_count": step13["verdict"]["hessian_adjacent_pass_count"],
                "l1d_claim_boundary": step14["verdict"]["claim_boundary"],
            },
        },
        {
            "finding_id": "l1d_does_not_revise_leakage_boundary",
            "status": "frozen_boundary_preserved",
            "summary": "L1d adds orientation readback but does not turn leakage into a promoted diagnostic claim.",
            "details": {
                "l0_boundary_ref": "localized_l0_does_not_make_leakage_separable",
                "l1d_stable_vs_leaky": leakage_cmp,
                "interpretation": (
                    "Leaky controls have emitted L1d signal, but stable and leaky controls both show high L1d alignment. "
                    "This does not establish L1d as a leakage detector."
                ),
            },
        },
        {
            "finding_id": "l1d_transit_support_remains_exploratory",
            "status": "frozen_boundary_preserved",
            "summary": "L1d provides some transit-region orientation signal but does not promote transit proof.",
            "details": {
                "l0_boundary_ref": "transit_remains_exploratory",
                "l1d_transit_vs_baseline": transit_cmp,
                "interpretation": (
                    "B17/B21 emit L1d in a small sample and some regions exceed L0 real/null signal, but the sample remains too small "
                    "and region/resolution-limited for transit proof."
                ),
            },
        },
        {
            "finding_id": "envelope_pressure_remains_ladder_context",
            "status": "context_preserved",
            "summary": "Runtime envelope remains part of the interpretation context for L0 and L1d.",
            "details": {
                "l0_boundary_refs": [
                    "runtime_envelope_is_major_l0_driver",
                    "adaptive_i3_cadence_dominates_homeostasis",
                    "i50_partial_recovery_not_fixed_like",
                ],
                "interpretation": (
                    "Step 15 does not replace the Step-7C L0 envelope decomposition. L1d should be reported under the same "
                    "source-region-envelope stratification."
                ),
            },
        },
    ]


def _verdict(findings: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "status": "L0_L1d_ladder_frozen_current_state",
        "summary": (
            "P28 has two working bounded diagnostic layers: L0 flux-gradient alignment and L1d structure-tensor "
            "direction alignment. L1d adds regional orientation signal beyond L0 in a subset but does not revise the "
            "blocked claims around leakage, transit proof, Hessian curvature, experience, or event semantics."
        ),
        "claim_ceiling": "diagnostic",
        "next_recommended_step": "Step 16 - decide whether to promote L1d into the formal report schema or continue to L3/L4 feasibility.",
    }


def _markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 15 L0/L1d Diagnostic Ladder Synthesis",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- claim_ceiling: `{payload['verdict']['claim_ceiling']}`",
        "",
        "## Findings",
        "",
    ]
    for finding in payload["findings"]:
        lines.extend(
            [
                f"### {finding['finding_id']}",
                "",
                f"- status: `{finding['status']}`",
                f"- summary: {finding['summary']}",
                "",
            ]
        )
    lines.extend(
        [
            "## Region-Class L1d Summary",
            "",
            "| region class | emitted n | L1d over L0 | alignment mean | real-null delta mean | confidence mean |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for region_class, item in payload["region_class_summary"].items():
        lines.append(
            "| {cls} | {n} | {over} | {align:.4f} | {delta:.4f} | {conf:.4f} |".format(
                cls=region_class,
                n=item["n"],
                over=item["region_specific_over_l0_count"],
                align=item["l1d_alignment"]["mean"] or 0.0,
                delta=item["l1d_real_minus_null_delta"]["mean"] or 0.0,
                conf=item["anisotropy_confidence"]["mean"] or 0.0,
            )
        )
    lines.extend(["", "## Verdict", "", payload["verdict"]["summary"], "", payload["verdict"]["next_recommended_step"], ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    step7d = _load(Path(args.step7d))
    step8 = _load(Path(args.step8))
    step13 = _load(Path(args.step13))
    step14 = _load(Path(args.step14))
    rows = step14["rows"]
    findings = _findings(step7d, step13, step14, rows)
    payload = {
        "schema_id": "p28_step15_l0_l1d_ladder_synthesis_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_15",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_artifacts": {
            "step7d_ref": _rel(Path(args.step7d)),
            "step8_ref": _rel(Path(args.step8)),
            "step13_ref": _rel(Path(args.step13)),
            "step14_ref": _rel(Path(args.step14)),
        },
        "step7d_synthesis_sentence": step7d.get("synthesis_sentence"),
        "step8_current_state_only": step8.get("current_state_only", True),
        "ladder_state": {
            "L0_flux_gradient": "working_bounded_diagnostic",
            "L1d_structure_tensor_direction_proxy": "working_bounded_direction_diagnostic",
            "L1_hessian_principal_curvature": "blocked",
            "L2_curvature_classes": "blocked",
            "L3_curvature_update": "unavailable",
            "L4_induced_geometry": "unavailable",
        },
        "findings": findings,
        "region_class_summary": _region_class_summary(rows),
        "envelope_summary": _envelope_summary(rows),
        "verdict": _verdict(findings),
        "blocked_claims": sorted(
            {
                "subjective_experience",
                "agency",
                "semantic_transfer",
                "formal_collapse",
                "formal_spark",
                "pygrc_equivalent_event_semantics",
                "leakage_detection_from_l0_or_l1d",
                "transit_proof_from_l0_or_l1d",
                "hessian_principal_curvature_from_l1d",
                "basin_ridge_saddle_classes_from_l1d",
            }
        ),
    }
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step15_l0_l1d_ladder_synthesis_summary.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
