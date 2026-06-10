#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]


FINAL_FIELDS = [
    "step",
    "steps_total",
    "dt_policy",
    "dt_count",
    "dt_min",
    "dt_mean",
    "dt_median",
    "dt_max",
    "domain_mode",
    "domain_adapt_interval",
    "domain_scale_ratio_min",
    "domain_scale_ratio_median",
    "domain_scale_ratio_max",
    "homeostat_mode",
    "homeostat_target",
    "homeostat_setpoint_policy",
    "homeostat_gain",
    "homeostat_cap",
    "homeostat_engaged_fraction",
    "homeostat_validity",
    "appendix_c_event_positive_fraction",
    "appendix_c_action_seedable_action_fraction",
    "appendix_c_split_execution_eligible_fraction",
    "appendix_c_split_execute_action_fraction",
    "normal_form_authoritative_fit_ok_fraction",
    "normal_form_sigma080_mu_positive_fraction",
    "normal_form_witness_sampled_fraction",
    "spark_proxy_active_step_fraction",
    "spark_proxy_pixels_mean",
    "spark_proxy_score_mean_mean",
    "rb_injection_norm_tail200_mean",
    "rb_injection_norm_tail200_p95",
]


def _repo_path(path: str | Path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if not stripped:
                continue
            payload = json.loads(stripped)
            if isinstance(payload, dict):
                rows.append(payload)
    return rows


def _min_number(rows: list[dict[str, Any]], key: str) -> float | None:
    values = [row.get(key) for row in rows if isinstance(row.get(key), int | float)]
    return min([float(v) for v in values]) if values else None


def _max_number(rows: list[dict[str, Any]], key: str) -> float | None:
    values = [row.get(key) for row in rows if isinstance(row.get(key), int | float)]
    return max([float(v) for v in values]) if values else None


def _summarize_run(run: dict[str, Any]) -> dict[str, Any]:
    hook_ref = run.get("hook_stream")
    hook_path = _repo_path(hook_ref) if hook_ref else None
    rows = _load_jsonl(hook_path) if hook_path and hook_path.exists() else []
    final = rows[-1] if rows else {}
    final_metrics = {key: final.get(key) for key in FINAL_FIELDS if key in final}
    dt_observed_min = _min_number(rows, "dt_min")
    dt_observed_max = _max_number(rows, "dt_max")
    dt_reference = rows[0].get("dt_min") if rows and isinstance(rows[0].get("dt_min"), int | float) else None
    dt_drop_candidate = (
        bool(dt_observed_min is not None and dt_reference is not None and dt_observed_min < float(dt_reference) * 0.99)
    )
    return {
        "run_id": run["run_id"],
        "alias_id": run["alias_id"],
        "landscape_ref": run["landscape_ref"],
        "source_step": run.get("source_step"),
        "envelope_id": run["envelope_id"],
        "envelope_role": run.get("envelope_role"),
        "seed": run["seed"],
        "status": run["status"],
        "returncode": run.get("returncode"),
        "wall_seconds": run.get("wall_seconds"),
        "log_path": run.get("log_path"),
        "hook_stream": hook_ref,
        "field_dump": run.get("field_dump"),
        "final_step": final.get("step"),
        "telemetry_rows": len(rows),
        "runtime_completed": run.get("status") == "pass" and final.get("step") == final.get("steps_total"),
        "dt_surface": {
            "authoritative_summary_source": "hook_stream_dt_fields",
            "dt_reference_first_row": dt_reference,
            "dt_observed_min": dt_observed_min,
            "dt_observed_max": dt_observed_max,
            "dt_drop_candidate": dt_drop_candidate,
            "candidate_window_status": "requires_step36_review" if dt_drop_candidate else "no_dt_drop_candidate_by_1pct_threshold",
        },
        "stability_surface": {
            "appendix_c_event_positive_fraction": final.get("appendix_c_event_positive_fraction"),
            "appendix_c_action_seedable_action_fraction": final.get("appendix_c_action_seedable_action_fraction"),
            "appendix_c_split_execution_eligible_fraction": final.get("appendix_c_split_execution_eligible_fraction"),
            "appendix_c_split_execute_action_fraction": final.get("appendix_c_split_execute_action_fraction"),
        },
        "spark_proxy_normal_form_surface": {
            "normal_form_authoritative_fit_ok_fraction": final.get("normal_form_authoritative_fit_ok_fraction"),
            "normal_form_sigma080_mu_positive_fraction": final.get("normal_form_sigma080_mu_positive_fraction"),
            "normal_form_witness_sampled_fraction": final.get("normal_form_witness_sampled_fraction"),
            "spark_proxy_active_step_fraction": final.get("spark_proxy_active_step_fraction"),
            "spark_proxy_pixels_mean": final.get("spark_proxy_pixels_mean"),
            "spark_proxy_score_mean_mean": final.get("spark_proxy_score_mean_mean"),
        },
        "transit_surface": {
            "rb_injection_norm_tail200_mean": final.get("rb_injection_norm_tail200_mean"),
            "rb_injection_norm_tail200_p95": final.get("rb_injection_norm_tail200_p95"),
        },
        "domain_homeostasis_surface": {
            "domain_mode": final.get("domain_mode"),
            "domain_adapt_interval": final.get("domain_adapt_interval"),
            "domain_scale_ratio_min": final.get("domain_scale_ratio_min"),
            "domain_scale_ratio_median": final.get("domain_scale_ratio_median"),
            "domain_scale_ratio_max": final.get("domain_scale_ratio_max"),
            "homeostat_mode": final.get("homeostat_mode"),
            "homeostat_engaged_fraction": final.get("homeostat_engaged_fraction"),
            "homeostat_validity": final.get("homeostat_validity"),
        },
        "final_metrics": final_metrics,
        "claim_boundary": "non_promoting_envelope_sensitivity_evidence",
    }


def _avg(values: list[Any]) -> float | None:
    nums = [float(value) for value in values if isinstance(value, int | float)]
    return sum(nums) / len(nums) if nums else None


def _count_true(values: list[Any]) -> int:
    return sum(1 for value in values if value is True)


def _aggregate(rows: list[dict[str, Any]], key: str) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        groups.setdefault(str(row.get(key) or ""), []).append(row)
    out: list[dict[str, Any]] = []
    for group_id, group_rows in sorted(groups.items()):
        out.append(
            {
                key: group_id,
                "run_count": len(group_rows),
                "pass_count": sum(1 for row in group_rows if row.get("status") == "pass"),
                "dt_drop_candidate_count": _count_true([row["dt_surface"].get("dt_drop_candidate") for row in group_rows]),
                "event_positive_fraction_mean": _avg(
                    [row["stability_surface"].get("appendix_c_event_positive_fraction") for row in group_rows]
                ),
                "action_seedable_fraction_mean": _avg(
                    [row["stability_surface"].get("appendix_c_action_seedable_action_fraction") for row in group_rows]
                ),
                "split_execution_eligible_fraction_mean": _avg(
                    [row["stability_surface"].get("appendix_c_split_execution_eligible_fraction") for row in group_rows]
                ),
                "normal_form_fit_ok_fraction_mean": _avg(
                    [
                        row["spark_proxy_normal_form_surface"].get("normal_form_authoritative_fit_ok_fraction")
                        for row in group_rows
                    ]
                ),
                "normal_form_mu_positive_fraction_mean": _avg(
                    [
                        row["spark_proxy_normal_form_surface"].get("normal_form_sigma080_mu_positive_fraction")
                        for row in group_rows
                    ]
                ),
                "spark_proxy_active_step_fraction_mean": _avg(
                    [row["spark_proxy_normal_form_surface"].get("spark_proxy_active_step_fraction") for row in group_rows]
                ),
                "rb_injection_norm_tail200_mean": _avg(
                    [row["transit_surface"].get("rb_injection_norm_tail200_mean") for row in group_rows]
                ),
                "rb_injection_norm_tail200_p95_mean": _avg(
                    [row["transit_surface"].get("rb_injection_norm_tail200_p95") for row in group_rows]
                ),
                "homeostat_engaged_fraction_mean": _avg(
                    [row["domain_homeostasis_surface"].get("homeostat_engaged_fraction") for row in group_rows]
                ),
                "domain_scale_ratio_min_observed": _avg(
                    [row["domain_homeostasis_surface"].get("domain_scale_ratio_min") for row in group_rows]
                ),
                "domain_scale_ratio_max_observed": _avg(
                    [row["domain_homeostasis_surface"].get("domain_scale_ratio_max") for row in group_rows]
                ),
                "non_promoting_interpretation": "requires_step36_review",
            }
        )
    return out


def _aggregate_pairs(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in rows:
        groups.setdefault((str(row.get("alias_id") or ""), str(row.get("envelope_id") or "")), []).append(row)
    out: list[dict[str, Any]] = []
    for (alias_id, envelope_id), group_rows in sorted(groups.items()):
        out.append(
            {
                "alias_id": alias_id,
                "envelope_id": envelope_id,
                "seed_count": len({row.get("seed") for row in group_rows}),
                "seeds": sorted({int(row["seed"]) for row in group_rows if isinstance(row.get("seed"), int)}),
                "pass_count": sum(1 for row in group_rows if row.get("status") == "pass"),
                "dt_drop_candidate_count": _count_true([row["dt_surface"].get("dt_drop_candidate") for row in group_rows]),
                "event_positive_fraction_mean": _avg(
                    [row["stability_surface"].get("appendix_c_event_positive_fraction") for row in group_rows]
                ),
                "action_seedable_fraction_mean": _avg(
                    [row["stability_surface"].get("appendix_c_action_seedable_action_fraction") for row in group_rows]
                ),
                "split_execution_eligible_fraction_mean": _avg(
                    [row["stability_surface"].get("appendix_c_split_execution_eligible_fraction") for row in group_rows]
                ),
                "normal_form_fit_ok_fraction_mean": _avg(
                    [
                        row["spark_proxy_normal_form_surface"].get("normal_form_authoritative_fit_ok_fraction")
                        for row in group_rows
                    ]
                ),
                "normal_form_mu_positive_fraction_mean": _avg(
                    [
                        row["spark_proxy_normal_form_surface"].get("normal_form_sigma080_mu_positive_fraction")
                        for row in group_rows
                    ]
                ),
                "spark_proxy_pixels_mean": _avg(
                    [row["spark_proxy_normal_form_surface"].get("spark_proxy_pixels_mean") for row in group_rows]
                ),
                "rb_injection_norm_tail200_mean": _avg(
                    [row["transit_surface"].get("rb_injection_norm_tail200_mean") for row in group_rows]
                ),
                "homeostat_engaged_fraction_mean": _avg(
                    [row["domain_homeostasis_surface"].get("homeostat_engaged_fraction") for row in group_rows]
                ),
            }
        )
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarize P26H Step-35 Stage-A envelope matrix.")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--schema-name", default="P26HStageADomainHomeostasisMatrixSummary")
    parser.add_argument("--summary-id", default="p26h_stage_a_domain_homeostasis_matrix_summary_v1")
    parser.add_argument("--step-id", default="p26_step_35")
    args = parser.parse_args()

    manifest_path = _repo_path(args.manifest)
    manifest = _load_json(manifest_path)
    runs = [_summarize_run(run) for run in manifest.get("runs", [])]
    status_counts: dict[str, int] = {}
    for run in runs:
        status_counts[str(run["status"])] = status_counts.get(str(run["status"]), 0) + 1

    summary = {
        "schema_name": args.schema_name,
        "schema_version": "1.0.0",
        "summary_id": args.summary_id,
        "paper_id": "paper_26",
        "step_id": args.step_id,
        "manifest_ref": _rel(manifest_path),
        "plan_ref": manifest.get("plan_ref"),
        "runtime_code_surface": manifest.get("runtime_code_surface"),
        "run_count_expected": manifest.get("run_count_expected"),
        "run_count_observed": len(runs),
        "status_counts": status_counts,
        "policy_wrappers": manifest.get("policy_wrappers"),
        "failed_startup_attempt": {
            "manifest_ref": "outputs/p26/p26h-stage-a-envelope-matrix-v1/campaign_manifest.json",
            "status": "failed_closed_before_runtime",
            "reason": "appendix_c_split_policy_rejected_p26h_packet_ids",
            "resolution": "p26h_stage_a_policy_wrappers_generated_in_v2_output",
        },
        "claim_boundary": manifest.get("claim_boundary"),
        "envelope_summary": _aggregate(runs, "envelope_id"),
        "alias_summary": _aggregate(runs, "alias_id"),
        "alias_envelope_summary": _aggregate_pairs(runs),
        "rows": runs,
        "summary_status": "complete_execution_summary_ready_for_step36_review"
        if status_counts == {"pass": len(runs)}
        else "incomplete_or_failed_rows_require_review",
    }
    out_path = _repo_path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": _rel(out_path), "run_count": len(runs), "status_counts": status_counts}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
