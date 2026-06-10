from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP22_SUMMARY = ROOT / "experiments/configs/p28_step22_true_l1_flux_on_geometry_qualified_targets_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step23-regional-true-l1-direction-feasibility-synthesis-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step23_regional_true_l1_direction_feasibility_synthesis_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build P28 Step 23 regional true-L1 direction feasibility synthesis.")
    parser.add_argument("--step22-summary", default=str(DEFAULT_STEP22_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    return parser.parse_args()


def _rel(path: Path | str | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _region_status(step22: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    by_region = step22.get("qualified_by_region_id", {})
    for region_id in (
        "east_organelle_pressure_baffle",
        "east_organelle_moderate_membrane",
        "east_organelle_internal_damping_pocket",
    ):
        item = by_region.get(region_id, {})
        n = int(item.get("n", 0))
        wins_020 = int(item.get("flux_win_020_count", 0))
        wins_015 = int(item.get("flux_win_015_count", 0))
        mean_delta = item.get("flux_hessian_delta", {}).get("mean")
        if region_id in {"east_organelle_pressure_baffle", "east_organelle_moderate_membrane"} and n and wins_020 == n:
            status = "promoted_regional_candidate"
            interpretation = "Strong selected-target true-L1 direction feasibility."
        elif wins_015 > 0:
            status = "mixed_non_promoted_candidate"
            interpretation = "Partial signal; not strong enough for promotion alone."
        else:
            status = "not_promoted"
            interpretation = "No sufficient strict-margin support."
        rows.append(
            {
                "region_id": region_id,
                "status": status,
                "n": n,
                "wins_at_0_15": wins_015,
                "wins_at_0_20": wins_020,
                "mean_flux_hessian_delta": mean_delta,
                "interpretation": interpretation,
            }
        )
    return rows


def _markdown(payload: dict[str, Any]) -> str:
    overall = payload["step22_key_numbers"]
    lines = [
        "# P28 Step 23 Regional True-L1 Direction Feasibility Synthesis",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- continuation_decision: `{payload['continuation_decision']['status']}`",
        "",
        "## Frozen Result",
        "",
        payload["frozen_result"],
        "",
        "## Step 22 Key Numbers",
        "",
        "| qualified pairs | wins >=0.15 | wins >=0.20 | mean flux-Hessian delta | persistence >=0.05 |",
        "|---:|---:|---:|---:|---:|",
        "| {n} | {w15} | {w20} | {delta:.4f} | {persist:.4f} |".format(
            n=overall["geometry_qualified_count"],
            w15=overall["wins_at_0_15"],
            w20=overall["wins_at_0_20"],
            delta=overall["mean_flux_hessian_delta"],
            persist=overall["mean_persistence_at_0_05_margin"],
        ),
        "",
        "## Region Decisions",
        "",
        "| region | status | n | wins >=0.15 | wins >=0.20 | mean delta |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for row in payload["regional_candidate_decisions"]:
        lines.append(
            "| {region} | {status} | {n} | {w15} | {w20} | {delta:.4f} |".format(
                region=row["region_id"],
                status=row["status"],
                n=row["n"],
                w15=row["wins_at_0_15"],
                w20=row["wins_at_0_20"],
                delta=float(row["mean_flux_hessian_delta"] or 0.0),
            )
        )
    lines.extend(
        [
            "",
            "## Decision",
            "",
            payload["continuation_decision"]["interpretation"],
            "",
            "## Claim Boundary",
            "",
            payload["verdict"]["claim_boundary"],
            "",
        ]
    )
    return "\n".join(lines)


def build(step22_summary: Path, out_root: Path, summary_path: Path) -> dict[str, Any]:
    step22 = json.loads(step22_summary.read_text(encoding="utf-8"))
    overall = step22["qualified_overall"]
    persistence = overall["flux_hessian_delta_persistence_margin_005"]["mean"]
    payload = {
        "schema_id": "p28_step23_regional_true_l1_direction_feasibility_synthesis_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_23",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Freeze Step 22 as a selected-target regional true-L1 direction feasibility result and choose the next continuation branch.",
        "step22_summary_ref": _rel(step22_summary),
        "step22_verdict": step22["verdict"]["status"],
        "frozen_result": (
            "Regional true-L1 direction feasibility is supported in selected Step-21 geometry-qualified targets, especially "
            "east_organelle_pressure_baffle and east_organelle_moderate_membrane. This is not global true L1 and not "
            "persistent experience-like flux-curvature use."
        ),
        "step22_key_numbers": {
            "geometry_qualified_count": step22["geometry_qualified_count"],
            "wins_at_0_05": overall["flux_win_005_count"],
            "wins_at_0_10": overall["flux_win_010_count"],
            "wins_at_0_15": overall["flux_win_015_count"],
            "wins_at_0_20": overall["flux_win_020_count"],
            "mean_flux_hessian_delta": overall["flux_hessian_delta"]["mean"],
            "mean_real_flux_hessian_alignment": overall["real_flux_hessian_alignment"]["mean"],
            "mean_local_null_flux_hessian_alignment": overall["local_null_flux_hessian_alignment"]["mean"],
            "mean_persistence_at_0_05_margin": persistence,
        },
        "regional_candidate_decisions": _region_status(step22),
        "methodological_lesson": {
            "status": "geometry_first_required",
            "statement": (
                "Broad semantic masks failed to recover true L1. Step 21 geometry qualification followed by Step 22 flux testing "
                "recovered regional true-L1 direction feasibility."
            ),
            "required_order": [
                "qualify Hessian-stable geometry",
                "test flux-Hessian alignment inside qualified regions",
                "compare against local nulls",
                "keep claims regional and direction-only",
            ],
        },
        "persistence_caveat": {
            "status": "not_persistent_experience_like_use",
            "mean_persistence_at_0_05_margin": persistence,
            "interpretation": (
                "Step 22 supports direction feasibility, but persistence is too weak to call this persistent experience-like "
                "flux-curvature use."
            ),
        },
        "continuation_decision": {
            "status": "active_null_replication_before_schema_formalization",
            "interpretation": (
                "Do not add a formal true-L1 report layer yet. The positive selected-target result should be replicated against "
                "active local nulls before schema formalization because the strongest Step-22 wins partly rely on local nulls with "
                "no usable flux-Hessian support."
            ),
            "next_step": "Step 24 - Active-Null Replication for Selected True-L1 Direction Targets",
        },
        "verdict": {
            "status": "regional_true_L1_direction_feasibility_supported_in_selected_geometry_qualified_targets",
            "claim_boundary": (
                "Step 23 adds no empirical claims beyond Step 22. It freezes selected-target regional true-L1 direction feasibility "
                "and keeps L2 curvature classes, basin/ridge/saddle semantics, subjective experience, agency, spark, collapse, "
                "transfer, and PyGRC-equivalent event semantics blocked."
            ),
        },
    }
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step23_regional_true_l1_direction_feasibility_synthesis.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = build(Path(args.step22_summary), Path(args.out_root), Path(args.summary))
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
