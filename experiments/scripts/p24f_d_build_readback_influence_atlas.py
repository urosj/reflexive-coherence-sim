#!/usr/bin/env python3
"""Build cross-batch A2/B1/C(+D0) readback-influence atlas."""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "outputs/p22/S24f-d-20_13-readback-influence-atlas-2026-04-09-r1/reports"
D0_LEDGER = ROOT / "outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.json"


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path.resolve())


def family_from_name(name: str) -> str:
    if "l1_cell1_baseline" in name:
        return "cell1"
    if "l2_s6_canonical" in name:
        return "s6"
    if "l3_iii1_bridge" in name:
        return "iii1"
    if "l4_z2c_negative" in name:
        return "z2c"
    return "unknown"


def anchor_from_name(name: str) -> str:
    m = re.search(r"(anchora|anchorb|anchorc)", name)
    return m.group(1) if m else "unknown"


def policy_from_name(name: str) -> str | None:
    m = re.search(r"(pc\d_[a-z0-9]+)", name)
    return m.group(1) if m else None


def rerun_from_name(name: str) -> str:
    m = re.search(r"_r([12])_700$", name)
    return m.group(1) if m else "?"


def xi_z_from_name(name: str) -> tuple[str | None, str | None]:
    m = re.search(r"_xi(\d+)_z(\d+)_", name)
    if not m:
        return None, None
    return m.group(1), m.group(2)


def base_key_without_policy(name: str) -> str:
    return re.sub(r"_pc\d_[a-z0-9]+_", "_PC_", name)


def key_without_rerun(name: str) -> str:
    return re.sub(r"_r[12]_700$", "_R_700", name)


def regime(split_count: int, feedback_frac: float) -> str:
    if split_count > 0 and feedback_frac >= 0.5:
        return "sustained"
    if split_count > 0 and feedback_frac > 0.0:
        return "partial"
    if split_count == 0 and feedback_frac > 0.0:
        return "readback_shift_only"
    return "dark"


def regime_score(regime_label: str) -> float:
    if regime_label == "sustained":
        return 1.0
    if regime_label in {"partial", "readback_shift_only"}:
        return 0.5
    return 0.0


def percentile(vals: list[float], q: float) -> float:
    if not vals:
        return 0.0
    if q <= 0:
        return min(vals)
    if q >= 1:
        return max(vals)
    arr = sorted(vals)
    idx = (len(arr) - 1) * q
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return arr[lo]
    w = idx - lo
    return arr[lo] * (1.0 - w) + arr[hi] * w


def load_rows_from_root(root: Path, batch: str, source_mode: str) -> list[dict[str, Any]]:
    rows_path = root / "reports/p22_j7_conservation_observer_closure_rows_v1.json"
    if not rows_path.exists():
        return []
    rows = json.loads(rows_path.read_text(encoding="utf-8")).get("rows", [])
    out: list[dict[str, Any]] = []
    for r in rows:
        name = str(r.get("name") or "")
        split_count = int(r.get("split_executed_count") or 0)
        feedback_frac = float(r.get("feedback_active_fraction") or 0.0)
        core_frac = float(r.get("feedback_core_coupling_applied_fraction") or 0.0)
        support = float(r.get("cumulative_support_budget_used_max") or 0.0)
        daughters = float(r.get("cumulative_daughter_count_max") or 0.0)
        out.append(
            {
                "batch": batch,
                "source_mode": source_mode,
                "source_root": rel(root),
                "name": name,
                "family": family_from_name(name),
                "anchor": anchor_from_name(name),
                "policy_cell": policy_from_name(name),
                "rerun": rerun_from_name(name),
                "xi": xi_z_from_name(name)[0],
                "z": xi_z_from_name(name)[1],
                "split_executed_count": split_count,
                "feedback_active_fraction": feedback_frac,
                "feedback_core_coupling_applied_fraction": core_frac,
                "cumulative_support_budget_used_max": support,
                "cumulative_daughter_count_max": daughters,
                "dt_hash_present": bool(str(r.get("dt_hash") or "").strip()),
                "regime": regime(split_count, feedback_frac),
            }
        )
    return out


def build_a2_rows() -> dict[str, dict[str, Any]]:
    roots = sorted(ROOT.glob("outputs/p22/S24f-a2-execute-*-1000steps-2026-04-07-r*"))
    by_name: dict[str, dict[str, Any]] = {}
    dup = 0
    for root in roots:
        if "t4-overlay" in root.name:
            continue
        for rec in load_rows_from_root(root, batch="A2", source_mode="homeostat_on"):
            k = rec["name"]
            if k in by_name:
                dup += 1
                continue
            by_name[k] = rec
    by_name["_dup_count"] = {"count": dup}
    return by_name


def build_b1_rows() -> list[dict[str, Any]]:
    roots = sorted(ROOT.glob("outputs/p22/S24f-b1-r*-*-execute-*-homeostatoff-1000steps-2026-04-08-r1"))
    out: list[dict[str, Any]] = []
    for root in roots:
        out.extend(load_rows_from_root(root, batch="B1", source_mode="homeostat_off"))
    return out


def build_c_rows() -> list[dict[str, Any]]:
    roots = sorted(ROOT.glob("outputs/p22/S24f-c-execute-pc*_anchor*-1000steps-2026-04-09-r1"))
    out: list[dict[str, Any]] = []
    for root in roots:
        out.extend(load_rows_from_root(root, batch="C", source_mode="domain_policy_sweep"))
    return out


def load_d0_buckets() -> dict[tuple[str, str, str], dict[str, str]]:
    payload = json.loads(D0_LEDGER.read_text(encoding="utf-8"))
    out: dict[tuple[str, str, str], dict[str, str]] = {}
    for e in payload.get("entries", []):
        key = (str(e["family"]), str(e["anchor"]), str(e["policy_cell"]))
        out[key] = {"bucket": str(e["bucket"]), "role": str(e["role"])}
    return out


def build_comparisons(
    a2_rows_by_name: dict[str, dict[str, Any]],
    b1_rows: list[dict[str, Any]],
    c_rows: list[dict[str, Any]],
    d0_bucket: dict[tuple[str, str, str], dict[str, str]],
) -> list[dict[str, Any]]:
    comps: list[dict[str, Any]] = []

    # A2 -> B1 comparisons (same case name)
    for b in b1_rows:
        name = b["name"]
        a = a2_rows_by_name.get(name)
        if not a:
            continue
        comps.append(
            {
                "comparison_id": f"A2_B1::{name}",
                "comparison_type": "A2_to_B1_homeostat_shift",
                "family": b["family"],
                "anchor": b["anchor"],
                "policy_cell": None,
                "matched_baseline_id": a["name"],
                "candidate_id": b["name"],
                "baseline": a,
                "candidate": b,
                "d0_bucket": None,
                "d0_role": None,
            }
        )

    # C policy contrasts vs pc2 baseline (same family/anchor/rerun/base-name)
    c_by_base: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for c in c_rows:
        base = base_key_without_policy(c["name"])
        policy = c["policy_cell"] or "unknown"
        c_by_base[base][policy] = c
    for base, by_pol in c_by_base.items():
        baseline = by_pol.get("pc2_adapt030")
        if not baseline:
            continue
        for policy, cand in by_pol.items():
            if policy == "pc2_adapt030":
                continue
            bucket = d0_bucket.get((cand["family"], cand["anchor"], policy), {})
            comps.append(
                {
                    "comparison_id": f"C_POLICY::{cand['name']}",
                    "comparison_type": "C_policy_vs_pc2_baseline",
                    "family": cand["family"],
                    "anchor": cand["anchor"],
                    "policy_cell": policy,
                    "matched_baseline_id": baseline["name"],
                    "candidate_id": cand["name"],
                    "baseline": baseline,
                    "candidate": cand,
                    "d0_bucket": bucket.get("bucket"),
                    "d0_role": bucket.get("role"),
                }
            )
    return comps


def enrich_scoring(comparisons: list[dict[str, Any]]) -> list[dict[str, Any]]:
    readbacks: list[float] = []
    geoms: list[float] = []
    competences: list[float] = []
    out: list[dict[str, Any]] = []
    for c in comparisons:
        b = c["baseline"]
        x = c["candidate"]
        rb_shift = abs(float(x["feedback_core_coupling_applied_fraction"]) - float(b["feedback_core_coupling_applied_fraction"]))
        geom_shift = abs(float(x["cumulative_support_budget_used_max"]) - float(b["cumulative_support_budget_used_max"])) + abs(
            float(x["cumulative_daughter_count_max"]) - float(b["cumulative_daughter_count_max"])
        )
        b_reg = regime_score(b["regime"])
        x_reg = regime_score(x["regime"])
        comp_shift = abs(x_reg - b_reg) + abs((1.0 if x["split_executed_count"] > 0 else 0.0) - (1.0 if b["split_executed_count"] > 0 else 0.0))
        bucket_weight = 1.0
        if c["d0_bucket"] == "primary_z2c_anchorb":
            bucket_weight = 1.25
        elif c["d0_bucket"] == "secondary_s6_unlock_contrast":
            bucket_weight = 1.15
        influence_score = rb_shift * (0.5 * geom_shift + comp_shift)
        weighted = influence_score * bucket_weight
        rec = {
            **c,
            "delta": {
                "readback_core_shift_abs": round(rb_shift, 6),
                "feedback_active_shift_abs": round(
                    abs(float(x["feedback_active_fraction"]) - float(b["feedback_active_fraction"])), 6
                ),
                "geometry_shift_proxy": round(geom_shift, 6),
                "competence_transition_score": round(comp_shift, 6),
                "baseline_regime": b["regime"],
                "candidate_regime": x["regime"],
                "baseline_strict_row_class": "1/1" if b["split_executed_count"] > 0 else "0/1",
                "candidate_strict_row_class": "1/1" if x["split_executed_count"] > 0 else "0/1",
            },
            "scoring": {
                "bucket_weight": bucket_weight,
                "influence_score_raw": round(influence_score, 6),
                "influence_score_weighted": round(weighted, 6),
            },
        }
        readbacks.append(rb_shift)
        geoms.append(geom_shift)
        competences.append(comp_shift)
        out.append(rec)

    rb_q50 = percentile(readbacks, 0.5)
    rb_q75 = percentile(readbacks, 0.75)
    g_q50 = percentile(geoms, 0.5)
    g_q75 = percentile(geoms, 0.75)
    c_q75 = percentile(competences, 0.75)

    for rec in out:
        rb = rec["delta"]["readback_core_shift_abs"]
        g = rec["delta"]["geometry_shift_proxy"]
        cp = rec["delta"]["competence_transition_score"]
        if rb >= rb_q75 and (g >= g_q75 or cp >= c_q75):
            label = "readback_geometry_coupled"
        elif g >= g_q75 and rb < rb_q50:
            label = "geometry_reorganized_without_readback_dominance"
        elif rb >= rb_q75 and g < g_q50:
            label = "readback_shift_without_major_geometry_effect"
        else:
            label = "mixed_or_null"
        rec["mechanism_label"] = label
    return out


def summarize(scored: list[dict[str, Any]]) -> dict[str, Any]:
    ranked = sorted(scored, key=lambda r: r["scoring"]["influence_score_weighted"], reverse=True)
    top = ranked[:30]
    # Unique (rerun-collapsed) shortlist: keep best scoring row per candidate base key.
    best_by_key: dict[str, dict[str, Any]] = {}
    for r in ranked:
        ckey = key_without_rerun(str(r["candidate_id"]))
        prev = best_by_key.get(ckey)
        if prev is None or r["scoring"]["influence_score_weighted"] > prev["scoring"]["influence_score_weighted"]:
            best_by_key[ckey] = r
    ranked_unique = sorted(best_by_key.values(), key=lambda r: r["scoring"]["influence_score_weighted"], reverse=True)
    top_unique = ranked_unique[:30]

    fam_anchor: dict[str, Any] = {}
    fam_anchor_group: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in ranked:
        fam_anchor_group[(r["family"], r["anchor"])].append(r)
    for (f, a), rows in sorted(fam_anchor_group.items()):
        vals = [x["scoring"]["influence_score_weighted"] for x in rows]
        labels = Counter(x["mechanism_label"] for x in rows)
        fam_anchor[f"{f}::{a}"] = {
            "count": len(rows),
            "mean_influence_score_weighted": round(sum(vals) / len(vals), 6),
            "max_influence_score_weighted": round(max(vals), 6),
            "label_counts": dict(labels),
        }

    batch_group: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in ranked:
        batch_group[r["comparison_type"]].append(r)
    batch_summary = {}
    for b, rows in batch_group.items():
        vals = [x["scoring"]["influence_score_weighted"] for x in rows]
        batch_summary[b] = {
            "count": len(rows),
            "mean_influence_score_weighted": round(sum(vals) / len(vals), 6),
            "max_influence_score_weighted": round(max(vals), 6),
            "top_labels": dict(Counter(x["mechanism_label"] for x in rows)),
        }

    shortlist = [
        {
            "comparison_id": r["comparison_id"],
            "comparison_type": r["comparison_type"],
            "family": r["family"],
            "anchor": r["anchor"],
            "policy_cell": r["policy_cell"],
            "matched_baseline_id": r["matched_baseline_id"],
            "candidate_id": r["candidate_id"],
            "mechanism_label": r["mechanism_label"],
            "influence_score_weighted": r["scoring"]["influence_score_weighted"],
            "d0_bucket": r["d0_bucket"],
        }
        for r in top
    ]
    shortlist_unique = [
        {
            "comparison_id": r["comparison_id"],
            "comparison_type": r["comparison_type"],
            "family": r["family"],
            "anchor": r["anchor"],
            "policy_cell": r["policy_cell"],
            "matched_baseline_id": r["matched_baseline_id"],
            "candidate_id": r["candidate_id"],
            "mechanism_label": r["mechanism_label"],
            "influence_score_weighted": r["scoring"]["influence_score_weighted"],
            "d0_bucket": r["d0_bucket"],
            "candidate_base_key": key_without_rerun(str(r["candidate_id"])),
        }
        for r in top_unique
    ]

    return {
        "comparisons_total": len(ranked),
        "top_n": len(top),
        "ranked_top": shortlist,
        "comparisons_unique_total": len(ranked_unique),
        "top_unique_n": len(top_unique),
        "ranked_top_unique": shortlist_unique,
        "family_anchor_summary": fam_anchor,
        "batch_summary": batch_summary,
    }


def build_md(payload: dict[str, Any]) -> str:
    s = payload["summary"]
    lines: list[str] = []
    lines.append("# 24F-D readback influence atlas (`20.13`, v1)")
    lines.append("")
    lines.append("Status:")
    lines.append(f"- `comparisons_total={s['comparisons_total']}`")
    lines.append(f"- `top_n={s['top_n']}`")
    lines.append(f"- `comparisons_unique_total={s['comparisons_unique_total']}`")
    lines.append(f"- `top_unique_n={s['top_unique_n']}`")
    lines.append("")
    lines.append("## Batch summary")
    lines.append("| comparison_type | count | mean_score | max_score |")
    lines.append("|---|---:|---:|---:|")
    for b, row in s["batch_summary"].items():
        lines.append(
            f"| `{b}` | {row['count']} | {row['mean_influence_score_weighted']:.3f} | {row['max_influence_score_weighted']:.3f} |"
        )
    lines.append("")
    lines.append("## Top ranked influence candidates")
    lines.append("| rank | family | anchor | policy | type | score | label |")
    lines.append("|---:|---|---|---|---|---:|---|")
    for i, r in enumerate(s["ranked_top"][:20], start=1):
        lines.append(
            f"| {i} | `{r['family']}` | `{r['anchor']}` | `{r['policy_cell'] or '-'}` | "
            f"`{r['comparison_type']}` | {r['influence_score_weighted']:.3f} | `{r['mechanism_label']}` |"
        )
    lines.append("")
    lines.append("## Top unique influence candidates (rerun-collapsed)")
    lines.append("| rank | family | anchor | policy | type | score | label |")
    lines.append("|---:|---|---|---|---|---:|---|")
    for i, r in enumerate(s["ranked_top_unique"][:20], start=1):
        lines.append(
            f"| {i} | `{r['family']}` | `{r['anchor']}` | `{r['policy_cell'] or '-'}` | "
            f"`{r['comparison_type']}` | {r['influence_score_weighted']:.3f} | `{r['mechanism_label']}` |"
        )
    lines.append("")
    lines.append("Interpretation lock:")
    lines.append("- ranking is based on coupled readback-shift + geometry/competence transition proxies, not positivity alone.")
    lines.append("- primary/secondary D0 buckets are preserved via weighting and labels; controls remain calibration rows.")
    lines.append("- this is bounded quasi-causal prioritization and does not promote topology-stage claims.")
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    a2 = build_a2_rows()
    dup_count = int((a2.get("_dup_count") or {}).get("count", 0))
    a2_clean = {k: v for k, v in a2.items() if not k.startswith("_")}
    b1 = build_b1_rows()
    c = build_c_rows()
    d0 = load_d0_buckets()

    comps = build_comparisons(a2_clean, b1, c, d0)
    scored = enrich_scoring(comps)
    summary = summarize(scored)

    payload = {
        "schema_id": "p24f_d_20_13_readback_influence_atlas_v1",
        "generated_at_utc": now_utc(),
        "scope": {"lane": "explore_only", "non_promotion": True, "phase": "24f_d_cross_batch_readback_influence_atlas"},
        "inputs": {
            "a2_execute_roots_glob": "outputs/p22/S24f-a2-execute-*-1000steps-2026-04-07-r*",
            "b1_execute_roots_glob": "outputs/p22/S24f-b1-r*-*-execute-*-homeostatoff-1000steps-2026-04-08-r1",
            "c_execute_roots_glob": "outputs/p22/S24f-c-execute-pc*_anchor*-1000steps-2026-04-09-r1",
            "d0_ledger_json": rel(D0_LEDGER),
            "a2_duplicate_case_names_skipped": dup_count,
        },
        "summary": summary,
        "comparisons": scored,
    }

    json_path = OUT_DIR / "p24f_d_20_13_readback_influence_atlas_v1.json"
    md_path = OUT_DIR / "p24f_d_20_13_readback_influence_atlas_v1.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    md_path.write_text(build_md(payload), encoding="utf-8")
    print(f"wrote_json={rel(json_path)}")
    print(f"wrote_md={rel(md_path)}")
    print(f"comparisons_total={summary['comparisons_total']}")


if __name__ == "__main__":
    main()
