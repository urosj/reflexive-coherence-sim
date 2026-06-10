from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP7D = ROOT / "experiments/configs/p28_step7d_l0_diagnostic_boundary_synthesis_v1.json"
DEFAULT_STEP8 = ROOT / "experiments/configs/p28_step8_evidence_inference_labeling_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step10-l0-current-state-closeout-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step10_l0_current_state_closeout_summary_v1.json"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _build(step7d: dict[str, Any], step8: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_id": "p28_step10_l0_current_state_closeout_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_10",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_artifacts": {
            "step7d_summary_ref": "experiments/configs/p28_step7d_l0_diagnostic_boundary_synthesis_v1.json",
            "step8_labeling_ref": "experiments/configs/p28_step8_evidence_inference_labeling_summary_v1.json",
        },
        "claim_ceiling": "diagnostic",
        "not_p28_completion": True,
        "l0_current_state_closeout": {
            "status": "closed_for_current_l0_layer",
            "synthesis_sentence": step7d["synthesis_sentence"],
            "ratified_boundaries": [
                "L0 is valid as a bounded runtime-pressure-sensitive geometry-use diagnostic.",
                "L0 is not a general geometry-quality score.",
                "L0 does not prove leakage, transit, experience, agency, spark, collapse, or semantic transfer.",
                "L0 is current-state evidence, not P28 completion.",
                "Alignment, tension, and persistence must be interpreted as separable channels.",
                "Envelope/domain condition is first-order context for L0 interpretation.",
            ],
            "frozen_finding_count": len(step7d["frozen_findings"]),
            "labeled_finding_count": len(step8["labeled_findings"]),
        },
        "higher_layer_readiness": [
            {
                "layer": "L1_flux_principal_curvature",
                "status": "blocked_pending_hessian_stability",
                "next_gate": "Step 11 Hessian stability and curvature-layer feasibility probe",
            },
            {
                "layer": "L2_curvature_classes",
                "status": "blocked_pending_hessian_stability_and_C_energy_convention",
                "next_gate": "Step 11 plus separate C/energy convention calibration before interpreted geometry labels",
            },
            {
                "layer": "L3_curvature_update",
                "status": "blocked_pending_cadence_and_curvature_update_feasibility",
                "next_gate": "after L1/L2 feasibility, check whether stored cadence supports temporal curvature differences",
            },
            {
                "layer": "L4_induced_geometry",
                "status": "blocked_pending_operator_or_induced_geometry_provenance",
                "next_gate": "define safe operator/geometry provenance contract before emission",
            },
            {
                "layer": "higher_resolution_telemetry",
                "status": "conditional_if_L1_L2_fail_existing_artifacts",
                "next_gate": "design higher-resolution readback only if Step 11 blocks current artifacts",
            },
        ],
        "next_executable_step": {
            "step_id": "step_11",
            "title": "Hessian Stability and Curvature-Layer Feasibility Probe",
            "recommendation": "proceed",
            "reason": (
                "The original flux-curvature goal requires at least L1/L2. Existing real retrospective reports blocked "
                "L1/L2 through the Hessian stability gate, so the next technical question is whether that block is due "
                "to genuinely unstable curvature readback, too-strict/current smoothing choices, or insufficient telemetry resolution."
            ),
        },
        "deferred_step9_docs_refresh": {
            "status": "deferred_until_after_step10",
            "recommendation": "refresh docs after Step 11 result is known if P28 continuation path changes materially",
        },
        "blocked_claims": step8["language_contract"]["avoid_or_block"],
        "implementation_boundary": [
            "Step 10 is a decision/closeout artifact for the current L0 layer.",
            "Step 10 does not rerun analysis or simulations.",
            "Step 10 does not modify analyzers, runtime, detectors, source geometries, or claim gates.",
            "Step 10 does not close P28.",
        ],
        "step11_ready": True,
    }


def _markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 10 L0 Current-State Closeout",
        "",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- claim_ceiling: `{summary['claim_ceiling']}`",
        f"- not_p28_completion: `{summary['not_p28_completion']}`",
        f"- step11_ready: `{summary['step11_ready']}`",
        "",
        "## L0 Current State",
        "",
        summary["l0_current_state_closeout"]["synthesis_sentence"],
        "",
    ]
    for item in summary["l0_current_state_closeout"]["ratified_boundaries"]:
        lines.append(f"- {item}")
    lines.extend(["", "## Higher-Layer Readiness", "", "| layer | status | next gate |", "|---|---|---|"])
    for row in summary["higher_layer_readiness"]:
        lines.append(f"| `{row['layer']}` | `{row['status']}` | {row['next_gate']} |")
    lines.extend(
        [
            "",
            "## Next Step",
            "",
            f"`{summary['next_executable_step']['step_id']}`: {summary['next_executable_step']['title']}",
            "",
            summary["next_executable_step"]["reason"],
            "",
            "Boundary: Step 10 closes the current L0 layer only; it does not close P28.",
            "",
        ]
    )
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    step7d = _load(Path(args.step7d_summary))
    step8 = _load(Path(args.step8_summary))
    summary = _build(step7d, step8)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    md_path = out_root / "p28_step10_l0_current_state_closeout_summary.md"
    md_path.write_text(_markdown(summary), encoding="utf-8")
    return summary


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build Paper-28 Step-10 L0 current-state closeout.")
    parser.add_argument("--step7d-summary", default=str(DEFAULT_STEP7D))
    parser.add_argument("--step8-summary", default=str(DEFAULT_STEP8))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary-out", default=str(DEFAULT_SUMMARY))
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    summary = run(args)
    print(f"[P28] Step 10 complete: next={summary['next_executable_step']['step_id']}, summary={_rel(Path(args.summary_out))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
