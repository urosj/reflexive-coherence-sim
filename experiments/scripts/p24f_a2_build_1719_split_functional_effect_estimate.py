#!/usr/bin/env python3
"""Build 24F 17.19H artifact: split-functional effect estimate (bounded quasi-causal)."""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_P4_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-prepare-execute-paired-deltas-2026-04-08-r1/reports/p24f_17_19_a2_prepare_execute_paired_deltas_v1.json"
DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-split-functional-effect-2026-04-08-r1"

PREP_FEATURES = [
    "prepare_first_exec_eligible_step",
    "prepare_exec_eligible_fraction",
    "prepare_late_decay_ratio",
    "prepare_oscillation_sign_changes_norm",
]

OUTCOME_FEATURES = [
    "feedback_active_fraction_trace",
    "feedback_episode_longest",
    "delta_mean_C_mass_exec_minus_prepare_mean",
    "delta_mean_C_max_exec_minus_prepare_mean",
    "delta_mean_Rg_C_exec_minus_prepare_mean",
    "delta_mean_p2r_C_exec_minus_prepare_mean",
]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--p4-report", default=str(DEFAULT_P4_REPORT))
    p.add_argument("--out-root", default=DEFAULT_OUT)
    p.add_argument("--k-neighbors", type=int, default=3)
    return p.parse_args()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path.resolve())


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _mean_or_none(values: list[float | int | None]) -> float | None:
    vals = [float(v) for v in values if v is not None]
    return float(mean(vals)) if vals else None


def _counter_dict(counter: Counter[Any]) -> dict[str, int]:
    return {str(k): int(v) for k, v in sorted(counter.items(), key=lambda kv: str(kv[0]))}


def _std(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    m = mean(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


def _pooled_std(x: list[float], y: list[float]) -> float:
    if len(x) < 2 or len(y) < 2:
        return 0.0
    sx = _std(x)
    sy = _std(y)
    nx = len(x)
    ny = len(y)
    denom = max(nx + ny - 2, 1)
    v = (((nx - 1) * (sx**2)) + ((ny - 1) * (sy**2))) / denom
    return math.sqrt(max(v, 0.0))


def _smd(x: list[float], y: list[float]) -> float | None:
    if not x or not y:
        return None
    ps = _pooled_std(x, y)
    if ps <= 0.0:
        return 0.0
    return (mean(x) - mean(y)) / ps


def _distance(a: dict[str, Any], b: dict[str, Any], scales: dict[str, float]) -> float:
    total = 0.0
    used = 0
    for f in PREP_FEATURES:
        av = a.get(f)
        bv = b.get(f)
        if av is None or bv is None:
            continue
        s = scales.get(f, 1.0) or 1.0
        d = (float(av) - float(bv)) / s
        total += d * d
        used += 1
    if used == 0:
        return float("inf")
    return math.sqrt(total / used)


def _row_key(r: dict[str, Any]) -> tuple[str, str, str, str, int]:
    return (
        str(r.get("family_label")),
        str(r.get("anchor")),
        str(r.get("xi")),
        str(r.get("z")),
        int(r.get("rerun") or 0),
    )


def _match_group(t: dict[str, Any], c: dict[str, Any]) -> str:
    if str(t.get("family_label")) == str(c.get("family_label")) and str(t.get("anchor")) == str(c.get("anchor")):
        return "same_family_anchor"
    if str(t.get("family_label")) == str(c.get("family_label")):
        return "same_family"
    return "global"


def main() -> None:
    args = parse_args()
    p4_path = Path(args.p4_report).resolve()
    if not p4_path.exists():
        raise FileNotFoundError(p4_path)
    k = max(int(args.k_neighbors), 1)

    p4 = _read_json(p4_path)
    runs = p4.get("run_rows") or []
    if not runs:
        raise RuntimeError("p4 report missing run_rows")

    treated = [
        r
        for r in runs
        if str(r.get("run_regime_class")) == "sustained_single_episode"
        and str(r.get("strict_status")) == "2/2"
    ]
    controls = [
        r
        for r in runs
        if str(r.get("run_regime_class")) == "no_feedback_regime"
        and str(r.get("strict_status")) == "0/2"
    ]

    if not treated or not controls:
        raise RuntimeError("insufficient treated/control rows for effect estimate")

    # scaling for distance
    scales: dict[str, float] = {}
    for f in PREP_FEATURES:
        vals = [float(r.get(f)) for r in runs if r.get(f) is not None]
        s = _std(vals) if len(vals) >= 2 else 0.0
        scales[f] = s if s > 0 else 1.0

    treated_rows: list[dict[str, Any]] = []
    matched_pairs: list[dict[str, Any]] = []
    all_distances: list[float] = []
    match_group_counts: Counter[str] = Counter()

    for t in treated:
        # hierarchical candidate sets: same family+anchor, same family, global
        cands_1 = [
            c
            for c in controls
            if str(c.get("family_label")) == str(t.get("family_label"))
            and str(c.get("anchor")) == str(t.get("anchor"))
        ]
        cands_2 = [
            c
            for c in controls
            if str(c.get("family_label")) == str(t.get("family_label"))
        ]
        if cands_1:
            selected_pool = cands_1
            pool_label = "same_family_anchor"
        elif cands_2:
            selected_pool = cands_2
            pool_label = "same_family"
        else:
            selected_pool = controls
            pool_label = "global"

        scored = []
        for c in selected_pool:
            d = _distance(t, c, scales)
            if math.isfinite(d):
                scored.append((d, c))
        scored.sort(key=lambda x: x[0])
        picked = scored[: min(k, len(scored))]

        ctrl_means: dict[str, float | None] = {}
        effects: dict[str, float | None] = {}
        for f in OUTCOME_FEATURES:
            cmean = _mean_or_none([p[1].get(f) for p in picked])
            ctrl_means[f] = cmean
            tv = t.get(f)
            effects[f] = (float(tv) - float(cmean)) if (tv is not None and cmean is not None) else None

        pair_keys: list[tuple[str, str, str, str, int]] = []
        for d, c in picked:
            g = _match_group(t, c)
            match_group_counts[g] += 1
            all_distances.append(float(d))
            ckey = _row_key(c)
            pair_keys.append(ckey)
            matched_pairs.append(
                {
                    "treated_key": _row_key(t),
                    "control_key": ckey,
                    "distance": float(d),
                    "group": g,
                }
            )

        trow = {
            "treated_key": _row_key(t),
            "family_label": t.get("family_label"),
            "anchor": t.get("anchor"),
            "xi": t.get("xi"),
            "z": t.get("z"),
            "rerun": t.get("rerun"),
            "match_pool_label": pool_label,
            "matched_control_count": len(picked),
            "matched_control_keys": pair_keys,
            "distance_mean": _mean_or_none([p[0] for p in picked]),
            "distance_max": max([p[0] for p in picked]) if picked else None,
            "prepare_signature": {f: t.get(f) for f in PREP_FEATURES},
            "treated_outcomes": {f: t.get(f) for f in OUTCOME_FEATURES},
            "matched_control_outcome_means": ctrl_means,
            "estimated_effects": effects,
        }
        treated_rows.append(trow)

    # overall ATT
    att: dict[str, float | None] = {}
    for f in OUTCOME_FEATURES:
        att[f] = _mean_or_none([r["estimated_effects"].get(f) for r in treated_rows])

    # family-specific ATT
    att_by_family: dict[str, dict[str, Any]] = {}
    for fam in sorted(set(str(r.get("family_label")) for r in treated_rows)):
        fam_rows = [r for r in treated_rows if str(r.get("family_label")) == fam]
        fam_att = {f: _mean_or_none([r["estimated_effects"].get(f) for r in fam_rows]) for f in OUTCOME_FEATURES}
        att_by_family[fam] = {
            "treated_count": len(fam_rows),
            "att": fam_att,
        }

    # balance before/after matching on prepare features
    treated_vals = {f: [float(r.get(f)) for r in treated if r.get(f) is not None] for f in PREP_FEATURES}
    control_vals = {f: [float(r.get(f)) for r in controls if r.get(f) is not None] for f in PREP_FEATURES}

    # matched controls with repetition from pairs
    controls_by_key = {_row_key(c): c for c in controls}
    matched_control_rows = [controls_by_key[p["control_key"]] for p in matched_pairs if p["control_key"] in controls_by_key]
    matched_vals = {
        f: [float(r.get(f)) for r in matched_control_rows if r.get(f) is not None] for f in PREP_FEATURES
    }

    balance = {}
    for f in PREP_FEATURES:
        before = _smd(treated_vals[f], control_vals[f])
        after = _smd(treated_vals[f], matched_vals[f])
        balance[f] = {
            "treated_mean": _mean_or_none(treated_vals[f]),
            "control_mean_before": _mean_or_none(control_vals[f]),
            "control_mean_after": _mean_or_none(matched_vals[f]),
            "smd_before": before,
            "smd_after": after,
            "abs_smd_before": abs(before) if before is not None else None,
            "abs_smd_after": abs(after) if after is not None else None,
            "improved_abs_smd": (
                (abs(after) < abs(before)) if (before is not None and after is not None) else None
            ),
        }

    abs_before = [v["abs_smd_before"] for v in balance.values() if v["abs_smd_before"] is not None]
    abs_after = [v["abs_smd_after"] for v in balance.values() if v["abs_smd_after"] is not None]
    mean_abs_before = _mean_or_none(abs_before)
    mean_abs_after = _mean_or_none(abs_after)

    same_family_matches = sum(1 for p in matched_pairs if p["group"] in {"same_family_anchor", "same_family"})
    same_anchor_matches = sum(1 for p in matched_pairs if p["group"] == "same_family_anchor")
    total_matches = len(matched_pairs)

    distance_summary = {
        "count": len(all_distances),
        "mean": _mean_or_none(all_distances),
        "median": (float(median(all_distances)) if all_distances else None),
        "p90": (
            sorted(all_distances)[int(0.9 * (len(all_distances) - 1))]
            if all_distances
            else None
        ),
        "max": (max(all_distances) if all_distances else None),
    }

    checks = {
        "run_rows_148": len(runs) == 148,
        "treated_rows_28": len(treated) == 28,
        "control_rows_120": len(controls) == 120,
        "all_treated_matched": all(r["matched_control_count"] > 0 for r in treated_rows),
        "matched_pair_count_expected": len(matched_pairs) == len(treated) * min(k, max(1, len(controls))),
        "balance_summary_available": mean_abs_before is not None and mean_abs_after is not None,
        "all_pass": False,
    }
    # Expected matched count with current pool hierarchy: exactly k per treated (controls are plentiful).
    checks["matched_pair_count_expected"] = len(matched_pairs) == len(treated) * k
    checks["all_pass"] = (
        checks["run_rows_148"]
        and checks["treated_rows_28"]
        and checks["control_rows_120"]
        and checks["all_treated_matched"]
        and checks["matched_pair_count_expected"]
        and checks["balance_summary_available"]
    )

    report = {
        "schema_id": "p24f_17_19_a2_split_functional_effect_estimate_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "phase": "24f_17_19h_post_a2_split_functional_effect_estimate",
            "question": "among similar prepare signatures, how large is divergence associated with sustained split-functional regime vs dark regime",
            "non_promotion": True,
            "bounded_interpretation": "quasi-causal / bounded counterfactual-style read only; no causal promotion without dedicated intervention design",
        },
        "inputs": {
            "p4_report": _rel(p4_path),
            "matching": {
                "treated_definition": "run_regime_class=sustained_single_episode AND strict_status=2/2",
                "control_definition": "run_regime_class=no_feedback_regime AND strict_status=0/2",
                "k_neighbors": k,
                "distance_features": PREP_FEATURES,
                "distance_scaling": "feature std over full run set",
                "hierarchy": [
                    "same_family_anchor",
                    "same_family",
                    "global",
                ],
            },
        },
        "outputs": {
            "run_count": len(runs),
            "treated_count": len(treated),
            "control_count": len(controls),
            "matched_pair_count": len(matched_pairs),
            "match_group_distribution": _counter_dict(match_group_counts),
            "match_same_family_share": (same_family_matches / total_matches) if total_matches else None,
            "match_same_anchor_share": (same_anchor_matches / total_matches) if total_matches else None,
            "distance_summary": distance_summary,
            "att_overall": att,
            "att_by_family": att_by_family,
            "prepare_balance": {
                "per_feature": balance,
                "mean_abs_smd_before": mean_abs_before,
                "mean_abs_smd_after": mean_abs_after,
                "improved": (
                    (mean_abs_after < mean_abs_before)
                    if (mean_abs_before is not None and mean_abs_after is not None)
                    else None
                ),
            },
        },
        "treated_rows": treated_rows,
        "matched_pairs": matched_pairs,
        "checks": checks,
        "interpretation_note": {
            "focus": "bounded estimate of split-functional regime impact on execute divergence among matched prepare signatures",
            "bounded": "quasi-causal / bounded counterfactual-style read only; no causal promotion without dedicated intervention design",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    json_path = reports / "p24f_17_19_a2_split_functional_effect_estimate_v1.json"
    md_path = reports / "p24f_17_19_a2_split_functional_effect_estimate_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    md: list[str] = []
    md.append("# 24F 17.19H - Split-Functional Effect Estimate (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={checks['all_pass']}")
    md.append(f"- run_count={report['outputs']['run_count']}")
    md.append(f"- treated_count={report['outputs']['treated_count']}")
    md.append(f"- control_count={report['outputs']['control_count']}")
    md.append(f"- matched_pair_count={report['outputs']['matched_pair_count']}")
    md.append(f"- match_group_distribution={json.dumps(report['outputs']['match_group_distribution'], sort_keys=True)}")
    md.append(
        f"- mean_abs_smd_before={report['outputs']['prepare_balance']['mean_abs_smd_before']}, mean_abs_smd_after={report['outputs']['prepare_balance']['mean_abs_smd_after']}"
    )
    md.append("")
    md.append("ATT overall:")
    for f in OUTCOME_FEATURES:
        md.append(f"- {f}: {att.get(f)}")
    md.append("")
    md.append("ATT by family:")
    for fam, payload in (report["outputs"]["att_by_family"] or {}).items():
        md.append(f"- {fam}: treated_count={payload.get('treated_count')}, att={json.dumps(payload.get('att') or {}, sort_keys=True)}")
    md.append("")
    md.append("Interpretation note:")
    md.append(f"- {report['interpretation_note']['focus']}")
    md.append(f"- {report['interpretation_note']['bounded']}")
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"[ok] wrote {json_path}")
    print(f"[ok] wrote {md_path}")
    print(f"[ok] checks.all_pass={checks['all_pass']}")


if __name__ == "__main__":
    main()
