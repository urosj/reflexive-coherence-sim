#!/usr/bin/env python3
"""Generate 24F-A2 prepare/executehash template config pack + condition manifest."""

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


@dataclass(frozen=True)
class AnchorSpec:
    anchor_id: str
    domain_adapt_interval: int
    spark_threshold_closure_slope: float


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

ANCHORS = [
    AnchorSpec(anchor_id="anchora", domain_adapt_interval=25, spark_threshold_closure_slope=0.35),
    AnchorSpec(anchor_id="anchorb", domain_adapt_interval=10, spark_threshold_closure_slope=0.50),
    AnchorSpec(anchor_id="anchorc", domain_adapt_interval=50, spark_threshold_closure_slope=0.35),
]

XI_SCALES = [0.4, 0.7, 1.0]
ZETA_SCALES = [1.0, 1.5, 2.0]
RERUNS = [1, 2]


def _slug_slope(slope: float) -> str:
    return f"s{int(round(slope * 100)):03d}"


def _slug_interval(interval: int) -> str:
    return f"da{interval:02d}"


def _slug_scale(prefix: str, value: float) -> str:
    return f"{prefix}{int(round(value * 100)):03d}"


def _cell_slug(xi_scale: float, zeta_scale: float, anchor_id: str) -> str:
    return f"{anchor_id}_{_slug_scale('xi', xi_scale)}_{_slug_scale('z', zeta_scale)}"


def _phase(prefix: str, xi_scale: float, zeta_scale: float, anchor_id: str) -> str:
    return f"appendix_je_j7_24f_a2_{prefix}_{_cell_slug(xi_scale, zeta_scale, anchor_id)}"


def _config_id(prefix: str, xi_scale: float, zeta_scale: float, anchor_id: str) -> str:
    return f"p24f_a2_{prefix}_{_cell_slug(xi_scale, zeta_scale, anchor_id)}_v1"


def _case_name(prefix: str, landscape_id: str, anchor: AnchorSpec, xi_scale: float, zeta_scale: float, rerun: int) -> str:
    return (
        f"{prefix}_{landscape_id}_{anchor.anchor_id}_{_slug_interval(anchor.domain_adapt_interval)}_"
        f"{_slug_slope(anchor.spark_threshold_closure_slope)}_{_slug_scale('xi', xi_scale)}_"
        f"{_slug_scale('z', zeta_scale)}_r{rerun}_700"
    )


def _build_cases(*, anchor: AnchorSpec, xi_scale: float, zeta_scale: float, split_mode: str, include_expected_hash: bool) -> list[dict]:
    out: list[dict] = []
    for landscape in LANDSCAPES:
        for rerun in RERUNS:
            name_prefix = "prepare" if split_mode == "split_execution_prepare_only" else "execute"
            row = {
                "name": _case_name(name_prefix, landscape.landscape_id, anchor, xi_scale, zeta_scale, rerun),
                "cell": landscape.cell,
                "packet_id": landscape.packet_id,
                "init_field": landscape.init_field,
                "spark_threshold_closure_slope": round(float(anchor.spark_threshold_closure_slope), 2),
                "split_mode": split_mode,
                "regime_label": "routeb_legible_split_support",
                "validation_path": "authoritative_acceptance",
            }
            if include_expected_hash:
                row["expected_hash"] = ""
            out.append(row)
    return out


def _prepare_config(anchor: AnchorSpec, xi_scale: float, zeta_scale: float) -> dict:
    return {
        "schema_id": "p22_j7_custom_family_case_config_v1",
        "config_id": _config_id("prepare", xi_scale, zeta_scale, anchor.anchor_id),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": _phase("prepare", xi_scale, zeta_scale, anchor.anchor_id),
            "a2_anchor_id": anchor.anchor_id,
            "a2_domain_adapt_interval": int(anchor.domain_adapt_interval),
            "a2_spark_threshold_closure_slope": float(anchor.spark_threshold_closure_slope),
            "a2_xi_scale": float(xi_scale),
            "a2_zeta_scale": float(zeta_scale),
        },
        "cases": _build_cases(
            anchor=anchor,
            xi_scale=xi_scale,
            zeta_scale=zeta_scale,
            split_mode="split_execution_prepare_only",
            include_expected_hash=False,
        ),
    }


def _executehash_template_config(anchor: AnchorSpec, xi_scale: float, zeta_scale: float) -> dict:
    return {
        "schema_id": "p22_j7_custom_family_case_config_v1",
        "config_id": _config_id("executehash_template", xi_scale, zeta_scale, anchor.anchor_id),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": _phase("executehash_template", xi_scale, zeta_scale, anchor.anchor_id),
            "a2_anchor_id": anchor.anchor_id,
            "a2_domain_adapt_interval": int(anchor.domain_adapt_interval),
            "a2_spark_threshold_closure_slope": float(anchor.spark_threshold_closure_slope),
            "a2_xi_scale": float(xi_scale),
            "a2_zeta_scale": float(zeta_scale),
        },
        "cases": _build_cases(
            anchor=anchor,
            xi_scale=xi_scale,
            zeta_scale=zeta_scale,
            split_mode="execute_split",
            include_expected_hash=True,
        ),
    }


def _condition_manifest() -> dict:
    conditions: list[dict] = []
    for xi_scale in XI_SCALES:
        for zeta_scale in ZETA_SCALES:
            for anchor in ANCHORS:
                for landscape in LANDSCAPES:
                    condition_id = (
                        f"{landscape.landscape_id}__{anchor.anchor_id}__"
                        f"{_slug_scale('xi', xi_scale)}__{_slug_scale('z', zeta_scale)}"
                    )
                    lanes = []
                    for rerun in RERUNS:
                        lanes.append(
                            {
                                "rerun_id": f"r{rerun}",
                                "prepare_case_name": _case_name(
                                    "prepare", landscape.landscape_id, anchor, xi_scale, zeta_scale, rerun
                                ),
                                "execute_case_name": _case_name(
                                    "execute", landscape.landscape_id, anchor, xi_scale, zeta_scale, rerun
                                ),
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
                            "domain_adapt_interval": int(anchor.domain_adapt_interval),
                            "spark_threshold_closure_slope": float(anchor.spark_threshold_closure_slope),
                            "anchor_id": anchor.anchor_id,
                            "xi_scale": float(xi_scale),
                            "zeta_scale": float(zeta_scale),
                            "lane_count": len(lanes),
                            "lanes": lanes,
                            "recommended_prepare_out_root": (
                                "outputs/p22/"
                                f"S24f-a2-prepare-{_cell_slug(xi_scale, zeta_scale, anchor.anchor_id)}-1000steps-<YYYY-MM-DD>-r1"
                            ),
                            "recommended_executehash_out_root": (
                                "outputs/p22/"
                                f"S24f-a2-execute-{_cell_slug(xi_scale, zeta_scale, anchor.anchor_id)}-1000steps-<YYYY-MM-DD>-r1"
                            ),
                            "gate_status": {
                                "A2-G0": "pending",
                                "A2-G1": "pending",
                                "A2-G2": "pending",
                            },
                        }
                    )
    return {
        "schema_id": "p24f_a2_condition_manifest_v1",
        "batch_id": "24f_a2_xi_zeta_response_class_sensitivity_v1",
        "ordering_policy_id": "p24f_a2_order_coupling_anchor_landscape_rerun_v1",
        "xi_scales": XI_SCALES,
        "zeta_scales": ZETA_SCALES,
        "anchors": [
            {
                "anchor_id": a.anchor_id,
                "domain_adapt_interval": int(a.domain_adapt_interval),
                "spark_threshold_closure_slope": float(a.spark_threshold_closure_slope),
            }
            for a in ANCHORS
        ],
        "reruns_per_condition": len(RERUNS),
        "condition_count": len(XI_SCALES) * len(ZETA_SCALES) * len(ANCHORS) * len(LANDSCAPES),
        "lane_count": len(XI_SCALES) * len(ZETA_SCALES) * len(ANCHORS) * len(LANDSCAPES) * len(RERUNS),
        "conditions": conditions,
    }


def _source_sweep_plan() -> dict:
    run_cells: list[dict] = []
    for xi_scale in XI_SCALES:
        for zeta_scale in ZETA_SCALES:
            for anchor in ANCHORS:
                cell_slug = _cell_slug(xi_scale, zeta_scale, anchor.anchor_id)
                prepare_cfg = f"experiments/configs/p24f_a2_prepare_{cell_slug}_v1.json"
                execute_template_cfg = f"experiments/configs/p24f_a2_executehash_template_{cell_slug}_v1.json"
                execute_out_cfg = f"experiments/configs/p24f_a2_execute_{cell_slug}_v1.json"
                prepare_root = f"outputs/p22/S24f-a2-prepare-{cell_slug}-1000steps-<YYYY-MM-DD>-r1"
                execute_root = f"outputs/p22/S24f-a2-execute-{cell_slug}-1000steps-<YYYY-MM-DD>-r1"
                hash_map = f"{prepare_root}/reports/p24f_a2_prepare_hash_map_{cell_slug}_v1.json"
                run_cells.append(
                    {
                        "cell_slug": cell_slug,
                        "anchor_id": anchor.anchor_id,
                        "domain_adapt_interval": int(anchor.domain_adapt_interval),
                        "spark_threshold_closure_slope": float(anchor.spark_threshold_closure_slope),
                        "xi_scale": float(xi_scale),
                        "zeta_scale": float(zeta_scale),
                        "prepare_config_path": prepare_cfg,
                        "executehash_template_config_path": execute_template_cfg,
                        "executehash_config_path": execute_out_cfg,
                        "recommended_prepare_out_root": prepare_root,
                        "recommended_executehash_out_root": execute_root,
                        "recommended_prepare_hash_map_path": hash_map,
                        "prepare_command_template": (
                            f"RC_CORE_XI_SCALE={xi_scale:.3f} RC_CORE_ZETA_SCALE={zeta_scale:.3f} RC_READBACK_BETA_RB=1.0 "
                            "./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py "
                            f"--out-root {prepare_root} "
                            f"--case-config-path {prepare_cfg} "
                            "--cuda-devices 0,1,2,3 "
                            "--headless-steps 1000 "
                            f"--domain-adapt-interval {int(anchor.domain_adapt_interval)} "
                            "--no-video --allow-overwrite"
                        ),
                        "build_executehash_command_template": (
                            "./venv/bin/python experiments/scripts/p24f_a2_build_executehash_pack.py "
                            f"--prepare-root {prepare_root} "
                            f"--execute-template-config {execute_template_cfg} "
                            f"--out-execute-config {execute_out_cfg} "
                            f"--out-hash-map {hash_map}"
                        ),
                        "executehash_command_template": (
                            f"RC_CORE_XI_SCALE={xi_scale:.3f} RC_CORE_ZETA_SCALE={zeta_scale:.3f} RC_READBACK_BETA_RB=1.0 "
                            "./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py "
                            f"--out-root {execute_root} "
                            f"--case-config-path {execute_out_cfg} "
                            "--cuda-devices 0,1,2,3 "
                            "--headless-steps 1000 "
                            f"--domain-adapt-interval {int(anchor.domain_adapt_interval)} "
                            "--no-video --allow-overwrite"
                        ),
                    }
                )
    return {
        "schema_id": "p24f_a2_source_sweep_plan_v1",
        "batch_id": "24f_a2_xi_zeta_response_class_sensitivity_v1",
        "execution_constraints": {
            "outside_sandbox_required": True,
            "cuda_devices": "0,1,2,3",
            "one_task_per_gpu": True,
            "headless_steps": 1000,
            "no_video": True,
            "readback_beta_rb": 1.0,
        },
        "run_cells": run_cells,
    }


def _pack_index(generated_paths: list[Path]) -> dict:
    rel = [str(p.relative_to(ROOT).as_posix()) for p in generated_paths]
    return {
        "schema_id": "p24f_a2_config_pack_index_v1",
        "batch_id": "24f_a2_xi_zeta_response_class_sensitivity_v1",
        "generated_files": rel,
    }


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def main() -> None:
    generated: list[Path] = []

    for xi_scale in XI_SCALES:
        for zeta_scale in ZETA_SCALES:
            for anchor in ANCHORS:
                slug = _cell_slug(xi_scale, zeta_scale, anchor.anchor_id)
                p_path = CONFIG_DIR / f"p24f_a2_prepare_{slug}_v1.json"
                e_path = CONFIG_DIR / f"p24f_a2_executehash_template_{slug}_v1.json"
                _write_json(p_path, _prepare_config(anchor, xi_scale, zeta_scale))
                _write_json(e_path, _executehash_template_config(anchor, xi_scale, zeta_scale))
                generated.extend([p_path, e_path])

    manifest_path = CONFIG_DIR / "p24f_a2_condition_manifest_v1.json"
    _write_json(manifest_path, _condition_manifest())
    generated.append(manifest_path)

    plan_path = CONFIG_DIR / "p24f_a2_source_sweep_plan_v1.json"
    _write_json(plan_path, _source_sweep_plan())
    generated.append(plan_path)

    index_path = CONFIG_DIR / "p24f_a2_config_pack_index_v1.json"
    _write_json(index_path, _pack_index(generated))
    generated.append(index_path)

    print(f"generated_files={len(generated)}")
    print(f"index={index_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
