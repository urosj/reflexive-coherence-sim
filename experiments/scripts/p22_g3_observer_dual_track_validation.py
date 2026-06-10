#!/usr/bin/env python3
"""G3 observer dual-track validation for Appendix G-A seedable wave."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
PYTHON = ROOT / "venv" / "bin" / "python"
SEEDABLE_POLICY_ID = "p22_appendix_c_action_policy_bifurcation_seedable_v1"
SEEDABLE_POLICY_PATH = (
    ROOT
    / "experiments"
    / "policies"
    / "v22"
    / "appendix_c_action"
    / f"{SEEDABLE_POLICY_ID}.json"
)
SUMMARY_SCHEMA_ID = "p22_g3_observer_dual_track_validation_summary_v1"
POLICY_ID = "p22_g3_observer_dual_track_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S068-e032-i14-appendixga-g3-observer-dual-track-2026-03-20-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")

STABLE_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"

COMMON_ARGS = [
    str(PYTHON),
    str(SIM),
    "--headless",
    "--headless-steps",
    "20",
    "--storage-mode",
    "memory",
    "--snapshot-interval",
    "100",
    "--no-vispy",
    "--seed",
    "1",
    "--normal-form-witness-enabled",
    "--normal-form-witness-policy-id",
    "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
    "--normal-form-witness-every-n-steps",
    "1",
    "--appendix-c-event-enabled",
    "--appendix-c-event-policy-id",
    "p22_appendix_c_event_policy_report_only_v1",
]

LEGACY_RUN_KEYS = [
    "shadow_partition_policy_id",
    "shadow_split_semantics",
    "split_semantics",
    "topology_witness_policy_id",
    "appendix_c_event_policy_id",
    "appendix_c_event_status_counts_json",
    "appendix_c_event_reason_counts_json",
]

LEGACY_STEP_KEYS = [
    "appendix_c_event_status",
    "appendix_c_event_reason",
    "appendix_c_event_runtime_action",
    "appendix_c_event_witness_positive",
    "appendix_c_event_routeb_support_present",
    "appendix_c_event_window_stability_present",
    "appendix_c_event_topology_compatible",
    "appendix_c_event_primary_target_admissible",
    "spark_proxy_interface_concentration",
    "spark_mask_interface_fraction",
]

SPLIT_AWARE_STEP_KEYS = [
    "appendix_c_action_status",
    "appendix_c_action_reason",
    "appendix_c_action_runtime_action",
    "appendix_c_action_packet_admissible",
    "appendix_c_action_packet_admissibility_reason",
    "appendix_c_action_support_seed_count",
    "appendix_c_action_support_seed_nonleaking",
    "appendix_c_action_support_seed_budget_policy_id",
    "appendix_c_action_support_seed_budget",
]


@dataclass
class PairCase:
    name: str
    regime_label: str
    packet_id: str
    action_policy_id: str
    action_policy_path: Path


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_jsonl_last(path: Path, stage: str) -> dict[str, Any] | None:
    if not path.exists():
        return None
    last: dict[str, Any] | None = None
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(payload.get("stage") or "") == stage:
                last = payload
    return last


def _read_jsonl_rows(path: Path, stage: str) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(payload.get("stage") or "") == stage:
                rows.append(payload)
    return rows


def _action_status_rank(status: str) -> int:
    order = {
        "none": 0,
        "candidate": 1,
        "bifurcation_preview_only": 2,
        "bifurcation_seedable_only": 3,
    }
    return int(order.get(status, -1))


def _event_status_rank(status: str) -> int:
    order = {
        "none": 0,
        "candidate": 1,
        "semantic_event_report_only": 2,
    }
    return int(order.get(status, -1))


def _select_decisive_step(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not rows:
        return None
    return max(
        rows,
        key=lambda row: (
            _action_status_rank(str(row.get("appendix_c_action_status") or "none")),
            _event_status_rank(str(row.get("appendix_c_event_status") or "none")),
            int(row.get("normal_form_step") or row.get("step") or 0),
        ),
    )


def _extract_telemetry_path(stdout: str) -> Path | None:
    match = TELEMETRY_RE.search(stdout)
    if not match:
        return None
    path = Path(match.group("path"))
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def _run(mode: str, case: PairCase) -> dict[str, Any]:
    if mode not in ("off", "on"):
        raise ValueError(f"unsupported mode: {mode}")
    args = list(COMMON_ARGS)
    args.extend(["--appendix-c-event-regime-label", case.regime_label])
    if mode == "on":
        args.extend(
            [
                "--appendix-c-action-enabled",
                "--appendix-c-action-policy-id",
                case.action_policy_id,
                "--appendix-c-action-policy-path",
                str(case.action_policy_path),
                "--appendix-c-action-packet-id",
                case.packet_id,
            ]
        )
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-g3")
    proc = subprocess.run(
        args,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    out = proc.stdout + proc.stderr
    telemetry_path = _extract_telemetry_path(out)
    run_summary = _read_jsonl_last(telemetry_path, "run_summary") if telemetry_path else None
    sampled_rows = _read_jsonl_rows(telemetry_path, "post_core_pre_closure") if telemetry_path else []
    step_payload = _select_decisive_step(sampled_rows)
    return {
        "mode": mode,
        "name": case.name,
        "returncode": int(proc.returncode),
        "telemetry_path": str(telemetry_path) if telemetry_path is not None else None,
        "run_summary": run_summary,
        "step_payload": step_payload,
        "sampled_row_count": int(len(sampled_rows)),
    }


def _build_fallback_probe_policy(out_root: Path) -> tuple[str, Path]:
    base = json.loads(SEEDABLE_POLICY_PATH.read_text(encoding="utf-8"))
    fallback_id = "p22_appendix_c_action_policy_bifurcation_seedable_g3_fallback_probe_v1"
    base["policy_id"] = fallback_id
    base["probe_metadata"] = {
        "non_authoritative_probe": True,
        "authoritative_lineage_replacement_allowed": False,
        "purpose": "g3_observer_disagreement_diagnostic_only",
    }
    contract = base.setdefault("policy_contract", {})
    support_seed_budget = contract.setdefault("support_seed_budget_contract", {})
    support_seed_budget["budget_policy_id"] = ""
    support_seed_budget["cumulative_bounded"] = True
    support_seed_budget["require_nonleaking"] = True
    path = out_root / "policies" / f"{fallback_id}.json"
    _write_json(path, base)
    return fallback_id, path


def _legacy_run_view(payload: dict[str, Any] | None) -> dict[str, Any]:
    if payload is None:
        return {}
    return {k: payload.get(k) for k in LEGACY_RUN_KEYS}


def _legacy_step_view(payload: dict[str, Any] | None) -> dict[str, Any]:
    if payload is None:
        return {}
    return {k: payload.get(k) for k in LEGACY_STEP_KEYS}


def _split_step_view(payload: dict[str, Any] | None) -> dict[str, Any]:
    if payload is None:
        return {}
    return {k: payload.get(k) for k in SPLIT_AWARE_STEP_KEYS}


def _legacy_event_positive(step: dict[str, Any]) -> bool:
    return str(step.get("appendix_c_event_status") or "none") == "semantic_event_report_only"


def _seedable_positive(step: dict[str, Any]) -> bool:
    return str(step.get("appendix_c_action_status") or "none") == "bifurcation_seedable_only"


def _preview_positive(step: dict[str, Any]) -> bool:
    return str(step.get("appendix_c_action_status") or "none") == "bifurcation_preview_only"


def _disagreement_class(legacy_pos: bool, seed_pos: bool, preview_pos: bool) -> str:
    if legacy_pos and seed_pos:
        return "legacy_positive_seedable_positive"
    if legacy_pos and preview_pos and (not seed_pos):
        return "legacy_positive_seedable_blocked_preview_only"
    if legacy_pos and (not seed_pos) and (not preview_pos):
        return "legacy_positive_action_none"
    if (not legacy_pos) and (seed_pos or preview_pos):
        return "legacy_negative_action_positive"
    return "legacy_action_aligned_nonpositive"


def _write_rows_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = sorted(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256(path: Path) -> str:
    return __import__("hashlib").sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 G3 Observer Dual-Track Validation",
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
    lines.extend(["", "## Pair Rows", ""])
    for row in summary["rows"]:
        lines.append(
            f"- `{row['case_name']}`: off_rc={row['off_returncode']} on_rc={row['on_returncode']} "
            f"legacy_pos={row['legacy_event_positive']} seedable_pos={row['seedable_positive']} "
            f"preview_pos={row['preview_positive']} disagreement={row['disagreement_class']}"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    fallback_policy_id, fallback_policy_path = _build_fallback_probe_policy(out_root)

    cases = [
        PairCase(
            name="stable_authoritative",
            regime_label="routeb_legible_split_support",
            packet_id=STABLE_PACKET,
            action_policy_id=SEEDABLE_POLICY_ID,
            action_policy_path=SEEDABLE_POLICY_PATH,
        ),
        PairCase(
            name="interface_authoritative",
            regime_label="interface_replacement_split_adjacent",
            packet_id=STABLE_PACKET,
            action_policy_id=SEEDABLE_POLICY_ID,
            action_policy_path=SEEDABLE_POLICY_PATH,
        ),
        PairCase(
            name="blocked_authoritative",
            regime_label="blocked_split_adjacent",
            packet_id=STABLE_PACKET,
            action_policy_id=SEEDABLE_POLICY_ID,
            action_policy_path=SEEDABLE_POLICY_PATH,
        ),
        PairCase(
            name="negative_authoritative",
            regime_label="negative_control",
            packet_id=STABLE_PACKET,
            action_policy_id=SEEDABLE_POLICY_ID,
            action_policy_path=SEEDABLE_POLICY_PATH,
        ),
        PairCase(
            name="stable_fallback_probe",
            regime_label="routeb_legible_split_support",
            packet_id=STABLE_PACKET,
            action_policy_id=fallback_policy_id,
            action_policy_path=fallback_policy_path,
        ),
    ]

    rows: list[dict[str, Any]] = []
    failure_rows: list[str] = []
    disagreement_rows: list[dict[str, Any]] = []
    for case in cases:
        off = _run("off", case)
        on = _run("on", case)
        off_step = off.get("step_payload") or {}
        on_step = on.get("step_payload") or {}
        legacy_pos = _legacy_event_positive(on_step)
        seed_pos = _seedable_positive(on_step)
        preview_pos = _preview_positive(on_step)
        disagreement = _disagreement_class(
            legacy_pos=legacy_pos,
            seed_pos=seed_pos,
            preview_pos=preview_pos,
        )
        is_probe_case = bool(case.action_policy_id == fallback_policy_id)
        row = {
            "case_name": case.name,
            "regime_label": case.regime_label,
            "packet_id": case.packet_id,
            "action_policy_id_on": case.action_policy_id,
            "non_authoritative_probe_case": bool(is_probe_case),
            "authoritative_acceptance_eligible_case": bool(not is_probe_case),
            "off_returncode": int(off.get("returncode", -1)),
            "on_returncode": int(on.get("returncode", -1)),
            "legacy_event_positive": bool(legacy_pos),
            "seedable_positive": bool(seed_pos),
            "preview_positive": bool(preview_pos),
            "disagreement_class": disagreement,
            "off_legacy_run": _legacy_run_view(off.get("run_summary")),
            "on_legacy_run": _legacy_run_view(on.get("run_summary")),
            "off_legacy_step": _legacy_step_view(off_step),
            "on_legacy_step": _legacy_step_view(on_step),
            "on_split_aware_step": _split_step_view(on_step),
        }
        rows.append(row)
        if row["off_returncode"] != 0 or row["on_returncode"] != 0:
            failure_rows.append(case.name)
        if disagreement != "legacy_action_aligned_nonpositive":
            disagreement_rows.append(
                {
                    "case_name": case.name,
                    "disagreement_class": disagreement,
                    "legacy_event_status": str(on_step.get("appendix_c_event_status") or "none"),
                    "action_status": str(on_step.get("appendix_c_action_status") or "none"),
                    "action_reason": str(on_step.get("appendix_c_action_reason") or ""),
                    "action_runtime_action": str(on_step.get("appendix_c_action_runtime_action") or "none"),
                }
            )

    checks: dict[str, bool] = {}
    checks["pair_runs_success_pass"] = len(failure_rows) == 0
    checks["baseline_observer_surfaces_emitted_pass"] = all(
        isinstance(r["off_legacy_run"], dict)
        and isinstance(r["on_legacy_run"], dict)
        and all(k in r["off_legacy_run"] for k in LEGACY_RUN_KEYS)
        and all(k in r["on_legacy_run"] for k in LEGACY_RUN_KEYS)
        and isinstance(r["off_legacy_step"], dict)
        and isinstance(r["on_legacy_step"], dict)
        and all(k in r["off_legacy_step"] for k in LEGACY_STEP_KEYS)
        and all(k in r["on_legacy_step"] for k in LEGACY_STEP_KEYS)
        for r in rows
    )
    checks["split_aware_observer_surfaces_emitted_pass"] = all(
        isinstance(r["on_split_aware_step"], dict)
        and all(k in r["on_split_aware_step"] for k in SPLIT_AWARE_STEP_KEYS)
        for r in rows
    )
    checks["explicit_disagreement_report_emitted_pass"] = len(disagreement_rows) >= 1
    checks["criterion_not_legacy_only_pass"] = any(
        r["seedable_positive"] or r["preview_positive"] for r in rows
    )
    checks["non_blocking_legacy_observer_rule_pass"] = (
        len(disagreement_rows) >= 1
        and all(
            "legacy" not in str(item.get("action_reason") or "").lower()
            for item in disagreement_rows
        )
    )
    checks["fallback_probe_non_authoritative_exclusion_pass"] = all(
        (
            bool(r.get("authoritative_acceptance_eligible_case"))
            or (not bool(r.get("seedable_positive")))
        )
        for r in rows
    )
    carry_forward_equal = True
    for r in rows:
        for key in LEGACY_RUN_KEYS:
            if r["off_legacy_run"].get(key) != r["on_legacy_run"].get(key):
                carry_forward_equal = False
                break
        for key in ("appendix_c_event_status", "appendix_c_event_reason", "appendix_c_event_runtime_action"):
            if r["off_legacy_step"].get(key) != r["on_legacy_step"].get(key):
                carry_forward_equal = False
                break
    checks["carryforward_consumer_readability_pass"] = bool(carry_forward_equal)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    disagreement_report = {
        "schema_id": "p22_g3_observer_dual_track_disagreement_report_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "observer_dual_track_non_blocking_rule": {
            "legacy_observer_disagreement_diagnostic_only": True,
            "legacy_observer_disagreement_may_not_suppress_or_certify_seedable_without_policy": True,
        },
        "disagreement_count": int(len(disagreement_rows)),
        "rows": disagreement_rows,
    }
    row_report = {
        "schema_id": "p22_g3_observer_dual_track_rows_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "row_count": int(len(rows)),
        "rows": rows,
    }
    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ga_g3_observer_dual_track_validation",
        },
        "policy_probe_artifacts": {
            "fallback_probe_policy_id": fallback_policy_id,
            "fallback_probe_policy_path": _rel(fallback_policy_path),
            "fallback_probe_non_authoritative": True,
        },
        "acceptance_scope": {
            "authoritative_acceptance_excludes_non_authoritative_probe_cases": True,
            "non_authoritative_probe_case_names": [
                r["case_name"] for r in rows if bool(r.get("non_authoritative_probe_case"))
            ],
        },
        "checks": checks,
        "rows": [
            {
                "case_name": r["case_name"],
                "off_returncode": r["off_returncode"],
                "on_returncode": r["on_returncode"],
                "non_authoritative_probe_case": r["non_authoritative_probe_case"],
                "authoritative_acceptance_eligible_case": r["authoritative_acceptance_eligible_case"],
                "legacy_event_positive": r["legacy_event_positive"],
                "seedable_positive": r["seedable_positive"],
                "preview_positive": r["preview_positive"],
                "disagreement_class": r["disagreement_class"],
            }
            for r in rows
        ],
    }

    summary_json = reports / "p22_g3_observer_dual_track_validation_summary_v1.json"
    summary_md = reports / "p22_g3_observer_dual_track_validation_summary_v1.md"
    rows_json = reports / "p22_g3_observer_dual_track_rows_v1.json"
    rows_csv = reports / "p22_g3_observer_dual_track_rows_v1.csv"
    disagreement_json = reports / "p22_g3_observer_dual_track_disagreement_report_v1.json"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))
    _write_json(rows_json, row_report)
    _write_rows_csv(rows_csv, row_report["rows"])
    _write_json(disagreement_json, disagreement_report)

    artifacts = [
        summary_json,
        summary_md,
        rows_json,
        rows_csv,
        disagreement_json,
        fallback_policy_path,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ga_g3_observer_dual_track_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
