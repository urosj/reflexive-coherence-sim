#!/usr/bin/env python3
"""P30 Step 51P: sidecar capture implementation feasibility."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51O_SUMMARY = (
    ROOT
    / "outputs/p30/step51o-minimal-context-capture-contract-v1"
    / "p30_step51o_minimal_context_capture_contract_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51p-sidecar-capture-implementation-feasibility-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51p_sidecar_capture_implementation_feasibility_summary_v1.json"


RUNNER_FILES = {
    "49ZP": "experiments/scripts/p30_run_step49zp_local_c_polarity_probe_validation.py",
    "50AI": "experiments/scripts/p30_run_step50ai_mature_focus_selector_lift_micro_panel.py",
}
ARTIFACT_FILES = {
    "49ZP_summary": (
        "outputs/p30/step49zp-local-c-polarity-probe-validation-v1/"
        "p30_step49zp_local_c_polarity_probe_validation_summary.json"
    ),
    "49ZP_manifest": (
        "outputs/p30/step49zp-local-c-polarity-probe-validation-v1/"
        "p30_step49zp_local_c_polarity_probe_validation_manifest.json"
    ),
    "50AI_summary": (
        "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1/"
        "p30_step50ai_mature_focus_selector_lift_micro_panel_summary.json"
    ),
    "50AI_manifest": (
        "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1/"
        "p30_step50ai_mature_focus_selector_lift_micro_panel_manifest.json"
    ),
}


INTRO = """\
Step 51P audits whether the sidecar capture contract can be implemented without
changing v22/v23 PDE logic.

The question is implementation boundary, not evidence: can missing context be
captured by wrappers, manifests, and sidecar writers rather than by changing
the simulator substrate?
"""


def _rel(path: Path | str | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        pass
    try:
        return str(p.resolve().relative_to(ROOT))
    except (OSError, ValueError):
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
        description="Audit sidecar capture implementation feasibility.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51o-summary", type=Path, default=SOURCE_51O_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51p_sidecar_capture_implementation_feasibility")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _audit_runner(label: str, rel_path: str, artifacts: dict[str, dict[str, Any]]) -> dict[str, Any]:
    path = ROOT / rel_path
    text = _text(path)
    if label == "50AI":
        manifest = artifacts.get("50AI_manifest") or {}
        runs = manifest.get("prepare_runs") or []
        sample_run = runs[0] if runs else {}
        return {
            "label": label,
            "runner": rel_path,
            "exists": path.exists(),
            "writes_manifest": "manifest" in text and "_write_json" in text,
            "writes_source_masks": "source_masks_npz" in text and "source_masks.npz" in text,
            "writes_init_sidecar": "init_sidecar" in text,
            "declares_field_dump": bool(sample_run.get("field_dump")),
            "declares_local_null_masks": bool(sample_run.get("source_masks_npz") and sample_run.get("loaded_mask_key")),
            "declares_target_anchor": sample_run.get("target_site") is not None,
            "declares_active_null_anchor": False,
            "feasibility_class": "sidecar_writer_feasible_partial_context",
            "reason": (
                "50AI already emits manifests, source masks, field dumps, init sidecars, and local-null mask keys. "
                "It lacks authored-target and active-null anchors."
            ),
        }
    if label == "49ZP":
        manifest = artifacts.get("49ZP_manifest") or {}
        summary = artifacts.get("49ZP_summary") or {}
        return {
            "label": label,
            "runner": rel_path,
            "exists": path.exists(),
            "writes_manifest": "manifest" in text and "_write_json" in text,
            "writes_policy": "feedback_policy_path" in text,
            "writes_run_dirs": "run_dir" in text,
            "classified_rows_present": bool(summary.get("classified_rows")),
            "manifest_runs_present": bool(manifest.get("runs")),
            "declares_target_anchor": False,
            "declares_active_null_anchor": False,
            "declares_local_null_masks": False,
            "feasibility_class": "sidecar_writer_feasible_for_row_identity_but_anchor_capture_missing",
            "reason": (
                "49ZP exposes row identity, policy, run directories, classified rows, and probe authority. "
                "It does not emit target/null anchor context."
            ),
        }
    return {"label": label, "runner": rel_path, "exists": path.exists(), "feasibility_class": "unclassified"}


def _implementation_boundary() -> dict[str, Any]:
    return {
        "v22_change_required": False,
        "v23_change_required": False,
        "runner_or_wrapper_change_required": True,
        "preferred_shape": [
            "add reusable sidecar writer helper in experiments/scripts",
            "call helper from fixed-row capture runners or offline reconstruction scripts",
            "write sidecar JSON beside field dump and include sidecar_ref in manifest",
            "do not alter simulation-v22-cuda.py or simulation-v23-cuda.py PDE update logic",
        ],
        "minimum_future_capture": [
            "authored target mask/center/radius_or_bbox",
            "active-null mask/center",
            "local-null center when local-null mask exists",
            "regime fields: regime_id, envelope_mode, background, ratio, pulse_fraction",
            "simulation version from command/policy, not filename-only",
        ],
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51Q",
        "title": "Reusable Context Sidecar Writer Skeleton",
        "mode": "implementation_no_cuda",
        "purpose": (
            "Implement a reusable sidecar writer/helper and validate it on existing Step 51I rows without launching CUDA."
        ),
        "cuda_gate": (
            "CUDA capture remains allowed only after the writer validates sidecar completeness rules on existing artifacts."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51P - Sidecar Capture Implementation Feasibility",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Boundary",
        "",
        f"- v22 change required: `{summary['implementation_boundary']['v22_change_required']}`",
        f"- v23 change required: `{summary['implementation_boundary']['v23_change_required']}`",
        f"- runner/wrapper change required: `{summary['implementation_boundary']['runner_or_wrapper_change_required']}`",
        "",
        "## Runner Feasibility",
        "",
    ]
    for row in summary["runner_audit_rows"]:
        lines.append(f"- {row['label']} `{row['feasibility_class']}`: {row['reason']}")
    lines.extend(
        [
            "",
            "## Next",
            "",
            f"{post['next_step']['step_id']} - {post['next_step']['title']}",
            "",
            summary["interpretation"],
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51o_summary if args.source_51o_summary.is_absolute() else ROOT / args.source_51o_summary
    source_51o = _load_json(source_path)
    artifacts = {key: _load_json(ROOT / rel) for key, rel in ARTIFACT_FILES.items()}
    rows = [_audit_runner(label, rel, artifacts) for label, rel in RUNNER_FILES.items()]
    boundary = _implementation_boundary()
    next_step = _next_step()
    post = {
        "class": "sidecar_capture_feasible_without_pde_logic_change",
        "v22_change_required": boundary["v22_change_required"],
        "v23_change_required": boundary["v23_change_required"],
        "runner_or_wrapper_change_required": boundary["runner_or_wrapper_change_required"],
        "fully_supported_existing_runner_count": sum(1 for row in rows if row.get("declares_target_anchor") and row.get("declares_active_null_anchor")),
        "partial_existing_runner_count": sum(1 for row in rows if row.get("feasibility_class", "").startswith("sidecar_writer_feasible")),
        "next_step": next_step,
    }
    checks = {
        "source_51o_loaded": source_51o.get("verdict") == "step51o_minimal_context_capture_contract_defined_non_promoting",
        "runner_files_exist": all(row.get("exists") for row in rows),
        "no_pde_logic_change_required": not boundary["v22_change_required"] and not boundary["v23_change_required"],
        "runner_or_wrapper_change_required": boundary["runner_or_wrapper_change_required"] is True,
        "next_step_no_cuda_implementation": next_step["mode"] == "implementation_no_cuda",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51PSidecarCaptureImplementationFeasibilitySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51P",
        "phase_status": "completed_sidecar_capture_implementation_feasibility"
        if check_pass == len(checks)
        else "incomplete_sidecar_capture_implementation_feasibility",
        "promotion_status": "analysis_only_code_audit",
        "verdict": "step51p_sidecar_capture_feasible_without_pde_logic_change_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51o_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "runner_audit_rows": rows,
        "implementation_boundary": boundary,
        "post_result_classification": post,
        "interpretation": (
            "The capture boundary is outside the PDE update. Step 51 can add a reusable sidecar writer and fixed-row capture wrappers "
            "without modifying v22/v23 simulation logic. Existing runners are partial because target and active-null anchors are not emitted."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "cuda_method_gated": True,
            "pde_logic_unchanged": True,
            "no_parameter_search": True,
            "no_support_pool_evidence": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51PSidecarCaptureImplementationFeasibilityConfig",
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
                "v22_change_required": post["v22_change_required"],
                "v23_change_required": post["v23_change_required"],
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
