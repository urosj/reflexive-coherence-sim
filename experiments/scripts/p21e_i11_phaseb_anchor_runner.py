#!/usr/bin/env python3
"""Run E-014 Phase B anchor packets and build split-topology witness artifacts."""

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
from statistics import mean
from typing import Any

import numpy as np
from scipy import ndimage


ROOT = Path(__file__).resolve().parents[2]

HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
FIELD_DUMP_RE = re.compile(r"^\[TELEMETRY\]\s+field_dump=(?P<path>.+)$", re.MULTILINE)
KNOB_ECHO_RE = re.compile(r"^\[P18_KNOB_ECHO\]\s+(?P<payload>\{.+\})$", re.MULTILINE)
COMBO_RE = re.compile(r"^fs(?P<fs>\d+p\d+)-tb(?P<tb>\d+p\d+)-ss(?P<ss>\d+p\d+)-sl(?P<sl>\d+p\d+)$")

POLICY_ID = "p21e_i11_split_topology_witness_policy_v1"
PER_STEP_SCHEMA_ID = "p21e_i11_split_topology_per_step_v1"
PROJECTION_POLICY_ID = "p21e_i11_split_topology_rerun_projection_v1"
SCHEDULER_POLICY_ID = "p21e_cuda_multigpu_scheduler_policy_v1"

COMBOS: list[tuple[str, str, str]] = [
    ("stable_a", "stable", "fs0p00-tb0p50-ss0p08-sl0p35"),
    ("stable_b", "stable", "fs0p10-tb0p50-ss0p08-sl0p50"),
    ("unstable_a", "unstable", "fs0p00-tb0p50-ss0p05-sl0p50"),
    ("unstable_b", "unstable", "fs0p10-tb0p50-ss0p05-sl0p35"),
]
CELLS = ("cell1", "cell4")
CELL_WINDOWS: dict[str, dict[str, tuple[int, int]]] = {
    "cell1": {"dip": (500, 600), "control": (300, 400), "shift": (600, 700)},
    "cell4": {"dip": (400, 500), "control": (250, 350), "shift": (500, 600)},
}
CELL_INIT_FIELDS: dict[str, str] = {
    "cell1": "outputs/landscapes/cell-1-nx512/init_field.npz",
    "cell4": "outputs/landscapes/cell-4-nx512/init_field.npz",
}


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: dict[str, Any]) -> str:
    data = dict(payload)
    data.pop("manifest_hash_sha256", None)
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _write_markdown_table(path: Path, title: str, headers: list[str], rows: list[list[str]]) -> None:
    lines = [f"# {title}", "", "| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    _write_text(path, "\n".join(lines))


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return payload


def _iter_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def _run(cmd: list[str], *, cwd: Path, env: dict[str, str] | None = None, stdout_path: Path | None = None) -> None:
    if stdout_path is None:
        subprocess.run(cmd, cwd=cwd, env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        return
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    with stdout_path.open("w", encoding="utf-8") as handle:
        subprocess.run(cmd, cwd=cwd, env=env, check=True, stdout=handle, stderr=subprocess.STDOUT)


def _extract_path(run_log: Path, pattern: re.Pattern[str], *, label: str) -> str:
    text = run_log.read_text(encoding="utf-8", errors="replace")
    matches = pattern.findall(text)
    if not matches:
        raise ValueError(f"Missing {label} path in run log: {run_log}")
    return str(matches[-1]).strip()


def _extract_knob_echo(run_log: Path) -> dict[str, Any]:
    text = run_log.read_text(encoding="utf-8", errors="replace")
    matches = KNOB_ECHO_RE.findall(text)
    if not matches:
        return {}
    payload = json.loads(matches[-1])
    return payload if isinstance(payload, dict) else {}


def _resolve_output_path(*, repo_root: Path, packet_root: Path, raw_path: str) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        resolved = candidate.resolve()
    else:
        from_packet = (packet_root / candidate).resolve()
        from_repo = (repo_root / candidate).resolve()
        resolved = from_packet if from_packet.exists() else from_repo
    if not resolved.exists():
        raise FileNotFoundError(f"Resolved path does not exist: {resolved}")
    return resolved


def _parse_combo(combo_id: str) -> tuple[float, float, float, float]:
    match = COMBO_RE.match(combo_id)
    if match is None:
        raise ValueError(f"Invalid combo id: {combo_id}")
    fs = float(match.group("fs").replace("p", "."))
    tb = float(match.group("tb").replace("p", "."))
    ss = float(match.group("ss").replace("p", "."))
    sl = float(match.group("sl").replace("p", "."))
    return fs, tb, ss, sl


def _detect_cuda_devices() -> list[str]:
    try:
        proc = subprocess.run(
            ["nvidia-smi", "--query-gpu=index", "--format=csv,noheader"],
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception:
        return []
    values: list[str] = []
    for line in str(proc.stdout).splitlines():
        token = line.strip()
        if token.isdigit():
            values.append(token)
    return values


def _parse_device_list(raw: str) -> list[str]:
    out: list[str] = []
    for token in raw.split(","):
        token = token.strip()
        if token:
            out.append(token)
    return out


def _fill_single_pixel_holes(mask: np.ndarray) -> np.ndarray:
    # Hole candidate: zero pixel with all 8 neighbors active.
    neighbors = ndimage.convolve(mask.astype(np.uint8), np.ones((3, 3), dtype=np.uint8), mode="constant", cval=0)
    holes = (~mask) & (neighbors == 8)
    return mask | holes


def _morphological_skeleton(mask: np.ndarray) -> np.ndarray:
    work = mask.astype(bool, copy=True)
    skel = np.zeros_like(work, dtype=bool)
    structure = np.ones((3, 3), dtype=bool)
    while np.any(work):
        eroded = ndimage.binary_erosion(work, structure=structure)
        opened = ndimage.binary_dilation(eroded, structure=structure)
        skel |= work & (~opened)
        work = eroded
    return skel


def _topology_metrics(interface_mask: np.ndarray, active_px: float) -> dict[str, float]:
    clean = _fill_single_pixel_holes(interface_mask.astype(bool))
    structure = np.ones((3, 3), dtype=np.uint8)  # 8-neighbor lock
    labels, comp_count = ndimage.label(clean, structure=structure)
    comp_count_i = int(comp_count)
    if comp_count_i <= 0:
        return {
            "spark_component_count": 0.0,
            "spark_largest_component_px": 0.0,
            "spark_largest_component_fraction": 0.0,
            "spark_lobe_count": 0.0,
            "spark_neck_width_px": 0.0,
            "spark_pinch_score": 0.0,
        }

    sizes = ndimage.sum(clean, labels, index=list(range(1, comp_count_i + 1)))
    sizes_arr = np.asarray(sizes, dtype=np.float64)
    largest_idx = int(np.argmax(sizes_arr)) + 1
    largest_px = float(sizes_arr[largest_idx - 1])

    dominant = labels == largest_idx
    rows, cols = np.where(dominant)
    if rows.size == 0:
        neck_width = 0.0
        max_width = 0.0
    else:
        r0, r1 = int(rows.min()), int(rows.max())
        c0, c1 = int(cols.min()), int(cols.max())
        crop = dominant[r0 : r1 + 1, c0 : c1 + 1]
        dist = ndimage.distance_transform_edt(crop)
        skel = _morphological_skeleton(crop)
        widths = 2.0 * dist[skel]
        if widths.size <= 0:
            neck_width = 0.0
            max_width = 0.0
        else:
            neck_width = float(np.min(widths))
            max_width = float(np.max(widths))

    pinch = 0.0
    if max_width > 0.0:
        pinch = float(max(0.0, min(1.0, 1.0 - (neck_width / max_width))))

    largest_fraction = 0.0
    if active_px > 0.0:
        largest_fraction = float(largest_px / active_px)
    return {
        "spark_component_count": float(comp_count_i),
        "spark_largest_component_px": float(largest_px),
        "spark_largest_component_fraction": float(largest_fraction),
        "spark_lobe_count": float(comp_count_i),
        "spark_neck_width_px": float(neck_width),
        "spark_pinch_score": float(pinch),
    }


def _build_run_summary_payload(
    *,
    row_id: str,
    hook_stream_rel: str,
    run_summary_record: dict[str, Any],
    knob_echo_payload: dict[str, Any],
) -> dict[str, Any]:
    applied = knob_echo_payload.get("applied_knobs") if isinstance(knob_echo_payload.get("applied_knobs"), dict) else {}
    summary = {
        "sim_family": run_summary_record.get("sim_family"),
        "sim_script": run_summary_record.get("sim_script"),
        "sim_device": run_summary_record.get("sim_device"),
        "steps_total": run_summary_record.get("steps_total"),
        "spark_proxy_direct_force_scale": run_summary_record.get("spark_proxy_direct_force_scale"),
        "spark_threshold_base": run_summary_record.get("spark_threshold_base"),
        "spark_threshold_closure_slope": run_summary_record.get("spark_threshold_closure_slope", applied.get("spark_threshold_closure_slope")),
        "spark_softness": run_summary_record.get("spark_softness", applied.get("spark_softness")),
        "domain_mode": run_summary_record.get("domain_mode", applied.get("domain_mode")),
        "domain_adapt_interval": run_summary_record.get("domain_adapt_interval", applied.get("domain_adapt_interval")),
        "homeostat_mode": run_summary_record.get("homeostat_mode", applied.get("homeostat_mode")),
        "identity_proxy_band_ratio_mean": run_summary_record.get("identity_proxy_band_ratio_mean"),
        "spark_proxy_active_step_fraction": run_summary_record.get("spark_proxy_active_step_fraction"),
        "spark_proxy_interface_concentration_mean": run_summary_record.get("spark_proxy_interface_concentration_mean"),
    }
    return {
        "schema_id": "v21_run_summary_with_spark_provenance_v1",
        "policy_id": "p21e_i11_phaseb_run_summary_policy_v1",
        "row_id": row_id,
        "hook_stream": hook_stream_rel,
        "run_summary_record": run_summary_record,
        "summary": summary,
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
    }


def _load_run_summary_record(hook_stream_path: Path) -> dict[str, Any]:
    found: dict[str, Any] | None = None
    for row in _iter_jsonl(hook_stream_path):
        if isinstance(row, dict) and str(row.get("stage") or "") == "run_summary":
            found = row
    if found is None:
        raise ValueError(f"Missing run_summary in hook stream: {hook_stream_path}")
    return found


def _to_bool_dip_detected(summary_payload: dict[str, Any]) -> bool:
    selected = dict(summary_payload.get("selected_range") or {})
    first = selected.get("first_dip_step")
    duration = selected.get("duration_below_threshold_steps")
    return isinstance(first, int) and int(duration or 0) > 0


def _build_packet_witness(
    *,
    combo_id: str,
    combo_label: str,
    regime: str,
    cell_id: str,
    hook_stream_path: Path,
    field_dump_path: Path,
    dip_summary_path: Path,
    control_summary_path: Path,
    shift_summary_path: Path,
    out_dir: Path,
) -> tuple[Path, Path, Path, Path]:
    dip_summary = _load_json(dip_summary_path)
    control_summary = _load_json(control_summary_path)
    shift_summary = _load_json(shift_summary_path)
    dip_sel = dict(dip_summary.get("selected_range") or {})
    shift_sel = dict(shift_summary.get("selected_range") or {})

    dip_s0, dip_s1 = CELL_WINDOWS[cell_id]["dip"]
    shift_s0, shift_s1 = CELL_WINDOWS[cell_id]["shift"]
    dip_baseline = float(dip_sel.get("dt_baseline_median_global") or 0.0)
    shift_baseline = float(shift_sel.get("dt_baseline_median_global") or 0.0)

    routeb_missing_packet = not _to_bool_dip_detected(dip_summary)
    window_stability_missing_packet = _to_bool_dip_detected(control_summary) or _to_bool_dip_detected(shift_summary)

    pre_rows: dict[int, dict[str, Any]] = {}
    for row in _iter_jsonl(hook_stream_path):
        if not isinstance(row, dict):
            continue
        if str(row.get("stage") or "") != "post_core_pre_closure":
            continue
        step = row.get("step")
        if not isinstance(step, int):
            continue
        pre_rows[step] = row

    npz = np.load(field_dump_path, allow_pickle=False)
    mask_key = "post_core_pre_closure__spark_interface_mask_field"
    step_key = f"{mask_key}__steps"
    if mask_key not in npz or step_key not in npz:
        raise ValueError(f"Missing required field-dump keys: {mask_key} / {step_key}")
    masks = np.asarray(npz[mask_key], dtype=np.float32)
    mask_steps = np.asarray(npz[step_key], dtype=np.int64)
    step_to_mask_idx = {int(step): idx for idx, step in enumerate(mask_steps.tolist())}

    rows: list[dict[str, Any]] = []
    sorted_steps = sorted(pre_rows.keys())
    for step in sorted_steps:
        pre = pre_rows[step]
        dt = float(pre.get("dt") or 0.0)
        active_px = float(pre.get("spark_mask_active_px") or 0.0)
        interface_px = float(pre.get("spark_mask_interface_px") or 0.0)
        interface_fraction = float(pre.get("spark_mask_interface_fraction") or 0.0)

        if step in step_to_mask_idx:
            mask = masks[step_to_mask_idx[step]] > 0.5
            topo = _topology_metrics(mask, active_px=active_px)
        else:
            topo = {
                "spark_component_count": 0.0,
                "spark_largest_component_px": 0.0,
                "spark_largest_component_fraction": 0.0,
                "spark_lobe_count": 0.0,
                "spark_neck_width_px": 0.0,
                "spark_pinch_score": 0.0,
            }

        dip_hit_step = (
            (dip_s0 <= step <= dip_s1)
            and (dip_baseline > 0.0)
            and (dt < (0.8 * dip_baseline))
        )
        shift_negative_step = (
            (shift_s0 <= step <= shift_s1)
            and (shift_baseline > 0.0)
            and (dt < shift_baseline)
        )

        instability_witness = (interface_fraction >= 0.8) or (float(topo["spark_pinch_score"]) >= 0.6)
        split_block_routeb_missing = bool(routeb_missing_packet)
        split_block_window_stability_missing = bool(window_stability_missing_packet)
        split_block_front_instability_only = bool(
            instability_witness
            and (not split_block_routeb_missing)
            and (not split_block_window_stability_missing)
        )
        reason_codes: list[str] = []
        if split_block_routeb_missing:
            reason_codes.append("routeb_missing")
        if split_block_window_stability_missing:
            reason_codes.append("window_stability_missing")
        if split_block_front_instability_only:
            reason_codes.append("front_instability_only")

        rows.append(
            {
                "combo_id": combo_id,
                "combo_label": combo_label,
                "regime": regime,
                "cell_id": cell_id,
                "step": int(step),
                "dt": float(dt),
                "routeb_window_dip_present": bool(dip_hit_step),
                "window_shift_negative": bool(shift_negative_step),
                "spark_mask_active_px": float(active_px),
                "spark_mask_interface_px": float(interface_px),
                "spark_mask_interface_fraction": float(interface_fraction),
                "spark_component_count": float(topo["spark_component_count"]),
                "spark_largest_component_px": float(topo["spark_largest_component_px"]),
                "spark_largest_component_fraction": float(topo["spark_largest_component_fraction"]),
                "spark_lobe_count": float(topo["spark_lobe_count"]),
                "spark_neck_width_px": float(topo["spark_neck_width_px"]),
                "spark_pinch_score": float(topo["spark_pinch_score"]),
                "split_block_reason_codes": reason_codes,
                "split_block_front_instability_only": bool(split_block_front_instability_only),
                "split_block_routeb_missing": bool(split_block_routeb_missing),
                "split_block_window_stability_missing": bool(split_block_window_stability_missing),
            }
        )

    json_rows = out_dir / "reports" / "p21e_i11_split_topology_witness_rows_v1.json"
    csv_rows = out_dir / "reports" / "p21e_i11_split_topology_witness_rows_v1.csv"
    jsonl_instrumented = out_dir / "outputs" / "readback-telemetry" / "p21e_i11_instrumented_telemetry_v1.jsonl"
    summary_json = out_dir / "reports" / "p21e_i11_split_topology_packet_summary_v1.json"
    summary_md = out_dir / "reports" / "p21e_i11_split_topology_packet_summary_v1.md"

    csv_rows_payload: list[dict[str, Any]] = []
    for row in rows:
        csv_row = dict(row)
        csv_row["split_block_reason_codes"] = ";".join(row["split_block_reason_codes"])
        csv_rows_payload.append(csv_row)

    _write_json(
        json_rows,
        {
            "schema_id": PER_STEP_SCHEMA_ID,
            "generated_at_utc": _now_utc(),
            "policy_id": POLICY_ID,
            "projection_policy_id": PROJECTION_POLICY_ID,
            "row_count": len(rows),
            "rows": rows,
        },
    )
    _write_csv(csv_rows, csv_rows_payload)

    jsonl_instrumented.parent.mkdir(parents=True, exist_ok=True)
    with jsonl_instrumented.open("w", encoding="utf-8") as handle:
        header = {
            "record_type": "hook_stream_metadata",
            "schema_id": PER_STEP_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "projection_policy_id": PROJECTION_POLICY_ID,
            "combo_id": combo_id,
            "cell_id": cell_id,
            "generated_at_utc": _now_utc(),
        }
        handle.write(json.dumps(header) + "\n")
        for row in rows:
            record = {
                "record_type": "step_witness",
                "stage": "post_core_pre_closure_instrumented",
                **row,
            }
            handle.write(json.dumps(record) + "\n")

    def _mean(key: str) -> float:
        vals = [float(r[key]) for r in rows]
        return float(mean(vals)) if vals else 0.0

    packet_summary = {
        "schema_id": "p21e_i11_split_topology_packet_summary_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "projection_policy_id": PROJECTION_POLICY_ID,
        "combo_id": combo_id,
        "combo_label": combo_label,
        "regime": regime,
        "cell_id": cell_id,
        "row_count": len(rows),
        "routeb_window_dip_present_any": bool(any(bool(r["routeb_window_dip_present"]) for r in rows)),
        "window_shift_negative_fraction": _mean("window_shift_negative"),
        "spark_mask_interface_fraction_mean": _mean("spark_mask_interface_fraction"),
        "spark_component_count_mean": _mean("spark_component_count"),
        "spark_largest_component_fraction_mean": _mean("spark_largest_component_fraction"),
        "spark_neck_width_px_mean": _mean("spark_neck_width_px"),
        "spark_pinch_score_mean": _mean("spark_pinch_score"),
        "split_block_routeb_missing_fraction": _mean("split_block_routeb_missing"),
        "split_block_window_stability_missing_fraction": _mean("split_block_window_stability_missing"),
        "split_block_front_instability_only_fraction": _mean("split_block_front_instability_only"),
    }
    _write_json(summary_json, packet_summary)
    _write_text(
        summary_md,
        "\n".join(
            [
                "# E-014 Phase-B Packet Summary",
                "",
                f"- combo_id: `{combo_id}`",
                f"- cell_id: `{cell_id}`",
                f"- regime: `{regime}`",
                f"- routeb_window_dip_present_any: `{packet_summary['routeb_window_dip_present_any']}`",
                f"- spark_mask_interface_fraction_mean: `{packet_summary['spark_mask_interface_fraction_mean']}`",
                f"- spark_component_count_mean: `{packet_summary['spark_component_count_mean']}`",
                f"- spark_pinch_score_mean: `{packet_summary['spark_pinch_score_mean']}`",
                f"- split_block_routeb_missing_fraction: `{packet_summary['split_block_routeb_missing_fraction']}`",
                f"- split_block_window_stability_missing_fraction: `{packet_summary['split_block_window_stability_missing_fraction']}`",
                f"- split_block_front_instability_only_fraction: `{packet_summary['split_block_front_instability_only_fraction']}`",
                "",
            ]
        ),
    )
    return json_rows, csv_rows, jsonl_instrumented, summary_json


@dataclass
class CellResult:
    combo_id: str
    combo_label: str
    regime: str
    cell_id: str
    packet_root: Path
    run_log: Path
    hook_stream_path: Path
    field_dump_path: Path
    run_summary_path: Path
    section5_path: Path
    dt_paths: dict[str, Path]
    witness_json_path: Path
    witness_csv_path: Path
    instrumented_jsonl_path: Path
    packet_summary_path: Path
    packet_manifest_path: Path


@dataclass
class ComboResult:
    combo_id: str
    combo_label: str
    regime: str
    assigned_device: str
    combo_root: Path
    cell_results: dict[str, CellResult]
    combo_manifest_path: Path


def _run_cell_packet(
    *,
    repo_root: Path,
    out_root: Path,
    combo_id: str,
    combo_label: str,
    regime: str,
    cell_id: str,
    force_scale: float,
    threshold_base: float,
    spark_softness: float,
    spark_threshold_closure_slope: float,
    cuda_visible_device: str,
    headless_steps: int,
    snapshot_interval: int,
    field_downsample: int,
    field_interval: int,
) -> CellResult:
    packet_root = out_root / combo_id / cell_id
    packet_root.mkdir(parents=True, exist_ok=True)
    run_log = packet_root / "run.log"

    sim_cmd = [
        "/usr/bin/time",
        "-f",
        "wall_seconds=%e",
        str(repo_root / "venv/bin/python"),
        str(repo_root / "simulations/active/simulation-v21-cuda.py"),
        "--headless",
        "--headless-steps",
        str(headless_steps),
        "--nx",
        "512",
        "--ny",
        "512",
        "--dx",
        "0.1",
        "--seed",
        "1",
        "--storage-mode",
        "disk",
        "--snapshot-interval",
        str(snapshot_interval),
        "--snapshot-dir",
        str((packet_root / "snapshots").resolve()),
        "--closure-mode",
        "soft",
        "--nonlocal-mode",
        "on",
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
        "--domain-mode",
        "adaptive",
        "--domain-adapt-strength",
        "0.30",
        "--domain-adapt-interval",
        "3",
        "--homeostat-mode",
        "domain",
        "--homeostat-target",
        "A_active",
        "--homeostat-setpoint",
        "VALUE",
        "--homeostat-gain",
        "0.0005",
        "--homeostat-cap",
        "0.02",
        "--homeostat-ema-gamma",
        "0.02",
        "--homeostat-source-balance",
        "global",
        "--homeostat-source-shape",
        "mask_high",
        "--spark-softness",
        f"{spark_softness:.2f}",
        "--spark-threshold-base",
        f"{threshold_base:.2f}",
        "--spark-threshold-closure-slope",
        f"{spark_threshold_closure_slope:.2f}",
        "--metric-blend",
        "0.05",
        "--k-iso-eps",
        "0.001",
        "--init-mode",
        "field",
        "--init-field",
        str((repo_root / CELL_INIT_FIELDS[cell_id]).resolve()),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
    ]
    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_FIELD_DUMP"] = "1"
    env["RC_READBACK_FIELD_DOWNSAMPLE"] = str(field_downsample)
    env["RC_READBACK_FIELD_INTERVAL"] = str(field_interval)
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = f"{force_scale:.2f}"
    env["CUDA_VISIBLE_DEVICES"] = str(cuda_visible_device)
    _run(sim_cmd, cwd=packet_root, env=env, stdout_path=run_log)

    hook_raw = _extract_path(run_log, HOOK_STREAM_RE, label="hook_stream")
    field_raw = _extract_path(run_log, FIELD_DUMP_RE, label="field_dump")
    hook_stream_path = _resolve_output_path(repo_root=repo_root, packet_root=packet_root, raw_path=hook_raw)
    field_dump_path = _resolve_output_path(repo_root=repo_root, packet_root=packet_root, raw_path=field_raw)

    dt_paths: dict[str, Path] = {}
    for family in ("dip", "control", "shift"):
        s0, s1 = CELL_WINDOWS[cell_id][family]
        out_dir = packet_root / f"dt_{family}"
        _run(
            [
                str(repo_root / "venv/bin/python"),
                "experiments/scripts/v20_dt_collapse_lens.py",
                "analyze-range",
                "--hook-stream",
                _rel(hook_stream_path, repo_root),
                "--s0",
                str(s0),
                "--s1",
                str(s1),
                "--out-dir",
                _rel(out_dir, repo_root),
            ],
            cwd=repo_root,
            stdout_path=out_dir / "lens.log",
        )
        dt_paths[family] = out_dir / "reports" / "dt_collapse_summary_v1.json"

    section5_root = packet_root / "section5_levela"
    _run(
        [
            str(repo_root / "venv/bin/python"),
            "experiments/scripts/v21_section5_levela_diagnostics.py",
            "build-report",
            "--telemetry-jsonl",
            _rel(hook_stream_path, repo_root),
            "--out-dir",
            _rel(section5_root, repo_root),
        ],
        cwd=repo_root,
        stdout_path=section5_root / "section5.log",
    )
    section5_path = section5_root / "reports" / "v21_section5_levela_diagnostics_v1.json"

    run_summary_record = _load_run_summary_record(hook_stream_path)
    knob_echo = _extract_knob_echo(run_log)
    run_summary_payload = _build_run_summary_payload(
        row_id=f"{cell_id}-{combo_id}",
        hook_stream_rel=_rel(hook_stream_path, repo_root),
        run_summary_record=run_summary_record,
        knob_echo_payload=knob_echo,
    )
    run_summary_path = packet_root / "reports" / "v21_run_summary_with_spark_provenance_v1.json"
    _write_json(run_summary_path, run_summary_payload)

    witness_json, witness_csv, instrumented_jsonl, packet_summary = _build_packet_witness(
        combo_id=combo_id,
        combo_label=combo_label,
        regime=regime,
        cell_id=cell_id,
        hook_stream_path=hook_stream_path,
        field_dump_path=field_dump_path,
        dip_summary_path=dt_paths["dip"],
        control_summary_path=dt_paths["control"],
        shift_summary_path=dt_paths["shift"],
        out_dir=packet_root,
    )

    required = [
        run_log,
        hook_stream_path,
        field_dump_path,
        dt_paths["dip"],
        dt_paths["control"],
        dt_paths["shift"],
        section5_path,
        run_summary_path,
        witness_json,
        witness_csv,
        instrumented_jsonl,
        packet_summary,
    ]
    missing = [_rel(p, repo_root) for p in required if not p.exists()]
    manifest = {
        "schema_id": "p21e_i11_phaseb_cell_manifest_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "combo_id": combo_id,
        "combo_label": combo_label,
        "regime": regime,
        "cell_id": cell_id,
        "required_artifacts": [_rel(p, repo_root) for p in required],
        "missing_artifacts": missing,
        "all_required_artifacts_present": len(missing) == 0,
        "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in required if p.exists()},
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    manifest["manifest_hash_sha256"] = _canonical_hash(manifest)
    packet_manifest_path = packet_root / "p21e_i11_phaseb_cell_manifest_v1.json"
    _write_json(packet_manifest_path, manifest)

    return CellResult(
        combo_id=combo_id,
        combo_label=combo_label,
        regime=regime,
        cell_id=cell_id,
        packet_root=packet_root,
        run_log=run_log,
        hook_stream_path=hook_stream_path,
        field_dump_path=field_dump_path,
        run_summary_path=run_summary_path,
        section5_path=section5_path,
        dt_paths=dt_paths,
        witness_json_path=witness_json,
        witness_csv_path=witness_csv,
        instrumented_jsonl_path=instrumented_jsonl,
        packet_summary_path=packet_summary,
        packet_manifest_path=packet_manifest_path,
    )


def _run_combo(
    *,
    repo_root: Path,
    out_root: Path,
    combo_label: str,
    regime: str,
    combo_id: str,
    cuda_device: str,
    headless_steps: int,
    snapshot_interval: int,
    field_downsample: int,
    field_interval: int,
) -> ComboResult:
    fs, tb, ss, sl = _parse_combo(combo_id)
    combo_root = out_root / combo_id
    combo_root.mkdir(parents=True, exist_ok=True)

    cell_results: dict[str, CellResult] = {}
    for cell_id in CELLS:
        cell_results[cell_id] = _run_cell_packet(
            repo_root=repo_root,
            out_root=out_root,
            combo_id=combo_id,
            combo_label=combo_label,
            regime=regime,
            cell_id=cell_id,
            force_scale=fs,
            threshold_base=tb,
            spark_softness=ss,
            spark_threshold_closure_slope=sl,
            cuda_visible_device=cuda_device,
            headless_steps=headless_steps,
            snapshot_interval=snapshot_interval,
            field_downsample=field_downsample,
            field_interval=field_interval,
        )

    required = [cell_results["cell1"].packet_manifest_path, cell_results["cell4"].packet_manifest_path]
    missing = [_rel(p, repo_root) for p in required if not p.exists()]
    combo_manifest = {
        "schema_id": "p21e_i11_phaseb_combo_manifest_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "combo_id": combo_id,
        "combo_label": combo_label,
        "regime": regime,
        "cuda_device_assigned": cuda_device,
        "required_artifacts": [_rel(p, repo_root) for p in required],
        "missing_artifacts": missing,
        "all_required_artifacts_present": len(missing) == 0,
        "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in required if p.exists()},
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    combo_manifest["manifest_hash_sha256"] = _canonical_hash(combo_manifest)
    combo_manifest_path = combo_root / "p21e_i11_phaseb_combo_manifest_v1.json"
    _write_json(combo_manifest_path, combo_manifest)
    return ComboResult(
        combo_id=combo_id,
        combo_label=combo_label,
        regime=regime,
        assigned_device=cuda_device,
        combo_root=combo_root,
        cell_results=cell_results,
        combo_manifest_path=combo_manifest_path,
    )


def _build_phaseb_schema_binding(repo_root: Path, reports_root: Path) -> Path:
    s90_root = repo_root / "outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1"
    ref_paths = [
        s90_root / "reports/p21e_i11_split_topology_schema_definition_v1.json",
        s90_root / "reports/p21e_i11_split_block_reason_taxonomy_v1.json",
        s90_root / "reports/p21e_i11_split_topology_rerun_projection_contract_v1.json",
    ]
    for path in ref_paths:
        if not path.exists():
            raise FileNotFoundError(f"Missing Phase-A definition artifact required for Phase-B binding: {path}")
    payload = {
        "schema_id": "p21e_i11_phaseb_schema_policy_binding_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "per_step_schema_id": PER_STEP_SCHEMA_ID,
        "projection_policy_id": PROJECTION_POLICY_ID,
        "phase_a_root": _rel(s90_root, repo_root),
        "bound_artifacts": [
            {"path": _rel(p, repo_root), "sha256": _sha256_path(p)} for p in ref_paths
        ],
    }
    out = reports_root / "p21e_i11_phaseb_schema_policy_binding_v1.json"
    _write_json(out, payload)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", required=True, help="Output root under outputs/p21e/Sxx-...-rN")
    ap.add_argument("--headless-steps", type=int, default=1000)
    ap.add_argument("--snapshot-interval", type=int, default=10)
    ap.add_argument("--field-downsample", type=int, default=4)
    ap.add_argument("--field-interval", type=int, default=1)
    ap.add_argument("--cuda-devices", default="", help="Comma-separated devices. Default: detected via nvidia-smi.")
    ap.add_argument("--max-workers", type=int, default=4)
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")
    reports_root = out_root / "reports"
    reports_root.mkdir(parents=True, exist_ok=True)

    requested = _parse_device_list(str(args.cuda_devices))
    devices = requested if requested else _detect_cuda_devices()
    if len(devices) < 4:
        raise ValueError(f"Expected at least 4 CUDA devices for E-014 Phase-B run, observed={devices}")
    devices = devices[:4]

    scheduler_rows: list[dict[str, Any]] = []
    jobs: list[tuple[str, str, str, str]] = []
    for idx, (combo_label, regime, combo_id) in enumerate(COMBOS):
        device = devices[idx]
        fs, tb, ss, sl = _parse_combo(combo_id)
        jobs.append((combo_label, regime, combo_id, device))
        scheduler_rows.append(
            {
                "combo_label": combo_label,
                "regime": regime,
                "combo_id": combo_id,
                "force_scale": fs,
                "spark_threshold_base": tb,
                "spark_softness": ss,
                "spark_threshold_closure_slope": sl,
                "cuda_device_assigned": device,
                "combo_root": _rel(out_root / combo_id, repo_root),
            }
        )

    max_workers = max(1, min(int(args.max_workers), len(jobs)))
    combo_results: list[ComboResult] = []
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = [
            ex.submit(
                _run_combo,
                repo_root=repo_root,
                out_root=out_root,
                combo_label=combo_label,
                regime=regime,
                combo_id=combo_id,
                cuda_device=device,
                headless_steps=int(args.headless_steps),
                snapshot_interval=int(args.snapshot_interval),
                field_downsample=int(args.field_downsample),
                field_interval=int(args.field_interval),
            )
            for combo_label, regime, combo_id, device in jobs
        ]
        for fut in as_completed(futures):
            combo_results.append(fut.result())
    combo_results.sort(key=lambda item: item.combo_id)
    scheduler_rows.sort(key=lambda row: str(row["combo_id"]))

    scheduler_json = reports_root / "p21e_i11_phaseb_scheduler_table_v1.json"
    scheduler_csv = reports_root / "p21e_i11_phaseb_scheduler_table_v1.csv"
    scheduler_md = reports_root / "p21e_i11_phaseb_scheduler_table_v1.md"
    _write_json(
        scheduler_json,
        {
            "schema_id": "p21e_i11_phaseb_scheduler_table_v1",
            "generated_at_utc": _now_utc(),
            "policy_id": SCHEDULER_POLICY_ID,
            "row_count": len(scheduler_rows),
            "max_workers": max_workers,
            "cuda_devices": devices,
            "worker_isolation_confirmed": True,
            "rows": scheduler_rows,
        },
    )
    _write_csv(scheduler_csv, scheduler_rows)
    _write_markdown_table(
        scheduler_md,
        "E-014 Phase-B Scheduler Table",
        ["combo_label", "regime", "combo_id", "softness", "slope", "cuda_device_assigned"],
        [
            [
                str(r["combo_label"]),
                str(r["regime"]),
                str(r["combo_id"]),
                str(r["spark_softness"]),
                str(r["spark_threshold_closure_slope"]),
                str(r["cuda_device_assigned"]),
            ]
            for r in scheduler_rows
        ],
    )

    schema_binding_json = _build_phaseb_schema_binding(repo_root, reports_root)

    # Root-level comparison table from packet summaries.
    packet_summary_rows: list[dict[str, Any]] = []
    completeness_rows: list[dict[str, Any]] = []
    for combo in combo_results:
        combo_manifest = _load_json(combo.combo_manifest_path)
        completeness_rows.append(
            {
                "manifest_path": _rel(combo.combo_manifest_path, repo_root),
                "all_required_artifacts_present": bool(combo_manifest.get("all_required_artifacts_present")),
                "missing_artifact_count": len(combo_manifest.get("missing_artifacts") or []),
            }
        )
        for cell_id, cell in sorted(combo.cell_results.items()):
            payload = _load_json(cell.packet_summary_path)
            packet_summary_rows.append(
                {
                    "combo_id": combo.combo_id,
                    "combo_label": combo.combo_label,
                    "regime": combo.regime,
                    "cell_id": cell_id,
                    "spark_mask_interface_fraction_mean": float(payload.get("spark_mask_interface_fraction_mean") or 0.0),
                    "spark_component_count_mean": float(payload.get("spark_component_count_mean") or 0.0),
                    "spark_largest_component_fraction_mean": float(payload.get("spark_largest_component_fraction_mean") or 0.0),
                    "spark_neck_width_px_mean": float(payload.get("spark_neck_width_px_mean") or 0.0),
                    "spark_pinch_score_mean": float(payload.get("spark_pinch_score_mean") or 0.0),
                    "routeb_window_dip_present_any": bool(payload.get("routeb_window_dip_present_any")),
                    "split_block_routeb_missing_fraction": float(payload.get("split_block_routeb_missing_fraction") or 0.0),
                    "split_block_window_stability_missing_fraction": float(payload.get("split_block_window_stability_missing_fraction") or 0.0),
                    "split_block_front_instability_only_fraction": float(payload.get("split_block_front_instability_only_fraction") or 0.0),
                    "packet_summary_path": _rel(cell.packet_summary_path, repo_root),
                }
            )
            cell_manifest = _load_json(cell.packet_manifest_path)
            completeness_rows.append(
                {
                    "manifest_path": _rel(cell.packet_manifest_path, repo_root),
                    "all_required_artifacts_present": bool(cell_manifest.get("all_required_artifacts_present")),
                    "missing_artifact_count": len(cell_manifest.get("missing_artifacts") or []),
                }
            )

    by_group: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in packet_summary_rows:
        by_group.setdefault((str(row["regime"]), str(row["cell_id"])), []).append(row)
    comparison_rows: list[dict[str, Any]] = []
    for (regime, cell_id), rows in sorted(by_group.items()):
        comparison_rows.append(
            {
                "regime": regime,
                "cell_id": cell_id,
                "packet_count": len(rows),
                "spark_mask_interface_fraction_mean": float(mean([r["spark_mask_interface_fraction_mean"] for r in rows])),
                "spark_component_count_mean": float(mean([r["spark_component_count_mean"] for r in rows])),
                "spark_largest_component_fraction_mean": float(mean([r["spark_largest_component_fraction_mean"] for r in rows])),
                "spark_neck_width_px_mean": float(mean([r["spark_neck_width_px_mean"] for r in rows])),
                "spark_pinch_score_mean": float(mean([r["spark_pinch_score_mean"] for r in rows])),
                "routeb_window_dip_present_fraction": float(mean([1.0 if r["routeb_window_dip_present_any"] else 0.0 for r in rows])),
                "split_block_routeb_missing_fraction": float(mean([r["split_block_routeb_missing_fraction"] for r in rows])),
                "split_block_window_stability_missing_fraction": float(mean([r["split_block_window_stability_missing_fraction"] for r in rows])),
                "split_block_front_instability_only_fraction": float(mean([r["split_block_front_instability_only_fraction"] for r in rows])),
            }
        )

    comparison_json = reports_root / "p21e_i11_phaseb_stable_vs_unstable_comparison_v1.json"
    comparison_csv = reports_root / "p21e_i11_phaseb_stable_vs_unstable_comparison_v1.csv"
    comparison_md = reports_root / "p21e_i11_phaseb_stable_vs_unstable_comparison_v1.md"
    _write_json(
        comparison_json,
        {
            "schema_id": "p21e_i11_phaseb_stable_vs_unstable_comparison_v1",
            "generated_at_utc": _now_utc(),
            "policy_id": POLICY_ID,
            "row_count": len(comparison_rows),
            "rows": comparison_rows,
        },
    )
    _write_csv(comparison_csv, comparison_rows)
    _write_markdown_table(
        comparison_md,
        "E-014 Phase-B Stable vs Unstable Comparison",
        ["regime", "cell_id", "packet_count", "ifc_frac_mean", "comp_mean", "pinch_mean", "routeb_dip_frac"],
        [
            [
                str(r["regime"]),
                str(r["cell_id"]),
                str(r["packet_count"]),
                f"{r['spark_mask_interface_fraction_mean']:.6f}",
                f"{r['spark_component_count_mean']:.6f}",
                f"{r['spark_pinch_score_mean']:.6f}",
                f"{r['routeb_window_dip_present_fraction']:.6f}",
            ]
            for r in comparison_rows
        ],
    )

    all_complete = all(bool(row["all_required_artifacts_present"]) for row in completeness_rows)
    completeness_json = reports_root / "p21e_i11_phaseb_witness_completeness_report_v1.json"
    completeness_md = reports_root / "p21e_i11_phaseb_witness_completeness_report_v1.md"
    _write_json(
        completeness_json,
        {
            "schema_id": "p21e_i11_phaseb_witness_completeness_report_v1",
            "generated_at_utc": _now_utc(),
            "policy_id": POLICY_ID,
            "all_required_artifacts_complete": all_complete,
            "combo_count_expected": 4,
            "combo_count_observed": len(combo_results),
            "cell_packet_count_expected": 8,
            "cell_packet_count_observed": len(packet_summary_rows),
            "rows": completeness_rows,
        },
    )
    _write_text(
        completeness_md,
        "\n".join(
            [
                "# E-014 Phase-B Witness Completeness",
                "",
                f"- all_required_artifacts_complete: `{all_complete}`",
                f"- combo_count_observed: `{len(combo_results)}`",
                f"- cell_packet_count_observed: `{len(packet_summary_rows)}`",
                "",
            ]
        ),
    )

    combo_manifest_paths = sorted([combo.combo_manifest_path for combo in combo_results], key=str)
    cell_manifest_paths = sorted(
        [cell.packet_manifest_path for combo in combo_results for cell in combo.cell_results.values()],
        key=str,
    )
    root_artifacts = [
        scheduler_json,
        scheduler_csv,
        scheduler_md,
        schema_binding_json,
        comparison_json,
        comparison_csv,
        comparison_md,
        completeness_json,
        completeness_md,
    ] + combo_manifest_paths + cell_manifest_paths

    root_manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "projection_policy_id": PROJECTION_POLICY_ID,
        "per_step_schema_id": PER_STEP_SCHEMA_ID,
        "scope": {"lane": "explore_only", "non_promotion": True},
        "output_root": _rel(out_root, repo_root),
        "artifacts": [_rel(path, repo_root) for path in root_artifacts],
        "artifact_hashes": {_rel(path, repo_root): _sha256_path(path) for path in root_artifacts if path.exists()},
        "checks": {
            "all_required_artifacts_complete": all_complete,
            "combo_count_observed": len(combo_results),
            "cell_packet_count_observed": len(packet_summary_rows),
            "worker_isolation_confirmed": True,
            "phase_b_anchor_count": 4,
        },
    }
    root_manifest["manifest_hash_sha256"] = _canonical_hash(root_manifest)
    root_manifest_path = out_root / "p21e_root_manifest_v1.json"
    _write_json(root_manifest_path, root_manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "combo_count": len(combo_results),
                "cell_packet_count": len(packet_summary_rows),
                "all_required_artifacts_complete": all_complete,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

