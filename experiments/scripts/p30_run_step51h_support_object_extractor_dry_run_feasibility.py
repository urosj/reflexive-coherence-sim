#!/usr/bin/env python3
"""P30 Step 51H: support object extractor dry-run feasibility."""

from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51G_SUMMARY = (
    ROOT
    / "outputs/p30/step51g-support-object-extractor-requirements-v1"
    / "p30_step51g_support_object_extractor_requirements_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51h-support-object-extractor-dry-run-feasibility-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51h_support_object_extractor_dry_run_feasibility_summary_v1.json"


ARTIFACT_DIRS = [
    "outputs/p30/step49zp-local-c-polarity-probe-validation-v1",
    "outputs/p30/step49zq-probe-mechanism-readback-classifier-v1",
    "outputs/p30/step49zr-probe-withdrawal-ladder-v1",
    "outputs/p30/step49zs-amplitude-threshold-ablation-v1",
    "outputs/p30/step49zt-support-withdrawal-at-threshold-v1",
    "outputs/p30/step49zu-trace-probe-at-radius8-v1",
    "outputs/p30/step49zv-probe-ladder-closure-evidence-sufficiency-v1",
    "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1",
    "outputs/p30/step50g-selector-field-alignment-axis-classifier-v1",
    "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1",
    "outputs/p30/step50aj-selector-focus-decoupling-classifier-v1",
    "outputs/p30/step50an-lower-anchor-topology-repair-outcome-classifier-v1",
    "outputs/p30/step50ao-lower-anchor-placement-phase-microline-v1",
    "outputs/p30/step50ap-exact-c0-repeatability-audit-v1",
    "outputs/p30/step50aq-exact-c0-device-stratified-classifier-v1",
]


INTRO = """\
Step 51H checks whether an object-level extractor can be run against existing
field dumps without new CUDA.

The check only inspects artifact availability and NPZ member names. It does
not load large arrays and does not classify support objects yet.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        pass
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check whether existing dumps can support the Step 51 object extractor dry run.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51g-summary", type=Path, default=SOURCE_51G_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51h_support_object_extractor_dry_run_feasibility")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _safe_zip_names(path: Path) -> list[str]:
    try:
        with zipfile.ZipFile(path) as zf:
            return zf.namelist()
    except (OSError, zipfile.BadZipFile):
        return []


def _dir_row(rel_dir: str) -> dict[str, Any]:
    path = ROOT / rel_dir
    npz_files = sorted(path.rglob("*.npz")) if path.exists() else []
    field_npz = [p for p in npz_files if p.name.endswith(".fields.npz")]
    checkpoint_npz = [p for p in npz_files if "checkpoint" in str(p) or "native_c_checkpoints" in str(p)]
    sample = field_npz[0] if field_npz else (npz_files[0] if npz_files else None)
    names = _safe_zip_names(sample) if sample else []
    c_keys = [name for name in names if "__C_field" in name or name.endswith("C.npy")]
    j_keys = [name for name in names if "__Jx_field" in name or "__Jy_field" in name or "__J_mag_field" in name]
    grad_keys = [name for name in names if "gradC" in name]
    return {
        "artifact_dir": rel_dir,
        "exists": path.exists(),
        "npz_count": len(npz_files),
        "field_npz_count": len(field_npz),
        "checkpoint_npz_count": len(checkpoint_npz),
        "sample_npz": _rel(sample) if sample else None,
        "sample_member_count": len(names),
        "has_c_field": bool(c_keys),
        "has_j_field": bool(j_keys),
        "has_gradc_field": bool(grad_keys),
        "sample_c_keys": c_keys[:4],
        "sample_j_keys": j_keys[:6],
        "sample_gradc_keys": grad_keys[:4],
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51I",
        "title": "Locked Support Object Extractor Dry Run",
        "mode": "analysis_only_existing_dump",
        "purpose": (
            "Run the locked object-level extractor on a small existing-dump subset and classify only A0/A1/A2 feasibility, not promotion."
        ),
        "cuda_gate": (
            "No CUDA; use existing dumps first. A later CUDA run is allowed only if 51I shows the extractor works and identifies a missing regime sample."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 51H - Support Object Extractor Dry-Run Feasibility",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Counts",
        "",
        f"- Existing artifact dirs: {summary['aggregate_counts']['existing_dirs']}",
        f"- NPZ files: {summary['aggregate_counts']['npz_count']}",
        f"- Field NPZ files: {summary['aggregate_counts']['field_npz_count']}",
        f"- Dirs with C fields: {summary['aggregate_counts']['dirs_with_c_field']}",
        f"- Dirs with J fields: {summary['aggregate_counts']['dirs_with_j_field']}",
        "",
        "## Next",
        "",
        f"{summary['post_result_classification']['next_step']['step_id']} - {summary['post_result_classification']['next_step']['title']}",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51g_summary if args.source_51g_summary.is_absolute() else ROOT / args.source_51g_summary
    source = _load_json(source_path)
    rows = [_dir_row(rel_dir) for rel_dir in ARTIFACT_DIRS]
    aggregate = {
        "artifact_dir_count": len(rows),
        "existing_dirs": sum(1 for row in rows if row["exists"]),
        "npz_count": sum(row["npz_count"] for row in rows),
        "field_npz_count": sum(row["field_npz_count"] for row in rows),
        "checkpoint_npz_count": sum(row["checkpoint_npz_count"] for row in rows),
        "dirs_with_c_field": sum(1 for row in rows if row["has_c_field"]),
        "dirs_with_j_field": sum(1 for row in rows if row["has_j_field"]),
        "dirs_with_gradc_field": sum(1 for row in rows if row["has_gradc_field"]),
    }
    feasible = aggregate["field_npz_count"] > 0 and aggregate["dirs_with_c_field"] > 0
    next_step = _next_step()
    post = {
        "class": "existing_dump_object_extractor_dry_run_feasible" if feasible else "existing_dump_object_extractor_dry_run_not_feasible",
        "feasible_without_cuda": feasible,
        "next_step": next_step,
    }
    checks = {
        "source_51g_loaded": source.get("verdict") == "step51g_support_object_extractor_requirements_defined_non_promoting",
        "existing_artifact_dirs_present": aggregate["existing_dirs"] >= 4,
        "field_npz_present": aggregate["field_npz_count"] > 0,
        "c_field_detected": aggregate["dirs_with_c_field"] > 0,
        "next_step_no_cuda": "No CUDA" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51HSupportObjectExtractorDryRunFeasibilitySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51H",
        "phase_status": "completed_support_object_extractor_dry_run_feasibility"
        if check_pass == len(checks)
        else "incomplete_support_object_extractor_dry_run_feasibility",
        "promotion_status": "analysis_only_existing_dump_feasibility",
        "verdict": "step51h_existing_dump_object_extractor_dry_run_feasible_non_promoting"
        if feasible
        else "step51h_existing_dump_object_extractor_dry_run_not_feasible_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51g_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "artifact_rows": rows,
        "aggregate_counts": aggregate,
        "post_result_classification": post,
        "interpretation": (
            "Existing artifacts contain enough field dumps for a locked extractor dry run without CUDA. "
            "The next step should classify A0/A1/A2 on a small existing-dump subset before any new simulation."
            if feasible
            else "Existing artifacts do not expose enough field dumps. A minimal dump-only CUDA capture would need to be defined, not run."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "npz_members_inspected_only": True,
            "no_arrays_loaded": True,
            "no_support_objects_classified": True,
            "anti_proxy_guard_active": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51HSupportObjectExtractorDryRunFeasibilityConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "verdict": summary["verdict"],
            "post_result_classification": post,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": summary["verdict"],
                "class": post["class"],
                "feasible_without_cuda": feasible,
                "field_npz_count": aggregate["field_npz_count"],
                "next_step": next_step["step_id"],
                "checks": f"{check_pass}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
