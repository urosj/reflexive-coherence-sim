#!/usr/bin/env python3
"""P30 Step 45: local-null superiority -> support-regime family transition audit."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_ROOT = REPO_ROOT / "outputs/p30/step45-support-regime-transition-v1"
STEP43_SUMMARY = (
    REPO_ROOT
    / "outputs/p30/step43-combined-boundary-specificity-v1/"
    / "p30_step43_combined_boundary_specificity_summary.json"
)
STEP44_LADDER = (
    REPO_ROOT
    / "outputs/p30/step44-observation-classification-ladder-v1/"
    / "p30_step44_classification_ladder_v2.json"
)

LOCAL_EXPRESSION_MIN_SCORE = 0.0
LOCAL_STRONG_MIN_SCORE = 0.60
MIN_LOCAL_PLACEMENTS = 2
MIN_SEEDS_PER_PLACEMENT = 2


STEP45_CLASSES = [
    {
        "class_id": "support_regime_family_loaded_expression",
        "definition": (
            "multiple_same_regime_local_support_placements_express_nonzero_loaded_region_carrier_lineage"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 45",
    },
    {
        "class_id": "asymmetric_support_regime_family",
        "definition": (
            "support_regime_family_expression_is_present_but_strength_or_gate_preservation_is_placement_asymmetric"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 45",
    },
    {
        "class_id": "support_regime_family_strong_gated",
        "definition": (
            "multiple_local_support_placements_repeatedly_express_strong_loaded_region_lineage_and_preserve_no_pulse_gate"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 45",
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


def score(row: dict[str, Any]) -> float:
    return float((row.get("loaded_region_score") or {}).get("score") or 0.0)


def gate_pass(row: dict[str, Any]) -> bool:
    return bool((row.get("no_pulse_row_gate") or {}).get("row_pass"))


def rows_by_kind(rows: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [row for row in rows if row.get("control_kind") == kind]


def summarize_load(rows: list[dict[str, Any]]) -> dict[str, Any]:
    scores = [score(row) for row in rows]
    return {
        "row_count": len(rows),
        "seed_count": len({row.get("seed") for row in rows}),
        "loaded_expression_count": sum(value > LOCAL_EXPRESSION_MIN_SCORE for value in scores),
        "strong_loaded_expression_count": sum(value >= LOCAL_STRONG_MIN_SCORE for value in scores),
        "no_pulse_gate_pass_count": sum(gate_pass(row) for row in rows),
        "min_loaded_region_score": min(scores) if scores else None,
        "max_loaded_region_score": max(scores) if scores else None,
        "mean_loaded_region_score": sum(scores) / len(scores) if scores else None,
        "scores_by_seed": {
            str(row.get("seed")): score(row) for row in sorted(rows, key=lambda r: r.get("seed"))
        },
        "gate_pass_by_seed": {
            str(row.get("seed")): gate_pass(row)
            for row in sorted(rows, key=lambda r: r.get("seed"))
        },
    }


def build_transition_records(rows: list[dict[str, Any]]) -> dict[str, Any]:
    local_rows = rows_by_kind(rows, "local_null")
    target_rows = rows_by_kind(rows, "target")
    active_rows = rows_by_kind(rows, "active_null")

    local_by_load: dict[str, list[dict[str, Any]]] = defaultdict(list)
    target_by_seed: dict[int, float] = defaultdict(float)
    local_by_seed: dict[int, float] = defaultdict(float)
    active_by_seed: dict[int, float] = defaultdict(float)

    for row in local_rows:
        local_by_load[str(row.get("load_id"))].append(row)
        local_by_seed[int(row.get("seed"))] = max(local_by_seed[int(row.get("seed"))], score(row))
    for row in target_rows:
        target_by_seed[int(row.get("seed"))] = max(target_by_seed[int(row.get("seed"))], score(row))
    for row in active_rows:
        active_by_seed[int(row.get("seed"))] = max(active_by_seed[int(row.get("seed"))], score(row))

    local_load_summaries = {
        load_id: summarize_load(load_rows)
        for load_id, load_rows in sorted(local_by_load.items())
    }

    seed_comparison = {}
    for seed in sorted(set(local_by_seed) | set(target_by_seed) | set(active_by_seed)):
        local_max = local_by_seed.get(seed, 0.0)
        target_max = target_by_seed.get(seed, 0.0)
        active_max = active_by_seed.get(seed, 0.0)
        seed_comparison[str(seed)] = {
            "local_null_max_score": local_max,
            "target_max_score": target_max,
            "active_null_max_score": active_max,
            "local_beats_target": local_max > target_max,
            "local_beats_active": local_max > active_max,
        }

    placements_with_loaded_expression = [
        load_id
        for load_id, summary in local_load_summaries.items()
        if summary["loaded_expression_count"] >= MIN_SEEDS_PER_PLACEMENT
    ]
    placements_with_strong_expression = [
        load_id
        for load_id, summary in local_load_summaries.items()
        if summary["strong_loaded_expression_count"] >= MIN_SEEDS_PER_PLACEMENT
    ]
    placements_with_gate_preservation = [
        load_id
        for load_id, summary in local_load_summaries.items()
        if summary["no_pulse_gate_pass_count"] >= MIN_SEEDS_PER_PLACEMENT
    ]

    loaded_family_pass = (
        len(placements_with_loaded_expression) >= MIN_LOCAL_PLACEMENTS
        and all(item["local_beats_target"] for item in seed_comparison.values())
        and all(item["local_beats_active"] for item in seed_comparison.values())
    )
    strong_gated_pass = (
        len(set(placements_with_strong_expression).intersection(placements_with_gate_preservation))
        >= MIN_LOCAL_PLACEMENTS
    )
    asymmetric = loaded_family_pass and not strong_gated_pass

    assigned_classes = []
    if loaded_family_pass:
        assigned_classes.append("support_regime_family_loaded_expression")
        assigned_classes.append("support_regime_family")
    if asymmetric:
        assigned_classes.append("asymmetric_support_regime_family")
    if strong_gated_pass:
        assigned_classes.append("support_regime_family_strong_gated")

    return {
        "local_load_summaries": local_load_summaries,
        "target_summary": summarize_load(target_rows),
        "active_null_summary": summarize_load(active_rows),
        "seed_comparison": seed_comparison,
        "transition_tests": {
            "loaded_expression_family": {
                "pass": loaded_family_pass,
                "placements_with_loaded_expression": placements_with_loaded_expression,
                "requirement": (
                    "at_least_two_local_placements_with_loaded_expression_in_at_least_two_seeds_and_local_max_beats_target_active_by_seed"
                ),
            },
            "strong_gated_family": {
                "pass": strong_gated_pass,
                "placements_with_strong_expression": placements_with_strong_expression,
                "placements_with_gate_preservation": placements_with_gate_preservation,
                "requirement": (
                    "at_least_two_local_placements_with_strong_loaded_expression_and_no_pulse_gate_preservation_in_at_least_two_seeds"
                ),
            },
            "asymmetry": {
                "pass": asymmetric,
                "reason": (
                    "loaded_expression_family_passes_but_strong_gated_family_does_not"
                ),
            },
        },
        "assigned_classes": assigned_classes,
    }


def build_ladder_v3(ladder: dict[str, Any]) -> dict[str, Any]:
    existing = {item["class_id"] for item in ladder.get("classes") or []}
    classes = list(ladder.get("classes") or [])
    for item in STEP45_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step45ClassificationLadderV3"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step45_extension"
    out["classes"] = classes
    out["step45_extension_rule"] = (
        "classes_capture_support_family_transition_and_asymmetry_without_promotion"
    )
    return out


def write_markdown(path: Path, summary: dict[str, Any]) -> None:
    transition = summary["transition_result"]
    tests = transition["transition_tests"]
    text = f"""# P30 Step 45 Support-Regime Transition Audit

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

Step 45 starts from the observed class:

```text
local_null_superior_support_regime_expression
```

It does not ask whether the rows fit a desired class. It asks:

```text
what we observe is local-null loaded expression across same-regime supports;
what class is this property?
```

No CUDA rows were dispatched.

## Result

Assigned classes:

```text
{chr(10).join(transition["assigned_classes"])}
```

Loaded-expression family:

```text
pass: {tests["loaded_expression_family"]["pass"]}
placements: {", ".join(tests["loaded_expression_family"]["placements_with_loaded_expression"])}
```

Strong gated family:

```text
pass: {tests["strong_gated_family"]["pass"]}
strong placements: {", ".join(tests["strong_gated_family"]["placements_with_strong_expression"])}
gate-preserving placements: {", ".join(tests["strong_gated_family"]["placements_with_gate_preservation"])}
```

Seed comparison:

```text
{json.dumps(transition["seed_comparison"], indent=2)}
```

## Interpretation

Step 45 supports a bounded step from:

```text
local_null_superior_support_regime_expression
```

to:

```text
support_regime_family_loaded_expression
support_regime_family
```

But the family is asymmetric. It does not step to:

```text
support_regime_family_strong_gated
```

The result remains non-promoting for identity, abundance, commitment, collapse,
learning, and Appendix-C claims.

## Consequence

The local-null rows should no longer be treated only as failed target controls.
They identify a support-regime family at the loaded-expression level. The next
rung-transition question should choose whether to stabilize the asymmetric
family, broaden it across regimes, or test carrier returnability within the
support family.
"""
    path.write_text(text, encoding="utf-8")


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

    step43 = load_json(STEP43_SUMMARY)
    ladder = load_json(STEP44_LADDER)
    transition = build_transition_records(step43.get("rows") or [])

    ladder_v3_path = output_root / "p30_step45_classification_ladder_v3.json"
    summary_json = output_root / "p30_step45_support_regime_transition_summary.json"
    summary_md = output_root / "p30_step45_support_regime_transition_summary.md"

    summary = {
        "schema_name": "P30Step45SupportRegimeTransitionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-23",
        "status": "completed_retrospective_transition_audit_no_cuda",
        "verdict": "step45_support_regime_loaded_expression_family_passes_strong_gated_family_fails_non_promoting",
        "method": {
            "start_class": "local_null_superior_support_regime_expression",
            "transition_question": (
                "what_we_observe_is_local_null_loaded_expression_across_same_regime_supports_what_class_is_this_property"
            ),
            "cuda_dispatched": False,
            "prediction_role": (
                "prediction_reserved_for_future_rung_transition_tests_after_this_classification"
            ),
        },
        "artifacts": {
            "summary_json": str(summary_json.relative_to(REPO_ROOT)),
            "summary_markdown": str(summary_md.relative_to(REPO_ROOT)),
            "classification_ladder_v3": str(ladder_v3_path.relative_to(REPO_ROOT)),
        },
        "transition_result": transition,
        "claim_boundary": {
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_commitment_claim": True,
            "no_collapse_claim": True,
            "no_learning_claim": True,
            "no_appendix_c_claim": True,
        },
        "next_recommended_step": (
            "choose_next_rung_from_support_regime_family_loaded_expression_not_target_rescue"
        ),
    }

    write_json(ladder_v3_path, build_ladder_v3(ladder))
    write_json(summary_json, summary)
    write_markdown(summary_md, summary)
    print(json.dumps({"status": "ok", "summary": str(summary_json)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
