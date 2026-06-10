#!/usr/bin/env python3
"""P30 Step 59F: run the withdrawn interface-lip coformation CUDA test."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCE_59E_SUMMARY = (
    ROOT
    / "outputs/p30/step59e-capture-balance-coformation-test-design-v1"
    / "p30_step59e_capture_balance_coformation_test_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59f-withdrawn-interface-lip-coformation-cuda-test-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59f_withdrawn_interface_lip_coformation_cuda_test_summary_v1.json"
DELEGATED_SUMMARY_CONFIG = (
    ROOT / "experiments/configs/p30_step59f_delegated_55j_withdrawn_interface_lip_summary_v1.json"
)
DELEGATED_STEM = "p30_step59f_delegated_55j_withdrawn_interface_lip"
WRAPPER_STEM = "p30_step59f_withdrawn_interface_lip_coformation_cuda_test"


INTRO = """\
Step 59F runs the single candidate defined by 59E.

The candidate is a withdrawn version of the earlier 55J interface-lip probe:

  55J:
    shoulder transfer fraction 0.20
    produced balance-without-material controls under the Step 59 reading.

  59F:
    shoulder transfer fraction 0.10
    same mass-preserving mechanism
    same seeds 2752/2753/2754

This is not a dose sweep. It is a bounded withdrawal test selected from a
named failure mode: keep more material support while retaining a reduced lip
vector-context intervention. The 55J runner is reused as the execution
mechanism, but the result is classified as Step 59 evidence.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 59F withdrawn interface-lip coformation CUDA test.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59e-summary", type=Path, default=SOURCE_59E_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default=WRAPPER_STEM)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2"])
    parser.add_argument("--max-workers", type=int, default=3)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2752, 2753, 2754])
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--shoulder-transfer-fraction", type=float, default=0.10)
    parser.add_argument("--lip-radius", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo_path(path: Path) -> Path:
    return path if path.is_absolute() else ROOT / path


def _delegated_summary_path(out_root: Path) -> Path:
    return out_root / f"{DELEGATED_STEM}_summary.json"


def _run_delegated(args: argparse.Namespace, out_root: Path) -> int:
    runner = ROOT / "experiments/scripts/p30_run_step55j_interface_capture_lip_design_probe.py"
    command = [
        sys.executable,
        str(runner),
        "--out-root",
        str(out_root),
        "--artifact-stem",
        DELEGATED_STEM,
        "--summary-config",
        str(DELEGATED_SUMMARY_CONFIG),
        "--steps",
        str(int(args.steps)),
        "--seeds",
        *[str(int(seed)) for seed in args.seeds],
        "--cuda-devices",
        *[str(device) for device in args.cuda_devices],
        "--max-workers",
        str(int(args.max_workers)),
        "--field-interval",
        str(int(args.field_interval)),
        "--field-downsample",
        str(int(args.field_downsample)),
        "--prepare-field-interval",
        str(int(args.prepare_field_interval)),
        "--prepare-field-downsample",
        str(int(args.prepare_field_downsample)),
        "--shoulder-transfer-fraction",
        str(float(args.shoulder_transfer_fraction)),
        "--lip-radius",
        str(int(args.lip_radius)),
    ]
    if args.allow_overwrite:
        command.append("--allow-overwrite")
    if args.dry_run:
        command.append("--dry-run")
    if args.analyze_only:
        command.append("--analyze-only")
    completed = subprocess.run(command, cwd=ROOT, check=False)
    return int(completed.returncode)


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    if out_root.exists() and args.allow_overwrite and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59e = _load_json(args.source_59e_summary)
    p59e = source_59e.get("post_result_classification") or {}
    delegated_rc = _run_delegated(args, out_root)
    delegated_summary_path = _delegated_summary_path(out_root)
    delegated_summary: dict[str, Any] = {}
    if delegated_summary_path.exists():
        delegated_summary = _load_json(delegated_summary_path)
    delegated_post = delegated_summary.get("post_result_classification") or {}
    prepare_runs = delegated_summary.get("prepare_runs") or []
    completed = [run for run in prepare_runs if run.get("status") == "pass"]

    if delegated_rc == 0 and delegated_summary:
        overall_class = "withdrawn_interface_lip_cuda_completed_pending_balance_classifier"
        verdict = "step59f_withdrawn_interface_lip_cuda_completed_pending_balance_classifier_non_promoting"
    elif args.dry_run:
        overall_class = "withdrawn_interface_lip_cuda_dry_run"
        verdict = "step59f_withdrawn_interface_lip_cuda_dry_run_non_promoting"
    else:
        overall_class = "withdrawn_interface_lip_cuda_incomplete"
        verdict = "step59f_withdrawn_interface_lip_cuda_incomplete_non_promoting"

    checks = {
        "source_59e_expected_class": p59e.get("overall_class")
        == "single_withdrawn_lip_coformation_cuda_candidate_defined",
        "delegated_runner_returned_zero": delegated_rc == 0,
        "delegated_summary_exists": bool(delegated_summary),
        "three_rows_completed_or_dry_run": args.dry_run or len(completed) == len(args.seeds),
        "single_candidate_not_sweep": float(args.shoulder_transfer_fraction) == 0.10,
    }
    result = {
        "schema_name": "P30Step59FWithdrawnInterfaceLipCoformationCudaTestSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_bounded_cuda_single_candidate"
        if all(checks.values())
        else "incomplete_bounded_cuda_single_candidate",
        "promotion_status": "bounded_cuda_single_candidate_non_promoting",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "candidate": "withdrawn_interface_lip_capture_balance_coformation",
            "shoulder_transfer_fraction": float(args.shoulder_transfer_fraction),
            "lip_radius": int(args.lip_radius),
            "delegated_55j_class": delegated_post.get("overall_class"),
            "delegated_55j_ladder_counts": delegated_post.get("design_ladder_counts"),
            "delegated_55j_om_counts": delegated_post.get("design_om_counts"),
            "delegated_summary": _rel(delegated_summary_path) if delegated_summary else None,
            "prepare_runs": prepare_runs,
            "interpretation": (
                "59F only executes the single withdrawn-lip candidate. The Step 59 material/balance route "
                "classification is deferred to 59G so that the result is evaluated against the balance-property "
                "ladder rather than the older 55J OM ladder alone."
            ),
            "next_step": {
                "step_id": "59G",
                "title": "Withdrawn Lip Balance-Route Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Classify the 59F field rows against the Step 59 material/balance route ladder and compare "
                    "them to 55J 0.20, material-only, and balance-only controls."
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
            "source_59e_summary": _rel(args.source_59e_summary),
            "delegated_summary": _rel(delegated_summary_path) if delegated_summary_path.exists() else None,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(_repo_path(args.summary_config), result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59F - Withdrawn Interface-Lip Coformation CUDA Test",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Delegated 55J class: `{delegated_post.get('overall_class')}`",
                f"- Completed rows: {len(completed)} / {len(args.seeds)}",
                "- Claim ceiling: bounded single-candidate CUDA, non-promoting.",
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
                "delegated_class": delegated_post.get("overall_class"),
                "completed_rows": len(completed),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "59G",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
