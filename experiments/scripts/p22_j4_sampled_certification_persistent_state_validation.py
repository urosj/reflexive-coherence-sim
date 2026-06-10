#!/usr/bin/env python3
"""Appendix J-E J4 sampled-certification vs persistent-state validation."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p22_j4_sampled_certification_persistent_state_validation_summary_v1"
ROWS_SCHEMA_ID = "p22_j4_sampled_certification_persistent_state_validation_rows_v1"
POLICY_ID = "p22_j4_sampled_certification_persistent_state_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S137-e077-i17-appendixje-j4-sampled-persistent-2026-03-23-r1"

STAGE_NAME = "post_core_pre_closure"
TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")

ALLOWED_INACTIVE_REASONS = {
    "split_not_executed_or_prereq_not_met",
    "failure_code_not_allowed_nonpersistent_candidate",
    "split_fail_closed:failure_code_not_allowed_nonpersistent_candidate",
}


@dataclass(frozen=True)
class CaseDef:
    name: str
    root_rel: str
    cell: str
    envelope_class: str


CASES = [
    CaseDef(
        name="collapse_cell1",
        root_rel="outputs/p22/S119-e066-i17-appendixje-j3-video-cell1-initfield-2026-03-23-r1",
        cell="cell1",
        envelope_class="collapse",
    ),
    CaseDef(
        name="collapse_cell4",
        root_rel="outputs/p22/S120-e067-i17-appendixje-j3-video-cell4-initfield-2026-03-23-r1",
        cell="cell4",
        envelope_class="collapse",
    ),
    CaseDef(
        name="noncollapse_cell1",
        root_rel="outputs/p22/S136-e076-i17-appendixje-j3-video-cell1-initfield-homeostat-off-adapt50-2026-03-23-r1",
        cell="cell1",
        envelope_class="noncollapse",
    ),
]


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _read_jsonl(path: Path) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    run_summary: dict[str, Any] | None = None
    stage_rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError:
                continue
            stage = str(row.get("stage") or "")
            if stage == "run_summary":
                run_summary = row
            elif stage == STAGE_NAME:
                stage_rows.append(row)
    return run_summary, stage_rows


def _telemetry_from_run_log(path: Path) -> Path:
    text = _read_text(path)
    match = TELEMETRY_RE.search(text)
    if not match:
        raise ValueError(f"Missing [TELEMETRY] marker in {path}")
    tpath = Path(match.group("path"))
    if not tpath.is_absolute():
        tpath = (ROOT / tpath).resolve()
    return tpath


def _is_sampled_step(step: int, cadence: int, total_steps: int) -> bool:
    if step <= 0:
        return False
    return step == 1 or step == total_steps or (step % cadence == 0)


def _analyze_lane(*, case: CaseDef, lane: str, run_log: Path) -> dict[str, Any]:
    telemetry_path = _telemetry_from_run_log(run_log)
    run_summary, rows = _read_jsonl(telemetry_path)
    if run_summary is None or not rows:
        raise ValueError(f"Missing run_summary or stage rows in {telemetry_path}")

    total_steps = int(len(rows))
    cadence = int(rows[0].get("appendix_c_split_sampling_cadence") or 10)

    split_non_none_steps = [
        int(r["normal_form_step"]) for r in rows if str(r.get("appendix_c_split_status") or "") != "none"
    ]
    split_exec_steps = [
        int(r["normal_form_step"])
        for r in rows
        if str(r.get("appendix_c_split_status") or "") == "split_executed"
    ]
    split_event_step = split_exec_steps[0] if split_exec_steps else None

    split_non_none_outside_sample = [
        s for s in split_non_none_steps if not _is_sampled_step(s, cadence, total_steps)
    ]

    active_steps = [int(r["normal_form_step"]) for r in rows if bool(r.get("appendix_c_split_feedback_active"))]
    first_active = active_steps[0] if active_steps else None
    last_active = active_steps[-1] if active_steps else None
    contiguous = bool(active_steps) and active_steps == list(range(first_active, last_active + 1))
    transitions = 0
    prev: bool | None = None
    for r in rows:
        cur = bool(r.get("appendix_c_split_feedback_active"))
        if prev is not None and cur != prev:
            transitions += 1
        prev = cur

    tplus1_pass = bool(
        split_event_step is not None and first_active is not None and int(first_active) == int(split_event_step) + 1
    )
    no_flicker_pass = bool(
        (not active_steps and transitions == 0)
        or (active_steps and contiguous and transitions <= 1 and last_active == total_steps)
    )

    pre_commit_rows = (
        [r for r in rows if int(r.get("normal_form_step") or 0) < int(split_event_step)]
        if split_event_step is not None
        else list(rows)
    )
    event_negative_rows = [
        r for r in pre_commit_rows if str(r.get("appendix_c_event_status") or "") != "semantic_event_report_only"
    ]
    inactive_on_event_negative = [
        r
        for r in event_negative_rows
        if (bool(r.get("appendix_c_split_feedback_active")) is False)
        and (str(r.get("appendix_c_split_feedback_fail_closed_reason") or "") in ALLOWED_INACTIVE_REASONS)
    ]
    event_failure_inactive_pass = bool(
        event_negative_rows and len(inactive_on_event_negative) == len(event_negative_rows)
    )

    dt_min = float(run_summary.get("dt_min") or 0.0)
    dt_max = float(run_summary.get("dt_max") or 0.0)
    dt_span = float(dt_max - dt_min)

    return {
        "case": case.name,
        "cell": case.cell,
        "envelope_class": case.envelope_class,
        "lane": lane,
        "run_log": _rel(run_log),
        "telemetry_path": _rel(telemetry_path),
        "normal_form_steps_total": total_steps,
        "sampling_cadence": cadence,
        "split_non_none_steps": split_non_none_steps,
        "split_non_none_outside_sample_steps": split_non_none_outside_sample,
        "split_event_step": split_event_step,
        "feedback_active_steps_count": len(active_steps),
        "feedback_active_first_step": first_active,
        "feedback_active_last_step": last_active,
        "feedback_active_transitions": transitions,
        "feedback_active_contiguous_suffix": contiguous,
        "activation_tplus1_pass": tplus1_pass,
        "no_flicker_pass": no_flicker_pass,
        "event_negative_rows": len(event_negative_rows),
        "event_negative_feedback_inactive_rows": len(inactive_on_event_negative),
        "event_failure_feedback_inactive_pass": event_failure_inactive_pass,
        "dt_min": dt_min,
        "dt_max": dt_max,
        "dt_span": dt_span,
        "dt_policy": str(run_summary.get("dt_policy") or ""),
        "run_split_status_counts_json": str(run_summary.get("appendix_c_split_status_counts_json") or ""),
        "run_feedback_active_fraction": float(run_summary.get("appendix_c_split_feedback_active_fraction") or 0.0),
    }


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 J4 Sampled-Certification vs Persistent-State Validation",
        "",
        f"- schema_id: `{summary['schema_id']}`",
        f"- policy_id: `{summary['policy_id']}`",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- all_pass: `{summary['checks']['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(
        [
            "",
            "## Cases",
            "",
            "| case | lane | class | split_step | first_active | cadence | non-none outside sampled | no_flicker | t*+1 | event-fail->inactive | dt_span |",
            "|---|---:|---|---:|---:|---:|---:|---|---|---|---:|",
        ]
    )
    for row in summary["rows"]:
        lines.append(
            f"| {row['case']} | {row['lane']} | {row['envelope_class']} | "
            f"{row['split_event_step']} | {row['feedback_active_first_step']} | {row['sampling_cadence']} | "
            f"{len(row['split_non_none_outside_sample_steps'])} | {row['no_flicker_pass']} | "
            f"{row['activation_tplus1_pass']} | {row['event_failure_feedback_inactive_pass']} | {row['dt_span']:.6g} |"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(
            f"Output root exists and is non-empty: {out_root}. "
            "Use immutable root or pass --allow-overwrite."
        )
    out_root.mkdir(parents=True, exist_ok=True)
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    for case in CASES:
        case_root = (ROOT / case.root_rel).resolve()
        for lane in ("prepare", "execute-r1", "execute-r2"):
            run_log = case_root / lane / "run.log"
            rows.append(_analyze_lane(case=case, lane=lane, run_log=run_log))

    by_case_lane = {(r["case"], r["lane"]): r for r in rows}
    collapse_cases = [r for r in rows if r["envelope_class"] == "collapse" and r["lane"] == "execute-r1"]
    noncollapse_cases = [r for r in rows if r["envelope_class"] == "noncollapse" and r["lane"] == "execute-r1"]

    checks: dict[str, bool] = {}
    checks["split_event_certification_cadence_gated_pass"] = all(
        len(r["split_non_none_outside_sample_steps"]) == 0 for r in rows
    )
    checks["latched_feedback_persists_unsampled_steps_pass"] = all(
        bool(r["feedback_active_steps_count"] > 0 and r["feedback_active_last_step"] == r["normal_form_steps_total"])
        for r in rows
        if r["lane"].startswith("execute-")
    )
    checks["no_cadence_strobing_authoritative_runs_pass"] = all(
        bool(r["no_flicker_pass"]) for r in rows if r["lane"].startswith("execute-")
    )
    checks["event_failure_leaves_feedback_inactive_pass"] = all(
        bool(r["event_failure_feedback_inactive_pass"]) for r in rows
    )
    checks["activation_tplus1_contract_pass"] = all(
        bool(r["activation_tplus1_pass"]) for r in rows if r["lane"].startswith("execute-")
    )
    checks["dual_envelope_coverage_pass"] = bool(collapse_cases) and bool(noncollapse_cases)
    checks["collapse_and_noncollapse_contract_parity_pass"] = bool(
        collapse_cases
        and noncollapse_cases
        and all(r["activation_tplus1_pass"] and r["no_flicker_pass"] for r in collapse_cases)
        and all(r["activation_tplus1_pass"] and r["no_flicker_pass"] for r in noncollapse_cases)
    )
    checks["collapse_case_dt_span_positive_pass"] = all(float(r["dt_span"]) > 1e-6 for r in collapse_cases)
    checks["noncollapse_case_dt_span_near_fixed_pass"] = all(
        float(r["dt_span"]) <= 1e-12 for r in noncollapse_cases
    )

    cell1_collapse = by_case_lane.get(("collapse_cell1", "execute-r1"), {})
    cell1_noncollapse = by_case_lane.get(("noncollapse_cell1", "execute-r1"), {})
    checks["cell1_cross_envelope_same_latch_contract_pass"] = bool(
        cell1_collapse
        and cell1_noncollapse
        and bool(cell1_collapse.get("activation_tplus1_pass"))
        and bool(cell1_noncollapse.get("activation_tplus1_pass"))
        and bool(cell1_collapse.get("no_flicker_pass"))
        and bool(cell1_noncollapse.get("no_flicker_pass"))
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j4_sampled_certification_persistent_state_validation",
        },
        "inputs": {
            "cases": [
                {
                    "name": c.name,
                    "root": c.root_rel,
                    "cell": c.cell,
                    "envelope_class": c.envelope_class,
                }
                for c in CASES
            ],
            "allowed_inactive_reasons": sorted(ALLOWED_INACTIVE_REASONS),
        },
        "checks": checks,
        "rows_schema_id": ROWS_SCHEMA_ID,
        "rows": rows,
    }

    summary_json = reports / "p22_j4_sampled_certification_persistent_state_validation_summary_v1.json"
    summary_md = reports / "p22_j4_sampled_certification_persistent_state_validation_summary_v1.md"
    rows_json = reports / "p22_j4_sampled_certification_persistent_state_validation_rows_v1.json"

    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary_md.write_text(_summary_md(summary), encoding="utf-8")
    rows_json.write_text(
        json.dumps({"schema_id": ROWS_SCHEMA_ID, "rows": rows}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    artifacts = [summary_json, summary_md, rows_json]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j4_sampled_certification_persistent_state_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {_rel(p): _sha256(p) for p in artifacts},
    }
    (out_root / "p22_root_manifest_v1.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    print(_rel(summary_json))


if __name__ == "__main__":
    main()
