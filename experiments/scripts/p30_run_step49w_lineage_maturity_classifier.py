#!/usr/bin/env python3
"""P30 Step 49W: classify generation-local versus inherited-lineage maturity."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

SOURCE_49V_ROOT = ROOT / "outputs/p30/step49v-candidate-time-c-staging-audit-v1"
SOURCE_49V_SUMMARY = SOURCE_49V_ROOT / "p30_step49v_candidate_time_c_staging_audit_summary.json"
SOURCE_49V_G2_MANIFEST = (
    SOURCE_49V_ROOT
    / "generation2_candidate_time_prepare"
    / "p30_step49v_generation2_candidate_time_prepare_manifest.json"
)
SOURCE_49V_CATALOG = SOURCE_49V_ROOT / "p30_step49v_candidate_time_c_staging_audit_generation2_prepare_catalog.jsonl"
SOURCE_LADDER = SOURCE_49V_ROOT / "p30_step49v_classification_ladder_v40.json"
OUT_ROOT = ROOT / "outputs/p30/step49w-lineage-maturity-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49w_lineage_maturity_classifier_summary_v1.json"


INTRO = """\
Step 49W follows from 49V.

49V showed that candidate-time C staging does not restore the mature selector
pool under the current generation-local maturity classifier. It also showed
that the restarted generation-2 surface is not empty: it produces immediate,
readable polarity-bearing rows at steps 1/10/20.

The ambiguity is now the maturity clock.

Current classifier:

  mature selector requires generation-local prepare_step >= mature_step_threshold

But candidate-time C staging starts a new simulator run from a source-lineage C
state. The C state may be inherited from a mature source-lineage moment even
though generation-local time has reset to zero.

49W is therefore classification-only. It asks:

  What changes if the same observed 49V rows are classified by
  generation-local maturity versus inherited lineage maturity?

This does not change v22, does not execute second-generation splits, and does
not promote recurrent polarity generation. It only separates two possible
classification clocks before any sequential policy layer is added.
"""


CLASSES = [
    {
        "class_id": "step49w_lineage_maturity_classifier",
        "definition": "Compares generation-local maturity and inherited-lineage maturity over 49V candidate-time C rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49W",
    },
    {
        "class_id": "step49w_generation_local_maturity_blocks_selector_restoration",
        "definition": "Under generation-local step age, 49V candidate-time rows remain pre-mature and do not restore the selector pool.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49W",
    },
    {
        "class_id": "step49w_inherited_lineage_maturity_partially_restores_selector_pool",
        "definition": "Under inherited source-lineage age, a subset of 49V rows reclassifies into the non-resolved-neck selector pool.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49W",
    },
    {
        "class_id": "step49w_source_lineage_dropout_present",
        "definition": "Some mature source-lineage candidate-time C checkpoints produce no generation-2 seedable candidate rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49W",
    },
    {
        "class_id": "step49w_premature_lineage_remains_premature_control",
        "definition": "Rows staged from pre-mature source-lineage controls remain pre-mature under inherited-lineage classification.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49W",
    },
    {
        "class_id": "step49w_no_execution_or_reproduction_claim",
        "definition": "49W is classification-only and does not execute second-generation hashes or promote reproduction.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49W",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify generation-local versus inherited-lineage maturity for Step 49V.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49v-summary", type=Path, default=SOURCE_49V_SUMMARY)
    parser.add_argument("--source-49v-g2-manifest", type=Path, default=SOURCE_49V_G2_MANIFEST)
    parser.add_argument("--source-49v-catalog", type=Path, default=SOURCE_49V_CATALOG)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49w_lineage_maturity_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--selector-neck-distance-threshold", type=float, default=4.0)
    parser.add_argument("--extended-lobe-separation", type=float, default=20.0)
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


def _source_class(row: dict[str, Any], *, mature_step_threshold: int) -> str:
    source_class = str(row.get("source_candidate_class") or "")
    source_step = int(row.get("source_generation1_candidate_step") or -1)
    source_role = str(row.get("source_candidate_class") or "")
    if "premature" in source_class or source_step < int(mature_step_threshold):
        return "inherited_lineage_premature_control_source"
    if source_role in {
        "selected_low_delta_pair_like_second_hash_candidate",
        "selected_selector_second_hash_candidate",
    }:
        return "inherited_lineage_mature_selector_source"
    return "inherited_lineage_other_source"


def _inherited_role(row: dict[str, Any], source: dict[str, Any], args: argparse.Namespace) -> str:
    readable = bool(row.get("pre_field_available"))
    score = _finite(row.get("selector_score"))
    if not readable or score <= 0.0:
        return "unreadable_or_zero_score_prepare_row"
    source_kind = _source_class(source, mature_step_threshold=int(args.mature_step_threshold))
    if source_kind == "inherited_lineage_premature_control_source":
        return "pre_mature_unresolved_control_pool"
    source_age = int(source.get("source_generation1_candidate_step") or -1)
    local_step = int(row.get("prepare_step") or 0)
    inherited_age = source_age + local_step
    if inherited_age < int(args.mature_step_threshold):
        return "pre_mature_unresolved_control_pool"
    neck = row.get("neck_metric") or {}
    distance = _finite(neck.get("neck_distance_px"), default=999.0)
    separation = _finite(neck.get("lobe_separation_px"))
    selector_class = str(row.get("selector_class") or "")
    if (
        selector_class == "selector_neck_proximal_resolved_polarity"
        and distance <= float(args.selector_neck_distance_threshold)
        and separation >= float(args.extended_lobe_separation)
    ):
        return "resolved_neck_scar_control_pool"
    return "non_resolved_neck_selector_pool"


def _classify_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    g2_manifest = _load_json(args.source_49v_g2_manifest)
    catalog = _load_jsonl(args.source_49v_catalog)
    sources = {str(row["row_id"]): row for row in g2_manifest.get("runs", [])}

    rows: list[dict[str, Any]] = []
    for item in catalog:
        source = sources.get(str(item.get("source_run_row_id")), {})
        local_role = str(item.get("prepare_pool_role") or "missing")
        inherited_role = _inherited_role(item, source, args)
        source_age = int(source.get("source_generation1_candidate_step") or -1)
        local_step = int(item.get("prepare_step") or 0)
        inherited_age = source_age + local_step if source_age >= 0 else None
        source_kind = _source_class(source, mature_step_threshold=int(args.mature_step_threshold))
        if local_role == inherited_role:
            clock_delta_class = "maturity_clock_agrees"
        elif inherited_role == "non_resolved_neck_selector_pool" and local_role != inherited_role:
            clock_delta_class = "inherited_lineage_reclassifies_local_premature_as_selector"
        else:
            clock_delta_class = "maturity_clock_changes_role"
        rows.append(
            {
                "candidate_id": item.get("candidate_id"),
                "source_run_row_id": item.get("source_run_row_id"),
                "load_id": item.get("load_id"),
                "seed": int(item.get("seed")),
                "prepare_step_generation_local": local_step,
                "source_generation1_candidate_step": source_age,
                "effective_inherited_lineage_age": inherited_age,
                "source_candidate_class": source.get("source_candidate_class"),
                "source_observed_post_split_class": source.get("source_observed_post_split_class"),
                "source_pair_like_observed": bool(source.get("source_pair_like_observed")),
                "source_low_delta_observed": bool(source.get("source_low_delta_observed")),
                "source_lineage_maturity_class": source_kind,
                "generation_local_prepare_pool_role": local_role,
                "inherited_lineage_prepare_pool_role": inherited_role,
                "maturity_clock_delta_class": clock_delta_class,
                "selector_class": item.get("selector_class"),
                "selector_score": _finite(item.get("selector_score")),
                "observed_pre_split_axis": item.get("observed_pre_split_axis"),
                "pre_field_available": bool(item.get("pre_field_available")),
                "pre_field_step": item.get("pre_field_step"),
                "neck_metric": item.get("neck_metric"),
            }
        )

    candidate_sources = {str(row.get("source_run_row_id")) for row in catalog}
    source_rows = list(sources.values())
    mature_sources = [
        row for row in source_rows
        if _source_class(row, mature_step_threshold=int(args.mature_step_threshold))
        == "inherited_lineage_mature_selector_source"
    ]
    premature_sources = [
        row for row in source_rows
        if _source_class(row, mature_step_threshold=int(args.mature_step_threshold))
        == "inherited_lineage_premature_control_source"
    ]

    local_counts = Counter(row["generation_local_prepare_pool_role"] for row in rows)
    inherited_counts = Counter(row["inherited_lineage_prepare_pool_role"] for row in rows)
    delta_counts = Counter(row["maturity_clock_delta_class"] for row in rows)
    source_counts = Counter(row["source_lineage_maturity_class"] for row in rows)

    aggregate = {
        "candidate_rows": len(rows),
        "source_rows": len(source_rows),
        "source_rows_with_generation2_candidates": len(candidate_sources),
        "mature_source_rows": len(mature_sources),
        "mature_source_rows_with_generation2_candidates": sum(
            1 for row in mature_sources if str(row.get("row_id")) in candidate_sources
        ),
        "premature_source_rows": len(premature_sources),
        "premature_source_rows_with_generation2_candidates": sum(
            1 for row in premature_sources if str(row.get("row_id")) in candidate_sources
        ),
        "generation_local_role_counts": dict(sorted(local_counts.items())),
        "inherited_lineage_role_counts": dict(sorted(inherited_counts.items())),
        "maturity_clock_delta_counts": dict(sorted(delta_counts.items())),
        "source_lineage_maturity_counts_for_candidate_rows": dict(sorted(source_counts.items())),
        "source_dropout_rows": [
            {
                "source_run_row_id": row.get("row_id"),
                "load_id": row.get("load_id"),
                "seed": int(row.get("seed")),
                "source_generation1_candidate_step": int(row.get("source_generation1_candidate_step") or -1),
                "source_candidate_class": row.get("source_candidate_class"),
                "source_observed_post_split_class": row.get("source_observed_post_split_class"),
            }
            for row in mature_sources
            if str(row.get("row_id")) not in candidate_sources
        ],
    }
    return rows, aggregate


def _post_result_classification(aggregate: dict[str, Any]) -> dict[str, Any]:
    local_selector = int(aggregate["generation_local_role_counts"].get("non_resolved_neck_selector_pool", 0))
    inherited_selector = int(aggregate["inherited_lineage_role_counts"].get("non_resolved_neck_selector_pool", 0))
    dropout = len(aggregate.get("source_dropout_rows") or [])
    premature_sources_with_rows = int(aggregate.get("premature_source_rows_with_generation2_candidates") or 0)
    return {
        "automatic_classification_layer": {
            "class": "classification_only_post_result_layer",
            "integrated": True,
        },
        "generation_local_maturity": {
            "class": (
                "generation_local_maturity_selector_pool_available"
                if local_selector > 0
                else "generation_local_maturity_blocks_selector_restoration"
            ),
            "selector_pool_rows": local_selector,
        },
        "inherited_lineage_maturity": {
            "class": (
                "inherited_lineage_maturity_partially_restores_selector_pool"
                if inherited_selector > 0
                else "inherited_lineage_maturity_no_selector_pool"
            ),
            "selector_pool_rows": inherited_selector,
        },
        "source_dropout": {
            "class": "mature_source_lineage_dropout_present" if dropout else "mature_source_lineage_no_dropout_observed",
            "dropout_rows": dropout,
        },
        "premature_control": {
            "class": (
                "premature_lineage_remains_premature_control_with_candidate_rows"
                if premature_sources_with_rows
                else "premature_lineage_no_candidate_rows"
            ),
            "premature_source_rows_with_generation2_candidates": premature_sources_with_rows,
        },
        "claim_boundary": {
            "class": "lineage_maturity_classifier_not_execution_or_reproduction",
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
    out["schema_name"] = "P30Step49WLineageMaturityClassifierLadderV41"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49w_lineage_maturity_classifier"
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
        "second_generation_execute_validation",
        "recurrent_polarity_generating_regime",
    ]
    return out


def _make_summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    classified_rows, aggregate = _classify_rows(args)
    post = _post_result_classification(aggregate)
    inherited_selector = post["inherited_lineage_maturity"]["selector_pool_rows"]
    local_selector = post["generation_local_maturity"]["selector_pool_rows"]
    verdict = (
        "step49w_inherited_lineage_maturity_reclassifies_partial_selector_pool_non_promoting"
        if inherited_selector > 0 and local_selector == 0
        else "step49w_lineage_maturity_matches_generation_local_no_selector_pool_non_promoting"
        if inherited_selector == 0 and local_selector == 0
        else "step49w_generation_local_selector_pool_available_non_promoting"
    )
    interpretation = (
        "49W reclassifies the 49V candidate-time C rows under two maturity clocks. "
        f"Generation-local maturity yields {local_selector} selector rows. "
        f"Inherited-lineage maturity yields {inherited_selector} selector rows. "
        f"{aggregate['mature_source_rows_with_generation2_candidates']} / {aggregate['mature_source_rows']} mature source-lineage "
        "C checkpoints produced generation-2 candidate rows, and "
        f"{len(aggregate.get('source_dropout_rows') or [])} mature source-lineage checkpoints produced no generation-2 candidate rows. "
        "This means 49V's observed early polarity is not simply absent selector structure: under inherited lineage age, "
        "part of it becomes a selector-pool candidate. This is classification evidence only; v22 has not executed "
        "second-generation hashes under lineage-aware maturity."
    )
    summary = {
        "schema_name": "P30Step49WLineageMaturityClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "classification_only_generation_local_vs_inherited_lineage_maturity",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "source_step": "49V",
            "mature_step_threshold": int(args.mature_step_threshold),
        },
        "aggregate": aggregate,
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "generation_local_selector_rows": local_selector,
            "inherited_lineage_selector_rows": inherited_selector,
            "second_generation_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; classification-only maturity-clock audit. No CUDA, no v22 modification, "
                "no second-generation execute, no recurrent polarity generation, identity, abundance, basin, "
                "learning, collapse, or reproduction claim is promoted."
            ),
            "paper_30_extension_only": True,
            "classification_only": True,
            "simulator_v22_unchanged": True,
            "no_second_generation_execute_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_basin_object": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "Define a bounded lineage-aware second-generation execute candidate, or first classify whether inherited-lineage "
            "selector rows require a different early-polarity transform class. Do not treat lineage-aware reclassification "
            "as v22 execution evidence."
        ),
    }
    return summary, _build_ladder(_load_json(args.source_ladder)), classified_rows


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P30 Step 49W - Lineage Maturity Classifier",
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
    manifest["latest_p30_extension_step"] = "49W"
    manifest["latest_p30_extension_result"] = {
        "step": "49W",
        "name": "Lineage Maturity Classifier",
        "runner": "experiments/scripts/p30_run_step49w_lineage_maturity_classifier.py",
        "output_root": "outputs/p30/step49w-lineage-maturity-classifier-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "classification_only": True,
        },
        "classification": {
            "generation_local_maturity_class": post["generation_local_maturity"]["class"],
            "inherited_lineage_maturity_class": post["inherited_lineage_maturity"]["class"],
            "source_dropout_class": post["source_dropout"]["class"],
            "second_generation_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
        "interpretation": summary["classification"]["result_interpretation"],
        "claim_boundary": summary["claim_boundary"]["summary"],
    }
    manifest["next_recommended_executable_step"] = summary["next_recommended_step"]
    manifest["next_recommended_executable_output_root"] = "to_be_defined_after_step49w"
    manifest["next_recommended_experiment_shape"] = (
        "lineage-aware second-generation execute design or early-polarity transform classifier; no immediate promotion"
    )
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, ladder, classified_rows = _make_summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49w_classification_ladder_v41.json", ladder)
    _write_jsonl(out_root / f"{args.artifact_stem}_classified_rows.jsonl", classified_rows)
    (out_root / f"{args.artifact_stem}_summary.md").write_text(_summary_md(summary), encoding="utf-8")
    _update_manifest(summary)
    print(json.dumps({"verdict": summary["verdict"], "post_result_classification": summary["post_result_classification"], "out_root": _rel(out_root)}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
