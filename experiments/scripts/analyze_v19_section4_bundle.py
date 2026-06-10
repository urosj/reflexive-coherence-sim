#!/usr/bin/env python3
"""Section-4A calibration analysis for v19 native telemetry bundles."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence


DEFAULT_TABLE = Path("outputs/v19-calibration-s4/s4-grid-2026-03-02-v1-merged/reports/v19_calibration_table.json")
DEFAULT_BUNDLE = Path("experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v3.json")
DEFAULT_OUT_DIR = Path("outputs/v19-section4-analysis-v1")


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _as_finite_float(value: Any, *, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{label}: expected numeric value, got bool")
    if not isinstance(value, (int, float)):
        raise ValueError(f"{label}: expected numeric value, got {type(value).__name__}")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{label}: expected finite value")
    return out


def _nearest_rank_quantile(values: Sequence[float], q: float) -> float:
    if not values:
        raise ValueError("nearest-rank quantile requires non-empty values")
    if not (0.0 <= q <= 1.0):
        raise ValueError(f"quantile must be in [0,1], got {q}")
    ordered = sorted(float(v) for v in values)
    rank = int(math.ceil(q * len(ordered)))
    idx = max(0, min(len(ordered) - 1, rank - 1))
    return float(ordered[idx])


def _quantile_payload(values: Sequence[float], *, quantiles: Iterable[float]) -> dict[str, float]:
    payload: dict[str, float] = {"count": int(len(values))}
    payload["min"] = float(min(values))
    for q in quantiles:
        key = f"p{int(round(q * 100))}"
        payload[key] = _nearest_rank_quantile(values, q)
    payload["max"] = float(max(values))
    return payload


def _build_markdown(
    *,
    summary: Mapping[str, Any],
    per_metric: Mapping[str, Any],
    threshold_table: Sequence[Mapping[str, Any]],
) -> str:
    lines: list[str] = []
    axis_mode = str(summary.get("analysis_axis_mode") or "")
    if axis_mode == "fixed_L_vary_dx":
        title = "# Section-4B v19 Calibration Analysis (Fixed-L / Vary-dx)"
    elif axis_mode == "two_axis_reconciled":
        title = "# Section-4C v19 Calibration Analysis (Two-axis Reconciled)"
    else:
        title = "# Section-4A v19 Calibration Analysis (Fixed-dx / Vary-L)"
    lines.append(title)
    lines.append("")
    lines.append("## Dataset Integrity")
    integrity = summary["dataset_integrity"]
    lines.append(f"- run_count_total: `{integrity['run_count_total']}`")
    lines.append(f"- run_count_expected: `{integrity['run_count_expected']}`")
    lines.append(f"- run_count_used: `{integrity['run_count_used']}`")
    lines.append(f"- run_count_ignored: `{integrity['run_count_ignored']}`")
    lines.append(f"- device_class_bundle: `{integrity['device_class_bundle']}`")
    lines.append(f"- all_rows_cuda: `{integrity['all_rows_cuda']}`")
    lines.append(f"- nx_coverage: `{integrity['nx_coverage']}`")
    lines.append(f"- seeds_coverage: `{integrity['seed_coverage']}`")
    lines.append("")
    group_label = str(summary.get("distribution_group_label") or "group")
    lines.append(f"## Pooled + Per-{group_label} Distributions (Nearest-rank quantiles)")
    for metric_name in sorted(per_metric.keys()):
        metric_payload = per_metric[metric_name]
        lines.append("")
        lines.append(f"### `{metric_name}`")
        pooled = metric_payload["pooled"]
        lines.append("| scope | n | min | p50 | p90 | p95 | p99 | max |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        lines.append(
            "| pooled | {n} | {min:.12g} | {p50:.12g} | {p90:.12g} | {p95:.12g} | {p99:.12g} | {max:.12g} |".format(
                n=int(pooled["count"]),
                min=float(pooled["min"]),
                p50=float(pooled["p50"]),
                p90=float(pooled["p90"]),
                p95=float(pooled["p95"]),
                p99=float(pooled["p99"]),
                max=float(pooled["max"]),
            )
        )
        for group_key in metric_payload["per_group_order"]:
            row = metric_payload["per_group"][group_key]
            lines.append(
                "| {group} | {n} | {min:.12g} | {p50:.12g} | {p90:.12g} | {p95:.12g} | {p99:.12g} | {max:.12g} |".format(
                    group=str(group_key),
                    n=int(row["count"]),
                    min=float(row["min"]),
                    p50=float(row["p50"]),
                    p90=float(row["p90"]),
                    p95=float(row["p95"]),
                    p99=float(row["p99"]),
                    max=float(row["max"]),
                )
            )
    lines.append("")
    lines.append("## Threshold Decision Table")
    lines.append("| metric | enabled | warn | invalid | pooled_p95 | pooled_p99 | pooled_max | decision |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---|")
    for item in threshold_table:
        lines.append(
            "| `{metric}` | `{enabled}` | {warn:.12g} | {invalid:.12g} | {p95:.12g} | {p99:.12g} | {max:.12g} | {decision} |".format(
                metric=item["metric"],
                enabled=item["enabled"],
                warn=float(item["warn"]),
                invalid=float(item["invalid"]),
                p95=float(item["pooled_p95"]),
                p99=float(item["pooled_p99"]),
                max=float(item["pooled_max"]),
                decision=item["decision"],
            )
        )
    lines.append("")
    if axis_mode == "fixed_L_vary_dx":
        lines.append("## Section-4B Decision")
    elif axis_mode == "two_axis_reconciled":
        lines.append("## Section-4C Decision")
    else:
        lines.append("## Section-4A Decision")
    lines.append(f"- threshold_update_required: `{summary['threshold_decision']['threshold_update_required']}`")
    lines.append(f"- accepted_bundle_id: `{summary['threshold_decision']['accepted_bundle_id']}`")
    lines.append(f"- accepted_policy_id: `{summary['threshold_decision']['accepted_policy_id']}`")
    lines.append(
        f"- v_guard_claim_gate_enabled_in_bundle: `{summary['threshold_decision']['v_guard_claim_gate_enabled_in_bundle']}`"
    )
    for reason in summary["threshold_decision"]["rationale"]:
        lines.append(f"- {reason}")
    lines.append("")
    lines.append("## Pending Scope")
    if axis_mode == "fixed_L_vary_dx":
        lines.append("- Combined two-axis (fixed-dx + fixed-L) reconciliation and final claim-policy update remain pending.")
    elif axis_mode == "two_axis_reconciled":
        lines.append("- Claim-default manifest rewiring to the reconciled bundle/policy remains a separate decision step.")
    else:
        lines.append("- fixed-L/vary-dx dataset is still pending (Section-4B).")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", type=Path, default=DEFAULT_TABLE)
    parser.add_argument("--bundle", type=Path, default=DEFAULT_BUNDLE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument(
        "--group-by",
        choices=("nx", "refinement"),
        default="nx",
        help="Distribution grouping mode: nx or fixed-L refinement key nx=<N>,dx=<DX>",
    )
    parser.add_argument(
        "--analysis-axis-mode",
        choices=("auto", "fixed_dx_vary_L", "fixed_L_vary_dx", "two_axis_reconciled"),
        default="auto",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    table_payload = _load_json(args.table)
    if not isinstance(table_payload, Mapping):
        raise ValueError("calibration table payload must be an object")
    rows_raw = table_payload.get("rows")
    if not isinstance(rows_raw, list) or not rows_raw:
        raise ValueError("calibration table must contain non-empty rows list")
    rows = [dict(item) for item in rows_raw if isinstance(item, Mapping)]
    if len(rows) != len(rows_raw):
        raise ValueError("calibration table rows must contain only objects")
    bundle = _load_json(args.bundle)
    if not isinstance(bundle, Mapping):
        raise ValueError("bundle payload must be an object")

    metrics = bundle.get("calibration_metric_allowlist")
    if not isinstance(metrics, list) or not metrics:
        raise ValueError("bundle missing calibration_metric_allowlist")
    metric_names = [str(item) for item in metrics if str(item)]
    thresholds_raw = bundle.get("thresholds")
    if not isinstance(thresholds_raw, Mapping):
        raise ValueError("bundle missing thresholds object")

    quantiles = [0.50, 0.90, 0.95, 0.99]
    nx_values = sorted({int(_as_finite_float(row.get("nx"), label="row.nx")) for row in rows})
    seed_values = sorted({int(_as_finite_float(row.get("seed"), label="row.seed")) for row in rows})
    all_rows_cuda = all(str(row.get("sim_device") or "").strip().lower() == "cuda" for row in rows)

    per_metric: dict[str, Any] = {}
    threshold_table: list[dict[str, Any]] = []
    if str(args.group_by) == "nx":
        group_label = "nx"
        all_group_keys = [f"nx={int(nx)}" for nx in nx_values]
    else:
        group_label = "refinement"
        all_group_keys = sorted(
            {
                "nx={nx},dx={dx:.12g}".format(
                    nx=int(_as_finite_float(row.get("nx"), label="row.nx")),
                    dx=float(_as_finite_float(row.get("dx"), label="row.dx")),
                )
                for row in rows
            }
        )

    for metric_name in sorted(metric_names):
        values: list[float] = []
        values_by_group: dict[str, list[float]] = {key: [] for key in all_group_keys}
        for idx, row in enumerate(rows):
            if metric_name not in row:
                raise ValueError(f"row[{idx}] missing required metric {metric_name}")
            value = _as_finite_float(row.get(metric_name), label=f"row[{idx}].{metric_name}")
            values.append(value)
            if str(args.group_by) == "nx":
                group_key = f"nx={int(_as_finite_float(row.get('nx'), label=f'row[{idx}].nx'))}"
            else:
                group_key = "nx={nx},dx={dx:.12g}".format(
                    nx=int(_as_finite_float(row.get("nx"), label=f"row[{idx}].nx")),
                    dx=float(_as_finite_float(row.get("dx"), label=f"row[{idx}].dx")),
                )
            values_by_group[group_key].append(value)
        metric_payload = {
            "pooled": _quantile_payload(values, quantiles=quantiles),
            "per_group_order": list(all_group_keys),
            "per_group": {
                key: _quantile_payload(values_by_group[key], quantiles=quantiles) for key in all_group_keys
            },
            "nonzero_count": int(sum(1 for value in values if value > 0.0)),
        }
        per_metric[metric_name] = metric_payload
        threshold_cfg = thresholds_raw.get(metric_name)
        if isinstance(threshold_cfg, Mapping):
            warn = _as_finite_float(threshold_cfg.get("warn"), label=f"thresholds.{metric_name}.warn")
            invalid = _as_finite_float(threshold_cfg.get("invalid"), label=f"thresholds.{metric_name}.invalid")
            enabled = bool(threshold_cfg.get("enabled", False))
            if enabled:
                decision = "retain_frozen_bundle_thresholds"
            else:
                decision = "retain_disabled_until_dedicated_claim_calibration"
            threshold_table.append(
                {
                    "metric": metric_name,
                    "enabled": enabled,
                    "enablement_note": (
                        "claim_gate_active"
                        if enabled
                        else "claim_gate_disabled_pending_fixed_L_vary_dx_axis"
                    ),
                    "warn": warn,
                    "invalid": invalid,
                    "pooled_p95": float(metric_payload["pooled"]["p95"]),
                    "pooled_p99": float(metric_payload["pooled"]["p99"]),
                    "pooled_max": float(metric_payload["pooled"]["max"]),
                    "count_gt_warn": int(sum(1 for value in values if value > warn)),
                    "count_gt_invalid": int(sum(1 for value in values if value > invalid)),
                    "decision": decision,
                }
            )

    accepted_bundle_id = str(bundle.get("bundle_id") or "")
    accepted_policy_id = str(bundle.get("policy_id") or "")
    threshold_update_required = any(int(item["count_gt_invalid"]) > 0 for item in threshold_table if item["enabled"])
    if threshold_update_required:
        rationale = [
            "At least one enabled metric exceeded frozen invalid threshold on this calibration dataset.",
            "Threshold update required before claim-lane usage.",
        ]
    else:
        rationale = [
            f"All enabled metrics remain within frozen invalid thresholds for the {len(rows)}-run CUDA dataset.",
            (
                "No required-key or device-class rejection occurred "
                f"({len(rows)}/{int(bundle.get('n_runs_used_for_thresholds') or len(rows))}/"
                f"{int(bundle.get('n_runs_ignored') or 0)})."
            ),
            f"v_guard claim gate remains disabled in {accepted_bundle_id or 'the frozen bundle'} by policy design.",
        ]
        if str(args.group_by) == "nx":
            rationale.append("Section-4B (fixed-L/vary-dx) remains pending before full-axis confidence upgrade.")
        else:
            rationale.append("Combined two-axis reconciliation is pending before confidence='high' claim defaulting.")

    if str(args.analysis_axis_mode) == "auto":
        axis_mode = "fixed_L_vary_dx" if str(args.group_by) == "refinement" else "fixed_dx_vary_L"
    else:
        axis_mode = str(args.analysis_axis_mode)

    summary: dict[str, Any] = {
        "schema_id": "v19_section4_analysis_v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "analysis_axis_mode": axis_mode,
        "table_path": str(args.table),
        "bundle_path": str(args.bundle),
        "analysis_provenance": {
            "bundle_id": str(bundle.get("bundle_id") or ""),
            "policy_id": str(bundle.get("policy_id") or ""),
            "analyzer_script_path": str(Path(__file__).resolve()),
            "analyzer_script_sha256": _sha256_path(Path(__file__).resolve()),
            "input_calibration_table_sha256": _sha256_path(args.table.resolve()),
            "input_bundle_sha256": _sha256_path(args.bundle.resolve()),
        },
        "dataset_integrity": {
            "run_count_total": int(len(rows)),
            "run_count_expected": int(bundle.get("n_runs_total") or len(rows)),
            "run_count_used": int(bundle.get("n_runs_used_for_thresholds") or len(rows)),
            "run_count_ignored": int(bundle.get("n_runs_ignored") or 0),
            "device_class_bundle": str(bundle.get("device_class") or ""),
            "all_rows_cuda": bool(all_rows_cuda),
            "nx_coverage": nx_values,
            "seed_coverage": seed_values,
        },
        "distribution_quantile_method": "nearest_rank",
        "distribution_quantiles": [0.50, 0.90, 0.95, 0.99],
        "distribution_group_label": group_label,
        "metric_distributions": per_metric,
        "threshold_decision_table": threshold_table,
        "threshold_decision": {
            "threshold_update_required": bool(threshold_update_required),
            "accepted_bundle_id": accepted_bundle_id,
            "accepted_policy_id": accepted_policy_id,
            "v_guard_claim_gate_enabled_in_bundle": bool(
                (bundle.get("thresholds") or {}).get("v_guard_severity_p95", {}).get("enabled", False)
            ),
            "rationale": rationale,
            "next_bundle_action": (
                "create_new_bundle_version"
                if threshold_update_required
                else f"keep_{accepted_bundle_id or 'current_bundle'}_unchanged"
            ),
        },
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)
    _write_json(args.out_dir / "summary.json", summary)
    _write_json(args.out_dir / "threshold_decision_table.json", {"rows": threshold_table})
    markdown = _build_markdown(summary=summary, per_metric=per_metric, threshold_table=threshold_table)
    (args.out_dir / "distributions.md").write_text(markdown, encoding="utf-8")


if __name__ == "__main__":
    main()
