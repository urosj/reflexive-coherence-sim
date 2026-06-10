#!/usr/bin/env python3
"""G4 mechanical boundedness and drift validation for Appendix G-A."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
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

POLICY_ID = "p22_g4_mechanical_boundedness_validation_policy_v1"
SUMMARY_SCHEMA_ID = "p22_g4_mechanical_boundedness_summary_v1"
ROWS_SCHEMA_ID = "p22_g4_mechanical_boundedness_rows_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S069-e033-i14-appendixga-g4-mechanical-boundedness-2026-03-20-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")

STABLE_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
EXPECTED_BUDGET_POLICY = "p22_appendix_c_action_support_seed_budget_policy_v1"
PROHIBITED_RUNTIME_ACTIONS = {"seed_daughters_unbounded", "mutate_support_unbounded", "execute_split"}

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

EVENT_STEP_KEYS = [
    "appendix_c_event_status",
    "appendix_c_event_reason",
    "appendix_c_event_runtime_action",
    "appendix_c_event_witness_positive",
    "appendix_c_event_routeb_support_present",
    "appendix_c_event_window_stability_present",
    "appendix_c_event_topology_compatible",
    "appendix_c_event_primary_target_admissible",
]

ACTION_STEP_KEYS = [
    "appendix_c_action_status",
    "appendix_c_action_reason",
    "appendix_c_action_runtime_action",
    "appendix_c_action_packet_admissible",
    "appendix_c_action_packet_admissibility_reason",
    "appendix_c_action_support_seed_count",
    "appendix_c_action_support_seed_footprints",
    "appendix_c_action_support_seed_strengths",
    "appendix_c_action_support_seed_nonleaking",
    "appendix_c_action_support_seed_budget",
    "appendix_c_action_support_seed_budget_policy_id",
]


@dataclass(frozen=True)
class RunSpec:
    rerun: int
    case_name: str
    regime_label: str
    action_enabled: bool
    packet_id: str
    cuda_device: str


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


def _normalize_jsonish(value: Any) -> Any:
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float):
        v = 0.0 if value == -0.0 else value
        return round(float(v), 12)
    if isinstance(value, dict):
        return {str(k): _normalize_jsonish(v) for k, v in sorted(value.items(), key=lambda x: str(x[0]))}
    if isinstance(value, list):
        return [_normalize_jsonish(v) for v in value]
    return value


def _hash_jsonish(value: Any) -> str:
    canonical = _normalize_jsonish(value)
    payload = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _extract_hook_stream(stdout: str) -> Path:
    match = TELEMETRY_RE.search(stdout)
    if not match:
        raise ValueError("No [TELEMETRY] hook_stream marker found")
    path = Path(str(match.group("path")).strip())
    if path.is_absolute():
        return path
    return (ROOT / path).resolve()


def _run_sim(spec: RunSpec) -> dict[str, Any]:
    cmd = list(COMMON_ARGS)
    cmd.extend(["--appendix-c-event-regime-label", spec.regime_label])
    if spec.action_enabled:
        cmd.extend(
            [
                "--appendix-c-action-enabled",
                "--appendix-c-action-policy-id",
                SEEDABLE_POLICY_ID,
                "--appendix-c-action-policy-path",
                str(SEEDABLE_POLICY_PATH),
                "--appendix-c-action-packet-id",
                spec.packet_id,
            ]
        )
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-g4")
    env["CUDA_VISIBLE_DEVICES"] = str(spec.cuda_device)
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Run failed ({spec.case_name}, rerun={spec.rerun}, action_enabled={spec.action_enabled})\n"
            f"{proc.stdout}\n{proc.stderr}"
        )
    hook_stream = _extract_hook_stream(proc.stdout + proc.stderr)
    rows: list[dict[str, Any]] = []
    run_summary: dict[str, Any] | None = None
    with hook_stream.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            try:
                obj = json.loads(text)
            except json.JSONDecodeError:
                continue
            if obj.get("stage") == "post_core_pre_closure":
                rows.append(obj)
            elif obj.get("stage") == "run_summary":
                run_summary = obj
    if run_summary is None:
        raise ValueError(f"Missing run_summary in hook stream: {hook_stream}")
    if not rows:
        raise ValueError(f"Missing post_core_pre_closure rows in hook stream: {hook_stream}")
    return {
        "spec": spec,
        "hook_stream": str(hook_stream),
        "run_summary": run_summary,
        "rows": rows,
    }


def _classify_packet(rows: list[dict[str, Any]]) -> str:
    statuses = [str(r.get("appendix_c_action_status") or "none") for r in rows]
    if any(s == "bifurcation_seedable_only" for s in statuses):
        return "bifurcation_seedable_only"
    if any(s == "bifurcation_preview_only" for s in statuses):
        return "bifurcation_preview_only"
    if any(s == "candidate" for s in statuses):
        return "candidate"
    return "none"


def _rows_action_payload_hash(rows: list[dict[str, Any]]) -> str:
    seq: list[dict[str, Any]] = []
    for row in rows:
        seq.append({k: row.get(k) for k in ACTION_STEP_KEYS})
    return _hash_jsonish(seq)


def _rows_action_payload_semantic_hash(rows: list[dict[str, Any]]) -> str:
    seq: list[dict[str, Any]] = []
    for row in rows:
        budget = row.get("appendix_c_action_support_seed_budget") or {}
        seq.append(
            {
                "appendix_c_action_status": row.get("appendix_c_action_status"),
                "appendix_c_action_reason": row.get("appendix_c_action_reason"),
                "appendix_c_action_runtime_action": row.get("appendix_c_action_runtime_action"),
                "appendix_c_action_packet_admissible": row.get("appendix_c_action_packet_admissible"),
                "appendix_c_action_packet_admissibility_reason": row.get(
                    "appendix_c_action_packet_admissibility_reason"
                ),
                "appendix_c_action_support_seed_count": row.get("appendix_c_action_support_seed_count"),
                "appendix_c_action_support_seed_nonleaking": row.get(
                    "appendix_c_action_support_seed_nonleaking"
                ),
                "appendix_c_action_support_seed_budget_policy_id": row.get(
                    "appendix_c_action_support_seed_budget_policy_id"
                ),
                "appendix_c_action_support_seed_budget_allocated_count": budget.get("allocated_count"),
                "appendix_c_action_support_seed_budget_cumulative_bounded": budget.get(
                    "cumulative_bounded"
                ),
                "appendix_c_action_support_seed_budget_require_nonleaking": budget.get(
                    "require_nonleaking"
                ),
            }
        )
    return _hash_jsonish(seq)


def _rows_event_payload_hash(rows: list[dict[str, Any]]) -> str:
    seq: list[dict[str, Any]] = []
    for row in rows:
        seq.append({k: row.get(k) for k in EVENT_STEP_KEYS})
    return _hash_jsonish(seq)


def _validate_seed_bounds(rows: list[dict[str, Any]]) -> tuple[bool, dict[str, Any]]:
    max_seed_count = 0
    cumulative_seed_count = 0
    cumulative_seed_area = 0.0
    max_alloc = 0
    nonleaking_all = True
    bad_shape = False
    for row in rows:
        seed_count = int(row.get("appendix_c_action_support_seed_count") or 0)
        footprints = row.get("appendix_c_action_support_seed_footprints") or []
        strengths = row.get("appendix_c_action_support_seed_strengths") or []
        nonleaking = bool(row.get("appendix_c_action_support_seed_nonleaking", True))
        budget = row.get("appendix_c_action_support_seed_budget") or {}
        alloc = int(budget.get("allocated_count") or 0)

        max_seed_count = max(max_seed_count, seed_count)
        max_alloc = max(max_alloc, alloc)
        cumulative_seed_count += seed_count
        nonleaking_all = nonleaking_all and nonleaking

        if seed_count != len(footprints) or seed_count != len(strengths):
            return False, {
                "max_seed_count": max_seed_count,
                "max_allocated_count": max_alloc,
                "cumulative_seed_count": cumulative_seed_count,
                "cumulative_seed_area": cumulative_seed_area,
                "nonleaking_all": nonleaking_all,
                "bad_shape": True,
            }
        if seed_count > alloc:
            return False, {
                "max_seed_count": max_seed_count,
                "max_allocated_count": max_alloc,
                "cumulative_seed_count": cumulative_seed_count,
                "cumulative_seed_area": cumulative_seed_area,
                "nonleaking_all": nonleaking_all,
                "bad_shape": True,
            }
        for fp in footprints:
            if not (isinstance(fp, list) and len(fp) == 4):
                bad_shape = True
                continue
            x0, y0, x1, y1 = [float(v) for v in fp]
            if not (x0 <= x1 and y0 <= y1):
                bad_shape = True
            if min(x0, y0, x1, y1) < 0.0 or max(x0, y0, x1, y1) > 4096.0:
                bad_shape = True
            cumulative_seed_area += (x1 - x0 + 1.0) * (y1 - y0 + 1.0)

    ok = not bad_shape
    return ok, {
        "max_seed_count": max_seed_count,
        "max_allocated_count": max_alloc,
        "cumulative_seed_count": cumulative_seed_count,
        "cumulative_seed_area": cumulative_seed_area,
        "nonleaking_all": nonleaking_all,
        "bad_shape": bad_shape,
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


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


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Appendix G-A G4 Mechanical Boundedness",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    parser.add_argument("--cuda-devices", default="0,1,2,3")
    parser.add_argument("--max-workers", type=int, default=4)
    return parser.parse_args()


def _parse_cuda_devices(text: str) -> list[str]:
    devices = [tok.strip() for tok in str(text).split(",") if tok.strip()]
    if not devices:
        raise ValueError("--cuda-devices must provide at least one id")
    return devices


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"
    cuda_devices = _parse_cuda_devices(str(args.cuda_devices))
    max_workers = max(1, min(int(args.max_workers), len(cuda_devices)))

    specs: list[RunSpec] = []
    assign_idx = 0
    for rerun in (1, 2):
        specs.extend(
            [
                RunSpec(
                    rerun,
                    "stable_baseline_event_only",
                    "routeb_legible_split_support",
                    False,
                    STABLE_PACKET,
                    cuda_devices[(assign_idx + 0) % len(cuda_devices)],
                ),
                RunSpec(
                    rerun,
                    "stable_seedable",
                    "routeb_legible_split_support",
                    True,
                    STABLE_PACKET,
                    cuda_devices[(assign_idx + 1) % len(cuda_devices)],
                ),
                RunSpec(
                    rerun,
                    "interface_seedable",
                    "interface_replacement_split_adjacent",
                    True,
                    STABLE_PACKET,
                    cuda_devices[(assign_idx + 2) % len(cuda_devices)],
                ),
                RunSpec(
                    rerun,
                    "blocked_seedable",
                    "blocked_split_adjacent",
                    True,
                    STABLE_PACKET,
                    cuda_devices[(assign_idx + 3) % len(cuda_devices)],
                ),
                RunSpec(
                    rerun,
                    "negative_seedable",
                    "negative_control",
                    True,
                    STABLE_PACKET,
                    cuda_devices[(assign_idx + 4) % len(cuda_devices)],
                ),
            ]
        )
        assign_idx += 5

    run_results: list[dict[str, Any]] = []
    futures = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        for spec in specs:
            futures.append(pool.submit(_run_sim, spec))
        for fut in as_completed(futures):
            run_results.append(fut.result())
    run_results.sort(key=lambda x: (x["spec"].rerun, x["spec"].case_name))

    indexed: dict[tuple[int, str], dict[str, Any]] = {}
    for item in run_results:
        spec: RunSpec = item["spec"]
        indexed[(spec.rerun, spec.case_name)] = item

    row_report: list[dict[str, Any]] = []
    for item in run_results:
        spec: RunSpec = item["spec"]
        rows = item["rows"]
        run_summary = item["run_summary"]
        seed_bounds_ok, seed_bounds = _validate_seed_bounds(rows)
        row_report.append(
            {
                "rerun": spec.rerun,
                "case_name": spec.case_name,
                "regime_label": spec.regime_label,
                "action_enabled": spec.action_enabled,
                "cuda_device": spec.cuda_device,
                "hook_stream": item["hook_stream"],
                "sampled_steps": len(rows),
                "packet_classification": _classify_packet(rows),
                "action_payload_hash": _rows_action_payload_hash(rows),
                "action_payload_semantic_hash": _rows_action_payload_semantic_hash(rows),
                "event_payload_hash": _rows_event_payload_hash(rows),
                "split_semantics": run_summary.get("split_semantics"),
                "appendix_c_action_policy_id": run_summary.get("appendix_c_action_policy_id"),
                "appendix_c_action_status_counts_json": run_summary.get("appendix_c_action_status_counts_json"),
                "appendix_c_action_reason_counts_json": run_summary.get("appendix_c_action_reason_counts_json"),
                "appendix_c_action_seedable_action_fraction": run_summary.get(
                    "appendix_c_action_seedable_action_fraction"
                ),
                "appendix_c_event_status_counts_json": run_summary.get("appendix_c_event_status_counts_json"),
                "seed_bounds_ok": seed_bounds_ok,
                "seed_bounds": seed_bounds,
            }
        )

    checks: dict[str, bool] = {}

    stable_rows = [r for r in row_report if r["case_name"] == "stable_seedable"]
    nonstable_rows = [r for r in row_report if r["case_name"] in ("interface_seedable", "blocked_seedable", "negative_seedable")]

    checks["no_uncontrolled_support_drift_pass"] = all(
        bool(r["seed_bounds_ok"]) and bool(r["seed_bounds"]["nonleaking_all"]) for r in stable_rows
    )
    checks["no_runaway_accumulation_loop_pass"] = all(
        int(r["seed_bounds"]["cumulative_seed_count"]) <= int(r["sampled_steps"]) * max(1, int(r["seed_bounds"]["max_allocated_count"]))
        for r in stable_rows
    )
    checks["cumulative_seed_footprint_bounded_pass"] = all(
        float(r["seed_bounds"]["cumulative_seed_area"]) <= float(r["sampled_steps"]) * max(1, int(r["seed_bounds"]["max_allocated_count"])) * 64.0
        for r in stable_rows
    )
    checks["seed_budget_enforcement_pass"] = all(
        str(r.get("appendix_c_action_policy_id") or "") == SEEDABLE_POLICY_ID
        and int(r["seed_bounds"]["max_seed_count"]) <= int(r["seed_bounds"]["max_allocated_count"])
        and bool(r["seed_bounds_ok"])
        for r in [x for x in row_report if x["action_enabled"]]
    )
    checks["no_hidden_policy_bypass_feedback_loop_pass"] = all(
        r["packet_classification"] == "none"
        and int(r["seed_bounds"]["cumulative_seed_count"]) == 0
        for r in nonstable_rows
    )

    # Determinism checks across reruns for action-enabled cases.
    deterministic_cases = ("stable_seedable", "interface_seedable", "blocked_seedable", "negative_seedable")
    checks["classification_determinism_pass"] = all(
        _classify_packet(indexed[(1, case)]["rows"]) == _classify_packet(indexed[(2, case)]["rows"])
        for case in deterministic_cases
    )
    checks["seedable_action_payload_determinism_pass"] = all(
        _rows_action_payload_semantic_hash(indexed[(1, case)]["rows"])
        == _rows_action_payload_semantic_hash(indexed[(2, case)]["rows"])
        for case in deterministic_cases
    )

    checks["seedable_action_payload_exact_hash_match_diagnostic"] = all(
        _rows_action_payload_hash(indexed[(1, case)]["rows"]) == _rows_action_payload_hash(indexed[(2, case)]["rows"])
        for case in deterministic_cases
    )

    checks["no_split_runtime_semantics_introduction_pass"] = all(
        str(item["run_summary"].get("split_semantics") or "") == "none"
        and not any(
            str(row.get("appendix_c_action_runtime_action") or "none") in PROHIBITED_RUNTIME_ACTIONS
            for row in item["rows"]
        )
        for item in run_results
    )

    # Stable off/on invariance: event and carry-forward surfaces unchanged.
    def _stable_invariance_ok(rerun: int) -> bool:
        off = indexed[(rerun, "stable_baseline_event_only")]
        on = indexed[(rerun, "stable_seedable")]
        off_rows = off["rows"]
        on_rows = on["rows"]
        if len(off_rows) != len(on_rows):
            return False
        for key in LEGACY_RUN_KEYS:
            if off["run_summary"].get(key) != on["run_summary"].get(key):
                return False
        for idx in range(len(off_rows)):
            for key in EVENT_STEP_KEYS:
                if off_rows[idx].get(key) != on_rows[idx].get(key):
                    return False
        return True

    checks["no_upstream_event_carryforward_override_pass"] = _stable_invariance_ok(1) and _stable_invariance_ok(2)

    required_check_keys = [k for k in checks.keys() if not k.endswith("_diagnostic")]
    checks["all_pass"] = all(bool(checks[k]) for k in required_check_keys)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ga_g4_mechanical_boundedness_validation",
        },
        "pins": {
            "witness_policy_id": "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
            "event_policy_id": "p22_appendix_c_event_policy_report_only_v1",
            "action_policy_id": SEEDABLE_POLICY_ID,
            "action_policy_path": _rel(SEEDABLE_POLICY_PATH),
            "action_packet_id": STABLE_PACKET,
            "cuda_devices": cuda_devices,
            "max_workers": max_workers,
        },
        "checks": checks,
        "rows": row_report,
    }

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "rows": row_report,
    }

    summary_json = reports / "p22_g4_mechanical_boundedness_summary_v1.json"
    summary_md = reports / "p22_g4_mechanical_boundedness_summary_v1.md"
    rows_json = reports / "p22_g4_mechanical_boundedness_rows_v1.json"
    rows_csv = reports / "p22_g4_mechanical_boundedness_rows_v1.csv"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))
    _write_json(rows_json, rows_payload)
    _write_csv(rows_csv, row_report)

    artifacts = [summary_json, summary_md, rows_json, rows_csv]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ga_g4_mechanical_boundedness_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
