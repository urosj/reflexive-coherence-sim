#!/usr/bin/env python3
"""P30 Step 51N: context sidecar reconstruction dry run."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51M_SUMMARY = (
    ROOT
    / "outputs/p30/step51m-context-sidecar-reconstruction-design-v1"
    / "p30_step51m_context_sidecar_reconstruction_design_summary.json"
)
SOURCE_51I_SUMMARY = (
    ROOT
    / "outputs/p30/step51i-locked-support-object-extractor-dry-run-v1"
    / "p30_step51i_locked_support_object_extractor_dry_run_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51n-context-sidecar-reconstruction-dry-run-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51n_context_sidecar_reconstruction_dry_run_summary_v1.json"


SUMMARY_BY_ARTIFACT = {
    "outputs/p30/step49zp-local-c-polarity-probe-validation-v1": (
        "outputs/p30/step49zp-local-c-polarity-probe-validation-v1/"
        "p30_step49zp_local_c_polarity_probe_validation_summary.json"
    ),
    "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1": (
        "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1/"
        "p30_step50ai_mature_focus_selector_lift_micro_panel_summary.json"
    ),
}
MANIFEST_BY_ARTIFACT = {
    "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1": (
        "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1/"
        "p30_step50ai_mature_focus_selector_lift_micro_panel_manifest.json"
    ),
}


INTRO = """\
Step 51N attempts to build normalized context sidecars for the Step 51I sampled
rows.

This is a reconstruction dry run. It does not run the contextual extractor and
does not promote support-pool evidence. Its output says which fields are
declared, reconstructable, filename-only non-admissible, or future-capture-only.
"""


AUTH_DECLARED = "declared_in_artifact"
AUTH_SUMMARY = "reconstructed_from_summary"
AUTH_POLICY = "reconstructed_from_policy"
AUTH_FILENAME = "reconstructed_from_filename_only_non_admissible"
AUTH_MISSING = "missing_future_capture_required"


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


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build sidecar reconstruction dry-run rows for Step 51I sampled field dumps.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51m-summary", type=Path, default=SOURCE_51M_SUMMARY)
    parser.add_argument("--source-51i-summary", type=Path, default=SOURCE_51I_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51n_context_sidecar_reconstruction_dry_run")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _status(value: Any, authority: str, note: str = "") -> dict[str, Any]:
    return {"value": value, "authority": authority, "note": note}


def _field_steps(field_npz: Path) -> list[int]:
    try:
        with np.load(field_npz) as data:
            key = "post_core_pre_closure__C_field__steps"
            if key in data:
                return [int(v) for v in np.asarray(data[key]).reshape(-1)]
    except (OSError, ValueError):
        return []
    return []


def _field_shape(field_npz: Path) -> list[int] | None:
    try:
        with np.load(field_npz) as data:
            key = "post_core_pre_closure__C_field"
            if key in data:
                arr = data[key]
                return list(arr.shape[-2:])
    except (OSError, ValueError):
        return None
    return None


def _run_dir_from_field(field_npz: str) -> str:
    path = Path(field_npz)
    if path.parent.name == "telemetry":
        return str(path.parent.parent)
    return str(path.parent)


def _row_id_from_field(field_npz: str) -> str:
    return Path(_run_dir_from_field(field_npz)).name


def _load_id_from_text(text: str) -> str | None:
    for pattern in (r"(49R_y\d+_northcap\d+)", r"(50AI_core\d+_ring\d+_s\d+)"):
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    return None


def _sim_version_from_text(text: str) -> str | None:
    match = re.search(r"simulation-(v\d+)-cuda", text)
    return match.group(1) if match else None


def _find_49zp_summary_row(summary: dict[str, Any], row_id: str) -> dict[str, Any]:
    for row in summary.get("classified_rows") or []:
        if row.get("row_id") == row_id:
            return row
    return {}


def _find_50ai_manifest_row(manifest: dict[str, Any], field_npz: str) -> dict[str, Any]:
    for row in manifest.get("prepare_runs") or []:
        if row.get("field_dump") == field_npz:
            return row
    return {}


def _policy_ids_for_artifact(artifact_dir: str, manifest_row: dict[str, Any]) -> list[str]:
    policy_ids = []
    if manifest_row:
        for key in ("packet_id",):
            if manifest_row.get(key):
                policy_ids.append(str(manifest_row[key]))
        command = manifest_row.get("command") or []
        for idx, token in enumerate(command):
            if token.endswith("-policy-id") and idx + 1 < len(command):
                policy_ids.append(str(command[idx + 1]))
    policy_dir = ROOT / artifact_dir / "policies"
    if policy_dir.exists():
        policy_ids.extend(path.stem for path in sorted(policy_dir.glob("*.json")))
    return sorted(set(policy_ids))


def _build_sidecar(sample: dict[str, Any], summaries: dict[str, dict[str, Any]], manifests: dict[str, dict[str, Any]]) -> dict[str, Any]:
    artifact_dir = sample["artifact_dir"]
    field_npz = sample["field_npz"]
    field_path = ROOT / field_npz
    row_id = _row_id_from_field(field_npz)
    summary = summaries.get(artifact_dir) or {}
    manifest = manifests.get(artifact_dir) or {}
    row49 = _find_49zp_summary_row(summary, row_id)
    row50 = _find_50ai_manifest_row(manifest, field_npz)
    steps = _field_steps(field_path)
    shape = _field_shape(field_path)
    run_dir = _run_dir_from_field(field_npz)
    telemetry_ref = field_npz.replace(".fields.npz", ".jsonl")
    telemetry_exists = (ROOT / telemetry_ref).exists()

    load_id = row50.get("load_id") or _load_id_from_text(row49.get("candidate_id", "") or row_id)
    seed = row50.get("seed") or row49.get("seed")
    role = row50.get("role") or row50.get("row_role") or row49.get("h6_role") or sample.get("role")
    sim_version = _sim_version_from_text(" ".join(row50.get("command") or [])) if row50 else None
    if not sim_version:
        sim_version = _sim_version_from_text(field_npz)
        sim_authority = AUTH_FILENAME
    else:
        sim_authority = AUTH_DECLARED
    checkpoint_ref = row50.get("checkpoint_npz")
    if not checkpoint_ref:
        checkpoint_matches = sorted((ROOT / run_dir).glob("native_c_checkpoints/**/*.npz"))
        checkpoint_ref = _rel(checkpoint_matches[0]) if checkpoint_matches else None
    source_landscape_ref = row50.get("init_field") or row50.get("source_landscape_ref")
    surface_time = steps[-1] if steps else None

    source_masks_npz = row50.get("source_masks_npz")
    local_null_mask_refs = []
    if source_masks_npz:
        for key in ("loaded_mask_key", "core_mask_key", "shoulder_mask_key"):
            if row50.get(key):
                local_null_mask_refs.append({"npz": source_masks_npz, "key": row50[key]})

    sidecar = {
        "row_identity": {
            "row_id": _status(row_id, AUTH_DECLARED if row50 else AUTH_SUMMARY if row49 else AUTH_FILENAME),
            "source_artifact": _status(artifact_dir, AUTH_DECLARED),
            "role": _status(role, AUTH_DECLARED if row50 else AUTH_SUMMARY if row49 else AUTH_FILENAME),
            "seed": _status(seed, AUTH_DECLARED if row50 else AUTH_SUMMARY if row49 else AUTH_FILENAME),
            "load_id": _status(load_id, AUTH_DECLARED if row50 else AUTH_SUMMARY if load_id and row49 else AUTH_FILENAME if load_id else AUTH_MISSING),
            "load_family": _status(load_id.split("_")[0] if load_id else None, AUTH_DECLARED if row50 and load_id else AUTH_SUMMARY if row49 and load_id else AUTH_MISSING),
            "prepare_step_or_surface_time": _status(surface_time, AUTH_DECLARED if surface_time is not None else AUTH_MISSING),
            "field_npz": _status(field_npz, AUTH_DECLARED),
        },
        "regime_context": {
            "paper_step": _status("49ZP" if "step49zp" in artifact_dir else "50AI" if "step50ai" in artifact_dir else None, AUTH_DECLARED),
            "simulation_version": _status(sim_version, sim_authority if sim_version else AUTH_MISSING),
            "policy_ids": _status(_policy_ids_for_artifact(artifact_dir, row50), AUTH_POLICY if _policy_ids_for_artifact(artifact_dir, row50) else AUTH_MISSING),
            "envelope_regime": _status(row50.get("envelope_mode"), AUTH_DECLARED if row50.get("envelope_mode") else AUTH_MISSING),
            "background_regime": _status(row50.get("background"), AUTH_DECLARED if row50.get("background") is not None else AUTH_MISSING),
            "resolution": _status(shape, AUTH_DECLARED if shape else AUTH_MISSING),
        },
        "surface_context": {
            "surface_key": _status("post_core_pre_closure__C_field", AUTH_DECLARED),
            "surface_frame": _status("last", AUTH_DECLARED),
            "checkpoint_ref": _status(checkpoint_ref, AUTH_DECLARED if checkpoint_ref else AUTH_MISSING),
            "source_landscape_ref": _status(source_landscape_ref, AUTH_DECLARED if source_landscape_ref else AUTH_MISSING),
            "telemetry_ref": _status(telemetry_ref if telemetry_exists else None, AUTH_DECLARED if telemetry_exists else AUTH_MISSING),
        },
        "anchor_context": {
            "authored_target_mask_ref": _status(None, AUTH_MISSING),
            "authored_target_center_xy": _status(None, AUTH_MISSING),
            "authored_target_radius_or_bbox": _status(None, AUTH_MISSING),
            "target_reconstruction_method": _status("not_available_in_existing_sidecar_dry_run", AUTH_MISSING),
        },
        "null_context": {
            "active_null_mask_refs": _status(None, AUTH_MISSING),
            "active_null_centers_xy": _status(None, AUTH_MISSING),
            "local_null_mask_refs": _status(local_null_mask_refs or None, AUTH_DECLARED if local_null_mask_refs else AUTH_MISSING),
            "local_null_centers_xy": _status(None, AUTH_MISSING),
            "null_reconstruction_method": _status("local_null_masks_declared_for_50ai_only" if local_null_mask_refs else "not_available", AUTH_DECLARED if local_null_mask_refs else AUTH_MISSING),
        },
        "reconstruction_authority": {},
        "missing_fields": [],
    }

    for section_name, section in sidecar.items():
        if not isinstance(section, dict) or section_name in {"reconstruction_authority", "missing_fields"}:
            continue
        for field_name, field_payload in section.items():
            authority = field_payload.get("authority")
            key = f"{section_name}.{field_name}"
            sidecar["reconstruction_authority"][key] = authority
            if authority == AUTH_MISSING:
                sidecar["missing_fields"].append(key)

    sidecar["sidecar_class"] = (
        "context_sidecar_partial_future_capture_required"
        if sidecar["missing_fields"]
        else "context_sidecar_complete_for_contextual_extraction"
    )
    sidecar["contextual_extractor_admissible"] = not any(
        field in sidecar["missing_fields"]
        for field in (
            "anchor_context.authored_target_mask_ref",
            "anchor_context.authored_target_center_xy",
            "null_context.active_null_mask_refs",
        )
    )
    return sidecar


def _count_authorities(sidecars: list[dict[str, Any]]) -> dict[str, int]:
    counts = {AUTH_DECLARED: 0, AUTH_SUMMARY: 0, AUTH_POLICY: 0, AUTH_FILENAME: 0, AUTH_MISSING: 0}
    for sidecar in sidecars:
        for authority in sidecar["reconstruction_authority"].values():
            counts[authority] = counts.get(authority, 0) + 1
    return counts


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51O",
        "title": "Minimal Context Capture Contract",
        "mode": "analysis_only_design",
        "purpose": (
            "Define the smallest future capture needed to make contextual support-pool extraction admissible without restarting parameter search."
        ),
        "cuda_gate": (
            "CUDA is allowed only as a minimal metadata/dump capture for declared missing fields, not as a parameter search."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51N - Context Sidecar Reconstruction Dry Run",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Class: `{post['class']}`",
        f"- Sidecars complete: `{post['complete_sidecar_count']}` / `{post['sidecar_count']}`",
        f"- Contextual extractor admissible now: `{post['contextual_extractor_admissible_now']}`",
        "",
        "## Authority Counts",
        "",
    ]
    for key, value in summary["authority_counts"].items():
        lines.append(f"- `{key}`: {value}")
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

    source_51m_path = args.source_51m_summary if args.source_51m_summary.is_absolute() else ROOT / args.source_51m_summary
    source_51i_path = args.source_51i_summary if args.source_51i_summary.is_absolute() else ROOT / args.source_51i_summary
    source_51m = _load_json(source_51m_path)
    source_51i = _load_json(source_51i_path)
    samples = source_51i.get("field_rows") or []
    summaries = {artifact: _load_json(ROOT / rel) for artifact, rel in SUMMARY_BY_ARTIFACT.items()}
    manifests = {artifact: _load_json(ROOT / rel) for artifact, rel in MANIFEST_BY_ARTIFACT.items()}
    sidecars = [_build_sidecar(sample, summaries, manifests) for sample in samples]
    authority_counts = _count_authorities(sidecars)
    complete_count = sum(1 for sidecar in sidecars if not sidecar["missing_fields"])
    admissible_count = sum(1 for sidecar in sidecars if sidecar["contextual_extractor_admissible"])
    target_missing_count = sum(
        1 for sidecar in sidecars if "anchor_context.authored_target_mask_ref" in sidecar["missing_fields"]
    )
    active_null_missing_count = sum(
        1 for sidecar in sidecars if "null_context.active_null_mask_refs" in sidecar["missing_fields"]
    )
    local_null_available_count = sum(
        1
        for sidecar in sidecars
        if sidecar["null_context"]["local_null_mask_refs"]["authority"] == AUTH_DECLARED
    )
    next_step = _next_step()
    post = {
        "class": "context_sidecar_reconstruction_partial_future_capture_required",
        "sidecar_count": len(sidecars),
        "complete_sidecar_count": complete_count,
        "contextual_extractor_admissible_now": admissible_count == len(sidecars) and bool(sidecars),
        "target_anchor_missing_rows": target_missing_count,
        "active_null_anchor_missing_rows": active_null_missing_count,
        "local_null_available_rows": local_null_available_count,
        "next_step": next_step,
    }
    checks = {
        "source_51m_loaded": source_51m.get("verdict") == "step51m_context_sidecar_reconstruction_design_defined_non_promoting",
        "source_51i_loaded": source_51i.get("verdict") == "step51i_locked_extractor_dry_run_a2_candidates_found_non_promoting",
        "sidecars_built_for_all_samples": len(sidecars) == len(samples) and len(sidecars) > 0,
        "future_capture_need_explicit": target_missing_count > 0 or active_null_missing_count > 0,
        "next_step_cuda_method_gated": "not as a parameter search" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51NContextSidecarReconstructionDryRunSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51N",
        "phase_status": "completed_context_sidecar_reconstruction_dry_run"
        if check_pass == len(checks)
        else "incomplete_context_sidecar_reconstruction_dry_run",
        "promotion_status": "analysis_only_sidecar_reconstruction",
        "verdict": "step51n_context_sidecar_reconstruction_partial_future_capture_required_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51m_summary": _rel(source_51m_path),
            "source_51i_summary": _rel(source_51i_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "authority_counts": authority_counts,
        "sidecar_table": _rel(out_root / f"{args.artifact_stem}_sidecars.jsonl"),
        "post_result_classification": post,
        "interpretation": (
            "Sidecar reconstruction works for row/load/time/surface context, but target and active-null anchors are missing across the sampled rows. "
            "The next CUDA-eligible object is therefore not a search; it is a minimal context-capture contract for those missing fields."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "cuda_method_gated": True,
            "contextual_extractor_not_run": True,
            "no_a2_support_pool_evidence": True,
            "sidecar_reconstruction_only": True,
            "anti_proxy_guard_active": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    sidecar_path = out_root / f"{args.artifact_stem}_sidecars.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(sidecar_path, sidecars)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51NContextSidecarReconstructionDryRunConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "sidecars": _rel(sidecar_path),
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
                "sidecar_count": post["sidecar_count"],
                "complete_sidecar_count": post["complete_sidecar_count"],
                "contextual_extractor_admissible_now": post["contextual_extractor_admissible_now"],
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
