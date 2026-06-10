#!/usr/bin/env python3
"""P30 Step 59U: design the CM4 on-time edge preservation CUDA gate."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59u-cm4-edge-preservation-test-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59u_cm4_edge_preservation_test_design_summary_v1.json"
SOURCE_59T = (
    ROOT
    / "outputs/p30/step59t-on-time-edge-generator-boundary-v1"
    / "p30_step59t_on_time_edge_generator_boundary_summary.json"
)


INTRO = """\
Step 59U defines the smallest CUDA gate allowed by the current composition
evidence.

The test must not repair near misses by adding the missing ingredient. It must
first ask whether the on-time CM4 edge relation can be reproduced under the
same declared baseline families while matched controls remain off-time or
component-incomplete.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Design P30 Step 59U CM4 edge preservation test.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59t", type=Path, default=SOURCE_59T)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59u_cm4_edge_preservation_test_design")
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


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59t = _load_json(args.source_59t)
    p59t = _post(source_59t)
    cm4_rows = p59t.get("cm4_on_time_rows") or []
    late_rows = p59t.get("late_relation_rows") or []
    test_rows = [
        {
            "row_id": row.get("row_id"),
            "role": "cm4_reference",
            "expected_gate_class": "on_time_cm4_relation_reproduced",
            "reason": "reference row expressed on-time CM4 relation in the archive",
        }
        for row in cm4_rows
    ]
    test_rows.extend(
        {
            "row_id": row.get("row_id"),
            "role": "late_relation_control",
            "expected_gate_class": "late_relation_remains_off_time_or_reclassified",
            "reason": "control reached relation after the recovery-relevant gate and must not be repaired additively",
        }
        for row in late_rows
    )
    test_contract = {
        "mode": "bounded_cuda_reproduction_gate",
        "no_intervention": True,
        "allowed_operation": "rerun declared baseline row families with field dumps sufficient for step85/90 relation classification",
        "forbidden_operations": [
            "add balance context to material-only rows",
            "add material to balance-only rows",
            "force route opposition",
            "change v22/v23 equations",
            "tune thresholds after seeing output",
        ],
        "primary_gate": "on_time_counterbalanced_relation_at_step85",
        "success_shape": [
            "CM4 reference rows reproduce relation at step85",
            "late-relation controls remain off-time or are explicitly reclassified as newly available CM4",
            "no additive repair is used",
            "result is classified immediately after CUDA",
        ],
        "failure_classes": [
            "cm4_reference_not_reproduced_relation_fragile",
            "controls_become_on_time_relation_regime_more_available_than_archive",
            "hardware_or_runtime_stratum_sensitive_relation",
            "field_dump_or_mask_mismatch_unresolved",
        ],
    }
    if len(cm4_rows) == 3 and late_rows and p59t.get("overall_class") == "on_time_edge_generator_boundary_prefers_preservation_before_repair":
        overall_class = "cm4_on_time_edge_preservation_cuda_gate_defined"
        verdict = "step59u_cm4_on_time_edge_preservation_cuda_gate_defined_non_promoting"
    else:
        overall_class = "cm4_on_time_edge_preservation_cuda_gate_incomplete"
        verdict = "step59u_cm4_on_time_edge_preservation_cuda_gate_incomplete_non_promoting"
    checks = {
        "analysis_only_design": True,
        "source_59t_expected_class": p59t.get("overall_class")
        == "on_time_edge_generator_boundary_prefers_preservation_before_repair",
        "cm4_reference_rows_present": len(cm4_rows) == 3,
        "late_relation_controls_present": bool(late_rows),
        "no_additive_repair_contract": test_contract["no_intervention"],
    }
    result = {
        "schema_name": "P30Step59UCM4EdgePreservationTestDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_cuda_gate_design",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "test_rows": test_rows,
            "test_contract": test_contract,
            "interpretation": (
                "The next CUDA run, if executed, should be a preservation/reproduction gate for the on-time "
                "relation. It is not a generator proof yet. It decides whether the relation is stable enough "
                "to become a legitimate object for later perturbation or naturalization tests."
            ),
            "next_step": {
                "step_id": "59V",
                "title": "CM4 On-Time Edge Reproduction CUDA Gate",
                "mode": "bounded_cuda_then_immediate_classifier",
                "purpose": (
                    "Run the 59U no-intervention gate and classify whether CM4 on-time relation is reproduced "
                    "and whether controls remain off-time."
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
        "source_artifacts": {"source_59t": _rel(args.source_59t)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59U - CM4 Edge Preservation Test Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Next",
                "",
                "Step 59V - CM4 On-Time Edge Reproduction CUDA Gate.",
                "",
                "CUDA: none; design only.",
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
                "summary": _rel(summary_path),
                "next_step": "59V",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
