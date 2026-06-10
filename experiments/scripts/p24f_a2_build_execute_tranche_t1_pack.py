#!/usr/bin/env python3
"""Build 24F-A2 T1 execute tranche config pack from per-cell execute configs."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
EXECUTE_CONFIG_GLOB = "experiments/configs/p24f_a2_execute_*_v1.json"
ANCHOR_RE = re.compile(r"_anchor([abc])_")
EDGE_EXCLUSION_SUBSTR = "execute_l3_iii1_bridge_anchorc_da50_s035_xi040_z100_"

ANCHOR_META = {
    "anchora": {"domain_adapt_interval": 25, "spark_threshold_closure_slope": 0.35},
    "anchorb": {"domain_adapt_interval": 10, "spark_threshold_closure_slope": 0.50},
    "anchorc": {"domain_adapt_interval": 50, "spark_threshold_closure_slope": 0.35},
}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--in-glob",
        default=EXECUTE_CONFIG_GLOB,
        help="Glob of source execute configs.",
    )
    p.add_argument(
        "--out-dir",
        default="experiments/configs",
        help="Output directory for generated tranche configs.",
    )
    p.add_argument(
        "--out-manifest",
        default="experiments/configs/p24f_a2_execute_t1_manifest_v1.json",
        help="Manifest path.",
    )
    return p.parse_args()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _is_t1_case(case: dict[str, Any]) -> tuple[bool, str]:
    name = str(case.get("name") or "")
    exp_hash = str(case.get("expected_hash") or "").strip()
    if not exp_hash:
        return False, "missing_hash"
    if "_l1_cell1_baseline_" in name:
        return True, "cell1_included"
    if "_l3_iii1_bridge_" in name:
        if EDGE_EXCLUSION_SUBSTR in name:
            return False, "iii1_edge_excluded"
        return True, "iii1_stable_included"
    return False, "not_t1_family"


def main() -> None:
    args = parse_args()
    in_paths = sorted((ROOT / args.in_glob).parent.glob(Path(args.in_glob).name))
    if not in_paths:
        raise FileNotFoundError(f"No execute configs found for glob: {args.in_glob}")

    grouped: dict[str, list[dict[str, Any]]] = {"anchora": [], "anchorb": [], "anchorc": []}
    reason_counts: dict[str, int] = {}
    source_rows: list[dict[str, Any]] = []

    for in_path in in_paths:
        cfg = _read_json(in_path)
        cases = cfg.get("cases")
        if not isinstance(cases, list):
            continue
        for case in cases:
            if not isinstance(case, dict):
                continue
            name = str(case.get("name") or "")
            m = ANCHOR_RE.search(name)
            if not m:
                continue
            anchor = f"anchor{m.group(1)}"
            include, reason = _is_t1_case(case)
            reason_counts[reason] = reason_counts.get(reason, 0) + 1
            source_rows.append(
                {
                    "source_config": str(in_path.relative_to(ROOT)),
                    "case_name": name,
                    "anchor": anchor,
                    "included": include,
                    "reason": reason,
                }
            )
            if include:
                grouped[anchor].append(case)

    out_dir = (ROOT / args.out_dir).resolve()
    out_paths: dict[str, str] = {}
    tranche_counts: dict[str, int] = {}
    primary_assignments: list[dict[str, Any]] = []

    for anchor in ("anchora", "anchorb", "anchorc"):
        # Deduplicate by case name (source configs are per-cell so no collisions expected, but keep deterministic).
        by_name: dict[str, dict[str, Any]] = {}
        for c in grouped[anchor]:
            by_name[str(c.get("name") or "")] = c
        cases_sorted = [by_name[k] for k in sorted(by_name)]

        payload = {
            "schema_id": "p22_j7_custom_family_case_config_v1",
            "config_id": f"p24f_a2_execute_t1_{anchor}_v1",
            "scope": {
                "lane": "explore_only",
                "non_promotion": True,
                "phase": f"appendix_je_j7_24f_a2_execute_t1_{anchor}",
                "tranche_id": "T1",
                "tranche_role": "stable_class_preserved_controls",
                "a2_anchor_id": anchor,
                "a2_domain_adapt_interval": ANCHOR_META[anchor]["domain_adapt_interval"],
                "a2_spark_threshold_closure_slope": ANCHOR_META[anchor]["spark_threshold_closure_slope"],
                "primary_tranche_assignment": "T1",
                "t4_overlay": False,
            },
            "cases": cases_sorted,
        }

        out_path = out_dir / f"p24f_a2_execute_t1_{anchor}_v1.json"
        _write_json(out_path, payload)
        out_paths[anchor] = str(out_path.relative_to(ROOT))
        tranche_counts[anchor] = len(cases_sorted)

        for c in cases_sorted:
            primary_assignments.append(
                {
                    "case_name": str(c.get("name") or ""),
                    "primary_tranche": "T1",
                    "t4_overlay": False,
                    "anchor": anchor,
                }
            )

    manifest = {
        "schema_id": "p24f_a2_execute_t1_manifest_v1",
        "inputs": {
            "in_glob": args.in_glob,
            "edge_exclusion": EDGE_EXCLUSION_SUBSTR,
            "rules": [
                "include non-empty-hash cell1",
                "include non-empty-hash iii1",
                "exclude iii1 anchorc_xi040_z100 edge row",
            ],
        },
        "reason_counts": reason_counts,
        "outputs": {
            "configs": out_paths,
            "tranche_case_counts": tranche_counts,
            "total_t1_cases": sum(tranche_counts.values()),
        },
        "primary_assignments": primary_assignments,
        "source_case_audit_rows": source_rows,
    }
    manifest_path = (ROOT / args.out_manifest).resolve()
    _write_json(manifest_path, manifest)

    print(f"out_manifest={manifest_path}")
    for anchor in ("anchora", "anchorb", "anchorc"):
        print(f"{anchor}_cases={tranche_counts.get(anchor, 0)}")
        print(f"{anchor}_config={out_paths.get(anchor, '')}")
    print(f"total_t1_cases={sum(tranche_counts.values())}")


if __name__ == "__main__":
    main()

