#!/usr/bin/env python3
"""Build 24F-A2 T5 execute tranche configs from remaining eligible lanes.

T5 selection rule (17.17):
- all remaining non-empty-hash execute lanes not assigned to T1/T2/T3 primary tranches.
- emit per-anchor configs because runner domain_adapt_interval is launch-global.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
EXECUTE_CONFIG_GLOB = "experiments/configs/p24f_a2_execute_anchor*_xi*_z*_v1.json"

ANCHOR_RE = re.compile(r"_anchor([abc])_")

ANCHOR_META = {
    "anchora": {"domain_adapt_interval": 25, "spark_threshold_closure_slope": 0.35},
    "anchorb": {"domain_adapt_interval": 10, "spark_threshold_closure_slope": 0.50},
    "anchorc": {"domain_adapt_interval": 50, "spark_threshold_closure_slope": 0.35},
}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--in-glob", default=EXECUTE_CONFIG_GLOB)
    p.add_argument("--t1-manifest", default="experiments/configs/p24f_a2_execute_t1_manifest_v1.json")
    p.add_argument("--t2-manifest", default="experiments/configs/p24f_a2_execute_t2_manifest_v1.json")
    p.add_argument("--t3-manifest", default="experiments/configs/p24f_a2_execute_t3_manifest_v1.json")
    p.add_argument("--out-dir", default="experiments/configs")
    p.add_argument("--out-manifest", default="experiments/configs/p24f_a2_execute_t5_manifest_v1.json")
    return p.parse_args()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _load_primary_assignments(path: Path) -> set[str]:
    payload = _read_json(path)
    return {str(r.get("case_name") or "") for r in payload.get("primary_assignments", []) if str(r.get("case_name") or "")}


def main() -> None:
    args = parse_args()
    t1_manifest = (ROOT / args.t1_manifest).resolve()
    t2_manifest = (ROOT / args.t2_manifest).resolve()
    t3_manifest = (ROOT / args.t3_manifest).resolve()
    for p in (t1_manifest, t2_manifest, t3_manifest):
        if not p.exists():
            raise FileNotFoundError(p)

    assigned = _load_primary_assignments(t1_manifest) | _load_primary_assignments(t2_manifest) | _load_primary_assignments(t3_manifest)

    in_paths = sorted((ROOT / args.in_glob).parent.glob(Path(args.in_glob).name))
    if not in_paths:
        raise FileNotFoundError(f"no execute configs found for glob: {args.in_glob}")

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
            exp_hash = str(case.get("expected_hash") or "").strip()

            include = True
            reason = "included"
            if not exp_hash:
                include = False
                reason = "missing_hash"
            elif name in assigned:
                include = False
                reason = "already_assigned_t1_t2_t3"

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
    configs: dict[str, str] = {}
    counts: dict[str, int] = {}
    primary_assignments: list[dict[str, Any]] = []

    for anchor in ("anchora", "anchorb", "anchorc"):
        by_name: dict[str, dict[str, Any]] = {}
        for c in grouped[anchor]:
            by_name[str(c.get("name") or "")] = c
        cases_sorted = [by_name[k] for k in sorted(by_name)]

        payload = {
            "schema_id": "p22_j7_custom_family_case_config_v1",
            "config_id": f"p24f_a2_execute_t5_{anchor}_v1",
            "scope": {
                "lane": "explore_only",
                "non_promotion": True,
                "phase": f"appendix_je_j7_24f_a2_execute_t5_{anchor}",
                "tranche_id": "T5",
                "tranche_role": "remainder_completion",
                "a2_anchor_id": anchor,
                "a2_domain_adapt_interval": ANCHOR_META[anchor]["domain_adapt_interval"],
                "a2_spark_threshold_closure_slope": ANCHOR_META[anchor]["spark_threshold_closure_slope"],
                "primary_tranche_assignment": "T5",
                "t4_overlay": False,
            },
            "cases": cases_sorted,
        }

        out_path = out_dir / f"p24f_a2_execute_t5_{anchor}_v1.json"
        _write_json(out_path, payload)
        configs[anchor] = str(out_path.relative_to(ROOT))
        counts[anchor] = len(cases_sorted)
        for c in cases_sorted:
            primary_assignments.append(
                {
                    "case_name": str(c.get("name") or ""),
                    "primary_tranche": "T5",
                    "t4_overlay": False,
                    "anchor": anchor,
                }
            )

    manifest = {
        "schema_id": "p24f_a2_execute_t5_manifest_v1",
        "inputs": {
            "in_glob": args.in_glob,
            "t1_manifest": str(t1_manifest.relative_to(ROOT)),
            "t2_manifest": str(t2_manifest.relative_to(ROOT)),
            "t3_manifest": str(t3_manifest.relative_to(ROOT)),
            "selection_rules": [
                "expected_hash non-empty",
                "exclude all primary assignments from T1/T2/T3",
                "remaining lanes -> T5 by anchor",
            ],
        },
        "reason_counts": reason_counts,
        "outputs": {
            "configs": configs,
            "tranche_case_counts": counts,
            "total_t5_cases": sum(counts.values()),
        },
        "primary_assignments": primary_assignments,
        "source_case_audit_rows": source_rows,
    }
    manifest_path = (ROOT / args.out_manifest).resolve()
    _write_json(manifest_path, manifest)

    print(f"out_manifest={manifest_path}")
    for anchor in ("anchora", "anchorb", "anchorc"):
        print(f"{anchor}_cases={counts.get(anchor, 0)}")
        print(f"{anchor}_config={configs.get(anchor, '')}")
    print(f"total_t5_cases={sum(counts.values())}")


if __name__ == "__main__":
    main()

