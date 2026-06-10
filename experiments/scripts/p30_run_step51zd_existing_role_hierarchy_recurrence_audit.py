#!/usr/bin/env python3
"""P30 Step 51ZD: existing role-hierarchy recurrence audit."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import Any

import numpy as np
from scipy import ndimage


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZC_SUMMARY = (
    ROOT
    / "outputs/p30/step51zc-dominant-support-hierarchy-generator-reframe-v1"
    / "p30_step51zc_dominant_support_hierarchy_generator_reframe_summary.json"
)
DEFAULT_MANIFESTS = [
    ROOT
    / "outputs/p30/step43-combined-boundary-specificity-v1"
    / "p30_step43_combined_boundary_specificity_manifest.json",
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_manifest.json",
    ROOT
    / "outputs/p30/step50ao-lower-anchor-placement-phase-microline-v1"
    / "p30_step50ao_lower_anchor_placement_phase_microline_manifest.json",
    ROOT
    / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
    / "p30_step50ap_exact_c0_repeatability_audit_manifest.json",
]
OUT_ROOT = ROOT / "outputs/p30/step51zd-existing-role-hierarchy-recurrence-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zd_existing_role_hierarchy_recurrence_audit_summary_v1.json"


DETECTOR = {
    "detector_id": "contextual_anchor_top_c_q90_min_area16_v1",
    "surface_key": "post_core_pre_closure__C_field",
    "surface_frame": "last",
    "within_anchor_quantile": 0.90,
    "min_area_px": 16,
    "connectivity": 2,
}


INTRO = """\
Step 51ZD tests whether the Step 51ZC hierarchy is reusable beyond the 50AI
family.

The audit does not ask whether the local-null singleton can be made better.
It applies the same locked detector to existing declared source masks and
classifies the role hierarchy that appears. This is the generality test for
whether the support object is a reusable support ecology or only a local
family artifact.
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


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit role-resolved support hierarchy recurrence across existing P30 artifacts.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zc-summary", type=Path, default=SOURCE_51ZC_SUMMARY)
    parser.add_argument("--manifest", type=Path, action="append", default=None)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zd_existing_role_hierarchy_recurrence_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--top-tier-n", type=int, default=5)
    return parser.parse_args()


def _mask_role(key: str, loaded_key: str | None = None) -> str | None:
    if loaded_key and key == loaded_key and "local_null" in key:
        return "primary_local_null_body"
    if key.startswith("proposal_") and key.endswith("_peak_mask"):
        return "proposal_peak"
    if key.startswith("proposal_") and key.endswith("_body_mask"):
        return "proposal_body"
    if key.startswith("corridor_") and key.endswith("_mask"):
        return "corridor_support"
    if key == "shared_body_mask":
        return "shared_body"
    if key.startswith("active_null_") and key.endswith("_mask"):
        return "active_null_body"
    if key == "local_null_east_B_mask":
        return "local_null_base_body"
    if key == "local_null_west_A_mask":
        return "same_family_shifted_local_null_body"
    if "local_null_east_B_" in key and key.endswith("_union_mask"):
        return "local_null_variant_body"
    if "local_null_east_B_" in key and key.endswith("_core_mask"):
        return "local_null_variant_core"
    if "local_null_east_B_" in key and key.endswith("_shoulder_mask"):
        return "local_null_variant_shoulder"
    return None


def _family_id(manifest_path: Path, manifest: dict[str, Any]) -> str:
    schema = str(manifest.get("schema_name") or "")
    if "Step43" in schema or "step43" in str(manifest_path):
        return "step43_combined_boundary_specificity"
    if "step50ai" in str(manifest_path):
        return "step50ai_mature_focus_selector_lift"
    if "step50ao" in str(manifest_path):
        return "step50ao_lower_anchor_phase_microline"
    if "step50ap" in str(manifest_path):
        return "step50ap_exact_c0_repeatability"
    return manifest_path.parent.name


def _load_c_last(field_npz: str, cache: dict[str, np.ndarray]) -> np.ndarray | None:
    if field_npz in cache:
        return cache[field_npz]
    path = ROOT / field_npz
    try:
        with np.load(path) as data:
            key = DETECTOR["surface_key"]
            if key not in data:
                return None
            stack = data[key]
            c = np.asarray(stack[-1] if stack.ndim == 3 else stack, dtype=np.float32)
            cache[field_npz] = c
            return c
    except (OSError, ValueError):
        return None


def _load_masks(source_masks: str, cache: dict[str, dict[str, np.ndarray]]) -> dict[str, np.ndarray]:
    if source_masks not in cache:
        with np.load(ROOT / source_masks) as data:
            cache[source_masks] = {key: np.asarray(data[key]).astype(bool) for key in data.files}
    return cache[source_masks]


def _adapt_mask_to_field(mask: np.ndarray, field_shape: tuple[int, int]) -> tuple[np.ndarray | None, str]:
    if mask.shape == field_shape:
        return mask, "native_resolution"
    mh, mw = mask.shape
    fh, fw = field_shape
    if mh % fh == 0 and mw % fw == 0:
        ry = mh // fh
        rx = mw // fw
        adapted = mask.reshape(fh, ry, fw, rx).any(axis=(1, 3))
        return adapted, f"block_any_downsample_{mh}x{mw}_to_{fh}x{fw}"
    if fh % mh == 0 and fw % mw == 0:
        ry = fh // mh
        rx = fw // mw
        adapted = np.repeat(np.repeat(mask, ry, axis=0), rx, axis=1)
        return adapted, f"nearest_repeat_upsample_{mh}x{mw}_to_{fh}x{fw}"
    return None, f"non_integral_shape_mismatch_{mh}x{mw}_to_{fh}x{fw}"


def _extract_anchor(c: np.ndarray | None, mask: np.ndarray | None, *, row: dict[str, Any], key: str, role: str, family: str) -> dict[str, Any]:
    base = {
        "family_id": family,
        "row_id": row.get("row_id"),
        "load_id": row.get("load_id"),
        "row_role": row.get("row_role"),
        "seed": row.get("seed"),
        "anchor_key": key,
        "anchor_role": role,
    }
    if c is None or mask is None:
        return {
            **base,
            "status": "missing_field_or_mask",
            "object_count": 0,
            "quality_score": None,
            "mask_resolution_policy": "unavailable",
        }
    adapted_mask, mask_policy = _adapt_mask_to_field(mask, c.shape)
    if adapted_mask is None:
        return {
            **base,
            "status": "mask_field_shape_mismatch",
            "object_count": 0,
            "quality_score": None,
            "mask_resolution_policy": mask_policy,
        }
    mask = adapted_mask
    values = c[mask]
    if values.size == 0:
        return {
            **base,
            "status": "empty_anchor",
            "object_count": 0,
            "quality_score": None,
            "mask_resolution_policy": mask_policy,
        }
    threshold = float(np.quantile(values, DETECTOR["within_anchor_quantile"]))
    component_mask = mask & (c >= threshold)
    structure = ndimage.generate_binary_structure(2, DETECTOR["connectivity"])
    labels, label_count = ndimage.label(component_mask, structure=structure)
    objects: list[dict[str, Any]] = []
    for label_id, slc in enumerate(ndimage.find_objects(labels), start=1):
        if slc is None:
            continue
        local = labels[slc] == label_id
        area = int(local.sum())
        if area < DETECTOR["min_area_px"]:
            continue
        yy, xx = np.nonzero(local)
        y0 = slc[0].start
        x0 = slc[1].start
        obj_values = c[slc][local]
        objects.append(
            {
                "object_id": int(label_id),
                "area_px": area,
                "centroid_xy": [float(x0 + xx.mean()), float(y0 + yy.mean())],
                "bbox_xyxy": [int(x0), int(y0), int(slc[1].stop), int(slc[0].stop)],
                "peak_C": float(obj_values.max()),
                "mean_C": float(obj_values.mean()),
                "integrated_C": float(obj_values.sum()),
            }
        )
    objects.sort(key=lambda item: (item["mean_C"], item["peak_C"], item["integrated_C"]), reverse=True)
    top = objects[0] if objects else None
    return {
        **base,
        "status": "completed",
        "threshold": threshold,
        "anchor_area_px": int(mask.sum()),
        "raw_label_count": int(label_count),
        "object_count": len(objects),
        "object_count_class": "singleton" if len(objects) == 1 else ("absent" if len(objects) == 0 else "pool"),
        "top_object": top,
        "quality_score": top["mean_C"] if top else None,
        "mask_resolution_policy": mask_policy,
    }


def _role_group(role: str | None) -> str:
    if role in {"primary_local_null_body", "local_null_base_body", "same_family_shifted_local_null_body", "local_null_variant_body", "local_null_variant_core", "local_null_variant_shoulder"}:
        return "local_null_support"
    if role in {"proposal_peak", "proposal_body", "corridor_support", "shared_body", "active_null_body"}:
        return role
    return "other"


def _classify_row(objects: list[dict[str, Any]], top_tier_n: int) -> dict[str, Any]:
    valid = [row for row in objects if row.get("quality_score") is not None]
    ranked = sorted(valid, key=lambda item: float(item["quality_score"]), reverse=True)
    if not ranked:
        return {
            "row_hierarchy_class": "no_extractable_hierarchy",
            "top_anchor_role": None,
            "top_anchor_key": None,
            "top_anchor_group": None,
            "best_local_null_rank": None,
            "best_corridor_rank": None,
            "top_tier_roles": [],
        }
    rank_by_group: dict[str, int] = {}
    for idx, item in enumerate(ranked, start=1):
        rank_by_group.setdefault(_role_group(item.get("anchor_role")), idx)
    top = ranked[0]
    top_group = _role_group(top.get("anchor_role"))
    top_tier = ranked[:top_tier_n]
    top_tier_groups = [_role_group(item.get("anchor_role")) for item in top_tier]
    best_local_rank = rank_by_group.get("local_null_support")
    best_corridor_rank = rank_by_group.get("corridor_support")
    if top_group == "proposal_peak" and best_local_rank and best_local_rank > 1 and best_corridor_rank:
        row_class = "proposal_peak_corridor_hierarchy_with_secondary_local_null"
    elif top_group == "proposal_peak" and best_local_rank and best_local_rank > 1:
        row_class = "proposal_peak_hierarchy_with_secondary_local_null"
    elif top_group == "proposal_peak":
        row_class = "proposal_peak_hierarchy_without_local_null_secondary"
    elif top_group == "corridor_support" and best_local_rank and best_local_rank > 1:
        row_class = "corridor_dominant_hierarchy_with_secondary_local_null"
    elif best_local_rank == 1:
        row_class = "local_null_dominant_hierarchy"
    else:
        row_class = "non_matching_role_hierarchy"
    return {
        "row_hierarchy_class": row_class,
        "top_anchor_role": top.get("anchor_role"),
        "top_anchor_key": top.get("anchor_key"),
        "top_anchor_group": top_group,
        "top_quality_score": top.get("quality_score"),
        "best_local_null_rank": best_local_rank,
        "best_corridor_rank": best_corridor_rank,
        "best_proposal_body_rank": rank_by_group.get("proposal_body"),
        "best_shared_body_rank": rank_by_group.get("shared_body"),
        "anchor_count": len(ranked),
        "top_tier_roles": [item.get("anchor_role") for item in top_tier],
        "top_tier_groups": top_tier_groups,
    }


def _stats(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "mean": None, "min": None, "max": None}
    return {"count": len(values), "mean": mean(values), "min": min(values), "max": max(values)}


def _next_step(family_recurrence_count: int) -> dict[str, str]:
    if family_recurrence_count >= 2:
        return {
            "step_id": "51ZE",
            "title": "Role-Hierarchy Function-Relevance Classifier",
            "mode": "analysis_only_existing_artifacts",
            "purpose": (
                "Test whether recurring proposal/corridor/local-null hierarchy explains support function better than single-anchor measures."
            ),
            "cuda_gate": "No CUDA until function relevance is classified from existing artifacts.",
        }
    return {
        "step_id": "51ZE",
        "title": "Local-Family Hierarchy Artifact Classifier",
        "mode": "analysis_only_class_integration",
        "purpose": "Integrate the observed hierarchy as local-family evidence rather than a general support solution.",
        "cuda_gate": "No CUDA; classify the locality boundary first.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZD - Existing Role-Hierarchy Recurrence Audit",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Family Recurrence",
        "",
    ]
    for family, data in post["family_classes"].items():
        lines.append(f"- {family}: {data['family_class']} ({data['matching_rows']} / {data['completed_rows']})")
    lines.extend(
        [
            "",
            "## Class",
            "",
            f"`{post['class']}`",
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

    source_51zc_path = args.source_51zc_summary if args.source_51zc_summary.is_absolute() else ROOT / args.source_51zc_summary
    source_51zc = _load_json(source_51zc_path)
    manifest_paths = args.manifest or DEFAULT_MANIFESTS
    manifest_paths = [path if path.is_absolute() else ROOT / path for path in manifest_paths]

    c_cache: dict[str, np.ndarray] = {}
    mask_cache: dict[str, dict[str, np.ndarray]] = {}
    object_rows: list[dict[str, Any]] = []
    row_summaries: list[dict[str, Any]] = []
    family_sources: dict[str, str] = {}

    for manifest_path in manifest_paths:
        manifest = _load_json(manifest_path)
        if not manifest:
            continue
        family = _family_id(manifest_path, manifest)
        family_sources[family] = _rel(manifest_path) or str(manifest_path)
        runs = [row for row in manifest.get("runs", []) if row.get("status") in {"pass", "completed"} or row.get("returncode") == 0]
        for run in runs:
            if not run.get("field_dump") or not run.get("source_masks_npz"):
                continue
            c = _load_c_last(str(run["field_dump"]), c_cache)
            masks = _load_masks(str(run["source_masks_npz"]), mask_cache)
            extracted: list[dict[str, Any]] = []
            for key, mask in masks.items():
                role = _mask_role(key, run.get("loaded_mask_key"))
                if role is None:
                    continue
                item = _extract_anchor(c, mask, row=run, key=key, role=role, family=family)
                extracted.append(item)
            object_rows.extend(extracted)
            row_summaries.append(
                {
                    "family_id": family,
                    "row_id": run.get("row_id"),
                    "load_id": run.get("load_id"),
                    "row_role": run.get("row_role"),
                    "seed": run.get("seed"),
                    **_classify_row(extracted, args.top_tier_n),
                }
            )

    family_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in row_summaries:
        family_rows[row["family_id"]].append(row)

    family_classes: dict[str, dict[str, Any]] = {}
    matching_classes = {
        "proposal_peak_corridor_hierarchy_with_secondary_local_null",
        "proposal_peak_hierarchy_with_secondary_local_null",
    }
    for family, rows in sorted(family_rows.items()):
        completed = [row for row in rows if row["row_hierarchy_class"] != "no_extractable_hierarchy"]
        class_counts = Counter(row["row_hierarchy_class"] for row in completed)
        top_key_counts = Counter(row.get("top_anchor_key") for row in completed)
        top_group_counts = Counter(row.get("top_anchor_group") for row in completed)
        matching_rows = sum(class_counts.get(name, 0) for name in matching_classes)
        matching_rate = float(matching_rows / len(completed)) if completed else 0.0
        if matching_rate >= 0.5:
            family_class = "role_hierarchy_recurrent_in_family"
        elif matching_rows:
            family_class = "role_hierarchy_partial_in_family"
        else:
            family_class = "role_hierarchy_not_recurrent_in_family"
        family_classes[family] = {
            "source_manifest": family_sources.get(family),
            "completed_rows": len(completed),
            "matching_rows": matching_rows,
            "matching_rate": matching_rate,
            "family_class": family_class,
            "row_hierarchy_class_counts": dict(sorted(class_counts.items())),
            "top_anchor_key_counts": dict(sorted(top_key_counts.items())),
            "top_anchor_group_counts": dict(sorted(top_group_counts.items())),
        }

    recurrent_families = [
        family for family, data in family_classes.items() if data["family_class"] == "role_hierarchy_recurrent_in_family"
    ]
    partial_families = [
        family for family, data in family_classes.items() if data["family_class"] == "role_hierarchy_partial_in_family"
    ]
    non_50ai_recurrent = [family for family in recurrent_families if "50ai" not in family]
    family_recurrence_count = len(recurrent_families)
    if non_50ai_recurrent:
        overall_class = "role_resolved_support_hierarchy_recurrent_beyond_50ai"
    elif family_recurrence_count:
        overall_class = "role_resolved_support_hierarchy_local_to_50ai_family_so_far"
    else:
        overall_class = "role_resolved_support_hierarchy_not_recurrent_in_existing_artifacts"

    next_step = _next_step(family_recurrence_count)
    local_ranks = [
        int(row["best_local_null_rank"])
        for row in row_summaries
        if row.get("best_local_null_rank") is not None
    ]
    post = {
        "class": overall_class,
        "family_classes": family_classes,
        "recurrent_families": recurrent_families,
        "partial_families": partial_families,
        "non_50ai_recurrent_families": non_50ai_recurrent,
        "row_count": len(row_summaries),
        "object_count": len(object_rows),
        "best_local_null_rank_stats": _stats([float(value) for value in local_ranks]),
        "next_step": next_step,
        "not_claimed": [
            "function relevance",
            "endogenous hierarchy generator",
            "naturalization",
            "abundance",
        ],
    }
    checks = {
        "source_51zc_loaded": source_51zc.get("verdict") == "step51zc_dominant_support_hierarchy_generator_reframe_defined_non_promoting",
        "manifests_loaded": len(family_classes) >= 2,
        "rows_audited": len(row_summaries) > 0,
        "objects_extracted": len(object_rows) > 0,
        "family_recurrence_classified": all(data.get("family_class") for data in family_classes.values()),
        "next_step_is_not_cuda_search": next_step["mode"].startswith("analysis_only"),
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZDExistingRoleHierarchyRecurrenceAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZD",
        "phase_status": "completed_existing_role_hierarchy_recurrence_audit"
        if check_pass == len(checks)
        else "incomplete_existing_role_hierarchy_recurrence_audit",
        "promotion_status": "analysis_only_existing_artifact_audit",
        "verdict": f"step51zd_{overall_class}_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51zc_summary": _rel(source_51zc_path),
            "manifests": [_rel(path) for path in manifest_paths],
        },
        "detector": DETECTOR,
        "top_tier_n": args.top_tier_n,
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "row_summaries": row_summaries,
        "post_result_classification": post,
        "interpretation": (
            "The role-resolved hierarchy is recurrent beyond 50AI in existing artifacts."
            if non_50ai_recurrent
            else "The role-resolved hierarchy is not yet demonstrated beyond 50AI; treat it as a local-family support-ecology class until function relevance or recurrence appears elsewhere."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "existing_artifact_audit_only": True,
            "no_function_relevance_claim": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    objects_path = out_root / f"{args.artifact_stem}_objects.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(objects_path, object_rows)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51ZDExistingRoleHierarchyRecurrenceAuditConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "objects": _rel(objects_path),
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
                "check_pass_count": check_pass,
                "check_total_count": len(checks),
                "class": overall_class,
                "recurrent_families": recurrent_families,
                "partial_families": partial_families,
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
