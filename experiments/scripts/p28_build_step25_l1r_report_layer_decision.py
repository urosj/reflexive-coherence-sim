from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP24_SUMMARY = ROOT / "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step25-l1r-report-layer-decision-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step25_l1r_report_layer_decision_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build P28 Step 25 L1r report-layer formalization decision.")
    parser.add_argument("--step24-summary", default=str(DEFAULT_STEP24_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    return parser.parse_args()


def _rel(path: Path | str | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 25 L1r Report-Layer Decision",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- report_layer: `{payload['report_layer']['layer_key']}`",
        "",
        "## Decision",
        "",
        payload["verdict"]["interpretation"],
        "",
        "## Emission Boundary",
        "",
        "| requirement | value |",
        "|---|---|",
    ]
    for req in payload["report_layer"]["emission_requirements"]:
        lines.append(f"| requirement | {req} |")
    lines.extend(
        [
            "",
            "## Claim Boundary",
            "",
            payload["verdict"]["claim_boundary"],
            "",
        ]
    )
    return "\n".join(lines)


def build(step24_summary: Path, out_root: Path, summary_path: Path) -> dict[str, Any]:
    step24 = json.loads(step24_summary.read_text(encoding="utf-8"))
    payload = {
        "schema_id": "p28_step25_l1r_report_layer_decision_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_25",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Formalize the selected-region active-null-replicated true-Hessian-direction layer as an optional P28 report field.",
        "step24_summary_ref": _rel(step24_summary),
        "step24_verdict": step24["verdict"]["status"],
        "report_layer": {
            "layer_key": "L1r_true_hessian_direction_geometry_qualified_region",
            "layer_short_name": "L1r",
            "status": "formalized_optional_selected_region_layer",
            "emission_status_values": ["emitted", "unavailable", "exploratory"],
            "emission_requirements": [
                "Step-21 geometry qualification passed for the selected target region",
                "Step-22 selected-region flux-Hessian feasibility passed",
                "Step-24 active-null replication is available",
                "Region remains selected_region_direction_only",
                "L2 curvature classes remain unavailable",
            ],
            "required_region_fields": [
                "l1r_emission_status",
                "l1r_geometry_qualification_ref",
                "l1r_active_null_replication_ref",
                "l1r_target_region_id",
                "l1r_source_stratum",
                "l1r_envelope",
                "l1r_real_flux_hessian_alignment",
                "l1r_active_null_flux_hessian_alignment",
                "l1r_flux_hessian_delta",
                "l1r_strict_margin_wins",
                "l1r_claim_scope",
            ],
        },
        "schema_contract_updates": {
            "schema_ref": "experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json",
            "validator_ref": "experiments/scripts/p28_flux_curvature_experience_report_contract.py",
            "fixture_ref": "experiments/configs/p28_flux_curvature_experience_report_minimum_v1.json",
            "test_ref": "tests/test_p28_flux_curvature_experience_report_contract.py",
        },
        "verdict": {
            "status": "L1r_optional_selected_region_report_layer_formalized",
            "interpretation": (
                "Step 24 reduced but preserved selected-region true-L1 direction feasibility against active nulls. P28 therefore "
                "formalizes an optional selected-region L1r report layer with mandatory geometry-qualification and active-null "
                "provenance. This is not global true L1."
            ),
            "claim_boundary": (
                "L1r is selected-region, geometry-qualified, active-null-replicated Hessian-direction evidence only. It does not "
                "emit L2 curvature classes, basin/ridge/saddle semantics, subjective experience, agency, spark, collapse, transfer, "
                "or PyGRC-equivalent event semantics."
            ),
        },
        "next_step": {
            "recommended_step": "Step 26 - L1r Emission Fixture and Optional Report Example",
            "rationale": "Create an example P28 report with L1r emitted for one promoted target region, while keeping global L1/L2 blocked.",
        },
    }
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step25_l1r_report_layer_decision.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = build(Path(args.step24_summary), Path(args.out_root), Path(args.summary))
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
