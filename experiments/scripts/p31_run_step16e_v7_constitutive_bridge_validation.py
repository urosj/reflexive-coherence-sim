#!/usr/bin/env python3
"""P31 Step 16E: v7 constitutive bridge validation.

This step validates the Step 16B-D bridge claims without adding new simulator
mechanisms. It checks v6/v7 off-mode equivalence, Q_E conservation,
per-face permeability math, topology-boundary telemetry, owner-id code paths,
and gain-calibrated readback/metric behavior.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SIM_V6_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v6.py"
SIM_V7_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v7.py"
OUT = ROOT / "outputs" / "p31" / "step16e-v7-constitutive-bridge-validation-v1"
EPS = 1.0e-12
TOL = 1.0e-9


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            rows.append(json.loads(line))
    return rows


def clean(final: dict[str, Any]) -> bool:
    return (
        float(final["q_e_rel_error"]) <= 1.0e-12
        and float(final["flux_limited_fraction"]) <= 0.10
        and float(final["max_outflow_fraction"]) <= 1.25
        and float(final["det_k_raw_negative_fraction"]) == 0.0
    )


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), EPS)


def max_abs_delta(a_rows: list[dict[str, Any]], b_rows: list[dict[str, Any]], keys: list[str]) -> dict[str, float]:
    if len(a_rows) != len(b_rows):
        return {"row_count_delta": float(abs(len(a_rows) - len(b_rows)))}
    out: dict[str, float] = {}
    for key in keys:
        max_delta = 0.0
        for a, b in zip(a_rows, b_rows):
            av = a.get(key)
            bv = b.get(key)
            if av is None or bv is None:
                delta = 0.0 if av is None and bv is None else 1.0
            elif isinstance(av, str) or isinstance(bv, str):
                delta = 0.0 if av == bv else 1.0
            else:
                delta = abs(float(av) - float(bv))
            max_delta = max(max_delta, delta)
        out[key] = max_delta
    return out


def face_signed_delta_sum(faces: list[dict[str, Any]]) -> float:
    deltas: dict[int, float] = {}
    for face in faces:
        if face["boundary_type"] != "internal" or face["right_leaf_id"] is None:
            continue
        left = int(face["left_leaf_id"])
        right = int(face["right_leaf_id"])
        flux = float(face["face_flux"])
        deltas[left] = deltas.get(left, 0.0) - flux
        deltas[right] = deltas.get(right, 0.0) + flux
    return float(sum(deltas.values()))


def topology_boundary_faces(faces: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        face
        for face in faces
        if face.get("right_leaf_id") is not None
        and face.get("topology_state") in {"split_boundary", "owner_boundary"}
    ]


def topology_faces(faces: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        face
        for face in faces
        if face.get("right_leaf_id") is not None
        and face.get("topology_state") in {"split_boundary", "owner_boundary", "coarse_fine"}
    ]


def validate_per_face_permeability(faces: list[dict[str, Any]], expected: float) -> dict[str, Any]:
    boundary = topology_boundary_faces(faces)
    evaluated = 0
    max_actual_error = 0.0
    max_tension_error = 0.0
    max_permeability_error = 0.0
    for face in boundary:
        base = float(face.get("base_face_flux", 0.0))
        if abs(base) <= EPS:
            continue
        evaluated += 1
        actual = float(face["face_flux"])
        tension = float(face.get("topology_tension", 0.0))
        permeability = float(face.get("topology_permeability", 1.0))
        max_actual_error = max(max_actual_error, abs(actual - expected * base))
        max_tension_error = max(max_tension_error, abs(tension - (base - actual)))
        max_permeability_error = max(max_permeability_error, abs(permeability - expected))
    return {
        "passed": evaluated > 0
        and max_actual_error <= TOL
        and max_tension_error <= TOL
        and max_permeability_error <= TOL,
        "evaluated_face_count": evaluated,
        "max_actual_error": max_actual_error,
        "max_tension_error": max_tension_error,
        "max_permeability_error": max_permeability_error,
    }


def validate_boundary_telemetry(faces: list[dict[str, Any]], final: dict[str, Any]) -> dict[str, Any]:
    all_topo = topology_faces(faces)
    boundary = topology_boundary_faces(faces)
    owner = [face for face in all_topo if face["topology_state"] == "owner_boundary"]
    split = [face for face in all_topo if face["topology_state"] == "split_boundary"]
    coarse_fine = [face for face in all_topo if face["topology_state"] == "coarse_fine"]
    sums = {
        "boundary_base": float(sum(abs(float(face.get("base_face_flux", 0.0))) for face in boundary)),
        "boundary_actual": float(sum(abs(float(face.get("face_flux", 0.0))) for face in boundary)),
        "boundary_tension": float(sum(abs(float(face.get("topology_tension", 0.0))) for face in boundary)),
    }
    checks = {
        "owner_count": int(final["topology_owner_boundary_face_count"]) == len(owner),
        "split_count": int(final["topology_split_boundary_face_count"]) == len(split),
        "coarse_fine_count": int(final["topology_coarse_fine_face_count"]) == len(coarse_fine),
        "boundary_base": abs(float(final["topology_boundary_base_flux_l1"]) - sums["boundary_base"]) <= TOL,
        "boundary_actual": abs(float(final["topology_boundary_actual_flux_l1"]) - sums["boundary_actual"]) <= TOL,
        "boundary_tension": abs(float(final["topology_boundary_tension_l1"]) - sums["boundary_tension"]) <= TOL,
        "coarse_fine_excluded": len(coarse_fine) >= 0
        and len(boundary) + len(coarse_fine) == int(final["topology_face_count"]),
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "counts": {
            "owner": len(owner),
            "split": len(split),
            "coarse_fine": len(coarse_fine),
            "boundary": len(boundary),
            "all_topology": len(all_topo),
        },
        "sums": sums,
    }


def owner_semantic_shortcut_audit() -> dict[str, Any]:
    lines = SIM_V7_PATH.read_text(encoding="utf-8").splitlines()
    suspicious_terms = ("boost", "inject", "attract", "target", "source", "amplitude")
    suspicious: list[dict[str, Any]] = []
    owner_qe_same_line: list[dict[str, Any]] = []
    for idx, line in enumerate(lines, start=1):
        lowered = line.lower()
        if "split_owner" in lowered or "owner_boundary" in lowered or "owner_" in lowered:
            if any(term in lowered for term in suspicious_terms):
                suspicious.append({"line": idx, "text": line.strip()})
            if "q_e" in lowered and "daughter" not in lowered and "parent" not in lowered:
                owner_qe_same_line.append({"line": idx, "text": line.strip()})
    allowed_surface_lines = [
        idx
        for idx, line in enumerate(lines, start=1)
        if "topology_permeability" in line
        or "topology_tension" in line
        or "topo_tensor" in line
        or "topology_state" in line
    ]
    return {
        "passed": not suspicious and not owner_qe_same_line,
        "suspicious_owner_semantic_lines": suspicious,
        "owner_qe_same_line": owner_qe_same_line,
        "allowed_constitutive_surface_line_count": len(allowed_surface_lines),
    }


def localization_check(base_leaves: list[dict[str, Any]], metric_leaves: list[dict[str, Any]], faces: list[dict[str, Any]]) -> dict[str, Any]:
    base_by_id = {int(row["leaf_id"]): row for row in base_leaves}
    metric_by_id = {int(row["leaf_id"]): row for row in metric_leaves}
    common_ids = set(base_by_id) & set(metric_by_id)
    near_ids: set[int] = set()
    for face in topology_boundary_faces(faces):
        near_ids.add(int(face["left_leaf_id"]))
        near_ids.add(int(face["right_leaf_id"]))
    topology_adjacent_ids = set(near_ids)
    comparison_near_ids = near_ids & common_ids
    far_ids = common_ids - comparison_near_ids
    def mean_delta(ids: set[int], key: str) -> float:
        if not ids:
            return 0.0
        return float(np.mean([abs(float(metric_by_id[i][key]) - float(base_by_id[i][key])) for i in ids]))

    near_operator = mean_delta(comparison_near_ids, "operator_det_k")
    far_operator = mean_delta(far_ids, "operator_det_k")
    near_k = mean_delta(comparison_near_ids, "det_k_raw")
    far_k = mean_delta(far_ids, "det_k_raw")
    tensor_nonzero_ids = {
        int(row["leaf_id"])
        for row in metric_leaves
        if abs(float(row.get("topo_tensor_xx", 0.0)))
        + abs(float(row.get("topo_tensor_xy", 0.0)))
        + abs(float(row.get("topo_tensor_yy", 0.0)))
        > 1.0e-12
    }
    return {
        "passed": bool(comparison_near_ids)
        and near_operator > max(10.0 * far_operator, 1.0e-9)
        and near_k > max(10.0 * far_k, 1.0e-9)
        and tensor_nonzero_ids <= topology_adjacent_ids,
        "near_leaf_count": len(comparison_near_ids),
        "topology_adjacent_leaf_count": len(topology_adjacent_ids),
        "far_leaf_count": len(far_ids),
        "near_operator_det_delta_mean": near_operator,
        "far_operator_det_delta_mean": far_operator,
        "near_k_raw_det_delta_mean": near_k,
        "far_k_raw_det_delta_mean": far_k,
        "tensor_nonzero_leaf_count": len(tensor_nonzero_ids),
        "tensor_nonzero_subset_of_topology_adjacent": tensor_nonzero_ids <= topology_adjacent_ids,
    }


def main() -> None:
    sim6 = load_module("simulation_voxel_v6_step16e", SIM_V6_PATH)
    sim7 = load_module("simulation_voxel_v7_step16e", SIM_V7_PATH)
    OUT.mkdir(parents=True, exist_ok=True)

    base_kwargs = dict(
        nx=16,
        ny=16,
        steps=7,
        dt=0.001,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        init_mode="multi_gaussian",
        background=0.45,
        amplitude=0.10,
        sigma=3.0,
        refinement_mode="quadtree",
        refinement_trigger="density_gradient_flux_split",
        refinement_max_events_per_step=8,
        refinement_max_level=2,
        split_mode="execute",
        split_start_step=2,
        split_max_events=1,
        split_support_quantile=0.65,
        split_min_leaf_count=4,
        split_freeze_refinement_after_execute=False,
        split_coupling_mode="daughter_local_refinement_v1",
        split_coupling_owner_threshold_quantile=0.0,
        snapshot_interval=1,
    )
    v6_config = sim6.VoxelV6Config(**base_kwargs)
    base_v7 = sim7.VoxelV7Config(**base_kwargs)
    variants = [
        ("v6_topology_off_reference", "v6", v6_config),
        ("v7_topology_off", "v7", replace(base_v7, topology_coupling_mode="off")),
        (
            "v7_permeability_p25",
            "v7",
            replace(
                base_v7,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
            ),
        ),
        (
            "v7_permeability_p50",
            "v7",
            replace(
                base_v7,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.50,
                topology_owner_boundary_permeability=0.50,
            ),
        ),
        (
            "v7_readback_w1",
            "v7",
            replace(
                base_v7,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=1.0,
            ),
        ),
        (
            "v7_readback_w100",
            "v7",
            replace(
                base_v7,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=100.0,
            ),
        ),
        (
            "v7_metric_w1",
            "v7",
            replace(
                base_v7,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=1.0,
            ),
        ),
        (
            "v7_metric_w100",
            "v7",
            replace(
                base_v7,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=100.0,
            ),
        ),
        (
            "v7_combined_w100",
            "v7",
            replace(
                base_v7,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=100.0,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=100.0,
            ),
        ),
    ]

    rows: list[dict[str, Any]] = []
    for row_id, lineage, config in variants:
        run_dir = OUT / "runs" / row_id
        if lineage == "v6":
            _state, telemetry = sim6.run_simulation(config, output_dir=run_dir)
        else:
            _state, telemetry = sim7.run_simulation(config, output_dir=run_dir)
        rows.append(
            {
                "row_id": row_id,
                "lineage": lineage,
                "output_dir": str(run_dir.relative_to(ROOT)),
                "config": asdict(config),
                "final": telemetry[-1],
                "telemetry_steps": [int(row["step"]) for row in telemetry],
                "clean": clean(telemetry[-1]),
            }
        )

    by_id = {row["row_id"]: row for row in rows}
    face_tables = {
        row["row_id"]: load_jsonl(ROOT / row["output_dir"] / "face_table.jsonl")
        for row in rows
    }
    leaf_tables = {
        row["row_id"]: load_jsonl(ROOT / row["output_dir"] / "leaf_table.jsonl")
        for row in rows
    }

    v6_final = by_id["v6_topology_off_reference"]["final"]
    v7_off_final = by_id["v7_topology_off"]["final"]
    equivalence_keys = [
        "q_e_total",
        "q_e_rel_error",
        "leaf_count",
        "face_count",
        "split_event_count",
        "split_barrier_face_count",
        "split_owned_leaf_count",
        "face_flux_l1",
        "rb_vector_norm_p95",
        "rb_term_trace_p95",
        "det_k_raw_mean",
        "operator_det_k_mean",
        "split_pressure_max",
    ]
    summary_deltas = {
        key: abs(float(v6_final[key]) - float(v7_off_final[key]))
        for key in equivalence_keys
    }
    leaf_deltas = max_abs_delta(
        leaf_tables["v6_topology_off_reference"],
        leaf_tables["v7_topology_off"],
        [
            "leaf_id",
            "parent_id",
            "level",
            "x0",
            "y0",
            "dx",
            "dy",
            "q_e",
            "c",
            "grad_x",
            "grad_y",
            "hessian_xx",
            "hessian_yy",
            "rb_x",
            "rb_y",
            "k_raw_xx",
            "k_raw_yy",
            "g_xx",
            "g_yy",
            "split_owner",
        ],
    )
    face_deltas = max_abs_delta(
        face_tables["v6_topology_off_reference"],
        face_tables["v7_topology_off"],
        ["left_leaf_id", "right_leaf_id", "axis", "face_length", "center_distance", "boundary_type", "face_flux"],
    )
    v6_equivalence = {
        "passed": max(summary_deltas.values()) <= TOL
        and max(leaf_deltas.values()) <= TOL
        and max(face_deltas.values()) <= TOL,
        "summary_deltas": summary_deltas,
        "leaf_deltas": leaf_deltas,
        "face_deltas": face_deltas,
    }

    q_e_conservation = {
        row["row_id"]: {
            "passed": float(row["final"]["q_e_rel_error"]) <= 1.0e-12
            and float(row["final"].get("refinement_q_e_conservation_error_max", 0.0)) <= 1.0e-12,
            "q_e_rel_error": float(row["final"]["q_e_rel_error"]),
            "refinement_q_e_conservation_error_max": float(row["final"].get("refinement_q_e_conservation_error_max", 0.0)),
            "projection_mode": row["final"].get("projection_mode"),
            "mass_closure": row["final"].get("mass_closure"),
        }
        for row in rows
    }
    antisymmetry = {
        row["row_id"]: {
            "passed": abs(face_signed_delta_sum(face_tables[row["row_id"]])) <= TOL
            and float(row["final"].get("face_antisymmetry_error", 0.0)) <= TOL,
            "signed_delta_sum": face_signed_delta_sum(face_tables[row["row_id"]]),
            "face_antisymmetry_error": float(row["final"].get("face_antisymmetry_error", 0.0)),
        }
        for row in rows
    }
    permeability_math = {
        "v7_permeability_p25": validate_per_face_permeability(face_tables["v7_permeability_p25"], 0.25),
        "v7_permeability_p50": validate_per_face_permeability(face_tables["v7_permeability_p50"], 0.50),
    }
    boundary_telemetry = {
        row_id: validate_boundary_telemetry(face_tables[row_id], by_id[row_id]["final"])
        for row_id in [
            "v7_permeability_p25",
            "v7_permeability_p50",
            "v7_readback_w100",
            "v7_metric_w100",
            "v7_combined_w100",
        ]
    }
    code_audit = owner_semantic_shortcut_audit()

    p25 = by_id["v7_permeability_p25"]["final"]
    readback_w1 = by_id["v7_readback_w1"]["final"]
    readback_w100 = by_id["v7_readback_w100"]["final"]
    readback_gain_boundary = {
        "passed": float(readback_w1["topology_readback_tension_signal_l1"]) > 0.0
        and abs(rel_delta(float(readback_w1["rb_vector_norm_p95"]), float(p25["rb_vector_norm_p95"]))) < 0.05
        and abs(rel_delta(float(readback_w100["rb_vector_norm_p95"]), float(p25["rb_vector_norm_p95"]))) >= 0.10
        and abs(rel_delta(float(readback_w100["face_flux_l1"]), float(p25["face_flux_l1"]))) > 0.01,
        "unit_gain_rb_delta": rel_delta(float(readback_w1["rb_vector_norm_p95"]), float(p25["rb_vector_norm_p95"])),
        "high_gain_rb_delta": rel_delta(float(readback_w100["rb_vector_norm_p95"]), float(p25["rb_vector_norm_p95"])),
        "high_gain_flux_delta": rel_delta(float(readback_w100["face_flux_l1"]), float(p25["face_flux_l1"])),
    }
    metric_w1 = by_id["v7_metric_w1"]["final"]
    metric_w100 = by_id["v7_metric_w100"]["final"]
    combined_w100 = by_id["v7_combined_w100"]["final"]
    metric_gain_boundary = {
        "passed": float(metric_w1["topology_tensor_norm_max"]) > 0.0
        and abs(rel_delta(float(metric_w1["operator_det_k_mean"]), float(p25["operator_det_k_mean"]))) < 0.05
        and abs(rel_delta(float(metric_w100["operator_det_k_mean"]), float(p25["operator_det_k_mean"]))) >= 0.10
        and abs(rel_delta(float(combined_w100["operator_det_k_mean"]), float(p25["operator_det_k_mean"]))) >= 0.10,
        "unit_gain_operator_delta": rel_delta(float(metric_w1["operator_det_k_mean"]), float(p25["operator_det_k_mean"])),
        "high_gain_operator_delta": rel_delta(float(metric_w100["operator_det_k_mean"]), float(p25["operator_det_k_mean"])),
        "combined_operator_delta": rel_delta(float(combined_w100["operator_det_k_mean"]), float(p25["operator_det_k_mean"])),
    }
    metric_localization = localization_check(
        leaf_tables["v7_permeability_p25"],
        leaf_tables["v7_metric_w100"],
        face_tables["v7_metric_w100"],
    )
    high_gain_stability = {
        row_id: {
            "passed": clean(by_id[row_id]["final"])
            and math.isfinite(float(by_id[row_id]["final"]["operator_det_k_min"]))
            and float(by_id[row_id]["final"]["operator_det_k_min"]) > 1.0e-9
            and float(by_id[row_id]["final"]["limited_face_count"]) == 0.0,
            "operator_det_k_min": float(by_id[row_id]["final"]["operator_det_k_min"]),
            "max_outflow_fraction": float(by_id[row_id]["final"]["max_outflow_fraction"]),
            "limited_face_count": int(by_id[row_id]["final"]["limited_face_count"]),
        }
        for row_id in ["v7_readback_w100", "v7_metric_w100", "v7_combined_w100"]
    }

    checks = {
        "v6_off_equivalence": v6_equivalence,
        "q_e_conservation": {
            "passed": all(item["passed"] for item in q_e_conservation.values()),
            "rows": q_e_conservation,
        },
        "face_antisymmetry": {
            "passed": all(item["passed"] for item in antisymmetry.values()),
            "rows": antisymmetry,
        },
        "per_face_permeability_math": {
            "passed": all(item["passed"] for item in permeability_math.values()),
            "rows": permeability_math,
        },
        "boundary_telemetry": {
            "passed": all(item["passed"] for item in boundary_telemetry.values()),
            "rows": boundary_telemetry,
        },
        "owner_semantic_shortcut_audit": code_audit,
        "readback_gain_boundary": readback_gain_boundary,
        "metric_gain_boundary": metric_gain_boundary,
        "metric_localization": metric_localization,
        "high_gain_stability": {
            "passed": all(item["passed"] for item in high_gain_stability.values()),
            "rows": high_gain_stability,
        },
    }
    passed = all(item["passed"] for item in checks.values())
    if passed:
        classification = "step16e_v7_constitutive_bridge_validation_pass_gain_calibrated"
        interpretation = (
            "Step 16E validates the v7 constitutive bridge claim ceiling: topology coupling preserves Q_E, "
            "keeps conservative antisymmetric face updates, matches v6 when off, applies declared per-face "
            "permeability, separates owner/split topology from coarse-fine topology, and confines high-gain "
            "metric tensor effects to topology-adjacent leaves. The readback and K/g bridges remain gain-calibrated, "
            "not native/self-calibrated topology memory or geometry."
        )
    else:
        classification = "step16e_v7_constitutive_bridge_validation_incomplete"
        interpretation = "One or more Step 16E validation gates failed; inspect checks before treating Step 16 as closed."

    summary = {
        "schema_id": "p31_step16e_v7_constitutive_bridge_validation_summary",
        "status": "completed",
        "claim_ceiling": "P31 CPU/reference validation only; gain-calibrated constitutive coupling, not native topology memory/geometry",
        "classification": classification,
        "rows": rows,
        "checks": checks,
        "unsupported_claims_still_blocked": [
            "native_topology_memory",
            "self_calibrated_topology_geometry",
            "abundance",
            "identity",
            "reproduction",
            "fixed_dx_material_limiter",
        ],
        "interpretation": interpretation,
        "next_step": {
            "id": "Step 17",
            "title": "Same-topology response-window validation",
            "rationale": (
                "Step 16E validates the bridge surfaces under fresh-run smoke fixtures. "
                "Step 17 should fork the exact same post-split state and compare future trajectories across coupling modes."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# P31 Step 16E - v7 Constitutive Bridge Validation",
        "",
        "Classification:",
        "",
        "```text",
        classification,
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        interpretation,
        "```",
        "",
        "Validation checks:",
        "",
    ]
    for key, item in checks.items():
        lines.extend(
            [
                f"## {key}",
                "",
                "```json",
                json.dumps(item, indent=2, sort_keys=True),
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Unsupported claims remain blocked:",
            "",
            "```text",
            "\n".join(summary["unsupported_claims_still_blocked"]),
            "```",
            "",
        ]
    )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
