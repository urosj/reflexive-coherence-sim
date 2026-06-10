#!/usr/bin/env python3
"""Build time-aligned interface/dt comparison sheets from S84 video telemetry."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any


SCHEMA_ROWS = "p21e_i10_interface_sheet_rows_v1"
SCHEMA_SUMMARY = "p21e_i10_interface_sheet_summary_v1"
SCHEMA_ALIGNMENT = "p21e_i10_frame_alignment_table_v1"
SCHEMA_REPLACEMENT = "p21e_i10_interface_replacement_test_v1"
SCHEMA_MANIFEST = "p21e_output_manifest_v1"
POLICY_ID = "p21e_i10_interface_sheet_policy_v1"
SNAPSHOT_INTERVAL = 10


@dataclass(frozen=True)
class Combo:
    combo_label: str
    combo_id: str
    regime: str


COMBOS: tuple[Combo, ...] = (
    Combo("stable_a", "fs0p00-tb0p50-ss0p08-sl0p35", "stable"),
    Combo("stable_b", "fs0p10-tb0p50-ss0p08-sl0p50", "stable"),
    Combo("unstable_a", "fs0p00-tb0p50-ss0p05-sl0p50", "unstable"),
    Combo("unstable_b", "fs0p10-tb0p50-ss0p05-sl0p35", "unstable"),
)

WINDOWS: dict[str, tuple[int, int]] = {
    "cell1": (500, 600),
    "cell4": (400, 500),
}

BASELINE_ANCHORS: dict[str, int] = {
    "cell1": 549,
    "cell4": 429,
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _ensure(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _mean(values: list[float]) -> float | None:
    if not values:
        return None
    return float(sum(values) / len(values))


def _quantize(value: float | None, digits: int = 12) -> float | None:
    if value is None:
        return None
    return float(f"{float(value):.{digits}g}")


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _iter_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def _build_rows(root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    long_rows: list[dict[str, Any]] = []
    packet_rows: list[dict[str, Any]] = []
    alignment_rows: list[dict[str, Any]] = []

    for combo in COMBOS:
        for cell_id in ("cell1", "cell4"):
            w0, w1 = WINDOWS[cell_id]
            anchor = BASELINE_ANCHORS[cell_id]
            packet_root = root / combo.combo_id / cell_id
            telemetry_dir = packet_root / "outputs" / "readback-telemetry"
            telemetry_files = sorted(telemetry_dir.glob("*.jsonl"))
            if len(telemetry_files) != 1:
                raise ValueError(f"Expected exactly one telemetry file in {telemetry_dir}, observed={len(telemetry_files)}")
            telemetry_path = telemetry_files[0]

            dip_summary_path = packet_root / "dt_dip" / "reports" / "dt_collapse_summary_v1.json"
            dip_summary = _load_json(dip_summary_path)
            selected_range = dict(dip_summary.get("selected_range") or {})
            first_dip_step = selected_range.get("first_dip_step")
            missing_in_locked_window = not isinstance(first_dip_step, int)
            dt_dip_window_min = selected_range.get("dt_min")

            pre_by_step: dict[int, dict[str, Any]] = {}
            post_by_step: dict[int, dict[str, Any]] = {}
            pre_dt_values: list[float] = []

            for rec in _iter_jsonl(telemetry_path):
                if rec.get("record_type") == "metadata":
                    continue
                step = rec.get("step")
                if not isinstance(step, int) or step < w0 or step > w1:
                    continue
                stage = rec.get("stage")
                if stage == "post_core_pre_closure":
                    pre_by_step[step] = rec
                    dtv = rec.get("dt")
                    if isinstance(dtv, (int, float)):
                        pre_dt_values.append(float(dtv))
                elif stage == "post_closure":
                    post_by_step[step] = rec

            if not pre_by_step:
                raise ValueError(f"No post_core_pre_closure rows in dip window for {combo.combo_id}/{cell_id}")
            dt_baseline = float(median(pre_dt_values)) if pre_dt_values else 0.0
            dt_collapse_threshold = 0.8 * dt_baseline

            collapse_flags: list[float] = []
            ifc_values: list[float] = []
            mask_churn_values: list[float] = []
            births_values: list[float] = []
            prunes_values: list[float] = []
            n_active_values: list[float] = []
            dt_values: list[float] = []

            for step in range(w0, w1 + 1):
                pre = pre_by_step.get(step, {})
                post = post_by_step.get(step, {})
                dt = pre.get("dt")
                ifc = pre.get("spark_proxy_interface_concentration")
                mask_churn = pre.get("mask_churn")
                births = post.get("closure_births")
                prunes = post.get("closure_prunes")
                n_active = post.get("n_active")

                dt_f = float(dt) if isinstance(dt, (int, float)) else None
                ifc_f = float(ifc) if isinstance(ifc, (int, float)) else None
                mask_churn_f = float(mask_churn) if isinstance(mask_churn, (int, float)) else None
                births_f = float(births) if isinstance(births, (int, float)) else 0.0
                prunes_f = float(prunes) if isinstance(prunes, (int, float)) else 0.0
                n_active_f = float(n_active) if isinstance(n_active, (int, float)) else None
                collapsed = bool(dt_f is not None and dt_f < dt_collapse_threshold)

                frame_index_floor = step // SNAPSHOT_INTERVAL
                frame_step_floor = frame_index_floor * SNAPSHOT_INTERVAL
                frame_index_nearest = int(round(step / SNAPSHOT_INTERVAL))
                frame_step_nearest = frame_index_nearest * SNAPSHOT_INTERVAL

                long_rows.append(
                    {
                        "combo_label": combo.combo_label,
                        "combo_id": combo.combo_id,
                        "regime": combo.regime,
                        "cell_id": cell_id,
                        "window_start": w0,
                        "window_end": w1,
                        "step": step,
                        "step_offset_vs_baseline_anchor": step - anchor,
                        "frame_index_floor": frame_index_floor,
                        "frame_step_floor": frame_step_floor,
                        "frame_index_nearest": frame_index_nearest,
                        "frame_step_nearest": frame_step_nearest,
                        "dt": dt_f,
                        "dt_baseline_median_in_window": dt_baseline,
                        "dt_collapse_threshold_0p8_baseline": dt_collapse_threshold,
                        "dt_collapsed_0p8_baseline": collapsed,
                        "spark_proxy_interface_concentration": ifc_f,
                        "interface_high_0p8": bool(ifc_f is not None and ifc_f >= 0.8),
                        "mask_churn": mask_churn_f,
                        "closure_births": births_f,
                        "closure_prunes": prunes_f,
                        "n_active": n_active_f,
                        "first_dip_step": first_dip_step,
                        "missing_in_locked_window": missing_in_locked_window,
                    }
                )

                if dt_f is not None:
                    dt_values.append(dt_f)
                    collapse_flags.append(1.0 if collapsed else 0.0)
                if ifc_f is not None:
                    ifc_values.append(ifc_f)
                if mask_churn_f is not None:
                    mask_churn_values.append(mask_churn_f)
                births_values.append(births_f)
                prunes_values.append(prunes_f)
                if n_active_f is not None:
                    n_active_values.append(n_active_f)

            packet_rows.append(
                {
                    "combo_label": combo.combo_label,
                    "combo_id": combo.combo_id,
                    "regime": combo.regime,
                    "cell_id": cell_id,
                    "window_start": w0,
                    "window_end": w1,
                    "first_dip_step": first_dip_step,
                    "missing_in_locked_window": missing_in_locked_window,
                    "dt_dip_window_min_from_lens": _quantize(float(dt_dip_window_min)) if isinstance(dt_dip_window_min, (int, float)) else None,
                    "dt_min_in_window": _quantize(min(dt_values) if dt_values else None),
                    "dt_median_in_window": _quantize(median(dt_values) if dt_values else None),
                    "dt_collapse_fraction_0p8_baseline": _quantize(_mean(collapse_flags)),
                    "spark_proxy_interface_concentration_mean": _quantize(_mean(ifc_values)),
                    "spark_proxy_interface_concentration_min": _quantize(min(ifc_values) if ifc_values else None),
                    "spark_proxy_interface_concentration_max": _quantize(max(ifc_values) if ifc_values else None),
                    "interface_high_fraction_0p8": _quantize(_mean([1.0 if v >= 0.8 else 0.0 for v in ifc_values])),
                    "mask_churn_mean": _quantize(_mean(mask_churn_values)),
                    "closure_births_total": _quantize(sum(births_values)),
                    "closure_prunes_total": _quantize(sum(prunes_values)),
                    "n_active_mean": _quantize(_mean(n_active_values)),
                    "telemetry_path": str(telemetry_path),
                    "dt_dip_summary_path": str(dip_summary_path),
                }
            )

            alignment_rows.append(
                {
                    "combo_label": combo.combo_label,
                    "combo_id": combo.combo_id,
                    "regime": combo.regime,
                    "cell_id": cell_id,
                    "first_dip_step": first_dip_step,
                    "missing_in_locked_window": missing_in_locked_window,
                    "frame_index_floor_at_first_dip": (first_dip_step // SNAPSHOT_INTERVAL) if isinstance(first_dip_step, int) else None,
                    "frame_step_floor_at_first_dip": ((first_dip_step // SNAPSHOT_INTERVAL) * SNAPSHOT_INTERVAL) if isinstance(first_dip_step, int) else None,
                    "frame_index_nearest_at_first_dip": int(round(first_dip_step / SNAPSHOT_INTERVAL)) if isinstance(first_dip_step, int) else None,
                    "frame_step_nearest_at_first_dip": (int(round(first_dip_step / SNAPSHOT_INTERVAL)) * SNAPSHOT_INTERVAL) if isinstance(first_dip_step, int) else None,
                    "snapshot_interval": SNAPSHOT_INTERVAL,
                    "baseline_anchor_step": anchor,
                    "baseline_anchor_frame_nearest": int(round(anchor / SNAPSHOT_INTERVAL)),
                }
            )

    return long_rows, packet_rows, alignment_rows


def _group_summary(packet_rows: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in packet_rows:
        key = (str(row["regime"]), str(row["cell_id"]))
        groups.setdefault(key, []).append(row)

    out: dict[str, Any] = {}
    for (regime, cell_id), rows in sorted(groups.items()):
        collapse = [float(r["dt_collapse_fraction_0p8_baseline"]) for r in rows if isinstance(r.get("dt_collapse_fraction_0p8_baseline"), (int, float))]
        ifc_mean = [float(r["spark_proxy_interface_concentration_mean"]) for r in rows if isinstance(r.get("spark_proxy_interface_concentration_mean"), (int, float))]
        ifc_high = [float(r["interface_high_fraction_0p8"]) for r in rows if isinstance(r.get("interface_high_fraction_0p8"), (int, float))]
        births = [float(r["closure_births_total"]) for r in rows if isinstance(r.get("closure_births_total"), (int, float))]
        prunes = [float(r["closure_prunes_total"]) for r in rows if isinstance(r.get("closure_prunes_total"), (int, float))]
        missing = [1.0 if bool(r.get("missing_in_locked_window")) else 0.0 for r in rows]
        out[f"{regime}_{cell_id}"] = {
            "packet_count": len(rows),
            "dt_collapse_fraction_mean": _quantize(_mean(collapse)),
            "interface_concentration_mean": _quantize(_mean(ifc_mean)),
            "interface_high_fraction_mean": _quantize(_mean(ifc_high)),
            "closure_births_total_mean": _quantize(_mean(births)),
            "closure_prunes_total_mean": _quantize(_mean(prunes)),
            "missing_in_locked_window_fraction": _quantize(_mean(missing)),
        }
    return out


def _replacement_test(group: dict[str, Any]) -> dict[str, Any]:
    verdict_by_cell: dict[str, Any] = {}
    all_yes = True
    for cell_id in ("cell1", "cell4"):
        s = group.get(f"stable_{cell_id}", {})
        u = group.get(f"unstable_{cell_id}", {})
        stable_collapse = float(s.get("dt_collapse_fraction_mean") or 0.0)
        unstable_collapse = float(u.get("dt_collapse_fraction_mean") or 0.0)
        stable_ifc = float(s.get("interface_concentration_mean") or 0.0)
        unstable_ifc = float(u.get("interface_concentration_mean") or 0.0)
        unstable_high = float(u.get("interface_high_fraction_mean") or 0.0)

        condition = (
            (stable_collapse >= 0.05)
            and (unstable_collapse <= 0.001)
            and (unstable_ifc >= stable_ifc + 0.35)
            and (unstable_high >= 0.95)
        )
        all_yes = all_yes and condition
        verdict_by_cell[cell_id] = {
            "stable_dt_collapse_fraction_mean": _quantize(stable_collapse),
            "unstable_dt_collapse_fraction_mean": _quantize(unstable_collapse),
            "stable_interface_concentration_mean": _quantize(stable_ifc),
            "unstable_interface_concentration_mean": _quantize(unstable_ifc),
            "unstable_interface_high_fraction_mean": _quantize(unstable_high),
            "replacement_pattern_detected": bool(condition),
        }
    return {
        "question": "does inward migration coincide with replacement of dt-collapse by persistent high interface concentration?",
        "verdict": "yes" if all_yes else "mixed",
        "verdict_by_cell": verdict_by_cell,
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"No rows for CSV: {path}")
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _write_md_summary(path: Path, summary: dict[str, Any], replacement: dict[str, Any]) -> None:
    lines = [
        "# P21E I10 Interface/Dt Time-Aligned Sheet Summary",
        "",
        f"- generated_at_utc: `{summary.get('generated_at_utc')}`",
        f"- policy_id: `{summary.get('policy_id')}`",
        f"- out_root: `{summary.get('out_root')}`",
        "",
        "## Group Means",
    ]
    for key, row in (summary.get("group_summary") or {}).items():
        lines.extend(
            [
                f"- {key}",
                f"  - dt_collapse_fraction_mean: `{row.get('dt_collapse_fraction_mean')}`",
                f"  - interface_concentration_mean: `{row.get('interface_concentration_mean')}`",
                f"  - interface_high_fraction_mean: `{row.get('interface_high_fraction_mean')}`",
                f"  - missing_in_locked_window_fraction: `{row.get('missing_in_locked_window_fraction')}`",
            ]
        )
    lines.extend(
        [
            "",
            "## Replacement Test",
            f"- question: `{replacement.get('question')}`",
            f"- verdict: `{replacement.get('verdict')}`",
            "",
            "## Scope Guard",
            "- analysis-only from authoritative roots; no runtime semantics changes.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", required=True, help="Output root (e.g., outputs/p21e/S86-...-r1).")
    parser.add_argument(
        "--source-root",
        default="outputs/p21e/S84-i10-video-examples-2026-03-11-r1",
        help="Authoritative S84 source root.",
    )
    args = parser.parse_args()

    out_root = Path(args.out_root).resolve()
    src_root = Path(args.source_root).resolve()
    reports_dir = out_root / "reports"
    _ensure(reports_dir)

    long_rows, packet_rows, alignment_rows = _build_rows(src_root)
    group = _group_summary(packet_rows)
    replacement = _replacement_test(group)

    rows_json_path = reports_dir / "p21e_i10_interface_sheet_rows_v1.json"
    rows_csv_path = reports_dir / "p21e_i10_interface_sheet_rows_v1.csv"
    packet_json_path = reports_dir / "p21e_i10_interface_sheet_packet_summary_v1.json"
    alignment_json_path = reports_dir / "p21e_i10_frame_alignment_table_v1.json"
    alignment_csv_path = reports_dir / "p21e_i10_frame_alignment_table_v1.csv"
    replacement_json_path = reports_dir / "p21e_i10_interface_replacement_test_v1.json"
    replacement_md_path = reports_dir / "p21e_i10_interface_replacement_test_v1.md"
    root_manifest_path = out_root / "p21e_root_manifest_v1.json"

    rows_payload = {
        "schema_id": SCHEMA_ROWS,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "source_root": str(src_root),
        "rows_count": len(long_rows),
        "rows": long_rows,
    }
    _write_json(rows_json_path, rows_payload)
    _write_csv(rows_csv_path, long_rows)

    summary_payload = {
        "schema_id": SCHEMA_SUMMARY,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "source_root": str(src_root),
        "out_root": str(out_root),
        "packet_count": len(packet_rows),
        "packet_rows": packet_rows,
        "group_summary": group,
    }
    _write_json(packet_json_path, summary_payload)

    alignment_payload = {
        "schema_id": SCHEMA_ALIGNMENT,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "snapshot_interval": SNAPSHOT_INTERVAL,
        "rows_count": len(alignment_rows),
        "rows": alignment_rows,
    }
    _write_json(alignment_json_path, alignment_payload)
    _write_csv(alignment_csv_path, alignment_rows)

    replacement_payload = {
        "schema_id": SCHEMA_REPLACEMENT,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "group_summary": group,
        "replacement_test": replacement,
    }
    _write_json(replacement_json_path, replacement_payload)
    _write_md_summary(replacement_md_path, summary_payload, replacement)

    manifest = {
        "schema_id": SCHEMA_MANIFEST,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {"lane": "explore_only", "non_promotion": True},
        "source_root": str(src_root),
        "out_root": str(out_root),
        "artifacts": [
            str(rows_json_path),
            str(rows_csv_path),
            str(packet_json_path),
            str(alignment_json_path),
            str(alignment_csv_path),
            str(replacement_json_path),
            str(replacement_md_path),
        ],
        "artifact_hashes_sha256": {
            str(rows_json_path): _sha256(rows_json_path),
            str(rows_csv_path): _sha256(rows_csv_path),
            str(packet_json_path): _sha256(packet_json_path),
            str(alignment_json_path): _sha256(alignment_json_path),
            str(alignment_csv_path): _sha256(alignment_csv_path),
            str(replacement_json_path): _sha256(replacement_json_path),
            str(replacement_md_path): _sha256(replacement_md_path),
        },
        "checks": {
            "source_root_exists": src_root.exists(),
            "rows_count_expected": 808,
            "rows_count_observed": len(long_rows),
            "packet_count_expected": 8,
            "packet_count_observed": len(packet_rows),
            "alignment_count_expected": 8,
            "alignment_count_observed": len(alignment_rows),
            "replacement_verdict": replacement.get("verdict"),
        },
    }
    _write_json(root_manifest_path, manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "source_root": str(src_root),
                "rows_count": len(long_rows),
                "packet_count": len(packet_rows),
                "replacement_verdict": replacement.get("verdict"),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

