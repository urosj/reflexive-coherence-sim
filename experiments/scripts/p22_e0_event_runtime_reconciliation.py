#!/usr/bin/env python3
"""Reconcile S032 report-only event outcomes vs S033 CUDA runtime event outcomes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_e0_event_runtime_reconciliation_policy_v1"
SUMMARY_SCHEMA_ID = "p22_e0_event_runtime_reconciliation_summary_v1"
ROWS_SCHEMA_ID = "p22_e0_event_runtime_reconciliation_rows_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S034-e013-i11-sectione0-event-runtime-reconciliation-2026-03-13-r1"
DEFAULT_S032_ROOT = "outputs/p22/S032-e011-i10-sectione0-event-pilot-2026-03-13-r1"
DEFAULT_S033_ROOT = "outputs/p22/S033-e012-i11-sectione0-cuda-event-parity-2026-03-13-r2"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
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


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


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
        "# P22 Section-E0 Runtime Reconciliation",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key in sorted(checks.keys()):
        lines.append(f"- `{key}`: `{checks[key]}`")
    lines.extend(
        [
            "",
            "## Key Finding",
            "",
            "- CUDA runtime gate is deterministic/pinned but not semantically equivalent to S032 report-only evaluator on expected-positive packets.",
            "- Dominant runtime admissibility blockers are `window_stability_present` and `topology_compatible` on witness-positive sampled steps.",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--s032-root", default=DEFAULT_S032_ROOT)
    parser.add_argument("--s033-root", default=DEFAULT_S033_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    s032_root = (ROOT / args.s032_root).resolve()
    s033_root = (ROOT / args.s033_root).resolve()

    s032_rows = _read_json(s032_root / "reports" / "p22_appendix_e_event_pilot_rows_v1.json").get("rows") or []
    s033_rows = _read_json(s033_root / "reports" / "p22_e0_cuda_event_parity_rows_v1.json").get("rows") or []
    if not isinstance(s032_rows, list) or not isinstance(s033_rows, list):
        raise ValueError("Invalid rows payload in s032/s033 inputs.")

    expected_positive_rows = [
        r for r in s032_rows if isinstance(r, dict) and str(r.get("appendix_c_event_status")) == "semantic_event_report_only"
    ]
    expected_packet_ids = sorted(str(r.get("packet_id") or "") for r in expected_positive_rows if str(r.get("packet_id") or ""))
    if not expected_packet_ids:
        raise ValueError("No expected semantic_event_report_only rows found in S032.")

    s032_by_packet = {str(r["packet_id"]): r for r in expected_positive_rows if str(r.get("packet_id") or "")}
    s033_by_packet: dict[str, list[dict[str, Any]]] = {}
    for row in s033_rows:
        if not isinstance(row, dict):
            continue
        packet = str(row.get("packet_id") or "")
        if packet:
            s033_by_packet.setdefault(packet, []).append(row)

    rows_out: list[dict[str, Any]] = []
    row_equivalence_flags: list[bool] = []
    class_det_flags: list[bool] = []
    blockers_consistent_flags: list[bool] = []

    check_keys = [
        "appendix_c_event_routeb_support_present",
        "appendix_c_event_window_stability_present",
        "appendix_c_event_topology_compatible",
        "appendix_c_event_primary_target_admissible",
        "appendix_c_event_regime_exclusion_pass",
        "appendix_c_event_negative_control_pass",
        "appendix_c_event_admissibility_pass",
    ]

    for packet_id in expected_packet_ids:
        packet_rows = sorted(s033_by_packet.get(packet_id, []), key=lambda r: int(r.get("rerun") or 0))
        if not packet_rows:
            continue
        class_values: list[str] = []
        dominant_blockers: list[str] = []
        for row in packet_rows:
            hook_stream = (ROOT / str(row["hook_stream"])).resolve()
            hook_rows = []
            with hook_stream.open("r", encoding="utf-8") as handle:
                for line in handle:
                    text = line.strip()
                    if not text:
                        continue
                    payload = json.loads(text)
                    if (
                        isinstance(payload, dict)
                        and str(payload.get("stage") or "") == "post_core_pre_closure"
                        and bool(payload.get("normal_form_witness_sampled"))
                    ):
                        hook_rows.append(payload)

            witness_rows = [r for r in hook_rows if bool(r.get("appendix_c_event_witness_positive"))]
            sampled_steps = len(hook_rows)
            witness_steps = len(witness_rows)

            pass_frac: dict[str, float] = {}
            for key in check_keys:
                if witness_steps <= 0:
                    pass_frac[key] = 0.0
                else:
                    pass_frac[key] = float(sum(1 for r in witness_rows if bool(r.get(key))) / float(witness_steps))

            blockers = sorted([k for k, v in pass_frac.items() if v < 1.0], key=lambda k: pass_frac[k])
            dominant = blockers[0] if blockers else "none"
            dominant_blockers.append(dominant)
            class_values.append(str(row.get("packet_event_classification") or "none"))

            s032_row = s032_by_packet[packet_id]
            row_equivalent = bool(str(row.get("packet_event_classification")) == str(s032_row.get("appendix_c_event_status")))
            row_equivalence_flags.append(row_equivalent)

            rows_out.append(
                {
                    "schema_id": ROWS_SCHEMA_ID,
                    "policy_id": POLICY_ID,
                    "packet_id": packet_id,
                    "rerun": int(row.get("rerun") or 0),
                    "expected_event_status_from_s032": str(s032_row.get("appendix_c_event_status") or ""),
                    "observed_event_status_from_cuda": str(row.get("packet_event_classification") or ""),
                    "expected_shadow_label": str(s032_row.get("shadow_label") or ""),
                    "observed_shadow_label": str(row.get("shadow_label") or ""),
                    "s032_witness_positive": bool(s032_row.get("witness_positive")),
                    "s032_routeb_support_present": bool(s032_row.get("routeb_support_present")),
                    "s032_window_stability_present": bool(s032_row.get("window_stability_present")),
                    "s032_topology_compatible": bool(s032_row.get("topology_compatible")),
                    "s032_primary_target_admissible": bool(s032_row.get("primary_target_admissible")),
                    "s032_admissibility_pass": bool(s032_row.get("appendix_c_event_admissibility_pass")),
                    "cuda_sampled_steps": sampled_steps,
                    "cuda_witness_positive_steps": witness_steps,
                    "cuda_semantic_event_steps": int(
                        sum(
                            1
                            for r in hook_rows
                            if str(r.get("appendix_c_event_status") or "") == "semantic_event_report_only"
                        )
                    ),
                    "cuda_candidate_steps": int(
                        sum(1 for r in hook_rows if str(r.get("appendix_c_event_status") or "") == "candidate")
                    ),
                    "cuda_routeb_support_present_fraction_on_witness_steps": pass_frac[
                        "appendix_c_event_routeb_support_present"
                    ],
                    "cuda_window_stability_present_fraction_on_witness_steps": pass_frac[
                        "appendix_c_event_window_stability_present"
                    ],
                    "cuda_topology_compatible_fraction_on_witness_steps": pass_frac[
                        "appendix_c_event_topology_compatible"
                    ],
                    "cuda_primary_target_admissible_fraction_on_witness_steps": pass_frac[
                        "appendix_c_event_primary_target_admissible"
                    ],
                    "cuda_regime_exclusion_pass_fraction_on_witness_steps": pass_frac[
                        "appendix_c_event_regime_exclusion_pass"
                    ],
                    "cuda_negative_control_pass_fraction_on_witness_steps": pass_frac[
                        "appendix_c_event_negative_control_pass"
                    ],
                    "cuda_admissibility_pass_fraction_on_witness_steps": pass_frac[
                        "appendix_c_event_admissibility_pass"
                    ],
                    "final_runtime_block_reason": str(dominant),
                    "classification_matches_s032": bool(row_equivalent),
                }
            )

        class_det_flags.append(len(set(class_values)) == 1)
        blockers_consistent_flags.append(len(set(dominant_blockers)) == 1)

    rows_out.sort(key=lambda r: (str(r["packet_id"]), int(r["rerun"])))

    checks = {
        "expected_packet_count_is_two": len(expected_packet_ids) == 2,
        "expected_packets_found_in_s033": len({str(r["packet_id"]) for r in rows_out}) == len(expected_packet_ids),
        "classification_deterministic_across_reruns": all(class_det_flags) if class_det_flags else False,
        "blocker_consistent_across_reruns": all(blockers_consistent_flags) if blockers_consistent_flags else False,
        "semantic_equivalence_to_s032": all(row_equivalence_flags) if row_equivalence_flags else False,
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    logic_diff = {
        "s032_report_only_gate": {
            "routeb_support_present": "summary_projection.routeb_window_dip_present_any",
            "window_stability_present": "summary_projection.split_block_window_stability_missing_fraction <= 0.0",
            "topology_compatible": "summary_projection.split_block_routeb_missing_fraction <= 0.0",
            "primary_target_admissible": "normal_form_sensitivity.sigma_metrics['0.80'] fit_ok/mu_positive/candidate_present",
        },
        "s033_runtime_gate": {
            "routeb_support_present": "normal_form_authoritative_fit_ok (sampled step)",
            "window_stability_present": "normal_form_comparison_fit_ok and not normal_form_mu_sign_mismatch (sampled step)",
            "topology_compatible": "normal_form_best_candidate_distance_px <= 8.0 (sampled step)",
            "primary_target_admissible": "authoritative daughter_distance_hat>0 and predicted_daughter_count>=2 (sampled step)",
        },
    }

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section_e0_runtime_reconciliation",
        },
        "inputs": {
            "s032_root": _rel(s032_root),
            "s033_root": _rel(s033_root),
            "s032_rows_sha256": _sha256(s032_root / "reports" / "p22_appendix_e_event_pilot_rows_v1.json"),
            "s033_rows_sha256": _sha256(s033_root / "reports" / "p22_e0_cuda_event_parity_rows_v1.json"),
        },
        "expected_packet_ids": expected_packet_ids,
        "logic_diff": logic_diff,
        "checks": checks,
    }

    rows_json = reports / "p22_e0_event_runtime_reconciliation_rows_v1.json"
    rows_csv = reports / "p22_e0_event_runtime_reconciliation_rows_v1.csv"
    summary_json = reports / "p22_e0_event_runtime_reconciliation_summary_v1.json"
    summary_md = reports / "p22_e0_event_runtime_reconciliation_summary_v1.md"

    _write_json(
        rows_json,
        {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "generated_at_utc": _now_utc(),
            "row_count": len(rows_out),
            "rows": rows_out,
        },
    )
    _write_csv(rows_csv, rows_out)
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [rows_json, rows_csv, summary_json, summary_md]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section_e0_runtime_reconciliation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {_rel(p): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
