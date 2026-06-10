#!/usr/bin/env python3
"""P31 Step 24G: adaptive-policy source-fixture replication.

Step 24F isolated a single-fixture candidate:

    adaptive local support capacity + declared topology/readback policy surface

changed the late carrier relation, while fixed dx policy controls did not
reproduce it. Step 24G tests whether that candidate survives source-fixture
replication. Nominal simulator seeds are not enough here because v8 uses
``init_mode="field"`` for this tranche, and field initialization is
deterministic. Step 24G therefore uses deterministic source-field variants as
the replication axis, while keeping the branch, horizon, and policy stack fixed.

This is a replication boundary, not a search. It runs the winning adaptive
policy branch against the strongest fixed-resolution policy control for fresh
source fixtures at the late horizon.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
STEP24B_PATH = ROOT / "experiments" / "scripts" / "p31_run_step24b_v8_high_res_support_ecology_comparison.py"
STEP24F_PATH = ROOT / "experiments" / "scripts" / "p31_run_step24f_adaptive_support_capacity_carrier_relation_control.py"
STEP24F_SUMMARY = (
    ROOT / "outputs" / "p31" / "step24f-adaptive-support-capacity-carrier-relation-control-v1" / "summary.json"
)
OUT = ROOT / "outputs" / "p31" / "step24g-adaptive-policy-source-fixture-replication-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"
MASK_DIR = OUT / "support_masks"
DOMAIN_SIZE = 32.0
EPS = 1.0e-12

BRANCHES = {
    "adaptive_policy": {
        "n_key": "base",
        "refinement_mode": "quadtree",
        "description": "adaptive 128x128 base + one-level quadtree + full 24C policy stack",
    },
    "fixed256_policy": {
        "n_key": "fine",
        "refinement_mode": "off",
        "description": "fixed 256x256 dx + full 24C policy stack",
    },
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def deep_copy_json(value: Any) -> Any:
    return json.loads(json.dumps(value))


def load_step24b() -> Any:
    spec = importlib.util.spec_from_file_location("p31_step24b_helpers_for_step24g", STEP24B_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {STEP24B_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["p31_step24b_helpers_for_step24g"] = module
    spec.loader.exec_module(module)
    module.OUT = OUT
    module.SOURCE_DIR = SOURCE_DIR
    module.RUN_DIR = RUN_DIR
    module.MASK_DIR = MASK_DIR
    return module


def load_step24f() -> Any:
    spec = importlib.util.spec_from_file_location("p31_step24f_helpers_for_step24g", STEP24F_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {STEP24F_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["p31_step24f_helpers_for_step24g"] = module
    spec.loader.exec_module(module)
    return module


def gaussian(xx: np.ndarray, yy: np.ndarray, center: tuple[float, float], sigma: float, amp: float) -> np.ndarray:
    r2 = (xx - center[0]) ** 2 + (yy - center[1]) ** 2
    return amp * np.exp(-0.5 * r2 / max(sigma * sigma, EPS))


def centers(n: int, dx: float) -> np.ndarray:
    return (np.arange(n, dtype=np.float64) + 0.5) * dx


def variant_params(seed: int) -> dict[str, Any]:
    if int(seed) == 2701:
        return {
            "seed": 2701,
            "label": "baseline_support_ecology",
            "jittered": False,
            "centers": {
                "target_west": (11.0, 16.0),
                "active_null_east": (21.0, 16.0),
                "active_null_north": (16.0, 22.0),
            },
            "amps": {
                "target_west": 0.100,
                "active_null_east": 0.080,
                "active_null_north": 0.065,
            },
            "sigmas": {
                "target_west": 2.25,
                "active_null_east": 2.25,
                "active_null_north": 2.25,
            },
            "body_center": (16.0, 16.0),
            "body2_center": (16.0, 18.5),
            "bridge_center": (16.0, 16.0),
            "body_amp": 0.020,
            "body2_amp": 0.010,
            "bridge_amp": 0.016,
        }

    rng = np.random.default_rng(int(seed))

    def jitter_center(center: tuple[float, float], radius: float) -> tuple[float, float]:
        return (
            float(center[0] + rng.uniform(-radius, radius)),
            float(center[1] + rng.uniform(-radius, radius)),
        )

    def amp(base: float, spread: float = 0.06) -> float:
        return float(base * (1.0 + rng.uniform(-spread, spread)))

    def sigma(base: float, spread: float = 0.05) -> float:
        return float(base * (1.0 + rng.uniform(-spread, spread)))

    return {
        "seed": int(seed),
        "label": f"support_ecology_jitter_seed{int(seed)}",
        "jittered": True,
        "centers": {
            "target_west": jitter_center((11.0, 16.0), 0.35),
            "active_null_east": jitter_center((21.0, 16.0), 0.35),
            "active_null_north": jitter_center((16.0, 22.0), 0.35),
        },
        "amps": {
            "target_west": amp(0.100),
            "active_null_east": amp(0.080),
            "active_null_north": amp(0.065),
        },
        "sigmas": {
            "target_west": sigma(2.25),
            "active_null_east": sigma(2.25),
            "active_null_north": sigma(2.25),
        },
        "body_center": jitter_center((16.0, 16.0), 0.25),
        "body2_center": jitter_center((16.0, 18.5), 0.25),
        "bridge_center": jitter_center((16.0, 16.0), 0.20),
        "body_amp": amp(0.020, 0.04),
        "body2_amp": amp(0.010, 0.04),
        "bridge_amp": amp(0.016, 0.04),
    }


def make_variant_field(n: int, dx: float, seed: int) -> tuple[np.ndarray, dict[str, Any]]:
    params = variant_params(seed)
    x = centers(n, dx)
    y = centers(n, dx)
    xx, yy = np.meshgrid(x, y)
    field = np.full((n, n), 0.45, dtype=np.float64)

    field += gaussian(xx, yy, params["body_center"], 7.25, params["body_amp"])
    field += gaussian(xx, yy, params["body2_center"], 5.0, params["body2_amp"])
    for region_id in ("target_west", "active_null_east", "active_null_north"):
        field += gaussian(xx, yy, params["centers"][region_id], params["sigmas"][region_id], params["amps"][region_id])
    field += gaussian(xx, yy, params["bridge_center"], 2.75, params["bridge_amp"])
    return field, params


def build_variant_source_fields(base_n: int, fine_n: int, seeds: list[int]) -> tuple[dict[int, dict[int, Path]], dict[int, dict[str, Any]]]:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[int, dict[int, Path]] = {}
    params_by_seed: dict[int, dict[str, Any]] = {}
    for seed in seeds:
        paths[int(seed)] = {}
        for n in sorted({int(base_n), int(fine_n)}):
            dx = DOMAIN_SIZE / float(n)
            field, params = make_variant_field(n, dx, int(seed))
            params_by_seed[int(seed)] = params
            path = SOURCE_DIR / f"support_ecology_variant_seed{int(seed)}__n{n}.npz"
            np.savez_compressed(path, C0=field)
            paths[int(seed)][n] = path
    return paths, params_by_seed


def copied_baseline_row(branch_family: str, horizon: int) -> dict[str, Any] | None:
    if not STEP24F_SUMMARY.exists():
        return None
    summary = load_json(STEP24F_SUMMARY)
    try:
        row = deep_copy_json(summary["rows"][branch_family][str(horizon)])
    except KeyError:
        return None
    row["source_fixture_seed"] = 2701
    row["source_fixture_label"] = "baseline_support_ecology"
    row["branch_family"] = branch_family
    row["reuse_source"] = str(STEP24F_SUMMARY.relative_to(ROOT))
    return row


def run_policy_row(
    helper: Any,
    sim: Any,
    branch_family: str,
    source_seed: int,
    horizon: int,
    args: argparse.Namespace,
    field_path: Path,
) -> dict[str, Any]:
    branch = BRANCHES[branch_family]
    n = int(args.base_n if branch["n_key"] == "base" else args.fine_n)
    row_id = f"{branch_family}_seed{int(source_seed)}_steps{int(horizon):03d}"
    output_dir = RUN_DIR / row_id
    print(f"[step24g] running {row_id}", flush=True)
    config = sim.VoxelV8Config(
        nx=n,
        ny=n,
        dx=DOMAIN_SIZE / float(n),
        dy=DOMAIN_SIZE / float(n),
        dt=float(args.dt),
        steps=int(horizon),
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        projection_mode="off",
        diffusivity=0.05,
        metric_strength=0.25,
        metric_clip=4.0,
        lam_pot=0.50,
        kappa_grad=2.0,
        core_mobility=float(args.core_mobility),
        xi_grad=0.20,
        zeta_flux=0.001,
        metric_blend=0.0225,
        readback_decay=0.80,
        seed=int(source_seed),
        init_mode="field",
        init_field=str(field_path),
        init_field_key="C0",
        source_mode="closed",
        refinement_mode=str(branch["refinement_mode"]),
        refinement_trigger="density_gradient_flux_split",
        refinement_threshold_quantile=float(args.refinement_threshold_quantile),
        refinement_max_events_per_step=int(args.refinement_max_events_per_step),
        refinement_max_level=1,
        refinement_child_init="equal",
        split_mode="execute",
        split_start_step=int(args.split_start_step),
        split_max_events=1,
        split_support_quantile=float(args.split_support_quantile),
        split_min_leaf_count=int(args.split_min_leaf_count),
        split_freeze_refinement_after_execute=False,
        split_coupling_mode="daughter_local_refinement_v1",
        split_coupling_owner_threshold_quantile=float(args.split_coupling_owner_threshold_quantile),
        split_coupling_background_events_per_step=0,
        topology_coupling_mode="permeability_v1",
        topology_owner_boundary_permeability=float(args.topology_permeability),
        topology_split_boundary_permeability=float(args.topology_permeability),
        topology_coarse_fine_permeability=1.0,
        topology_readback_mode="tension_v1",
        topology_readback_tension_weight=float(args.topology_readback_tension_weight),
        topology_metric_mode="tension_tensor_v1",
        topology_metric_tensor_weight=float(args.topology_metric_tensor_weight),
        snapshot_interval=max(1, int(args.snapshot_interval)),
    )
    start = time.perf_counter()
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    elapsed = time.perf_counter() - start
    support = helper.row_support_ecology(output_dir, row_id, int(args.eval_n))
    return {
        "row_id": row_id,
        "branch": row_id,
        "branch_family": branch_family,
        "source_fixture_seed": int(source_seed),
        "source_fixture_label": variant_params(int(source_seed))["label"],
        "horizon_steps": int(horizon),
        "n": n,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "elapsed_seconds": elapsed,
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "support": support,
    }


def run_row_task(task: dict[str, Any]) -> tuple[int, str, dict[str, Any]]:
    helper = load_step24b()
    sim = helper.load_sim_v8()
    args = argparse.Namespace(**task["args"])
    source_seed = int(task["source_seed"])
    branch_family = str(task["branch_family"])
    horizon = int(task["horizon"])
    field_path = Path(str(task["field_path"]))
    row = run_policy_row(helper, sim, branch_family, source_seed, horizon, args, field_path)
    return source_seed, branch_family, row


def target_specific(row: dict[str, Any]) -> bool:
    return (
        row["target_minus_max_null_flux"] > 0.01
        and row["target_minus_max_null_active"] > 0.0
        and row["target_minus_max_null_refined"] > 0.05
    )


def topology_active(row: dict[str, Any]) -> bool:
    return (
        row["split_event_count"] >= 1
        and row["topology_boundary_face_count"] > 0
        and row["topology_readback_tension_signal_l1"] > 0.0
        and row["topology_tensor_norm_max"] > 0.0
    )


def classify(
    step24f: Any,
    helper: Any,
    rows: dict[int, dict[str, dict[str, Any]]],
    source_seeds: list[int],
    horizon: int,
    reuse_baseline: bool,
) -> tuple[str, dict[str, Any], str, dict[str, Any]]:
    compact: dict[str, dict[str, dict[str, Any]]] = {}
    comparisons: dict[str, dict[str, float]] = {}
    for seed in source_seeds:
        seed_key = str(int(seed))
        compact[seed_key] = {}
        for branch in BRANCHES:
            item = step24f.compact_row(rows[int(seed)][branch])
            item["source_fixture_seed"] = int(seed)
            item["source_fixture_label"] = rows[int(seed)][branch].get("source_fixture_label", variant_params(int(seed))["label"])
            item["target_specific_full_gate"] = target_specific(item)
            item["topology_active"] = topology_active(item)
            compact[seed_key][branch] = item
        try:
            comparisons[seed_key] = helper.compare_masks(rows[int(seed)]["adaptive_policy"], rows[int(seed)]["fixed256_policy"])
        except Exception as exc:  # pragma: no cover - diagnostic payload only
            comparisons[seed_key] = {"error": str(exc)}

    fresh_seeds = [int(seed) for seed in source_seeds if int(seed) != 2701 or not reuse_baseline]
    all_complete = all(int(seed) in rows and all(branch in rows[int(seed)] for branch in BRANCHES) for seed in source_seeds)
    all_clean = all(step24f.branch_clean(rows[int(seed)][branch]) for seed in source_seeds for branch in BRANCHES)
    all_topology_active = all(compact[str(int(seed))][branch]["topology_active"] for seed in source_seeds for branch in BRANCHES)
    adaptive_pass = {
        str(int(seed)): bool(compact[str(int(seed))]["adaptive_policy"]["target_specific_full_gate"])
        for seed in source_seeds
    }
    fixed256_pass = {
        str(int(seed)): bool(compact[str(int(seed))]["fixed256_policy"]["target_specific_full_gate"])
        for seed in source_seeds
    }
    fresh_adaptive_pass = [seed for seed in fresh_seeds if adaptive_pass[str(seed)]]
    fresh_fixed_pass = [seed for seed in fresh_seeds if fixed256_pass[str(seed)]]
    baseline_pass = adaptive_pass.get("2701", False)
    any_fixed_pass = any(fixed256_pass.values())
    all_fresh_adaptive_pass = bool(fresh_seeds) and len(fresh_adaptive_pass) == len(fresh_seeds)
    any_fresh_adaptive_pass = bool(fresh_adaptive_pass)
    all_fresh_fixed_fail = bool(fresh_seeds) and not fresh_fixed_pass

    if not all_complete:
        classification = "step24g_source_fixture_replication_matrix_incomplete"
        interpretation = "At least one adaptive/fixed256 source-fixture row is missing."
    elif not all_clean:
        classification = "step24g_source_fixture_replication_invalid_mass_or_limiter"
        interpretation = "At least one replication row failed the clean Q_E/limiter gate."
    elif any_fixed_pass:
        classification = "step24g_carrier_relation_not_adaptive_specific_under_source_replication"
        interpretation = (
            "At least one fixed256 policy control expresses the full target-specific gate, so the late relation is not "
            "isolated to adaptive support capacity under this replication packet."
        )
    elif all_topology_active and baseline_pass and all_fresh_adaptive_pass and all_fresh_fixed_fail:
        classification = "step24g_adaptive_policy_carrier_relation_replicates_across_source_fixtures_candidate"
        interpretation = (
            "The adaptive-policy branch reproduces the full late target-specific carrier relation across all fresh "
            "source fixtures, while fixed256 policy controls do not. This strengthens 24F from single-fixture candidate "
            "to source-fixture replication candidate."
        )
    elif all_topology_active and baseline_pass and any_fresh_adaptive_pass and all_fresh_fixed_fail:
        classification = "step24g_adaptive_policy_carrier_relation_partial_source_fixture_replication"
        interpretation = (
            "The baseline adaptive-policy result is reproduced in at least one fresh source fixture, but not all. The "
            "relation is source-fixture-sensitive rather than broadly replicated."
        )
    elif baseline_pass and not any_fresh_adaptive_pass:
        classification = "step24g_24f_candidate_not_source_fixture_replicated"
        interpretation = (
            "The baseline adaptive-policy result did not reproduce in the fresh source fixtures. Treat 24F as fixture-local "
            "until a broader generator condition is identified."
        )
    else:
        classification = "step24g_no_adaptive_policy_carrier_relation_under_source_replication"
        interpretation = "The adaptive-policy branch does not express the late target-specific carrier relation here."

    checks = {
        "horizon": int(horizon),
        "reuse_baseline": bool(reuse_baseline),
        "complete_matrix": all_complete,
        "all_rows_clean": all_clean,
        "all_topology_active": all_topology_active,
        "source_seeds": [int(seed) for seed in source_seeds],
        "fresh_source_seeds": fresh_seeds,
        "adaptive_policy_target_specific": adaptive_pass,
        "fixed256_policy_target_specific": fixed256_pass,
        "baseline_adaptive_policy_pass": baseline_pass,
        "fresh_adaptive_policy_pass_count": len(fresh_adaptive_pass),
        "fresh_adaptive_policy_total": len(fresh_seeds),
        "fresh_fixed256_policy_pass_count": len(fresh_fixed_pass),
        "all_fresh_adaptive_policy_pass": all_fresh_adaptive_pass,
        "all_fresh_fixed256_policy_fail": all_fresh_fixed_fail,
    }
    derived = {
        "compact_rows": compact,
        "adaptive_vs_fixed256_mask_comparisons": comparisons,
    }
    return classification, checks, interpretation, derived


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 24G - Adaptive-Policy Source-Fixture Replication",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        summary["interpretation"],
        "```",
        "",
        "Checks:",
        "",
        "```json",
        json.dumps(summary["checks"], indent=2, sort_keys=True),
        "```",
        "",
        "Compact rows:",
        "",
        "```json",
        json.dumps(summary["compact_rows"], indent=2, sort_keys=True),
        "```",
        "",
        "Adaptive vs fixed256 mask comparisons:",
        "",
        "```json",
        json.dumps(summary["adaptive_vs_fixed256_mask_comparisons"], indent=2, sort_keys=True),
        "```",
        "",
        "Claim ceiling:",
        "",
        "```text",
        summary["claim_ceiling"],
        "```",
        "",
        "Next step:",
        "",
        "```text",
        summary["next_step"],
        "```",
        "",
    ]
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-n", type=int, default=128)
    parser.add_argument("--fine-n", type=int, default=256)
    parser.add_argument("--eval-n", type=int, default=256)
    parser.add_argument("--horizon", type=int, default=48)
    parser.add_argument("--source-seeds", type=int, nargs="+", default=[2701, 2711, 2712])
    parser.add_argument("--dt", type=float, default=0.0015)
    parser.add_argument("--core-mobility", type=float, default=0.20)
    parser.add_argument("--refinement-threshold-quantile", type=float, default=0.995)
    parser.add_argument("--refinement-max-events-per-step", type=int, default=64)
    parser.add_argument("--snapshot-interval", type=int, default=8)
    parser.add_argument("--split-start-step", type=int, default=4)
    parser.add_argument("--split-support-quantile", type=float, default=0.65)
    parser.add_argument("--split-min-leaf-count", type=int, default=8)
    parser.add_argument("--split-coupling-owner-threshold-quantile", type=float, default=0.0)
    parser.add_argument("--topology-permeability", type=float, default=0.25)
    parser.add_argument("--topology-readback-tension-weight", type=float, default=50.0)
    parser.add_argument("--topology-metric-tensor-weight", type=float, default=0.01)
    parser.add_argument("--max-workers", type=int, default=8)
    parser.add_argument("--no-reuse-baseline", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    source_seeds = sorted({int(seed) for seed in args.source_seeds})
    reuse_baseline = not args.no_reuse_baseline

    helper = load_step24b()
    step24f = load_step24f()
    field_paths, source_params = build_variant_source_fields(int(args.base_n), int(args.fine_n), source_seeds)

    rows: dict[int, dict[str, dict[str, Any]]] = {seed: {} for seed in source_seeds}
    if reuse_baseline and 2701 in rows:
        for branch in BRANCHES:
            baseline = copied_baseline_row(branch, int(args.horizon))
            if baseline is not None:
                rows[2701][branch] = baseline

    arg_payload = vars(args).copy()
    tasks: list[dict[str, Any]] = []
    for seed in source_seeds:
        for branch, branch_spec in BRANCHES.items():
            if branch in rows[seed]:
                continue
            n = int(args.base_n if branch_spec["n_key"] == "base" else args.fine_n)
            tasks.append(
                {
                    "source_seed": int(seed),
                    "branch_family": branch,
                    "horizon": int(args.horizon),
                    "field_path": str(field_paths[int(seed)][n]),
                    "args": arg_payload,
                }
            )

    worker_count = max(1, min(int(args.max_workers), len(tasks))) if tasks else 1
    if tasks:
        if worker_count == 1:
            for task in tasks:
                seed, branch, row = run_row_task(task)
                rows[seed][branch] = row
        else:
            with ProcessPoolExecutor(max_workers=worker_count) as executor:
                futures = [executor.submit(run_row_task, task) for task in tasks]
                for future in as_completed(futures):
                    seed, branch, row = future.result()
                    rows[seed][branch] = row

    classification, checks, interpretation, derived = classify(
        step24f,
        helper,
        rows,
        source_seeds,
        int(args.horizon),
        reuse_baseline,
    )
    summary = {
        "schema_id": "p31_step24g_adaptive_policy_source_fixture_replication_v1",
        "classification": classification,
        "artifact": str(OUT.relative_to(ROOT)),
        "script": "experiments/scripts/p31_run_step24g_adaptive_policy_source_fixture_replication.py",
        "simulator": "simulations/active/simulation-voxel-v8.py",
        "design_contract": {
            "question": (
                "Does the adaptive-policy carrier-relation candidate from 24F replicate across fresh source fixtures "
                "while the strongest fixed-resolution policy control remains negative?"
            ),
            "method": (
                "late-horizon source-fixture replication only; winning adaptive_policy branch versus fixed256_policy; "
                "no geometry or gain search"
            ),
            "horizon": int(args.horizon),
            "source_seeds": source_seeds,
            "branches": BRANCHES,
            "reuse_baseline_from_step24f": reuse_baseline,
            "task_count_run": len(tasks),
            "max_workers": int(args.max_workers),
            "source_variant_contract": (
                "Seed 2701 is the exact 24F baseline. Other source seeds make small deterministic center/amplitude/sigma "
                "jitter variants of the same target/active-null support-ecology class."
            ),
        },
        "source_fixture_parameters": source_params,
        "checks": checks,
        "interpretation": interpretation,
        "compact_rows": derived["compact_rows"],
        "adaptive_vs_fixed256_mask_comparisons": derived["adaptive_vs_fixed256_mask_comparisons"],
        "rows": {
            str(seed): {branch: rows[seed][branch] for branch in BRANCHES}
            for seed in source_seeds
        },
        "claim_ceiling": (
            "CPU/reference v8 source-fixture replication evidence only. Supports, weakens, or rejects the 24F adaptive "
            "support-capacity plus declared-policy carrier-relation candidate. Does not prove fixed-dx material limitation "
            "broadly, native topology memory, abundance, reproduction, identity, or experience."
        ),
        "next_step": (
            "If 24G replicates, run a second-fixture or no-policy/fixed128 expansion only if the claim needs broadening. "
            "If it is partial or fails, classify the missing generator condition before further CUDA/CPU panels."
        ),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
