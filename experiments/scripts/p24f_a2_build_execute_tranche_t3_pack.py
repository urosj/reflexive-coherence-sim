#!/usr/bin/env python3
"""Build 24F-A2 T3 execute tranche config from iii1 anchor_c edge neighborhood.

T3 selection rule (17.17):
- edge row: iii1 anchor_c xi040,z100 (reserved for T3)
- include nearest comparators with non-empty expected_hash
- execute scope remains non-empty-hash only; missing-hash edge row is retained as NA context in manifest
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
EXECUTE_CONFIG_GLOB = "experiments/configs/p24f_a2_execute_*_v1.json"

NAME_RE = re.compile(
    r"^execute_l3_iii1_bridge_anchorc_da50_s035_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<rerun>[12])_700$"
)

EDGE_KEY = ("040", "100")
NEAREST_COMPARATORS = {
    ("040", "150"),
    ("070", "100"),
}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--in-glob", default=EXECUTE_CONFIG_GLOB)
    p.add_argument("--out-dir", default="experiments/configs")
    p.add_argument(
        "--out-manifest",
        default="experiments/configs/p24f_a2_execute_t3_manifest_v1.json",
    )
    return p.parse_args()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    in_paths = sorted((ROOT / args.in_glob).parent.glob(Path(args.in_glob).name))
    if not in_paths:
        raise FileNotFoundError(f"no execute configs for glob: {args.in_glob}")

    included_cases: list[dict[str, Any]] = []
    reason_counts: dict[str, int] = {}
    source_case_audit_rows: list[dict[str, Any]] = []
    edge_context_rows: list[dict[str, Any]] = []

    for in_path in in_paths:
        cfg = _read_json(in_path)
        cases = cfg.get("cases")
        if not isinstance(cases, list):
            continue

        for case in cases:
            if not isinstance(case, dict):
                continue
            name = str(case.get("name") or "")
            m = NAME_RE.match(name)
            if not m:
                continue
            xi = m.group("xi")
            z = m.group("z")
            key = (xi, z)
            exp_hash = str(case.get("expected_hash") or "").strip()

            include = False
            reason = "not_t3_target"
            if key == EDGE_KEY:
                reason = "edge_context_missing_hash" if not exp_hash else "edge_context_hash_present_not_executed"
                edge_context_rows.append(
                    {
                        "case_name": name,
                        "xi": xi,
                        "z": z,
                        "expected_hash_nonempty": bool(exp_hash),
                        "source_config": str(in_path.relative_to(ROOT)),
                    }
                )
            elif key in NEAREST_COMPARATORS:
                if exp_hash:
                    include = True
                    reason = "nearest_comparator_included"
                else:
                    reason = "nearest_comparator_missing_hash"

            reason_counts[reason] = reason_counts.get(reason, 0) + 1
            source_case_audit_rows.append(
                {
                    "source_config": str(in_path.relative_to(ROOT)),
                    "case_name": name,
                    "xi": xi,
                    "z": z,
                    "included": include,
                    "reason": reason,
                }
            )
            if include:
                included_cases.append(case)

    # Deduplicate by case name and keep stable ordering.
    by_name: dict[str, dict[str, Any]] = {}
    for c in included_cases:
        by_name[str(c.get("name") or "")] = c
    cases_sorted = [by_name[k] for k in sorted(by_name)]

    if not cases_sorted:
        raise RuntimeError("T3 builder produced zero execute-eligible cases.")

    payload = {
        "schema_id": "p22_j7_custom_family_case_config_v1",
        "config_id": "p24f_a2_execute_t3_anchorc_v1",
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j7_24f_a2_execute_t3_anchorc",
            "tranche_id": "T3",
            "tranche_role": "narrow_edge_case_probe",
            "a2_anchor_id": "anchorc",
            "a2_domain_adapt_interval": 50,
            "a2_spark_threshold_closure_slope": 0.35,
            "primary_tranche_assignment": "T3",
            "t4_overlay": False,
            "t3_edge_case_row": "iii1_anchorc_xi040_z100",
            "t3_edge_case_execute_status": "not_executable_missing_hash_context_only",
            "t3_nearest_comparator_keys": sorted(
                [{"xi": xi, "z": z} for (xi, z) in NEAREST_COMPARATORS],
                key=lambda r: (r["xi"], r["z"]),
            ),
        },
        "cases": cases_sorted,
    }

    out_dir = (ROOT / args.out_dir).resolve()
    out_cfg_path = out_dir / "p24f_a2_execute_t3_anchorc_v1.json"
    _write_json(out_cfg_path, payload)

    primary_assignments = [
        {
            "case_name": str(c.get("name") or ""),
            "primary_tranche": "T3",
            "t4_overlay": False,
            "anchor": "anchorc",
        }
        for c in cases_sorted
    ]

    manifest = {
        "schema_id": "p24f_a2_execute_t3_manifest_v1",
        "inputs": {
            "in_glob": args.in_glob,
            "selection_rules": [
                "family=iii1_bridge",
                "anchor=anchorc",
                "edge_case=(xi040,z100) retained as context",
                "execute includes nearest comparators only",
                "non-empty expected_hash only",
            ],
            "edge_key": {"xi": EDGE_KEY[0], "z": EDGE_KEY[1]},
            "nearest_comparators": sorted(
                [{"xi": xi, "z": z} for (xi, z) in NEAREST_COMPARATORS],
                key=lambda r: (r["xi"], r["z"]),
            ),
        },
        "reason_counts": reason_counts,
        "outputs": {
            "config": str(out_cfg_path.relative_to(ROOT)),
            "case_count": len(cases_sorted),
        },
        "primary_assignments": primary_assignments,
        "edge_context_rows": edge_context_rows,
        "source_case_audit_rows": source_case_audit_rows,
    }

    manifest_path = (ROOT / args.out_manifest).resolve()
    _write_json(manifest_path, manifest)

    print(f"out_manifest={manifest_path}")
    print(f"out_config={out_cfg_path}")
    print(f"t3_case_count={len(cases_sorted)}")


if __name__ == "__main__":
    main()

