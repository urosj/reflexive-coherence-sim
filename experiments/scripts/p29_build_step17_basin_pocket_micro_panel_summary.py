#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = ROOT / "outputs/p29/step17-basin-pocket-micro-panel-v1"
DEFAULT_POCKET = DEFAULT_OUT_DIR / "pocket_curvature_fixedS3_top10__seed2701"
DEFAULT_AUTHORED = DEFAULT_OUT_DIR / "authored_mask_curvature_fixedS3__seed2701"
SUMMARY_JSON = DEFAULT_OUT_DIR / "p29_step17_basin_pocket_micro_panel_summary_v1.json"
SUMMARY_MD = DEFAULT_OUT_DIR / "p29_step17_basin_pocket_micro_panel.md"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build Paper 29 Step 17 basin-pocket vs authored-mask micro-panel summary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--pocket-root", type=Path, default=DEFAULT_POCKET)
    parser.add_argument("--authored-root", type=Path, default=DEFAULT_AUTHORED)
    parser.add_argument("--summary-json", type=Path, default=SUMMARY_JSON)
    parser.add_argument("--summary-md", type=Path, default=SUMMARY_MD)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo_path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(_repo_path(path).read_text(encoding="utf-8"))


def _step9(root: Path) -> dict[str, Any]:
    path = root / "step9-g3-g4" / "p29_step9_g3_g4_region_gate_summary_v1.json"
    payload = _load_json(path)
    rows = []
    for row in payload.get("rows", []):
        rows.append({
            "target_region": row.get("target_region"),
            "G3_gate_status": row.get("shifted_local_null", {}).get("G3_gate_status"),
            "G4_gate_status": row.get("G4_gate_status"),
            "target_C_response_delta": row.get("target_metrics", {}).get("C_response_delta"),
            "target_minus_shifted": row.get("shifted_local_null", {}).get("target_minus_shifted_C_response_delta"),
            "target_minus_max_active_null": row.get("target_minus_max_active_null_C_response_delta"),
        })
    return {
        "summary_path": _rel(path),
        "aggregate": payload.get("aggregate", {}),
        "verdict": payload.get("verdict", {}),
        "rows": rows,
    }


def _step11(root: Path) -> dict[str, Any]:
    path = root / "p29_step11_initial_aftereffect_panel_summary_v1.json"
    if not path.exists():
        return {"summary_path": _rel(path), "status": "missing"}
    payload = _load_json(path)
    return {
        "summary_path": _rel(path),
        "claim_ceiling": payload.get("claim_ceiling"),
        "report_status": payload.get("report_status"),
        "audit_status": payload.get("audit_status") or payload.get("status"),
    }


def _manifest(root: Path) -> dict[str, Any]:
    path = root / "p29_step7_replay_harness_manifest_v1.json"
    payload = _load_json(path)
    run = payload.get("runs", [{}])[0]
    return {
        "manifest_path": _rel(path),
        "status": payload.get("status"),
        "initial_field": payload.get("inputs", {}).get("initial_field"),
        "initial_state_role": payload.get("inputs", {}).get("initial_state_role"),
        "fixed_pulse_mass": payload.get("inputs", {}).get("fixed_pulse_mass"),
        "perturb_mask_npz": payload.get("inputs", {}).get("perturb_mask_npz"),
        "pulse_policy": run.get("pulse_policy", {}),
        "P_at_S0_init_field": run.get("P_at_S0_init_field") or run.get("runs", {}).get("P_at_S0"),
    }


def _row_for_primary(summary: dict[str, Any]) -> dict[str, Any] | None:
    for row in summary["rows"]:
        if row.get("target_region") == "east_organelle_pressure_baffle":
            return row
    return summary["rows"][0] if summary["rows"] else None


def _classify(pocket: dict[str, Any], authored: dict[str, Any]) -> dict[str, Any]:
    pocket_row = _row_for_primary(pocket["step9"])
    authored_row = _row_for_primary(authored["step9"])
    if not pocket_row or not authored_row:
        verdict = "basin_pocket_micro_panel_incomplete"
        contrast = None
    else:
        contrast = {
            "pocket_minus_authored_target_C_response_delta": (
                pocket_row["target_C_response_delta"] - authored_row["target_C_response_delta"]
                if pocket_row.get("target_C_response_delta") is not None and authored_row.get("target_C_response_delta") is not None
                else None
            ),
            "pocket_minus_authored_active_null_margin": (
                pocket_row["target_minus_max_active_null"] - authored_row["target_minus_max_active_null"]
                if pocket_row.get("target_minus_max_active_null") is not None and authored_row.get("target_minus_max_active_null") is not None
                else None
            ),
        }
        if pocket_row.get("G4_gate_status") == "emitted" and authored_row.get("G4_gate_status") != "emitted":
            verdict = "basin_pocket_outperforms_authored_mask_non_promoting"
        elif authored_row.get("G4_gate_status") == "emitted" and pocket_row.get("G4_gate_status") != "emitted":
            verdict = "authored_mask_outperforms_basin_pocket_non_promoting"
        else:
            verdict = "basin_pocket_vs_authored_mask_mixed_or_nonseparating"
    return {
        "verdict": verdict,
        "primary_region_contrast": contrast,
        "candidate_geometric_learning_emitted": False,
        "blocked_claims": [
            "candidate_geometric_learning_from_single_pocket_micro_panel",
            "mechanism_closure_from_single_seed",
            "cognitive_or_semantic_learning",
        ],
    }


def _build(root: Path, label: str) -> dict[str, Any]:
    return {
        "label": label,
        "root": _rel(root),
        "manifest": _manifest(root),
        "step9": _step9(root),
        "step11": _step11(root),
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _fmt(value: Any) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    c = payload["classification"]
    lines = [
        "# P29 Step 17 - Basin-Pocket vs Authored-Mask Micro-Panel",
        "",
        f"Date: {payload['date']}",
        "",
        "## Verdict",
        "",
        f"`{c['verdict']}`",
        "",
        "Step 17 compares a Step-16 basin-pocket perturbation against the full authored mask from the same S3 source state and fixed pulse mass. This remains non-promoting.",
        "",
        "## Primary Region Rows",
        "",
        "| row | G3 | G4 | target C response | target-active margin | target-shifted margin |",
        "|---|---|---|---:|---:|---:|",
    ]
    for item in payload["rows"]:
        row = _row_for_primary(item["step9"]) or {}
        lines.append(
            f"| {item['label']} | {row.get('G3_gate_status')} | {row.get('G4_gate_status')} | "
            f"{_fmt(row.get('target_C_response_delta'))} | "
            f"{_fmt(row.get('target_minus_max_active_null'))} | "
            f"{_fmt(row.get('target_minus_shifted'))} |"
        )
    lines.extend([
        "",
        "## Boundary",
        "",
        f"Candidate geometric learning emitted: `{c['candidate_geometric_learning_emitted']}`",
        "",
        "Blocked claims:",
        "",
    ])
    for claim in c["blocked_claims"]:
        lines.append(f"- `{claim}`")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    pocket = _build(_repo_path(args.pocket_root), "basin_pocket")
    authored = _build(_repo_path(args.authored_root), "authored_mask")
    payload = {
        "schema_name": "P29Step17BasinPocketMicroPanelSummary",
        "schema_version": "1.0.0",
        "step": "29A_step17",
        "date": datetime.now(timezone.utc).isoformat(),
        "rows": [pocket, authored],
        "classification": _classify(pocket, authored),
        "claim_boundary": {
            "candidate_geometric_learning_claim_emitted": False,
            "state_replay_authority": "C_initialized_replay_only",
            "single_seed_micro_panel": True,
        },
    }
    _write_json(args.summary_json, payload)
    _write_markdown(args.summary_md, payload)
    print(f"[P29_STEP17] summary={_rel(args.summary_json)} markdown={_rel(args.summary_md)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
