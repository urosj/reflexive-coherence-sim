#!/usr/bin/env python3
"""Generate 24F-C domain-policy sensitivity config pack + manifests.

24F-C grid:
- policy cells: 4
- anchors: 3
- families: 4
- reruns: 2

Totals:
- prepare lanes: 48
- execute lanes pre-hash: 96
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "experiments" / "configs"


@dataclass(frozen=True)
class LandscapeSpec:
    landscape_id: str
    family_label: str
    cell: str
    init_field: str
    packet_id: str
    role: str


@dataclass(frozen=True)
class AnchorSpec:
    anchor_id: str
    domain_adapt_interval: int
    spark_threshold_closure_slope: float


@dataclass(frozen=True)
class PolicyCell:
    policy_cell_id: str
    domain_mode: str
    domain_adapt_strength: float
    notes: str


LANDSCAPES = [
    LandscapeSpec(
        landscape_id="l1_cell1_baseline",
        family_label="cell1",
        cell="cell1",
        init_field="outputs/landscapes/cell-1-nx512/init_field.npz",
        packet_id="fs0p00-tb0p50-ss0p08-sl0p35::cell1",
        role="baseline_control",
    ),
    LandscapeSpec(
        landscape_id="l2_s6_canonical",
        family_label="s6",
        cell="cell4",
        init_field="outputs/landscapes/s6-periodic-seam-ring-nx512/init_field.npz",
        packet_id="fs0p10-tb0p50-ss0p08-sl0p50::cell4",
        role="canonical_periodic",
    ),
    LandscapeSpec(
        landscape_id="l3_iii1_bridge",
        family_label="iii1",
        cell="cell4",
        init_field="outputs/landscapes/cell-4-s6-periodic-seam-ring-nx512/init_field.npz",
        packet_id="fs0p10-tb0p50-ss0p08-sl0p50::cell4",
        role="bridge_enhanced_periodic",
    ),
    LandscapeSpec(
        landscape_id="l4_z2c_negative",
        family_label="z2c",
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

POLICY_CELLS = [
    PolicyCell(policy_cell_id="pc1_adapt015", domain_mode="adaptive", domain_adapt_strength=0.15, notes="low adaptive strength"),
    PolicyCell(policy_cell_id="pc2_adapt030", domain_mode="adaptive", domain_adapt_strength=0.30, notes="A1-equivalent baseline"),
    PolicyCell(policy_cell_id="pc3_adapt045", domain_mode="adaptive", domain_adapt_strength=0.45, notes="high adaptive strength"),
    PolicyCell(policy_cell_id="pc4_fixed000", domain_mode="fixed", domain_adapt_strength=0.00, notes="fixed domain mode"),
]

RERUNS = [1, 2]


def _slug_interval(v: int) -> str:
    return f"da{int(v):02d}"


def _slug_slope(v: float) -> str:
    return f"s{int(round(float(v) * 100)):03d}"


def _cell_slug(policy_cell_id: str, anchor_id: str) -> str:
    return f"{policy_cell_id}_{anchor_id}"


def _case_name(prefix: str, landscape_id: str, anchor: AnchorSpec, policy: PolicyCell, rerun: int) -> str:
    return (
        f"{prefix}_{landscape_id}_{policy.policy_cell_id}_{anchor.anchor_id}_"
        f"{_slug_interval(anchor.domain_adapt_interval)}_{_slug_slope(anchor.spark_threshold_closure_slope)}_r{rerun}_700"
    )


def _build_cases(*, anchor: AnchorSpec, policy: PolicyCell, split_mode: str, include_expected_hash: bool) -> list[dict]:
    out: list[dict] = []
    for landscape in LANDSCAPES:
        for rerun in RERUNS:
            prefix = "prepare" if split_mode == "split_execution_prepare_only" else "execute"
            row = {
                "name": _case_name(prefix, landscape.landscape_id, anchor, policy, rerun),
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


def _prepare_config(anchor: AnchorSpec, policy: PolicyCell) -> dict:
    return {
        "schema_id": "p22_j7_custom_family_case_config_v1",
        "config_id": f"p24f_c_prepare_{_cell_slug(policy.policy_cell_id, anchor.anchor_id)}_v1",
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": f"appendix_je_j7_24f_c_prepare_{_cell_slug(policy.policy_cell_id, anchor.anchor_id)}",
            "batch_id": "24f_c_domain_scale_policy_sensitivity_v1",
            "policy_cell_id": policy.policy_cell_id,
            "domain_mode": policy.domain_mode,
            "domain_adapt_strength": float(policy.domain_adapt_strength),
            "anchor_id": anchor.anchor_id,
            "domain_adapt_interval": int(anchor.domain_adapt_interval),
            "spark_threshold_closure_slope": float(anchor.spark_threshold_closure_slope),
            "frozen_rc_core": {
                "RC_CORE_XI_SCALE": 1.0,
                "RC_CORE_ZETA_SCALE": 1.0,
                "RC_READBACK_BETA_RB": 1.0,
            },
        },
        "cases": _build_cases(
            anchor=anchor,
            policy=policy,
            split_mode="split_execution_prepare_only",
            include_expected_hash=False,
        ),
    }


def _executehash_template_config(anchor: AnchorSpec, policy: PolicyCell) -> dict:
    return {
        "schema_id": "p22_j7_custom_family_case_config_v1",
        "config_id": f"p24f_c_executehash_template_{_cell_slug(policy.policy_cell_id, anchor.anchor_id)}_v1",
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": f"appendix_je_j7_24f_c_executehash_template_{_cell_slug(policy.policy_cell_id, anchor.anchor_id)}",
            "batch_id": "24f_c_domain_scale_policy_sensitivity_v1",
            "policy_cell_id": policy.policy_cell_id,
            "domain_mode": policy.domain_mode,
            "domain_adapt_strength": float(policy.domain_adapt_strength),
            "anchor_id": anchor.anchor_id,
            "domain_adapt_interval": int(anchor.domain_adapt_interval),
            "spark_threshold_closure_slope": float(anchor.spark_threshold_closure_slope),
            "frozen_rc_core": {
                "RC_CORE_XI_SCALE": 1.0,
                "RC_CORE_ZETA_SCALE": 1.0,
                "RC_READBACK_BETA_RB": 1.0,
            },
        },
        "cases": _build_cases(
            anchor=anchor,
            policy=policy,
            split_mode="execute_split",
            include_expected_hash=True,
        ),
    }


def _condition_manifest() -> dict:
    conditions: list[dict] = []
    for policy in POLICY_CELLS:
        for anchor in ANCHORS:
            for landscape in LANDSCAPES:
                lanes = []
                for rerun in RERUNS:
                    lanes.append(
                        {
                            "rerun_id": f"r{rerun}",
                            "prepare_case_name": _case_name("prepare", landscape.landscape_id, anchor, policy, rerun),
                            "execute_case_name": _case_name("execute", landscape.landscape_id, anchor, policy, rerun),
                        }
                    )
                conditions.append(
                    {
                        "condition_id": f"{policy.policy_cell_id}__{anchor.anchor_id}__{landscape.landscape_id}",
                        "policy_cell_id": policy.policy_cell_id,
                        "domain_mode": policy.domain_mode,
                        "domain_adapt_strength": float(policy.domain_adapt_strength),
                        "anchor_id": anchor.anchor_id,
                        "domain_adapt_interval": int(anchor.domain_adapt_interval),
                        "spark_threshold_closure_slope": float(anchor.spark_threshold_closure_slope),
                        "landscape_id": landscape.landscape_id,
                        "family_label": landscape.family_label,
                        "cell": landscape.cell,
                        "packet_id": landscape.packet_id,
                        "init_field": landscape.init_field,
                        "lane_count": len(lanes),
                        "lanes": lanes,
                        "gate_status": {
                            "C-G0": "pending",
                            "C-G1": "pending",
                            "C-G2": "pending",
                            "C-G3": "pending",
                        },
                    }
                )

    return {
        "schema_id": "p24f_c_condition_manifest_v1",
        "batch_id": "24f_c_domain_scale_policy_sensitivity_v1",
        "policy_cells": [
            {
                "policy_cell_id": p.policy_cell_id,
                "domain_mode": p.domain_mode,
                "domain_adapt_strength": float(p.domain_adapt_strength),
                "notes": p.notes,
            }
            for p in POLICY_CELLS
        ],
        "anchors": [
            {
                "anchor_id": a.anchor_id,
                "domain_adapt_interval": int(a.domain_adapt_interval),
                "spark_threshold_closure_slope": float(a.spark_threshold_closure_slope),
            }
            for a in ANCHORS
        ],
        "families": [
            {
                "landscape_id": l.landscape_id,
                "family_label": l.family_label,
                "cell": l.cell,
                "packet_id": l.packet_id,
                "init_field": l.init_field,
                "role": l.role,
            }
            for l in LANDSCAPES
        ],
        "reruns_per_condition": len(RERUNS),
        "condition_count": len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES),
        "prepare_cell_count": len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES),
        "prepare_run_count": len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES) * len(RERUNS),
        "execute_cell_count_pre_hash": len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES),
        "execute_run_count_pre_hash": len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES) * len(RERUNS),
        "conditions": conditions,
    }


def _source_sweep_plan() -> dict:
    run_cells = []
    for policy in POLICY_CELLS:
        for anchor in ANCHORS:
            cell_slug = _cell_slug(policy.policy_cell_id, anchor.anchor_id)
            prepare_cfg = f"experiments/configs/p24f_c_prepare_{cell_slug}_v1.json"
            execute_tpl_cfg = f"experiments/configs/p24f_c_executehash_template_{cell_slug}_v1.json"
            execute_cfg = f"experiments/configs/p24f_c_execute_{cell_slug}_v1.json"
            prepare_root = f"outputs/p22/S24f-c-prepare-{cell_slug}-1000steps-<YYYY-MM-DD>-r1"
            execute_root = f"outputs/p22/S24f-c-execute-{cell_slug}-1000steps-<YYYY-MM-DD>-r1"
            hash_map = f"{execute_root}/reports/p24f_c_prepare_hash_map_{cell_slug}_v1.json"
            run_cells.append(
                {
                    "cell_slug": cell_slug,
                    "policy_cell_id": policy.policy_cell_id,
                    "domain_mode": policy.domain_mode,
                    "domain_adapt_strength": float(policy.domain_adapt_strength),
                    "anchor_id": anchor.anchor_id,
                    "domain_adapt_interval": int(anchor.domain_adapt_interval),
                    "spark_threshold_closure_slope": float(anchor.spark_threshold_closure_slope),
                    "prepare_config_path": prepare_cfg,
                    "executehash_template_config_path": execute_tpl_cfg,
                    "executehash_config_path": execute_cfg,
                    "recommended_prepare_out_root": prepare_root,
                    "recommended_executehash_out_root": execute_root,
                    "recommended_prepare_hash_map_path": hash_map,
                    "prepare_command_template": (
                        "RC_CORE_XI_SCALE=1.000 RC_CORE_ZETA_SCALE=1.000 RC_READBACK_BETA_RB=1.0 "
                        "./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py "
                        f"--out-root {prepare_root} --case-config-path {prepare_cfg} "
                        "--cuda-devices 0,1,2,3 --headless-steps 1000 "
                        f"--domain-adapt-interval {int(anchor.domain_adapt_interval)} "
                        f"--domain-mode {policy.domain_mode} --domain-adapt-strength {float(policy.domain_adapt_strength):.2f} "
                        "--homeostat-mode domain --no-video --allow-overwrite"
                    ),
                    "hash_build_command_template": (
                        "./venv/bin/python experiments/scripts/p24f_a1_build_executehash_pack.py "
                        f"--prepare-root {prepare_root} "
                        f"--execute-template-config {execute_tpl_cfg} "
                        f"--out-execute-config {execute_cfg} "
                        f"--out-hash-map {hash_map}"
                    ),
                    "executehash_command_template": (
                        "RC_CORE_XI_SCALE=1.000 RC_CORE_ZETA_SCALE=1.000 RC_READBACK_BETA_RB=1.0 "
                        "./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py "
                        f"--out-root {execute_root} --case-config-path {execute_cfg} "
                        "--cuda-devices 0,1,2,3 --headless-steps 1000 "
                        f"--domain-adapt-interval {int(anchor.domain_adapt_interval)} "
                        f"--domain-mode {policy.domain_mode} --domain-adapt-strength {float(policy.domain_adapt_strength):.2f} "
                        "--homeostat-mode domain --no-video --allow-overwrite"
                    ),
                }
            )

    return {
        "schema_id": "p24f_c_source_sweep_plan_v1",
        "batch_id": "24f_c_domain_scale_policy_sensitivity_v1",
        "run_cell_count": len(run_cells),
        "prepare_cell_count": len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES),
        "prepare_run_count": len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES) * len(RERUNS),
        "execute_cell_count_pre_hash": len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES),
        "execute_run_count_pre_hash": len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES) * len(RERUNS),
        "run_cells": run_cells,
    }


def main() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    cell_outputs = {}
    for policy in POLICY_CELLS:
        for anchor in ANCHORS:
            cell_slug = _cell_slug(policy.policy_cell_id, anchor.anchor_id)
            prep_path = CONFIG_DIR / f"p24f_c_prepare_{cell_slug}_v1.json"
            exec_tpl_path = CONFIG_DIR / f"p24f_c_executehash_template_{cell_slug}_v1.json"
            prep_payload = _prepare_config(anchor, policy)
            exec_tpl_payload = _executehash_template_config(anchor, policy)
            prep_path.write_text(json.dumps(prep_payload, indent=2) + "\n", encoding="utf-8")
            exec_tpl_path.write_text(json.dumps(exec_tpl_payload, indent=2) + "\n", encoding="utf-8")
            cell_outputs[cell_slug] = {
                "prepare_config": str(prep_path.relative_to(ROOT)),
                "executehash_template_config": str(exec_tpl_path.relative_to(ROOT)),
                "case_count": len(prep_payload["cases"]),
            }

    manifest_path = CONFIG_DIR / "p24f_c_condition_manifest_v1.json"
    manifest_payload = _condition_manifest()
    manifest_payload["cell_outputs"] = cell_outputs
    manifest_path.write_text(json.dumps(manifest_payload, indent=2) + "\n", encoding="utf-8")

    plan_path = CONFIG_DIR / "p24f_c_source_sweep_plan_v1.json"
    plan_path.write_text(json.dumps(_source_sweep_plan(), indent=2) + "\n", encoding="utf-8")

    print(f"manifest={manifest_path.relative_to(ROOT)}")
    print(f"plan={plan_path.relative_to(ROOT)}")
    print(f"run_cells={len(POLICY_CELLS) * len(ANCHORS)}")
    print(f"prepare_cells={len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES)}")
    print(f"prepare_runs={len(POLICY_CELLS) * len(ANCHORS) * len(LANDSCAPES) * len(RERUNS)}")


if __name__ == "__main__":
    main()
