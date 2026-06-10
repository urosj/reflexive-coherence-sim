#!/usr/bin/env python3
"""P30 Step 51O: minimal context capture contract."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51N_SUMMARY = (
    ROOT
    / "outputs/p30/step51n-context-sidecar-reconstruction-dry-run-v1"
    / "p30_step51n_context_sidecar_reconstruction_dry_run_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51o-minimal-context-capture-contract-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51o_minimal_context_capture_contract_summary_v1.json"


INTRO = """\
Step 51O defines the minimal context capture contract implied by Step 51N.

This is where CUDA becomes allowed again in principle, but only as a fixed-row
metadata/dump capture. It is not allowed to vary geometry, tune thresholds, or
search for a better outcome inside this contract.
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
        description="Define the Step 51 minimal context capture contract.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51n-summary", type=Path, default=SOURCE_51N_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51o_minimal_context_capture_contract")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _capture_contract(source_51n: dict[str, Any]) -> dict[str, Any]:
    post = source_51n.get("post_result_classification") or {}
    return {
        "contract_id": "p30_step51o_minimal_context_capture_contract_v1",
        "contract_class": "fixed_row_metadata_capture_not_parameter_search",
        "input_basis": {
            "source_step": "51N",
            "sidecar_count": post.get("sidecar_count"),
            "target_anchor_missing_rows": post.get("target_anchor_missing_rows"),
            "active_null_anchor_missing_rows": post.get("active_null_anchor_missing_rows"),
            "local_null_available_rows": post.get("local_null_available_rows"),
        },
        "allowed_cuda_use": [
            "rerun or stage fixed rows only when missing sidecar fields cannot be reconstructed",
            "capture C field, telemetry reference, checkpoint reference, and normalized context sidecar",
            "capture authored-target anchors, active-null anchors, local-null anchors, and source-landscape references",
            "preserve declared regime, seed, load family, and policy ids",
        ],
        "disallowed_cuda_use": [
            "vary geometry parameters",
            "sweep thresholds",
            "select a new near-pass row",
            "change intervention strength to improve an outcome",
            "promote support-pool evidence before sidecar completeness is verified",
        ],
        "required_capture_fields": [
            "authored_target_mask_ref",
            "authored_target_center_xy",
            "authored_target_radius_or_bbox",
            "active_null_mask_refs",
            "active_null_centers_xy",
            "local_null_mask_refs",
            "local_null_centers_xy",
            "source_landscape_ref",
            "simulation_version_from_command_or_policy",
            "regime_id",
            "envelope_mode",
            "background",
            "ratio",
            "pulse_fraction",
        ],
        "preferred_implementation": (
            "sidecar-emitting wrapper around existing runners or offline reconstruction from runner manifests; no v22/v23 PDE logic change required"
        ),
    }


def _admissibility_ladder() -> list[dict[str, str]]:
    return [
        {
            "rung": "C0",
            "class": "sidecar_reconstruction_incomplete",
            "meaning": "Existing rows cannot authorize contextual extraction.",
        },
        {
            "rung": "C1",
            "class": "sidecar_capture_contract_defined",
            "meaning": "Missing fields and allowed capture mode are declared.",
        },
        {
            "rung": "C2",
            "class": "sidecar_capture_complete",
            "meaning": "Fixed rows have complete context sidecars.",
        },
        {
            "rung": "C3",
            "class": "contextual_extractor_admissible",
            "meaning": "The contextual carrier detector may run on fixed rows.",
        },
        {
            "rung": "C4",
            "class": "a2_contextual_support_pool_candidate",
            "meaning": "The contextual detector finds at least two spatially distinct support objects under declared context.",
        },
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51P",
        "title": "Sidecar Capture Implementation Feasibility",
        "mode": "analysis_only_code_audit",
        "purpose": (
            "Check whether a sidecar-emitting wrapper can be implemented around existing runners without changing v22/v23 PDE logic."
        ),
        "cuda_gate": (
            "CUDA capture is allowed only after 51P confirms the sidecar writer and fixed-row contract."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51O - Minimal Context Capture Contract",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Contract Class",
        "",
        f"`{summary['capture_contract']['contract_class']}`",
        "",
        "## Disallowed CUDA Use",
        "",
    ]
    for item in summary["capture_contract"]["disallowed_cuda_use"]:
        lines.append(f"- {item}")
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

    source_path = args.source_51n_summary if args.source_51n_summary.is_absolute() else ROOT / args.source_51n_summary
    source_51n = _load_json(source_path)
    contract = _capture_contract(source_51n)
    ladder = _admissibility_ladder()
    next_step = _next_step()
    post = {
        "class": "minimal_context_capture_contract_defined",
        "cuda_allowed_for_capture": True,
        "cuda_allowed_for_parameter_search": False,
        "preferred_implementation": contract["preferred_implementation"],
        "current_rung": "C1_sidecar_capture_contract_defined",
        "next_step": next_step,
    }
    checks = {
        "source_51n_loaded": source_51n.get("verdict") == "step51n_context_sidecar_reconstruction_partial_future_capture_required_non_promoting",
        "contract_names_missing_anchor_fields": "authored_target_mask_ref" in contract["required_capture_fields"]
        and "active_null_mask_refs" in contract["required_capture_fields"],
        "cuda_capture_allowed": post["cuda_allowed_for_capture"] is True,
        "cuda_parameter_search_disallowed": post["cuda_allowed_for_parameter_search"] is False,
        "next_step_code_audit_before_capture": next_step["mode"] == "analysis_only_code_audit",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51OMinimalContextCaptureContractSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51O",
        "phase_status": "completed_minimal_context_capture_contract"
        if check_pass == len(checks)
        else "incomplete_minimal_context_capture_contract",
        "promotion_status": "analysis_only_capture_contract",
        "verdict": "step51o_minimal_context_capture_contract_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51n_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "capture_contract": contract,
        "admissibility_ladder": ladder,
        "post_result_classification": post,
        "interpretation": (
            "Step 51O makes CUDA admissible again, but only as fixed-row context capture. This preserves the Step 51 method: "
            "use CUDA to supply missing evidence fields, not to drift into parameter search."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "cuda_method_gated": True,
            "cuda_capture_allowed_after_feasibility": True,
            "no_parameter_search": True,
            "no_a2_support_pool_evidence": True,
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
            "schema_name": "P30Step51OMinimalContextCaptureContractConfig",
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
                "cuda_allowed_for_capture": post["cuda_allowed_for_capture"],
                "cuda_allowed_for_parameter_search": post["cuda_allowed_for_parameter_search"],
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
