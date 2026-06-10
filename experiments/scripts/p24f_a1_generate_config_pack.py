#!/usr/bin/env python3
"""Generate 24F-A1 prepare/executehash template config pack + condition manifest."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "experiments" / "configs"


@dataclass(frozen=True)
class LandscapeSpec:
    landscape_id: str
    family_class: str
    cell: str
    init_field: str
    packet_id: str
    role: str


LANDSCAPES = [
    LandscapeSpec(
        landscape_id="l1_cell1_baseline",
        family_class="cell1_baseline",
        cell="cell1",
        init_field="outputs/landscapes/cell-1-nx512/init_field.npz",
        packet_id="fs0p00-tb0p50-ss0p08-sl0p35::cell1",
        role="baseline_control",
    ),
    LandscapeSpec(
        landscape_id="l2_s6_canonical",
        family_class="s6_canonical_periodic",
        cell="cell4",
        init_field="outputs/landscapes/s6-periodic-seam-ring-nx512/init_field.npz",
        packet_id="fs0p10-tb0p50-ss0p08-sl0p50::cell4",
        role="canonical_periodic",
    ),
    LandscapeSpec(
        landscape_id="l3_iii1_bridge",
        family_class="s6_bridge_enhanced",
        cell="cell4",
        init_field="outputs/landscapes/cell-4-s6-periodic-seam-ring-nx512/init_field.npz",
        packet_id="fs0p10-tb0p50-ss0p08-sl0p50::cell4",
        role="bridge_enhanced_periodic",
    ),
    LandscapeSpec(
        landscape_id="l4_z2c_negative",
        family_class="s6_negative_conversion_control",
        cell="cell4",
        init_field="outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062-nx512/init_field.npz",
        packet_id="fs0p10-tb0p50-ss0p08-sl0p50::cell4",
        role="negative_conversion_control",
    ),
]

DOMAIN_ADAPT_INTERVALS = [3, 10, 25, 50]
SLOPES = [0.20, 0.35, 0.50]
RERUNS = [1, 2]


def _slug_slope(slope: float) -> str:
    return f"s{int(round(slope * 100)):03d}"


def _slug_interval(interval: int) -> str:
    return f"da{interval:02d}"


def _case_name(prefix: str, landscape_id: str, interval: int, slope: float, rerun: int) -> str:
    return f"{prefix}_{landscape_id}_{_slug_interval(interval)}_{_slug_slope(slope)}_r{rerun}_700"


def _phase(prefix: str, interval: int) -> str:
    return f"appendix_je_j7_24f_a1_{prefix}_{_slug_interval(interval)}"


def _config_id(prefix: str, interval: int) -> str:
    return f"p24f_a1_{prefix}_{_slug_interval(interval)}_v1"


def _build_cases(*, interval: int, split_mode: str, include_expected_hash: bool) -> list[dict]:
    out: list[dict] = []
    for landscape in LANDSCAPES:
        for slope in SLOPES:
            for rerun in RERUNS:
                name_prefix = "prepare" if split_mode == "split_execution_prepare_only" else "execute"
                row = {
                    "name": _case_name(name_prefix, landscape.landscape_id, interval, slope, rerun),
                    "cell": landscape.cell,
                    "packet_id": landscape.packet_id,
                    "init_field": landscape.init_field,
                    "spark_threshold_closure_slope": round(float(slope), 2),
                    "split_mode": split_mode,
                    "regime_label": "routeb_legible_split_support",
                    "validation_path": "authoritative_acceptance",
                }
                if include_expected_hash:
                    row["expected_hash"] = ""
                out.append(row)
    return out


def _prepare_config(interval: int) -> dict:
    return {
        "schema_id": "p22_j7_custom_family_case_config_v1",
        "config_id": _config_id("prepare", interval),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": _phase("prepare", interval),
        },
        "cases": _build_cases(interval=interval, split_mode="split_execution_prepare_only", include_expected_hash=False),
    }


def _executehash_template_config(interval: int) -> dict:
    return {
        "schema_id": "p22_j7_custom_family_case_config_v1",
        "config_id": _config_id("executehash_template", interval),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": _phase("executehash_template", interval),
        },
        "cases": _build_cases(interval=interval, split_mode="execute_split", include_expected_hash=True),
    }


def _condition_manifest() -> dict:
    conditions: list[dict] = []
    for interval in DOMAIN_ADAPT_INTERVALS:
        for landscape in LANDSCAPES:
            for slope in SLOPES:
                condition_id = f"{landscape.landscape_id}__{_slug_interval(interval)}__{_slug_slope(slope)}"
                lanes = []
                for rerun in RERUNS:
                    lanes.append(
                        {
                            "rerun_id": f"r{rerun}",
                            "prepare_case_name": _case_name("prepare", landscape.landscape_id, interval, slope, rerun),
                            "execute_case_name": _case_name("execute", landscape.landscape_id, interval, slope, rerun),
                        }
                    )
                conditions.append(
                    {
                        "condition_id": condition_id,
                        "landscape_id": landscape.landscape_id,
                        "landscape_role": landscape.role,
                        "family_class": landscape.family_class,
                        "cell": landscape.cell,
                        "packet_id": landscape.packet_id,
                        "init_field": landscape.init_field,
                        "domain_adapt_interval": interval,
                        "spark_threshold_closure_slope": round(float(slope), 2),
                        "lane_count": len(lanes),
                        "lanes": lanes,
                        "recommended_prepare_out_root": (
                            f"outputs/p22/S24f-a1-{_slug_interval(interval)}-prepare-1000steps-<YYYY-MM-DD>-r1"
                        ),
                        "recommended_executehash_out_root": (
                            f"outputs/p22/S24f-a1-{_slug_interval(interval)}-executehash-1000steps-<YYYY-MM-DD>-r1"
                        ),
                        "gate_status": {
                            "A1-G0": "pending",
                            "A1-G1": "pending",
                            "A1-G2": "pending",
                        },
                    }
                )
    return {
        "schema_id": "p24f_a1_condition_manifest_v1",
        "batch_id": "24f_a1_envelope_split_sensitivity_v1",
        "ordering_policy_id": "p24f_a1_order_interval_landscape_slope_rerun_v1",
        "domain_adapt_intervals": DOMAIN_ADAPT_INTERVALS,
        "spark_threshold_closure_slope_values": SLOPES,
        "reruns_per_condition": len(RERUNS),
        "condition_count": len(DOMAIN_ADAPT_INTERVALS) * len(LANDSCAPES) * len(SLOPES),
        "lane_count": len(DOMAIN_ADAPT_INTERVALS) * len(LANDSCAPES) * len(SLOPES) * len(RERUNS),
        "conditions": conditions,
    }


def _pack_index(generated_paths: list[Path]) -> dict:
    rel = [str(p.relative_to(ROOT).as_posix()) for p in generated_paths]
    return {
        "schema_id": "p24f_a1_config_pack_index_v1",
        "batch_id": "24f_a1_envelope_split_sensitivity_v1",
        "generated_files": rel,
    }


def _source_sweep_plan() -> dict:
    per_interval = []
    for interval in DOMAIN_ADAPT_INTERVALS:
        slug = _slug_interval(interval)
        prepare_cfg = f"experiments/configs/p24f_a1_prepare_{slug}_v1.json"
        execute_template_cfg = f"experiments/configs/p24f_a1_executehash_template_{slug}_v1.json"
        execute_out_cfg = f"experiments/configs/p24f_a1_executehash_{slug}_v1.json"
        prepare_root = f"outputs/p22/S24f-a1-{slug}-prepare-1000steps-<YYYY-MM-DD>-r1"
        execute_root = f"outputs/p22/S24f-a1-{slug}-executehash-1000steps-<YYYY-MM-DD>-r1"
        hash_map = f"{prepare_root}/reports/p24f_a1_prepare_hash_map_{slug}_v1.json"
        per_interval.append(
            {
                "domain_adapt_interval": interval,
                "prepare_config_path": prepare_cfg,
                "executehash_template_config_path": execute_template_cfg,
                "executehash_config_path": execute_out_cfg,
                "recommended_prepare_out_root": prepare_root,
                "recommended_executehash_out_root": execute_root,
                "recommended_prepare_hash_map_path": hash_map,
                "prepare_command_template": (
                    "./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py "
                    f"--out-root {prepare_root} "
                    f"--case-config-path {prepare_cfg} "
                    "--cuda-devices 0,1,2,3 "
                    "--headless-steps 1000 "
                    f"--domain-adapt-interval {interval} "
                    "--no-video --allow-overwrite"
                ),
                "build_executehash_command_template": (
                    "./venv/bin/python experiments/scripts/p24f_a1_build_executehash_pack.py "
                    f"--prepare-root {prepare_root} "
                    f"--execute-template-config {execute_template_cfg} "
                    f"--out-execute-config {execute_out_cfg} "
                    f"--out-hash-map {hash_map}"
                ),
                "executehash_command_template": (
                    "./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py "
                    f"--out-root {execute_root} "
                    f"--case-config-path {execute_out_cfg} "
                    "--cuda-devices 0,1,2,3 "
                    "--headless-steps 1000 "
                    f"--domain-adapt-interval {interval} "
                    "--no-video --allow-overwrite"
                ),
            }
        )
    return {
        "schema_id": "p24f_a1_source_sweep_plan_v1",
        "batch_id": "24f_a1_envelope_split_sensitivity_v1",
        "execution_constraints": {
            "outside_sandbox_required": True,
            "cuda_devices": "0,1,2,3",
            "headless_steps": 1000,
            "no_video": True,
        },
        "interval_runs": per_interval,
    }


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def main() -> None:
    generated: list[Path] = []

    for interval in DOMAIN_ADAPT_INTERVALS:
        p_path = CONFIG_DIR / f"p24f_a1_prepare_{_slug_interval(interval)}_v1.json"
        e_path = CONFIG_DIR / f"p24f_a1_executehash_template_{_slug_interval(interval)}_v1.json"
        _write_json(p_path, _prepare_config(interval))
        _write_json(e_path, _executehash_template_config(interval))
        generated.extend([p_path, e_path])

    manifest_path = CONFIG_DIR / "p24f_a1_condition_manifest_v1.json"
    _write_json(manifest_path, _condition_manifest())
    generated.append(manifest_path)

    plan_path = CONFIG_DIR / "p24f_a1_source_sweep_plan_v1.json"
    _write_json(plan_path, _source_sweep_plan())
    generated.append(plan_path)

    index_path = CONFIG_DIR / "p24f_a1_config_pack_index_v1.json"
    _write_json(index_path, _pack_index(generated))
    generated.append(index_path)

    print(f"generated_files={len(generated)}")
    for path in generated:
        print(path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
