#!/usr/bin/env python3
"""Reconstruct custom-family report artifacts from existing logs/telemetry.

Use this when a custom-family runner finished cases but exited before writing
reports. The script rebuilds:
  - p22_j7_custom_family_source_summary_v1.{json,md}
  - p22_j7_conservation_observer_closure_rows_v1.json
  - p22_root_manifest_v1.json
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import p22_j7_conservation_observer_closure_runner as j7


SUMMARY_SCHEMA_ID = "p22_j7_custom_family_source_summary_v1"
ROWS_SCHEMA_ID = "p22_j7_conservation_observer_closure_rows_v1"
POLICY_ID = "p22_j7_conservation_observer_closure_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
FIELD_DUMP_RE = re.compile(r"\[TELEMETRY\]\s+field_dump=(?P<path>\S+)")


@dataclass
class ReconstructedCase:
    name: str
    case_payload: dict[str, Any]
    run_summary: dict[str, Any] | None
    core_rows: list[dict[str, Any]]
    returncode: int
    pass_basic: bool
    telemetry_path: str | None
    field_dump_path: str | None
    log_rel: str


@dataclass
class TelemetryCandidate:
    source_root: Path
    telemetry_path: Path
    run_summary: dict[str, Any] | None
    core_rows: list[dict[str, Any]]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case-config-path", required=True)
    p.add_argument("--out-root", required=True, help="Output root where reports will be written.")
    p.add_argument(
        "--source-out-roots",
        required=True,
        help="Comma-separated output roots to scan for logs/telemetry in priority order.",
    )
    p.add_argument("--headless-steps", type=int, required=True)
    p.add_argument("--domain-adapt-interval", type=int, required=True)
    p.add_argument("--cuda-devices", default="0,1,2,3")
    p.add_argument("--allow-overwrite", action="store_true")
    return p.parse_args()


def _resolve_repo_path(raw: str) -> Path:
    p = Path(raw)
    if p.is_absolute():
        return p.resolve()
    return (j7.ROOT / p).resolve()


def _extract_path(pattern: re.Pattern[str], text: str) -> str | None:
    m = pattern.search(text)
    if not m:
        return None
    raw = m.group("path")
    p = Path(raw)
    if not p.is_absolute():
        p = (j7.ROOT / p).resolve()
    return str(p)


def _load_cases(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    cases = payload.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("case-config 'cases' must be a non-empty list")
    out: list[dict[str, Any]] = []
    for idx, row in enumerate(cases):
        if not isinstance(row, dict):
            raise ValueError(f"cases[{idx}] must be an object")
        name = str(row.get("name") or "").strip()
        if not name:
            raise ValueError(f"cases[{idx}] missing name")
        out.append(row)
    return out


def _find_log(case_name: str, source_roots: list[Path]) -> tuple[Path, Path]:
    for root in source_roots:
        p = root / "logs" / f"{case_name}.log"
        if p.exists():
            return root, p
    raise FileNotFoundError(f"Missing log for case '{case_name}' across source roots")


def _scan_telemetry_candidates(source_roots: list[Path]) -> list[TelemetryCandidate]:
    out: list[TelemetryCandidate] = []
    for root in source_roots:
        tele_dir = root / "telemetry"
        if not tele_dir.exists():
            continue
        for p in sorted(tele_dir.glob("*.jsonl")):
            run_summary, core_rows, _ = j7._read_jsonl(p)  # noqa: SLF001
            out.append(
                TelemetryCandidate(
                    source_root=root,
                    telemetry_path=p,
                    run_summary=run_summary,
                    core_rows=core_rows,
                )
            )
    return out


def _match_fallback_telemetry(
    *,
    case_payload: dict[str, Any],
    telemetry_candidates: list[TelemetryCandidate],
    used_telemetry: set[Path],
) -> TelemetryCandidate | None:
    expected_hash = str(case_payload.get("expected_hash") or "").strip()
    packet_id = str(case_payload.get("packet_id") or "").strip()
    if not expected_hash or not packet_id:
        return None
    matched: list[TelemetryCandidate] = []
    for cand in telemetry_candidates:
        if cand.telemetry_path in used_telemetry:
            continue
        rs = cand.run_summary or {}
        if str(rs.get("appendix_c_split_expected_prepare_hash") or "") != expected_hash:
            continue
        if str(rs.get("appendix_c_split_packet_id") or "") != packet_id:
            continue
        if int(rs.get("steps_total") or 0) <= 0:
            continue
        if len(cand.core_rows) == 0:
            continue
        matched.append(cand)
    if not matched:
        return None
    matched.sort(key=lambda c: c.telemetry_path.name)
    pick = matched[0]
    used_telemetry.add(pick.telemetry_path)
    return pick


def _reconstruct_case(
    case_payload: dict[str, Any],
    source_roots: list[Path],
    telemetry_candidates: list[TelemetryCandidate],
    used_telemetry: set[Path],
) -> ReconstructedCase:
    name = str(case_payload["name"])
    try:
        src_root, log_path = _find_log(name, source_roots)
        text = log_path.read_text(encoding="utf-8", errors="replace")
        telemetry_path = _extract_path(TELEMETRY_RE, text)
        field_dump_path = _extract_path(FIELD_DUMP_RE, text)
        run_summary: dict[str, Any] | None = None
        core_rows: list[dict[str, Any]] = []
        if telemetry_path:
            tpath = Path(telemetry_path)
            if tpath.exists():
                run_summary, core_rows, _ = j7._read_jsonl(tpath)  # noqa: SLF001
                used_telemetry.add(tpath)
        pass_basic = bool(run_summary is not None and len(core_rows) > 0 and "[HEADLESS DONE]" in text)
        log_rel = j7._rel(log_path)  # noqa: SLF001
    except FileNotFoundError:
        # Fallback path: case completed but log is missing (observed in interrupted runners).
        matched = _match_fallback_telemetry(
            case_payload=case_payload,
            telemetry_candidates=telemetry_candidates,
            used_telemetry=used_telemetry,
        )
        if matched is None:
            raise
        src_root = matched.source_root
        telemetry_path = str(matched.telemetry_path.resolve())
        field_dump_path = None
        run_summary = matched.run_summary
        core_rows = matched.core_rows
        pass_basic = bool(run_summary is not None and len(core_rows) > 0)
        log_rel = f"{j7._rel(src_root)}/logs/{name}.log (missing; telemetry-fallback)"  # noqa: SLF001

    return ReconstructedCase(
        name=name,
        case_payload=case_payload,
        run_summary=run_summary,
        core_rows=core_rows,
        returncode=(0 if pass_basic else 1),
        pass_basic=pass_basic,
        telemetry_path=telemetry_path,
        field_dump_path=field_dump_path,
        log_rel=log_rel,
    )


def main() -> None:
    args = parse_args()
    case_config_path = _resolve_repo_path(args.case_config_path)
    if not case_config_path.exists():
        raise FileNotFoundError(f"Missing case config: {case_config_path}")

    out_root = _resolve_repo_path(args.out_root)
    reports = out_root / "reports"
    if reports.exists() and any(reports.iterdir()) and not bool(args.allow_overwrite):
        raise ValueError(f"reports dir is non-empty: {reports} (use --allow-overwrite)")
    reports.mkdir(parents=True, exist_ok=True)

    source_roots = [_resolve_repo_path(x.strip()) for x in str(args.source_out_roots).split(",") if x.strip()]
    if not source_roots:
        raise ValueError("--source-out-roots must provide at least one root")
    for root in source_roots:
        if not root.exists():
            raise FileNotFoundError(f"Missing source out root: {root}")

    cases_payload = _load_cases(case_config_path)
    telemetry_candidates = _scan_telemetry_candidates(source_roots)
    used_telemetry: set[Path] = set()
    reconstructed = [
        _reconstruct_case(
            c,
            source_roots=source_roots,
            telemetry_candidates=telemetry_candidates,
            used_telemetry=used_telemetry,
        )
        for c in cases_payload
    ]

    all_pass = all(c.pass_basic for c in reconstructed)
    checks = {
        "all_cases_basic_pass": all_pass,
        "all_rows_have_dt_hash": all(bool((c.run_summary or {}).get("dt_hash")) for c in reconstructed),
        "all_rows_have_divergence_report_id_hash": all(
            bool((c.run_summary or {}).get("appendix_c_instrumentation_divergence_report_id_hash"))
            for c in reconstructed
        ),
        "all_pass": all_pass,
    }

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": j7._now_utc(),  # noqa: SLF001
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j7_custom_family_source_runner",
            "reconstructed_from_existing_outputs": True,
        },
        "inputs": {
            "sim_path": j7._rel(j7.SIM),  # noqa: SLF001
            "split_policy_path": j7._rel(j7.SPLIT_POLICY_PATH),  # noqa: SLF001
            "split_policy_sha256": j7._sha256(j7.SPLIT_POLICY_PATH),  # noqa: SLF001
            "feedback_policy_path": j7._rel(j7.FEEDBACK_POLICY_PATH),  # noqa: SLF001
            "feedback_policy_sha256": j7._sha256(j7.FEEDBACK_POLICY_PATH),  # noqa: SLF001
            "case_config_path": j7._rel(case_config_path),  # noqa: SLF001
            "case_config_sha256": j7._sha256(case_config_path),  # noqa: SLF001
            "cuda_devices": [x.strip() for x in str(args.cuda_devices).split(",") if x.strip()],
            "headless_steps": int(args.headless_steps),
            "domain_adapt_interval": int(args.domain_adapt_interval),
            "source_out_roots": [j7._rel(p) for p in source_roots],  # noqa: SLF001
        },
        "checks": checks,
        "cases": [
            {
                "name": c.name,
                "cuda_device": "reconstructed",
                "command": ["reconstructed_from_logs_and_telemetry_only"],
                "returncode": c.returncode,
                "pass_basic": c.pass_basic,
                "telemetry_path": c.telemetry_path,
                "field_dump_path": c.field_dump_path,
                "stdout_stderr_log": c.log_rel,
                "run_summary_focus": {
                    "dt_policy": (c.run_summary or {}).get("dt_policy"),
                    "steps_total": (c.run_summary or {}).get("steps_total"),
                    "appendix_c_split_status_counts": (c.run_summary or {}).get("appendix_c_split_status_counts"),
                    "appendix_c_split_execute_action_fraction": (c.run_summary or {}).get(
                        "appendix_c_split_execute_action_fraction"
                    ),
                    "appendix_c_split_feedback_active_fraction": (c.run_summary or {}).get(
                        "appendix_c_split_feedback_active_fraction"
                    ),
                    "appendix_c_split_feedback_core_coupling_applied_fraction": (c.run_summary or {}).get(
                        "appendix_c_split_feedback_core_coupling_applied_fraction"
                    ),
                    "appendix_c_split_cumulative_support_budget_used_max": (c.run_summary or {}).get(
                        "appendix_c_split_cumulative_support_budget_used_max"
                    ),
                    "appendix_c_split_cumulative_daughter_count_max": (c.run_summary or {}).get(
                        "appendix_c_split_cumulative_daughter_count_max"
                    ),
                    "appendix_c_instrumentation_probe_excluded_by_rule": (c.run_summary or {}).get(
                        "appendix_c_instrumentation_probe_excluded_by_rule"
                    ),
                },
            }
            for c in reconstructed
        ],
    }

    rows_doc = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": summary["generated_at_utc"],
        "rows": [
            {
                "name": c.name,
                "cell": str(c.case_payload.get("cell") or ""),
                "split_executed_count": j7._status_count(c.run_summary, "split_executed"),  # noqa: SLF001
                "feedback_active_fraction": j7._float_get(c.run_summary, "appendix_c_split_feedback_active_fraction"),  # noqa: SLF001
                "feedback_core_coupling_applied_fraction": j7._float_get(  # noqa: SLF001
                    c.run_summary, "appendix_c_split_feedback_core_coupling_applied_fraction"
                ),
                "cumulative_support_budget_used_max": j7._float_get(  # noqa: SLF001
                    c.run_summary, "appendix_c_split_cumulative_support_budget_used_max"
                ),
                "cumulative_daughter_count_max": j7._float_get(  # noqa: SLF001
                    c.run_summary, "appendix_c_split_cumulative_daughter_count_max"
                ),
                "dt_hash": (c.run_summary or {}).get("dt_hash"),
                "divergence_report_id_hash": (c.run_summary or {}).get(
                    "appendix_c_instrumentation_divergence_report_id_hash"
                ),
            }
            for c in reconstructed
        ],
    }

    summary_json = reports / f"{SUMMARY_SCHEMA_ID}.json"
    summary_md = reports / f"{SUMMARY_SCHEMA_ID}.md"
    rows_json = reports / f"{ROWS_SCHEMA_ID}.json"
    j7._write_json(summary_json, summary)  # noqa: SLF001
    j7._write_text(summary_md, j7._summary_md(summary))  # noqa: SLF001
    j7._write_json(rows_json, rows_doc)  # noqa: SLF001

    artifacts = [summary_json, summary_md, rows_json]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": j7._now_utc(),  # noqa: SLF001
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j7_custom_family_source_runner",
            "reconstructed_from_existing_outputs": True,
        },
        "artifacts": [j7._rel(p) for p in artifacts],  # noqa: SLF001
        "artifacts_sha256": {j7._rel(p): j7._sha256(p) for p in artifacts},  # noqa: SLF001
    }
    j7._write_json(out_root / "p22_root_manifest_v1.json", manifest)  # noqa: SLF001

    print(f"reconstructed_cases={len(reconstructed)} all_pass={all_pass}")
    print(j7._rel(summary_json))  # noqa: SLF001


if __name__ == "__main__":
    main()
