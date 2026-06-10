from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP21_SUMMARY = ROOT / "experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json"
DEFAULT_STEP22_SUMMARY = ROOT / "experiments/configs/p28_step22_true_l1_flux_on_geometry_qualified_targets_summary_v1.json"
DEFAULT_STEP24_SUMMARY = ROOT / "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
DEFAULT_STEP27_SUMMARY = ROOT / "experiments/configs/p28_step27_l1r_closeout_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step28-l1r-generalization-probe-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step28_l1r_generalization_probe_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build P28 Step 28 L1r generalization/global-L1 boundary probe.")
    parser.add_argument("--step21-summary", default=str(DEFAULT_STEP21_SUMMARY))
    parser.add_argument("--step22-summary", default=str(DEFAULT_STEP22_SUMMARY))
    parser.add_argument("--step24-summary", default=str(DEFAULT_STEP24_SUMMARY))
    parser.add_argument("--step27-summary", default=str(DEFAULT_STEP27_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    return parser.parse_args()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _rel(path: Path | str) -> str:
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _seed_from_run_id(run_id: str) -> str:
    marker = "seed"
    if marker not in run_id:
        return "unknown"
    return run_id.rsplit(marker, 1)[-1]


def _mean(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)


def _step22_rows(step22: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for row in step22.get("top_qualified_pairs", []):
        if row.get("geometry_qualification", {}).get("step21_region_id"):
            rows.append(row)
    if rows:
        return rows
    return [
        row
        for row in step22.get("rows", [])
        if row.get("geometry_qualification", {}).get("real_passed_geometry_qualification")
        or row.get("geometry_status") == "pass"
    ]


def _active_null_rows(step24: dict[str, Any]) -> list[dict[str, Any]]:
    return [row for row in step24.get("rows", []) if row.get("active_null_status") == "available"]


def _win(row: dict[str, Any], margin: str) -> bool:
    return bool(
        row.get(f"flux_real_beats_active_null_{margin}")
        or row.get(f"flux_real_beats_local_null_{margin}")
    )


def _summarize_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    region_ids = {row["region_id"] for row in rows if row.get("region_id")}
    region_classes = {row["region_class"] for row in rows if row.get("region_class")}
    source_families = {row["source_family"] for row in rows if row.get("source_family")}
    envelopes = {row["envelope"] for row in rows if row.get("envelope")}
    seeds = {_seed_from_run_id(row.get("run_id", "")) for row in rows}
    deltas = [float(row["flux_hessian_delta"]) for row in rows if row.get("flux_hessian_delta") is not None]
    return {
        "n": len(rows),
        "region_id_count": len(region_ids),
        "region_ids": sorted(region_ids),
        "region_class_count": len(region_classes),
        "region_classes": sorted(region_classes),
        "source_family_count": len(source_families),
        "source_families": sorted(source_families),
        "envelope_count": len(envelopes),
        "envelopes": sorted(envelopes),
        "seed_count": len(seeds - {"unknown"}),
        "seeds": sorted(seeds),
        "wins_005": sum(1 for row in rows if _win(row, "005")),
        "wins_010": sum(1 for row in rows if _win(row, "010")),
        "wins_015": sum(1 for row in rows if _win(row, "015")),
        "wins_020": sum(1 for row in rows if _win(row, "020")),
        "mean_flux_hessian_delta": _mean(deltas),
    }


def _by_key(rows: list[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[str(row.get(key, "unknown"))].append(row)
    return {name: _summarize_rows(group_rows) for name, group_rows in sorted(groups.items())}


def _class_promotion_candidates(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    candidates = {}
    for region_class, summary in _by_key(rows, "region_class").items():
        pass_015_rate = summary["wins_015"] / summary["n"] if summary["n"] else 0.0
        pass_020_rate = summary["wins_020"] / summary["n"] if summary["n"] else 0.0
        eligible = (
            summary["region_id_count"] >= 2
            and summary["source_family_count"] >= 2
            and summary["seed_count"] >= 3
            and pass_015_rate >= 0.6
            and summary["mean_flux_hessian_delta"] is not None
            and summary["mean_flux_hessian_delta"] > 0.0
        )
        candidates[region_class] = {
            **summary,
            "pass_015_rate": pass_015_rate,
            "pass_020_rate": pass_020_rate,
            "eligible_for_L1c_region_class": eligible,
            "blocking_reasons": [] if eligible else _class_blockers(summary, pass_015_rate),
        }
    return candidates


def _class_blockers(summary: dict[str, Any], pass_015_rate: float) -> list[str]:
    blockers = []
    if summary["region_id_count"] < 2:
        blockers.append("requires_multiple_region_ids_per_class")
    if summary["source_family_count"] < 2:
        blockers.append("requires_multiple_source_families")
    if summary["seed_count"] < 3:
        blockers.append("requires_three_seed_coverage")
    if pass_015_rate < 0.6:
        blockers.append("active_null_strict_margin_rate_below_threshold")
    if summary["mean_flux_hessian_delta"] is None or summary["mean_flux_hessian_delta"] <= 0.0:
        blockers.append("non_positive_mean_flux_hessian_delta")
    return blockers


def _markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 28 - L1r Generalization and Global-L1 Boundary Probe",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        "",
        "## Verdict",
        "",
        payload["verdict"]["interpretation"],
        "",
        "## Active-Null Coverage",
        "",
        f"- active-null rows: `{payload['active_null_summary']['n']}`",
        f"- region ids: `{payload['active_null_summary']['region_ids']}`",
        f"- region classes: `{payload['active_null_summary']['region_classes']}`",
        f"- source families: `{payload['active_null_summary']['source_families']}`",
        f"- envelopes: `{payload['active_null_summary']['envelopes']}`",
        f"- wins at 0.15: `{payload['active_null_summary']['wins_015']} / {payload['active_null_summary']['n']}`",
        "",
        "## Region-Class Candidates",
        "",
        "| region_class | n | region_ids | source_families | wins_015 | mean_delta | decision |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for region_class, summary in payload["region_class_candidates"].items():
        mean_delta = summary["mean_flux_hessian_delta"]
        decision = "eligible" if summary["eligible_for_L1c_region_class"] else ",".join(summary["blocking_reasons"])
        lines.append(
            f"| {region_class} | {summary['n']} | {summary['region_id_count']} | "
            f"{summary['source_family_count']} | {summary['wins_015']} | "
            f"{mean_delta:.4f} | {decision} |"
            if mean_delta is not None
            else f"| {region_class} | {summary['n']} | {summary['region_id_count']} | "
            f"{summary['source_family_count']} | {summary['wins_015']} | n/a | {decision} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "- L1r remains selected-region only.",
            "- L1c region-class true-Hessian-direction is not promoted.",
            "- Global true L1 remains blocked.",
            "- L2 work, if pursued, remains Step 29 neutral-class feasibility only.",
        ]
    )
    return "\n".join(lines) + "\n"


def build(
    *,
    step21_summary: Path,
    step22_summary: Path,
    step24_summary: Path,
    step27_summary: Path,
    out_root: Path,
    summary_path: Path,
) -> dict[str, Any]:
    step21 = _read_json(step21_summary)
    step22 = _read_json(step22_summary)
    step24 = _read_json(step24_summary)
    step27 = _read_json(step27_summary)

    local_null_rows = _step22_rows(step22)
    active_rows = _active_null_rows(step24)
    active_summary = _summarize_rows(active_rows)
    class_candidates = _class_promotion_candidates(active_rows)
    any_class = any(candidate["eligible_for_L1c_region_class"] for candidate in class_candidates.values())

    verdict_status = "L1r_selected_region_only_global_L1_still_blocked"
    if any_class:
        verdict_status = "L1c_region_class_feasible_global_L1_still_blocked"

    payload: dict[str, Any] = {
        "schema_id": "p28_step28_l1r_generalization_probe_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_28",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test whether selected-region L1r generalizes to a region-class or global true-L1 layer.",
        "input_refs": {
            "step21_geometry_search": _rel(step21_summary),
            "step22_local_null_flux_test": _rel(step22_summary),
            "step24_active_null_replication": _rel(step24_summary),
            "step27_l1r_closeout": _rel(step27_summary),
        },
        "input_verdicts": {
            "step21": step21.get("verdict", {}).get("status", step21.get("verdict")),
            "step22": step22.get("verdict", {}).get("status", step22.get("verdict")),
            "step24": step24.get("verdict", {}).get("status", step24.get("verdict")),
            "step27": step27.get("verdict", {}).get("status", step27.get("verdict")),
        },
        "promotion_policy": {
            "L1r": "selected region only",
            "L1c_candidate_requires": [
                "multiple region ids in the same region class",
                "multiple source families",
                "three-seed coverage",
                "active-null wins at 0.15 margin >= 60%",
                "positive mean flux-Hessian delta",
            ],
            "global_L1_requires": [
                "multiple region classes",
                "multiple source families and envelopes",
                "active-null replicated wins across region classes",
                "non-null-competitive behavior",
            ],
        },
        "local_null_summary": _summarize_rows(local_null_rows),
        "active_null_summary": active_summary,
        "region_id_active_null_summary": _by_key(active_rows, "region_id"),
        "region_class_candidates": class_candidates,
        "source_family_active_null_summary": _by_key(active_rows, "source_family"),
        "envelope_active_null_summary": _by_key(active_rows, "envelope"),
        "verdict": {
            "status": verdict_status,
            "interpretation": (
                "Step 28 does not promote L1c or global true L1. The active-null-replicated evidence remains "
                "restricted to selected region ids, with one region id per represented class. This is sufficient "
                "for L1r but insufficient for a region-class or global true-L1 layer."
                if not any_class
                else "At least one region class meets the predeclared L1c promotion policy, but global true L1 remains blocked."
            ),
        },
        "next_step": {
            "recommended_step": "Step 29 - L2 Neutral Curvature-Class Feasibility on L1r Regions",
            "rationale": (
                "The L1 generalization boundary is now frozen: L1r remains selected-region only and global true L1 remains blocked. "
                "It is safe to proceed to neutral L2 feasibility without accidentally backfilling L2 semantics into L1r."
            ),
        },
    }

    out_root.mkdir(parents=True, exist_ok=True)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step28_l1r_generalization_probe.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = build(
        step21_summary=Path(args.step21_summary),
        step22_summary=Path(args.step22_summary),
        step24_summary=Path(args.step24_summary),
        step27_summary=Path(args.step27_summary),
        out_root=Path(args.out_root),
        summary_path=Path(args.summary),
    )
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
