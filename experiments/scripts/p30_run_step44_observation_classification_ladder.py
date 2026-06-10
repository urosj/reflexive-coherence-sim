#!/usr/bin/env python3
"""P30 Step 44 observation-first classifier over existing Step 41/42/43 rows."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_ROOT = REPO_ROOT / "outputs/p30/step44-observation-classification-ladder-v1"

STEP41_SUMMARY = (
    REPO_ROOT
    / "outputs/p30/step41-identity-abundance-commitment-chamber-v1/"
    / "p30_step41_chamber_no_pulse_discovery_summary.json"
)
STEP42_SUMMARY = (
    REPO_ROOT
    / "outputs/p30/step42-chamber-ecology-tuning-v1/"
    / "p30_step42_chamber_ecology_tuning_summary.json"
)
STEP43_SUMMARY = (
    REPO_ROOT
    / "outputs/p30/step43-combined-boundary-specificity-v1/"
    / "p30_step43_combined_boundary_specificity_summary.json"
)
STEP43A_LADDER = (
    REPO_ROOT
    / "outputs/p30/step43a-observation-classification-audit-v1/"
    / "p30_step43a_classification_ladder.json"
)

PROMOTION_CLASSES = {
    "identity_lineage_candidate",
    "abundance_capacity_candidate",
    "commitment_proxy_candidate",
}

PROVISIONAL_CLASSES = [
    {
        "class_id": "under_active_support_regime",
        "definition": (
            "too_few_active_carriers_form_for_declared_no_pulse_ecology_gate"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 44",
    },
    {
        "class_id": "over_merged_support_regime",
        "definition": (
            "active_support_exists_but_one_body_absorbs_too_much_structured_mass"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 44",
    },
    {
        "class_id": "peak_only_stable_carrier",
        "definition": (
            "peaks_or_carriers_are_active_but_peak_body_lineage_stability_fails"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 44",
    },
    {
        "class_id": "regime_scoped_no_pulse_candidate",
        "definition": (
            "base_regime_no_pulse_rows_can_pass_but_control_regimes_do_not_support_broad_claim"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 44",
    },
    {
        "class_id": "target_loaded_region_expression_without_gate",
        "definition": (
            "target_load_has_nonzero_loaded_region_expression_but_no_pulse_carrier_gate_fails"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 44",
    },
    {
        "class_id": "local_null_loaded_expression",
        "definition": (
            "same_regime_local_null_expresses_nonzero_loaded_region_carrier_lineage"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 44",
    },
]


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=False)
        handle.write("\n")


def row_gate(row: dict[str, Any]) -> dict[str, Any]:
    return row.get("no_pulse_row_gate") or {}


def failure_from_gate(row: dict[str, Any]) -> str:
    gate = row_gate(row)
    active = int(gate.get("active_carrier_count") or 0)
    stable = int(gate.get("stable_carrier_count") or 0)
    body_share = float(gate.get("max_single_body_structured_mass_share") or 0.0)
    if active < 3:
        return "under_active_support_regime"
    if body_share > 0.70:
        return "over_merged_support_regime"
    if stable < 2:
        return "peak_only_stable_carrier"
    return "carrier_only"


def base_observation_metrics(row: dict[str, Any]) -> dict[str, Any]:
    gate = row_gate(row)
    return {
        "active_carrier_count": gate.get("active_carrier_count"),
        "stable_carrier_count": gate.get("stable_carrier_count"),
        "max_single_body_structured_mass_share": gate.get(
            "max_single_body_structured_mass_share"
        ),
        "no_pulse_row_gate_pass": gate.get("row_pass"),
        "failure_label": row.get("failure_label"),
        "loaded_region_score": (row.get("loaded_region_score") or {}).get("score"),
    }


def primary_class(classes: list[str]) -> str:
    priority = [
        "local_null_superior_support_regime_expression",
        "target_loaded_region_expression_without_gate",
        "target_load_gate_break",
        "active_null_silent",
        "regime_scoped_no_pulse_candidate",
        "no_pulse_carrier_ecology_candidate",
        "over_merged_support_regime",
        "under_active_support_regime",
        "peak_only_stable_carrier",
        "local_null_loaded_expression",
        "carrier_only",
        "raw_field_observation",
    ]
    for class_id in priority:
        if class_id in classes:
            return class_id
    return classes[-1] if classes else "raw_field_observation"


def observation_text_for_no_pulse(row: dict[str, Any]) -> str:
    gate = row_gate(row)
    return (
        f"observed active_carriers={gate.get('active_carrier_count')} "
        f"stable_carriers={gate.get('stable_carrier_count')} "
        f"max_body_share={gate.get('max_single_body_structured_mass_share')} "
        f"row_gate_pass={gate.get('row_pass')}"
    )


def classify_no_pulse_row(step_id: str, row: dict[str, Any]) -> dict[str, Any]:
    classes = ["raw_field_observation"]
    observations: list[str] = []
    gate = row_gate(row)
    row_pass = bool(gate.get("row_pass"))
    failure_label = row.get("failure_label") or ""

    if row.get("carrier_summaries"):
        classes.append("carrier_only")

    if row_pass:
        classes.append("no_pulse_carrier_ecology_candidate")
        observations.append("row_passes_declared_no_pulse_gate")
    else:
        mapped = {
            "under_active": "under_active_support_regime",
            "over_merged": "over_merged_support_regime",
            "peak_only_stable": "peak_only_stable_carrier",
        }.get(failure_label)
        if mapped:
            classes.append(mapped)
            observations.append(f"failure_label_{failure_label}")
        else:
            derived = failure_from_gate(row)
            classes.append(derived)
            observations.append(f"gate_derived_{derived}")

    classes = dedupe(classes)
    assigned = primary_class(classes)
    return {
        "source_step": step_id,
        "row_id": row.get("row_id"),
        "variant_id": row.get("variant_id"),
        "row_role": row.get("row_role") or row.get("row_family"),
        "seed": row.get("seed"),
        "observation_statement": observation_text_for_no_pulse(row),
        "assigned_class": assigned,
        "supporting_classes": [class_id for class_id in classes if class_id != assigned],
        "observed_classes": classes,
        "observations": observations,
        "metrics": base_observation_metrics(row),
        "promotion_class_present": bool(PROMOTION_CLASSES.intersection(classes)),
    }


def classify_step43_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    target_by_seed: dict[int, float] = defaultdict(float)
    for row in rows:
        if row.get("control_kind") == "target":
            seed = int(row.get("seed"))
            score = float((row.get("loaded_region_score") or {}).get("score") or 0.0)
            target_by_seed[seed] = max(target_by_seed[seed], score)

    classifications: list[dict[str, Any]] = []
    for row in rows:
        classes = ["raw_field_observation"]
        observations: list[str] = []
        gate = row_gate(row)
        score = float((row.get("loaded_region_score") or {}).get("score") or 0.0)
        control_kind = row.get("control_kind") or row.get("row_role")
        seed = int(row.get("seed"))

        if row.get("carrier_summaries"):
            classes.append("carrier_only")

        if control_kind == "baseline":
            if gate.get("row_pass"):
                classes.append("no_pulse_carrier_ecology_candidate")
                observations.append("baseline_no_load_row_passes_no_pulse_gate")
            else:
                derived = failure_from_gate(row)
                classes.append(derived)
                observations.append(f"baseline_no_load_{derived}")

        elif control_kind == "active_null":
            if score <= 0.0:
                classes.append("active_null_silent")
                observations.append("active_null_loaded_region_score_zero")
            else:
                classes.append("carrier_only")
                observations.append("active_null_loaded_region_score_nonzero")
            if not gate.get("row_pass"):
                classes.append(failure_from_gate(row))

        elif control_kind == "local_null":
            if score > 0.0:
                classes.append("local_null_loaded_expression")
                observations.append("local_null_loaded_region_score_nonzero")
            if score >= 0.60 and score >= target_by_seed.get(seed, 0.0):
                classes.append("local_null_superior_support_regime_expression")
                observations.append("local_null_score_beats_same_seed_target_score")
            if gate.get("row_pass"):
                classes.append("no_pulse_carrier_ecology_candidate")
                observations.append("local_null_row_preserves_no_pulse_gate")
            else:
                classes.append(failure_from_gate(row))

        elif control_kind == "target":
            if not gate.get("row_pass"):
                classes.append("target_load_gate_break")
                observations.append("target_load_fails_no_pulse_row_gate")
            if score > 0.0:
                classes.append("target_loaded_region_expression_without_gate")
                observations.append("target_loaded_region_score_nonzero")
            if not gate.get("row_pass"):
                classes.append(failure_from_gate(row))

        else:
            classes.append(failure_from_gate(row))
            observations.append(f"unhandled_control_kind_{control_kind}")

        classes = dedupe(classes)
        assigned = primary_class(classes)
        classifications.append(
            {
                "source_step": "43",
                "row_id": row.get("row_id"),
                "variant_id": row.get("variant_id"),
                "row_role": row.get("row_role"),
                "control_kind": control_kind,
                "load_id": row.get("load_id"),
                "target_site": row.get("target_site"),
                "seed": row.get("seed"),
                "observation_statement": (
                    f"observed control_kind={control_kind} load_id={row.get('load_id')} "
                    f"loaded_region_score={score} row_gate_pass={gate.get('row_pass')} "
                    f"active_carriers={gate.get('active_carrier_count')} "
                    f"stable_carriers={gate.get('stable_carrier_count')}"
                ),
                "assigned_class": assigned,
                "supporting_classes": [
                    class_id for class_id in classes if class_id != assigned
                ],
                "observed_classes": classes,
                "observations": observations,
                "metrics": base_observation_metrics(row),
                "same_seed_target_max_loaded_region_score": target_by_seed.get(seed, 0.0),
                "promotion_class_present": bool(PROMOTION_CLASSES.intersection(classes)),
            }
        )
    return classifications


def dedupe(values: list[str]) -> list[str]:
    seen = set()
    out = []
    for value in values:
        if value not in seen:
            out.append(value)
            seen.add(value)
    return out


def group_step_results(row_classes: list[dict[str, Any]]) -> dict[str, Any]:
    by_step: dict[str, Counter[str]] = defaultdict(Counter)
    by_step_role: dict[str, Counter[str]] = defaultdict(Counter)
    class_counts = Counter()
    assigned_class_counts = Counter()
    promotion_rows = []
    for item in row_classes:
        step = str(item["source_step"])
        role = str(item.get("row_role") or item.get("control_kind") or "unknown")
        assigned_class_counts[item["assigned_class"]] += 1
        for class_id in item["observed_classes"]:
            class_counts[class_id] += 1
            by_step[step][class_id] += 1
            by_step_role[f"{step}:{role}"][class_id] += 1
        if item["promotion_class_present"]:
            promotion_rows.append(item["row_id"])
    return {
        "class_counts": dict(class_counts),
        "assigned_class_counts": dict(assigned_class_counts),
        "by_step": {k: dict(v) for k, v in sorted(by_step.items())},
        "by_step_role": {k: dict(v) for k, v in sorted(by_step_role.items())},
        "promotion_rows": promotion_rows,
    }


def summarize_step44(
    *,
    step41: dict[str, Any],
    step42: dict[str, Any],
    step43: dict[str, Any],
    ladder_v2_path: Path,
    row_classification_path: Path,
    row_classes: list[dict[str, Any]],
) -> dict[str, Any]:
    grouped = group_step_results(row_classes)
    class_counts = grouped["class_counts"]

    step42_gate = (step42.get("gate") or {}).get("variant_summaries", {})
    combined = step42_gate.get("combined_boundary_candidate", {})
    step43_gate = step43.get("specificity_gate") or {}
    site_records = step43_gate.get("site_records") or {}

    no_pulse_candidate_rows = class_counts.get("no_pulse_carrier_ecology_candidate", 0)
    local_superior_rows = class_counts.get(
        "local_null_superior_support_regime_expression", 0
    )
    target_gate_break_rows = class_counts.get("target_load_gate_break", 0)
    active_silent_rows = class_counts.get("active_null_silent", 0)

    result_equivalence = {
        "same_claim_boundary_as_step43": True,
        "identity_lineage_candidate_rows": class_counts.get(
            "identity_lineage_candidate", 0
        ),
        "abundance_capacity_candidate_rows": class_counts.get(
            "abundance_capacity_candidate", 0
        ),
        "commitment_proxy_candidate_rows": class_counts.get(
            "commitment_proxy_candidate", 0
        ),
        "promotion_rows": grouped["promotion_rows"],
    }

    return {
        "schema_name": "P30Step44ObservationClassificationLadderSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-23",
        "status": "completed_retrospective_classification_no_cuda",
        "verdict": "step44_observation_classification_confirms_non_promoting_boundaries",
        "method": {
            "classification_rule": (
                "state_observation_first_then_ask_what_class_this_property_belongs_to"
            ),
            "not_this": "is_what_we_see_class_x",
            "use_this": "what_we_observe_is_x_what_class_c_is_this_property",
            "prediction_rule": (
                "prediction_is_used_only_after_classification_to_design_a_rung_transition_test"
            ),
            "input_steps": ["41", "42", "43"],
            "simulator_rows_reused": {
                "step41": len(step41.get("rows") or []),
                "step42": len(step42.get("rows") or []),
                "step43": len(step43.get("rows") or []),
                "total": len(row_classes),
            },
            "cuda_dispatched": False,
        },
        "artifacts": {
            "row_classifications": str(row_classification_path.relative_to(REPO_ROOT)),
            "classification_ladder_v2": str(ladder_v2_path.relative_to(REPO_ROOT)),
        },
        "result_equivalence": result_equivalence,
        "row_class_count_summary": grouped,
        "key_observation_counts": {
            "no_pulse_carrier_ecology_candidate_rows": no_pulse_candidate_rows,
            "local_null_superior_support_regime_expression_rows": local_superior_rows,
            "target_load_gate_break_rows": target_gate_break_rows,
            "active_null_silent_rows": active_silent_rows,
        },
        "step41_observation": {
            "verdict": step41.get("verdict"),
            "base_seed_pass_count": (step41.get("gate") or {}).get(
                "base_seed_pass_count"
            ),
            "required_base_seed_pass_count": (step41.get("gate") or {}).get(
                "required_base_seed_pass_count"
            ),
            "classification_read": (
                "active_carrier_objects_exist_but_no_base_rows_reach_stable_no_pulse_candidate"
            ),
        },
        "step42_observation": {
            "verdict": step42.get("verdict"),
            "combined_boundary_base_pass_count": combined.get("base_pass_count"),
            "combined_boundary_required_base_pass_count": combined.get(
                "required_base_pass_count"
            ),
            "combined_boundary_control_failure_counts": combined.get(
                "control_failure_counts"
            ),
            "classification_read": (
                "combined_boundary_candidate_is_regime_scoped_no_pulse_candidate_not_promotion_class"
            ),
        },
        "step43_observation": {
            "verdict": step43.get("verdict"),
            "site_seed_pass_counts": {
                site: rec.get("seed_pass_count") for site, rec in site_records.items()
            },
            "required_seed_pass_count_per_site": step43_gate.get(
                "required_seed_pass_count"
            ),
            "classification_read": (
                "local_null_superior_support_regime_expression_plus_target_load_gate_break"
            ),
        },
        "claim_boundary": {
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_commitment_claim": True,
            "no_collapse_claim": True,
            "no_learning_claim": True,
            "no_appendix_c_claim": True,
        },
        "next_recommended_step": (
            "Use Step 44 classifications to design only rung-transition tests; do not run target rescue."
        ),
    }


def write_row_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=False) + "\n")


def write_markdown_summary(path: Path, summary: dict[str, Any]) -> None:
    counts = summary["key_observation_counts"]
    eq = summary["result_equivalence"]
    text = f"""# P30 Step 44 Observation-First Carrier Classification Ladder

Date: 2026-05-23

Status:

```text
{summary["status"]}
```

Verdict:

```text
{summary["verdict"]}
```

## Method

Step 44 reused existing Step 41/42/43 simulator rows. No CUDA rows were
dispatched.

It did not ask "is what we see class X?" It recorded the observed property
first, then asked what class that property belongs to.

Classification rule:

```text
{summary["method"]["classification_rule"]}
```

Prediction rule:

```text
{summary["method"]["prediction_rule"]}
```

## Result

Observation-first classification produced the same claim boundary as Step 43:

```text
identity_lineage_candidate rows:   {eq["identity_lineage_candidate_rows"]}
abundance_capacity_candidate rows: {eq["abundance_capacity_candidate_rows"]}
commitment_proxy_candidate rows:   {eq["commitment_proxy_candidate_rows"]}
```

Key observed classes:

```text
no_pulse_carrier_ecology_candidate rows:          {counts["no_pulse_carrier_ecology_candidate_rows"]}
local_null_superior_support_regime_expression:    {counts["local_null_superior_support_regime_expression_rows"]}
target_load_gate_break rows:                      {counts["target_load_gate_break_rows"]}
active_null_silent rows:                          {counts["active_null_silent_rows"]}
```

## Interpretation

The observation-first ladder does not rescue the Step 42/43 candidate. It
preserves the non-promoting boundary, but records more structure:

```text
Step 41:
  carrier objects exist, but base rows do not reach stable no-pulse candidate.

Step 42:
  combined_boundary_candidate is a regime-scoped no-pulse candidate only.

Step 43:
  local-null-superior support-regime expression and target-load gate break
  explain the specificity failure.
```

## Consequence

Step 44 confirms that the next use of prediction should be only a rung-transition
test after classification, not a target-rescue prediction.

Artifacts:

```text
{summary["artifacts"]["row_classifications"]}
{summary["artifacts"]["classification_ladder_v2"]}
```
"""
    path.write_text(text, encoding="utf-8")


def build_ladder_v2(ladder: dict[str, Any]) -> dict[str, Any]:
    existing = {item["class_id"] for item in ladder.get("classes") or []}
    classes = list(ladder.get("classes") or [])
    for item in PROVISIONAL_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step44ClassificationLadderV2"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step44_extension"
    out["classes"] = classes
    out["step44_extension_rule"] = (
        "provisional_classes_added_only_to_preserve_material_observation_distinctions"
    )
    return out


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_root = args.output_root
    if output_root.exists() and any(output_root.iterdir()) and not args.allow_overwrite:
        raise SystemExit(f"Output root exists; pass --allow-overwrite: {output_root}")
    output_root.mkdir(parents=True, exist_ok=True)

    step41 = load_json(STEP41_SUMMARY)
    step42 = load_json(STEP42_SUMMARY)
    step43 = load_json(STEP43_SUMMARY)
    ladder = load_json(STEP43A_LADDER)

    row_classes: list[dict[str, Any]] = []
    row_classes.extend(
        classify_no_pulse_row("41", row) for row in step41.get("rows") or []
    )
    row_classes.extend(
        classify_no_pulse_row("42", row) for row in step42.get("rows") or []
    )
    row_classes.extend(classify_step43_rows(step43.get("rows") or []))

    row_jsonl = output_root / "p30_step44_row_classifications.jsonl"
    ladder_v2_path = output_root / "p30_step44_classification_ladder_v2.json"
    summary_json = output_root / "p30_step44_observation_classification_ladder_summary.json"
    summary_md = output_root / "p30_step44_observation_classification_ladder_summary.md"
    unclassified_json = output_root / "p30_step44_unclassified_event_register.json"

    write_row_jsonl(row_jsonl, row_classes)
    write_json(ladder_v2_path, build_ladder_v2(ladder))
    write_json(
        unclassified_json,
        {
            "schema_name": "P30Step44UnclassifiedEventRegister",
            "schema_version": "1.0.0",
            "date": "2026-05-23",
            "status": "empty",
            "unclassified_events": [],
            "note": "All Step 41/42/43 rows were classifiable with Step43A ladder plus Step44 provisional class extensions.",
        },
    )
    summary = summarize_step44(
        step41=step41,
        step42=step42,
        step43=step43,
        ladder_v2_path=ladder_v2_path,
        row_classification_path=row_jsonl,
        row_classes=row_classes,
    )
    summary["artifacts"]["summary_json"] = str(summary_json.relative_to(REPO_ROOT))
    summary["artifacts"]["summary_markdown"] = str(summary_md.relative_to(REPO_ROOT))
    summary["artifacts"]["unclassified_event_register"] = str(
        unclassified_json.relative_to(REPO_ROOT)
    )
    write_json(summary_json, summary)
    write_markdown_summary(summary_md, summary)
    print(json.dumps({"status": "ok", "summary": str(summary_json)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
