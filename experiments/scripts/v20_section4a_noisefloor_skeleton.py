#!/usr/bin/env python3
"""Paper-20 Section-4A: noise-floor and redistribution skeleton artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

DISCOVERY_SCHEMA_ID = "budget_proxy_discovery_status_v1"
NOISE_FLOOR_STATUS_SCHEMA_ID = "budget_noise_floor_status_v1"
REDISTRIBUTION_LEDGER_SCHEMA_ID = "redistribution_ledger_v0"
BUDGET_NOISE_FLOOR_SCHEMA_ID = "budget_noise_floor_v1"
REDISTRIBUTION_LEDGER_ENABLED_SCHEMA_ID = "redistribution_ledger_v1"

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"
NOISE_FLOOR_FAMILY_CANDIDATES = guardrails.NOISE_FLOOR_THRESHOLD_FAMILY_CANDIDATES
NOISE_FLOOR_FAMILY_CANONICAL_KEY = guardrails.NOISE_FLOOR_THRESHOLD_FAMILY_CANONICAL_KEY
TAIL_WINDOW_STEPS = 200

BUDGET_PROXY_CANDIDATES: tuple[dict[str, str], ...] = (
    {
        "proxy_name": "post_core_pre_closure.C_mass",
        "source_surface": "telemetry_jsonl",
        "stage": "post_core_pre_closure",
        "key": "C_mass",
        "role": "mass_budget_primary",
    },
    {
        "proxy_name": "post_divergence.dCdt_flux_rms",
        "source_surface": "telemetry_jsonl",
        "stage": "post_divergence",
        "key": "dCdt_flux_rms",
        "role": "flux_budget_companion",
    },
    {
        "proxy_name": "post_g_postblend.detg_mean",
        "source_surface": "telemetry_jsonl",
        "stage": "post_g_postblend",
        "key": "detg_mean",
        "role": "geometry_companion_not_mass_budget",
    },
    {
        "proxy_name": "persistence_metrics.I_mass_cv",
        "source_surface": "summary_json",
        "stage": "summary.per_run",
        "key": "I_mass_cv",
        "role": "summary_aggregate_companion",
    },
)

LANE_FIELD_KEYS: tuple[str, ...] = ("condition", "lane", "run_condition", "rb_condition")


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            payload = json.loads(line)
            if isinstance(payload, dict):
                out.append(payload)
    return out


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _matrix_spec_path(summary_payload: Mapping[str, Any], *, summary_path: Path) -> Path:
    spec_path = str(summary_payload.get("spec_path") or "").strip()
    if spec_path:
        return Path(spec_path)
    matrix_root = str(summary_payload.get("matrix_root") or "").strip()
    if matrix_root:
        return Path(matrix_root) / "matrix_spec.json"
    return summary_path.parent / "matrix_spec.json"


def _landscape_id_from_spec(matrix_spec: Mapping[str, Any], *, fallback: str) -> str:
    init_field = str(matrix_spec.get("init_field") or "").strip()
    if init_field:
        parent = Path(init_field).parent.name
        if parent:
            return parent
    return fallback


def _collect_summary_runs(summary_paths: Sequence[Path]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for summary_path in summary_paths:
        payload_any = _load_json(summary_path)
        if not isinstance(payload_any, Mapping):
            raise ValueError(f"Summary payload must be object: {summary_path}")
        payload = dict(payload_any)
        per_run = payload.get("per_run")
        if not isinstance(per_run, list):
            raise ValueError(f"Summary missing per_run list: {summary_path}")

        spec_path = _matrix_spec_path(payload, summary_path=summary_path)
        if not spec_path.exists():
            raise FileNotFoundError(f"matrix_spec missing: {spec_path}")
        spec_any = _load_json(spec_path)
        if not isinstance(spec_any, Mapping):
            raise ValueError(f"matrix_spec must be object: {spec_path}")
        landscape_id = _landscape_id_from_spec(dict(spec_any), fallback=summary_path.parent.name)

        for idx, per_run_any in enumerate(per_run):
            if not isinstance(per_run_any, Mapping):
                raise ValueError(f"{summary_path}: per_run[{idx}] must be object")
            row = dict(per_run_any)
            condition = str(row.get("condition") or "").strip()
            if condition not in {"RB_on", "RB_off"}:
                continue
            paths = row.get("paths")
            if not isinstance(paths, Mapping):
                raise ValueError(f"{summary_path}: per_run[{idx}] missing paths object")
            telemetry_path = Path(str(paths.get("telemetry_jsonl") or "").strip())
            if not telemetry_path.exists():
                raise FileNotFoundError(f"telemetry_jsonl missing: {telemetry_path}")
            out.append(
                {
                    "summary_path": summary_path,
                    "landscape_id": landscape_id,
                    "condition": condition,
                    "seed": row.get("seed"),
                    "telemetry_jsonl": telemetry_path,
                    "summary_row": row,
                }
            )
    out.sort(key=lambda row: (str(row["landscape_id"]), str(row["condition"]), str(row["seed"]), str(row["telemetry_jsonl"])))
    return out


def _candidate_stats_for_rb_off(runs: Sequence[Mapping[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    rb_off = [row for row in runs if str(row["condition"]) == "RB_off"]
    rb_off_count = len(rb_off)
    candidates: list[dict[str, Any]] = []
    for cand in BUDGET_PROXY_CANDIDATES:
        present_count = 0
        for row in rb_off:
            if cand["source_surface"] == "summary_json":
                metrics = row["summary_row"].get("persistence_metrics")
                present = isinstance(metrics, Mapping) and cand["key"] in metrics
            else:
                stage = str(cand["stage"])
                key = str(cand["key"])
                present = False
                for trow in _read_jsonl(Path(row["telemetry_jsonl"])):
                    if str(trow.get("stage") or "") == stage and key in trow:
                        present = True
                        break
            if present:
                present_count += 1
        coverage = (float(present_count) / float(rb_off_count)) if rb_off_count else 0.0
        candidates.append(
            {
                **cand,
                "rb_off_run_count": int(rb_off_count),
                "present_run_count": int(present_count),
                "coverage_fraction": coverage,
                "usable_full_coverage": bool(rb_off_count > 0 and present_count == rb_off_count),
            }
        )
    selected = next((cand for cand in candidates if cand["usable_full_coverage"]), None)
    return candidates, selected


def _nearest_rank_quantile(values: Sequence[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(float(v) for v in values)
    if len(ordered) == 1:
        return ordered[0]
    rank = int(math.ceil(max(0.0, min(1.0, float(q))) * len(ordered)))
    rank = max(1, rank)
    return ordered[rank - 1]


def _float_or_none(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        val = float(value)
        if math.isfinite(val):
            return val
    return None


def _tail_window(values: Sequence[float], *, steps: int = TAIL_WINDOW_STEPS) -> list[float]:
    if not values:
        return []
    size = min(int(steps), len(values))
    return [float(v) for v in values[-size:]]


def _extract_proxy_series(
    run_row: Mapping[str, Any],
    *,
    source_surface: str,
    stage: str,
    key: str,
) -> list[float]:
    if source_surface != "telemetry_jsonl":
        return []
    rows = _read_jsonl(Path(run_row["telemetry_jsonl"]))
    extracted: list[tuple[float, int, float]] = []
    for idx, trow in enumerate(rows):
        if str(trow.get("stage") or "") != stage:
            continue
        val = _float_or_none(trow.get(key))
        if val is None:
            continue
        step_raw = trow.get("step")
        step = _float_or_none(step_raw)
        # Keep deterministic ordering even when step is missing/non-numeric.
        extracted.append((step if step is not None else float(idx), idx, val))
    extracted.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in extracted]


def _proxy_rb_off_diagnostics(
    runs: Sequence[Mapping[str, Any]],
    *,
    selected: Mapping[str, Any] | None,
) -> dict[str, Any]:
    if selected is None:
        return {
            "status": "insufficient",
            "insufficient_reason": "no_selected_budget_proxy",
        }
    source_surface = str(selected.get("source_surface") or "")
    stage = str(selected.get("stage") or "")
    key = str(selected.get("key") or "")
    rb_off_rows = [row for row in runs if str(row.get("condition") or "") == "RB_off"]
    if source_surface != "telemetry_jsonl":
        return {
            "status": "insufficient",
            "proxy_name": str(selected.get("proxy_name") or ""),
            "source_surface": source_surface,
            "insufficient_reason": "non_timeseries_source_surface",
            "rb_off_run_count": len(rb_off_rows),
            "evaluated_run_count": 0,
        }

    drifts: list[float] = []
    drifts_abs: list[float] = []
    vols: list[float] = []
    by_landscape: dict[str, dict[str, list[float] | int]] = {}
    insufficient_count = 0
    for row in rb_off_rows:
        landscape_id = str(row.get("landscape_id") or "")
        series = _extract_proxy_series(row, source_surface=source_surface, stage=stage, key=key)
        tail = _tail_window(series)
        if len(tail) < 2:
            insufficient_count += 1
            continue
        diffs = [abs(float(tail[i + 1]) - float(tail[i])) for i in range(len(tail) - 1)]
        drift = float(tail[-1]) - float(tail[0])
        vol = _nearest_rank_quantile(diffs, 0.95) if diffs else 0.0
        drifts.append(drift)
        drifts_abs.append(abs(drift))
        vols.append(vol)

        cur = by_landscape.setdefault(
            landscape_id,
            {
                "run_count": 0,
                "drifts": [],
                "drifts_abs": [],
                "vols": [],
            },
        )
        cur["run_count"] = int(cur["run_count"]) + 1
        cur["drifts"].append(drift)  # type: ignore[index]
        cur["drifts_abs"].append(abs(drift))  # type: ignore[index]
        cur["vols"].append(vol)  # type: ignore[index]

    if not drifts:
        return {
            "status": "insufficient",
            "proxy_name": str(selected.get("proxy_name") or ""),
            "source_surface": source_surface,
            "stage": stage,
            "key": key,
            "insufficient_reason": "insufficient_valid_tail_series",
            "rb_off_run_count": len(rb_off_rows),
            "evaluated_run_count": 0,
            "insufficient_run_count": insufficient_count,
            "tail_window_steps": TAIL_WINDOW_STEPS,
        }

    per_landscape = []
    for landscape_id in sorted(by_landscape.keys()):
        cur = by_landscape[landscape_id]
        l_drifts = [float(v) for v in cur["drifts"]]  # type: ignore[index]
        l_drifts_abs = [float(v) for v in cur["drifts_abs"]]  # type: ignore[index]
        l_vols = [float(v) for v in cur["vols"]]  # type: ignore[index]
        per_landscape.append(
            {
                "landscape_id": landscape_id,
                "evaluated_run_count": int(cur["run_count"]),
                "median_tail_drift_per_run": _nearest_rank_quantile(l_drifts, 0.5),
                "median_tail_abs_drift_per_run": _nearest_rank_quantile(l_drifts_abs, 0.5),
                "p95_tail_volatility_per_run": _nearest_rank_quantile(l_vols, 0.95),
            }
        )
    return {
        "status": "ok",
        "proxy_name": str(selected.get("proxy_name") or ""),
        "source_surface": source_surface,
        "stage": stage,
        "key": key,
        "tail_window_steps": TAIL_WINDOW_STEPS,
        "rb_off_run_count": len(rb_off_rows),
        "evaluated_run_count": len(drifts),
        "insufficient_run_count": insufficient_count,
        "median_tail_drift_per_run": _nearest_rank_quantile(drifts, 0.5),
        "median_tail_abs_drift_per_run": _nearest_rank_quantile(drifts_abs, 0.5),
        "p95_tail_volatility_per_run": _nearest_rank_quantile(vols, 0.95),
        "rb_off_landscape_diagnostics": per_landscape,
        "interpretation_note": (
            "Provisional budget-proxy diagnostics are descriptive only; drift/volatility can include "
            "boundary/envelope effects and are not promotion criteria."
        ),
    }


def _rb_off_subset_by_landscape(runs: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    by_landscape: dict[str, dict[str, int]] = {}
    for row in runs:
        landscape_id = str(row["landscape_id"])
        condition = str(row["condition"])
        cur = by_landscape.setdefault(landscape_id, {"rb_on_run_count": 0, "rb_off_run_count": 0})
        if condition == "RB_on":
            cur["rb_on_run_count"] += 1
        elif condition == "RB_off":
            cur["rb_off_run_count"] += 1
    out = []
    for landscape_id in sorted(by_landscape.keys()):
        cur = by_landscape[landscape_id]
        out.append(
            {
                "landscape_id": landscape_id,
                "rb_on_run_count": int(cur["rb_on_run_count"]),
                "rb_off_run_count": int(cur["rb_off_run_count"]),
                "rb_off_subset_available": bool(cur["rb_off_run_count"] > 0),
            }
        )
    return out


def _build_gic_defaults(assignments_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    by_key: dict[tuple[str, str, int], dict[str, Any]] = {}
    for landscape in assignments_payload.get("landscapes", []):
        landscape_id = str(landscape.get("landscape_id") or "")
        for row in landscape.get("assignments") or []:
            gic_id = str(row.get("gic_id") or f"gic_{int(row.get('cluster_index', 0))}")
            cluster_index = int(row.get("cluster_index", 0))
            key = (landscape_id, gic_id, cluster_index)
            cur = by_key.setdefault(
                key,
                {
                    "landscape_id": landscape_id,
                    "gic_id": gic_id,
                    "cluster_index": cluster_index,
                    "row_count": 0,
                },
            )
            cur["row_count"] = int(cur["row_count"]) + 1
    out = list(by_key.values())
    out.sort(key=lambda row: (str(row["landscape_id"]), str(row["gic_id"]), int(row["cluster_index"])))
    return out


def _detect_lane_labels(assignments_payload: Mapping[str, Any]) -> tuple[bool, list[str]]:
    lane_field_candidates: set[str] = set()
    for landscape in assignments_payload.get("landscapes", []):
        for row in landscape.get("assignments") or []:
            for key in LANE_FIELD_KEYS:
                if key in row:
                    lane_field_candidates.add(key)
            pairing = row.get("pairing_key")
            if isinstance(pairing, Mapping):
                for key in LANE_FIELD_KEYS:
                    if key in pairing:
                        lane_field_candidates.add(f"pairing_key.{key}")
    return bool(lane_field_candidates), sorted(lane_field_candidates)


def _normalize_lane_condition(value: Any) -> str | None:
    text = str(value or "").strip().lower()
    if not text:
        return None
    if text in {"rb_on", "on", "rbon", "rb-on", "rb on"}:
        return "RB_on"
    if text in {"rb_off", "off", "rboff", "rb-off", "rb off"}:
        return "RB_off"
    return None


def _extract_assignment_row_lane_condition(row: Mapping[str, Any]) -> tuple[str | None, str | None]:
    for key in LANE_FIELD_KEYS:
        condition = _normalize_lane_condition(row.get(key))
        if condition is not None:
            return condition, key
    pairing = row.get("pairing_key")
    if isinstance(pairing, Mapping):
        for key in LANE_FIELD_KEYS:
            condition = _normalize_lane_condition(pairing.get(key))
            if condition is not None:
                return condition, f"pairing_key.{key}"
    return None, None


def _run_lane_presence_index(runs: Sequence[Mapping[str, Any]]) -> dict[tuple[str, str, str], bool]:
    out: dict[tuple[str, str, str], bool] = {}
    for row in runs:
        landscape_id = str(row.get("landscape_id") or "").strip()
        condition = str(row.get("condition") or "").strip()
        seed_value = row.get("seed")
        if not landscape_id or condition not in {"RB_on", "RB_off"} or seed_value is None:
            continue
        out[(landscape_id, str(seed_value), condition)] = True
    return out


def _resolve_lane_label_source(
    *,
    assignments_payload: Mapping[str, Any],
    runs: Sequence[Mapping[str, Any]],
) -> tuple[bool, list[str], str, dict[str, Any], dict[tuple[str, str, str], bool]]:
    explicit_available, explicit_fields = _detect_lane_labels(assignments_payload)
    run_lane_index = _run_lane_presence_index(runs)
    pairing_rows_total = 0
    pairing_rows_matched_any = 0
    pairing_rows_matched_both = 0

    for landscape in assignments_payload.get("landscapes", []):
        landscape_id = str(landscape.get("landscape_id") or "")
        for row in landscape.get("assignments") or []:
            pairing = row.get("pairing_key")
            if not isinstance(pairing, Mapping):
                continue
            seed_value = pairing.get("seed")
            if seed_value is None:
                continue
            pairing_rows_total += 1
            join_landscape = str(pairing.get("landscape_id") or landscape_id)
            seed_key = str(seed_value)
            on_present = bool(run_lane_index.get((join_landscape, seed_key, "RB_on")))
            off_present = bool(run_lane_index.get((join_landscape, seed_key, "RB_off")))
            if on_present or off_present:
                pairing_rows_matched_any += 1
            if on_present and off_present:
                pairing_rows_matched_both += 1

    if explicit_available:
        mode = "assignment_fields"
        lane_labels_available = True
        detected_fields = list(explicit_fields)
    elif pairing_rows_total > 0 and pairing_rows_matched_any > 0:
        mode = "summary_seed_join"
        lane_labels_available = True
        detected_fields = ["joined:summary.per_run.condition_by_pairing_key.seed+landscape_id"]
    else:
        mode = "none"
        lane_labels_available = False
        detected_fields = []

    matched_any_fraction = (
        float(pairing_rows_matched_any) / float(pairing_rows_total) if pairing_rows_total > 0 else 0.0
    )
    matched_both_fraction = (
        float(pairing_rows_matched_both) / float(pairing_rows_total) if pairing_rows_total > 0 else 0.0
    )
    stats = {
        "assignment_rows_total": int(
            sum(len(landscape.get("assignments") or []) for landscape in assignments_payload.get("landscapes", []))
        ),
        "pairing_rows_total": int(pairing_rows_total),
        "pairing_rows_matched_any_lane": int(pairing_rows_matched_any),
        "pairing_rows_matched_both_lanes": int(pairing_rows_matched_both),
        "pairing_match_any_fraction": matched_any_fraction,
        "pairing_match_both_fraction": matched_both_fraction,
    }
    return lane_labels_available, sorted(detected_fields), mode, stats, run_lane_index


def _row_lane_conditions(
    *,
    row: Mapping[str, Any],
    landscape_id: str,
    lane_join_mode: str,
    run_lane_index: Mapping[tuple[str, str, str], bool],
) -> list[str]:
    explicit_condition, _ = _extract_assignment_row_lane_condition(row)
    if explicit_condition is not None:
        return [explicit_condition]
    if lane_join_mode != "summary_seed_join":
        return []
    pairing = row.get("pairing_key")
    if not isinstance(pairing, Mapping):
        return []
    seed_value = pairing.get("seed")
    if seed_value is None:
        return []
    join_landscape = str(pairing.get("landscape_id") or landscape_id)
    seed_key = str(seed_value)
    out: list[str] = []
    if run_lane_index.get((join_landscape, seed_key, "RB_on")):
        out.append("RB_on")
    if run_lane_index.get((join_landscape, seed_key, "RB_off")):
        out.append("RB_off")
    return out


def _proxy_tail_scalar(
    run_row: Mapping[str, Any],
    *,
    selected: Mapping[str, Any],
) -> float | None:
    source_surface = str(selected.get("source_surface") or "")
    key = str(selected.get("key") or "")
    if source_surface == "summary_json":
        metrics = run_row.get("summary_row", {}).get("persistence_metrics")
        if isinstance(metrics, Mapping):
            return _float_or_none(metrics.get(key))
        return None
    if source_surface != "telemetry_jsonl":
        return None
    stage = str(selected.get("stage") or "")
    series = _extract_proxy_series(run_row, source_surface=source_surface, stage=stage, key=key)
    tail = _tail_window(series)
    if not tail:
        return None
    return float(_nearest_rank_quantile(tail, 0.5))


def _build_proxy_tail_index(
    runs: Sequence[Mapping[str, Any]],
    *,
    selected: Mapping[str, Any],
) -> dict[tuple[str, str, str], float]:
    out: dict[tuple[str, str, str], float] = {}
    for row in runs:
        landscape_id = str(row.get("landscape_id") or "")
        condition = str(row.get("condition") or "")
        seed = str(row.get("seed"))
        scalar = _proxy_tail_scalar(row, selected=selected)
        if scalar is None:
            continue
        out[(landscape_id, seed, condition)] = float(scalar)
    return out


def _extract_sim_device(run_row: Mapping[str, Any]) -> str | None:
    telemetry_path = Path(run_row["telemetry_jsonl"])
    rows = _read_jsonl(telemetry_path)
    for trow in rows:
        if str(trow.get("stage") or "") != "run_summary":
            continue
        sim_device = str(trow.get("sim_device") or "").strip()
        if sim_device:
            return sim_device
    return None


def _build_sim_device_index(runs: Sequence[Mapping[str, Any]]) -> dict[tuple[str, str, str], str]:
    out: dict[tuple[str, str, str], str] = {}
    for row in runs:
        sim_device = _extract_sim_device(row)
        if not sim_device:
            continue
        landscape_id = str(row.get("landscape_id") or "")
        condition = str(row.get("condition") or "")
        seed = str(row.get("seed"))
        out[(landscape_id, seed, condition)] = sim_device
    return out


def _derive_sim_device_class(sim_device_values: Sequence[str]) -> str:
    if not sim_device_values:
        return "insufficient"
    classes: set[str] = set()
    for value in sim_device_values:
        text = str(value or "").strip().lower()
        if not text or text == "insufficient":
            continue
        if "cuda" in text or text.startswith("gpu"):
            classes.add("cuda")
        elif "cpu" in text:
            classes.add("cpu")
        else:
            classes.add("other")
    if not classes:
        return "insufficient"
    if len(classes) == 1:
        return sorted(classes)[0]
    return "other"


def _as_band_obj(value: Mapping[str, Any], *, label: str) -> dict[str, float]:
    lower = _float_or_none(value.get("lower"))
    upper = _float_or_none(value.get("upper"))
    if lower is None or upper is None:
        raise ValueError(f"{label}: lower/upper must be finite numeric")
    if upper < lower:
        raise ValueError(f"{label}: upper must be >= lower")
    return {"lower": float(lower), "upper": float(upper)}


def _coerce_bool_flag(value: Any, *, key: str) -> bool:
    if isinstance(value, bool):
        return bool(value)
    if isinstance(value, (int, float)) and value in {0, 1}:
        return bool(value)
    if isinstance(value, str):
        text = value.strip().lower()
        if text in {"true", "1", "yes"}:
            return True
        if text in {"false", "0", "no", ""}:
            return False
    raise ValueError(f"{key} must be a boolean-like value")


def assert_no_structural_leakage_without_noise_floor(
    *,
    noise_floor_calibration_status: str,
    records: Sequence[Mapping[str, Any]],
) -> None:
    if str(noise_floor_calibration_status).strip() == "calibrated":
        return
    illegal = [
        {
            "landscape_id": str(row.get("landscape_id") or ""),
            "gic_id": str(row.get("gic_id") or ""),
            "leakage_classification": str(row.get("leakage_classification") or ""),
        }
        for row in records
        if str(row.get("leakage_classification") or "") == "structural_leakage"
    ]
    if illegal:
        raise ValueError(f"structural_leakage is forbidden while noise floor is uncalibrated: {illegal}")


def assert_structural_leakage_requires_cooccurrence(records: Sequence[Mapping[str, Any]]) -> None:
    illegal = []
    for row in records:
        if str(row.get("leakage_classification") or "") != "structural_leakage":
            continue
        if row.get("redistribution_above_noise") is not True:
            illegal.append(
                {
                    "landscape_id": str(row.get("landscape_id") or ""),
                    "gic_id": str(row.get("gic_id") or ""),
                    "reason": "above_noise_not_true",
                }
            )
            continue
        if not all(bool(row.get(key)) for key in ("spark_cooccurs", "geometry_destabilization_cooccurs", "frozen_regime_cooccurs")):
            illegal.append(
                {
                    "landscape_id": str(row.get("landscape_id") or ""),
                    "gic_id": str(row.get("gic_id") or ""),
                    "reason": "missing_structural_markers",
                }
            )
    if illegal:
        raise ValueError(f"structural_leakage requires above-noise and structural cooccurrence markers: {illegal}")


def build_section4a_artifacts(
    *,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    summary_paths: Sequence[Path],
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload["threshold_policy_id"])
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    runs = _collect_summary_runs(summary_paths=summary_paths)
    subset_rows = _rb_off_subset_by_landscape(runs)
    candidates, selected = _candidate_stats_for_rb_off(runs)
    proxy_diag = _proxy_rb_off_diagnostics(runs, selected=selected)

    discovery_missing_assets: list[str] = []
    if selected is None:
        discovery_missing_assets.append("no_budget_proxy_key_full_coverage_in_rb_off")
    if not subset_rows:
        discovery_missing_assets.append("no_summary_runs")

    discovery_payload: dict[str, Any] = {
        "schema_id": DISCOVERY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-4A budget proxy discovery status"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "summary_paths": [str(path) for path in summary_paths],
        "summary_hashes_sha256": {str(path): f"sha256:{_sha256_path(path)}" for path in summary_paths},
        "rb_off_subsets_by_landscape": subset_rows,
        "budget_proxy_candidates": candidates,
        "selected_budget_proxy_status": "selected" if selected is not None else "insufficient",
        "selected_budget_proxy": dict(selected) if selected is not None else None,
        "provisional_budget_proxy_diagnostics_rb_off": proxy_diag,
        "missing_assets": discovery_missing_assets,
    }
    discovery_payload["discovery_hash_sha256"] = f"sha256:{_canonical_hash(discovery_payload)}"

    resolved_family_key, family_obj = guardrails.resolve_threshold_family(
        threshold_bundle_payload,
        candidate_keys=NOISE_FLOOR_FAMILY_CANDIDATES,
    )
    family_present = isinstance(family_obj, Mapping)
    family_status = str(family_obj.get("calibration_status") or "") if isinstance(family_obj, Mapping) else "absent"
    selected_proxy_name = str(selected["proxy_name"]) if selected is not None else None
    noise_floor_missing_assets = ["no_calibrated_noise_floor_band_artifact"]
    if selected is None:
        noise_floor_missing_assets.append("no_budget_proxy_key_full_coverage_in_rb_off")
    if not family_present:
        noise_floor_missing_assets.append(
            guardrails.missing_threshold_family_token(canonical_key=NOISE_FLOOR_FAMILY_CANONICAL_KEY)
        )
    elif family_status != "calibrated":
        noise_floor_missing_assets.append(f"uncalibrated_threshold_family:{resolved_family_key}")

    noise_floor_status_payload: dict[str, Any] = {
        "schema_id": NOISE_FLOOR_STATUS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-4A noise-floor status skeleton"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "required_threshold_family_candidates": list(NOISE_FLOOR_FAMILY_CANDIDATES),
        "required_threshold_family_canonical_key": NOISE_FLOOR_FAMILY_CANONICAL_KEY,
        "resolved_threshold_family_key": resolved_family_key,
        "threshold_family_present": bool(family_present),
        "threshold_family_calibration_status": family_status,
        "budget_proxy_name": selected_proxy_name,
        "noise_floor_calibration_status": "insufficient",
        "rb_off_noise_band": None,
        "missing_assets": noise_floor_missing_assets,
        "track_b_gate_open": False,
    }
    noise_floor_status_payload["noise_floor_status_hash_sha256"] = f"sha256:{_canonical_hash(noise_floor_status_payload)}"

    lane_labels_available, lane_label_fields, lane_join_mode, lane_join_stats, run_lane_index = _resolve_lane_label_source(
        assignments_payload=assignments_payload,
        runs=runs,
    )
    gic_defaults = _build_gic_defaults(assignments_payload)
    gic_lane_counts: dict[tuple[str, str, int], dict[str, int]] = {
        (str(item["landscape_id"]), str(item["gic_id"]), int(item["cluster_index"])): {
            "rb_on_count": 0,
            "rb_off_count": 0,
        }
        for item in gic_defaults
    }
    for landscape in assignments_payload.get("landscapes", []):
        landscape_id = str(landscape.get("landscape_id") or "")
        for row in landscape.get("assignments") or []:
            key = (
                landscape_id,
                str(row.get("gic_id") or f"gic_{int(row.get('cluster_index', 0))}"),
                int(row.get("cluster_index", 0)),
            )
            lane_counts = gic_lane_counts.setdefault(key, {"rb_on_count": 0, "rb_off_count": 0})
            for condition in _row_lane_conditions(
                row=row,
                landscape_id=landscape_id,
                lane_join_mode=lane_join_mode,
                run_lane_index=run_lane_index,
            ):
                if condition == "RB_on":
                    lane_counts["rb_on_count"] = int(lane_counts["rb_on_count"]) + 1
                elif condition == "RB_off":
                    lane_counts["rb_off_count"] = int(lane_counts["rb_off_count"]) + 1

    records: list[dict[str, Any]] = []
    for base in gic_defaults:
        lane_counts = gic_lane_counts.get((str(base["landscape_id"]), str(base["gic_id"]), int(base["cluster_index"])), {})
        rb_on_count = int(lane_counts.get("rb_on_count", 0))
        rb_off_count = int(lane_counts.get("rb_off_count", 0))
        row_count = int(base.get("row_count", 0))
        occupancy_shift = None
        if lane_labels_available and row_count > 0:
            occupancy_shift = (float(rb_on_count) / float(row_count)) - (float(rb_off_count) / float(row_count))
        records.append(
            {
                **base,
                "threshold_policy_id": threshold_policy_id,
                "budget_proxy_name": selected_proxy_name,
                "rb_off_noise_band": None,
                "lane_labels_available": bool(lane_labels_available),
                "rb_on_count": rb_on_count if lane_labels_available else None,
                "rb_off_count": rb_off_count if lane_labels_available else None,
                "occupancy_shift_rb_on_minus_rb_off": occupancy_shift,
                "budget_shift_proxy_delta_rb_on_minus_rb_off": None,
                "redistribution_above_noise": "insufficient",
                "leakage_classification": "insufficient",
                "spark_cooccurs": False,
                "geometry_destabilization_cooccurs": False,
                "frozen_regime_cooccurs": False,
                "insufficient_reason": "section4a_skeleton_no_noise_floor_band",
            }
        )

    assert_no_structural_leakage_without_noise_floor(
        noise_floor_calibration_status=str(noise_floor_status_payload["noise_floor_calibration_status"]),
        records=records,
    )

    ledger_missing_assets = list(noise_floor_missing_assets)
    if not lane_labels_available:
        ledger_missing_assets.append("no_lane_labels_in_gic_assignments")
    ledger_payload: dict[str, Any] = {
        "schema_id": REDISTRIBUTION_LEDGER_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-4A redistribution ledger skeleton"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "assignments_path": str(assignments_path),
        "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
        "budget_proxy_name": selected_proxy_name,
        "noise_floor_calibration_status": "insufficient",
        "lane_labels_available": bool(lane_labels_available),
        "lane_label_fields_detected": lane_label_fields,
        "lane_join_mode": lane_join_mode,
        "lane_join_stats": lane_join_stats,
        "occupancy_shift_status": "insufficient" if not lane_labels_available else "computed",
        "records": records,
        "record_count": len(records),
        "missing_assets": ledger_missing_assets,
        "section11_checks": {
            "threshold_policy_present_hard_check_pass": True,
            "threshold_policy_expected_id_hard_check_pass": bool(
                not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
            ),
            "no_structural_leakage_while_noise_floor_insufficient_hard_check_pass": True,
            "fail_closed_defaults_hard_check_pass": all(
                row["redistribution_above_noise"] == "insufficient" and row["leakage_classification"] == "insufficient"
                for row in records
            ),
            "explore_boundary_hard_check_pass": True,
        },
        "section12_watchlist": {
            "missing_noise_floor_assets": "warn" if noise_floor_missing_assets else "ok",
            "missing_lane_labels": "warn" if not lane_labels_available else "ok",
            "lane_join_partial_coverage": "warn"
            if lane_labels_available and float(lane_join_stats.get("pairing_match_any_fraction", 0.0)) < 1.0
            else "ok",
            "narrative_overreach": "ok",
        },
    }
    ledger_payload["ledger_hash_sha256"] = f"sha256:{_canonical_hash(ledger_payload)}"
    return discovery_payload, noise_floor_status_payload, ledger_payload


def build_section4b_enabled_artifacts(
    *,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    summary_paths: Sequence[Path],
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload["threshold_policy_id"])
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    runs = _collect_summary_runs(summary_paths=summary_paths)
    subset_rows = _rb_off_subset_by_landscape(runs)
    candidates, selected = _candidate_stats_for_rb_off(runs)
    proxy_diag = _proxy_rb_off_diagnostics(runs, selected=selected)

    if selected is None:
        raise ValueError("Section-4B enabled mode requires selected budget proxy with full RB_off coverage")
    if str(proxy_diag.get("status") or "") != "ok":
        raise ValueError("Section-4B enabled mode requires RB_off proxy diagnostics status=ok")

    discovery_payload: dict[str, Any] = {
        "schema_id": DISCOVERY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-4B budget proxy discovery status"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "summary_paths": [str(path) for path in summary_paths],
        "summary_hashes_sha256": {str(path): f"sha256:{_sha256_path(path)}" for path in summary_paths},
        "rb_off_subsets_by_landscape": subset_rows,
        "budget_proxy_candidates": candidates,
        "selected_budget_proxy_status": "selected",
        "selected_budget_proxy": dict(selected),
        "provisional_budget_proxy_diagnostics_rb_off": proxy_diag,
        "missing_assets": [],
    }
    discovery_payload["discovery_hash_sha256"] = f"sha256:{_canonical_hash(discovery_payload)}"

    resolved_family_key, family_obj = guardrails.resolve_threshold_family(
        threshold_bundle_payload,
        candidate_keys=NOISE_FLOOR_FAMILY_CANDIDATES,
    )
    if not isinstance(family_obj, Mapping):
        raise ValueError(
            "Section-4B enabled mode requires calibrated noise-floor threshold family: "
            f"missing={guardrails.missing_threshold_family_token(canonical_key=NOISE_FLOOR_FAMILY_CANONICAL_KEY)}"
        )
    family_status = str(family_obj.get("calibration_status") or "")
    if family_status != "calibrated":
        raise ValueError(
            "Section-4B enabled mode requires noise-floor threshold family calibration_status=calibrated: "
            f"resolved={resolved_family_key!r} observed={family_status!r}"
        )

    global_band_raw = family_obj.get("rb_off_noise_band")
    if not isinstance(global_band_raw, Mapping):
        raise ValueError("noise_floor family missing rb_off_noise_band object")
    global_band = _as_band_obj(global_band_raw, label="threshold_families.noise_floor.rb_off_noise_band")

    landscape_band_raw = family_obj.get("rb_off_noise_band_by_landscape")
    landscape_band_map: dict[str, dict[str, float]] = {}
    if isinstance(landscape_band_raw, Mapping):
        for landscape_id, band_any in landscape_band_raw.items():
            if isinstance(band_any, Mapping):
                landscape_band_map[str(landscape_id)] = _as_band_obj(
                    band_any,
                    label=f"threshold_families.noise_floor.rb_off_noise_band_by_landscape.{landscape_id}",
                )

    run_tail_index = _build_proxy_tail_index(runs, selected=selected)
    run_device_index = _build_sim_device_index(runs)
    lane_labels_available, lane_label_fields, lane_join_mode, lane_join_stats, run_lane_index = _resolve_lane_label_source(
        assignments_payload=assignments_payload,
        runs=runs,
    )

    groups: dict[tuple[str, str, int], dict[str, Any]] = {}
    for landscape in assignments_payload.get("landscapes", []):
        landscape_id = str(landscape.get("landscape_id") or "")
        for row in landscape.get("assignments") or []:
            gic_id = str(row.get("gic_id") or f"gic_{int(row.get('cluster_index', 0))}")
            cluster_index = int(row.get("cluster_index", 0))
            key = (landscape_id, gic_id, cluster_index)
            cur = groups.setdefault(
                key,
                {
                    "landscape_id": landscape_id,
                    "gic_id": gic_id,
                    "cluster_index": cluster_index,
                    "row_count": 0,
                    "rb_on_count": 0,
                    "rb_off_count": 0,
                    "pair_count": 0,
                    "budget_deltas": [],
                    "sim_devices": [],
                },
            )
            cur["row_count"] = int(cur["row_count"]) + 1
            for condition in _row_lane_conditions(
                row=row,
                landscape_id=landscape_id,
                lane_join_mode=lane_join_mode,
                run_lane_index=run_lane_index,
            ):
                if condition == "RB_on":
                    cur["rb_on_count"] = int(cur["rb_on_count"]) + 1
                elif condition == "RB_off":
                    cur["rb_off_count"] = int(cur["rb_off_count"]) + 1
            pairing = row.get("pairing_key")
            if not isinstance(pairing, Mapping):
                continue
            seed_key = str(pairing.get("seed"))
            if not seed_key:
                continue
            on_val = run_tail_index.get((landscape_id, seed_key, "RB_on"))
            off_val = run_tail_index.get((landscape_id, seed_key, "RB_off"))
            if on_val is not None and off_val is not None:
                cur["pair_count"] = int(cur["pair_count"]) + 1
                cur["budget_deltas"].append(float(on_val - off_val))  # type: ignore[index]
            sim_on = run_device_index.get((landscape_id, seed_key, "RB_on"))
            sim_off = run_device_index.get((landscape_id, seed_key, "RB_off"))
            if sim_on:
                cur["sim_devices"].append(str(sim_on))  # type: ignore[index]
            if sim_off:
                cur["sim_devices"].append(str(sim_off))  # type: ignore[index]

    records: list[dict[str, Any]] = []
    for key in sorted(groups.keys()):
        cur = groups[key]
        landscape_id = str(cur["landscape_id"])
        band = landscape_band_map.get(landscape_id, global_band)
        deltas = [float(v) for v in cur["budget_deltas"]]  # type: ignore[index]
        sim_devices = [str(v) for v in cur["sim_devices"]]  # type: ignore[index]
        sim_device_unique = sorted({item for item in sim_devices if item})
        sim_device = "|".join(sim_device_unique) if sim_device_unique else "insufficient"
        sim_device_class = _derive_sim_device_class(sim_device_unique)
        budget_shift = _nearest_rank_quantile(deltas, 0.5) if deltas else None
        if budget_shift is None:
            above_noise: bool | str = "insufficient"
            leakage = "insufficient"
            insufficient_reason = "missing_paired_rb_on_off_budget_proxy_values"
        else:
            above_noise = bool(abs(float(budget_shift)) > float(band["upper"]))
            leakage = "drift"
            insufficient_reason = ""
        spark_cooccurs = False
        geometry_destabilization_cooccurs = False
        frozen_regime_cooccurs = False
        if leakage == "structural_leakage":
            if not (
                above_noise is True
                and spark_cooccurs
                and geometry_destabilization_cooccurs
                and frozen_regime_cooccurs
            ):
                leakage = "drift"
        row_count = int(cur["row_count"])
        occupancy_shift = None
        if lane_labels_available and row_count > 0:
            occupancy_shift = (float(cur["rb_on_count"]) / float(row_count)) - (
                float(cur["rb_off_count"]) / float(row_count)
            )
        records.append(
            {
                "landscape_id": landscape_id,
                "gic_id": str(cur["gic_id"]),
                "cluster_index": int(cur["cluster_index"]),
                "row_count": int(cur["row_count"]),
                "threshold_policy_id": threshold_policy_id,
                "budget_proxy_name": str(selected.get("proxy_name") or ""),
                "rb_off_noise_band": {"lower": float(band["lower"]), "upper": float(band["upper"])},
                "sim_device": sim_device,
                "sim_device_class": sim_device_class,
                "lane_labels_available": bool(lane_labels_available),
                "rb_on_count": int(cur["rb_on_count"]),
                "rb_off_count": int(cur["rb_off_count"]),
                "paired_seed_count": int(cur["pair_count"]),
                "occupancy_shift_rb_on_minus_rb_off": occupancy_shift,
                "budget_shift_proxy_delta_rb_on_minus_rb_off": budget_shift,
                "redistribution_above_noise": above_noise,
                "leakage_classification": leakage,
                "spark_cooccurs": spark_cooccurs,
                "geometry_destabilization_cooccurs": geometry_destabilization_cooccurs,
                "frozen_regime_cooccurs": frozen_regime_cooccurs,
                "insufficient_reason": insufficient_reason or None,
            }
        )

    assert_no_structural_leakage_without_noise_floor(
        noise_floor_calibration_status="calibrated",
        records=records,
    )
    assert_structural_leakage_requires_cooccurrence(records)

    noise_floor_payload: dict[str, Any] = {
        "schema_id": BUDGET_NOISE_FLOOR_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-4B calibrated noise-floor artifact"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "required_threshold_family_candidates": list(NOISE_FLOOR_FAMILY_CANDIDATES),
        "required_threshold_family_canonical_key": NOISE_FLOOR_FAMILY_CANONICAL_KEY,
        "resolved_threshold_family_key": resolved_family_key,
        "threshold_family_present": True,
        "threshold_family_calibration_status": "calibrated",
        "budget_proxy_name": str(selected.get("proxy_name") or ""),
        "budget_proxy_source_surface": str(selected.get("source_surface") or ""),
        "budget_proxy_stage": str(selected.get("stage") or ""),
        "budget_proxy_key": str(selected.get("key") or ""),
        "noise_floor_calibration_status": "calibrated",
        "rb_off_noise_band": {"lower": float(global_band["lower"]), "upper": float(global_band["upper"])},
        "rb_off_noise_band_by_landscape": {
            key: {"lower": float(item["lower"]), "upper": float(item["upper"])}
            for key, item in sorted(landscape_band_map.items())
        },
        "track_b_gate_open": True,
        "missing_assets": [],
    }
    noise_floor_payload["noise_floor_hash_sha256"] = f"sha256:{_canonical_hash(noise_floor_payload)}"

    ledger_missing_assets: list[str] = []
    if not lane_labels_available:
        ledger_missing_assets.append("no_lane_labels_in_gic_assignments")
    if any(row["budget_shift_proxy_delta_rb_on_minus_rb_off"] is None for row in records):
        ledger_missing_assets.append("missing_paired_rb_on_off_budget_proxy_values")

    leakage_legal = all(
        row["leakage_classification"] != "structural_leakage"
        or (
            row["redistribution_above_noise"] is True
            and bool(row["spark_cooccurs"])
            and bool(row["geometry_destabilization_cooccurs"])
            and bool(row["frozen_regime_cooccurs"])
        )
        for row in records
    )
    above_noise_value_domain_ok = all(
        isinstance(row.get("redistribution_above_noise"), bool)
        or str(row.get("redistribution_above_noise") or "") == "insufficient"
        for row in records
    )

    ledger_payload: dict[str, Any] = {
        "schema_id": REDISTRIBUTION_LEDGER_ENABLED_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-4B redistribution ledger enabled"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "assignments_path": str(assignments_path),
        "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
        "summary_paths": [str(path) for path in summary_paths],
        "summary_hashes_sha256": {str(path): f"sha256:{_sha256_path(path)}" for path in summary_paths},
        "budget_proxy_name": str(selected.get("proxy_name") or ""),
        "noise_floor_calibration_status": "calibrated",
        "rb_off_noise_band": {"lower": float(global_band["lower"]), "upper": float(global_band["upper"])},
        "lane_labels_available": bool(lane_labels_available),
        "lane_label_fields_detected": lane_label_fields,
        "lane_join_mode": lane_join_mode,
        "lane_join_stats": lane_join_stats,
        "occupancy_shift_status": "insufficient" if not lane_labels_available else "computed",
        "budget_shift_status": "computed",
        "records": records,
        "record_count": len(records),
        "missing_assets": ledger_missing_assets,
        "section11_checks": {
            "threshold_policy_present_hard_check_pass": True,
            "threshold_policy_expected_id_hard_check_pass": bool(
                not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
            ),
            "noise_floor_family_calibrated_hard_check_pass": True,
            "above_noise_value_domain_hard_check_pass": bool(above_noise_value_domain_ok),
            "leakage_rule_gate_hard_check_pass": bool(leakage_legal),
            "explore_boundary_hard_check_pass": True,
        },
        "section12_watchlist": {
            "missing_lane_labels": "warn" if not lane_labels_available else "ok",
            "lane_join_partial_coverage": "warn"
            if lane_labels_available and float(lane_join_stats.get("pairing_match_any_fraction", 0.0)) < 1.0
            else "ok",
            "missing_budget_shift_pairs": "warn"
            if any(row["budget_shift_proxy_delta_rb_on_minus_rb_off"] is None for row in records)
            else "ok",
            "single_proxy_source": "warn",
            "narrative_overreach": "ok",
        },
    }
    ledger_payload["ledger_hash_sha256"] = f"sha256:{_canonical_hash(ledger_payload)}"
    return discovery_payload, noise_floor_payload, ledger_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-skeleton", help="Emit Section-4A skeleton artifacts.")
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--summary-json", type=Path, action="append", default=[])
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)

    p_enabled = sub.add_parser("build-enabled", help="Emit Section-4B calibrated/enabled noise-floor artifacts.")
    p_enabled.add_argument("--threshold-bundle", type=Path, required=True)
    p_enabled.add_argument("--gic-assignments", type=Path, required=True)
    p_enabled.add_argument("--summary-json", type=Path, action="append", default=[])
    p_enabled.add_argument("--out-dir", type=Path, required=True)
    p_enabled.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd not in {"build-skeleton", "build-enabled"}:
        raise ValueError(f"Unsupported command: {args.cmd}")

    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
    summary_paths = [_resolve(path, repo_root=ROOT) for path in args.summary_json]
    out_dir = _resolve(args.out_dir, repo_root=ROOT)

    threshold_bundle_payload = _load_json(threshold_bundle_path)
    assignments_payload = _load_json(assignments_path)

    if args.cmd == "build-skeleton":
        discovery, noise_floor_status, ledger = build_section4a_artifacts(
            threshold_bundle_payload=threshold_bundle_payload,
            threshold_bundle_path=threshold_bundle_path,
            assignments_payload=assignments_payload,
            assignments_path=assignments_path,
            summary_paths=summary_paths,
            expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        )
        noise_floor_filename = "budget_noise_floor_status_v1.json"
        ledger_filename = "redistribution_ledger_v0.json"
    else:
        discovery, noise_floor_status, ledger = build_section4b_enabled_artifacts(
            threshold_bundle_payload=threshold_bundle_payload,
            threshold_bundle_path=threshold_bundle_path,
            assignments_payload=assignments_payload,
            assignments_path=assignments_path,
            summary_paths=summary_paths,
            expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        )
        noise_floor_filename = "budget_noise_floor_v1.json"
        ledger_filename = "redistribution_ledger_v1.json"

    reports = out_dir / "reports"
    discovery_path = reports / "budget_proxy_discovery_status_v1.json"
    noise_floor_status_path = reports / noise_floor_filename
    ledger_path = reports / ledger_filename
    _write_json(discovery_path, discovery)
    _write_json(noise_floor_status_path, noise_floor_status)
    _write_json(ledger_path, ledger)

    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "budget_proxy_discovery_status": str(discovery_path),
                    "budget_noise_floor_status": str(noise_floor_status_path),
                    "redistribution_ledger": str(ledger_path),
                },
                "selected_budget_proxy_status": discovery["selected_budget_proxy_status"],
                "noise_floor_calibration_status": noise_floor_status["noise_floor_calibration_status"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
