from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import statistics
import sys
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from p28_compute_flux_curvature_experience import (  # noqa: E402
    _eig2,
    _hessian_components,
    _hessian_shape_classes,
    _smooth3,
    _step_aligned_arrays,
)


DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step11-hessian-stability-feasibility-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step11_hessian_stability_feasibility_summary_v1.json"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _smooth5(field: np.ndarray) -> np.ndarray:
    total = np.zeros_like(field, dtype=np.float64)
    count = 0
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            total += np.roll(np.roll(field, dy, axis=1), dx, axis=2)
            count += 1
    return total / float(count)


def _method_data(c: np.ndarray, method: str, threshold: float) -> dict[str, Any]:
    if method == "central_raw":
        field = c
    elif method == "smooth3_central":
        field = _smooth3(c)
    elif method == "smooth5_central":
        field = _smooth5(c)
    else:
        raise ValueError(f"unknown Hessian method: {method}")
    c_xx, c_xy, c_yy = _hessian_components(field)
    lam_hi, lam_lo, vx, vy = _eig2(c_xx, c_xy, c_yy)
    cls = _hessian_shape_classes(lam_hi, lam_lo, threshold=threshold)
    return {"class": cls, "vx": vx, "vy": vy}


def _compare_methods(left: dict[str, Any], right: dict[str, Any], weight: np.ndarray) -> dict[str, Any]:
    stable = np.isfinite(weight) & (weight > 1e-8)
    total = float(np.sum(weight[stable]))
    if total <= 0.0:
        return {
            "class_agreement_weighted": 0.0,
            "dominant_eigenvector_alignment_weighted": 0.0,
            "status": "fail",
        }
    class_agree = left["class"] == right["class"]
    eig_align = np.abs(left["vx"] * right["vx"] + left["vy"] * right["vy"])
    class_agreement = float(np.sum(weight[stable] * class_agree[stable]) / total)
    eig_agreement = float(np.sum(weight[stable] * eig_align[stable]) / total)
    status = "pass" if class_agreement >= 0.85 and eig_agreement >= 0.75 else "fail"
    return {
        "class_agreement_weighted": class_agreement,
        "dominant_eigenvector_alignment_weighted": eig_agreement,
        "status": status,
    }


def _run_probe(report_path: Path) -> dict[str, Any]:
    report = _load(report_path)
    field_path = ROOT / report["source_run"]["field_dump_ref"]
    with np.load(field_path) as npz:
        jx, jy, _gx, _gy, c, _steps = _step_aligned_arrays(npz)
    weight = np.sqrt(jx * jx + jy * jy)
    raw_xx, raw_xy, raw_yy = _hessian_components(c)
    raw_hi, raw_lo, _vx, _vy = _eig2(raw_xx, raw_xy, raw_yy)
    threshold = float(np.nanpercentile(np.maximum(np.abs(raw_hi), np.abs(raw_lo)), 35.0))
    threshold = max(threshold, 1e-9)
    methods = {
        method: _method_data(c, method, threshold)
        for method in ("central_raw", "smooth3_central", "smooth5_central")
    }
    pairs = {
        "central_raw_vs_smooth3_central": _compare_methods(methods["central_raw"], methods["smooth3_central"], weight),
        "central_raw_vs_smooth5_central": _compare_methods(methods["central_raw"], methods["smooth5_central"], weight),
        "smooth3_central_vs_smooth5_central": _compare_methods(methods["smooth3_central"], methods["smooth5_central"], weight),
    }
    pass_pairs = [pair for pair, result in pairs.items() if result["status"] == "pass"]
    conservative_status = "pass" if len(pass_pairs) == len(pairs) else "fail"
    smoothed_only_status = "pass" if pairs["smooth3_central_vs_smooth5_central"]["status"] == "pass" else "fail"
    return {
        "report_ref": _rel(report_path),
        "run_id": report["source_run"]["run_id"],
        "group_id": report_path.parent.name,
        "lane_id": report["source_run"]["lane_id"],
        "seed": report["source_run"]["seed"],
        "perturbation": report["source_run"]["perturbation"],
        "field_dump_ref": report["source_run"]["field_dump_ref"],
        "threshold": threshold,
        "pair_results": pairs,
        "conservative_all_pair_status": conservative_status,
        "smoothed_pair_status": smoothed_only_status,
        "pass_pairs": pass_pairs,
        "existing_report_hessian_status": report["analysis_provenance"]["hessian_stability_status"],
    }


def _stats(values: list[float | int | None]) -> dict[str, Any]:
    xs = [float(value) for value in values if value is not None and math.isfinite(float(value))]
    if not xs:
        return {"n": 0, "mean": None, "std": None, "min": None, "max": None}
    return {
        "n": len(xs),
        "mean": statistics.fmean(xs),
        "std": statistics.pstdev(xs) if len(xs) > 1 else 0.0,
        "min": min(xs),
        "max": max(xs),
    }


def _summaries(rows: list[dict[str, Any]]) -> dict[str, Any]:
    pair_names = [
        "central_raw_vs_smooth3_central",
        "central_raw_vs_smooth5_central",
        "smooth3_central_vs_smooth5_central",
    ]
    pair_summary = {}
    for pair in pair_names:
        items = [row["pair_results"][pair] for row in rows]
        pair_summary[pair] = {
            "pass_count": sum(1 for item in items if item["status"] == "pass"),
            "fail_count": sum(1 for item in items if item["status"] == "fail"),
            "class_agreement_weighted": _stats([item["class_agreement_weighted"] for item in items]),
            "dominant_eigenvector_alignment_weighted": _stats(
                [item["dominant_eigenvector_alignment_weighted"] for item in items]
            ),
        }
    by_group: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_group[row["group_id"]].append(row)
    group_summary = {}
    for group, group_rows in sorted(by_group.items()):
        group_summary[group] = {
            "n": len(group_rows),
            "conservative_pass_count": sum(1 for row in group_rows if row["conservative_all_pair_status"] == "pass"),
            "smoothed_pair_pass_count": sum(1 for row in group_rows if row["smoothed_pair_status"] == "pass"),
            "existing_report_hessian_status_counts": dict(Counter(row["existing_report_hessian_status"] for row in group_rows)),
        }
    return {"pair_summary": pair_summary, "group_summary": group_summary}


def _verdict(rows: list[dict[str, Any]], summaries: dict[str, Any]) -> dict[str, Any]:
    total = len(rows)
    conservative_pass = sum(1 for row in rows if row["conservative_all_pair_status"] == "pass")
    smoothed_pass = sum(1 for row in rows if row["smoothed_pair_status"] == "pass")
    raw_pair_pass = summaries["pair_summary"]["central_raw_vs_smooth3_central"]["pass_count"]
    if conservative_pass > 0:
        status = "L1_L2_candidate_feasible_on_subset_but_requires_policy_review"
    elif smoothed_pass > 0 and raw_pair_pass == 0:
        status = "L1_L2_blocked_pending_hessian_method_revision"
    else:
        status = "L1_L2_blocked_pending_higher_resolution_or_method_revision"
    if smoothed_pass == 0:
        interpretation = (
            "No tested method pair passes the declared Hessian stability gate, including smooth3-vs-smooth5. "
            "The current stored 128x128 retrospective artifacts therefore do not support reportable L1/L2 curvature "
            "classes or principal-curvature alignment under this policy. The next continuation should be higher-resolution "
            "telemetry design or a formally revised Hessian method, not curvature overclaiming."
        )
    else:
        interpretation = (
            "Smoothed Hessian methods agree on at least some runs, but raw-vs-smoothed does not. L1/L2 may need a revised "
            "Hessian policy or higher-resolution telemetry before reportable emission."
        )
    return {
        "status": status,
        "total_runs": total,
        "conservative_all_pair_pass_count": conservative_pass,
        "smoothed_pair_pass_count": smoothed_pass,
        "interpretation": interpretation,
        "claim_boundary": "No L1/L2 curvature claims are promoted by this feasibility probe.",
    }


def _markdown(summary: dict[str, Any]) -> str:
    v = summary["feasibility_verdict"]
    lines = [
        "# P28 Step 11 Hessian Stability Feasibility Probe",
        "",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- probed_run_count: `{summary['probed_run_count']}`",
        f"- verdict: `{v['status']}`",
        f"- conservative_all_pair_pass_count: `{v['conservative_all_pair_pass_count']}`",
        f"- smoothed_pair_pass_count: `{v['smoothed_pair_pass_count']}`",
        "",
        "## Pair Summary",
        "",
        "| pair | pass | class agreement mean | eigen alignment mean |",
        "|---|---:|---:|---:|",
    ]
    for pair, item in summary["pair_summary"].items():
        lines.append(
            "| {pair} | {pass_count} | {class_mean:.4f} | {eig_mean:.4f} |".format(
                pair=pair,
                pass_count=item["pass_count"],
                class_mean=item["class_agreement_weighted"]["mean"] or 0.0,
                eig_mean=item["dominant_eigenvector_alignment_weighted"]["mean"] or 0.0,
            )
        )
    lines.extend(["", "## Interpretation", "", v["interpretation"], "", v["claim_boundary"], ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    report_root = Path(args.report_root)
    reports = sorted(report_root.glob("*/*.json"))
    if args.limit:
        reports = reports[: args.limit]
    rows = []
    failures = []
    for report in reports:
        try:
            rows.append(_run_probe(report))
        except Exception as exc:  # noqa: BLE001
            failures.append({"report_ref": _rel(report), "error": str(exc)})
            if args.fail_fast:
                raise
    summaries = _summaries(rows)
    summary = {
        "schema_id": "p28_step11_hessian_stability_feasibility_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_11",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_report_root_ref": _rel(report_root),
        "probed_run_count": len(rows),
        "failure_count": len(failures),
        "methods": ["central_raw", "smooth3_central", "smooth5_central"],
        "threshold_policy": {
            "class_agreement_min": 0.85,
            "dominant_eigenvector_alignment_min": 0.75,
            "threshold_source": "35th percentile of raw max absolute Hessian eigenvalue per run",
        },
        **summaries,
        "feasibility_verdict": _verdict(rows, summaries),
        "rows": rows,
        "failures": failures,
        "interpretation_boundary": [
            "Step 11 is a feasibility probe only.",
            "Neutral Hessian classes are not semantic basin/ridge/saddle claims.",
            "Interpreted geometry classes remain blocked pending C/energy convention calibration.",
            "No L1/L2 reportable curvature claims are emitted unless feasibility passes and policy is updated.",
        ],
    }
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    md_path = out_root / "p28_step11_hessian_stability_feasibility_summary.md"
    md_path.write_text(_markdown(summary), encoding="utf-8")
    return summary


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Probe Paper-28 L1/L2 Hessian stability feasibility.")
    parser.add_argument("--report-root", default=str(DEFAULT_REPORT_ROOT))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary-out", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    summary = run(args)
    print(
        "[P28] Step 11 complete: "
        f"{summary['probed_run_count']} runs, verdict={summary['feasibility_verdict']['status']}, "
        f"summary={_rel(Path(args.summary_out))}"
    )
    return 0 if summary["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
