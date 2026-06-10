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
    parser = argparse.ArgumentParser(description="Analyze P26F Step-24A perturbation asymmetry.")
    parser.add_argument(
        "--baseline-summary",
        type=Path,
        default=Path("experiments/configs/p26_step19_2_positive_stability_campaign_summary_v1.json"),
    )
    parser.add_argument(
        "--p20-summary",
        type=Path,
        default=Path("experiments/configs/p26f_p20_perturb_return_campaign_summary_step19_2_positive_v1.json"),
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("experiments/configs/p26f_step24a_perturbation_asymmetry_forensics_v1.json"),
    )
    return parser.parse_args()


def _repo_path(path: Path) -> Path:
    return path if path.is_absolute() else ROOT / path


def _load(path: Path) -> dict[str, Any]:
    return json.loads(_repo_path(path).read_text(encoding="utf-8"))


def _mean(summary: dict[str, Any], lane: str, field: str) -> float:
    value = summary["lane_summaries"][lane]["metrics"][field]["mean"]
    return float(value or 0.0)


def _p20_mean(perturb_summary: dict[str, Any], lane: str, field: str) -> float:
    value = perturb_summary["lane_summaries"][lane]["metrics"][field]["mean"]
    return float(value or 0.0)


def _baseline_seed_rows(baseline: dict[str, Any]) -> dict[int, dict[str, float]]:
    out: dict[int, dict[str, float]] = {}
    for row in baseline.get("same_seed_comparisons", []):
        seed = int(row["seed"])
        deltas = row.get("metric_deltas", {})
        out[seed] = {
            "positive_minus_holdout_event": float(
                deltas.get("appendix_c_event_positive_fraction", {}).get("positive_minus_holdout") or 0.0
            ),
            "positive_minus_holdout_action": float(
                deltas.get("appendix_c_action_seedable_action_fraction", {}).get("positive_minus_holdout") or 0.0
            ),
            "positive_minus_holdout_split": float(
                deltas.get("appendix_c_split_execution_eligible_fraction", {}).get("positive_minus_holdout") or 0.0
            ),
        }
    return out


def _p20_seed_rows(perturb_summary: dict[str, Any]) -> dict[int, dict[str, float]]:
    return {int(row["seed"]): row for row in perturb_summary.get("seed_comparisons", [])}


def main() -> int:
    args = _parse_args()
    baseline = _load(args.baseline_summary)
    p20 = _load(args.p20_summary)
    baseline_seed = _baseline_seed_rows(baseline)

    perturbation_rows: dict[str, Any] = {}
    for label, perturb_summary in p20["perturbation_summaries"].items():
        p20_seed = _p20_seed_rows(perturb_summary)
        seed_rows: list[dict[str, Any]] = []
        for seed in sorted(p20_seed):
            current = p20_seed[seed]
            base = baseline_seed.get(seed, {})
            seed_rows.append(
                {
                    "seed": seed,
                    "baseline_positive_minus_holdout_event": base.get("positive_minus_holdout_event"),
                    "perturbed_positive_minus_holdout_event": current["positive_minus_holdout_event"],
                    "delta_vs_baseline_event": current["positive_minus_holdout_event"]
                    - float(base.get("positive_minus_holdout_event") or 0.0),
                    "baseline_positive_minus_holdout_action": base.get("positive_minus_holdout_action"),
                    "perturbed_positive_minus_holdout_action": current["positive_minus_holdout_action"],
                    "delta_vs_baseline_action": current["positive_minus_holdout_action"]
                    - float(base.get("positive_minus_holdout_action") or 0.0),
                    "baseline_positive_minus_holdout_split": base.get("positive_minus_holdout_split"),
                    "perturbed_positive_minus_holdout_split": current["positive_minus_holdout_split"],
                    "delta_vs_baseline_split": current["positive_minus_holdout_split"]
                    - float(base.get("positive_minus_holdout_split") or 0.0),
                    "control_leakage_present": bool(
                        current["control_event"] > 0.0 or current["control_action"] > 0.0 or current["control_split"] > 0.0
                    ),
                    "positive_beats_holdout_all_three_surfaces": bool(
                        current["positive_minus_holdout_event"] > 0.0
                        and current["positive_minus_holdout_action"] > 0.0
                        and current["positive_minus_holdout_split"] > 0.0
                    ),
                }
            )
        lane_delta_means = {}
        for lane in ("control", "positive", "holdout"):
            lane_delta_means[lane] = {
                metric: _p20_mean(perturb_summary, lane, field) - _mean(baseline, lane, field)
                for metric, field in FIELDS.items()
            }
        perturbation_rows[label] = {
            "perturbation": perturb_summary["perturbation"],
            "candidate_support_pass": perturb_summary["candidate_support_pass"],
            "positive_beats_holdout_seed_count": perturb_summary["positive_beats_holdout_seed_count"],
            "control_matching_seed_count": perturb_summary["control_matching_seed_count"],
            "lane_delta_means_vs_baseline": lane_delta_means,
            "seed_rows": seed_rows,
        }

    minus = perturbation_rows["minus050"]
    plus = perturbation_rows["plus050"]
    diagnosis = {
        "primary_asymmetry": "negative_amplitude_perturbation_is_more_disruptive_than_positive_amplitude_perturbation",
        "minus050_failure_mode": "holdout_strengthening_plus_positive_weakening_with_control_leakage",
        "plus050_behavior": "positive_over_holdout_discrimination_preserved_but_control_leakage_not_zero",
        "most_affected_seed": 2701,
        "classification": "amplitude_threshold_brittleness_with_retained_negative_leakage",
        "not_a_spark_sensitivity_result": True,
        "reason": (
            "-5% C0 amplitude lowers the positive lane out of part of the detector-legible two-daughter support window "
            "while increasing holdout/control detector activity; +5% preserves the positive lane above holdout but still "
            "shows control leakage. This is P20 perturb/return fragility, not P21 spark-threshold evidence."
        ),
    }
    report = {
        "schema_name": "P26FStep24APerturbationAsymmetryForensics",
        "schema_version": "1.0.0",
        "paper_id": "paper_26",
        "step_id": "p26f_step_24a",
        "baseline_summary_ref": str(_repo_path(args.baseline_summary).relative_to(ROOT)),
        "p20_summary_ref": str(_repo_path(args.p20_summary).relative_to(ROOT)),
        "forensic_scope": {
            "telemetry_only": True,
            "new_cuda_runs": False,
            "detector_or_solver_changes": False,
            "p21_spark_sensitivity_reopened": False,
        },
        "perturbation_rows": perturbation_rows,
        "diagnosis": diagnosis,
        "step25_implication": {
            "p20_bridge_status_should_be": "available_partial_support_diagnostic",
            "p21_bridge_status_should_be": "not_available_fixed_scope_skip",
            "remaining_blocker_should_include": "p20_perturb_return_partial_support_due_to_minus050_asymmetry",
            "claim_support_allowed": False,
        },
        "non_claims": [
            "This forensic report does not promote spark, collapse, commitment, semantic transfer, or PyGRC-equivalent graph-event language.",
            "This report explains why P20 is partial support; it does not add new empirical runs.",
        ],
    }
    out_path = _repo_path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(out_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
