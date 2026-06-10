#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_A = ROOT / "outputs/p29/step13-g3-g4-search-matrix-v1/east_organelle_pressure_baffle__pulse0p050__seed2701"
DEFAULT_B = ROOT / (
    "outputs/p29/step13b-shape-compatible-reinforcement-v1/"
    "curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701"
)
DEFAULT_SUMMARY = ROOT / "experiments/configs/p29_step13a_13b_matched_probe_comparison_v1.json"
DEFAULT_MD = ROOT / "outputs/p29/step13b-shape-compatible-reinforcement-v1/p29_step13a_13b_matched_probe_comparison.md"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compare matched Paper 29 Step 13A and 13B probe rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--uniform-row", type=Path, default=DEFAULT_A)
    parser.add_argument("--shaped-row", type=Path, default=DEFAULT_B)
    parser.add_argument("--summary-path", type=Path, default=DEFAULT_SUMMARY)
    parser.add_argument("--markdown-path", type=Path, default=DEFAULT_MD)
    return parser.parse_args()


def _repo_path(path: Path) -> Path:
    return path if path.is_absolute() else ROOT / path


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _row_step8(row_dir: Path) -> dict[str, Any]:
    summary = _load_json(row_dir / "step8-g0-g2/p29_step8_g0_g2_summary_v1.json")
    rows = summary.get("rows") or []
    if len(rows) != 1:
        raise ValueError(f"{row_dir} Step 8 summary must contain exactly one row")
    return rows[0]


def _row_step9(row_dir: Path) -> dict[str, Any]:
    summary = _load_json(row_dir / "step9-g3-g4/p29_step9_g3_g4_summary_v1.json")
    rows = summary.get("rows") or []
    if len(rows) != 1:
        raise ValueError(f"{row_dir} Step 9 summary must contain exactly one row")
    return rows[0]


def _row_step10(row_dir: Path) -> dict[str, Any]:
    summary = _load_json(row_dir / "step10-g5-g6/p29_step10_g5_g6_summary_v1.json")
    rows = summary.get("rows") or []
    if len(rows) != 1:
        raise ValueError(f"{row_dir} Step 10 summary must contain exactly one row")
    return rows[0]


def _init_sidecar(row_dir: Path, role: str) -> dict[str, Any]:
    seed_dirs = list(row_dir.glob("cell_4_stable_withtransit__E1_p21e_dt_drop_adaptive_homeostat_i3__seed*/init_fields"))
    if len(seed_dirs) != 1:
        raise ValueError(f"{row_dir} must contain exactly one init_fields directory")
    return _load_json(seed_dirs[0] / f"{role}_init_field.json")


def _dig(payload: dict[str, Any], *path: str) -> Any:
    cur: Any = payload
    for key in path:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(key)
    return cur


def _metric_payload(row_dir: Path) -> dict[str, Any]:
    s8 = _row_step8(row_dir)
    s9 = _row_step9(row_dir)
    s10 = _row_step10(row_dir)
    init = _init_sidecar(row_dir, "P_at_S0")
    diag = s8["diagnostics"]
    return {
        "row_dir": _rel(row_dir),
        "pulse_profile": init.get("pulse_profile", "uniform_region_load"),
        "pulse_mass": init.get("pulse_mass"),
        "delta_max": init.get("delta_max"),
        "delta_nonzero_cells": init.get("delta_nonzero_cells"),
        "profile_metadata": init.get("pulse_profile_metadata", {}),
        "G0_global_C_mass_delta": _dig(diag, "G0", "global_C_mass_delta"),
        "G0_global_C_mean_abs_delta": _dig(diag, "G0", "global_C_mean_abs_delta"),
        "G0_support_fraction_S1": _dig(diag, "G0", "support_fraction_S1"),
        "G1_C_response_normalized_mean_abs_delta": _dig(diag, "G1", "C_response_normalized_mean_abs_delta"),
        "G1_J_response_normalized_mean_abs_delta": _dig(diag, "G1", "J_response_normalized_mean_abs_delta"),
        "G2_C_delta_rb_delta_corr": _dig(diag, "G2", "C_delta_rb_delta_corr"),
        "G2_mean_C_response_delta": _dig(diag, "G2", "mean_C_response_delta"),
        "G2_mean_rb_term_frob_delta": _dig(diag, "G2", "mean_rb_term_frob_delta"),
        "G3_gate_status": _dig(s9, "shifted_local_null", "G3_gate_status"),
        "target_minus_shifted_C_response_delta": _dig(s9, "shifted_local_null", "target_minus_shifted_C_response_delta"),
        "G4_gate_status": s9.get("G4_gate_status"),
        "target_C_response_delta": s9.get("target_C_response_delta"),
        "max_active_null_C_response_delta": s9.get("max_active_null_C_response_delta"),
        "target_minus_max_active_null_C_response_delta": s9.get("target_minus_max_active_null_C_response_delta"),
        "eligible_active_null_count": len([item for item in s9.get("active_nulls", []) if item.get("eligibility_status") == "eligible"]),
        "G5_status": s10.get("G5_status"),
        "G6_status": s10.get("G6_status"),
        "functional_retuning_classes": s10.get("functional_retuning_classes", {}),
    }


def _delta(a: Any, b: Any) -> float | None:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return float(b) - float(a)
    return None


def main() -> int:
    args = _parse_args()
    uniform_row = _repo_path(args.uniform_row)
    shaped_row = _repo_path(args.shaped_row)
    uniform = _metric_payload(uniform_row)
    shaped = _metric_payload(shaped_row)
    keys = [
        "G0_global_C_mass_delta",
        "G0_global_C_mean_abs_delta",
        "G0_support_fraction_S1",
        "G1_C_response_normalized_mean_abs_delta",
        "G1_J_response_normalized_mean_abs_delta",
        "G2_C_delta_rb_delta_corr",
        "G2_mean_C_response_delta",
        "G2_mean_rb_term_frob_delta",
        "target_minus_shifted_C_response_delta",
        "target_C_response_delta",
        "max_active_null_C_response_delta",
        "target_minus_max_active_null_C_response_delta",
    ]
    deltas = {key: _delta(uniform.get(key), shaped.get(key)) for key in keys}
    g3_or_g4 = shaped.get("G3_gate_status") == "emitted" or shaped.get("G4_gate_status") == "emitted"
    verdict = {
        "status": "shape_weighted_probe_no_g3_g4_improvement" if not g3_or_g4 else "shape_weighted_probe_g3_or_g4_candidate",
        "interpretation": (
            "The curvature-strength weighted probe changes response magnitudes relative to the uniform baseline, "
            "but it does not emit G3/G4 under the declared shifted/local and active-null gates."
            if not g3_or_g4
            else "The curvature-strength weighted probe emits G3 or G4 and requires replication before promotion."
        ),
    }
    payload = {
        "schema_name": "P29Step13A13BMatchedProbeComparison",
        "schema_version": "1.0.0",
        "step": "29A_step13B_matched_probe_comparison",
        "comparison_scope": "matched target/pulse/seed only",
        "matched_keys": {
            "target_region": "east_organelle_pressure_baffle",
            "pulse_fraction": 0.05,
            "seed": 2701,
            "envelope": "E1_p21e_dt_drop_adaptive_homeostat_i3",
        },
        "uniform": uniform,
        "shaped": shaped,
        "shaped_minus_uniform": deltas,
        "verdict": verdict,
        "claim_boundary": {
            "single_probe_only": True,
            "no_candidate_geometric_learning_claim": True,
            "G3_G4_required_for_candidate_language": True,
        },
    }
    summary_path = _repo_path(args.summary_path)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md = [
        "# P29 Step 13A/13B Matched Probe Comparison",
        "",
        "## Verdict",
        "",
        f"`{verdict['status']}`",
        "",
        verdict["interpretation"],
        "",
        "## Matched Row",
        "",
        "- target: `east_organelle_pressure_baffle`",
        "- pulse: `0.05`",
        "- seed: `2701`",
        "- uniform profile: `uniform_region_load`",
        "- shaped profile: `curvature_strength_weighted_load`",
        "",
        "## Key Deltas",
        "",
    ]
    for key in keys:
        md.append(f"- `{key}`: uniform=`{uniform.get(key)}` shaped=`{shaped.get(key)}` shaped-minus-uniform=`{deltas.get(key)}`")
    md_path = _repo_path(args.markdown_path)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[P29_STEP13AB] summary={_rel(summary_path)} status={verdict['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
