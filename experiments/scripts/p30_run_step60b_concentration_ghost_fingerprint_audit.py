#!/usr/bin/env python3
"""P30 Step 60B: concentration/body/ghost fingerprint audit."""

from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path
from statistics import mean, median
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step60b-concentration-ghost-fingerprint-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60b_concentration_ghost_fingerprint_audit_summary_v1.json"
SOURCE_60A = (
    ROOT
    / "outputs/p30/step60a-simulation-mechanism-code-review-v1"
    / "p30_step60a_simulation_mechanism_code_review_summary.json"
)


INTRO = """\
Step 60B tests the Step 60A code-derived expectation against accessible P30
field dumps.

The hypothesis is not merely "mass gets high." It is:

  C concentrates into a comparatively small high-mass support,
  while broader C-body, gradient, metric, readback, or spark-interface support
  remains as a body/ghost footprint.

This is analysis-only over existing outputs/p30 field dumps. No CUDA run is
performed. The default pass is intentionally lightweight: it audits C
concentration and metric-body ghost support first, because large field dumps
should not turn this mechanism review back into a broad parameter search.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit accessible P30 field dumps for concentration/body/ghost fingerprints.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-60a", type=Path, default=SOURCE_60A)
    parser.add_argument("--field-root", type=Path, default=ROOT / "outputs/p30")
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step60b_concentration_ghost_fingerprint_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--body-threshold", type=float, default=0.02)
    parser.add_argument("--low-c-threshold", type=float, default=0.02)
    parser.add_argument("--top-frac", type=float, default=0.01)
    parser.add_argument("--ghost-top-frac", type=float, default=0.05)
    parser.add_argument("--max-files", type=int, default=16)
    parser.add_argument(
        "--support-mode",
        choices=("none", "metric", "all"),
        default="metric",
        help="Optional support fields to audit for low-C ghost footprints.",
    )
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _find_field_dumps(root: Path, max_files: int) -> list[Path]:
    files: list[Path] = []
    for dirpath, _, filenames in os.walk(root, followlinks=True):
        for name in filenames:
            if name.endswith(".fields.npz"):
                files.append(Path(dirpath) / name)
    files = sorted(files)
    return files[: max(0, int(max_files))]


def _sample_steps(steps: np.ndarray) -> list[int]:
    values = sorted({int(x) for x in steps.tolist()})
    if not values:
        return []
    picks = {
        values[0],
        values[len(values) // 2],
        values[-1],
    }
    for special in (80, 85, 140, 150):
        if special in values:
            picks.add(special)
    return sorted(picks)


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    out: dict[int, int] = {}
    for idx, step in enumerate(steps.tolist()):
        out.setdefault(int(step), int(idx))
    return out


def _top_mask(values: np.ndarray, frac: float) -> np.ndarray:
    flat = values.reshape(-1)
    n = flat.size
    k = max(1, int(round(float(frac) * n)))
    if k >= n:
        threshold = float(np.min(flat))
    else:
        threshold = float(np.partition(flat, n - k)[n - k])
    return values >= threshold


def _mass_metrics(C: np.ndarray, *, background: float, body_threshold: float, top_frac: float) -> dict[str, Any]:
    high = np.clip(C.astype(np.float32, copy=False) - float(background), 0.0, None)
    n = int(high.size)
    total = float(np.sum(high, dtype=np.float64))
    if total <= 1e-12:
        return {
            "structured_mass": 0.0,
            "body_area_fraction": 0.0,
            "positive_area_fraction": 0.0,
            "top_mass_fraction": 0.0,
            "top_area_fraction": float(top_frac),
            "effective_area_fraction": 0.0,
            "max_to_positive_mean": 0.0,
            "body_to_peak_mass_ratio": None,
        }
    top = _top_mask(high, top_frac)
    top_mass = float(np.sum(high[top], dtype=np.float64))
    positive = high > 0.0
    body = high > float(body_threshold)
    sum_sq = float(np.sum(high * high, dtype=np.float64))
    effective_area_fraction = float((total * total) / ((sum_sq + 1e-12) * float(n)))
    positive_mean = float(np.mean(high[positive])) if np.any(positive) else 0.0
    body_nonpeak_mass = max(0.0, total - top_mass)
    return {
        "structured_mass": total,
        "body_area_fraction": float(np.count_nonzero(body) / max(n, 1)),
        "positive_area_fraction": float(np.count_nonzero(positive) / max(n, 1)),
        "top_mass_fraction": float(top_mass / (total + 1e-12)),
        "top_area_fraction": float(np.count_nonzero(top) / max(n, 1)),
        "effective_area_fraction": effective_area_fraction,
        "max_to_positive_mean": float(np.max(high) / (positive_mean + 1e-12)),
        "body_to_peak_mass_ratio": float(body_nonpeak_mass / (top_mass + 1e-12)),
    }


def _ghost_metric(
    support: np.ndarray | None,
    C: np.ndarray,
    *,
    background: float,
    low_c_threshold: float,
    ghost_top_frac: float,
) -> dict[str, Any] | None:
    if support is None:
        return None
    values = np.asarray(support, dtype=np.float32)
    if not np.isfinite(values).any():
        return None
    centered = np.abs(values - np.nanmedian(values))
    if float(np.nanmax(centered)) <= 1e-12:
        return {
            "ghost_top_low_c_fraction": 0.0,
            "ghost_top_mean_low_c": 0.0,
            "ghost_top_mean_high_c": 0.0,
        }
    top = _top_mask(np.nan_to_num(centered, nan=0.0), ghost_top_frac)
    high = np.clip(C.astype(np.float32, copy=False) - float(background), 0.0, None)
    low_c = high <= float(low_c_threshold)
    top_count = max(int(np.count_nonzero(top)), 1)
    low_top = top & low_c
    high_top = top & (~low_c)
    return {
        "ghost_top_low_c_fraction": float(np.count_nonzero(low_top) / top_count),
        "ghost_top_mean_low_c": float(np.mean(centered[low_top])) if np.any(low_top) else 0.0,
        "ghost_top_mean_high_c": float(np.mean(centered[high_top])) if np.any(high_top) else 0.0,
    }


def _optional_field(z: np.lib.npyio.NpzFile, key: str, step: int) -> np.ndarray | None:
    step_key = f"{key}__steps"
    if key not in z.files or step_key not in z.files:
        return None
    idx = _index_by_step(z[step_key]).get(int(step))
    if idx is None:
        return None
    return np.asarray(z[key][idx], dtype=np.float32)


def _optional_series(z: np.lib.npyio.NpzFile, key: str) -> tuple[np.ndarray, dict[int, int]] | None:
    step_key = f"{key}__steps"
    if key not in z.files or step_key not in z.files:
        return None
    return np.asarray(z[key], dtype=np.float32), _index_by_step(z[step_key])


def _audit_file(path: Path, args: argparse.Namespace) -> list[dict[str, Any]]:
    rows = []
    with np.load(path) as z:
        c_key = "post_core_pre_closure__C_field"
        s_key = f"{c_key}__steps"
        if c_key not in z.files or s_key not in z.files:
            return rows
        c_steps = z[s_key]
        c_index = _index_by_step(c_steps)
        c_series = np.asarray(z[c_key], dtype=np.float32)
        support_mode = str(args.support_mode)
        optional: dict[str, tuple[np.ndarray, dict[int, int]] | None] = {
            "metric": _optional_series(z, "post_g_postblend__G_frob_field")
            if support_mode in {"metric", "all"}
            else None,
            "readback": _optional_series(z, "post_K_raw__T_rb_trace_field")
            if support_mode == "all"
            else None,
            "gradient": _optional_series(z, "post_K_raw__T_grad_trace_field")
            if support_mode == "all"
            else None,
            "spark": _optional_series(z, "post_core_pre_closure__spark_interface_mask_field")
            if support_mode == "all"
            else None,
        }
        for step in _sample_steps(c_steps):
            c_idx = c_index.get(int(step))
            if c_idx is None:
                continue
            C = np.asarray(c_series[c_idx], dtype=np.float32)
            mass = _mass_metrics(
                C,
                background=float(args.background),
                body_threshold=float(args.body_threshold),
                top_frac=float(args.top_frac),
            )
            def select(name: str) -> np.ndarray | None:
                series = optional.get(name)
                if series is None:
                    return None
                arr, index = series
                idx = index.get(int(step))
                if idx is None:
                    return None
                return np.asarray(arr[idx], dtype=np.float32)

            G = select("metric")
            rb = select("readback")
            grad = select("gradient")
            spark = select("spark")
            g_ghost = _ghost_metric(
                G,
                C,
                background=float(args.background),
                low_c_threshold=float(args.low_c_threshold),
                ghost_top_frac=float(args.ghost_top_frac),
            )
            rb_ghost = _ghost_metric(
                rb,
                C,
                background=float(args.background),
                low_c_threshold=float(args.low_c_threshold),
                ghost_top_frac=float(args.ghost_top_frac),
            )
            grad_ghost = _ghost_metric(
                grad,
                C,
                background=float(args.background),
                low_c_threshold=float(args.low_c_threshold),
                ghost_top_frac=float(args.ghost_top_frac),
            )
            spark_ghost = _ghost_metric(
                spark,
                C,
                background=float(args.background),
                low_c_threshold=float(args.low_c_threshold),
                ghost_top_frac=float(args.ghost_top_frac),
            )
            rows.append(
                {
                    "field_dump": _rel(path),
                    "run_dir": path.parents[1].name if len(path.parents) > 1 else path.parent.name,
                    "step": int(step),
                    **mass,
                    "metric_ghost_top_low_c_fraction": (
                        None if g_ghost is None else g_ghost["ghost_top_low_c_fraction"]
                    ),
                    "readback_ghost_top_low_c_fraction": (
                        None if rb_ghost is None else rb_ghost["ghost_top_low_c_fraction"]
                    ),
                    "gradient_ghost_top_low_c_fraction": (
                        None if grad_ghost is None else grad_ghost["ghost_top_low_c_fraction"]
                    ),
                    "spark_interface_ghost_top_low_c_fraction": (
                        None if spark_ghost is None else spark_ghost["ghost_top_low_c_fraction"]
                    ),
                }
            )
    return rows


def _stats(values: list[float | None]) -> dict[str, float | None]:
    vals = [float(v) for v in values if v is not None and np.isfinite(v)]
    if not vals:
        return {"min": None, "median": None, "mean": None, "max": None}
    return {
        "min": float(min(vals)),
        "median": float(median(vals)),
        "mean": float(mean(vals)),
        "max": float(max(vals)),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_60a = _load_json(args.source_60a)
    p60a = _post(source_60a)
    field_root = _repo(args.field_root)
    files = _find_field_dumps(field_root, int(args.max_files))
    rows: list[dict[str, Any]] = []
    failed: list[dict[str, str]] = []
    for path in files:
        try:
            rows.extend(_audit_file(path, args))
        except Exception as exc:  # pragma: no cover - diagnostic artifact, keep auditing.
            failed.append({"field_dump": _rel(path), "error": str(exc)})

    by_metric = {
        "top_mass_fraction": _stats([row.get("top_mass_fraction") for row in rows]),
        "effective_area_fraction": _stats([row.get("effective_area_fraction") for row in rows]),
        "body_area_fraction": _stats([row.get("body_area_fraction") for row in rows]),
        "max_to_positive_mean": _stats([row.get("max_to_positive_mean") for row in rows]),
        "body_to_peak_mass_ratio": _stats([row.get("body_to_peak_mass_ratio") for row in rows]),
        "metric_ghost_top_low_c_fraction": _stats([row.get("metric_ghost_top_low_c_fraction") for row in rows]),
        "readback_ghost_top_low_c_fraction": _stats([row.get("readback_ghost_top_low_c_fraction") for row in rows]),
        "gradient_ghost_top_low_c_fraction": _stats([row.get("gradient_ghost_top_low_c_fraction") for row in rows]),
        "spark_interface_ghost_top_low_c_fraction": _stats(
            [row.get("spark_interface_ghost_top_low_c_fraction") for row in rows]
        ),
    }
    concentrated_rows = [
        row
        for row in rows
        if float(row.get("top_mass_fraction") or 0.0) >= 0.35
        or float(row.get("effective_area_fraction") or 1.0) <= 0.10
    ]
    ghost_rows = [
        row
        for row in rows
        if any(
            row.get(key) is not None and float(row[key]) >= 0.50
            for key in (
                "metric_ghost_top_low_c_fraction",
                "readback_ghost_top_low_c_fraction",
                "gradient_ghost_top_low_c_fraction",
                "spark_interface_ghost_top_low_c_fraction",
            )
        )
    ]
    concentration_fraction = len(concentrated_rows) / max(len(rows), 1)
    ghost_fraction = len(ghost_rows) / max(len(rows), 1)
    if rows and concentration_fraction >= 0.50 and ghost_fraction >= 0.50:
        overall_class = "accessible_field_dumps_support_concentration_body_ghost_fingerprint"
        verdict = "step60b_concentration_body_ghost_fingerprint_supported_non_promoting"
    elif rows and concentration_fraction >= 0.50:
        overall_class = "accessible_field_dumps_support_concentration_more_than_ghost"
        verdict = "step60b_concentration_supported_ghost_partial_non_promoting"
    elif rows and ghost_fraction >= 0.50:
        overall_class = "accessible_field_dumps_support_ghost_more_than_concentration"
        verdict = "step60b_ghost_supported_concentration_partial_non_promoting"
    elif rows:
        overall_class = "accessible_field_dumps_do_not_show_broad_concentration_ghost_fingerprint"
        verdict = "step60b_concentration_ghost_fingerprint_not_broadly_supported_non_promoting"
    else:
        overall_class = "accessible_field_dump_audit_empty"
        verdict = "step60b_accessible_field_dump_audit_empty_non_promoting"

    checks = {
        "analysis_only": True,
        "source_60a_expected_class": p60a.get("overall_class")
        == "code_expects_concentration_body_ghost_ecology_unless_distributed_support_is_coformed",
        "field_root_exists": field_root.exists(),
        "field_dumps_found": len(files) > 0,
        "rows_classified": len(rows) > 0,
        "failed_files_below_half": len(failed) < max(len(files) / 2.0, 1.0),
    }
    result = {
        "schema_name": "P30Step60BConcentrationGhostFingerprintAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_concentration_ghost_fingerprint_audit",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "field_dump_count": len(files),
            "sample_row_count": len(rows),
            "failed_file_count": len(failed),
            "concentrated_row_count": len(concentrated_rows),
            "ghost_row_count": len(ghost_rows),
            "concentration_fraction": concentration_fraction,
            "ghost_fraction": ghost_fraction,
            "metric_stats": by_metric,
            "thresholds": {
                "background": float(args.background),
                "body_threshold": float(args.body_threshold),
                "low_c_threshold": float(args.low_c_threshold),
                "top_frac": float(args.top_frac),
                "ghost_top_frac": float(args.ghost_top_frac),
                "support_mode": str(args.support_mode),
                "concentration_top_mass_fraction_min": 0.35,
                "concentration_effective_area_fraction_max": 0.10,
                "ghost_low_c_top_support_fraction_min": 0.50,
            },
            "interpretation": (
                "This audit treats concentration as high structured mass living in a small effective area, and "
                "ghost/body support as metric/readback/gradient/spark-interface high-support regions that lie "
                "mostly over low-C cells. The result is a fingerprint classifier, not a proof of mechanism."
            ),
            "next_step": {
                "step_id": "60C",
                "title": "Legacy Blob-Init Early Relaxation Audit",
                "mode": "analysis_only_before_cuda",
                "purpose": (
                    "Validate the gaussian-blob collapse hypothesis separately, because gaussian_blob is bypassed "
                    "for loaded init-field / compiled-landscape runs."
                ),
            },
            "not_claimed": [
                "proof of RC theory",
                "naturalization",
                "abundance",
                "identity persistence",
                "new generator",
                "endpoint selector promotion",
            ],
        },
        "failed_files": failed,
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_60a": _rel(args.source_60a),
            "field_root": _rel(field_root),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_sample_rows.jsonl"
    failed_path = out_root / f"{args.artifact_stem}_failed_files.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_jsonl(failed_path, failed)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 60B - Concentration/Ghost Fingerprint Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Counts",
                "",
                f"- Field dumps: {len(files)}",
                f"- Sample rows: {len(rows)}",
                f"- Concentrated rows: {len(concentrated_rows)}",
                f"- Ghost rows: {len(ghost_rows)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; existing field dump audit.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "field_dump_count": len(files),
                "sample_row_count": len(rows),
                "summary": _rel(summary_path),
                "next_step": "60C",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
