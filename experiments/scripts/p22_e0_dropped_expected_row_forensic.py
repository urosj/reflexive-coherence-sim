#!/usr/bin/env python3
"""Forensic comparison for dropped expected-positive row after packet-level tightening."""

from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_ID = "p22_e0_dropped_expected_row_forensic_summary_v1"
ROWS_SCHEMA_ID = "p22_e0_dropped_expected_row_forensic_rows_v1"
POLICY_ID = "p22_e0_dropped_expected_row_forensic_policy_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S039-e016-i11-sectione0-dropped-row-forensic-2026-03-13-r1"
DEFAULT_PRE_ROOT = "outputs/p22/S033-e012-i11-sectione0-cuda-event-parity-2026-03-13-r3"
DEFAULT_POST_ROOT = "outputs/p22/S033-e012-i11-sectione0-cuda-event-parity-2026-03-13-r4-expected-targeted"
DEFAULT_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35"
DEFAULT_CELL = "cell1"

HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return float(default)
        return float(value)
    except Exception:  # noqa: BLE001
        return float(default)


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object at {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def _extract_hook_stream(run_log_path: Path) -> Path:
    text = run_log_path.read_text(encoding="utf-8", errors="replace")
    matches = list(HOOK_STREAM_RE.finditer(text))
    if not matches:
        raise ValueError(f"No hook_stream marker found in {run_log_path}")
    hook_text = str(matches[-1].group("path")).strip()
    path = Path(hook_text)
    if path.is_absolute():
        return path
    candidate_repo = (ROOT / path).resolve()
    if candidate_repo.exists():
        return candidate_repo
    return (run_log_path.parent / path).resolve()


def _parse_counts(payload: dict[str, Any], key: str) -> dict[str, int]:
    value = payload.get(key)
    if isinstance(value, dict):
        return {str(k): int(v) for k, v in value.items()}
    if isinstance(value, str) and value.strip():
        try:
            decoded = json.loads(value)
            if isinstance(decoded, dict):
                return {str(k): int(v) for k, v in decoded.items()}
        except Exception:  # noqa: BLE001
            return {}
    return {}


def _load_packet(run_log_path: Path) -> dict[str, Any]:
    hook_stream = _extract_hook_stream(run_log_path)
    rows: list[dict[str, Any]] = []
    run_summary = None
    with hook_stream.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if not isinstance(row, dict):
                continue
            if row.get("record_type") == "hook_stream_metadata":
                continue
            rows.append(row)
            if row.get("stage") == "run_summary":
                run_summary = row
    if run_summary is None:
        raise ValueError(f"No run_summary found in {hook_stream}")

    by_step: dict[int, dict[str, Any]] = {}
    for row in rows:
        if row.get("stage") != "post_core_pre_closure":
            continue
        step = int(row.get("step") or -1)
        if step >= 0:
            by_step[step] = row

    status_counts = _parse_counts(run_summary, "appendix_c_event_status_counts")
    if not status_counts:
        status_counts = _parse_counts(run_summary, "appendix_c_event_status_counts_json")
    reason_counts = _parse_counts(run_summary, "appendix_c_event_reason_counts")
    if not reason_counts:
        reason_counts = _parse_counts(run_summary, "appendix_c_event_reason_counts_json")

    return {
        "run_log": str(run_log_path),
        "hook_stream": str(hook_stream),
        "run_summary": run_summary,
        "status_counts": status_counts,
        "reason_counts": reason_counts,
        "steps": by_step,
    }


def _classify(status_counts: dict[str, int]) -> str:
    if int(status_counts.get("semantic_event_report_only", 0)) > 0:
        return "semantic_event_report_only"
    if int(status_counts.get("candidate", 0)) > 0:
        return "candidate"
    return "none"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--pre-root", default=DEFAULT_PRE_ROOT)
    parser.add_argument("--post-root", default=DEFAULT_POST_ROOT)
    parser.add_argument("--packet", default=DEFAULT_PACKET)
    parser.add_argument("--cell", default=DEFAULT_CELL)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not bool(args.allow_overwrite):
        raise ValueError(f"Output root exists and non-empty: {out_root}")
    out_root.mkdir(parents=True, exist_ok=True)

    pre_root = (ROOT / args.pre_root).resolve()
    post_root = (ROOT / args.post_root).resolve()
    packet = str(args.packet)
    cell = str(args.cell)

    rows: list[dict[str, Any]] = []
    summary_rows: list[dict[str, Any]] = []

    for rerun in (1, 2):
        pre_run_log = pre_root / f"r{rerun}" / packet / cell / "run.log"
        post_run_log = post_root / f"r{rerun}" / packet / cell / "run.log"
        pre = _load_packet(pre_run_log)
        post = _load_packet(post_run_log)

        pre_positive_steps = sorted(
            step
            for step, row in pre["steps"].items()
            if str(row.get("appendix_c_event_status") or "") == "semantic_event_report_only"
        )
        post_positive_steps = sorted(
            step
            for step, row in post["steps"].items()
            if str(row.get("appendix_c_event_status") or "") == "semantic_event_report_only"
        )
        pre_witness_sampled_steps = sorted(
            step for step, row in pre["steps"].items() if bool(row.get("normal_form_witness_sampled"))
        )
        post_witness_sampled_steps = sorted(
            step for step, row in post["steps"].items() if bool(row.get("normal_form_witness_sampled"))
        )
        post_reducer_sampled_steps = sorted(
            step for step, row in post["steps"].items() if bool(row.get("normal_form_sigma080_reducer_sampled"))
        )

        for step in pre_positive_steps:
            pre_row = pre["steps"][step]
            post_row = post["steps"].get(step, {})
            rows.append(
                {
                    "schema_id": ROWS_SCHEMA_ID,
                    "policy_id": POLICY_ID,
                    "packet_id": f"{packet}::{cell}",
                    "rerun": rerun,
                    "step": step,
                    "pre_status": str(pre_row.get("appendix_c_event_status") or ""),
                    "post_status": str(post_row.get("appendix_c_event_status") or ""),
                    "pre_reason": str(pre_row.get("appendix_c_event_reason") or ""),
                    "post_reason": str(post_row.get("appendix_c_event_reason") or ""),
                    "pre_witness_positive": bool(pre_row.get("appendix_c_event_witness_positive")),
                    "post_witness_positive": bool(post_row.get("appendix_c_event_witness_positive")),
                    "post_reducer_sampled": bool(post_row.get("normal_form_sigma080_reducer_sampled")),
                    "pre_sigma080_sampled_count": int(pre_row.get("normal_form_sigma080_sampled_count") or 0),
                    "post_sigma080_sampled_count": int(post_row.get("normal_form_sigma080_sampled_count") or 0),
                    "pre_sigma080_fit_ok_fraction": _safe_float(pre_row.get("normal_form_sigma080_fit_ok_fraction")),
                    "post_sigma080_fit_ok_fraction": _safe_float(post_row.get("normal_form_sigma080_fit_ok_fraction")),
                    "pre_sigma080_mu_positive_fraction": _safe_float(pre_row.get("normal_form_sigma080_mu_positive_fraction")),
                    "post_sigma080_mu_positive_fraction": _safe_float(post_row.get("normal_form_sigma080_mu_positive_fraction")),
                }
            )

        summary_rows.append(
            {
                "schema_id": ROWS_SCHEMA_ID,
                "policy_id": POLICY_ID,
                "packet_id": f"{packet}::{cell}",
                "rerun": rerun,
                "pre_classification": _classify(pre["status_counts"]),
                "post_classification": _classify(post["status_counts"]),
                "pre_status_counts": pre["status_counts"],
                "post_status_counts": post["status_counts"],
                "pre_reason_counts": pre["reason_counts"],
                "post_reason_counts": post["reason_counts"],
                "pre_positive_steps": pre_positive_steps,
                "post_positive_steps": post_positive_steps,
                "pre_witness_sampled_steps": pre_witness_sampled_steps,
                "post_witness_sampled_steps": post_witness_sampled_steps,
                "post_reducer_sampled_steps": post_reducer_sampled_steps,
                "pre_sigma080_sampled_count": int(
                    pre["run_summary"].get("normal_form_sigma080_sampled_count") or len(pre_witness_sampled_steps)
                ),
                "post_sigma080_sampled_count": int(
                    post["run_summary"].get("normal_form_sigma080_sampled_count") or len(post_witness_sampled_steps)
                ),
                "pre_sigma080_fit_ok_fraction": _safe_float(pre["run_summary"].get("normal_form_sigma080_fit_ok_fraction")),
                "post_sigma080_fit_ok_fraction": _safe_float(post["run_summary"].get("normal_form_sigma080_fit_ok_fraction")),
                "pre_sigma080_mu_positive_fraction": _safe_float(pre["run_summary"].get("normal_form_sigma080_mu_positive_fraction")),
                "post_sigma080_mu_positive_fraction": _safe_float(post["run_summary"].get("normal_form_sigma080_mu_positive_fraction")),
            }
        )

    all_pre_positive_steps = sorted({int(r["step"]) for r in rows})
    all_post_reducer_steps = sorted(
        {
            int(step)
            for srow in summary_rows
            for step in list(srow.get("post_reducer_sampled_steps") or [])
        }
    )
    pre_to_post_missing = [step for step in all_pre_positive_steps if step not in all_post_reducer_steps]
    cadence_undersampling_detected = bool(all_pre_positive_steps) and len(pre_to_post_missing) == len(all_pre_positive_steps)

    summary = {
        "schema_id": SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "packet_id": f"{packet}::{cell}",
        "inputs": {
            "pre_root": str(pre_root),
            "post_root": str(post_root),
            "packet": packet,
            "cell": cell,
        },
        "reruns": summary_rows,
        "analysis": {
            "all_pre_positive_steps": all_pre_positive_steps,
            "all_post_reducer_sampled_steps": all_post_reducer_steps,
            "pre_positive_steps_missing_from_post_reducer_sampling": pre_to_post_missing,
            "cadence_undersampling_detected": cadence_undersampling_detected,
            "flip_pre_to_post_detected": all(
                str(r["pre_classification"]) == "semantic_event_report_only"
                and str(r["post_classification"]) == "none"
                for r in summary_rows
            ),
        },
        "checks": {
            "packet_flipped_positive_to_none": all(
                str(r["pre_classification"]) == "semantic_event_report_only"
                and str(r["post_classification"]) == "none"
                for r in summary_rows
            ),
            "post_reducer_sample_count_reduced": all(
                int(r["post_sigma080_sampled_count"]) < int(r["pre_sigma080_sampled_count"])
                for r in summary_rows
            ),
            "post_reason_witness_not_positive": all(
                int((r["post_reason_counts"] or {}).get("witness_not_positive", 0)) > 0 for r in summary_rows
            ),
            "all_pass": False,
        },
    }
    summary["checks"]["all_pass"] = bool(
        summary["checks"]["packet_flipped_positive_to_none"]
        and summary["checks"]["post_reducer_sample_count_reduced"]
        and summary["checks"]["post_reason_witness_not_positive"]
        and cadence_undersampling_detected
    )

    reports = out_root / "reports"
    _write_json(reports / "p22_e0_dropped_expected_row_forensic_summary_v1.json", summary)
    _write_json(reports / "p22_e0_dropped_expected_row_forensic_rows_v1.json", {"rows": rows})
    _write_csv(reports / "p22_e0_dropped_expected_row_forensic_rows_v1.csv", rows)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
