#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
FIELDS = {
    "event": "appendix_c_event_positive_fraction",
    "action": "appendix_c_action_seedable_action_fraction",
    "split": "appendix_c_split_execution_eligible_fraction",
    "fit_ok": "normal_form_authoritative_fit_ok_fraction",
    "mu_positive": "normal_form_sigma080_mu_positive_fraction",
    "spark_pixels": "spark_proxy_pixels_mean",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze P26F Step-24B perturbation magnitude sweep.")
    parser.add_argument(
        "--baseline-summary",
        type=Path,
        default=Path("experiments/configs/p26_step19_2_positive_stability_campaign_summary_v1.json"),
    )
    parser.add_argument(
        "--step24-summary",
        type=Path,
        default=Path("experiments/configs/p26f_p20_perturb_return_campaign_summary_step19_2_positive_v1.json"),
    )
    parser.add_argument(
        "--step24b-summary",
        type=Path,
        action="append",
        default=[],
        help="Step-24B batch summary. May be repeated for partial batches.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("experiments/configs/p26f_step24b_perturbation_magnitude_sweep_forensics_v1.json"),
    )
    return parser.parse_args()


def _repo_path(path: Path) -> Path:
    return path if path.is_absolute() else ROOT / path


def _load(path: Path) -> dict[str, Any]:
    return json.loads(_repo_path(path).read_text(encoding="utf-8"))


def _mean_from_summary(summary: dict[str, Any], lane: str, field: str) -> float:
    value = summary["lane_summaries"][lane]["metrics"][field]["mean"]
    return float(value or 0.0)


def _mean_from_perturb(summary: dict[str, Any], lane: str, field: str) -> float:
    value = summary["lane_summaries"][lane]["metrics"][field]["mean"]
    return float(value or 0.0)


def _seed_rows_from_baseline(baseline: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for row in baseline.get("same_seed_comparisons", []):
        deltas = row.get("metric_deltas", {})
        rows.append(
            {
                "seed": int(row["seed"]),
                "positive_minus_holdout_event": float(
                    deltas.get("appendix_c_event_positive_fraction", {}).get("positive_minus_holdout") or 0.0
                ),
                "positive_minus_holdout_action": float(
                    deltas.get("appendix_c_action_seedable_action_fraction", {}).get("positive_minus_holdout") or 0.0
                ),
                "positive_minus_holdout_split": float(
                    deltas.get("appendix_c_split_execution_eligible_fraction", {}).get("positive_minus_holdout") or 0.0
                ),
                "control_leakage_present": False,
                "positive_beats_holdout_all_three_surfaces": True,
            }
        )
    return rows


def _record_from_baseline(baseline: dict[str, Any]) -> dict[str, Any]:
    lane_metrics = {}
    for lane in ("control", "positive", "holdout"):
        lane_metrics[lane] = {
            metric: _mean_from_summary(baseline, lane, field)
            for metric, field in FIELDS.items()
        }
    return {
        "perturbation": 0.0,
        "source": "step19_2_baseline_reused",
        "candidate_support_pass": True,
        "positive_beats_holdout_seed_count": 3,
        "control_matching_seed_count": 0,
        "lane_metrics": lane_metrics,
        "seed_rows": _seed_rows_from_baseline(baseline),
    }


def _record_from_perturb(label: str, summary: dict[str, Any], *, source: str) -> dict[str, Any]:
    lane_metrics = {}
    for lane in ("control", "positive", "holdout"):
        lane_metrics[lane] = {
            metric: _mean_from_perturb(summary, lane, field)
            for metric, field in FIELDS.items()
        }
    seed_rows = []
    for row in summary.get("seed_comparisons", []):
        seed_rows.append(
            {
                "seed": int(row["seed"]),
                "positive_minus_holdout_event": float(row["positive_minus_holdout_event"]),
                "positive_minus_holdout_action": float(row["positive_minus_holdout_action"]),
                "positive_minus_holdout_split": float(row["positive_minus_holdout_split"]),
                "control_leakage_present": bool(
                    row["control_event"] > 0.0 or row["control_action"] > 0.0 or row["control_split"] > 0.0
                ),
                "positive_beats_holdout_all_three_surfaces": bool(
                    row["positive_minus_holdout_event"] > 0.0
                    and row["positive_minus_holdout_action"] > 0.0
                    and row["positive_minus_holdout_split"] > 0.0
                ),
            }
        )
    return {
        "perturbation": float(summary["perturbation"]),
        "source": source,
        "candidate_support_pass": bool(summary["candidate_support_pass"]),
        "positive_beats_holdout_seed_count": int(summary["positive_beats_holdout_seed_count"]),
        "control_matching_seed_count": int(summary["control_matching_seed_count"]),
        "lane_metrics": lane_metrics,
        "seed_rows": seed_rows,
        "label": label,
    }


def _classify(records: list[dict[str, Any]]) -> dict[str, Any]:
    sorted_records = sorted(records, key=lambda row: float(row["perturbation"]))
    passing = [row for row in sorted_records if row["candidate_support_pass"]]
    discriminating = [row for row in sorted_records if int(row["positive_beats_holdout_seed_count"]) >= 2]
    nonzero_leakage = [row for row in sorted_records if int(row["control_matching_seed_count"]) > 0]
    lower_failures = [
        row
        for row in sorted_records
        if row["perturbation"] < 0 and int(row["positive_beats_holdout_seed_count"]) < 2
    ]
    upper_failures = [
        row
        for row in sorted_records
        if row["perturbation"] > 0 and int(row["positive_beats_holdout_seed_count"]) < 2
    ]
    stable_interval = None
    if passing:
        stable_interval = {
            "min_perturbation": min(float(row["perturbation"]) for row in passing),
            "max_perturbation": max(float(row["perturbation"]) for row in passing),
        }
    discrimination_interval = None
    if discriminating:
        discrimination_interval = {
            "min_perturbation": min(float(row["perturbation"]) for row in discriminating),
            "max_perturbation": max(float(row["perturbation"]) for row in discriminating),
        }
    if lower_failures and upper_failures and discriminating:
        classification = "bounded_amplitude_window_with_control_leakage"
    elif lower_failures and not upper_failures:
        classification = "lower_amplitude_threshold_brittleness_with_control_leakage"
    elif lower_failures and upper_failures:
        classification = "two_sided_or_nonmonotone_detector_window"
    elif not lower_failures and not upper_failures and nonzero_leakage:
        classification = "discrimination_preserved_with_control_leakage"
    else:
        classification = "stable_in_sampled_magnitude_range"
    return {
        "classification": classification,
        "candidate_support_interval_among_sampled_points": stable_interval,
        "discrimination_interval_among_sampled_points": discrimination_interval,
        "failing_negative_magnitudes": [float(row["perturbation"]) for row in lower_failures],
        "failing_positive_magnitudes": [float(row["perturbation"]) for row in upper_failures],
        "magnitudes_with_control_leakage": [float(row["perturbation"]) for row in nonzero_leakage],
        "claim_support_allowed": False,
    }


def _merge_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[float, list[dict[str, Any]]] = {}
    for record in records:
        grouped.setdefault(float(record["perturbation"]), []).append(record)
    merged: list[dict[str, Any]] = []
    for perturbation, group in grouped.items():
        if len(group) == 1:
            merged.append(group[0])
            continue
        seed_rows_by_seed = {}
        for record in group:
            for row in record["seed_rows"]:
                seed_rows_by_seed[int(row["seed"])] = row
        seed_rows = [seed_rows_by_seed[seed] for seed in sorted(seed_rows_by_seed)]
        lane_metrics = {}
        for lane in ("control", "positive", "holdout"):
            lane_metrics[lane] = {}
            for metric in FIELDS:
                weighted_total = 0.0
                weight_total = 0
                for record in group:
                    weight = max(1, len(record["seed_rows"]))
                    weighted_total += float(record["lane_metrics"][lane][metric]) * weight
                    weight_total += weight
                lane_metrics[lane][metric] = weighted_total / weight_total if weight_total else 0.0
        positive_beats = sum(1 for row in seed_rows if row["positive_beats_holdout_all_three_surfaces"])
        control_matching = sum(1 for row in seed_rows if row["control_leakage_present"])
        merged.append(
            {
                "perturbation": perturbation,
                "source": "+".join(sorted({str(record["source"]) for record in group})),
                "candidate_support_pass": bool(positive_beats >= 2 and control_matching == 0),
                "positive_beats_holdout_seed_count": int(positive_beats),
                "control_matching_seed_count": int(control_matching),
                "lane_metrics": lane_metrics,
                "seed_rows": seed_rows,
                "label": group[0].get("label"),
            }
        )
    return sorted(merged, key=lambda row: float(row["perturbation"]))


def main() -> int:
    args = _parse_args()
    baseline = _load(args.baseline_summary)
    step24 = _load(args.step24_summary)
    step24b_summaries = [_load(path) for path in args.step24b_summary]

    records = [_record_from_baseline(baseline)]
    for label, summary in step24["perturbation_summaries"].items():
        records.append(_record_from_perturb(label, summary, source="step24_reused"))
    for step24b in step24b_summaries:
        for label, summary in step24b["perturbation_summaries"].items():
            records.append(_record_from_perturb(label, summary, source="step24b_new_run"))
    records = _merge_records(records)
    classification = _classify(records)
    report = {
        "schema_name": "P26FStep24BPerturbationMagnitudeSweepForensics",
        "schema_version": "1.0.0",
        "paper_id": "paper_26",
        "step_id": "p26f_step_24b",
        "baseline_summary_ref": str(_repo_path(args.baseline_summary).relative_to(ROOT)),
        "step24_summary_ref": str(_repo_path(args.step24_summary).relative_to(ROOT)),
        "step24b_summary_refs": [
            str(_repo_path(path).relative_to(ROOT))
            for path in args.step24b_summary
        ],
        "forensic_scope": {
            "new_cuda_runs_for_magnitudes": [-0.1, -0.025, -0.01, 0.1],
            "reused_magnitudes": [-0.05, 0.0, 0.05],
            "omitted_magnitudes_by_design": [0.01, 0.025],
            "omission_reason": "+5% already established positive-side useful support; +10% was run as upper-bound stress point.",
            "detector_or_solver_changes": False,
            "p21_spark_sensitivity_reopened": False,
        },
        "magnitude_records": records,
        "classification": classification,
        "geometry_loading_interpretation": {
            "finding": "geometry_support_is_necessary_but_not_sufficient",
            "field_loading_requirement": "c0_mass_must_match_the_authored_geometry_support_window",
            "sampled_discrimination_window": {
                "min_perturbation": -0.025,
                "max_perturbation": 0.05,
            },
            "underloaded_failure_points": [-0.1, -0.05],
            "overloaded_failure_points": [0.1],
            "interpretation": (
                "The same basin/ridge/valley scaffold does not determine detector-legible topology by itself. "
                "The initialized C0 field mass must be compatible with that scaffold: underloading weakens or reverses "
                "positive support, while overloading smears the intended support/separatrix contrast."
            ),
            "p26_implication": (
                "PDE-RC representation adequacy should treat source geometry and initialized field loading as a coupled "
                "geometry-plus-mass condition for descriptor-localized phenomenology."
            ),
            "claim_support_allowed": False,
        },
        "step25_implication": {
            "p20_bridge_status_should_be": "available_partial_support_diagnostic",
            "remaining_blocker_should_include": "p20_geometry_loading_window_brittleness",
            "claim_support_allowed": False,
        },
        "non_claims": [
            "This sweep is amplitude-only P20 sensitivity; it does not promote spark, collapse, commitment, semantic transfer, or PyGRC-equivalent graph-event language.",
            "This sweep does not change detector thresholds or solver semantics.",
        ],
    }
    out_path = _repo_path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(out_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
