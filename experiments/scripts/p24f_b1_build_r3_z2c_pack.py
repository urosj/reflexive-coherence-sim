#!/usr/bin/env python3
"""Build 24F-B1 R3 (z2c residual-near-threshold core) prepare + executehash template configs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_ATLAS = (
    "outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/"
    "p24f_17_19_a2_regime_atlas_v1.json"
)

ANCHOR_META = {
    "anchora": {"domain_adapt_interval": 25, "spark_threshold_closure_slope": 0.35},
    "anchorb": {"domain_adapt_interval": 10, "spark_threshold_closure_slope": 0.50},
    "anchorc": {"domain_adapt_interval": 50, "spark_threshold_closure_slope": 0.35},
}
ANCHOR_RANK = {"anchora": 0, "anchorb": 1, "anchorc": 2}

RERUNS = (1, 2)
Z2C_PACKET = "fs0p10-tb0p50-ss0p08-sl0p50::cell4"
Z2C_INIT = "outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062-nx512/init_field.npz"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--atlas-json", default=DEFAULT_ATLAS)
    p.add_argument("--out-dir", default="experiments/configs")
    p.add_argument("--out-manifest", default="experiments/configs/p24f_b1_r3_z2c_manifest_v1.json")
    return p.parse_args()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _slug_interval(v: int) -> str:
    return f"da{int(v):02d}"


def _slug_slope(v: float) -> str:
    return f"s{int(round(float(v) * 100)):03d}"


def _case_name(prefix: str, *, anchor: str, da: int, slope: float, xi: str, z: str, rerun: int) -> str:
    return (
        f"{prefix}_l4_z2c_negative_{anchor}_{_slug_interval(da)}_{_slug_slope(slope)}_"
        f"xi{xi}_z{z}_r{rerun}_700"
    )


def _base_case(*, name: str, slope: float, split_mode: str, include_expected_hash: bool) -> dict[str, Any]:
    row: dict[str, Any] = {
        "name": name,
        "cell": "cell4",
        "packet_id": Z2C_PACKET,
        "init_field": Z2C_INIT,
        "spark_threshold_closure_slope": float(slope),
        "split_mode": split_mode,
        "regime_label": "routeb_legible_split_support",
        "validation_path": "authoritative_acceptance",
    }
    if include_expected_hash:
        row["expected_hash"] = ""
    return row


def main() -> None:
    args = parse_args()
    atlas_path = (ROOT / args.atlas_json).resolve()
    if not atlas_path.exists():
        raise FileNotFoundError(f"Missing atlas json: {atlas_path}")
    atlas = _read_json(atlas_path)
    atlas_rows = atlas.get("atlas_rows")
    if not isinstance(atlas_rows, list):
        raise ValueError("atlas json missing atlas_rows list")

    selected: list[dict[str, Any]] = []
    for row in atlas_rows:
        if not isinstance(row, dict):
            continue
        if str(row.get("row_origin") or "") != "execute_lane":
            continue
        if str(row.get("family_label") or "") != "z2c":
            continue
        if str(row.get("atlas_primary_class") or "") != "residual_dark_near_threshold":
            continue
        anchor = str(row.get("anchor") or "")
        xi = str(row.get("xi") or "")
        z = str(row.get("z") or "")
        if anchor not in ANCHOR_META:
            continue
        if not (xi and z):
            continue
        selected.append(
            {
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "class": str(row.get("atlas_primary_class") or ""),
                "strict_status": str(row.get("strict_status") or ""),
            }
        )

    selected = sorted(selected, key=lambda r: (ANCHOR_RANK[r["anchor"]], int(r["xi"]), int(r["z"])))
    selected_keys = {(r["anchor"], r["xi"], r["z"]) for r in selected}
    if len(selected_keys) != 7:
        raise ValueError(f"Expected 7 unique selected z2c residual-near-threshold lane keys, got {len(selected_keys)}")

    per_anchor: dict[str, list[dict[str, Any]]] = {"anchora": [], "anchorb": [], "anchorc": []}
    for row in selected:
        per_anchor[row["anchor"]].append(row)

    out_dir = (ROOT / args.out_dir).resolve()
    outputs: dict[str, dict[str, str]] = {}
    audit_rows: list[dict[str, Any]] = []

    for anchor in ("anchora", "anchorb", "anchorc"):
        rows = sorted(per_anchor[anchor], key=lambda r: (int(r["xi"]), int(r["z"])))
        da = int(ANCHOR_META[anchor]["domain_adapt_interval"])
        slope = float(ANCHOR_META[anchor]["spark_threshold_closure_slope"])
        prep_cases: list[dict[str, Any]] = []
        exec_cases: list[dict[str, Any]] = []
        for row in rows:
            xi = str(row["xi"])
            z = str(row["z"])
            for rerun in RERUNS:
                prep_name = _case_name(
                    "prepare",
                    anchor=anchor,
                    da=da,
                    slope=slope,
                    xi=xi,
                    z=z,
                    rerun=rerun,
                )
                exec_name = _case_name(
                    "execute",
                    anchor=anchor,
                    da=da,
                    slope=slope,
                    xi=xi,
                    z=z,
                    rerun=rerun,
                )
                prep_cases.append(
                    _base_case(
                        name=prep_name,
                        slope=slope,
                        split_mode="split_execution_prepare_only",
                        include_expected_hash=False,
                    )
                )
                exec_cases.append(
                    _base_case(
                        name=exec_name,
                        slope=slope,
                        split_mode="execute_split",
                        include_expected_hash=True,
                    )
                )
                audit_rows.append(
                    {
                        "anchor": anchor,
                        "domain_adapt_interval": da,
                        "spark_threshold_closure_slope": slope,
                        "xi": xi,
                        "z": z,
                        "rerun": rerun,
                        "atlas_primary_class": row["class"],
                        "atlas_strict_status": row["strict_status"],
                        "prepare_case_name": prep_name,
                        "execute_case_name": exec_name,
                    }
                )

        prep_cfg = {
            "schema_id": "p22_j7_custom_family_case_config_v1",
            "config_id": f"p24f_b1_r3_z2c_{anchor}_prepare_v1",
            "scope": {
                "lane": "explore_only",
                "non_promotion": True,
                "phase": f"appendix_je_j7_24f_b1_r3_z2c_prepare_{anchor}",
                "batch_id": "24f_b1_homeostat_off_subset_first_v2",
                "run_id": "B1-R3-z2c-core",
                "family": "z2c",
                "anchor": anchor,
                "homeostat_mode": "off",
            },
            "cases": prep_cases,
        }
        exec_tpl_cfg = {
            "schema_id": "p22_j7_custom_family_case_config_v1",
            "config_id": f"p24f_b1_r3_z2c_{anchor}_executehash_template_v1",
            "scope": {
                "lane": "explore_only",
                "non_promotion": True,
                "phase": f"appendix_je_j7_24f_b1_r3_z2c_executehash_template_{anchor}",
                "batch_id": "24f_b1_homeostat_off_subset_first_v2",
                "run_id": "B1-R3-z2c-core",
                "family": "z2c",
                "anchor": anchor,
                "homeostat_mode": "off",
            },
            "cases": exec_cases,
        }

        prep_path = out_dir / f"p24f_b1_r3_z2c_{anchor}_prepare_v1.json"
        tpl_path = out_dir / f"p24f_b1_r3_z2c_{anchor}_executehash_template_v1.json"
        _write_json(prep_path, prep_cfg)
        _write_json(tpl_path, exec_tpl_cfg)
        outputs[anchor] = {
            "prepare_config": str(prep_path.relative_to(ROOT)),
            "executehash_template_config": str(tpl_path.relative_to(ROOT)),
            "cell_count": str(len(rows)),
            "case_count_per_config": str(len(prep_cases)),
        }

    manifest = {
        "schema_id": "p24f_b1_r3_z2c_manifest_v1",
        "batch_id": "24f_b1_homeostat_off_subset_first_v2",
        "run_id": "B1-R3-z2c-core",
        "source_atlas": str(atlas_path.relative_to(ROOT)),
        "selection_rule": {
            "family_label": "z2c",
            "atlas_primary_class_equals": "residual_dark_near_threshold",
            "expected_unique_lane_keys": 7,
        },
        "selected_lane_keys": [
            {
                "anchor": row["anchor"],
                "xi": row["xi"],
                "z": row["z"],
                "atlas_primary_class": row["class"],
                "atlas_strict_status": row["strict_status"],
            }
            for row in selected
        ],
        "counts": {
            "unique_lane_keys": len(selected_keys),
            "anchora_lane_keys": len(per_anchor["anchora"]),
            "anchorb_lane_keys": len(per_anchor["anchorb"]),
            "anchorc_lane_keys": len(per_anchor["anchorc"]),
            "reruns_per_lane": len(RERUNS),
            "total_cases": len(audit_rows),
        },
        "outputs": outputs,
        "case_audit_rows": audit_rows,
    }
    manifest_path = (ROOT / args.out_manifest).resolve()
    _write_json(manifest_path, manifest)

    print(f"out_manifest={manifest_path}")
    print(f"selected_lane_keys={len(selected_keys)}")
    for a in ("anchora", "anchorb", "anchorc"):
        print(f"{a}_lane_keys={len(per_anchor[a])}")
        print(f"{a}_cases={len(per_anchor[a]) * len(RERUNS)}")


if __name__ == "__main__":
    main()

