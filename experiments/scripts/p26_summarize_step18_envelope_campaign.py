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
    "v_guard_severity_mean",
    "v_guard_severity_p95",
    "normal_form_authoritative_fit_ok_fraction",
    "normal_form_sigma080_candidate_present_fraction",
    "normal_form_sigma080_mu_positive_fraction",
    "spark_proxy_active_step_fraction",
    "spark_proxy_pixels_mean",
    "spark_proxy_pixels_p95",
    "appendix_c_event_positive_fraction",
    "appendix_c_event_candidate_fraction",
    "appendix_c_action_seedable_action_fraction",
    "appendix_c_split_execution_eligible_fraction",
    "appendix_c_split_fail_closed_fraction",
    "appendix_c_split_feedback_active_fraction",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize a P26 Step-18 envelope campaign manifest.")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--schema-name", default="P26Step18EnvelopeCampaignSummary")
    parser.add_argument("--step-id", default="p26_step_18")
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


def _bool_summary(runs: list[dict[str, Any]], key: str) -> dict[str, Any]:
    values = [bool(row["summary"].get(key)) for row in runs]
    return {"all_true": all(values), "true_count": sum(1 for value in values if value), "count": len(values)}


def _json_counts(value: Any) -> dict[str, int]:
    if isinstance(value, dict):
        return {str(key): int(count) for key, count in value.items()}
    if not isinstance(value, str) or not value:
        return {}
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return {}
    if not isinstance(parsed, dict):
        return {}
    return {str(key): int(count) for key, count in parsed.items()}


def _merge_counts(runs: list[dict[str, Any]], key: str) -> dict[str, int]:
    merged: dict[str, int] = defaultdict(int)
    for run in runs:
        for label, count in _json_counts(run["summary"].get(key)).items():
            merged[label] += count
    return dict(sorted(merged.items()))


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

    by_lane: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_seed: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for run in runs:
        by_lane[str(run["lane_name"])].append(run)
        by_seed[int(run["seed"])].append(run)

    lane_summaries: dict[str, Any] = {}
    for lane_name, lane_runs in sorted(by_lane.items()):
        lane_summaries[lane_name] = {
            "run_count": len(lane_runs),
            "seeds": sorted(int(run["seed"]) for run in lane_runs),
            "status_counts": {
                status: sum(1 for run in lane_runs if run.get("status") == status)
                for status in sorted({str(run.get("status")) for run in lane_runs})
            },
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
            "appendix_c_counts": {
                "event_status_counts": _merge_counts(lane_runs, "appendix_c_event_status_counts_json"),
                "event_reason_counts": _merge_counts(lane_runs, "appendix_c_event_reason_counts_json"),
                "action_status_counts": _merge_counts(lane_runs, "appendix_c_action_status_counts_json"),
                "action_reason_counts": _merge_counts(lane_runs, "appendix_c_action_reason_counts_json"),
                "split_status_counts": _merge_counts(lane_runs, "appendix_c_split_status_counts_json"),
                "split_reason_counts": _merge_counts(lane_runs, "appendix_c_split_reason_counts_json"),
            },
        }

    same_seed_comparisons: list[dict[str, Any]] = []
    for seed, seed_runs in sorted(by_seed.items()):
        lane_map = {str(run["lane_name"]): run for run in seed_runs}
        if not {"control", "positive", "holdout"}.issubset(lane_map):
            continue
        comparison: dict[str, Any] = {"seed": seed, "metric_deltas": {}}
        for field in NUMERIC_FIELDS:
            values = {lane: _as_number(run["summary"].get(field)) for lane, run in lane_map.items()}
            if values["positive"] is None or values["control"] is None or values["holdout"] is None:
                continue
            comparison["metric_deltas"][field] = {
                "positive_minus_control": values["positive"] - values["control"],
                "positive_minus_holdout": values["positive"] - values["holdout"],
                "holdout_minus_control": values["holdout"] - values["control"],
            }
        same_seed_comparisons.append(comparison)

    all_runs_pass = all(run.get("status") == "pass" for run in runs)
    minimum_replicates_per_lane = min((len(lane_runs) for lane_runs in by_lane.values()), default=0)
    runtime_gate_summary = {
        "v_guard_claim_gate_enabled": _bool_summary(runs, "v_guard_claim_gate_enabled"),
        "appendix_c_event_enabled": _bool_summary(runs, "appendix_c_event_enabled"),
        "appendix_c_action_enabled": _bool_summary(runs, "appendix_c_action_enabled"),
        "appendix_c_split_enabled": _bool_summary(runs, "appendix_c_split_enabled"),
        "normal_form_witness_enabled": _bool_summary(runs, "normal_form_witness_enabled"),
    }
    acceptance = {
        "all_runs_pass": all_runs_pass,
        "same_seed_control_positive_holdout_panel_present": len(same_seed_comparisons) == len(manifest.get("seeds", [])),
        "minimum_3_replicates_per_lane_present": minimum_replicates_per_lane >= 3,
        "v_guard_claim_gate_enabled_all_runs": runtime_gate_summary["v_guard_claim_gate_enabled"]["all_true"],
        "appendix_c_event_action_split_enabled_all_runs": all(
            runtime_gate_summary[key]["all_true"]
            for key in ("appendix_c_event_enabled", "appendix_c_action_enabled", "appendix_c_split_enabled")
        ),
        "closure_functional_or_ambiguity_to_selection_proxy_status": "same_seed_descriptor_runtime_separation_proxy_present_audit_pending",
    }
    appendix_c_positive_observed = any(
        (_as_number(run["summary"].get("appendix_c_event_positive_fraction")) or 0.0) > 0.0
        or (_as_number(run["summary"].get("appendix_c_action_seedable_action_fraction")) or 0.0) > 0.0
        or (_as_number(run["summary"].get("appendix_c_split_execution_eligible_fraction")) or 0.0) > 0.0
        for run in runs
    )
    envelope_prerequisites_present = all(
        bool(value)
        for key, value in acceptance.items()
        if key != "closure_functional_or_ambiguity_to_selection_proxy_status"
    )
    if not envelope_prerequisites_present:
        envelope_status = "present_but_incomplete"
    elif appendix_c_positive_observed:
        envelope_status = "present_and_aligned_audit_pending"
    else:
        envelope_status = "present_and_aligned_runtime_evidence_negative"
    if appendix_c_positive_observed:
        claim_blockers = [
            "audit_pending_after_fixed_detector_candidate_evidence",
            "retained_negative_discrimination_review_pending",
            "step10_step11_claim_readiness_not_rerun",
        ]
        claim_readiness_boundary = (
            "The CUDA envelope prerequisites are present and the fixed Appendix-C event/action/split surfaces contain "
            "candidate evidence. Step-10 and Step-11 must now test retained-negative discrimination and claim-boundary "
            "conditions before any promotion."
        )
        dominant_event_reason = "candidate_evidence_observed_audit_pending"
        dominant_action_reason = "candidate_evidence_observed_audit_pending"
        dominant_split_reason = "candidate_evidence_observed_audit_pending"
    else:
        claim_blockers = [
            "appendix_c_witness_not_positive_on_sampled_steps",
            "appendix_c_action_fail_closed",
            "appendix_c_split_nonpersistent_candidate_not_allowed",
        ]
        claim_readiness_boundary = (
            "The CUDA envelope prerequisites are present, but the observed Appendix-C event/action/split surfaces are "
            "negative for promotion. Step-10 and Step-11 must consume this panel as a same-seed retained negative result."
        )
        dominant_event_reason = "witness_not_positive_on_sampled_steps"
        dominant_action_reason = "fatal_fail_closed"
        dominant_split_reason = "failure_code_not_allowed_nonpersistent_candidate"

    runtime_evidence_verdict = {
        "appendix_c_positive_event_action_or_split_observed": appendix_c_positive_observed,
        "event_positive_fraction_all_zero": all(
            (_as_number(run["summary"].get("appendix_c_event_positive_fraction")) or 0.0) == 0.0 for run in runs
        ),
        "action_seedable_fraction_all_zero": all(
            (_as_number(run["summary"].get("appendix_c_action_seedable_action_fraction")) or 0.0) == 0.0 for run in runs
        ),
        "split_execution_eligible_fraction_all_zero": all(
            (_as_number(run["summary"].get("appendix_c_split_execution_eligible_fraction")) or 0.0) == 0.0 for run in runs
        ),
        "dominant_event_reason": dominant_event_reason,
        "dominant_action_reason": dominant_action_reason,
        "dominant_split_reason": dominant_split_reason,
    }

    report = {
        "schema_name": args.schema_name,
        "schema_version": "1.0.0",
        "paper_id": "paper_26",
        "step_id": args.step_id,
        "campaign_manifest_ref": str(manifest_path.relative_to(ROOT)),
        "runtime_code_surface": manifest.get("runtime_code_surface"),
        "grid": {"nx": manifest.get("nx"), "ny": manifest.get("ny"), "dx": manifest.get("dx")},
        "steps": manifest.get("steps"),
        "seeds": manifest.get("seeds"),
        "lanes": manifest.get("lanes"),
        "cuda_devices": manifest.get("cuda_devices"),
        "run_count": len(runs),
        "runtime_gate_summary": runtime_gate_summary,
        "acceptance": acceptance,
        "envelope_status": envelope_status,
        "runtime_evidence_verdict": runtime_evidence_verdict,
        "claim_readiness_allowed": False,
        "claim_readiness_boundary": claim_readiness_boundary,
        "claim_blockers": claim_blockers,
        "lane_summaries": lane_summaries,
        "same_seed_comparisons": same_seed_comparisons,
        "non_claims": [
            "This summary does not itself promote semantic transfer, collapse, commitment, autonomy, or PyGRC-equivalent event wording.",
            "The same-seed descriptor-runtime separation proxy remains audit-pending until Step-10/Step-11 consume it.",
            "The simulation uses existing simulation-v22-cuda.py with explicit default-off runtime flags; no new PDE solver is introduced.",
        ],
    }
    out_path = _repo_path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(out_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
