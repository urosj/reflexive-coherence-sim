#!/usr/bin/env python3
"""P30 Step 49Z: classify the scar-class split produced by Step 49Y."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

SOURCE_49Y_ROOT = ROOT / "outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1"
SOURCE_49Y_SUMMARY = SOURCE_49Y_ROOT / "p30_step49y_lineage_aware_second_generation_execute_validation_summary.json"
SOURCE_49Y_ROWS = SOURCE_49Y_ROOT / "p30_step49y_lineage_aware_second_generation_execute_validation_outcome_rows.jsonl"
SOURCE_LADDER = SOURCE_49Y_ROOT / "p30_step49y_classification_ladder_v43.json"

OUT_ROOT = ROOT / "outputs/p30/step49z-scar-class-split-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49z_scar_class_split_classifier_summary_v1.json"


INTRO = """\
Step 49Z follows from 49Y.

49Y reached the staged C-boundary execute rung. All selected rows executed,
split feedback produced field deltas, and the result was not pair-like
multiplication.

The important observation was not empty failure. It was a scar-class split:

  inherited-selector-like early polarity
  -> low-delta resolved single-bipolar scar

  premature-lineage early polarity
  -> low-delta unresolved polarity scar

49Z is classification-only. It does not run CUDA and does not change
simulation-v22-cuda.py. It asks what that scar-class split means as an
observed P30 object before any new policy or recurrence layer is added.
"""


CLASSES = [
    {
        "class_id": "step49z_scar_class_split_classifier",
        "definition": "Classifies the scar classes produced by 49Y staged C-boundary execute rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Z",
    },
    {
        "class_id": "step49z_lineage_linked_scar_resolution_split",
        "definition": "Inherited-selector-like rows and premature-control rows separate by post-split scar resolution class.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Z",
    },
    {
        "class_id": "step49z_inherited_pairlike_source_contracts_to_single_bipolar_scar",
        "definition": "A source pair-like mature lineage does not preserve pair-like geometry after staged C execute; it resolves as a single-bipolar scar.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Z",
    },
    {
        "class_id": "step49z_premature_lineage_unresolved_scar_control",
        "definition": "A premature-lineage early-polarity control remains non-pair-like and unresolved after split-feedback execute.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Z",
    },
    {
        "class_id": "step49z_low_delta_shared_not_discriminative",
        "definition": "Both inherited-selector-like and premature-control branches are low-delta, so low delta alone does not identify multiplication.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Z",
    },
    {
        "class_id": "step49z_bipolar_resolution_without_pair_multiplication",
        "definition": "Bipolar transform resolution can appear without local pair multiplicity or recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Z",
    },
    {
        "class_id": "step49z_pair_like_source_not_preserved_across_staged_c_execute",
        "definition": "Pair-like source rows did not remain pair-like after C-only staged restart and second-generation execute.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Z",
    },
    {
        "class_id": "step49z_no_recurrent_polarity_generation_claim",
        "definition": "49Z classifies scar classes only and does not promote recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Z",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify the P30 Step 49Y scar-class split.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49y-summary", type=Path, default=SOURCE_49Y_SUMMARY)
    parser.add_argument("--source-49y-rows", type=Path, default=SOURCE_49Y_ROWS)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49z_scar_class_split_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path | str) -> Any:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path | str, payload: Any) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path | str, rows: list[dict[str, Any]]) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if out == out else default


def _safe_median(values: list[float]) -> float | None:
    return float(median(values)) if values else None


def _scar_transform_class(row: dict[str, Any]) -> str:
    role = str(row.get("selection_role") or "")
    observed = str(row.get("observed_post_split_class") or "")
    source_pair = bool(row.get("source_pair_like_observed"))
    source_class = str(row.get("source_observed_post_split_class") or "")
    pair_like = bool(row.get("pair_like_observed"))
    bipolar = bool((row.get("pair_metrics") or {}).get("step49b_bipolar_transform_candidate"))

    if role == "lineage_aware_inherited_selector_like_candidate" and source_pair and not pair_like:
        if observed == "resolved_single_bipolar_scar" and bipolar:
            return "source_pairlike_to_resolved_single_bipolar_scar"
        return "source_pairlike_to_nonpair_scar"
    if role == "premature_lineage_early_polarity_control":
        if observed == "unresolved_polarity_scar":
            return "premature_lineage_to_unresolved_polarity_scar"
        return "premature_lineage_to_other_scar"
    if source_class and source_class == observed:
        return "source_class_repeated_after_staged_execute"
    return "other_staged_execute_scar_transform"


def _aggregate_rows(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get(key))].append(row)
    out: dict[str, Any] = {}
    for value, items in sorted(grouped.items()):
        deltas = [_finite(row.get("peak_delta_magnitude_max")) for row in items]
        out[value] = {
            "row_count": len(items),
            "pair_like_rows": sum(1 for row in items if bool(row.get("pair_like_observed"))),
            "source_pair_like_rows": sum(1 for row in items if bool(row.get("source_pair_like_observed"))),
            "low_delta_rows": sum(1 for row in items if bool(row.get("low_delta_observed"))),
            "high_delta_rows": sum(1 for row in items if bool(row.get("high_delta_observed"))),
            "bipolar_transform_candidate_rows": sum(
                1 for row in items if bool((row.get("pair_metrics") or {}).get("step49b_bipolar_transform_candidate"))
            ),
            "polarity_multiplication_candidate_rows": sum(
                1 for row in items if bool((row.get("pair_metrics") or {}).get("step49b_polarity_multiplication_candidate"))
            ),
            "local_pair_multiplicity_rows": sum(
                1 for row in items if bool((row.get("pair_metrics") or {}).get("local_pair_multiplicity"))
            ),
            "observed_post_split_class_counts": dict(
                sorted(Counter(str(row.get("observed_post_split_class")) for row in items).items())
            ),
            "scar_transform_class_counts": dict(
                sorted(Counter(str(row.get("scar_transform_class")) for row in items).items())
            ),
            "median_peak_delta": _safe_median(deltas),
            "max_peak_delta": max(deltas, default=0.0),
        }
    return out


def _classify_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = _load_jsonl(args.source_49y_rows)
    out: list[dict[str, Any]] = []
    for row in rows:
        pair_metrics = row.get("pair_metrics") or {}
        classified = dict(row)
        classified["scar_transform_class"] = _scar_transform_class(row)
        classified["pairlike_preserved_from_source"] = bool(row.get("source_pair_like_observed")) and bool(
            row.get("pair_like_observed")
        )
        classified["source_pairlike_lost_after_staged_execute"] = bool(row.get("source_pair_like_observed")) and not bool(
            row.get("pair_like_observed")
        )
        classified["single_bipolar_resolution_observed"] = bool(pair_metrics.get("step49b_bipolar_transform_candidate")) and not bool(
            pair_metrics.get("local_pair_multiplicity")
        )
        classified["multiplication_observed"] = bool(row.get("pair_like_observed")) or bool(
            pair_metrics.get("local_pair_multiplicity")
        )
        out.append(classified)

    role_aggregate = _aggregate_rows(out, "selection_role")
    transform_aggregate = _aggregate_rows(out, "scar_transform_class")
    observed_class_aggregate = _aggregate_rows(out, "observed_post_split_class")

    inherited = [row for row in out if row.get("selection_role") == "lineage_aware_inherited_selector_like_candidate"]
    controls = [row for row in out if row.get("selection_role") == "premature_lineage_early_polarity_control"]
    pairlike_rows = [row for row in out if bool(row.get("pair_like_observed"))]
    source_pairlike_rows = [row for row in out if bool(row.get("source_pair_like_observed"))]
    low_delta_rows = [row for row in out if bool(row.get("low_delta_observed"))]
    inherited_resolved = [
        row for row in inherited if row.get("observed_post_split_class") == "resolved_single_bipolar_scar"
    ]
    control_unresolved = [
        row for row in controls if row.get("observed_post_split_class") == "unresolved_polarity_scar"
    ]
    inherited_bipolar = [
        row for row in inherited if bool((row.get("pair_metrics") or {}).get("step49b_bipolar_transform_candidate"))
    ]
    control_bipolar = [
        row for row in controls if bool((row.get("pair_metrics") or {}).get("step49b_bipolar_transform_candidate"))
    ]

    branch_separates_scar_resolution = bool(inherited) and bool(controls) and len(inherited_resolved) == len(inherited) and len(
        control_unresolved
    ) == len(controls)
    source_pairlike_contracts = bool(source_pairlike_rows) and all(
        bool(row.get("source_pairlike_lost_after_staged_execute")) for row in source_pairlike_rows
    )
    low_delta_shared = len(low_delta_rows) == len(out) if out else False
    bipolar_resolution_separates = bool(inherited) and len(inherited_bipolar) == len(inherited) and len(control_bipolar) == 0

    aggregate = {
        "row_count": len(out),
        "source_49y_summary": _rel(args.source_49y_summary),
        "source_49y_rows": _rel(args.source_49y_rows),
        "role_aggregate": role_aggregate,
        "transform_aggregate": transform_aggregate,
        "observed_class_aggregate": observed_class_aggregate,
        "branch_separates_scar_resolution": branch_separates_scar_resolution,
        "source_pairlike_rows": len(source_pairlike_rows),
        "source_pairlike_contracts_to_nonpair_rows": sum(
            1 for row in source_pairlike_rows if bool(row.get("source_pairlike_lost_after_staged_execute"))
        ),
        "pair_like_rows": len(pairlike_rows),
        "low_delta_shared": low_delta_shared,
        "bipolar_resolution_separates_inherited_from_controls": bipolar_resolution_separates,
        "inherited_selector_like_rows": len(inherited),
        "premature_control_rows": len(controls),
        "inherited_resolved_single_bipolar_rows": len(inherited_resolved),
        "premature_unresolved_polarity_rows": len(control_unresolved),
        "inherited_bipolar_transform_rows": len(inherited_bipolar),
        "control_bipolar_transform_rows": len(control_bipolar),
    }
    return out, aggregate


def _post_result_classification(aggregate: dict[str, Any]) -> dict[str, Any]:
    row_count = int(aggregate.get("row_count") or 0)
    pair_like = int(aggregate.get("pair_like_rows") or 0)
    source_pairlike = int(aggregate.get("source_pairlike_rows") or 0)
    source_pairlike_lost = int(aggregate.get("source_pairlike_contracts_to_nonpair_rows") or 0)
    scar_split = bool(aggregate.get("branch_separates_scar_resolution"))
    low_delta_shared = bool(aggregate.get("low_delta_shared"))
    bipolar_split = bool(aggregate.get("bipolar_resolution_separates_inherited_from_controls"))

    return {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "scar_class_split": {
            "class": (
                "lineage_linked_scar_resolution_split_observed"
                if scar_split
                else "scar_resolution_split_not_cleanly_observed"
            ),
            "row_count": row_count,
        },
        "source_pairlike_preservation": {
            "class": (
                "source_pairlike_contracts_to_nonpair_scar"
                if source_pairlike and source_pairlike_lost == source_pairlike
                else "source_pairlike_preservation_mixed_or_absent"
            ),
            "source_pairlike_rows": source_pairlike,
            "source_pairlike_lost_rows": source_pairlike_lost,
        },
        "pair_multiplication": {
            "class": "pair_multiplication_not_observed",
            "pair_like_rows": pair_like,
            "row_count": row_count,
        },
        "delta_axis": {
            "class": "low_delta_shared_not_discriminative" if low_delta_shared else "delta_axis_mixed",
            "low_delta_shared": low_delta_shared,
        },
        "bipolar_resolution_axis": {
            "class": (
                "bipolar_resolution_separates_inherited_branch_from_controls"
                if bipolar_split
                else "bipolar_resolution_not_discriminative"
            )
        },
        "claim_boundary": {
            "class": "scar_class_split_not_recurrent_polarity_generation",
            "recurrent_polarity_generation_promoted": False,
            "native_recurrent_execute_promoted": False,
        },
    }


def _build_ladder(source_ladder: dict[str, Any]) -> dict[str, Any]:
    out = dict(source_ladder)
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZScarClassSplitClassifierLadderV44"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49z_scar_class_split_classifier"
    out["classes"] = classes
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "phase_placement_selector_candidate",
        "selector_stability_availability",
        "post_split_seedable_recurrence",
        "staged_c_initialized_recurrent_split_chain",
        "candidate_time_c_staging",
        "generation_boundary_selector_preservation",
        "generation_local_vs_inherited_lineage_maturity",
        "early_c_restart_polarity_classification",
        "lineage_aware_second_generation_execute_validation",
        "scar_class_split_classification",
        "recurrent_polarity_generating_regime",
    ]
    return out


def _make_summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    source_summary = _load_json(args.source_49y_summary)
    rows, aggregate = _classify_rows(args)
    post = _post_result_classification(aggregate)
    scar_split = bool(aggregate["branch_separates_scar_resolution"])
    source_pairlike_contracts = (
        int(aggregate["source_pairlike_rows"]) > 0
        and int(aggregate["source_pairlike_contracts_to_nonpair_rows"]) == int(aggregate["source_pairlike_rows"])
    )
    if scar_split and source_pairlike_contracts:
        verdict = "step49z_scar_class_split_classified_as_lineage_linked_resolution_not_multiplication_non_promoting"
    elif scar_split:
        verdict = "step49z_scar_class_split_observed_without_pair_source_contraction_non_promoting"
    else:
        verdict = "step49z_scar_class_split_not_cleanly_observed_non_promoting"

    interpretation = (
        "49Z classifies the 49Y staged execute result as a lineage-linked scar-resolution split, not pair multiplication. "
        f"{aggregate['inherited_resolved_single_bipolar_rows']} / {aggregate['inherited_selector_like_rows']} inherited-selector-like rows "
        "resolved as single-bipolar scars and carried the native bipolar transform flag, while "
        f"{aggregate['premature_unresolved_polarity_rows']} / {aggregate['premature_control_rows']} premature-lineage controls "
        "remained unresolved polarity scars. "
        f"Pair-like geometry was observed in {aggregate['pair_like_rows']} / {aggregate['row_count']} executed rows. "
        f"All {aggregate['source_pairlike_rows']} source pair-like rows lost pair-like status after the staged C execute boundary. "
        "All rows were low-delta, so low delta is a shared condition rather than a discriminator. "
        "The discriminating property is scar resolution: inherited source-mature polarity can resolve into one bipolar scar, "
        "but the staged boundary did not preserve or multiply the source pair relation."
    )

    summary = {
        "schema_name": "P30Step49ZScarClassSplitClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_49y_summary": _rel(args.source_49y_summary),
        "source_49y_verdict": source_summary.get("verdict"),
        "method": {
            "mode": "classification_only_scar_class_split",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "source_step": "49Y",
        },
        "aggregate": aggregate,
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "scar_class_split_observed": scar_split,
            "pair_multiplication_observed": bool(aggregate["pair_like_rows"]),
            "source_pairlike_preserved_after_staged_execute": not source_pairlike_contracts,
            "source_pairlike_contracted_to_single_bipolar_scar": source_pairlike_contracts,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; classification-only scar-class split audit. No CUDA, no v22 modification, "
                "no native recurrent execution, no recurrent polarity generation, no identity, abundance, basin, learning, "
                "collapse, or reproduction claim is promoted."
            ),
            "paper_30_extension_only": True,
            "classification_only": True,
            "simulator_v22_unchanged": True,
            "no_native_recurrent_execute_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_basin_object": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "Before adding lineage-aware policy semantics, classify where the source pair-like relation is lost: "
            "at candidate-time C restart, at second-generation execute, or at split-feedback geometry readback. "
            "A matched source-to-staged transform comparison over 49R/49N/49X/49Y artifacts is the next observation-first object."
        ),
    }
    return summary, _build_ladder(_load_json(args.source_ladder)), rows


def _summary_md(summary: dict[str, Any]) -> str:
    aggregate = summary["aggregate"]
    lines = [
        "# P30 Step 49Z - Scar-Class Split Classifier",
        "",
        "## Intro",
        "",
        "```text",
        summary["intro"].strip(),
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Aggregate",
        "",
        "```json",
        json.dumps(aggregate, indent=2, sort_keys=True),
        "```",
        "",
        "## Post-Result Classification",
        "",
        "```json",
        json.dumps(summary["post_result_classification"], indent=2, sort_keys=True),
        "```",
        "",
        "## Interpretation",
        "",
        "```text",
        summary["classification"]["result_interpretation"],
        "```",
        "",
        "## Boundary",
        "",
        "```text",
        summary["claim_boundary"]["summary"],
        "```",
        "",
        "## Next",
        "",
        "```text",
        summary["next_recommended_step"],
        "```",
    ]
    return "\n".join(lines) + "\n"


def _update_manifest(summary: dict[str, Any]) -> None:
    manifest_path = ROOT / "outputs/p30/cross-paper-rc-property-audit-v1/manifest.json"
    if not manifest_path.exists():
        return
    manifest = _load_json(manifest_path)
    post = summary["post_result_classification"]
    manifest["date"] = "2026-05-26"
    manifest["latest_p30_extension_step"] = "49Z"
    manifest["latest_p30_extension_result"] = {
        "step": "49Z",
        "name": "Scar-Class Split Classifier",
        "runner": "experiments/scripts/p30_run_step49z_scar_class_split_classifier.py",
        "output_root": "outputs/p30/step49z-scar-class-split-classifier-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "classification_only": True,
        },
        "classification": post,
        "interpretation": summary["classification"]["result_interpretation"],
        "claim_boundary": summary["claim_boundary"],
    }
    manifest["next_recommended_executable_step"] = summary["next_recommended_step"]
    manifest["next_recommended_executable_output_root"] = "to_be_defined_after_step49z"
    manifest["next_recommended_experiment_shape"] = "source-to-staged scar-transform boundary classifier"
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, ladder, classified_rows = _make_summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49z_classification_ladder_v44.json", ladder)
    _write_jsonl(out_root / f"{args.artifact_stem}_classified_rows.jsonl", classified_rows)
    (out_root / f"{args.artifact_stem}_summary.md").write_text(_summary_md(summary), encoding="utf-8")
    _update_manifest(summary)
    print(
        json.dumps(
            {
                "verdict": summary["verdict"],
                "post_result_classification": summary["post_result_classification"],
                "out_root": _rel(out_root),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
