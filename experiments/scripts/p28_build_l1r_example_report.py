from __future__ import annotations

import json
import sys
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p28_flux_curvature_experience_report_contract import (  # noqa: E402
    validate_p28_flux_curvature_experience_report,
)


SOURCE_REPORT = (
    ROOT
    / "outputs"
    / "p28"
    / "step7-retrospective-comparison-v1"
    / "reports"
    / "p26h_stage_b_envelope_replicate"
    / "cell_3_stable_withtransit__E1_p21e_dt_drop_adaptive_homeostat_i3__seed2701.json"
)
STEP21_REF = "experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json"
STEP22_REF = "experiments/configs/p28_step22_true_l1_flux_on_geometry_qualified_targets_summary_v1.json"
STEP24_REF = "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
STEP25_REF = "experiments/configs/p28_step25_l1r_report_layer_decision_v1.json"
STEP24_PATH = ROOT / STEP24_REF
REPORT_OUT = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_l1r_example_v1.json"
SUMMARY_OUT = ROOT / "experiments" / "configs" / "p28_step26_l1r_example_report_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step26-l1r-example-report-v1"
MARKDOWN_OUT = OUTPUT_DIR / "p28_step26_l1r_example_report_summary.md"

TARGET_REGION_ID = "east_organelle_pressure_baffle"
TARGET_ENTRY_ID = (
    "step7::p26h_stage_b_envelope_replicate::"
    "cell_3_stable_withtransit__E1_p21e_dt_drop_adaptive_homeostat_i3__seed2701"
)


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _step24_target_row(step24: dict[str, Any]) -> dict[str, Any]:
    for row in step24.get("rows", []):
        if row.get("entry_id") == TARGET_ENTRY_ID and row.get("region_id") == TARGET_REGION_ID:
            return row
    raise RuntimeError(f"Step-24 row not found for {TARGET_ENTRY_ID}::{TARGET_REGION_ID}")


def _ensure_blocked_claims(report: dict[str, Any]) -> None:
    blocked = list(report.get("blocked_claims", []))
    for claim in (
        "subjective_experience",
        "agency",
        "semantic_transfer",
        "formal_collapse",
        "formal_spark",
        "pygrc_equivalent_event_semantics",
        "hessian_principal_curvature_from_l1d",
        "basin_ridge_saddle_classes_from_l1d",
        "global_true_l1_from_selected_region_l1r",
        "persistent_experience_from_l1r_direction_only",
        "region_specific_signal_without_null_mask",
    ):
        if claim not in blocked:
            blocked.append(claim)
    report["blocked_claims"] = blocked


def _ensure_layer(report: dict[str, Any]) -> None:
    layers = report.setdefault("metric_layers", {})
    layers.setdefault(
        "L1d_structure_tensor_direction_proxy",
        {
            "status": "unavailable",
            "reason_codes": ["structure_tensor_direction_not_run_for_step26_example"],
        },
    )
    layers["L1r_true_hessian_direction_geometry_qualified_region"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    for key in (
        "L1_principal_curvature",
        "L2_curvature_classes",
        "L3_curvature_update",
        "L4_induced_geometry",
    ):
        layers.setdefault(key, {"status": "unavailable", "reason_codes": ["not_emitted_in_step26_example"]})

    unavailable = list(report.setdefault("analysis_provenance", {}).get("unavailable_layers", []))
    if "L1r" in unavailable:
        unavailable.remove("L1r")
    for layer in ("L1d", "L1", "L2", "L3", "L4"):
        if layer not in unavailable:
            unavailable.append(layer)
    report["analysis_provenance"]["unavailable_layers"] = unavailable


def _clear_region_l1r(region: dict[str, Any]) -> None:
    region["l1r_emission_status"] = "unavailable"
    region["l1r_reason_codes"] = ["region_not_selected_for_step26_l1r_example"]
    region["l1r_geometry_qualification_ref"] = None
    region["l1r_active_null_replication_ref"] = None
    region["l1r_target_region_id"] = None
    region["l1r_source_stratum"] = None
    region["l1r_envelope"] = None
    region["l1r_real_flux_hessian_alignment"] = None
    region["l1r_active_null_flux_hessian_alignment"] = None
    region["l1r_flux_hessian_delta"] = None
    region["l1r_strict_margin_wins"] = None
    region["l1r_claim_scope"] = None


def _emit_region_l1r(region: dict[str, Any], step24_row: dict[str, Any]) -> None:
    region["l1r_emission_status"] = "emitted"
    region["l1r_reason_codes"] = []
    region["l1r_geometry_qualification_ref"] = STEP21_REF
    region["l1r_active_null_replication_ref"] = STEP24_REF
    region["l1r_target_region_id"] = TARGET_REGION_ID
    region["l1r_source_stratum"] = step24_row["source_family"]
    region["l1r_envelope"] = step24_row["envelope"]
    region["l1r_real_flux_hessian_alignment"] = step24_row["real_flux_hessian_alignment"]
    region["l1r_active_null_flux_hessian_alignment"] = step24_row["active_null_flux_hessian_alignment"]
    region["l1r_flux_hessian_delta"] = step24_row["flux_hessian_delta"]
    region["l1r_strict_margin_wins"] = {
        "0.05": 1.0 if step24_row["flux_real_beats_active_null_005"] else 0.0,
        "0.10": 1.0 if step24_row["flux_real_beats_active_null_010"] else 0.0,
        "0.15": 1.0 if step24_row["flux_real_beats_active_null_015"] else 0.0,
        "0.20": 1.0 if step24_row["flux_real_beats_active_null_020"] else 0.0,
    }
    region["l1r_claim_scope"] = "selected_region_direction_only"
    interpretation = region.setdefault("interpretation", {})
    interpretation["evidence_label"] = "measured_outcome"
    interpretation["summary"] = (
        "Step-26 example L1r emission: selected-region, geometry-qualified, "
        "active-null-replicated Hessian-direction readback for east organelle pressure baffle. "
        "This is not global true L1 and does not emit L2 curvature classes."
    )
    blocked = list(interpretation.get("blocked_claims", []))
    for claim in (
        "global_true_l1_from_selected_region_l1r",
        "persistent_experience_from_l1r_direction_only",
        "hessian_principal_curvature_from_l1d",
        "basin_ridge_saddle_classes_from_l1d",
    ):
        if claim not in blocked:
            blocked.append(claim)
    interpretation["blocked_claims"] = blocked


def build_report() -> tuple[dict[str, Any], dict[str, Any]]:
    source_report = _read_json(SOURCE_REPORT)
    step24 = _read_json(STEP24_PATH)
    step24_row = _step24_target_row(step24)

    report = deepcopy(source_report)
    report["report_id"] = "p28_step26_l1r_example_east_organelle_pressure_baffle_v1"
    report["generated_at_utc"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    report["detector_scope"]["detector_surface"] = (
        "Paper-28 L0 + selected-region L1r diagnostic example"
    )
    _ensure_layer(report)
    _ensure_blocked_claims(report)

    emitted_count = 0
    for region in report["regions"]:
        _clear_region_l1r(region)
        if region.get("region_id") == TARGET_REGION_ID:
            _emit_region_l1r(region, step24_row)
            emitted_count += 1

    if emitted_count != 1:
        raise RuntimeError(f"Expected exactly one emitted L1r region, found {emitted_count}")

    errors = validate_p28_flux_curvature_experience_report(report)
    if errors:
        raise RuntimeError("Generated Step-26 L1r example failed validation:\n" + "\n".join(errors))

    summary = {
        "schema_id": "p28_step26_l1r_example_report_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_26",
        "generated_at_utc": report["generated_at_utc"],
        "purpose": "Emit and validate one selected-region L1r example report while keeping global L1 and L2 unavailable.",
        "source_report_ref": str(SOURCE_REPORT.relative_to(ROOT)),
        "example_report_ref": str(REPORT_OUT.relative_to(ROOT)),
        "step21_geometry_qualification_ref": STEP21_REF,
        "step22_flux_feasibility_ref": STEP22_REF,
        "step24_active_null_replication_ref": STEP24_REF,
        "step25_layer_decision_ref": STEP25_REF,
        "verdict": "l1r_example_report_emitted_and_validated",
        "target_region_id": TARGET_REGION_ID,
        "source_stratum": step24_row["source_family"],
        "envelope": step24_row["envelope"],
        "real_flux_hessian_alignment": step24_row["real_flux_hessian_alignment"],
        "active_null_flux_hessian_alignment": step24_row["active_null_flux_hessian_alignment"],
        "flux_hessian_delta": step24_row["flux_hessian_delta"],
        "strict_margin_wins": report["regions"][
            next(i for i, region in enumerate(report["regions"]) if region["region_id"] == TARGET_REGION_ID)
        ]["l1r_strict_margin_wins"],
        "emitted_layers": ["L0", "L1r"],
        "unavailable_layers": report["analysis_provenance"]["unavailable_layers"],
        "claim_boundary": [
            "selected-region true-Hessian-direction evidence only",
            "global true L1 remains unavailable",
            "L2 curvature classes remain unavailable",
            "persistent experience-like flux-curvature use remains blocked",
            "event and semantic claims remain blocked",
        ],
    }
    return report, summary


def write_markdown(summary: dict[str, Any]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    lines = [
        "# P28 Step 26 - L1r Example Report",
        "",
        f"Verdict: `{summary['verdict']}`",
        "",
        "Step 26 emits one validating example report for the optional selected-region L1r layer.",
        "",
        "## Target",
        "",
        f"- Region: `{summary['target_region_id']}`",
        f"- Source stratum: `{summary['source_stratum']}`",
        f"- Envelope: `{summary['envelope']}`",
        "",
        "## Active-Null Replicated Readback",
        "",
        f"- Real flux-Hessian alignment: `{summary['real_flux_hessian_alignment']:.4f}`",
        f"- Active-null flux-Hessian alignment: `{summary['active_null_flux_hessian_alignment']:.4f}`",
        f"- Flux-Hessian delta: `{summary['flux_hessian_delta']:+.4f}`",
        f"- Strict-margin wins: `{summary['strict_margin_wins']}`",
        "",
        "## Boundary",
        "",
        "- L1r is selected-region and direction-only.",
        "- Global true L1 remains unavailable.",
        "- L2 curvature classes remain unavailable.",
        "- Persistent experience-like use and event/semantic claims remain blocked.",
        "",
        "## Artifacts",
        "",
        f"- Example report: `{summary['example_report_ref']}`",
        f"- Summary JSON: `{str(SUMMARY_OUT.relative_to(ROOT))}`",
    ]
    MARKDOWN_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    report, summary = build_report()
    _write_json(REPORT_OUT, report)
    _write_json(SUMMARY_OUT, summary)
    write_markdown(summary)
    print(f"Wrote {REPORT_OUT.relative_to(ROOT)}")
    print(f"Wrote {SUMMARY_OUT.relative_to(ROOT)}")
    print(f"Wrote {MARKDOWN_OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
