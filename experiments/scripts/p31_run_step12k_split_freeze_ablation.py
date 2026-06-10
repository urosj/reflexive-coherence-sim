#!/usr/bin/env python3
"""P31 Step 12K: split barrier versus refinement-freeze ablation."""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM_V5_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v5.py"
HELPER_PATH = ROOT / "experiments" / "scripts" / "p31_run_step12d_bounded_dx_substrate_comparison_v5.py"
STEP12F = ROOT / "outputs" / "p31" / "step12f-clean-envelope-fixed-adaptive-fine-comparison-v1" / "summary.json"
STEP12H = ROOT / "outputs" / "p31" / "step12h-clean-envelope-split-support-check-v1" / "summary.json"
OUT = ROOT / "outputs" / "p31" / "step12k-split-freeze-ablation-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"

DOMAIN_SIZE = 32.0
BASE_N = 32
FINE_N = 38
STEPS = 30
SNAPSHOT_INTERVAL = 5
DT_CLEAN = 0.025
CORE_MOBILITY_CLEAN = 0.20
SATURATION_INVALID_FLUX_LIMITED_FRACTION = 0.10
SATURATION_INVALID_MAX_OUTFLOW = 1.25


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_sources(helpers: Any) -> dict[tuple[str, int], Path]:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    specs = {
        "controlled_single_gaussian_bg045_ratio010": lambda n, dx: helpers.make_single_gaussian(n, dx, 0.45, 0.10, 8.0),
        "controlled_multi_gaussian_bg045_ratio010": lambda n, dx: helpers.make_multi_gaussian(n, dx, 0.45, 0.10, 8.0),
    }
    paths: dict[tuple[str, int], Path] = {}
    for source_id, maker in specs.items():
        for n in (BASE_N, FINE_N):
            dx = DOMAIN_SIZE / float(n)
            path = SOURCE_DIR / f"{source_id}__n{n}.npz"
            helpers.write_field(path, maker(n, dx))
            paths[(source_id, n)] = path
    return paths


def limiter_series(telemetry: list[dict[str, Any]]) -> dict[str, float]:
    return {
        "global_flux_limited_fraction_max": max(float(row["flux_limited_fraction"]) for row in telemetry),
        "global_max_outflow_fraction_max": max(float(row["max_outflow_fraction"]) for row in telemetry),
    }


def split_owner_metrics(row_dir: Path) -> dict[str, Any]:
    leaf_rows = load_jsonl(row_dir / "leaf_table.jsonl")
    face_rows = load_jsonl(row_dir / "face_table.jsonl")
    split_events = load_jsonl(row_dir / "split_events.jsonl")
    split_barrier_faces = [
        face for face in face_rows
        if face.get("boundary_type") == "split_barrier" and face.get("right_leaf_id") is not None
    ]
    leaf_parent = {int(row["leaf_id"]): row.get("parent_id") for row in leaf_rows}
    split_parent_ids = set(split_events[0].get("parent_leaf_ids", [])) if split_events else set()
    refined_parent_fraction = (
        sum(1 for leaf_id in split_parent_ids if leaf_parent.get(int(leaf_id)) is not None)
        / max(len(split_parent_ids), 1)
    )
    return {
        "split_event_count": len(split_events),
        "split_barrier_face_count": len(split_barrier_faces),
        "split_barrier_flux_l1": sum(abs(float(face["face_flux"])) for face in split_barrier_faces),
        "split_parent_refined_leaf_fraction": refined_parent_fraction,
        "split_events": split_events,
    }


def run_row(sim: Any, helpers: Any, source_id: str, branch: str, field_path: Path, n: int, dx: float, refinement_mode: str) -> dict[str, Any]:
    row_id = f"{source_id}__dt_half_qe__{branch}__split_execute_no_freeze"
    print(f"[step12k] running {row_id}", flush=True)
    output_dir = RUN_DIR / row_id
    config = sim.VoxelV5Config(
        nx=n,
        ny=n,
        dx=dx,
        dy=dx,
        dt=DT_CLEAN,
        steps=STEPS,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        projection_mode="off",
        diffusivity=0.05,
        metric_strength=0.25,
        metric_clip=4.0,
        lam_pot=0.50,
        kappa_grad=2.0,
        core_mobility=CORE_MOBILITY_CLEAN,
        xi_grad=0.20,
        zeta_flux=0.001,
        metric_blend=0.0225,
        readback_decay=0.80,
        seed=2701,
        init_mode="field",
        init_field=str(field_path),
        init_field_key="C0",
        source_mode="closed",
        refinement_mode=refinement_mode,
        refinement_trigger="density_gradient_flux_split",
        refinement_threshold_quantile=0.99,
        refinement_max_events_per_step=4,
        refinement_max_level=1,
        refinement_child_init="equal",
        split_mode="execute",
        split_start_step=20,
        split_max_events=1,
        split_support_quantile=0.85,
        split_min_leaf_count=8,
        split_freeze_refinement_after_execute=False,
        snapshot_interval=SNAPSHOT_INTERVAL,
    )
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    return {
        "row_id": row_id,
        "source_id": source_id,
        "branch": branch,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "final": telemetry[-1],
        "limiter": limiter_series(telemetry),
        "split_owner_metrics": split_owner_metrics(output_dir),
    }


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), 1.0e-12)


def branch_clean(row: dict[str, Any]) -> bool:
    return (
        float(row["final"]["q_e_rel_error"]) <= 1.0e-12
        and row["limiter"]["global_flux_limited_fraction_max"] <= SATURATION_INVALID_FLUX_LIMITED_FRACTION
        and row["limiter"]["global_max_outflow_fraction_max"] <= SATURATION_INVALID_MAX_OUTFLOW
    )


def classify_source(
    source_id: str,
    no_rows: dict[str, dict[str, Any]],
    freeze_rows: dict[str, dict[str, Any]],
    no_freeze_rows: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    adaptive = no_freeze_rows["adaptive_on"]
    no_adaptive = no_rows["adaptive_on"]
    freeze_adaptive = freeze_rows["adaptive_on"]
    adaptive_flux_delta = rel_delta(float(adaptive["final"]["face_flux_l1"]), float(no_adaptive["final"]["face_flux_l1"]))
    freeze_flux_delta = rel_delta(float(freeze_adaptive["final"]["face_flux_l1"]), float(no_adaptive["final"]["face_flux_l1"]))
    fixed_deltas = [
        abs(rel_delta(float(no_freeze_rows[branch]["final"]["face_flux_l1"]), float(no_rows[branch]["final"]["face_flux_l1"])))
        for branch in ("fixed_coarse", "fixed_fine_budget")
    ]
    adaptive_consequence_survives = (
        branch_clean(adaptive)
        and adaptive["final"]["split_event_count"] > 0
        and adaptive["split_owner_metrics"]["split_barrier_face_count"] > 0
        and adaptive["split_owner_metrics"]["split_parent_refined_leaf_fraction"] >= 0.90
        and abs(adaptive_flux_delta) >= 0.10
        and max(fixed_deltas) <= 0.10
    )
    freeze_removed = float(adaptive["final"]["leaf_count"]) >= float(no_adaptive["final"]["leaf_count"])
    freeze_dependency = abs(adaptive_flux_delta) < 0.10 and abs(freeze_flux_delta) >= 0.10
    if adaptive_consequence_survives and freeze_removed:
        classification = "adaptive_split_barrier_consequence_survives_without_freeze"
    elif freeze_dependency:
        classification = "adaptive_split_consequence_depends_on_refinement_freeze"
    elif adaptive_consequence_survives:
        classification = "adaptive_split_consequence_survives_but_freeze_not_removed"
    else:
        classification = "split_consequence_absent_without_freeze"
    return {
        "source_id": source_id,
        "classification": classification,
        "checks": {
            "adaptive_clean": branch_clean(adaptive),
            "adaptive_consequence_survives": adaptive_consequence_survives,
            "freeze_removed": freeze_removed,
            "freeze_dependency": freeze_dependency,
            "fixed_flux_stable": max(fixed_deltas) <= 0.10,
        },
        "comparisons": {
            "adaptive_no_freeze_face_flux_l1_rel_delta_vs_no_split": adaptive_flux_delta,
            "adaptive_freeze_face_flux_l1_rel_delta_vs_no_split": freeze_flux_delta,
            "adaptive_no_freeze_leaf_count_delta_vs_no_split": float(adaptive["final"]["leaf_count"]) - float(no_adaptive["final"]["leaf_count"]),
            "adaptive_freeze_leaf_count_delta_vs_no_split": float(freeze_adaptive["final"]["leaf_count"]) - float(no_adaptive["final"]["leaf_count"]),
            "adaptive_no_freeze_split_barrier_face_count": adaptive["split_owner_metrics"]["split_barrier_face_count"],
            "adaptive_no_freeze_split_parent_refined_leaf_fraction": adaptive["split_owner_metrics"]["split_parent_refined_leaf_fraction"],
            "fixed_max_abs_face_flux_rel_delta": max(fixed_deltas),
        },
    }


def classify_overall(source_rows: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for row in source_rows:
        counts[row["classification"]] = counts.get(row["classification"], 0) + 1
    if counts.get("adaptive_split_barrier_consequence_survives_without_freeze", 0) == len(source_rows):
        return "step12k_paired_adaptive_split_barrier_consequence_survives_without_freeze", counts
    if counts.get("adaptive_split_barrier_consequence_survives_without_freeze", 0):
        return "step12k_mixed_adaptive_split_barrier_consequence_survives_without_freeze", counts
    if counts.get("adaptive_split_consequence_depends_on_refinement_freeze", 0):
        return "step12k_adaptive_split_consequence_depends_on_refinement_freeze", counts
    return "step12k_split_consequence_absent_without_freeze", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 12K - Split Freeze Ablation",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    for key, value in sorted(summary["class_counts"].items()):
        lines.append(f"{key}: {value}")
    lines.extend(["```", "", "Source classifications:", ""])
    for row in summary["source_rows"]:
        c = row["comparisons"]
        lines.extend(
            [
                f"## {row['source_id']}",
                "",
                "```text",
                row["classification"],
                f"adaptive_clean: {row['checks']['adaptive_clean']}",
                f"adaptive_consequence_survives: {row['checks']['adaptive_consequence_survives']}",
                f"freeze_removed: {row['checks']['freeze_removed']}",
                f"freeze_dependency: {row['checks']['freeze_dependency']}",
                f"fixed_flux_stable: {row['checks']['fixed_flux_stable']}",
                f"adaptive_no_freeze_face_flux_l1_rel_delta_vs_no_split: {c['adaptive_no_freeze_face_flux_l1_rel_delta_vs_no_split']:.6e}",
                f"adaptive_freeze_face_flux_l1_rel_delta_vs_no_split: {c['adaptive_freeze_face_flux_l1_rel_delta_vs_no_split']:.6e}",
                f"adaptive_no_freeze_leaf_count_delta_vs_no_split: {c['adaptive_no_freeze_leaf_count_delta_vs_no_split']:.6e}",
                f"adaptive_freeze_leaf_count_delta_vs_no_split: {c['adaptive_freeze_leaf_count_delta_vs_no_split']:.6e}",
                f"adaptive_no_freeze_split_barrier_face_count: {c['adaptive_no_freeze_split_barrier_face_count']}",
                f"fixed_max_abs_face_flux_rel_delta: {c['fixed_max_abs_face_flux_rel_delta']:.6e}",
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Interpretation:",
            "",
            "```text",
            summary["interpretation"],
            "```",
            "",
            "Next step:",
            "",
            "```text",
            summary["next_step"]["title"],
            summary["next_step"]["rationale"],
            "```",
            "",
        ]
    )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    sim = load_module("simulation_voxel_v5_for_step12k", SIM_V5_PATH)
    helpers = load_module("p31_step12d_helpers_for_step12k", HELPER_PATH)
    step12f = json.loads(STEP12F.read_text(encoding="utf-8"))
    step12h = json.loads(STEP12H.read_text(encoding="utf-8"))
    no_rows: dict[str, dict[str, dict[str, Any]]] = {}
    freeze_rows: dict[str, dict[str, dict[str, Any]]] = {}
    for row in step12f["rows"]:
        no_rows.setdefault(row["source_id"], {})[row["branch"]] = row
    for row in step12h["rows"]:
        freeze_rows.setdefault(row["source_id"], {})[row["branch"]] = row
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = build_sources(helpers)
    source_ids = [
        "controlled_single_gaussian_bg045_ratio010",
        "controlled_multi_gaussian_bg045_ratio010",
    ]
    no_freeze_rows: dict[str, dict[str, dict[str, Any]]] = {}
    rows: list[dict[str, Any]] = []
    for source_id in source_ids:
        branch_rows = {
            "fixed_coarse": run_row(sim, helpers, source_id, "fixed_coarse", field_paths[(source_id, BASE_N)], BASE_N, DOMAIN_SIZE / BASE_N, "off"),
            "adaptive_on": run_row(sim, helpers, source_id, "adaptive_on", field_paths[(source_id, BASE_N)], BASE_N, DOMAIN_SIZE / BASE_N, "quadtree"),
            "fixed_fine_budget": run_row(sim, helpers, source_id, "fixed_fine_budget", field_paths[(source_id, FINE_N)], FINE_N, DOMAIN_SIZE / FINE_N, "off"),
        }
        no_freeze_rows[source_id] = branch_rows
        rows.extend(branch_rows.values())
    source_rows = [
        classify_source(source_id, no_rows[source_id], freeze_rows[source_id], no_freeze_rows[source_id])
        for source_id in source_ids
    ]
    classification, class_counts = classify_overall(source_rows)
    if "survives_without_freeze" in classification:
        interpretation = (
            "Adaptive post-split consequence survives when refinement freeze is disabled. "
            "The observed flux rechanneling is therefore not merely a freeze artifact; the split barrier/refined-child locality remains material."
        )
        next_step = {
            "id": "Step 12L",
            "title": "No-freeze post-split locality classifier",
            "rationale": "Classify the surviving consequence shape before attempting recurrence or reproduction.",
        }
    elif "depends_on_refinement_freeze" in classification:
        interpretation = (
            "Adaptive post-split consequence appears to depend on refinement freeze. "
            "The current result is policy-coupled and should not be treated as native split consequence."
        )
        next_step = {
            "id": "Step 12L",
            "title": "Refinement-freeze policy boundary review",
            "rationale": "Do not claim split consequence until barrier-only effects are isolated.",
        }
    else:
        interpretation = "No adaptive split consequence survived the no-freeze ablation."
        next_step = {
            "id": "Step 12L",
            "title": "Stop split-consequence branch",
            "rationale": "Return to event-locality design before more split runs.",
        }
    summary = {
        "schema_id": "p31_step12k_split_freeze_ablation_summary",
        "status": "completed_cpu_reference_split_freeze_ablation",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "source_rows": source_rows,
        "rows": rows,
        "interpretation": interpretation,
        "next_step": next_step,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
