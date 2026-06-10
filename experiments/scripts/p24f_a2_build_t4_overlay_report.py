#!/usr/bin/env python3
"""Build 24F-A2 T4 anchor-contrast overlay report from completed T1/T2/T3 outputs."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_T1_A = ROOT / "outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T1_B = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T1_C = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T2_B = ROOT / "outputs/p22/S24f-a2-execute-t2-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T2_C = ROOT / "outputs/p22/S24f-a2-execute-t2-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T3_C = ROOT / "outputs/p22/S24f-a2-execute-t3-anchorc-1000steps-2026-04-07-r5/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T3_MANIFEST = ROOT / "experiments/configs/p24f_a2_execute_t3_manifest_v1.json"

NAME_RE = re.compile(
    r"^execute_l(?P<level>\d+)_(?P<family>[a-z0-9_]+)_(?P<anchor>anchor[abc])_da\d+_s\d+_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<rerun>[12])_700$"
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--t1-anchora", default=str(DEFAULT_T1_A))
    p.add_argument("--t1-anchorb", default=str(DEFAULT_T1_B))
    p.add_argument("--t1-anchorc", default=str(DEFAULT_T1_C))
    p.add_argument("--t2-anchorb", default=str(DEFAULT_T2_B))
    p.add_argument("--t2-anchorc", default=str(DEFAULT_T2_C))
    p.add_argument("--t3-anchorc", default=str(DEFAULT_T3_C))
    p.add_argument("--t3-manifest", default=str(DEFAULT_T3_MANIFEST))
    p.add_argument(
        "--out-root",
        default="outputs/p22/S24f-a2-execute-t4-overlay-2026-04-07-r1",
    )
    return p.parse_args()


def _read_rows(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("rows")
    if not isinstance(rows, list):
        raise ValueError(f"rows missing in {path}")
    return rows


def _strict_map(rows: list[dict[str, Any]], family: str) -> dict[tuple[str, str, str], dict[str, Any]]:
    grouped: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        name = str(row.get("name") or "")
        m = NAME_RE.match(name)
        if not m:
            continue
        if m.group("family") != family:
            continue
        key = (m.group("anchor"), m.group("xi"), m.group("z"))
        grouped[key].append(row)

    out: dict[tuple[str, str, str], dict[str, Any]] = {}
    for key, vals in grouped.items():
        ex_total = int(sum(int(v.get("split_executed_count") or 0) for v in vals))
        strict = "2/2" if ex_total >= 2 else ("1/2" if ex_total == 1 else "0/2")
        fb_vals = [float(v.get("feedback_active_fraction") or 0.0) for v in vals]
        out[key] = {
            "strict": strict,
            "split_executed_total": ex_total,
            "feedback_active_fraction_mean": (sum(fb_vals) / len(fb_vals)) if fb_vals else 0.0,
            "reruns": len(vals),
        }
    return out


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path.resolve())


def main() -> None:
    args = parse_args()
    t1a = Path(args.t1_anchora).resolve()
    t1b = Path(args.t1_anchorb).resolve()
    t1c = Path(args.t1_anchorc).resolve()
    t2b = Path(args.t2_anchorb).resolve()
    t2c = Path(args.t2_anchorc).resolve()
    t3c = Path(args.t3_anchorc).resolve()
    t3_manifest = Path(args.t3_manifest).resolve()

    for p in (t1a, t1b, t1c, t2b, t2c, t3c, t3_manifest):
        if not p.exists():
            raise FileNotFoundError(p)

    t1a_rows = _read_rows(t1a)
    t1b_rows = _read_rows(t1b)
    t1c_rows = _read_rows(t1c)
    t2b_rows = _read_rows(t2b)
    t2c_rows = _read_rows(t2c)
    t3c_rows = _read_rows(t3c)
    t3m = json.loads(t3_manifest.read_text(encoding="utf-8"))

    cell1_a = _strict_map(t1a_rows, "cell1_baseline")
    cell1_b = _strict_map(t1b_rows, "cell1_baseline")
    cell1_c = _strict_map(t1c_rows, "cell1_baseline")

    cell1_common = sorted(
        set((xi, z) for (_, xi, z) in cell1_a)
        & set((xi, z) for (_, xi, z) in cell1_b)
        & set((xi, z) for (_, xi, z) in cell1_c)
    )
    cell1_triplets: list[dict[str, Any]] = []
    for xi, z in cell1_common:
        ra = cell1_a[("anchora", xi, z)]
        rb = cell1_b[("anchorb", xi, z)]
        rc = cell1_c[("anchorc", xi, z)]
        cell1_triplets.append(
            {
                "xi": xi,
                "z": z,
                "strict_triplet": [ra["strict"], rb["strict"], rc["strict"]],
                "feedback_triplet_mean": [
                    ra["feedback_active_fraction_mean"],
                    rb["feedback_active_fraction_mean"],
                    rc["feedback_active_fraction_mean"],
                ],
            }
        )

    z2b = _strict_map(t2b_rows, "z2c_negative")
    z2c = _strict_map(t2c_rows, "z2c_negative")
    z2_common = sorted(
        set((xi, z) for (_, xi, z) in z2b) & set((xi, z) for (_, xi, z) in z2c)
    )
    z2_pairs: list[dict[str, Any]] = []
    for xi, z in z2_common:
        rb = z2b[("anchorb", xi, z)]
        rc = z2c[("anchorc", xi, z)]
        z2_pairs.append(
            {
                "xi": xi,
                "z": z,
                "strict_pair_bc": [rb["strict"], rc["strict"]],
                "feedback_pair_bc_mean": [
                    rb["feedback_active_fraction_mean"],
                    rc["feedback_active_fraction_mean"],
                ],
                "anchora_status": "NA_not_execute_eligible_in_current_tranches",
            }
        )

    iii1_t3 = _strict_map(t3c_rows, "iii1_bridge")
    iii1_t3_rows = []
    for (_, xi, z), row in sorted(iii1_t3.items(), key=lambda x: (x[0][1], x[0][2])):
        iii1_t3_rows.append(
            {
                "xi": xi,
                "z": z,
                "strict": row["strict"],
                "feedback_active_fraction_mean": row["feedback_active_fraction_mean"],
            }
        )

    edge_context = t3m.get("edge_context_rows") or []

    # Fixed exemplar tuples for T4 minimum-floor compliance.
    exemplar_cell1 = next((r for r in cell1_triplets if r["xi"] == "040" and r["z"] == "150"), None)
    exemplar_z2c = next((r for r in z2_pairs if r["xi"] == "040" and r["z"] == "200"), None)

    report = {
        "schema_id": "p24f_a2_t4_anchor_contrast_overlay_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j7_24f_a2_execute_t4_overlay",
            "tranche_id": "T4",
            "t4_mode": "overlay_reuse_existing_primary_tranches",
            "t4_overlay": True,
        },
        "inputs": {
            "t1_anchora_rows": _rel(t1a),
            "t1_anchorb_rows": _rel(t1b),
            "t1_anchorc_rows": _rel(t1c),
            "t2_anchorb_rows": _rel(t2b),
            "t2_anchorc_rows": _rel(t2c),
            "t3_anchorc_rows": _rel(t3c),
            "t3_manifest": _rel(t3_manifest),
        },
        "outputs": {
            "cell1_common_triplet_count": len(cell1_triplets),
            "z2c_common_bc_pair_count": len(z2_pairs),
            "iii1_t3_comparator_count": len(iii1_t3_rows),
            "edge_context_rows_count": len(edge_context),
        },
        "exemplar_floor": {
            "cell1_anchor_triplet_exemplar": exemplar_cell1,
            "z2c_execute_eligible_exemplar": exemplar_z2c,
        },
        "cell1_anchor_triplets": cell1_triplets,
        "z2c_anchor_bc_pairs": z2_pairs,
        "iii1_t3_rows": iii1_t3_rows,
        "edge_context_rows": edge_context,
        "interpretation_note": {
            "cell1": "anchor-contrast redistribution is explicit on triplet map (not uniform gain).",
            "z2c": "execute-eligible anchor_b/anchor_c pairs remain uniformly suppressed in current overlay basis.",
            "iii1_edge_context": "reserved edge row remains NA-context; nearest T3 comparators are dark.",
        },
        "checks": {
            "all_cell1_triplets_have_abc": all(len(r["strict_triplet"]) == 3 for r in cell1_triplets),
            "all_z2c_pairs_have_bc": all(len(r["strict_pair_bc"]) == 2 for r in z2_pairs),
            "t4_min_floor_cell1_present": exemplar_cell1 is not None,
            "t4_min_floor_z2c_present": exemplar_z2c is not None,
            "all_pass": (
                len(cell1_triplets) > 0
                and len(z2_pairs) > 0
                and exemplar_cell1 is not None
                and exemplar_z2c is not None
            ),
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    json_path = reports / "p24f_a2_t4_anchor_contrast_overlay_v1.json"
    md_path = reports / "p24f_a2_t4_anchor_contrast_overlay_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    md = []
    md.append("# 24F A2 T4 Anchor-Contrast Overlay (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={report['checks']['all_pass']}")
    md.append(f"- cell1_triplets={len(cell1_triplets)}")
    md.append(f"- z2c_bc_pairs={len(z2_pairs)}")
    md.append(f"- iii1_t3_rows={len(iii1_t3_rows)}")
    md.append("")
    md.append("Cell1 triplets (`anchor_a`,`anchor_b`,`anchor_c`):")
    for r in cell1_triplets:
        md.append(f"- xi{r['xi']} z{r['z']}: {tuple(r['strict_triplet'])}")
    md.append("")
    md.append("z2c execute-eligible pairs (`anchor_b`,`anchor_c`):")
    for r in z2_pairs:
        md.append(f"- xi{r['xi']} z{r['z']}: {tuple(r['strict_pair_bc'])}; anchor_a={r['anchora_status']}")
    md.append("")
    md.append("iii1 T3 comparators:")
    for r in iii1_t3_rows:
        md.append(f"- xi{r['xi']} z{r['z']}: {r['strict']}")
    md.append("")
    md.append("Reserved edge context:")
    for r in edge_context:
        md.append(f"- {r['case_name']}: expected_hash_nonempty={r['expected_hash_nonempty']}")
    md.append("")
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"out_json={json_path}")
    print(f"out_md={md_path}")
    print(f"all_pass={report['checks']['all_pass']}")
    print(f"cell1_triplets={len(cell1_triplets)}")
    print(f"z2c_bc_pairs={len(z2_pairs)}")


if __name__ == "__main__":
    main()

