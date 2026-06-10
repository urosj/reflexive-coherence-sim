#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
NUMERIC_FIELDS = [
    "appendix_c_event_positive_fraction",
    "appendix_c_action_seedable_action_fraction",
    "appendix_c_split_execution_eligible_fraction",
    "normal_form_authoritative_fit_ok_fraction",
    "normal_form_sigma080_candidate_present_fraction",
    "normal_form_sigma080_mu_positive_fraction",
    "spark_proxy_active_step_fraction",
    "spark_proxy_pixels_mean",
    "spark_proxy_pixels_p95",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize P26F Step-24 P20 perturb/return campaign.")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    return parser.parse_args()


def _repo_path(path: Path) -> Path:
    return path if path.is_absolute() else ROOT / path


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_last_jsonl(path: Path) -> dict[str, Any]:
    last = ""
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                last = line
    if not last:
        raise ValueError(f"{path} is empty")
    return json.loads(last)


def _as_number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _stats(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"count": 0, "mean": None, "min": None, "max": None, "stdev": None}
    return {
        "count": len(values),
        "mean": statistics.fmean(values),
        "min": min(values),
        "max": max(values),
        "stdev": statistics.pstdev(values) if len(values) > 1 else 0.0,
    }


def _metric(run: dict[str, Any], field: str) -> float:
    return float(run["summary"].get(field) or 0.0)


def main() -> int:
    args = _parse_args()
    manifest_path = _repo_path(args.manifest)
    manifest = _load_json(manifest_path)
    runs: list[dict[str, Any]] = []
    for entry in manifest.get("runs", []):
        hook_stream = _repo_path(Path(entry["hook_stream"]))
        summary = _load_last_jsonl(hook_stream)
        if summary.get("stage") != "run_summary":
            raise ValueError(f"{hook_stream} does not end with a run_summary row")
        runs.append({**entry, "summary": summary})

    by_perturb_lane: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    by_perturb_seed: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for run in runs:
        label = str(run["perturbation_label"])
        by_perturb_lane[(label, str(run["lane_name"]))].append(run)
        by_perturb_seed[(label, int(run["seed"]))].append(run)

    perturbation_summaries: dict[str, Any] = {}
    for label in sorted({str(run["perturbation_label"]) for run in runs}):
        lane_summaries: dict[str, Any] = {}
        for lane in ("control", "positive", "holdout"):
            lane_runs = by_perturb_lane.get((label, lane), [])
            lane_summaries[lane] = {
                "run_count": len(lane_runs),
                "seeds": sorted(int(run["seed"]) for run in lane_runs),
                "metrics": {
                    field: _stats(
                        [
                            number
                            for run in lane_runs
                            if (number := _as_number(run["summary"].get(field))) is not None
                        ]
                    )
                    for field in NUMERIC_FIELDS
                },
            }
        seed_comparisons: list[dict[str, Any]] = []
        for seed in sorted({int(run["seed"]) for run in runs if str(run["perturbation_label"]) == label}):
            lane_map = {str(run["lane_name"]): run for run in by_perturb_seed[(label, seed)]}
            if not {"control", "positive", "holdout"}.issubset(lane_map):
                continue
            seed_comparisons.append(
                {
                    "seed": seed,
                    "positive_minus_holdout_event": _metric(lane_map["positive"], "appendix_c_event_positive_fraction")
                    - _metric(lane_map["holdout"], "appendix_c_event_positive_fraction"),
                    "positive_minus_holdout_action": _metric(
                        lane_map["positive"], "appendix_c_action_seedable_action_fraction"
                    )
                    - _metric(lane_map["holdout"], "appendix_c_action_seedable_action_fraction"),
                    "positive_minus_holdout_split": _metric(
                        lane_map["positive"], "appendix_c_split_execution_eligible_fraction"
                    )
                    - _metric(lane_map["holdout"], "appendix_c_split_execution_eligible_fraction"),
                    "control_event": _metric(lane_map["control"], "appendix_c_event_positive_fraction"),
                    "control_action": _metric(lane_map["control"], "appendix_c_action_seedable_action_fraction"),
                    "control_split": _metric(lane_map["control"], "appendix_c_split_execution_eligible_fraction"),
                }
            )
        seeds_beating_holdout = [
            row
            for row in seed_comparisons
            if row["positive_minus_holdout_event"] > 0.0
            and row["positive_minus_holdout_action"] > 0.0
            and row["positive_minus_holdout_split"] > 0.0
        ]
        control_matching = [
            row
            for row in seed_comparisons
            if row["control_event"] > 0.0 or row["control_action"] > 0.0 or row["control_split"] > 0.0
        ]
        perturbation_summaries[label] = {
            "perturbation": next(float(run["perturbation"]) for run in runs if str(run["perturbation_label"]) == label),
            "lane_summaries": lane_summaries,
            "seed_comparisons": seed_comparisons,
            "positive_beats_holdout_seed_count": len(seeds_beating_holdout),
            "positive_beats_holdout_required_seed_count": 2,
            "control_matching_seed_count": len(control_matching),
            "candidate_support_pass": len(seeds_beating_holdout) >= 2 and len(control_matching) == 0,
        }

    all_runs_pass = all(str(run.get("status")) == "pass" for run in runs)
    all_perturbations_pass = all(
        bool(summary["candidate_support_pass"]) for summary in perturbation_summaries.values()
    )
    report = {
        "schema_name": "P26FStep24P20PerturbReturnCampaignSummary",
        "schema_version": "1.0.0",
        "paper_id": "paper_26",
        "step_id": "p26f_step_24_p20",
        "campaign_manifest_ref": str(manifest_path.relative_to(ROOT)),
        "runtime_code_surface": manifest.get("runtime_code_surface"),
        "grid": {"nx": manifest.get("nx"), "ny": manifest.get("ny"), "dx": manifest.get("dx")},
        "steps": manifest.get("steps"),
        "seeds": manifest.get("seeds"),
        "lanes": manifest.get("lanes"),
        "perturbations": manifest.get("perturbations"),
        "run_count": len(runs),
        "acceptance": {
            "all_runs_pass": all_runs_pass,
            "amplitude_only_perturbation": bool(
                manifest.get("runtime_scope", {}).get("c0_amplitude_only_perturbation")
            ),
            "topology_changed": bool(manifest.get("runtime_scope", {}).get("topology_changed")),
            "solver_or_detector_semantics_changed": bool(
                manifest.get("runtime_scope", {}).get("solver_or_detector_semantics_changed")
            ),
            "both_perturbation_signs_present": sorted(float(v) for v in manifest.get("perturbations", []))
            == [-0.05, 0.05],
            "positive_beats_holdout_for_at_least_2_of_3_seeds_under_both_signs": all_perturbations_pass,
        },
        "perturbation_summaries": perturbation_summaries,
        "candidate_support_status": "candidate_support" if all_runs_pass and all_perturbations_pass else "partial_support",
        "claim_support_allowed": False,
        "non_claims": [
            "This P20 perturb/return panel perturbs only initial C0 amplitudes and does not change topology, detector semantics, or solver semantics.",
            "The panel may support bounded P20 perturb/return candidate evidence only; it does not certify spark, collapse, commitment, semantic transfer, or PyGRC-equivalent graph events.",
        ],
    }
    out_path = _repo_path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(out_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
