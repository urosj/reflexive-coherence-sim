#!/usr/bin/env python3
"""P30 Step 49X: classify early polarity after candidate-time C restart."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

SOURCE_49V_ROOT = ROOT / "outputs/p30/step49v-candidate-time-c-staging-audit-v1"
SOURCE_49V_CATALOG = SOURCE_49V_ROOT / "p30_step49v_candidate_time_c_staging_audit_generation2_prepare_catalog.jsonl"
SOURCE_49W_ROOT = ROOT / "outputs/p30/step49w-lineage-maturity-classifier-v1"
SOURCE_49W_SUMMARY = SOURCE_49W_ROOT / "p30_step49w_lineage_maturity_classifier_summary.json"
SOURCE_49W_ROWS = SOURCE_49W_ROOT / "p30_step49w_lineage_maturity_classifier_classified_rows.jsonl"
SOURCE_LADDER = SOURCE_49W_ROOT / "p30_step49w_classification_ladder_v41.json"

OUT_ROOT = ROOT / "outputs/p30/step49x-early-polarity-c-restart-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49x_early_polarity_c_restart_classifier_summary_v1.json"


INTRO = """\
Step 49X follows from 49V and 49W.

49V showed that candidate-time C restart produces immediate readable
generation-2 polarity rows, but generation-local maturity classifies all of
them as pre-mature. 49W showed that two of those rows reclassify as selector
rows if maturity is read through inherited source-lineage age.

49X does not ask whether those rows are already mature selectors. It asks what
they are as observed early C-restart objects:

  what geometry did C carry across the generation boundary?
  which rows are inherited-selector-like early polarity?
  which rows are premature-lineage early polarity controls?
  where does source-lineage dropout remain?

This is classification-only. It does not run CUDA, does not modify
simulation-v22-cuda.py, and does not execute second-generation hashes.
"""


CLASSES = [
    {
        "class_id": "step49x_early_c_restart_polarity_classifier",
        "definition": "Classifies 49V/49W candidate-time C restart rows as early polarity objects before execution.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49X",
    },
    {
        "class_id": "step49x_readable_early_polarity_after_c_restart",
        "definition": "A C-initialized generation-2 prepare row has immediate readable signed polarity after restart.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49X",
    },
    {
        "class_id": "step49x_inherited_selector_like_early_polarity",
        "definition": "A generation-local pre-mature C-restart row is inherited from a mature low-delta pair-like source lineage and reclassifies as non-resolved-neck selector under inherited age.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49X",
    },
    {
        "class_id": "step49x_premature_lineage_early_polarity_control",
        "definition": "A C-restart row has immediate polarity but is inherited from a pre-mature source lineage and remains pre-mature under both clocks.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49X",
    },
    {
        "class_id": "step49x_c_restart_maturity_reset_boundary",
        "definition": "C-only restart carries polarity-bearing geometry while generation-local maturity restarts at zero.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49X",
    },
    {
        "class_id": "step49x_mature_source_dropout_boundary",
        "definition": "Some mature source-lineage candidate-time C checkpoints do not produce generation-2 candidate rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49X",
    },
    {
        "class_id": "step49x_no_execution_or_reproduction_claim",
        "definition": "49X classifies early C-restart polarity only; it does not execute second-generation hashes or promote recurrence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49X",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify early polarity after candidate-time C restart for P30 Step 49X.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49v-catalog", type=Path, default=SOURCE_49V_CATALOG)
    parser.add_argument("--source-49w-summary", type=Path, default=SOURCE_49W_SUMMARY)
    parser.add_argument("--source-49w-rows", type=Path, default=SOURCE_49W_ROWS)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49x_early_polarity_c_restart_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--early-step-threshold", type=int, default=20)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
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


def _component_count(digest: dict[str, Any], surface: str) -> int:
    item = digest.get(surface) or {}
    return int(item.get("positive_component_count") or 0) + int(item.get("negative_component_count") or 0)


def _early_polarity_read(row: dict[str, Any]) -> dict[str, Any]:
    digest = row.get("pre_polarity_digest") or {}
    magnitude = digest.get("magnitude") or {}
    projection = digest.get("principal_axis_projection") or {}
    divergence = digest.get("divergence_source_sink") or {}
    projection_components = _component_count(digest, "principal_axis_projection")
    divergence_components = _component_count(digest, "divergence_source_sink")
    magnitude_max = _finite(magnitude.get("max"))
    readable = bool(row.get("pre_field_available")) and magnitude_max > 0.0 and (
        projection_components > 0 or divergence_components > 0
    )
    return {
        "readable_early_polarity": readable,
        "magnitude_l1": _finite(magnitude.get("l1")),
        "magnitude_max": magnitude_max,
        "magnitude_mean": _finite(magnitude.get("mean")),
        "principal_component_count": projection_components,
        "divergence_component_count": divergence_components,
        "principal_lobe_separation_px": _finite(projection.get("lobe_separation_px")),
        "divergence_lobe_separation_px": _finite(divergence.get("lobe_separation_px")),
        "principal_signed_balance": _finite(projection.get("signed_balance")),
        "divergence_signed_balance": _finite(divergence.get("signed_balance")),
        "principal_axis_alignment_abs": _finite(projection.get("axis_alignment_abs")),
        "divergence_axis_alignment_abs": _finite(divergence.get("axis_alignment_abs")),
    }


def _classify_early_object(v_row: dict[str, Any], w_row: dict[str, Any], args: argparse.Namespace) -> str:
    source_kind = str(w_row.get("source_lineage_maturity_class") or "")
    inherited_role = str(w_row.get("inherited_lineage_prepare_pool_role") or "")
    local_role = str(w_row.get("generation_local_prepare_pool_role") or "")
    axis = str(w_row.get("observed_pre_split_axis") or "")
    if (
        source_kind == "inherited_lineage_mature_selector_source"
        and local_role == "pre_mature_unresolved_control_pool"
        and inherited_role == "non_resolved_neck_selector_pool"
    ):
        return "inherited_selector_like_early_polarity_seed"
    if source_kind == "inherited_lineage_premature_control_source":
        if "compact" in axis or "unresolved" in axis:
            return "premature_lineage_compact_early_polarity_control"
        return "premature_lineage_neck_distant_early_polarity_control"
    if int(v_row.get("prepare_step") or 0) <= int(args.early_step_threshold):
        return "unassigned_early_c_restart_polarity"
    return "not_early_c_restart_polarity"


def _classify_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    v_rows = {str(row.get("candidate_id")): row for row in _load_jsonl(args.source_49v_catalog)}
    w_rows = _load_jsonl(args.source_49w_rows)
    source_summary = _load_json(args.source_49w_summary)
    rows: list[dict[str, Any]] = []
    for w_row in w_rows:
        candidate_id = str(w_row.get("candidate_id"))
        v_row = v_rows.get(candidate_id, {})
        polarity = _early_polarity_read(v_row)
        local_step = int(w_row.get("prepare_step_generation_local") or v_row.get("prepare_step") or 0)
        early_class = _classify_early_object(v_row, w_row, args)
        rows.append(
            {
                "candidate_id": candidate_id,
                "source_run_row_id": w_row.get("source_run_row_id"),
                "load_id": w_row.get("load_id"),
                "seed": int(w_row.get("seed")),
                "prepare_hash": v_row.get("prepare_hash"),
                "prepare_step_generation_local": local_step,
                "effective_inherited_lineage_age": w_row.get("effective_inherited_lineage_age"),
                "source_generation1_candidate_step": w_row.get("source_generation1_candidate_step"),
                "source_candidate_class": w_row.get("source_candidate_class"),
                "source_observed_post_split_class": w_row.get("source_observed_post_split_class"),
                "source_pair_like_observed": bool(w_row.get("source_pair_like_observed")),
                "source_low_delta_observed": bool(w_row.get("source_low_delta_observed")),
                "source_lineage_maturity_class": w_row.get("source_lineage_maturity_class"),
                "generation_local_prepare_pool_role": w_row.get("generation_local_prepare_pool_role"),
                "inherited_lineage_prepare_pool_role": w_row.get("inherited_lineage_prepare_pool_role"),
                "maturity_clock_delta_class": w_row.get("maturity_clock_delta_class"),
                "early_c_restart_class": early_class,
                "is_generation_local_early": local_step <= int(args.early_step_threshold),
                "selector_class": w_row.get("selector_class"),
                "selector_score": _finite(w_row.get("selector_score")),
                "observed_pre_split_axis": w_row.get("observed_pre_split_axis"),
                "pre_field_step": w_row.get("pre_field_step"),
                "daughter_separation_field_px": _finite(v_row.get("daughter_separation_field_px")),
                "neck_metric": w_row.get("neck_metric"),
                "polarity": polarity,
                "field_dump": v_row.get("field_dump"),
            }
        )

    role_counts = Counter(row["early_c_restart_class"] for row in rows)
    local_counts = Counter(row["generation_local_prepare_pool_role"] for row in rows)
    inherited_counts = Counter(row["inherited_lineage_prepare_pool_role"] for row in rows)
    source_counts = Counter(row["source_lineage_maturity_class"] for row in rows)
    selector_like = [row for row in rows if row["early_c_restart_class"] == "inherited_selector_like_early_polarity_seed"]
    premature_controls = [row for row in rows if row["early_c_restart_class"].startswith("premature_lineage_")]
    readable = [row for row in rows if (row.get("polarity") or {}).get("readable_early_polarity")]
    source_dropout_rows = (source_summary.get("aggregate") or {}).get("source_dropout_rows") or []

    aggregate = {
        "candidate_rows": len(rows),
        "early_generation_local_rows": sum(1 for row in rows if row["is_generation_local_early"]),
        "readable_early_polarity_rows": len(readable),
        "early_c_restart_class_counts": dict(sorted(role_counts.items())),
        "generation_local_role_counts": dict(sorted(local_counts.items())),
        "inherited_lineage_role_counts": dict(sorted(inherited_counts.items())),
        "source_lineage_maturity_counts": dict(sorted(source_counts.items())),
        "inherited_selector_like_rows": len(selector_like),
        "premature_lineage_control_rows": len(premature_controls),
        "mature_source_dropout_rows": len(source_dropout_rows),
        "mature_source_dropout_details": source_dropout_rows,
        "selector_like_source_loads": sorted({str(row["load_id"]) for row in selector_like}),
        "premature_control_source_loads": sorted({str(row["load_id"]) for row in premature_controls}),
        "step_range_generation_local": [
            min([int(row["prepare_step_generation_local"]) for row in rows], default=0),
            max([int(row["prepare_step_generation_local"]) for row in rows], default=0),
        ],
        "median_selector_score_by_class": {
            cls: _safe_median([_finite(row.get("selector_score")) for row in rows if row["early_c_restart_class"] == cls])
            for cls in sorted(role_counts)
        },
        "median_magnitude_max_by_class": {
            cls: _safe_median([
                _finite((row.get("polarity") or {}).get("magnitude_max"))
                for row in rows
                if row["early_c_restart_class"] == cls
            ])
            for cls in sorted(role_counts)
        },
        "median_principal_signed_balance_by_class": {
            cls: _safe_median([
                _finite((row.get("polarity") or {}).get("principal_signed_balance"))
                for row in rows
                if row["early_c_restart_class"] == cls
            ])
            for cls in sorted(role_counts)
        },
        "median_principal_component_count_by_class": {
            cls: _safe_median([
                float((row.get("polarity") or {}).get("principal_component_count") or 0)
                for row in rows
                if row["early_c_restart_class"] == cls
            ])
            for cls in sorted(role_counts)
        },
    }
    return rows, aggregate


def _post_result_classification(aggregate: dict[str, Any]) -> dict[str, Any]:
    selector_like = int(aggregate.get("inherited_selector_like_rows") or 0)
    premature = int(aggregate.get("premature_lineage_control_rows") or 0)
    readable = int(aggregate.get("readable_early_polarity_rows") or 0)
    candidates = int(aggregate.get("candidate_rows") or 0)
    dropout = int(aggregate.get("mature_source_dropout_rows") or 0)
    return {
        "automatic_classification_layer": {
            "class": "classification_only_post_result_layer",
            "integrated": True,
        },
        "early_c_restart_polarity": {
            "class": "early_c_restart_polarity_observed" if readable else "early_c_restart_polarity_not_observed",
            "readable_rows": readable,
            "candidate_rows": candidates,
        },
        "inherited_selector_like_branch": {
            "class": (
                "inherited_selector_like_early_polarity_observed"
                if selector_like
                else "inherited_selector_like_early_polarity_not_observed"
            ),
            "rows": selector_like,
        },
        "premature_control_branch": {
            "class": (
                "premature_lineage_early_polarity_control_observed"
                if premature
                else "premature_lineage_early_polarity_control_absent"
            ),
            "rows": premature,
        },
        "mature_source_dropout": {
            "class": "mature_source_dropout_boundary_retained" if dropout else "mature_source_dropout_not_observed",
            "rows": dropout,
        },
        "classification_fork": {
            "class": (
                "early_polarity_is_not_single_class"
                if selector_like and premature
                else "early_polarity_classification_incomplete"
            )
        },
        "claim_boundary": {
            "class": "early_polarity_classifier_not_execution_or_reproduction",
            "second_generation_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
    }


def _build_ladder(source_ladder: dict[str, Any]) -> dict[str, Any]:
    out = dict(source_ladder)
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49XEarlyPolarityCRestartClassifierLadderV42"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49x_early_polarity_c_restart_classifier"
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
        "second_generation_execute_validation",
        "recurrent_polarity_generating_regime",
    ]
    return out


def _make_summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    rows, aggregate = _classify_rows(args)
    post = _post_result_classification(aggregate)
    selector_like = int(aggregate.get("inherited_selector_like_rows") or 0)
    premature = int(aggregate.get("premature_lineage_control_rows") or 0)
    verdict = (
        "step49x_early_c_restart_polarity_split_into_inherited_selector_like_and_premature_control_classes_non_promoting"
        if selector_like and premature
        else "step49x_early_c_restart_polarity_observed_but_classification_incomplete_non_promoting"
    )
    interpretation = (
        "49X classifies the 49V/49W early rows as early C-restart polarity, not as a simple selector absence. "
        f"{aggregate['readable_early_polarity_rows']} / {aggregate['candidate_rows']} candidate rows have readable immediate polarity. "
        f"{selector_like} rows are inherited-selector-like early polarity: they are generation-local pre-mature, but they come from mature "
        "low-delta pair-like source lineages and reclassify as non-resolved-neck selectors under inherited age. "
        f"{premature} rows are premature-lineage early polarity controls: they also carry polarity after C restart, but their source lineage "
        "is pre-mature and they remain pre-mature under both clocks. "
        f"{aggregate['mature_source_dropout_rows']} mature source-lineage candidate-time C checkpoints produced no generation-2 candidate rows. "
        "Therefore early C-restart polarity is a real staged-boundary object, but not a single class and not execution evidence."
    )
    summary = {
        "schema_name": "P30Step49XEarlyPolarityCRestartClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "classification_only_early_c_restart_polarity",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "source_steps": ["49V", "49W"],
            "early_step_threshold": int(args.early_step_threshold),
            "mature_step_threshold": int(args.mature_step_threshold),
        },
        "aggregate": aggregate,
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "early_polarity_promoted_as_observed_object": bool(aggregate.get("readable_early_polarity_rows")),
            "lineage_aware_execute_candidate_supported_as_next_test": selector_like > 0,
            "lineage_aware_execute_promoted": False,
            "second_generation_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; classification-only early C-restart polarity audit. No CUDA, no v22 modification, "
                "no second-generation execute, no lineage-aware execution promotion, no recurrent polarity generation, "
                "identity, abundance, basin, learning, collapse, or reproduction claim is promoted."
            ),
            "paper_30_extension_only": True,
            "classification_only": True,
            "simulator_v22_unchanged": True,
            "no_second_generation_execute_claim": True,
            "no_lineage_aware_execution_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_basin_object": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "If continuing toward execution, define a bounded 49Y lineage-aware second-generation execute validation over the "
            "two inherited-selector-like early-polarity rows, with matched premature-lineage early-polarity controls and no claim "
            "that this is native v22 recurrent execution. If staying within generation-local semantics, keep these rows as an "
            "early-polarity transform class after C-only restart."
        ),
    }
    return summary, _build_ladder(_load_json(args.source_ladder)), rows


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P30 Step 49X - Early Polarity C-Restart Classifier",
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
        json.dumps(summary["aggregate"], indent=2, sort_keys=True),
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
    manifest["latest_p30_extension_step"] = "49X"
    manifest["latest_p30_extension_result"] = {
        "step": "49X",
        "name": "Early Polarity C-Restart Classifier",
        "runner": "experiments/scripts/p30_run_step49x_early_polarity_c_restart_classifier.py",
        "output_root": "outputs/p30/step49x-early-polarity-c-restart-classifier-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "classification_only": True,
        },
        "classification": {
            "early_c_restart_polarity_class": post["early_c_restart_polarity"]["class"],
            "inherited_selector_like_branch_class": post["inherited_selector_like_branch"]["class"],
            "premature_control_branch_class": post["premature_control_branch"]["class"],
            "classification_fork": post["classification_fork"]["class"],
            "second_generation_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
        "interpretation": summary["classification"]["result_interpretation"],
        "claim_boundary": summary["claim_boundary"]["summary"],
    }
    manifest["next_recommended_executable_step"] = summary["next_recommended_step"]
    manifest["next_recommended_executable_output_root"] = "to_be_defined_after_step49x"
    manifest["next_recommended_experiment_shape"] = (
        "bounded lineage-aware second-generation execute validation, or strict generation-local early-polarity transform branch"
    )
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, ladder, classified_rows = _make_summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49x_classification_ladder_v42.json", ladder)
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
