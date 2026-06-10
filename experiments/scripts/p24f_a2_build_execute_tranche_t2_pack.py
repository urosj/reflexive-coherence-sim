#!/usr/bin/env python3
"""Build 24F-A2 T2 execute tranche configs from boundary-contact z2c rows.

T2 selection rule (17.17):
- family: z2c
- anchors: anchorb, anchorc
- decision_note: boundary_informative (from 17.7A delta map)
- non-empty expected_hash only
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DELTA_MAP_PATH = ROOT / "outputs" / "p22" / "S24f-a2-a1-prepare-delta-2026-04-06-r1" / "reports" / "p24f_a2_a1_prepare_delta_map_v1.json"
EXECUTE_CONFIG_GLOB = "experiments/configs/p24f_a2_execute_*_v1.json"

NAME_RE = re.compile(
    r"^execute_l\d+_(?P<family>z2c_negative)_(?P<anchor>anchor[bc])_(?P<da>da\d{2})_(?P<s>s\d{3})_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<rerun>[12])_700$"
)

ANCHOR_META = {
    "anchorb": {"domain_adapt_interval": 10, "spark_threshold_closure_slope": 0.50},
    "anchorc": {"domain_adapt_interval": 50, "spark_threshold_closure_slope": 0.35},
}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--delta-map-path", default=str(DELTA_MAP_PATH))
    p.add_argument("--in-glob", default=EXECUTE_CONFIG_GLOB)
    p.add_argument("--out-dir", default="experiments/configs")
    p.add_argument("--out-manifest", default="experiments/configs/p24f_a2_execute_t2_manifest_v1.json")
    return p.parse_args()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _load_boundary_keys(delta_map: Path) -> set[tuple[str, str, str]]:
    payload = _read_json(delta_map)
    rows = payload.get("per_cell_family")
    if not isinstance(rows, list):
        raise ValueError("delta map missing per_cell_family rows")
    out: set[tuple[str, str, str]] = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        if str(row.get("family_label") or "") != "z2c":
            continue
        anchor = str(row.get("anchor") or "")
        if anchor not in ("anchorb", "anchorc"):
            continue
        if str(row.get("decision_note") or "") != "boundary_informative":
            continue
        xi = str(row.get("xi") or "")
        z = str(row.get("z") or "")
        out.add((anchor, xi, z))
    return out


def main() -> None:
    args = parse_args()
    delta_map_path = (ROOT / args.delta_map_path).resolve() if not Path(args.delta_map_path).is_absolute() else Path(args.delta_map_path).resolve()
    if not delta_map_path.exists():
        raise FileNotFoundError(f"missing delta map: {delta_map_path}")

    boundary_keys = _load_boundary_keys(delta_map_path)
    if not boundary_keys:
        raise ValueError("no boundary keys loaded for T2")

    in_paths = sorted((ROOT / args.in_glob).parent.glob(Path(args.in_glob).name))
    if not in_paths:
        raise FileNotFoundError(f"no execute configs for glob: {args.in_glob}")

    grouped: dict[str, list[dict[str, Any]]] = {"anchorb": [], "anchorc": []}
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
            m = NAME_RE.match(name)
            if not m:
                continue
            anchor = m.group("anchor")
            xi = m.group("xi")
            z = m.group("z")
            exp_hash = str(case.get("expected_hash") or "").strip()

            include = True
            reason = "included"
            if not exp_hash:
                include = False
                reason = "missing_hash"
            elif (anchor, xi, z) not in boundary_keys:
                include = False
                reason = "not_boundary_informative"

            reason_counts[reason] = reason_counts.get(reason, 0) + 1
            source_rows.append(
                {
                    "source_config": str(in_path.relative_to(ROOT)),
                    "case_name": name,
                    "anchor": anchor,
                    "xi": xi,
                    "z": z,
                    "included": include,
                    "reason": reason,
                }
            )
            if include:
                grouped[anchor].append(case)

    out_dir = (ROOT / args.out_dir).resolve()
    configs: dict[str, str] = {}
    counts: dict[str, int] = {}
    primary_assignments: list[dict[str, Any]] = []

    for anchor in ("anchorb", "anchorc"):
        by_name: dict[str, dict[str, Any]] = {}
        for c in grouped[anchor]:
            by_name[str(c.get("name") or "")] = c
        cases_sorted = [by_name[k] for k in sorted(by_name)]
        payload = {
            "schema_id": "p22_j7_custom_family_case_config_v1",
            "config_id": f"p24f_a2_execute_t2_{anchor}_v1",
            "scope": {
                "lane": "explore_only",
                "non_promotion": True,
                "phase": f"appendix_je_j7_24f_a2_execute_t2_{anchor}",
                "tranche_id": "T2",
                "tranche_role": "boundary_contact_fragility",
                "a2_anchor_id": anchor,
                "a2_domain_adapt_interval": ANCHOR_META[anchor]["domain_adapt_interval"],
                "a2_spark_threshold_closure_slope": ANCHOR_META[anchor]["spark_threshold_closure_slope"],
                "primary_tranche_assignment": "T2",
                "t4_overlay": False,
            },
            "cases": cases_sorted,
        }
        out_path = out_dir / f"p24f_a2_execute_t2_{anchor}_v1.json"
        _write_json(out_path, payload)
        configs[anchor] = str(out_path.relative_to(ROOT))
        counts[anchor] = len(cases_sorted)
        for c in cases_sorted:
            primary_assignments.append(
                {
                    "case_name": str(c.get("name") or ""),
                    "primary_tranche": "T2",
                    "t4_overlay": False,
                    "anchor": anchor,
                }
            )

    manifest = {
        "schema_id": "p24f_a2_execute_t2_manifest_v1",
        "inputs": {
            "delta_map_path": str(delta_map_path.relative_to(ROOT)),
            "in_glob": args.in_glob,
            "selection_rules": [
                "family=z2c_negative",
                "anchor in {anchorb,anchorc}",
                "decision_note=boundary_informative",
                "expected_hash non-empty",
            ],
        },
        "boundary_keys": sorted(
            [{"anchor": a, "xi": x, "z": z} for (a, x, z) in boundary_keys],
            key=lambda r: (r["anchor"], r["xi"], r["z"]),
        ),
        "reason_counts": reason_counts,
        "outputs": {
            "configs": configs,
            "tranche_case_counts": counts,
            "total_t2_cases": sum(counts.values()),
        },
        "primary_assignments": primary_assignments,
        "source_case_audit_rows": source_rows,
    }
    manifest_path = (ROOT / args.out_manifest).resolve()
    _write_json(manifest_path, manifest)

    print(f"out_manifest={manifest_path}")
    print(f"anchorb_cases={counts.get('anchorb', 0)}")
    print(f"anchorc_cases={counts.get('anchorc', 0)}")
    print(f"total_t2_cases={sum(counts.values())}")
    print(f"anchorb_config={configs.get('anchorb','')}")
    print(f"anchorc_config={configs.get('anchorc','')}")


if __name__ == "__main__":
    main()
