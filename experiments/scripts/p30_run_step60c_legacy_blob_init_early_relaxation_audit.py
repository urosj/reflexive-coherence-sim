#!/usr/bin/env python3
"""P30 Step 60C: legacy blob-init early relaxation validation."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
from pathlib import Path
from statistics import mean, median
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step60c-legacy-blob-init-early-relaxation-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60c_legacy_blob_init_early_relaxation_audit_summary_v1.json"
SOURCE_60A = (
    ROOT
    / "outputs/p30/step60a-simulation-mechanism-code-review-v1"
    / "p30_step60a_simulation_mechanism_code_review_summary.json"
)


INTRO = """\
Step 60C validates the gaussian-blob part of the Step 60 hypothesis before
treating it as evidence.

The simulator code proves only a routing fact: the legacy gaussian_blob
initializer is bypassed when an init-field, checkpoint, or compiled landscape is
loaded, and blob-initialized C has no special preservation rule once it enters
the same RC update loop. That does not prove that a smooth blob rapidly
collapses into a peak/body/ghost object.

This step audits accessible blob-init P29C smoke artifacts through normal
outputs/* paths. It asks whether early blob-init evolution actually shows a
strong broad-to-peak concentration jump. If it does not, the gaussian-collapse
claim remains a hypothesis requiring a dedicated longer validation run, not a
premise for Step 60.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit accessible blob-init smoke artifacts for early concentration collapse.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-60a", type=Path, default=SOURCE_60A)
    parser.add_argument("--field-root", type=Path, default=ROOT / "outputs/p29")
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step60c_legacy_blob_init_early_relaxation_audit")
    parser.add_argument("--top-frac", type=float, default=0.01)
    parser.add_argument("--baseline-quantile", type=float, default=0.05)
    parser.add_argument("--max-field-dumps", type=int, default=12)
    parser.add_argument("--strong-top-delta", type=float, default=0.02)
    parser.add_argument("--strong-eff-area-drop", type=float, default=0.05)
    parser.add_argument("--strong-maxmean-delta", type=float, default=0.15)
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


def _top_mask(values: np.ndarray, frac: float) -> np.ndarray:
    flat = values.reshape(-1)
    n = int(flat.size)
    k = max(1, int(round(float(frac) * n)))
    if k >= n:
        threshold = float(np.min(flat))
    else:
        threshold = float(np.partition(flat, n - k)[n - k])
    return values >= threshold


def _shape_metrics(C: np.ndarray, *, top_frac: float, baseline_quantile: float) -> dict[str, float]:
    values = np.asarray(C, dtype=np.float32)
    n = int(values.size)
    raw_total = float(np.sum(values, dtype=np.float64))
    raw_top = _top_mask(values, top_frac)
    baseline = float(np.quantile(values, float(baseline_quantile)))
    excess = np.clip(values - baseline, 0.0, None)
    excess_total = float(np.sum(excess, dtype=np.float64))
    excess_top = _top_mask(excess, top_frac)
    excess_sq = float(np.sum(excess * excess, dtype=np.float64))
    positive = excess > 0.0
    positive_mean = float(np.mean(excess[positive])) if np.any(positive) else 0.0
    return {
        "min": float(np.min(values)),
        "max": float(np.max(values)),
        "mean": float(np.mean(values)),
        "std": float(np.std(values)),
        "raw_top_mass_fraction": float(np.sum(values[raw_top], dtype=np.float64) / (raw_total + 1e-12)),
        "excess_baseline_q": baseline,
        "excess_top_mass_fraction": float(
            np.sum(excess[excess_top], dtype=np.float64) / (excess_total + 1e-12)
        )
        if excess_total > 1e-12
        else 0.0,
        "excess_effective_area_fraction": float(
            (excess_total * excess_total) / ((excess_sq + 1e-12) * float(n))
        )
        if excess_total > 1e-12
        else 0.0,
        "excess_max_to_positive_mean": float(np.max(excess) / (positive_mean + 1e-12))
        if positive_mean > 0.0
        else 0.0,
    }


def _delta_row(
    *,
    artifact: Path,
    source_kind: str,
    start_label: str,
    end_label: str,
    C0: np.ndarray,
    C1: np.ndarray,
    args: argparse.Namespace,
    init_source: str | None = None,
) -> dict[str, Any]:
    start = _shape_metrics(C0, top_frac=float(args.top_frac), baseline_quantile=float(args.baseline_quantile))
    end = _shape_metrics(C1, top_frac=float(args.top_frac), baseline_quantile=float(args.baseline_quantile))
    top_delta = end["excess_top_mass_fraction"] - start["excess_top_mass_fraction"]
    eff_area_delta = end["excess_effective_area_fraction"] - start["excess_effective_area_fraction"]
    maxmean_delta = end["excess_max_to_positive_mean"] - start["excess_max_to_positive_mean"]
    strong = (
        top_delta >= float(args.strong_top_delta)
        or eff_area_delta <= -float(args.strong_eff_area_drop)
        or maxmean_delta >= float(args.strong_maxmean_delta)
    )
    weak = top_delta > 0.0 or eff_area_delta < 0.0 or maxmean_delta > 0.0
    return {
        "artifact": _rel(artifact),
        "source_kind": source_kind,
        "init_source": init_source,
        "start_label": start_label,
        "end_label": end_label,
        "start": start,
        "end": end,
        "delta": {
            "excess_top_mass_fraction": float(top_delta),
            "excess_effective_area_fraction": float(eff_area_delta),
            "excess_max_to_positive_mean": float(maxmean_delta),
        },
        "early_blob_strong_concentration_collapse": bool(strong),
        "early_blob_weak_concentration_drift": bool(weak),
    }


def _read_metadata_init_source(field_dump: Path) -> str | None:
    jsonl = field_dump.with_suffix("").with_suffix(".jsonl")
    if not jsonl.exists():
        return None
    try:
        with jsonl.open("r", encoding="utf-8") as handle:
            first = handle.readline()
        if not first:
            return None
        payload = json.loads(first)
    except Exception:
        return None
    return payload.get("init_source") or payload.get("init_mode")


def _audit_field_dump(path: Path, args: argparse.Namespace) -> dict[str, Any] | None:
    init_source = _read_metadata_init_source(path)
    if init_source != "blob":
        return None
    c_key = "post_core_pre_closure__C_field"
    s_key = f"{c_key}__steps"
    with np.load(path) as z:
        if c_key not in z.files or s_key not in z.files:
            return None
        steps = [int(x) for x in z[s_key].tolist()]
        if len(steps) < 2:
            return None
        C = np.asarray(z[c_key], dtype=np.float32)
        return _delta_row(
            artifact=path,
            source_kind="field_dump",
            start_label=f"step{steps[0]}",
            end_label=f"step{steps[-1]}",
            C0=C[0],
            C1=C[-1],
            args=args,
            init_source=init_source,
        )


def _checkpoint_step(path: Path) -> int | None:
    match = re.search(r"-step(\d+)-", path.name)
    if not match:
        return None
    return int(match.group(1))


def _checkpoint_pair_rows(root: Path, args: argparse.Namespace) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    by_dir: dict[Path, list[Path]] = {}
    for path in root.glob("**/*blob-init*.npz"):
        if "checkpoint" not in str(path):
            continue
        by_dir.setdefault(path.parent, []).append(path)
    for paths in by_dir.values():
        by_step = {step: path for path in paths if (step := _checkpoint_step(path)) is not None}
        if 0 not in by_step or len(by_step) < 2:
            continue
        end_step = max(step for step in by_step if step != 0)
        with np.load(by_step[0]) as z0, np.load(by_step[end_step]) as z1:
            if "C0" not in z0.files or "C0" not in z1.files:
                continue
            rows.append(
                _delta_row(
                    artifact=by_step[end_step],
                    source_kind="checkpoint_pair",
                    start_label="step0",
                    end_label=f"step{end_step}",
                    C0=np.asarray(z0["C0"], dtype=np.float32),
                    C1=np.asarray(z1["C0"], dtype=np.float32),
                    args=args,
                    init_source="blob",
                )
            )
    return rows


def _field_dump_rows(root: Path, args: argparse.Namespace) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for dirpath, _, filenames in os.walk(root, followlinks=True):
        for name in filenames:
            if not name.endswith(".fields.npz"):
                continue
            row = _audit_field_dump(Path(dirpath) / name, args)
            if row is not None:
                rows.append(row)
                if len(rows) >= int(args.max_field_dumps):
                    return rows
    return rows


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_60a = _load_json(args.source_60a)
    p60a = _post(source_60a)
    field_root = _repo(args.field_root)
    field_rows = _field_dump_rows(field_root, args) if field_root.exists() else []
    checkpoint_rows = _checkpoint_pair_rows(field_root, args) if field_root.exists() else []
    rows = checkpoint_rows + field_rows
    strong_rows = [row for row in rows if row["early_blob_strong_concentration_collapse"]]
    weak_rows = [row for row in rows if row["early_blob_weak_concentration_drift"]]

    if rows and strong_rows:
        overall_class = "accessible_blob_init_runs_validate_early_strong_concentration_collapse"
        verdict = "step60c_blob_init_early_collapse_validated_non_promoting"
    elif rows and weak_rows:
        overall_class = "accessible_blob_init_runs_show_only_weak_early_concentration_drift"
        verdict = "step60c_blob_init_strong_collapse_not_validated_weak_drift_only_non_promoting"
    elif rows:
        overall_class = "accessible_blob_init_runs_do_not_validate_early_concentration_collapse"
        verdict = "step60c_blob_init_early_collapse_not_validated_non_promoting"
    else:
        overall_class = "accessible_blob_init_evidence_absent"
        verdict = "step60c_blob_init_validation_evidence_absent_non_promoting"

    checks = {
        "analysis_only": True,
        "source_60a_loaded": bool(p60a),
        "field_root_exists": field_root.exists(),
        "blob_init_rows_found": len(rows) > 0,
        "claim_boundary_recorded": True,
    }
    result = {
        "schema_name": "P30Step60CLegacyBlobInitEarlyRelaxationAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_legacy_blob_init_early_relaxation_audit",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "row_count": len(rows),
            "checkpoint_pair_count": len(checkpoint_rows),
            "field_dump_pair_count": len(field_rows),
            "strong_collapse_count": len(strong_rows),
            "weak_drift_count": len(weak_rows),
            "delta_stats": {
                "excess_top_mass_fraction_delta": _stats(
                    [row["delta"]["excess_top_mass_fraction"] for row in rows]
                ),
                "excess_effective_area_fraction_delta": _stats(
                    [row["delta"]["excess_effective_area_fraction"] for row in rows]
                ),
                "excess_max_to_positive_mean_delta": _stats(
                    [row["delta"]["excess_max_to_positive_mean"] for row in rows]
                ),
            },
            "thresholds": {
                "top_frac": float(args.top_frac),
                "baseline_quantile": float(args.baseline_quantile),
                "strong_top_delta": float(args.strong_top_delta),
                "strong_eff_area_drop": float(args.strong_eff_area_drop),
                "strong_maxmean_delta": float(args.strong_maxmean_delta),
            },
            "claim_boundary": (
                "The gaussian initializer is bypassed for init-field / compiled landscape runs. Accessible "
                "blob-init smoke evidence must validate early collapse before the gaussian-collapse hypothesis "
                "can be used as evidence for RC dynamics."
            ),
            "interpretation": (
                "This audit checks only accessible short blob-init smoke artifacts. A weak or absent early drift "
                "does not disprove longer-run concentration ecology, but it prevents us from recording rapid "
                "gaussian collapse as already validated."
            ),
            "next_step": {
                "step_id": "60D",
                "title": "Anti-Concentration Requirement Definition",
                "mode": "analysis_only_before_cuda",
                "purpose": (
                    "Use validated code mechanisms and field fingerprints, while keeping gaussian-collapse as "
                    "validated, weak, absent, or pending according to this audit."
                ),
            },
            "not_claimed": [
                "proof of RC theory",
                "naturalization",
                "abundance",
                "identity persistence",
                "new generator",
                "general gaussian collapse across regimes",
            ],
        },
        "rows": rows,
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_60a": _rel(args.source_60a),
            "field_root": _rel(field_root),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 60C - Legacy Blob-Init Early Relaxation Audit",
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
                f"- Rows: {len(rows)}",
                f"- Checkpoint pairs: {len(checkpoint_rows)}",
                f"- Field dump pairs: {len(field_rows)}",
                f"- Strong collapse rows: {len(strong_rows)}",
                f"- Weak drift rows: {len(weak_rows)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; existing blob-init artifact audit.",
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
                "row_count": len(rows),
                "strong_collapse_count": len(strong_rows),
                "weak_drift_count": len(weak_rows),
                "summary": _rel(summary_path),
                "next_step": "60D",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
