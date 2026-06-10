#!/usr/bin/env python3
"""P30 Step 49ZA: classify where the source pair relation is lost."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

SOURCE_49R_ROOT = ROOT / "outputs/p30/step49r-reproduction-selector-availability-expansion-v1"
SOURCE_49R_OUTCOMES = SOURCE_49R_ROOT / "p30_step49r_reproduction_selector_availability_expansion_outcome_rows.jsonl"
SOURCE_49V_ROOT = ROOT / "outputs/p30/step49v-candidate-time-c-staging-audit-v1"
SOURCE_49V_G2_MANIFEST = (
    SOURCE_49V_ROOT
    / "generation2_candidate_time_prepare"
    / "p30_step49v_generation2_candidate_time_prepare_manifest.json"
)
SOURCE_49X_ROOT = ROOT / "outputs/p30/step49x-early-polarity-c-restart-classifier-v1"
SOURCE_49X_ROWS = SOURCE_49X_ROOT / "p30_step49x_early_polarity_c_restart_classifier_classified_rows.jsonl"
SOURCE_49Y_ROOT = ROOT / "outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1"
SOURCE_49Y_NO_FEEDBACK = SOURCE_49Y_ROOT / "no_feedback_execute/p30_step49y_no_feedback_execute_row_execute_audit.jsonl"
SOURCE_49Z_ROOT = ROOT / "outputs/p30/step49z-scar-class-split-classifier-v1"
SOURCE_49Z_ROWS = SOURCE_49Z_ROOT / "p30_step49z_scar_class_split_classifier_classified_rows.jsonl"
SOURCE_LADDER = SOURCE_49Z_ROOT / "p30_step49z_classification_ladder_v44.json"

OUT_ROOT = ROOT / "outputs/p30/step49za-pair-relation-loss-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49za_pair_relation_loss_boundary_classifier_summary_v1.json"


INTRO = """\
Step 49ZA follows from 49Z.

49Z showed that the 49Y staged execute result is a lineage-linked scar-class
split, not pair multiplication:

  source pair-like mature lineage
  -> staged C execute
  -> resolved single-bipolar scar

  premature early polarity
  -> staged C execute
  -> unresolved polarity scar

Step 49ZA asks where the source pair relation is lost. It compares matched
artifacts across the available chain:

  source feedback geometry from 49R,
  candidate-time C restart/readback from 49V/49X,
  second-generation no-feedback execute telemetry from 49Y,
  split-feedback geometry readback from 49Y/49Z.

This is classification-only. It does not run CUDA and does not change
simulation-v22-cuda.py. It can locate the earliest observed loss boundary under
the current recorded metrics; it cannot prove absence inside the exported C
checkpoint unless a checkpoint-local pair audit is added later.
"""


CLASSES = [
    {
        "class_id": "step49za_pair_relation_loss_boundary_classifier",
        "definition": "Classifies where a source pair-like relation is lost across source feedback, staged C restart, execute, and split-feedback readback.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZA",
    },
    {
        "class_id": "step49za_source_pair_relation_observed",
        "definition": "The source feedback row carries pair-like post-split geometry before staged C restart.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZA",
    },
    {
        "class_id": "step49za_pair_relation_not_readable_at_c_restart",
        "definition": "After candidate-time C restart, the row has readable early polarity but no current-metric pair relation or mature selector restoration.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZA",
    },
    {
        "class_id": "step49za_execute_event_reached_geometry_unclassified",
        "definition": "The no-feedback execute event is reached, but no independent no-feedback endpoint pair-geometry classifier has been run.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZA",
    },
    {
        "class_id": "step49za_split_feedback_does_not_recover_pair_relation",
        "definition": "Split-feedback readback remains non-pair-like after staged execute.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZA",
    },
    {
        "class_id": "step49za_earliest_observed_loss_at_staged_c_restart_readback",
        "definition": "The source pair relation is first absent in the immediate candidate-time C restart/readback classifier.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZA",
    },
    {
        "class_id": "step49za_checkpoint_local_pair_audit_needed_for_stronger_boundary",
        "definition": "A stricter claim requires direct classification of the exported C checkpoint or no-feedback endpoint, not only the restart/readback row.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZA",
    },
    {
        "class_id": "step49za_no_recurrent_polarity_generation_claim",
        "definition": "Step 49ZA is a boundary classifier and does not promote recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZA",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify where the Step 49 source pair relation is lost.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49r-outcomes", type=Path, default=SOURCE_49R_OUTCOMES)
    parser.add_argument("--source-49v-g2-manifest", type=Path, default=SOURCE_49V_G2_MANIFEST)
    parser.add_argument("--source-49x-rows", type=Path, default=SOURCE_49X_ROWS)
    parser.add_argument("--source-49y-no-feedback", type=Path, default=SOURCE_49Y_NO_FEEDBACK)
    parser.add_argument("--source-49z-rows", type=Path, default=SOURCE_49Z_ROWS)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49za_pair_relation_loss_boundary_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--resolved-separation-threshold", type=float, default=4.0)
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


def _pair_metrics(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row.get("pair_metrics") or {})


def _source_stage(source: dict[str, Any]) -> dict[str, Any]:
    metrics = _pair_metrics(source)
    return {
        "stage": "source_feedback_49r",
        "row_id": source.get("feedback_row_id"),
        "load_id": source.get("load_id"),
        "seed": source.get("seed"),
        "observed_class": source.get("observed_post_split_class"),
        "pair_like": bool(source.get("pair_like_observed")),
        "low_delta": bool(source.get("low_delta_observed")),
        "bipolar_transform_candidate": bool(metrics.get("step49b_bipolar_transform_candidate")),
        "polarity_multiplication_candidate": bool(metrics.get("step49b_polarity_multiplication_candidate")),
        "local_pair_multiplicity": bool(metrics.get("local_pair_multiplicity")),
        "local_pair_count_max": int(metrics.get("local_pair_count_max") or 0),
        "component_count_max": int(metrics.get("component_count_max") or 0),
        "peak_delta_magnitude_max": _finite(metrics.get("peak_delta_magnitude_max")),
    }


def _c_restart_stage(row49x: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    polarity = row49x.get("polarity") or {}
    neck = row49x.get("neck_metric") or {}
    principal_sep = _finite(polarity.get("principal_lobe_separation_px"))
    divergence_sep = _finite(polarity.get("divergence_lobe_separation_px"))
    max_sep = max(principal_sep, divergence_sep)
    readable = bool(polarity.get("readable_early_polarity"))
    # 49X has no local-pair component classifier. This proxy only determines
    # whether pair structure is readable in the available C-restart metrics.
    pair_readable_proxy = (
        readable
        and str(row49x.get("inherited_lineage_prepare_pool_role")) == "non_resolved_neck_selector_pool"
        and max_sep >= float(args.resolved_separation_threshold)
        and str(row49x.get("observed_pre_split_axis") or "").startswith("mature_")
    )
    if pair_readable_proxy:
        relation_class = "pair_relation_proxy_readable_at_c_restart"
    elif readable:
        relation_class = "early_polarity_without_pair_relation_readback"
    else:
        relation_class = "c_restart_pair_relation_unreadable"
    return {
        "stage": "candidate_time_c_restart_49x",
        "candidate_id": row49x.get("candidate_id"),
        "early_c_restart_class": row49x.get("early_c_restart_class"),
        "generation_local_role": row49x.get("generation_local_prepare_pool_role"),
        "inherited_lineage_role": row49x.get("inherited_lineage_prepare_pool_role"),
        "observed_pre_split_axis": row49x.get("observed_pre_split_axis"),
        "readable_early_polarity": readable,
        "pair_relation_readable_proxy": pair_readable_proxy,
        "relation_class": relation_class,
        "principal_lobe_separation_px": principal_sep,
        "divergence_lobe_separation_px": divergence_sep,
        "neck_distance_px": _finite(neck.get("neck_distance_px")),
        "neck_lobe_separation_px": _finite(neck.get("lobe_separation_px")),
        "selector_score": _finite(row49x.get("selector_score")),
    }


def _execute_stage(row49y_no_feedback: dict[str, Any] | None) -> dict[str, Any]:
    if not row49y_no_feedback:
        return {
            "stage": "second_generation_no_feedback_execute_49y",
            "execute_reached": False,
            "geometry_classified": False,
            "relation_class": "no_feedback_execute_missing",
        }
    executed = int(row49y_no_feedback.get("executed_split_count") or 0) > 0
    return {
        "stage": "second_generation_no_feedback_execute_49y",
        "row_id": row49y_no_feedback.get("row_id"),
        "execute_reached": executed,
        "executed_split_count": int(row49y_no_feedback.get("executed_split_count") or 0),
        "executed_split_steps": row49y_no_feedback.get("executed_split_steps") or [],
        "prepare_hash_steps": row49y_no_feedback.get("prepare_hash_steps") or [],
        "geometry_classified": False,
        "relation_class": (
            "execute_event_reached_geometry_unclassified"
            if executed
            else "execute_event_not_reached"
        ),
    }


def _feedback_stage(row49z: dict[str, Any]) -> dict[str, Any]:
    metrics = _pair_metrics(row49z)
    pair_like = bool(row49z.get("pair_like_observed"))
    bipolar = bool(metrics.get("step49b_bipolar_transform_candidate"))
    single_bipolar = bool(row49z.get("single_bipolar_resolution_observed"))
    if pair_like:
        relation_class = "pair_relation_recovered_at_split_feedback"
    elif single_bipolar or bipolar:
        relation_class = "pair_relation_absent_single_bipolar_scar"
    else:
        relation_class = "pair_relation_absent_unresolved_scar"
    return {
        "stage": "split_feedback_readback_49y_49z",
        "row_id": row49z.get("feedback_row_id"),
        "observed_class": row49z.get("observed_post_split_class"),
        "scar_transform_class": row49z.get("scar_transform_class"),
        "pair_like": pair_like,
        "low_delta": bool(row49z.get("low_delta_observed")),
        "bipolar_transform_candidate": bipolar,
        "polarity_multiplication_candidate": bool(metrics.get("step49b_polarity_multiplication_candidate")),
        "local_pair_multiplicity": bool(metrics.get("local_pair_multiplicity")),
        "local_pair_count_max": int(metrics.get("local_pair_count_max") or 0),
        "component_count_max": int(metrics.get("component_count_max") or 0),
        "peak_delta_magnitude_max": _finite(metrics.get("peak_delta_magnitude_max")),
        "relation_class": relation_class,
    }


def _boundary_class(stages: dict[str, dict[str, Any]], *, source_pair_like: bool) -> str:
    if not source_pair_like:
        return "control_no_source_pair_relation"
    c_stage = stages["candidate_time_c_restart_49x"]
    execute_stage = stages["second_generation_no_feedback_execute_49y"]
    feedback_stage = stages["split_feedback_readback_49y_49z"]
    if not bool(c_stage.get("pair_relation_readable_proxy")):
        return "earliest_observed_loss_at_candidate_time_c_restart_readback"
    if not bool(execute_stage.get("geometry_classified")):
        return "loss_boundary_between_c_restart_and_split_feedback_execute_unresolved"
    if not bool(feedback_stage.get("pair_like")):
        return "loss_observed_at_split_feedback_readback"
    return "pair_relation_preserved_through_staged_feedback"


def _classify_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    r_rows = {str(row.get("feedback_row_id")): row for row in _load_jsonl(args.source_49r_outcomes)}
    v_runs = {str(row.get("row_id")): row for row in (_load_json(args.source_49v_g2_manifest).get("runs") or [])}
    x_rows = {str(row.get("candidate_id")): row for row in _load_jsonl(args.source_49x_rows)}
    y_no_feedback = {
        str(row.get("source_prepare_row_id")): row for row in _load_jsonl(args.source_49y_no_feedback)
    }
    z_rows = _load_jsonl(args.source_49z_rows)

    rows: list[dict[str, Any]] = []
    for z_row in z_rows:
        candidate_id = str(z_row.get("candidate_id"))
        x_row = x_rows.get(candidate_id, {})
        v_row = v_runs.get(str(x_row.get("source_run_row_id")), {})
        source_feedback_id = str(v_row.get("source_feedback_row_id") or "")
        source = r_rows.get(source_feedback_id, {})
        stages = {
            "source_feedback_49r": _source_stage(source),
            "candidate_time_c_restart_49x": _c_restart_stage(x_row, args),
            "second_generation_no_feedback_execute_49y": _execute_stage(y_no_feedback.get(candidate_id)),
            "split_feedback_readback_49y_49z": _feedback_stage(z_row),
        }
        source_pair_like = bool(stages["source_feedback_49r"].get("pair_like"))
        boundary = _boundary_class(stages, source_pair_like=source_pair_like)
        rows.append(
            {
                "candidate_id": candidate_id,
                "selection_role": z_row.get("selection_role"),
                "early_c_restart_class": z_row.get("early_c_restart_class"),
                "load_id": z_row.get("load_id"),
                "seed": z_row.get("seed"),
                "source_feedback_row_id": source_feedback_id,
                "source_generation1_prepare_step": v_row.get("source_generation1_prepare_step"),
                "source_generation1_candidate_step": v_row.get("source_generation1_candidate_step"),
                "stages": stages,
                "boundary_class": boundary,
                "source_pair_relation_observed": source_pair_like,
                "c_restart_pair_relation_readable_proxy": bool(
                    stages["candidate_time_c_restart_49x"].get("pair_relation_readable_proxy")
                ),
                "no_feedback_execute_reached": bool(
                    stages["second_generation_no_feedback_execute_49y"].get("execute_reached")
                ),
                "no_feedback_geometry_classified": bool(
                    stages["second_generation_no_feedback_execute_49y"].get("geometry_classified")
                ),
                "split_feedback_pair_relation_observed": bool(
                    stages["split_feedback_readback_49y_49z"].get("pair_like")
                ),
                "split_feedback_single_bipolar_observed": (
                    stages["split_feedback_readback_49y_49z"]["relation_class"]
                    == "pair_relation_absent_single_bipolar_scar"
                ),
                "claim_boundary_note": (
                    "Earliest observed loss is based on available restart/readback metrics. "
                    "A direct exported-checkpoint or no-feedback endpoint pair audit would be required "
                    "to separate checkpoint storage from immediate C-restart dynamics."
                ),
            }
        )

    source_pair_rows = [row for row in rows if bool(row["source_pair_relation_observed"])]
    control_rows = [row for row in rows if not bool(row["source_pair_relation_observed"])]
    boundary_counts = Counter(str(row["boundary_class"]) for row in rows)
    source_boundary_counts = Counter(str(row["boundary_class"]) for row in source_pair_rows)
    role_counts = Counter(str(row["selection_role"]) for row in rows)
    stage_relation_counts = {
        "source_feedback_49r": Counter(
            "pair_relation_observed" if bool(row["stages"]["source_feedback_49r"].get("pair_like")) else "no_source_pair_relation"
            for row in rows
        ),
        "candidate_time_c_restart_49x": Counter(
            str(row["stages"]["candidate_time_c_restart_49x"].get("relation_class")) for row in rows
        ),
        "second_generation_no_feedback_execute_49y": Counter(
            str(row["stages"]["second_generation_no_feedback_execute_49y"].get("relation_class")) for row in rows
        ),
        "split_feedback_readback_49y_49z": Counter(
            str(row["stages"]["split_feedback_readback_49y_49z"].get("relation_class")) for row in rows
        ),
    }

    c_restart_seps = [
        float(row["stages"]["candidate_time_c_restart_49x"].get("principal_lobe_separation_px") or 0.0)
        for row in source_pair_rows
    ]
    aggregate = {
        "row_count": len(rows),
        "source_pair_relation_rows": len(source_pair_rows),
        "control_rows_without_source_pair_relation": len(control_rows),
        "boundary_class_counts": dict(sorted(boundary_counts.items())),
        "source_pair_boundary_class_counts": dict(sorted(source_boundary_counts.items())),
        "selection_role_counts": dict(sorted(role_counts.items())),
        "stage_relation_counts": {
            key: dict(sorted(counter.items())) for key, counter in stage_relation_counts.items()
        },
        "source_pair_rows_with_c_restart_pair_readable_proxy": sum(
            1 for row in source_pair_rows if bool(row["c_restart_pair_relation_readable_proxy"])
        ),
        "source_pair_rows_with_no_feedback_execute_reached": sum(
            1 for row in source_pair_rows if bool(row["no_feedback_execute_reached"])
        ),
        "source_pair_rows_with_split_feedback_pair_relation": sum(
            1 for row in source_pair_rows if bool(row["split_feedback_pair_relation_observed"])
        ),
        "source_pair_rows_with_split_feedback_single_bipolar": sum(
            1 for row in source_pair_rows if bool(row["split_feedback_single_bipolar_observed"])
        ),
        "source_pair_c_restart_principal_lobe_separation_median": _safe_median(c_restart_seps),
        "claim_boundary": (
            "Step 49ZA can locate the earliest observed loss in recorded metrics, but it cannot "
            "separate exported-checkpoint representation from immediate C-restart dynamics without "
            "a checkpoint-local pair audit."
        ),
    }
    return rows, aggregate


def _post_result_classification(aggregate: dict[str, Any]) -> dict[str, Any]:
    source_rows = int(aggregate.get("source_pair_relation_rows") or 0)
    c_readable = int(aggregate.get("source_pair_rows_with_c_restart_pair_readable_proxy") or 0)
    split_pair = int(aggregate.get("source_pair_rows_with_split_feedback_pair_relation") or 0)
    split_single = int(aggregate.get("source_pair_rows_with_split_feedback_single_bipolar") or 0)
    execute_reached = int(aggregate.get("source_pair_rows_with_no_feedback_execute_reached") or 0)
    return {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "source_pair_relation": {
            "class": "source_pair_relation_observed" if source_rows else "source_pair_relation_not_in_panel",
            "rows": source_rows,
        },
        "c_restart_boundary": {
            "class": (
                "pair_relation_not_readable_at_c_restart"
                if source_rows and c_readable == 0
                else "pair_relation_partially_readable_at_c_restart"
            ),
            "source_pair_rows": source_rows,
            "c_restart_pair_readable_rows": c_readable,
        },
        "execute_boundary": {
            "class": (
                "execute_event_reached_geometry_unclassified"
                if source_rows and execute_reached == source_rows
                else "execute_event_incomplete_or_missing"
            ),
            "source_pair_execute_rows": execute_reached,
        },
        "split_feedback_boundary": {
            "class": (
                "split_feedback_does_not_recover_pair_relation"
                if source_rows and split_pair == 0
                else "split_feedback_pair_relation_present"
            ),
            "source_pair_rows": source_rows,
            "split_feedback_pair_rows": split_pair,
            "split_feedback_single_bipolar_rows": split_single,
        },
        "loss_boundary": {
            "class": (
                "earliest_observed_loss_at_staged_c_restart_readback"
                if source_rows and c_readable == 0
                else "loss_boundary_requires_more_geometry_classification"
            )
        },
        "claim_boundary": {
            "class": "checkpoint_local_pair_audit_needed_for_stronger_boundary",
            "native_recurrent_execute_promoted": False,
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
    out["schema_name"] = "P30Step49ZAPairRelationLossBoundaryClassifierLadderV45"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49za_pair_relation_loss_boundary_classifier"
    out["classes"] = classes
    out["step49za_ladder"] = [
        "source_pair_relation_observed",
        "candidate_time_c_restart_readback",
        "second_generation_execute_event",
        "split_feedback_readback",
        "pair_relation_loss_boundary",
        "checkpoint_local_pair_audit_future",
        "recurrent_polarity_generating_regime_future",
    ]
    return out


def _make_summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    rows, aggregate = _classify_rows(args)
    post = _post_result_classification(aggregate)
    source_rows = int(aggregate["source_pair_relation_rows"])
    c_readable = int(aggregate["source_pair_rows_with_c_restart_pair_readable_proxy"])
    split_pair = int(aggregate["source_pair_rows_with_split_feedback_pair_relation"])
    if source_rows and c_readable == 0 and split_pair == 0:
        verdict = "step49za_pair_relation_earliest_observed_loss_at_staged_c_restart_readback_non_promoting"
    else:
        verdict = "step49za_pair_relation_loss_boundary_unresolved_non_promoting"

    interpretation = (
        "Step 49ZA compares the matched 49R -> 49X -> 49Y/49Z chain. "
        f"{source_rows} source rows carried pair-like geometry before staged C restart. "
        f"{c_readable} / {source_rows} of those source-pair rows had a pair-readable proxy "
        "in the immediate candidate-time C restart/readback classifier. "
        f"{aggregate['source_pair_rows_with_no_feedback_execute_reached']} / {source_rows} reached the "
        "second-generation no-feedback execute event, but that leg has telemetry only and no independent "
        "endpoint pair-geometry classifier. "
        f"{split_pair} / {source_rows} recovered pair-like geometry under split-feedback readback; "
        f"{aggregate['source_pair_rows_with_split_feedback_single_bipolar']} / {source_rows} became "
        "single-bipolar scars instead. "
        "Under the current recorded metrics, the earliest observed loss of the source pair relation is therefore "
        "the candidate-time C restart/readback boundary. The stronger boundary is not 'the checkpoint contains no pair relation'; "
        "it is 'the first readable staged row after C-only restart no longer presents the pair relation to the current classifier.'"
    )

    summary = {
        "schema_name": "P30Step49ZAPairRelationLossBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "classification_only_source_to_staged_pair_relation_boundary",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "source_steps": ["49R", "49V", "49X", "49Y", "49Z"],
            "resolved_separation_threshold": float(args.resolved_separation_threshold),
        },
        "sources": {
            "source_49r_outcomes": _rel(args.source_49r_outcomes),
            "source_49v_g2_manifest": _rel(args.source_49v_g2_manifest),
            "source_49x_rows": _rel(args.source_49x_rows),
            "source_49y_no_feedback": _rel(args.source_49y_no_feedback),
            "source_49z_rows": _rel(args.source_49z_rows),
        },
        "aggregate": aggregate,
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "earliest_observed_loss_boundary": post["loss_boundary"]["class"],
            "source_pair_relation_preserved_to_c_restart_readback": bool(source_rows and c_readable == source_rows),
            "source_pair_relation_recovered_at_split_feedback": bool(source_rows and split_pair > 0),
            "checkpoint_local_pair_audit_needed": True,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; classification-only source-to-staged boundary audit. No CUDA, no v22 modification, "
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
            "If a stronger boundary is needed, run a checkpoint-local or no-feedback endpoint pair audit: "
            "classify the exported candidate-time C checkpoint and the matched no-feedback execute endpoint with the "
            "same local-pair geometry classifier. Otherwise treat the pair relation as lost at the staged C restart "
            "readback boundary under current metrics and redesign the staged object around preserving or regenerating pair structure."
        ),
    }
    return summary, _build_ladder(_load_json(args.source_ladder)), rows


def _summary_md(summary: dict[str, Any]) -> str:
    aggregate = summary["aggregate"]
    lines = [
        "# P30 Step 49ZA - Pair Relation Loss Boundary Classifier",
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
        "",
        "The result locates the earliest observed loss under recorded metrics.",
        "It does not prove that the exported checkpoint itself contains no pair relation.",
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
    manifest["date"] = "2026-05-26"
    manifest["latest_p30_extension_step"] = "49ZA"
    manifest["latest_p30_extension_result"] = {
        "step": "49ZA",
        "name": "Pair Relation Loss Boundary Classifier",
        "runner": "experiments/scripts/p30_run_step49za_pair_relation_loss_boundary_classifier.py",
        "output_root": "outputs/p30/step49za-pair-relation-loss-boundary-classifier-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "classification_only": True,
        },
        "classification": summary["post_result_classification"],
        "interpretation": summary["classification"]["result_interpretation"],
        "claim_boundary": summary["claim_boundary"],
    }
    manifest["next_recommended_executable_step"] = summary["next_recommended_step"]
    manifest["next_recommended_executable_output_root"] = "to_be_defined_after_step49za"
    manifest["next_recommended_experiment_shape"] = "checkpoint-local or no-feedback endpoint pair audit"
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, ladder, classified_rows = _make_summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49za_classification_ladder_v45.json", ladder)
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
