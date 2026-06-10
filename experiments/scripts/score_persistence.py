from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np


def _list_snapshot_files(snapshot_dir: Path) -> list[Path]:
    files = sorted(snapshot_dir.glob("snap_*.npz"))
    if not files:
        raise FileNotFoundError(f"No snap_*.npz files found in {snapshot_dir}")
    return files


def _step_from_name(path: Path) -> int:
    m = re.search(r"(\d+)\.npz$", path.name)
    return int(m.group(1)) if m else -1


def _load_series(files: list[Path]) -> dict[str, np.ndarray]:
    steps, ids, imass, births, mass = [], [], [], [], []
    for f in files:
        data = np.load(f, allow_pickle=False)
        steps.append(int(data.get("step", _step_from_name(f))))
        ids.append(int(data.get("n_active", 0)))
        imass.append(float(data.get("I_mass", 0.0)))
        births.append(float(data.get("closure_births", 0.0)))
        mass.append(float(data.get("mass", 0.0)))
    return {
        "step": np.asarray(steps, dtype=np.int64),
        "ids": np.asarray(ids, dtype=np.int64),
        "I_mass": np.asarray(imass, dtype=np.float64),
        "closure_births": np.asarray(births, dtype=np.float64),
        "mass": np.asarray(mass, dtype=np.float64),
    }


def _read_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def _ffill_nan(values: np.ndarray, default: float = 0.0) -> np.ndarray:
    out = np.asarray(values, dtype=np.float64).copy()
    if out.size == 0:
        return out
    if np.isnan(out[0]):
        out[0] = float(default)
    for idx in range(1, out.size):
        if np.isnan(out[idx]):
            out[idx] = out[idx - 1]
    if np.isnan(out).any():
        out[np.isnan(out)] = float(default)
    return out


def _load_series_from_telemetry(telemetry_jsonl: Path) -> tuple[dict[str, np.ndarray], dict[str, str], dict | None]:
    rows = _read_jsonl(telemetry_jsonl)
    meta = next((row for row in rows if row.get("record_type") == "hook_stream_metadata"), None)

    by_step: dict[int, dict[str, float]] = {}
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            continue
        if "step" not in row:
            continue
        step = int(row["step"])
        dst = by_step.setdefault(step, {})
        for key in ("n_active", "I_mass", "closure_births", "mass"):
            if key not in row or row[key] is None:
                continue
            try:
                dst[key] = float(row[key])
            except Exception:
                continue

    if not by_step:
        raise FileNotFoundError(f"No step-level telemetry records found in {telemetry_jsonl}")

    steps = np.asarray(sorted(by_step.keys()), dtype=np.int64)
    ids = np.asarray([int(round(by_step[int(step)].get("n_active", 0.0))) for step in steps], dtype=np.int64)

    has_imass = any("I_mass" in by_step[int(step)] for step in steps)
    has_births = any("closure_births" in by_step[int(step)] for step in steps)
    has_mass = any("mass" in by_step[int(step)] for step in steps)

    if has_imass:
        imass = np.asarray([by_step[int(step)].get("I_mass", np.nan) for step in steps], dtype=np.float64)
        imass = _ffill_nan(imass, default=0.0)
        imass_source = "telemetry:I_mass"
    else:
        imass = ids.astype(np.float64, copy=False)
        imass_source = "proxy:n_active"

    if has_births:
        births = np.asarray([by_step[int(step)].get("closure_births", np.nan) for step in steps], dtype=np.float64)
        births = _ffill_nan(births, default=0.0)
        births_source = "telemetry:closure_births"
    else:
        births = np.zeros_like(ids, dtype=np.float64)
        if ids.size > 1:
            births[1:] = np.maximum(0.0, ids[1:] - ids[:-1])
        births_source = "proxy:positive_delta_ids"

    if has_mass:
        mass = np.asarray([by_step[int(step)].get("mass", np.nan) for step in steps], dtype=np.float64)
        mass = _ffill_nan(mass, default=0.0)
        mass_source = "telemetry:mass"
    else:
        mass = np.zeros_like(ids, dtype=np.float64)
        mass_source = "missing:filled_zero"

    series = {
        "step": steps,
        "ids": ids,
        "I_mass": imass,
        "closure_births": births,
        "mass": mass,
    }
    sources = {
        "ids": "telemetry:n_active",
        "I_mass": imass_source,
        "closure_births": births_source,
        "mass": mass_source,
    }
    return series, sources, meta


def _score(
    ids: np.ndarray,
    imass: np.ndarray,
    births: np.ndarray,
    *,
    ids_min: int,
    ids_max: int,
) -> dict[str, float]:
    if ids.size == 0:
        raise ValueError("No snapshots provided")

    alive_frac = float(np.mean(ids > 0))
    stable_frac = float(np.mean((ids >= ids_min) & (ids <= ids_max)))

    if ids.size >= 2:
        turnover = float(np.mean(np.abs(np.diff(ids))))
    else:
        turnover = 0.0
    denom = float(max(1, ids_max - ids_min))
    turnover_norm = float(turnover / denom)

    imass_mean = float(np.mean(imass))
    imass_std = float(np.std(imass))
    imass_cv = float(imass_std / (abs(imass_mean) + 1e-12))

    birth_events_frac = float(np.mean(births > 0.0))

    # Simple "organism-like persistence" score:
    # - wants to stay alive (ids>0)
    # - wants to be in a bounded band (ids within [min,max])
    # - penalizes churn and large identity-mass swings
    # - does NOT require births to keep firing (births are treated as churn proxy)
    score = stable_frac * alive_frac
    score *= math.exp(-1.5 * min(2.0, turnover_norm))
    score *= math.exp(-1.0 * min(2.0, imass_cv))

    return {
        "alive_frac": alive_frac,
        "stable_frac": stable_frac,
        "turnover_mean_abs": float(turnover),
        "turnover_norm": float(turnover_norm),
        "I_mass_mean": imass_mean,
        "I_mass_cv": imass_cv,
        "birth_events_frac": birth_events_frac,
        "score": float(score),
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Score RC snapshot runs for persistence (v15/v16 compatible).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--snapshot-dir", type=str, default=None, help="Directory containing snap_*.npz (+ optional meta.json)")
    ap.add_argument("--telemetry-jsonl", type=str, default=None, help="Hook telemetry file (telemetry.jsonl) to score without snapshots")
    ap.add_argument("--artifact-dir", type=str, default=None, help="Directory containing either snap_*.npz or telemetry.jsonl")
    ap.add_argument("--ids-min", type=int, default=2, help="Lower bound for stable identity count band")
    ap.add_argument("--ids-max", type=int, default=20, help="Upper bound for stable identity count band")
    ap.add_argument("--json", action="store_true", help="Print full JSON report (includes meta if present)")
    args = ap.parse_args()

    if sum(x is not None for x in (args.snapshot_dir, args.telemetry_jsonl, args.artifact_dir)) != 1:
        raise SystemExit("Exactly one of --snapshot-dir, --telemetry-jsonl, or --artifact-dir must be provided.")

    snapshot_dir: Path | None = None
    telemetry_jsonl: Path | None = None
    sources = {
        "ids": "snapshot:n_active",
        "I_mass": "snapshot:I_mass",
        "closure_births": "snapshot:closure_births",
        "mass": "snapshot:mass",
    }
    input_mode = ""
    meta = None

    if args.snapshot_dir is not None:
        snapshot_dir = Path(args.snapshot_dir).expanduser().resolve()
        files = _list_snapshot_files(snapshot_dir)
        series = _load_series(files)
        input_mode = "snapshot"
        meta_path = snapshot_dir / "meta.json"
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
    elif args.telemetry_jsonl is not None:
        telemetry_jsonl = Path(args.telemetry_jsonl).expanduser().resolve()
        series, sources, meta = _load_series_from_telemetry(telemetry_jsonl)
        input_mode = "telemetry"
    else:
        artifact_dir = Path(args.artifact_dir).expanduser().resolve()
        snap_candidates = sorted(artifact_dir.glob("snap_*.npz"))
        telemetry_candidate = artifact_dir / "telemetry.jsonl"
        if snap_candidates:
            snapshot_dir = artifact_dir
            series = _load_series(snap_candidates)
            input_mode = "snapshot"
            meta_path = artifact_dir / "meta.json"
            if meta_path.exists():
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
        elif telemetry_candidate.exists():
            telemetry_jsonl = telemetry_candidate
            series, sources, meta = _load_series_from_telemetry(telemetry_jsonl)
            input_mode = "telemetry"
        else:
            raise FileNotFoundError(
                f"No snap_*.npz or telemetry.jsonl found in artifact dir: {artifact_dir}"
            )

    metrics = _score(
        series["ids"],
        series["I_mass"],
        series["closure_births"],
        ids_min=args.ids_min,
        ids_max=args.ids_max,
    )

    if args.json:
        out = {
            "score_axis": "identity_persistence",
            "axis_note": "Identity persistence is a separate axis from field persistence (Paper-13B).",
            "input_mode": input_mode,
            "snapshot_dir": str(snapshot_dir) if snapshot_dir is not None else None,
            "telemetry_jsonl": str(telemetry_jsonl) if telemetry_jsonl is not None else None,
            "n_snapshots": int(series["ids"].size),
            "steps_first": int(series["step"][0]),
            "steps_last": int(series["step"][-1]),
            "ids_first": int(series["ids"][0]),
            "ids_last": int(series["ids"][-1]),
            "sources": sources,
            "metrics": metrics,
            "meta": meta,
        }
        print(json.dumps(out, indent=2, sort_keys=True))
    else:
        print(
            " ".join(
                [
                    f"score={metrics['score']:.6f}",
                    f"stable_frac={metrics['stable_frac']:.3f}",
                    f"alive_frac={metrics['alive_frac']:.3f}",
                    f"turnover={metrics['turnover_mean_abs']:.3f}",
                    f"I_mass_cv={metrics['I_mass_cv']:.3f}",
                    f"birth_events_frac={metrics['birth_events_frac']:.3f}",
                    f"ids_last={int(series['ids'][-1])}",
                ]
            )
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
