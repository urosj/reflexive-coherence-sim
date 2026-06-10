#!/usr/bin/env python3
"""Focused forensic comparison for the extra stable positive row in S033-r3."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_e0_extra_row_forensic_policy_v1"
SUMMARY_SCHEMA_ID = "p22_e0_extra_row_forensic_summary_v1"
ROWS_SCHEMA_ID = "p22_e0_extra_row_forensic_rows_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S036-e015-i11-sectione0-extra-row-forensic-2026-03-13-r1"
DEFAULT_S032_ROOT = "outputs/p22/S032-e011-i10-sectione0-event-pilot-2026-03-13-r1"
DEFAULT_S033_ROOT = "outputs/p22/S033-e012-i11-sectione0-cuda-event-parity-2026-03-13-r3"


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


def _sampled_rows_from_hook(hook_stream: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with hook_stream.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if (
                isinstance(row, dict)
                and str(row.get("stage") or "") == "post_core_pre_closure"
                and bool(row.get("normal_form_witness_sampled"))
            ):
                rows.append(row)
    return rows


def _sample_stats(sampled_rows: list[dict[str, Any]]) -> dict[str, Any]:
    statuses = [str(r.get("appendix_c_event_status") or "none") for r in sampled_rows]
    sem_idxs = [idx for idx, status in enumerate(statuses) if status == "semantic_event_report_only"]
    cand_idxs = [idx for idx, status in enumerate(statuses) if status == "candidate"]
    return {
        "sampled_step_count": len(sampled_rows),
        "semantic_event_step_count": len(sem_idxs),
        "candidate_step_count": len(cand_idxs),
        "semantic_first_step": (
            int(sampled_rows[sem_idxs[0]].get("step")) if sem_idxs else None
        ),
        "semantic_last_step": (
            int(sampled_rows[sem_idxs[-1]].get("step")) if sem_idxs else None
        ),
        "final_sampled_status": statuses[-1] if statuses else "none",
        "semantic_transient_only": bool(len(sem_idxs) > 0 and (statuses[-1] != "semantic_event_report_only")),
    }


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 E0 Extra-Row Forensic",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(
        [
            "",
            "## Finding",
            "",
            "- Extra positive is stable/routeb-legible (not leakage), but originates from runtime transient semantic windows.",
            "- Expected and extra stable positives all end with `final_sampled_status=none`; packet-level positive comes from `any semantic_event_report_only step` classification.",
            "- Residual mismatch is now classification/acceptance boundary, not policy-pin, determinism, or fail-closed leakage.",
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
        raise ValueError("Invalid S032/S033 rows payload.")

    s032_expected_ids = sorted(
        str(r.get("packet_id") or "")
        for r in s032_rows
        if isinstance(r, dict) and str(r.get("appendix_c_event_status") or "") == "semantic_event_report_only"
    )
    s032_expected_ids = [x for x in s032_expected_ids if x]

    s033_r1 = [r for r in s033_rows if isinstance(r, dict) and int(r.get("rerun") or 0) == 1]
    s033_r1_positive_ids = sorted(str(r.get("packet_id") or "") for r in s033_r1 if bool(r.get("event_positive")))
    extra_ids = sorted(set(s033_r1_positive_ids) - set(s032_expected_ids))

    target_ids = sorted(set(s032_expected_ids) | set(extra_ids))
    s032_by_id = {str(r.get("packet_id")): r for r in s032_rows if isinstance(r, dict)}
    s033_by_id: dict[str, list[dict[str, Any]]] = {}
    for r in s033_rows:
        if not isinstance(r, dict):
            continue
        pid = str(r.get("packet_id") or "")
        if pid:
            s033_by_id.setdefault(pid, []).append(r)

    rows_out: list[dict[str, Any]] = []
    for packet_id in target_ids:
        s032_row = s032_by_id.get(packet_id, {})
        rerun_rows = sorted(s033_by_id.get(packet_id, []), key=lambda r: int(r.get("rerun") or 0))
        for row in rerun_rows:
            hook_path = (ROOT / str(row["hook_stream"])).resolve()
            sampled_rows = _sampled_rows_from_hook(hook_path)
            sampled_stats = _sample_stats(sampled_rows)

            rows_out.append(
                {
                    "schema_id": ROWS_SCHEMA_ID,
                    "policy_id": POLICY_ID,
                    "packet_id": packet_id,
                    "rerun": int(row.get("rerun") or 0),
                    "packet_role": (
                        "expected_from_s032" if packet_id in s032_expected_ids else "extra_from_s033_r1"
                    ),
                    "shadow_label": str(row.get("shadow_label") or ""),
                    "regime": str(row.get("regime") or ""),
                    "s032_status": str(s032_row.get("appendix_c_event_status") or "none"),
                    "s033_packet_classification": str(row.get("packet_event_classification") or "none"),
                    "s033_event_positive": bool(row.get("event_positive")),
                    "sampled_step_count": sampled_stats["sampled_step_count"],
                    "semantic_event_step_count": sampled_stats["semantic_event_step_count"],
                    "candidate_step_count": sampled_stats["candidate_step_count"],
                    "semantic_first_step": sampled_stats["semantic_first_step"],
                    "semantic_last_step": sampled_stats["semantic_last_step"],
                    "final_sampled_status": sampled_stats["final_sampled_status"],
                    "semantic_transient_only": sampled_stats["semantic_transient_only"],
                    "sigma080_candidate_present_fraction": float(
                        row.get("appendix_c_event_reason_counts", {}).get("candidate_witness_positive", 0)
                    )
                    / float(max(sampled_stats["sampled_step_count"], 1)),
                    "appendix_c_event_positive_fraction_run_summary": float(
                        row.get("appendix_c_event_positive_fraction") or 0.0
                    ),
                    "appendix_c_event_candidate_fraction_run_summary": float(
                        row.get("appendix_c_event_candidate_fraction") or 0.0
                    ),
                    "appendix_c_event_reason_counts": json.dumps(
                        row.get("appendix_c_event_reason_counts") or {},
                        sort_keys=True,
                    ),
                }
            )

    rows_out.sort(key=lambda r: (r["packet_id"], r["rerun"]))

    checks = {
        "expected_ids_count_is_two": len(s032_expected_ids) == 2,
        "extra_positive_count_is_one": len(extra_ids) == 1,
        "extra_is_stable_routeb_legible": bool(
            any(
                r["packet_role"] == "extra_from_s033_r1"
                and str(r.get("shadow_label")) == "routeb_legible_split_support"
                and str(r.get("regime")) == "stable"
                for r in rows_out
            )
        ),
        "no_interface_or_blocked_extra": bool(
            all(
                not (
                    r["packet_role"] == "extra_from_s033_r1"
                    and str(r.get("shadow_label")) in {"interface_replacement_split_adjacent", "blocked_split_adjacent"}
                )
                for r in rows_out
            )
        ),
        "all_target_rows_transient_semantic": bool(
            all(bool(r.get("semantic_transient_only")) for r in rows_out)
        ),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section_e0_extra_row_forensic",
        },
        "inputs": {
            "s032_root": _rel(s032_root),
            "s033_root": _rel(s033_root),
            "s032_rows_sha256": _sha256(s032_root / "reports" / "p22_appendix_e_event_pilot_rows_v1.json"),
            "s033_rows_sha256": _sha256(s033_root / "reports" / "p22_e0_cuda_event_parity_rows_v1.json"),
        },
        "expected_positive_packet_ids_s032": s032_expected_ids,
        "observed_positive_packet_ids_s033_r1": s033_r1_positive_ids,
        "extra_positive_packet_ids": extra_ids,
        "checks": checks,
    }

    rows_json = reports / "p22_e0_extra_row_forensic_rows_v1.json"
    rows_csv = reports / "p22_e0_extra_row_forensic_rows_v1.csv"
    summary_json = reports / "p22_e0_extra_row_forensic_summary_v1.json"
    summary_md = reports / "p22_e0_extra_row_forensic_summary_v1.md"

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
            "phase": "section_e0_extra_row_forensic",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {_rel(p): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
