#!/usr/bin/env python3
"""P31 Step 12H: clean-envelope split-support check for voxel v5."""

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
OUT = ROOT / "outputs" / "p31" / "step12h-clean-envelope-split-support-check-v1"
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
        "dt_cfl_suggested_min": min(float(row["dt_cfl_suggested"]) for row in telemetry),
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
    leaf_parent = {int(row["leaf_id"]): row.get("parent_id") for row in leaf_rows}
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
        for leaf_id in (int(face["left_leaf_id"]), int(face["right_leaf_id"])):
            owner = leaf_owner.get(leaf_id, "none")
            if owner != "none":
                owner_flux[owner] += amount
    split_barrier_faces = [
        face for face in face_rows
        if face.get("boundary_type") == "split_barrier" and face.get("right_leaf_id") is not None
    ]
    barrier_flux_l1 = sum(abs(float(face["face_flux"])) for face in split_barrier_faces)
    q_values = list(owner_q.values())
    flux_values = list(owner_flux.values())
    split_parent_ids = set(split_events[0].get("parent_leaf_ids", [])) if split_events else set()
    refined_parent_fraction = (
        sum(1 for leaf_id in split_parent_ids if leaf_parent.get(int(leaf_id)) is not None)
        / max(len(split_parent_ids), 1)
    )
    return {
        "split_event_count": len(split_events),
        "owners": owners,
        "owner_q": owner_q,
        "owner_leaf_count": owner_leaf_count,
        "owner_flux_authority": owner_flux,
        "daughter_q_balance": min(q_values) / max(max(q_values), 1.0e-12) if q_values else 0.0,
        "daughter_flux_balance": min(flux_values) / max(max(flux_values), 1.0e-12) if flux_values else 0.0,
        "split_barrier_face_count": len(split_barrier_faces),
        "split_barrier_flux_l1": barrier_flux_l1,
        "split_parent_refined_leaf_fraction": refined_parent_fraction,
        "split_events": split_events,
    }


def run_split_row(
    sim: Any,
    helpers: Any,
    source_id: str,
    branch: str,
    field_path: Path,
    n: int,
    dx: float,
    refinement_mode: str,
) -> dict[str, Any]:
    row_id = f"{source_id}__dt_half_qe__{branch}__split_execute"
    print(f"[step12h] running {row_id}", flush=True)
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
        split_freeze_refinement_after_execute=True,
        snapshot_interval=SNAPSHOT_INTERVAL,
    )
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    leaf_rows = helpers.load_jsonl(output_dir / "leaf_table.jsonl")
    face_rows = helpers.load_jsonl(output_dir / "face_table.jsonl")
    final = telemetry[-1]
    limiter = limiter_series(telemetry)
    return {
        "row_id": row_id,
        "source_id": source_id,
        "branch": branch,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "final": final,
        "limiter": limiter,
        "metrics": helpers.carrier_metrics(leaf_rows, face_rows),
        "split_owner_metrics": split_owner_metrics(output_dir),
    }


def branch_clean(row: dict[str, Any]) -> bool:
    return (
        float(row["final"]["q_e_rel_error"]) <= 1.0e-12
        and row["limiter"]["global_flux_limited_fraction_max"] <= SATURATION_INVALID_FLUX_LIMITED_FRACTION
        and row["limiter"]["global_max_outflow_fraction_max"] <= SATURATION_INVALID_MAX_OUTFLOW
    )


def branch_split_success(row: dict[str, Any], no_split_row: dict[str, Any]) -> bool:
    split = row["split_owner_metrics"]
    event = split["split_events"][0] if split["split_events"] else {}
    return (
        branch_clean(row)
        and row["final"]["split_event_count"] > 0
        and split["split_barrier_face_count"] > 0
        and split["split_barrier_flux_l1"] == 0.0
        and len(split["owners"]) == 2
        and all(value > 0.0 for value in split["owner_flux_authority"].values())
        and split["daughter_q_balance"] >= 0.10
        and float(event.get("q_e_conservation_error", 1.0)) <= 1.0e-12
        and row["final"]["split_barrier_face_count"] > no_split_row["final"]["split_barrier_face_count"]
    )


def classify_source(source_id: str, split_rows: dict[str, dict[str, Any]], no_split_rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    branch_success = {
        branch: branch_split_success(row, no_split_rows[branch])
        for branch, row in split_rows.items()
    }
    adaptive = split_rows["adaptive_on"]
    fixed_success_count = int(branch_success["fixed_coarse"]) + int(branch_success["fixed_fine_budget"])
    adaptive_success = branch_success["adaptive_on"]
    adaptive_pressure = adaptive["final"]["split_pressure_max"]
    fixed_pressure_max = max(
        split_rows["fixed_coarse"]["final"]["split_pressure_max"],
        split_rows["fixed_fine_budget"]["final"]["split_pressure_max"],
    )
    adaptive_pressure_ratio = adaptive_pressure / max(float(fixed_pressure_max), 1.0e-12)
    adaptive_refined_parent_fraction = adaptive["split_owner_metrics"]["split_parent_refined_leaf_fraction"]
    adaptive_barrier_count = adaptive["split_owner_metrics"]["split_barrier_face_count"]
    fixed_barrier_max = max(
        split_rows["fixed_coarse"]["split_owner_metrics"]["split_barrier_face_count"],
        split_rows["fixed_fine_budget"]["split_owner_metrics"]["split_barrier_face_count"],
    )
    if adaptive_success and fixed_success_count < 2:
        classification = "clean_adaptive_split_execution_advantage"
    elif adaptive_success and adaptive_pressure_ratio >= 10.0 and adaptive_refined_parent_fraction >= 0.90:
        classification = "clean_adaptive_split_locality_advantage"
    elif adaptive_success:
        classification = "clean_event_locality_without_split_advantage"
    elif any(branch_success.values()):
        classification = "fixed_control_split_success_without_adaptive_advantage"
    else:
        classification = "clean_event_locality_without_split_execution"
    return {
        "source_id": source_id,
        "classification": classification,
        "checks": {
            "adaptive_success": adaptive_success,
            "fixed_coarse_success": branch_success["fixed_coarse"],
            "fixed_fine_success": branch_success["fixed_fine_budget"],
            "adaptive_clean": branch_clean(adaptive),
            "adaptive_refined_parent_fraction_high": adaptive_refined_parent_fraction >= 0.90,
            "adaptive_pressure_ratio_high": adaptive_pressure_ratio >= 10.0,
        },
        "comparisons": {
            "adaptive_split_pressure_ratio_vs_fixed_max": adaptive_pressure_ratio,
            "adaptive_split_parent_refined_leaf_fraction": adaptive_refined_parent_fraction,
            "adaptive_split_barrier_face_count": adaptive_barrier_count,
            "fixed_split_barrier_face_count_max": fixed_barrier_max,
            "fixed_success_count": fixed_success_count,
        },
        "branch_split_success": branch_success,
        "branch_metrics": {
            branch: {
                "q_e_rel_error": row["final"]["q_e_rel_error"],
                "flux_limited_fraction_global_max": row["limiter"]["global_flux_limited_fraction_max"],
                "max_outflow_fraction_global_max": row["limiter"]["global_max_outflow_fraction_max"],
                "split_event_count": row["final"]["split_event_count"],
                "split_pressure_max": row["final"]["split_pressure_max"],
                "split_barrier_face_count": row["split_owner_metrics"]["split_barrier_face_count"],
                "daughter_q_balance": row["split_owner_metrics"]["daughter_q_balance"],
                "daughter_flux_balance": row["split_owner_metrics"]["daughter_flux_balance"],
                "split_parent_refined_leaf_fraction": row["split_owner_metrics"]["split_parent_refined_leaf_fraction"],
                "omega_h_component_count": row["final"]["omega_h_component_count"],
            }
            for branch, row in split_rows.items()
        },
    }


def classify_overall(source_classes: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for item in source_classes:
        counts[item["classification"]] = counts.get(item["classification"], 0) + 1
    if counts.get("clean_adaptive_split_execution_advantage", 0) == len(source_classes):
        return "step12h_paired_clean_adaptive_split_execution_advantage", counts
    if counts.get("clean_adaptive_split_locality_advantage", 0) == len(source_classes):
        return "step12h_paired_clean_adaptive_split_locality_advantage", counts
    if counts.get("clean_adaptive_split_execution_advantage", 0) or counts.get("clean_adaptive_split_locality_advantage", 0):
        return "step12h_mixed_clean_adaptive_split_support_advantage", counts
    if counts.get("clean_event_locality_without_split_advantage", 0):
        return "step12h_clean_event_locality_without_split_advantage", counts
    return "step12h_no_clean_adaptive_split_support_advantage", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 12H - Clean-Envelope Split-Support Check",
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
    for item in summary["source_classes"]:
        lines.extend(
            [
                f"## {item['source_id']}",
                "",
                "```text",
                item["classification"],
                f"adaptive_success: {item['checks']['adaptive_success']}",
                f"fixed_coarse_success: {item['checks']['fixed_coarse_success']}",
                f"fixed_fine_success: {item['checks']['fixed_fine_success']}",
                f"adaptive_split_pressure_ratio_vs_fixed_max: {item['comparisons']['adaptive_split_pressure_ratio_vs_fixed_max']:.6e}",
                f"adaptive_split_parent_refined_leaf_fraction: {item['comparisons']['adaptive_split_parent_refined_leaf_fraction']:.6e}",
                f"adaptive_split_barrier_face_count: {item['comparisons']['adaptive_split_barrier_face_count']}",
                f"fixed_split_barrier_face_count_max: {item['comparisons']['fixed_split_barrier_face_count_max']}",
                "```",
                "",
                "Branch metrics:",
                "",
                "```text",
            ]
        )
        for branch, metrics in item["branch_metrics"].items():
            lines.extend(
                [
                    f"{branch}:",
                    f"  split_event_count: {metrics['split_event_count']}",
                    f"  split_pressure_max: {metrics['split_pressure_max']:.6e}",
                    f"  split_barrier_face_count: {metrics['split_barrier_face_count']}",
                    f"  daughter_q_balance: {metrics['daughter_q_balance']:.6e}",
                    f"  daughter_flux_balance: {metrics['daughter_flux_balance']:.6e}",
                    f"  split_parent_refined_leaf_fraction: {metrics['split_parent_refined_leaf_fraction']:.6e}",
                    f"  q_e_rel_error: {metrics['q_e_rel_error']:.6e}",
                    f"  flux_limited_fraction_global_max: {metrics['flux_limited_fraction_global_max']:.6e}",
                    f"  max_outflow_fraction_global_max: {metrics['max_outflow_fraction_global_max']:.6e}",
                ]
            )
        lines.extend(["```", ""])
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
    sim = load_module("simulation_voxel_v5_for_step12h", SIM_V5_PATH)
    helpers = load_module("p31_step12d_helpers_for_step12h", HELPER_PATH)
    step12f = json.loads(STEP12F.read_text(encoding="utf-8"))
    no_split_rows: dict[str, dict[str, dict[str, Any]]] = {}
    for row in step12f["rows"]:
        no_split_rows.setdefault(row["source_id"], {})[row["branch"]] = row

    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = build_sources(helpers)
    source_ids = [
        "controlled_single_gaussian_bg045_ratio010",
        "controlled_multi_gaussian_bg045_ratio010",
    ]
    rows: list[dict[str, Any]] = []
    source_classes: list[dict[str, Any]] = []
    for source_id in source_ids:
        split_rows = {
            "fixed_coarse": run_split_row(
                sim,
                helpers,
                source_id,
                "fixed_coarse",
                field_paths[(source_id, BASE_N)],
                BASE_N,
                DOMAIN_SIZE / BASE_N,
                "off",
            ),
            "adaptive_on": run_split_row(
                sim,
                helpers,
                source_id,
                "adaptive_on",
                field_paths[(source_id, BASE_N)],
                BASE_N,
                DOMAIN_SIZE / BASE_N,
                "quadtree",
            ),
            "fixed_fine_budget": run_split_row(
                sim,
                helpers,
                source_id,
                "fixed_fine_budget",
                field_paths[(source_id, FINE_N)],
                FINE_N,
                DOMAIN_SIZE / FINE_N,
                "off",
            ),
        }
        rows.extend(split_rows.values())
        source_classes.append(classify_source(source_id, split_rows, no_split_rows[source_id]))
    classification, class_counts = classify_overall(source_classes)
    if (
        classification.endswith("split_execution_advantage")
        or classification.endswith("split_locality_advantage")
        or classification == "step12h_mixed_clean_adaptive_split_support_advantage"
    ):
        interpretation = (
            "The clean adaptive event-locality object translates into split-support advantage on at least one controlled source. "
            "The result is mixed, not promoted: fixed controls also execute splits, but adaptive rows split through refined "
            "children with much stronger local split pressure."
        )
        next_step = {
            "id": "Step 12I",
            "title": "Mixed split-support boundary classifier",
            "rationale": (
                "Separate broad split-policy execution from adaptive-specific split locality before any post-split consequence claim."
            ),
        }
    elif classification == "step12h_clean_event_locality_without_split_advantage":
        interpretation = (
            "Clean event locality exists, but split execution/consequence is not adaptive-specific under the current policy. "
            "This makes event pressure a diagnostic precursor, not yet a split-support advantage."
        )
        next_step = {
            "id": "Step 12I",
            "title": "Classify split policy broadness before tuning",
            "rationale": "If fixed controls split too, the current split detector may be too broad for adaptive-specific support claims.",
        }
    else:
        interpretation = (
            "The clean event-locality precursor did not produce a split-support advantage. "
            "Do not continue toward split claims until the boundary is classified."
        )
        next_step = {
            "id": "Step 12I",
            "title": "Reclassify event-locality precursor boundary",
            "rationale": "Determine whether the blocker is split policy, split timing, or missing post-split consequence.",
        }
    summary = {
        "schema_id": "p31_step12h_clean_envelope_split_support_check_summary",
        "status": "completed_cpu_reference_split_support_check",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "source_classes": source_classes,
        "rows": rows,
        "interpretation": interpretation,
        "next_step": next_step,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
