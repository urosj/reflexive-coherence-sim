#!/usr/bin/env python3
"""P30 Step 59V: bounded CUDA reproduction gate for CM4 on-time edges."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step59r_cm4_edge_trajectory_timing_audit import _row_windows, _threshold_from_58j  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59v-cm4-on-time-edge-reproduction-gate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59v_cm4_on_time_edge_reproduction_gate_summary_v1.json"
SOURCE_58J = (
    ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json"
)
SOURCE_59U = (
    ROOT
    / "outputs/p30/step59u-cm4-edge-preservation-test-design-v1"
    / "p30_step59u_cm4_edge_preservation_test_design_summary.json"
)


INTRO = """\
Step 59V is the bounded CUDA gate defined by 59U.

It does not add a missing ingredient and does not tune the relation. It reruns
the declared baseline row families and immediately classifies whether CM4
reference rows reproduce the on-time counterbalanced relation at step85 while
late-relation controls remain off-time.
"""


COMPONENTS = {
    "53f": {
        "script": "p30_run_step53f_fixed_role_taxonomy_replication.py",
        "seeds": [2741, 2742],
        "stem": "p30_step59v_component_53f_fixed_role_taxonomy_replication",
    },
    "53j": {
        "script": "p30_run_step53j_fixed_context_role_availability_gate.py",
        "seeds": [2745],
        "stem": "p30_step59v_component_53j_fixed_context_role_availability_gate",
    },
    "53p": {
        "script": "p30_run_step53p_pre_domain_near_carrier_availability_gate.py",
        "seeds": [2746, 2748],
        "stem": "p30_step59v_component_53p_pre_domain_near_carrier_availability_gate",
    },
    "54f": {
        "script": "p30_run_step54f_early_route_availability_gate.py",
        "seeds": [2749],
        "stem": "p30_step59v_component_54f_early_route_availability_gate",
    },
    "54s": {
        "script": "p30_run_step54s_inner_near_capture_availability_gate.py",
        "seeds": [2753],
        "stem": "p30_step59v_component_54s_inner_near_capture_availability_gate",
    },
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 59V CM4 on-time edge reproduction gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59u", type=Path, default=SOURCE_59U)
    parser.add_argument("--source-58j", type=Path, default=SOURCE_58J)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59v_cm4_on_time_edge_reproduction_gate")
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--mass-floor-threshold", type=float, default=6.0)
    parser.add_argument("--edge-margin-threshold", type=float, default=-1.0e-8)
    parser.add_argument("--gate-step", type=int, default=85)
    parser.add_argument("--window-end-step", type=int, default=100)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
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


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _component_for_row(row_id: str) -> str:
    if row_id.startswith("53f_"):
        return "53f"
    if row_id.startswith("53j_"):
        return "53j"
    if row_id.startswith("53p_"):
        return "53p"
    if row_id.startswith("54f_"):
        return "54f"
    if row_id.startswith("54s_"):
        return "54s"
    raise ValueError(f"Cannot map row id to component runner: {row_id}")


def _run_component(
    component: str,
    spec: dict[str, Any],
    *,
    args: argparse.Namespace,
    out_root: Path,
) -> dict[str, Any]:
    component_root = out_root / "component_runs" / component
    summary_config = out_root / "component_configs" / f"{component}_summary.json"
    workers = max(1, min(int(args.max_workers), len(spec["seeds"])))
    devices = list(args.cuda_devices[: max(1, min(len(args.cuda_devices), len(spec["seeds"])))])
    command = [
        sys.executable,
        str(SCRIPT_DIR / spec["script"]),
        "--out-root",
        str(component_root),
        "--summary-config",
        str(summary_config),
        "--artifact-stem",
        str(spec["stem"]),
        "--steps",
        str(int(args.steps)),
        "--seeds",
        *[str(seed) for seed in spec["seeds"]],
        "--cuda-devices",
        *devices,
        "--max-workers",
        str(workers),
        "--field-interval",
        str(int(args.field_interval)),
        "--field-downsample",
        str(int(args.field_downsample)),
        "--prepare-field-interval",
        str(int(args.prepare_field_interval)),
        "--prepare-field-downsample",
        str(int(args.prepare_field_downsample)),
    ]
    if args.allow_overwrite:
        command.append("--allow-overwrite")
    if args.dry_run:
        command.append("--dry-run")
    if args.analyze_only:
        command.append("--analyze-only")
    completed = subprocess.run(command, cwd=ROOT, check=False)
    summary_path = component_root / f"{spec['stem']}_summary.json"
    return {
        "component": component,
        "command": command,
        "summary_path": _rel(summary_path),
        "summary_config": _rel(summary_config),
        "returncode": int(completed.returncode),
    }


def _index_prepare_runs(component_summaries: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for component, summary in component_summaries.items():
        for run in summary.get("prepare_runs") or []:
            if run.get("row_id"):
                out[str(run["row_id"])] = {**run, "component": component}
    return out


def _artifact_exists(path_value: Any) -> bool:
    if not path_value:
        return False
    return _repo(str(path_value)).exists()


def _component_artifact_rows(
    component_summaries: dict[str, dict[str, Any]],
    runs_by_id: dict[str, dict[str, Any]],
    test_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Classify component completion by produced row artifacts, not legacy verdicts."""

    rows: list[dict[str, Any]] = []
    components = sorted({_component_for_row(str(row["row_id"])) for row in test_rows})
    for component in components:
        expected_row_ids = [
            str(row["row_id"]) for row in test_rows if _component_for_row(str(row["row_id"])) == component
        ]
        row_artifacts = []
        for row_id in expected_row_ids:
            run = runs_by_id.get(row_id) or {}
            row_artifacts.append(
                {
                    "row_id": row_id,
                    "status": run.get("status"),
                    "field_dump": run.get("field_dump"),
                    "field_dump_exists": _artifact_exists(run.get("field_dump")),
                    "hook_stream": run.get("hook_stream") or run.get("telemetry_path"),
                    "hook_stream_exists": _artifact_exists(run.get("hook_stream") or run.get("telemetry_path")),
                    "row_artifact_complete": bool(
                        run.get("status") == "pass" and _artifact_exists(run.get("field_dump"))
                    ),
                }
            )
        rows.append(
            {
                "component": component,
                "summary_loaded": component in component_summaries,
                "expected_row_ids": expected_row_ids,
                "row_artifacts": row_artifacts,
                "component_artifacts_complete": bool(
                    component in component_summaries
                    and row_artifacts
                    and all(row["row_artifact_complete"] for row in row_artifacts)
                ),
            }
        )
    return rows


def _classify_run(
    run: dict[str, Any],
    test_row: dict[str, Any],
    *,
    args: argparse.Namespace,
    turning_threshold: float,
) -> dict[str, Any]:
    windows = _row_windows(
        run,
        background=float(args.background),
        inner_radius=int(args.inner_radius),
        mass_floor_threshold=float(args.mass_floor_threshold),
        edge_margin_threshold=float(args.edge_margin_threshold),
        turning_threshold=turning_threshold,
        start_step=int(args.gate_step),
        end_step=int(args.window_end_step),
        stride=5,
    )
    relation_steps = [int(row["step"]) for row in windows if row["relation_pass"]]
    gate_row = next((row for row in windows if int(row["step"]) == int(args.gate_step)), None)
    relation_at_gate = bool(gate_row and gate_row["relation_pass"])
    role = str(test_row.get("role"))
    if role == "cm4_reference" and relation_at_gate:
        gate_class = "cm4_on_time_reproduced"
    elif role == "cm4_reference":
        gate_class = "cm4_on_time_not_reproduced"
    elif role == "late_relation_control" and relation_at_gate:
        gate_class = "control_reclassified_on_time_relation"
    elif role == "late_relation_control" and relation_steps:
        gate_class = "late_control_remains_late_relation"
    else:
        gate_class = "control_relation_absent"
    return {
        "row_id": run.get("row_id"),
        "component": run.get("component"),
        "seed": run.get("seed"),
        "role": role,
        "expected_gate_class": test_row.get("expected_gate_class"),
        "run_status": run.get("status"),
        "field_dump": run.get("field_dump"),
        "relation_steps": relation_steps,
        "relation_at_gate": relation_at_gate,
        "gate_step": int(args.gate_step),
        "gate_class": gate_class,
        "gate_window": gate_row,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59u = _load_json(args.source_59u)
    source_58j = _load_json(args.source_58j)
    p59u = _post(source_59u)
    p58j = _post(source_58j)
    test_rows = p59u.get("test_rows") or []
    needed_components = sorted({_component_for_row(str(row["row_id"])) for row in test_rows})

    component_runs = []
    if not args.analyze_only:
        for component in needed_components:
            component_runs.append(_run_component(component, COMPONENTS[component], args=args, out_root=out_root))
    else:
        for component in needed_components:
            spec = COMPONENTS[component]
            summary_path = out_root / "component_runs" / component / f"{spec['stem']}_summary.json"
            component_runs.append(
                {
                    "component": component,
                    "command": None,
                    "summary_path": _rel(summary_path),
                    "summary_config": _rel(out_root / "component_configs" / f"{component}_summary.json"),
                    "returncode": 0 if summary_path.exists() else 1,
                }
            )
    component_summaries = {}
    for item in component_runs:
        summary_path = ROOT / item["summary_path"]
        if summary_path.exists():
            component_summaries[str(item["component"])] = _load_json(summary_path)

    runs_by_id = _index_prepare_runs(component_summaries)
    turning_threshold = _threshold_from_58j(p58j)
    gate_rows = [
        _classify_run(runs_by_id[str(row["row_id"])], row, args=args, turning_threshold=turning_threshold)
        for row in test_rows
        if str(row["row_id"]) in runs_by_id and runs_by_id[str(row["row_id"])].get("status") == "pass"
    ]
    missing_rows = [str(row["row_id"]) for row in test_rows if str(row["row_id"]) not in runs_by_id]
    failed_run_rows = [
        str(row["row_id"])
        for row in test_rows
        if str(row["row_id"]) in runs_by_id and runs_by_id[str(row["row_id"])].get("status") != "pass"
    ]
    cm4_rows = [row for row in gate_rows if row["role"] == "cm4_reference"]
    control_rows = [row for row in gate_rows if row["role"] == "late_relation_control"]
    cm4_reproduced = [row for row in cm4_rows if row["gate_class"] == "cm4_on_time_reproduced"]
    control_on_time = [row for row in control_rows if row["gate_class"] == "control_reclassified_on_time_relation"]
    controls_off_time = [row for row in control_rows if row["gate_class"] != "control_reclassified_on_time_relation"]
    component_artifact_rows = _component_artifact_rows(component_summaries, runs_by_id, test_rows)
    failed_components = [row for row in component_artifact_rows if not row["component_artifacts_complete"]]
    if len(cm4_reproduced) == len(cm4_rows) == 3 and not control_on_time and len(controls_off_time) == len(control_rows) == 4:
        overall_class = "cm4_on_time_edge_reproduced_with_controls_off_time"
        verdict = "step59v_cm4_on_time_edge_reproduced_with_controls_off_time_non_promoting"
    elif cm4_reproduced and control_on_time:
        overall_class = "cm4_on_time_relation_generalized_to_controls"
        verdict = "step59v_cm4_on_time_relation_generalized_to_controls_non_promoting"
    elif len(cm4_reproduced) < 3:
        overall_class = "cm4_on_time_edge_not_reproduced_fragile"
        verdict = "step59v_cm4_on_time_edge_not_reproduced_fragile_non_promoting"
    else:
        overall_class = "cm4_on_time_edge_reproduction_unresolved"
        verdict = "step59v_cm4_on_time_edge_reproduction_unresolved_non_promoting"

    checks = {
        "source_59u_expected_class": p59u.get("overall_class") == "cm4_on_time_edge_preservation_cuda_gate_defined",
        "component_runs_complete": not failed_components,
        "all_test_rows_loaded": not missing_rows,
        "all_loaded_runs_passed": not failed_run_rows,
        "gate_rows_classified": len(gate_rows) == len(test_rows),
        "no_additive_repair": True,
        "cuda_or_analyze_only_gate": True,
    }
    result = {
        "schema_name": "P30Step59VCM4OnTimeEdgeReproductionGateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_bounded_cuda_then_classifier" if not args.dry_run else "dry_run",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "turning_threshold": turning_threshold,
            "component_runs": component_runs,
            "component_artifact_rows": component_artifact_rows,
            "component_returncodes_advisory": (
                "Legacy component scripts may exit nonzero when their own historical gate is incomplete. "
                "59V judges component completion by row pass status plus field artifacts."
            ),
            "gate_rows": gate_rows,
            "cm4_reproduced_count": len(cm4_reproduced),
            "cm4_reference_count": len(cm4_rows),
            "control_on_time_count": len(control_on_time),
            "control_off_time_count": len(controls_off_time),
            "missing_rows": missing_rows,
            "failed_run_rows": failed_run_rows,
            "interpretation": (
                "59V is a reproduction/preservation gate only. It tests whether the on-time CM4 relation "
                "is stable under rerun before any repair or generator intervention is allowed."
            ),
            "next_step": {
                "step_id": "59W",
                "title": "CM4 On-Time Edge Reproduction Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Interpret 59V as either reproducible CM4 edge evidence, generalized control availability, "
                    "or fragile/non-reproduced timing relation before any perturbation design."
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
            "source_59u": _rel(args.source_59u),
            "source_58j": _rel(args.source_58j),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    gate_rows_path = out_root / f"{args.artifact_stem}_gate_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(gate_rows_path, gate_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59V - CM4 On-Time Edge Reproduction Gate",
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
                f"- CM4 reproduced: {len(cm4_reproduced)} / {len(cm4_rows)}",
                f"- Controls on-time: {len(control_on_time)} / {len(control_rows)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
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
                "next_step": "59W",
            },
            indent=2,
            sort_keys=True,
        )
    )
    if args.dry_run:
        return 0
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
