#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP11 = ROOT / "experiments/configs/p29_step11_initial_aftereffect_panel_summary_v1.json"
DEFAULT_STEP8 = ROOT / "outputs/p29/step11-initial-aftereffect-panel-v1/step8-g0-g2/p29_step8_g0_g2_summary_v1.json"
DEFAULT_STEP9 = ROOT / "outputs/p29/step11-initial-aftereffect-panel-v1/step9-g3-g4/p29_step9_g3_g4_summary_v1.json"
DEFAULT_STEP10 = ROOT / "outputs/p29/step11-initial-aftereffect-panel-v1/step10-g5-g6/p29_step10_g5_g6_summary_v1.json"
DEFAULT_OUT_DIR = ROOT / "outputs/p29/step12-evidence-boundary-summary-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p29_step12_evidence_boundary_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build Paper 29 Step 12 evidence-label and boundary summary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step11-summary", type=Path, default=DEFAULT_STEP11)
    parser.add_argument("--step8-summary", type=Path, default=DEFAULT_STEP8)
    parser.add_argument("--step9-summary", type=Path, default=DEFAULT_STEP9)
    parser.add_argument("--step10-summary", type=Path, default=DEFAULT_STEP10)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--summary-path", type=Path, default=DEFAULT_SUMMARY)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path | str) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _step8_metrics(step8: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for row in step8.get("rows", []):
        for metric_id, metric in (row.get("diagnostics") or {}).items():
            out.append({"diagnostic_group": metric_id, "status": metric.get("status"), "values": metric})
    return out


def _step9_failures(step9: dict[str, Any]) -> list[dict[str, Any]]:
    failures = []
    for row in step9.get("rows", []):
        shifted = row.get("shifted_local_null") or {}
        if shifted.get("G3_gate_status") == "failed_margin":
            failures.append(
                {
                    "gate": "G3",
                    "target_region": row.get("target_region"),
                    "reason": "target did not beat shifted/local null by declared margin",
                    "target_minus_shifted_C_response_delta": shifted.get("target_minus_shifted_C_response_delta"),
                }
            )
        if row.get("G4_gate_status") == "failed_margin":
            failures.append(
                {
                    "gate": "G4",
                    "target_region": row.get("target_region"),
                    "reason": "target did not beat max eligible active null by declared margin",
                    "target_minus_max_active_null_C_response_delta": row.get("target_minus_max_active_null_C_response_delta"),
                }
            )
    return failures


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    g_lines = [
        f"- {rung}: `{row['status']}`"
        for rung, row in payload["current_state"]["g_ladder_status"].items()
    ]
    label_lines = []
    for label, rows in payload["paper_27c_evidence_labels"].items():
        label_lines.append(f"### {label}")
        label_lines.append("")
        label_lines.extend(f"- {item}" for item in rows)
        label_lines.append("")
    lines = [
        "# P29 Step 12 - Evidence Labels and Boundary Summary",
        "",
        "## Verdict",
        "",
        f"`{payload['verdict']['status']}`",
        "",
        payload["verdict"]["interpretation"],
        "",
        "## Current G-Ladder State",
        "",
        *g_lines,
        "",
        "## Claim Ceiling",
        "",
        f"`{payload['current_state']['claim_ceiling']}`",
        "",
        "## Evidence Labels",
        "",
        *label_lines,
        "## Boundary",
        "",
        "No candidate geometric learning claim is emitted. Cognitive/semantic learning, memory-module, agency, spark/collapse, exact native replay, operator-state replay, domain/homeostat-state replay, and random-state replay remain blocked.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    step11_path = _repo_path(args.step11_summary)
    step8_path = _repo_path(args.step8_summary)
    step9_path = _repo_path(args.step9_summary)
    step10_path = _repo_path(args.step10_summary)
    out_dir = _repo_path(args.out_dir)
    summary_path = _repo_path(args.summary_path)
    step11 = _load_json(step11_path)
    step8 = _load_json(step8_path)
    step9 = _load_json(step9_path)
    step10 = _load_json(step10_path)

    payload = {
        "schema_name": "P29Step12EvidenceBoundarySummary",
        "schema_version": "1.0.0",
        "step": "29A_step12",
        "date": "2026-05-13",
        "verdict": {
            "status": "step12_boundary_summary_complete_diagnostic_response_only",
            "interpretation": "Step 12 labels the Step 11 panel using Paper-27C evidence discipline. The current result is diagnostic-response evidence only: G0-G2 emitted, G3/G4 failed the declared null gates, G5/G6 remain unavailable, and no candidate geometric learning claim is emitted.",
        },
        "source_summaries": {
            "step11": _rel(step11_path),
            "step8": _rel(step8_path),
            "step9": _rel(step9_path),
            "step10": _rel(step10_path),
        },
        "artifact_hashes": {
            _rel(step11_path): _sha256(step11_path),
            _rel(step8_path): _sha256(step8_path),
            _rel(step9_path): _sha256(step9_path),
            _rel(step10_path): _sha256(step10_path),
        },
        "current_state": {
            "claim_ceiling": step11["claim_ceiling"],
            "authority": step11["authority"],
            "g_ladder_status": step11["g_ladder_status"],
            "acceptance_passed": step11["acceptance_passed"],
        },
        "paper_27c_evidence_labels": {
            "measured_outcome": [
                "Step 11 runner executed P@S0, no-exposure, sham, reset_P@S0, and P@S1 with return code 0 and required artifacts.",
                "G0 emitted a measured C-state aftereffect under C-initialized replay authority.",
                "G1 emitted measured P@S0 versus P@S1 response differences with matched response windows.",
                "G2 emitted measured diagnostic association between response delta and rb-term readback delta.",
                "G3 failed the shifted/local-null margin gate.",
                "G4 failed the target-minus-max-eligible-active-null margin gate.",
                "G5/G6 did not emit because selected-region persistence and retuning require G4.",
            ],
            "recorded_design_intent": [
                "Paper 29 tests same perturbation on changed substrate: P@S0 followed by C-initialized P@S1.",
                "Initial target stack is cell_4_stable_withtransit, E1 adaptive/homeostatic envelope, east organelle pressure-baffle and moderate-membrane regions.",
                "Controls are no-exposure, sham perturbation, reset/replay, shifted/local null, and active-null regions.",
            ],
            "inferred_mechanism": [
                "The first panel supports history-dependent diagnostic response behavior at G0-G2 only.",
                "Because G3/G4 failed, the observed response/readback association is not yet region-specific or active-null-replicated candidate geometric learning.",
                "C-initialized replay is sufficient for this diagnostic response panel but insufficient for exact native replay or restored operator/domain/random-state claims.",
            ],
            "unsupported_speculation": [
                "Cognitive learning.",
                "Semantic learning or memory module.",
                "Agency, choice, formal spark, formal collapse, subjective experience, or PyGRC-equivalent event semantics.",
                "Active-null-replicated candidate geometric learning from this Step 11 panel.",
                "Operator-state, domain/homeostat-state, random-state, identity-tensor, or exact native-snapshot replay.",
            ],
        },
        "step8_metric_snapshot": _step8_metrics(step8),
        "step9_failed_gate_details": _step9_failures(step9),
        "step10_gate_state": {
            "aggregate": step10.get("aggregate", {}),
            "verdict": step10.get("verdict", {}),
        },
        "next_valid_action": {
            "step": "P29 continuation planning",
            "recommendation": "Do not expand G5-G7 from this panel. First decide whether to refine G3/G4 target/null geometry, rerun a stage-parallel multi-seed panel, or adjust perturbation strength/targeting while preserving Step 12 boundaries.",
        },
    }
    _write_json(summary_path, payload)
    _write_json(out_dir / "p29_step12_evidence_boundary_summary_v1.json", payload)
    _write_markdown(out_dir / "p29_step12_evidence_boundary_summary.md", payload)
    print(f"[P29_STEP12] summary={_rel(summary_path)} status={payload['verdict']['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
