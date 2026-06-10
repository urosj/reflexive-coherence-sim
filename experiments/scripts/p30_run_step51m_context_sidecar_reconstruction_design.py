#!/usr/bin/env python3
"""P30 Step 51M: context sidecar reconstruction design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51L_SUMMARY = (
    ROOT
    / "outputs/p30/step51l-context-metadata-availability-audit-v1"
    / "p30_step51l_context_metadata_availability_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51m-context-sidecar-reconstruction-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51m_context_sidecar_reconstruction_design_summary_v1.json"


INTRO = """\
Step 51M defines the normalized context sidecar required before contextual
carrier support-object extraction can run.

The sidecar is not evidence. It is an evidence-admissibility object: it states
which target/null/load/time fields are known, reconstructed, inferred, missing,
or future-capture-only.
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
        description="Define the P30 Step 51 context sidecar reconstruction design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51l-summary", type=Path, default=SOURCE_51L_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51m_context_sidecar_reconstruction_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _sidecar_schema() -> dict[str, Any]:
    return {
        "schema_name": "P30ContextualCarrierSupportObjectSidecar",
        "schema_version": "1.0.0",
        "required_sections": [
            "row_identity",
            "regime_context",
            "surface_context",
            "anchor_context",
            "null_context",
            "reconstruction_authority",
            "missing_fields",
        ],
        "row_identity": [
            "row_id",
            "source_artifact",
            "role",
            "seed",
            "load_id",
            "load_family",
            "prepare_step_or_surface_time",
            "field_npz",
        ],
        "regime_context": [
            "paper_step",
            "simulation_version",
            "policy_ids",
            "envelope_regime",
            "background_regime",
            "resolution",
        ],
        "surface_context": [
            "surface_key",
            "surface_frame",
            "checkpoint_ref",
            "source_landscape_ref",
            "telemetry_ref",
        ],
        "anchor_context": [
            "authored_target_mask_ref",
            "authored_target_center_xy",
            "authored_target_radius_or_bbox",
            "target_reconstruction_method",
        ],
        "null_context": [
            "active_null_mask_refs",
            "active_null_centers_xy",
            "local_null_mask_refs",
            "local_null_centers_xy",
            "null_reconstruction_method",
        ],
        "reconstruction_authority_values": [
            "declared_in_artifact",
            "reconstructed_from_summary",
            "reconstructed_from_policy",
            "reconstructed_from_filename_only_non_admissible",
            "missing_future_capture_required",
        ],
    }


def _admissibility_rules() -> list[dict[str, str]]:
    return [
        {
            "rule": "filename_only_is_non_admissible",
            "meaning": "A load or role parsed only from a filename can help discovery but cannot authorize contextual support-pool evidence.",
        },
        {
            "rule": "anchor_absence_blocks_contextual_extraction",
            "meaning": "If target/null anchors are missing, the extractor may produce unanchored fragments only.",
        },
        {
            "rule": "missing_fields_are_first_class",
            "meaning": "Missing metadata must be written explicitly instead of silently inferred.",
        },
        {
            "rule": "future_capture_is_not_failure",
            "meaning": "If old artifacts lack anchors, the next valid move is a minimal metadata/dump capture, not proxy tuning.",
        },
    ]


def _field_status_classes() -> list[str]:
    return [
        "declared_available",
        "reconstructable_from_summary",
        "reconstructable_from_policy",
        "filename_only_non_admissible",
        "missing_future_capture_required",
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51N",
        "title": "Context Sidecar Reconstruction Dry Run",
        "mode": "analysis_only_existing_artifacts",
        "purpose": (
            "Attempt to build sidecars for the Step 51I sampled rows and classify each required field by reconstruction authority."
        ),
        "cuda_gate": (
            "CUDA is method-gated; only after 51N decides which fields are future-capture-only can a minimal metadata capture be designed."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 51M - Context Sidecar Reconstruction Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Required Sections",
        "",
    ]
    for section in summary["sidecar_schema"]["required_sections"]:
        lines.append(f"- `{section}`")
    lines.extend(
        [
            "",
            "## Next",
            "",
            f"{summary['post_result_classification']['next_step']['step_id']} - {summary['post_result_classification']['next_step']['title']}",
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

    source_path = args.source_51l_summary if args.source_51l_summary.is_absolute() else ROOT / args.source_51l_summary
    source = _load_json(source_path)
    schema = _sidecar_schema()
    rules = _admissibility_rules()
    status_classes = _field_status_classes()
    next_step = _next_step()
    post = {
        "class": "context_sidecar_reconstruction_design_defined",
        "sidecar_is_evidence_admissibility_object": True,
        "contextual_extractor_allowed_next": False,
        "next_step": next_step,
    }
    checks = {
        "source_51l_loaded": source.get("verdict") == "step51l_context_metadata_partially_available_not_normalized_non_promoting",
        "schema_has_anchor_and_null_context": {"anchor_context", "null_context"}.issubset(set(schema["required_sections"])),
        "filename_only_demoted": any(rule["rule"] == "filename_only_is_non_admissible" for rule in rules),
        "future_capture_status_defined": "missing_future_capture_required" in status_classes,
        "next_step_cuda_method_gated": "method-gated" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51MContextSidecarReconstructionDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51M",
        "phase_status": "completed_context_sidecar_reconstruction_design"
        if check_pass == len(checks)
        else "incomplete_context_sidecar_reconstruction_design",
        "promotion_status": "analysis_only_sidecar_design",
        "verdict": "step51m_context_sidecar_reconstruction_design_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51l_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "sidecar_schema": schema,
        "admissibility_rules": rules,
        "field_status_classes": status_classes,
        "post_result_classification": post,
        "interpretation": (
            "Step 51M turns the current blocker into a reusable artifact contract. Contextual support-pool extraction should not run until "
            "sampled rows have sidecars that say which anchors are declared, reconstructed, non-admissible, or missing."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "cuda_method_gated": True,
            "sidecar_design_only": True,
            "contextual_extractor_not_run": True,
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
            "schema_name": "P30Step51MContextSidecarReconstructionDesignConfig",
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
                "contextual_extractor_allowed_next": post["contextual_extractor_allowed_next"],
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
