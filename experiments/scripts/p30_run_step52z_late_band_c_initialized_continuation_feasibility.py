#!/usr/bin/env python3
"""P30 Step 52Z: late-band C-initialized continuation feasibility."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52Y_SUMMARY = (
    ROOT
    / "outputs/p30/step52y-containment-generator-boundary-classifier-v1"
    / "p30_step52y_containment_generator_boundary_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52z-late-band-c-initialized-continuation-feasibility-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52z_late_band_c_initialized_continuation_feasibility_summary_v1.json"


INTRO = """\
Step 52Z prepares the bounded C-initialized continuation feasibility artifact.

52Y rejected support-mass tuning, selector-score tuning, cadence slowing, and
static geometry panels. The preferred feasibility object is a same-regime
continuation from native late-band C states. This is not native snapshot
restore and not deterministic exact replay. It is C-initialized replay only:
the C field is exported as a new initial field while operator, homeostat,
domain, random, and runtime state are not restored.
"""


SELECTED_STEPS = [280, 300]


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Prepare Step 52Z late-band C-initialized continuation feasibility artifacts.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52y-summary", type=Path, default=SOURCE_52Y_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52z_late_band_c_initialized_continuation_feasibility")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _baseline_run(summary_52e: dict[str, Any]) -> dict[str, Any]:
    for row in summary_52e.get("prepare_runs") or []:
        if row.get("load_id") == "52E_baseline_exact_c0_ring6_cap30":
            return row
    raise ValueError("52E baseline prepare run not found")


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_dir = out_root / "source"
    source_dir.mkdir(parents=True, exist_ok=True)

    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52y = args.source_52y_summary if args.source_52y_summary.is_absolute() else ROOT / args.source_52y_summary
    summary_52e = _load_json(source_52e)
    summary_52y = _load_json(source_52y)
    baseline = _baseline_run(summary_52e)
    field_dump = ROOT / str(baseline["field_dump"])
    fields = np.load(field_dump)
    c_steps = {int(step): int(index) for index, step in enumerate(fields["post_core_pre_closure__C_field__steps"].tolist())}
    candidates = []
    for step in SELECTED_STEPS:
        if step not in c_steps:
            raise ValueError(f"C field step {step} not present in {field_dump}")
        c0 = np.asarray(fields["post_core_pre_closure__C_field"][c_steps[step]], dtype=np.float32)
        npz_path = source_dir / f"52Z_late_band_step{step}_C0.npz"
        np.savez(npz_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step52ZLateBandCInitializedCandidate",
            "schema_version": "1.0.0",
            "source_step": int(step),
            "source_field_dump": _rel(field_dump),
            "init_field_npz": _rel(npz_path),
            "init_field_key": "C0",
            "init_field_sha256": _sha256(npz_path),
            "replay_authority": "C_initialized_replay_only",
            "unsupported_restore": [
                "native snapshot restore",
                "operator runtime restore",
                "domain/homeostat dynamic restore",
                "random-state restore",
                "identity tensor restore",
                "deterministic exact replay",
            ],
            "selection_reason": (
                "Step 280 is the first selector-competent late-band row. Step 300 is a protected domain-update "
                "row inside the late selector band."
            )
            if step == 280
            else "Protected domain-update row inside the late selector band.",
        }
        sidecar_path = npz_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        candidates.append({**sidecar, "sidecar": _rel(sidecar_path)})
    verdict = "step52z_late_band_c_initialized_continuation_feasible_not_run_non_promoting"
    classification = "late_band_c_initialized_continuation_feasible_not_run"
    checks = {
        "source_52y_loaded": bool(summary_52y),
        "source_52y_prefers_c_initialized_continuation": (summary_52y.get("post_result_classification") or {}).get(
            "overall_class"
        )
        == "late_band_c_initialized_continuation_preferred_feasibility",
        "field_dump_loaded": bool(fields.files),
        "selected_steps_exported": len(candidates) == len(SELECTED_STEPS),
        "replay_authority_bounded": all(item["replay_authority"] == "C_initialized_replay_only" for item in candidates),
        "no_cuda_run_executed": True,
    }
    result = {
        "schema_name": "P30Step52ZLateBandCInitializedContinuationFeasibilitySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_exported_candidates",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "selected_steps": SELECTED_STEPS,
            "candidates": candidates,
            "method_decision": (
                "A future CUDA step may run at most these two C-initialized continuation candidates first. "
                "The result must be classified as staged C-initialized continuation, not exact replay or native restore."
            ),
            "next_step": {
                "step_id": "52ZA",
                "title": "Two-Row Late-Band C-Initialized Continuation Validation",
                "mode": "bounded_cuda_optional",
                "purpose": (
                    "Run the two exported late-band C0 states under the same v22 regime/cadence and classify whether "
                    "containment, CA1-like reformation, or further expansion appears."
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52e_summary": _rel(source_52e),
            "source_52y_summary": _rel(source_52y),
            "field_dump": _rel(field_dump),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52Z - Late-Band C-Initialized Continuation Feasibility",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Exported candidates: steps 280 and 300",
                "- CUDA run: not executed",
                "",
            ]
        ),
    )
    config_path = args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config
    _write_json(config_path, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "exported_steps": SELECTED_STEPS,
                "summary": _rel(summary_path),
                "next_step": "52ZA",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
