#!/usr/bin/env python3
"""P31 Step 9: split without manual redistribution.

Runs simulation-voxel-v3 with and without policy-gated split execution over the
Step 7 source families. The split execution is conservative: it partitions
existing active leaves into daughter ownership sets and converts cross-daughter
faces into split barriers. It does not move or copy Q_E into an authored pair.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM_V3_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v3.py"
STEP7_SOURCE_DIR = ROOT / "outputs" / "p31" / "step7-matched-blob-substrate-comparison-v1" / "source_fields"
OUT = ROOT / "outputs" / "p31" / "step9-split-without-manual-redistribution-v1"
RUN_DIR = OUT / "runs"


def load_sim_v3():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v3_for_step9", SIM_V3_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_V3_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v3_for_step9"] = module
    spec.loader.exec_module(module)
    return module


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def run_row(sim, source_id: str, field_path: Path, split_mode: str) -> dict[str, Any]:
    row_id = f"{source_id}__split_{split_mode}"
    output_dir = RUN_DIR / row_id
    config = sim.VoxelV3Config(
        nx=32,
        ny=32,
        dx=1.0,
        dy=1.0,
        dt=0.05,
        steps=30,
        diffusivity=0.05,
        metric_strength=0.25,
        metric_clip=4.0,
        lam_pot=0.10,
        grad_beta=0.40,
        curvature_beta=0.20,
        readback_beta=0.60,
        readback_decay=0.80,
        seed=2701,
        init_mode="field",
        init_field=str(field_path),
        init_field_key="C0",
        source_mode="closed",
        refinement_mode="quadtree",
        refinement_trigger="density_gradient_flux_split",
        refinement_threshold_quantile=0.99,
        refinement_max_events_per_step=4,
        refinement_max_level=1,
        refinement_child_init="equal",
        split_mode=split_mode,
        split_start_step=20,
        split_max_events=1,
        split_support_quantile=0.85,
        split_min_leaf_count=8,
        split_freeze_refinement_after_execute=True,
        snapshot_interval=10,
    )
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    return {
        "row_id": row_id,
        "source_id": source_id,
        "split_mode": split_mode,
        "config": asdict(config),
        "output_dir": str(output_dir.relative_to(ROOT)),
        "telemetry_steps": [row["step"] for row in telemetry],
        "final": telemetry[-1],
    }


def split_owner_metrics(row_dir: Path) -> dict[str, Any]:
    leaf_rows = load_jsonl(row_dir / "leaf_table.jsonl")
    face_rows = load_jsonl(row_dir / "face_table.jsonl")
    split_events = load_jsonl(row_dir / "split_events.jsonl")
    owners = sorted({row.get("split_owner", "none") for row in leaf_rows if row.get("split_owner", "none") != "none"})
    owner_q = {owner: 0.0 for owner in owners}
    owner_leaf_count = {owner: 0 for owner in owners}
    owner_flux = {owner: 0.0 for owner in owners}
    leaf_owner = {int(row["leaf_id"]): row.get("split_owner", "none") for row in leaf_rows}
    for row in leaf_rows:
        owner = row.get("split_owner", "none")
        if owner == "none":
            continue
        owner_q[owner] += float(row["q_e"])
        owner_leaf_count[owner] += 1
    for face in face_rows:
        if face.get("boundary_type") != "internal" or face.get("right_leaf_id") is None:
            continue
        amount = abs(float(face["face_flux"]))
        left_owner = leaf_owner.get(int(face["left_leaf_id"]), "none")
        right_owner = leaf_owner.get(int(face["right_leaf_id"]), "none")
        if left_owner != "none":
            owner_flux[left_owner] += amount
        if right_owner != "none":
            owner_flux[right_owner] += amount
    split_barrier_faces = [
        face for face in face_rows
        if face.get("boundary_type") == "split_barrier" and face.get("right_leaf_id") is not None
    ]
    barrier_flux_l1 = sum(abs(float(face["face_flux"])) for face in split_barrier_faces)
    if owner_q:
        q_values = list(owner_q.values())
        q_balance = min(q_values) / max(max(q_values), 1.0e-12)
    else:
        q_balance = 0.0
    if owner_flux:
        flux_values = list(owner_flux.values())
        flux_balance = min(flux_values) / max(max(flux_values), 1.0e-12)
    else:
        flux_balance = 0.0
    return {
        "split_event_count": len(split_events),
        "owners": owners,
        "owner_q": owner_q,
        "owner_leaf_count": owner_leaf_count,
        "owner_flux_authority": owner_flux,
        "daughter_q_balance": q_balance,
        "daughter_flux_balance": flux_balance,
        "split_barrier_face_count": len(split_barrier_faces),
        "split_barrier_flux_l1": barrier_flux_l1,
        "split_events": split_events,
    }


def classify_pair(source_id: str, control: dict[str, Any], split: dict[str, Any]) -> dict[str, Any]:
    split_metrics = split_owner_metrics(ROOT / split["output_dir"])
    split_final = split["final"]
    control_final = control["final"]
    split_event = split_metrics["split_events"][0] if split_metrics["split_events"] else {}
    checks = {
        "split_pressure_detected": split_final["split_pressure_candidate_count"] > 0,
        "split_event_executed": split_final["split_event_count"] > 0,
        "mass_conserved": split_final["q_e_rel_error"] <= 1.0e-12,
        "daughter_mass_conservative": float(split_event.get("q_e_conservation_error", 1.0)) <= 1.0e-12,
        "cross_daughter_barriers_created": split_metrics["split_barrier_face_count"] > 0,
        "barrier_flux_zero": split_metrics["split_barrier_flux_l1"] == 0.0,
        "two_daughters_present": len(split_metrics["owners"]) == 2,
        "both_daughters_flux_active": all(value > 0.0 for value in split_metrics["owner_flux_authority"].values()),
        "daughter_q_balance_nontrivial": split_metrics["daughter_q_balance"] >= 0.10,
        "split_barrier_topology_changed": split_final["split_barrier_face_count"] > control_final["split_barrier_face_count"],
        "active_support_component_separated": split_final["omega_h_component_count"] > control_final["omega_h_component_count"],
    }
    base_pair_checks = [
        "split_pressure_detected",
        "split_event_executed",
        "mass_conserved",
        "daughter_mass_conservative",
        "cross_daughter_barriers_created",
        "barrier_flux_zero",
        "two_daughters_present",
        "both_daughters_flux_active",
        "daughter_q_balance_nontrivial",
        "split_barrier_topology_changed",
    ]
    if all(checks[key] for key in base_pair_checks) and checks["active_support_component_separated"]:
        classification = "split_refined_active_pair_topology_separated_candidate"
    elif all(checks[key] for key in base_pair_checks):
        classification = "split_refined_active_pair_barrier_coupled_candidate"
    elif checks["split_event_executed"] and checks["cross_daughter_barriers_created"]:
        classification = "split_refinement_scar_or_incomplete_pair"
    elif checks["split_pressure_detected"]:
        classification = "split_telemetry_only"
    else:
        classification = "split_not_detected"
    return {
        "source_id": source_id,
        "classification": classification,
        "checks": checks,
        "control_final": control_final,
        "split_final": split_final,
        "split_owner_metrics": split_metrics,
        "control_output_dir": control["output_dir"],
        "split_output_dir": split["output_dir"],
    }


def main() -> None:
    sim = load_sim_v3()
    sources = [
        "controlled_single_gaussian_bg045_ratio010",
        "controlled_multi_gaussian_bg045_ratio010",
        "legacy_blob_config_deterministic_seed2701",
    ]
    rows: list[dict[str, Any]] = []
    pairs: list[dict[str, Any]] = []
    for source_id in sources:
        field_path = STEP7_SOURCE_DIR / f"{source_id}.npz"
        if not field_path.exists():
            raise FileNotFoundError(f"missing Step 7 source field: {field_path}")
        control = run_row(sim, source_id, field_path, "off")
        split = run_row(sim, source_id, field_path, "execute")
        rows.extend([control, split])
        pairs.append(classify_pair(source_id, control, split))

    class_counts: dict[str, int] = {}
    for pair in pairs:
        class_counts[pair["classification"]] = class_counts.get(pair["classification"], 0) + 1
    topology_count = sum(
        pair["classification"] == "split_refined_active_pair_topology_separated_candidate"
        for pair in pairs
    )
    barrier_count = sum(
        pair["classification"] == "split_refined_active_pair_barrier_coupled_candidate"
        for pair in pairs
    )
    if topology_count == len(pairs):
        overall = "step9_all_sources_split_refined_active_pair_topology_separated_candidate"
    elif topology_count or barrier_count:
        overall = "step9_mixed_conservative_split_pair_candidates"
    else:
        overall = "step9_no_split_refined_active_pair_candidate"

    summary = {
        "schema_id": "p31_step9_split_without_manual_redistribution_v1",
        "status": "completed_cpu_reference_split_execution_classifier",
        "classification": overall,
        "claim_boundary": (
            "Step 9 validates conservative split execution in simulation-voxel-v3. "
            "It partitions existing leaves and blocks cross-daughter faces, but "
            "does not move/copy Q_E, does not prove reproduction, abundance, "
            "recurrent multiplication, CUDA readiness, or v22/v23 equivalence."
        ),
        "source_count": len(sources),
        "row_count": len(rows),
        "class_counts": class_counts,
        "rows": rows,
        "pairs": pairs,
        "next_step": {
            "step": "10",
            "title": "Claim Review",
            "condition": "Review whether the voxel substrate now supports continuing toward recurrent adaptive abundance.",
        },
    }

    report_lines = [
        "# P31 Step 9 - Split Without Manual Redistribution",
        "",
        "Classification:",
        "",
        "```text",
        overall,
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    for cls, count in sorted(class_counts.items()):
        report_lines.append(f"{cls}: {count}")
    report_lines.extend(["```", "", "Pair diagnostics:", ""])
    for pair in pairs:
        split_final = pair["split_final"]
        metrics = pair["split_owner_metrics"]
        report_lines.extend(
            [
                f"## {pair['source_id']}",
                "",
                "```text",
                pair["classification"],
                f"split_event_count: {split_final['split_event_count']}",
                f"split_barrier_face_count: {split_final['split_barrier_face_count']}",
                f"split_owned_leaf_count: {split_final['split_owned_leaf_count']}",
                f"omega_h_component_count_control: {pair['control_final']['omega_h_component_count']}",
                f"omega_h_component_count_split: {split_final['omega_h_component_count']}",
                f"daughter_q_balance: {metrics['daughter_q_balance']:.6f}",
                f"daughter_flux_balance: {metrics['daughter_flux_balance']:.6f}",
                f"split_barrier_flux_l1: {metrics['split_barrier_flux_l1']:.6e}",
                f"q_e_rel_error: {split_final['q_e_rel_error']:.6e}",
                "mass_partition_mode: existing_leaf_ownership_no_q_move",
                "topology_mutation: cross_daughter_faces_become_split_barriers",
                "```",
                "",
            ]
        )
    report_lines.extend(
        [
            "Claim boundary:",
            "",
            "```text",
            "CPU/reference conservative split execution only.",
            "No authored pair shaping and no Q_E copying/moving between daughters.",
            "No reproduction, abundance, recurrent multiplication, CUDA readiness, or v22/v23 equivalence claim.",
            "```",
            "",
        ]
    )

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text("\n".join(report_lines), encoding="utf-8")
    print(json.dumps({"output": str(OUT), "classification": overall, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
