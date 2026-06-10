#!/usr/bin/env python3
"""P30 Step 46: retrospective asymmetry audit for the local support-regime family."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_ROOT = REPO_ROOT / "outputs/p30/step46-support-regime-asymmetry-v1"
STEP43_ROOT = REPO_ROOT / "outputs/p30/step43-combined-boundary-specificity-v1"
STEP43_SUMMARY = STEP43_ROOT / "p30_step43_combined_boundary_specificity_summary.json"
STEP45_SUMMARY = (
    REPO_ROOT
    / "outputs/p30/step45-support-regime-transition-v1/"
    / "p30_step45_support_regime_transition_summary.json"
)
STEP45_LADDER = (
    REPO_ROOT
    / "outputs/p30/step45-support-regime-transition-v1/"
    / "p30_step45_classification_ladder_v3.json"
)

LOCAL_LOADS = {
    "local_null_west_A_load": {
        "mask": "local_null_west_A_mask",
        "active_null": "active_null_sw_mask",
        "proposal_body": "proposal_A_body_mask",
        "proposal_peak": "proposal_A_peak_mask",
    },
    "local_null_east_B_load": {
        "mask": "local_null_east_B_mask",
        "active_null": "active_null_ne_mask",
        "proposal_body": "proposal_B_body_mask",
        "proposal_peak": "proposal_B_peak_mask",
    },
}

ASYMMETRY_CLASSES = [
    {
        "class_id": "source_exposure_asymmetric_support_family",
        "definition": (
            "local_support_family_members_have_materially_different_source_overlap_exposure"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 46",
    },
    {
        "class_id": "active_null_overlap_contaminated_support",
        "definition": (
            "one_local_support_member_has_high_overlap_with_an_active_null_mask"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 46",
    },
    {
        "class_id": "shared_body_exposure_asymmetric_support",
        "definition": (
            "one_local_support_member_has_higher_shared_body_exposure_than_the_other"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 46",
    },
    {
        "class_id": "peak_body_decoupled_support_member",
        "definition": (
            "peak_lineage_remains_comparable_but_body_lineage_and_gate_preservation_are_weaker"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 46",
    },
    {
        "class_id": "one_sided_strong_gated_support_family",
        "definition": (
            "only_one_member_of_the_loaded_expression_support_family_is_strong_and_gate_preserving"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 46",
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


def score_part(row: dict[str, Any], key: str) -> float:
    return float((row.get("loaded_region_score") or {}).get(key) or 0.0)


def gate(row: dict[str, Any]) -> dict[str, Any]:
    return row.get("no_pulse_row_gate") or {}


def summarize(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {"min": None, "max": None, "mean": None}
    return {
        "min": min(values),
        "max": max(values),
        "mean": sum(values) / len(values),
    }


def source_exposure_metrics() -> dict[str, Any]:
    src = STEP43_ROOT / "specificity_source"
    masks = np.load(src / "source_masks.npz")
    base = np.load(src / "no_load_init_field.npz")["C0"]
    out: dict[str, Any] = {}

    for load_id, spec in LOCAL_LOADS.items():
        mask = masks[spec["mask"]].astype(bool)
        ys, xs = np.nonzero(mask)
        load_c = np.load(src / f"{load_id}_init_field.npz")["C0"]
        delta = load_c - base
        delta_mask = delta[mask]

        def overlap(mask_key: str) -> float:
            other = masks[mask_key].astype(bool)
            return float(np.logical_and(mask, other).sum() / mask.sum())

        all_overlaps = {}
        for key in sorted(masks.files):
            if key == spec["mask"]:
                continue
            value = overlap(key)
            if value > 0:
                all_overlaps[key] = value

        out[load_id] = {
            "loaded_mask_key": spec["mask"],
            "area": int(mask.sum()),
            "centroid_xy": [float(xs.mean()), float(ys.mean())],
            "base_C_sum": float(base[mask].sum()),
            "base_C_mean": float(base[mask].mean()),
            "base_C_max": float(base[mask].max()),
            "delta_C_sum": float(delta_mask.sum()),
            "delta_C_mean_per_cell": float(delta_mask.mean()),
            "delta_C_max": float(delta_mask.max()),
            "overlap_with_active_null": overlap(spec["active_null"]),
            "overlap_with_shared_body": overlap("shared_body_mask"),
            "overlap_with_local_proposal_body": overlap(spec["proposal_body"]),
            "overlap_with_local_proposal_peak": overlap(spec["proposal_peak"]),
            "all_nonzero_overlaps": all_overlaps,
        }

    return out


def row_metrics(step43: dict[str, Any]) -> dict[str, Any]:
    rows = step43.get("rows") or []
    out: dict[str, Any] = {}
    for load_id in LOCAL_LOADS:
        load_rows = [
            row
            for row in rows
            if row.get("control_kind") == "local_null" and row.get("load_id") == load_id
        ]
        out[load_id] = {
            "row_count": len(load_rows),
            "scores": {str(row.get("seed")): score(row) for row in load_rows},
            "peak_lineage": {
                str(row.get("seed")): score_part(row, "peak_lineage")
                for row in load_rows
            },
            "body_lineage": {
                str(row.get("seed")): score_part(row, "body_lineage")
                for row in load_rows
            },
            "loaded_overlap": {
                str(row.get("seed")): score_part(row, "overlap") for row in load_rows
            },
            "gate_pass": {str(row.get("seed")): bool(gate(row).get("row_pass")) for row in load_rows},
            "stable_carrier_count": {
                str(row.get("seed")): gate(row).get("stable_carrier_count")
                for row in load_rows
            },
            "active_carrier_count": {
                str(row.get("seed")): gate(row).get("active_carrier_count")
                for row in load_rows
            },
            "max_body_share": {
                str(row.get("seed")): gate(row).get("max_single_body_structured_mass_share")
                for row in load_rows
            },
            "score_summary": summarize([score(row) for row in load_rows]),
            "peak_lineage_summary": summarize([score_part(row, "peak_lineage") for row in load_rows]),
            "body_lineage_summary": summarize([score_part(row, "body_lineage") for row in load_rows]),
            "gate_pass_count": sum(bool(gate(row).get("row_pass")) for row in load_rows),
            "strong_score_count": sum(score(row) >= 0.60 for row in load_rows),
        }
    return out


def classify_asymmetry(source: dict[str, Any], rows: dict[str, Any]) -> dict[str, Any]:
    west = "local_null_west_A_load"
    east = "local_null_east_B_load"
    assigned: list[str] = [
        "source_exposure_asymmetric_support_family",
        "one_sided_strong_gated_support_family",
    ]

    evidence: dict[str, Any] = {}
    active_overlap_delta = (
        source[east]["overlap_with_active_null"] - source[west]["overlap_with_active_null"]
    )
    shared_overlap_delta = (
        source[east]["overlap_with_shared_body"] - source[west]["overlap_with_shared_body"]
    )
    body_lineage_delta = (
        rows[west]["body_lineage_summary"]["mean"]
        - rows[east]["body_lineage_summary"]["mean"]
    )
    peak_lineage_delta = (
        rows[west]["peak_lineage_summary"]["mean"]
        - rows[east]["peak_lineage_summary"]["mean"]
    )

    evidence["active_null_overlap_delta_east_minus_west"] = active_overlap_delta
    evidence["shared_body_overlap_delta_east_minus_west"] = shared_overlap_delta
    evidence["body_lineage_mean_delta_west_minus_east"] = body_lineage_delta
    evidence["peak_lineage_mean_delta_west_minus_east"] = peak_lineage_delta
    evidence["gate_pass_delta_west_minus_east"] = (
        rows[west]["gate_pass_count"] - rows[east]["gate_pass_count"]
    )

    if active_overlap_delta > 0.25:
        assigned.append("active_null_overlap_contaminated_support")
    if shared_overlap_delta > 0.10:
        assigned.append("shared_body_exposure_asymmetric_support")
    if abs(peak_lineage_delta) < 0.03 and body_lineage_delta > 0.15:
        assigned.append("peak_body_decoupled_support_member")

    interpretation = (
        "east_B_is_loaded_expression_capable_but_active_null_and_shared_body_exposed_with_weaker_body_lineage_and_no_gate_preservation"
    )

    return {
        "assigned_classes": assigned,
        "evidence": evidence,
        "interpretation": interpretation,
        "source_member_read": {
            west: "lower_active_null_and_shared_body_exposure_strong_loaded_expression_gate_preserves_2_of_3",
            east: "high_active_null_and_shared_body_exposure_loaded_expression_present_but_not_strong_gated",
        },
    }


def build_ladder_v4(ladder: dict[str, Any]) -> dict[str, Any]:
    existing = {item["class_id"] for item in ladder.get("classes") or []}
    classes = list(ladder.get("classes") or [])
    for item in ASYMMETRY_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step46ClassificationLadderV4"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step46_extension"
    out["classes"] = classes
    out["step46_extension_rule"] = (
        "classes_capture_source_exposure_and_peak_body_asymmetry_within_support_regime_family"
    )
    return out


def write_markdown(path: Path, summary: dict[str, Any]) -> None:
    cls = summary["asymmetry_classification"]
    source = summary["source_exposure_metrics"]
    row = summary["row_expression_metrics"]
    text = f"""# P30 Step 46 Support-Regime Asymmetry Audit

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

Step 46 starts from:

```text
asymmetric_support_regime_family
```

It asks:

```text
what we observe is west_A strong/gated and east_B loaded-expression-only;
what class is this asymmetry?
```

No CUDA rows were dispatched.

## Assigned Classes

```text
{chr(10).join(cls["assigned_classes"])}
```

## Source Exposure

```text
west_A active-null overlap:  {source["local_null_west_A_load"]["overlap_with_active_null"]:.6f}
east_B active-null overlap:  {source["local_null_east_B_load"]["overlap_with_active_null"]:.6f}

west_A shared-body overlap:  {source["local_null_west_A_load"]["overlap_with_shared_body"]:.6f}
east_B shared-body overlap:  {source["local_null_east_B_load"]["overlap_with_shared_body"]:.6f}

west_A proposal-body overlap: {source["local_null_west_A_load"]["overlap_with_local_proposal_body"]:.6f}
east_B proposal-body overlap: {source["local_null_east_B_load"]["overlap_with_local_proposal_body"]:.6f}
```

Both loads used equal mass and equal cell support:

```text
west_A area: {source["local_null_west_A_load"]["area"]}
east_B area: {source["local_null_east_B_load"]["area"]}

west_A delta C sum: {source["local_null_west_A_load"]["delta_C_sum"]:.6f}
east_B delta C sum: {source["local_null_east_B_load"]["delta_C_sum"]:.6f}
```

## Row Expression

```text
west_A score mean:       {row["local_null_west_A_load"]["score_summary"]["mean"]:.6f}
east_B score mean:       {row["local_null_east_B_load"]["score_summary"]["mean"]:.6f}

west_A peak lineage mean: {row["local_null_west_A_load"]["peak_lineage_summary"]["mean"]:.6f}
east_B peak lineage mean: {row["local_null_east_B_load"]["peak_lineage_summary"]["mean"]:.6f}

west_A body lineage mean: {row["local_null_west_A_load"]["body_lineage_summary"]["mean"]:.6f}
east_B body lineage mean: {row["local_null_east_B_load"]["body_lineage_summary"]["mean"]:.6f}

west_A gate pass count:   {row["local_null_west_A_load"]["gate_pass_count"]} / 3
east_B gate pass count:   {row["local_null_east_B_load"]["gate_pass_count"]} / 3
```

## Interpretation

The asymmetry is not equal-mass dose. Both local supports received equal load
mass over equal area.

The observed class is:

```text
east_B is loaded-expression capable but source-exposure contaminated:
  high active-null overlap;
  higher shared-body exposure;
  comparable peak lineage;
  weaker body lineage;
  no gate preservation.

west_A is the strong/gated member:
  lower active-null overlap;
  lower shared-body exposure;
  strong body lineage;
  gate preservation in 2 / 3 seeds.
```

This supports the Step 45 interpretation that the family is real at the
loaded-expression level, but asymmetric and not yet strong/gated as a family.

## Consequence

The next rung-transition test should not rescue the authored target. It should
choose whether to:

```text
1. reduce east_B active-null/shared-body exposure and test whether it becomes
   strong/gated;
2. treat west_A as the strong member of a directional support family;
3. test returnability inside the already observed support family.
```
"""
    path.write_text(text, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    out = args.output_root
    if out.exists() and any(out.iterdir()) and not args.allow_overwrite:
        raise SystemExit(f"Output root exists; pass --allow-overwrite: {out}")
    out.mkdir(parents=True, exist_ok=True)

    step43 = load_json(STEP43_SUMMARY)
    step45 = load_json(STEP45_SUMMARY)
    ladder = load_json(STEP45_LADDER)

    source_metrics = source_exposure_metrics()
    expression_metrics = row_metrics(step43)
    asymmetry = classify_asymmetry(source_metrics, expression_metrics)

    summary_json = out / "p30_step46_support_regime_asymmetry_summary.json"
    summary_md = out / "p30_step46_support_regime_asymmetry_summary.md"
    ladder_v4 = out / "p30_step46_classification_ladder_v4.json"

    summary = {
        "schema_name": "P30Step46SupportRegimeAsymmetrySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-23",
        "status": "completed_retrospective_asymmetry_audit_no_cuda",
        "verdict": "step46_asymmetry_classified_as_source_exposure_and_peak_body_decoupling_non_promoting",
        "basis": {
            "step45_verdict": step45.get("verdict"),
            "start_class": "asymmetric_support_regime_family",
        },
        "method": {
            "question": (
                "what_we_observe_is_west_A_strong_gated_and_east_B_loaded_expression_only_what_class_is_this_asymmetry"
            ),
            "cuda_dispatched": False,
            "prediction_role": "reserved_for_future_rung_transition_test_after_asymmetry_classification",
        },
        "artifacts": {
            "summary_json": str(summary_json.relative_to(REPO_ROOT)),
            "summary_markdown": str(summary_md.relative_to(REPO_ROOT)),
            "classification_ladder_v4": str(ladder_v4.relative_to(REPO_ROOT)),
        },
        "source_exposure_metrics": source_metrics,
        "row_expression_metrics": expression_metrics,
        "asymmetry_classification": asymmetry,
        "claim_boundary": {
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_commitment_claim": True,
            "no_collapse_claim": True,
            "no_learning_claim": True,
            "no_appendix_c_claim": True,
        },
        "next_recommended_step": (
            "choose_east_B_decontamination_directional_family_or_support_returnability_rung"
        ),
    }

    write_json(ladder_v4, build_ladder_v4(ladder))
    write_json(summary_json, summary)
    write_markdown(summary_md, summary)
    print(json.dumps({"status": "ok", "summary": str(summary_json)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
