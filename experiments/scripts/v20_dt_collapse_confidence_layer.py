#!/usr/bin/env python3
"""Paper-20 S103 descriptive confidence layer for Route-B dt-collapse pairs (explore-only)."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from typing import Any, Iterable, Mapping

import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

ROUTEB_SCHEMA_ID = "v20_dt_collapse_routeb_evaluability_report_v1"
STABILITY_SCHEMA_ID = "v20_dt_collapse_routeb_window_stability_v1"
OUTPUT_SCHEMA_ID = "v20_dt_collapse_confidence_layer_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _require_schema(payload: Mapping[str, Any], *, expected: str, label: str) -> None:
    actual = str(payload.get("schema_id") or "")
    if actual != expected:
        raise ValueError(f"Unexpected schema for {label}: {actual!r}; expected {expected!r}")


def _quantile(values: list[float], q: float) -> float:
    if not values:
        raise ValueError("quantile requires non-empty values")
    vals = sorted(values)
    if len(vals) == 1:
        return float(vals[0])
    p = min(max(float(q), 0.0), 1.0) * (len(vals) - 1)
    lo = int(p)
    hi = min(lo + 1, len(vals) - 1)
    frac = p - lo
    return float(vals[lo] * (1.0 - frac) + vals[hi] * frac)


def _resample_with_replacement(rng: random.Random, values: list[float], n: int) -> list[float]:
    return [values[rng.randrange(0, len(values))] for _ in range(n)]


def _bootstrap_mean_diff(
    *,
    rng: random.Random,
    a: list[float],
    b: list[float],
    resamples: int,
) -> tuple[float, float, float]:
    draws: list[float] = []
    for _ in range(int(resamples)):
        aa = _resample_with_replacement(rng, a, len(a))
        bb = _resample_with_replacement(rng, b, len(b))
        draws.append(float(mean(aa) - mean(bb)))
    ci_low = _quantile(draws, 0.025)
    ci_high = _quantile(draws, 0.975)
    prob_gt_zero = float(sum(1 for d in draws if d > 0.0) / len(draws))
    return (ci_low, ci_high, prob_gt_zero)


def _permutation_pvalue_mean_diff(
    *,
    rng: random.Random,
    a: list[float],
    b: list[float],
    resamples: int,
) -> float:
    observed = abs(float(mean(a) - mean(b)))
    pooled = list(a) + list(b)
    n_a = len(a)
    exceed = 0
    for _ in range(int(resamples)):
        perm = list(pooled)
        rng.shuffle(perm)
        aa = perm[:n_a]
        bb = perm[n_a:]
        diff = abs(float(mean(aa) - mean(bb)))
        if diff >= observed:
            exceed += 1
    return float((exceed + 1) / (resamples + 1))


def _confidence_label(*, ci_low: float, pvalue: float) -> str:
    if (ci_low > 0.0) and (pvalue < 0.01):
        return "strong_descriptive"
    if (ci_low > 0.0) and (pvalue < 0.05):
        return "moderate_descriptive"
    if ci_low > 0.0:
        return "weak_descriptive"
    return "indeterminate"


def _build_markdown(payload: Mapping[str, Any]) -> str:
    lines = [
        "# Paper-20 S103 descriptive confidence layer",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- schema_id: `{payload['schema_id']}`",
        "",
        "## Pair confidence rows",
    ]
    for row in payload.get("pair_confidence_rows", []):
        if not isinstance(row, Mapping):
            continue
        lines.append(
            "- "
            + str(row.get("pair_label"))
            + f": n_a={row.get('n_a')}, n_b={row.get('n_b')}, "
            + f"mean_diff={row.get('mean_diff_a_minus_b'):.6f}, "
            + f"bootstrap_ci95=[{row.get('bootstrap_ci95_low'):.6f},{row.get('bootstrap_ci95_high'):.6f}], "
            + f"perm_p={row.get('permutation_pvalue_two_sided'):.6f}, "
            + f"label={row.get('confidence_label')}"
        )
    lines.extend(
        [
            "",
            "## Summary",
            f"- all_pairs_positive_mean_diff: `{payload['summary']['all_pairs_positive_mean_diff']}`",
            f"- all_pairs_ci95_excludes_zero: `{payload['summary']['all_pairs_ci95_excludes_zero']}`",
            f"- all_pairs_perm_p_lt_0p05: `{payload['summary']['all_pairs_perm_p_lt_0p05']}`",
            "",
            "## Non-promotion",
            f"- no_switch_events_regime: `{payload['section12_watchlist']['no_switch_events_regime']}`",
            f"- spark/tension promotion gated: `{payload['non_promotion_contract']['spark_tension_promotion_gated']}`",
            "",
        ]
    )
    return "\n".join(lines)


def build_confidence_report(
    *,
    routeb_payload: Mapping[str, Any],
    routeb_path: Path,
    stability_payload: Mapping[str, Any],
    stability_path: Path,
    bootstrap_resamples: int,
    permutation_resamples: int,
    random_seed: int,
) -> dict[str, Any]:
    _require_schema(routeb_payload, expected=ROUTEB_SCHEMA_ID, label="routeb")
    _require_schema(stability_payload, expected=STABILITY_SCHEMA_ID, label="stability")

    rows_any = stability_payload.get("rows")
    if not isinstance(rows_any, list):
        raise ValueError("stability payload missing rows")

    grouped: dict[tuple[str, str], list[float]] = {}
    for row in rows_any:
        if not isinstance(row, Mapping):
            continue
        cell = str(row.get("cell") or "")
        family = str(row.get("family") or "")
        ratio = row.get("dt_ratio")
        if not isinstance(ratio, (int, float)) or isinstance(ratio, bool):
            continue
        key = (cell, family)
        grouped.setdefault(key, []).append(float(ratio))

    pair_specs = [
        ("cell1_dip_vs_control", "cell1", "dip", "control"),
        ("cell1_dip_vs_shift", "cell1", "dip", "shift"),
        ("cell4_dip_vs_control", "cell4", "dip", "control"),
        ("cell4_dip_vs_shift", "cell4", "dip", "shift"),
    ]

    rng = random.Random(int(random_seed))
    pair_rows: list[dict[str, Any]] = []
    for pair_label, cell, fam_a, fam_b in pair_specs:
        a = list(grouped.get((cell, fam_a), []))
        b = list(grouped.get((cell, fam_b), []))
        if not a or not b:
            pair_rows.append(
                {
                    "pair_label": pair_label,
                    "cell": cell,
                    "family_a": fam_a,
                    "family_b": fam_b,
                    "status": "insufficient",
                    "missing_fields": ["missing_family_values"],
                }
            )
            continue
        m_a = float(mean(a))
        m_b = float(mean(b))
        mean_diff = float(m_a - m_b)
        med_diff = float(median(a) - median(b))
        ci_low, ci_high, prob_gt_zero = _bootstrap_mean_diff(
            rng=rng,
            a=a,
            b=b,
            resamples=int(bootstrap_resamples),
        )
        p_perm = _permutation_pvalue_mean_diff(
            rng=rng,
            a=a,
            b=b,
            resamples=int(permutation_resamples),
        )
        pair_rows.append(
            {
                "pair_label": pair_label,
                "cell": cell,
                "family_a": fam_a,
                "family_b": fam_b,
                "status": "computed",
                "n_a": len(a),
                "n_b": len(b),
                "mean_a": m_a,
                "mean_b": m_b,
                "median_a": float(median(a)),
                "median_b": float(median(b)),
                "mean_diff_a_minus_b": mean_diff,
                "median_diff_a_minus_b": med_diff,
                "bootstrap_resamples": int(bootstrap_resamples),
                "bootstrap_ci95_low": float(ci_low),
                "bootstrap_ci95_high": float(ci_high),
                "bootstrap_prob_diff_gt_zero": float(prob_gt_zero),
                "permutation_resamples": int(permutation_resamples),
                "permutation_pvalue_two_sided": float(p_perm),
                "confidence_label": _confidence_label(ci_low=ci_low, pvalue=p_perm),
                "descriptive_only": True,
                "missing_fields": [],
            }
        )

    computed_rows = [r for r in pair_rows if r.get("status") == "computed"]
    all_positive = all(float(r["mean_diff_a_minus_b"]) > 0.0 for r in computed_rows) if computed_rows else False
    all_ci_excludes_zero = all(float(r["bootstrap_ci95_low"]) > 0.0 for r in computed_rows) if computed_rows else False
    all_perm_lt_0p05 = all(float(r["permutation_pvalue_two_sided"]) < 0.05 for r in computed_rows) if computed_rows else False

    routeb_watch = routeb_payload.get("section12_watchlist")
    no_switch = "unknown"
    if isinstance(routeb_watch, Mapping):
        no_switch = "warn" if True else "unknown"
    # Route-B branch is explicitly no-switch/non-promoting in S100.
    no_switch = "warn"

    non_promotion_contract = {
        "spark_tension_promotion_gated": True,
        "descriptive_confidence_only": True,
        "status": "active",
    }

    section11 = {
        "computed_or_insufficient_rows_only_hard_check_pass": all(
            str(r.get("status") or "") in {"computed", "insufficient"} for r in pair_rows
        ),
        "computed_rows_have_stats_hard_check_pass": all(
            (r.get("status") != "computed")
            or (
                isinstance(r.get("mean_diff_a_minus_b"), (int, float))
                and isinstance(r.get("bootstrap_ci95_low"), (int, float))
                and isinstance(r.get("bootstrap_ci95_high"), (int, float))
                and isinstance(r.get("permutation_pvalue_two_sided"), (int, float))
            )
            for r in pair_rows
        ),
        "non_promotion_contract_present_hard_check_pass": bool(non_promotion_contract),
    }
    section12 = {
        "no_switch_events_regime": no_switch,
        "small_sample_sizes_present": (
            "warn" if any((r.get("status") == "computed" and (int(r.get("n_a") or 0) < 5 or int(r.get("n_b") or 0) < 5)) for r in pair_rows) else "ok"
        ),
        "indeterminate_confidence_rows_present": (
            "warn" if any((r.get("status") == "computed" and str(r.get("confidence_label") or "") == "indeterminate") for r in pair_rows) else "ok"
        ),
    }

    payload: dict[str, Any] = {
        "schema_id": OUTPUT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Paper-20 S103 descriptive confidence layer (bootstrap/permutation, non-promoting)"
        ),
        "confidence_policy_id": "v20_dt_collapse_descriptive_confidence_bootstrap_permutation_v1",
        "inputs": {
            "routeb_evaluability_report_path": str(routeb_path),
            "routeb_evaluability_report_hash_sha256": f"sha256:{_sha256_path(routeb_path)}",
            "routeb_window_stability_report_path": str(stability_path),
            "routeb_window_stability_report_hash_sha256": f"sha256:{_sha256_path(stability_path)}",
        },
        "analysis_parameters": {
            "bootstrap_resamples": int(bootstrap_resamples),
            "permutation_resamples": int(permutation_resamples),
            "random_seed": int(random_seed),
            "effect_metric": "mean_diff_of_dt_ratio_a_minus_b",
            "ci_level": 0.95,
        },
        "pair_confidence_rows": pair_rows,
        "summary": {
            "computed_pair_count": len(computed_rows),
            "insufficient_pair_count": len(pair_rows) - len(computed_rows),
            "all_pairs_positive_mean_diff": bool(all_positive),
            "all_pairs_ci95_excludes_zero": bool(all_ci_excludes_zero),
            "all_pairs_perm_p_lt_0p05": bool(all_perm_lt_0p05),
            "confidence_layer_scope": "descriptive_non_promoting",
        },
        "non_promotion_contract": non_promotion_contract,
        "section11_checks": section11,
        "section12_watchlist": section12,
    }
    return payload


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Build S103 descriptive confidence report.")
    p.add_argument("--routeb-evaluability-report", type=Path, required=True)
    p.add_argument("--routeb-window-stability-report", type=Path, required=True)
    p.add_argument("--bootstrap-resamples", type=int, default=4000)
    p.add_argument("--permutation-resamples", type=int, default=4000)
    p.add_argument("--random-seed", type=int, default=20260306)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    routeb_path = _resolve(args.routeb_evaluability_report, repo_root=repo_root)
    stability_path = _resolve(args.routeb_window_stability_report, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    payload = build_confidence_report(
        routeb_payload=_load_json(routeb_path),
        routeb_path=routeb_path,
        stability_payload=_load_json(stability_path),
        stability_path=stability_path,
        bootstrap_resamples=int(args.bootstrap_resamples),
        permutation_resamples=int(args.permutation_resamples),
        random_seed=int(args.random_seed),
    )
    md = _build_markdown(payload)
    out_json = out_dir / "reports" / "dt_collapse_confidence_layer_v1.json"
    out_md = out_dir / "reports" / "dt_collapse_confidence_layer_v1.md"
    _write_json(out_json, payload)
    _write_text(out_md, md)
    print(
        json.dumps(
            {
                "status": "ok",
                "artifact": "dt_collapse_confidence_layer_v1",
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
