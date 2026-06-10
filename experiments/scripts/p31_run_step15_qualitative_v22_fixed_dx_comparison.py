#!/usr/bin/env python3
"""Step 15 qualitative comparison of voxel-v6 against the v22 fixed-dx line.

This is intentionally analysis-only. It does not launch v22/v23/voxel
simulations. The purpose is to state what the existing P31 evidence can and
cannot support about fixed dx after the v6 split-coupling arc.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step15-qualitative-v22-fixed-dx-comparison-v1"

INPUTS = {
    "step12f": ROOT
    / "outputs"
    / "p31"
    / "step12f-clean-envelope-fixed-adaptive-fine-comparison-v1"
    / "summary.json",
    "step12g": ROOT
    / "outputs"
    / "p31"
    / "step12g-localized-flux-amplification-classifier-v1"
    / "summary.json",
    "step13": ROOT
    / "outputs"
    / "p31"
    / "step13-split-preparing-geometry-panel-v1"
    / "summary.json",
    "step14g": ROOT
    / "outputs"
    / "p31"
    / "step14g-transport-readback-consequence-classifier-v1"
    / "summary.json",
}


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"missing": True, "path": str(path.relative_to(ROOT))}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def classification(summary: dict[str, Any]) -> str:
    return str(summary.get("classification", "missing"))


def extract_step12g_pressure(summary: dict[str, Any]) -> dict[str, float | None]:
    rows = summary.get("source_rows", [])
    split_ratios = [
        float(row["comparisons"]["split_max_vs_coarse"])
        for row in rows
        if "comparisons" in row and "split_max_vs_coarse" in row["comparisons"]
    ]
    spark_ratios = [
        float(row["comparisons"]["spark_max_vs_coarse"])
        for row in rows
        if "comparisons" in row and "spark_max_vs_coarse" in row["comparisons"]
    ]
    return {
        "split_max_vs_fixed_coarse_min": min(split_ratios) if split_ratios else None,
        "split_max_vs_fixed_coarse_max": max(split_ratios) if split_ratios else None,
        "spark_max_vs_fixed_coarse_min": min(spark_ratios) if spark_ratios else None,
        "spark_max_vs_fixed_coarse_max": max(spark_ratios) if spark_ratios else None,
    }


def extract_step14g_materiality(summary: dict[str, Any]) -> dict[str, int]:
    items = summary.get("items", [])
    material_transport_items = 0
    event_pressure_items = 0
    topology_items = 0
    for item in items:
        if item.get("material_transport_readback_fields"):
            material_transport_items += 1
        if item.get("material_event_pressure_fields"):
            event_pressure_items += 1
        if item.get("owner_barrier_gain", 0) or item.get("owner_retention_gain", 0):
            topology_items += 1
    return {
        "item_count": len(items),
        "items_with_material_transport_readback": material_transport_items,
        "items_with_event_pressure_delta": event_pressure_items,
        "items_with_topology_delta": topology_items,
    }


def build_report(summary: dict[str, Any]) -> str:
    lines = [
        "# Step 15 - Qualitative v22 Fixed-dx Comparison",
        "",
        "This is an analysis-only comparison. No new `simulation-v22-cuda.py`,",
        "`simulation-v23-cuda.py`, or voxel runs were launched.",
        "",
        "## Classification",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "## What Is Supported Now",
        "",
        "The existing voxel evidence supports a narrow fixed-dx impact claim:",
        "",
        "```text",
        "fixed dx is a credible bottleneck for adaptive topology/support capacity,",
        "especially around split ownership and daughter-local refinement.",
        "```",
        "",
        "It does not yet support the broader claim:",
        "",
        "```text",
        "fixed dx alone explains the lack of durable distributed carrier authority,",
        "material transport consequence, or readback-supported post-split geometry.",
        "```",
        "",
        "The reason is empirical. Step 12F found that clean adaptive voxels did not",
        "beat fixed coarse/fine controls on distributed active carrier authority.",
        "Step 12G and Step 13 then reclassified the voxel advantage as localized",
        "flux/event-pressure and split-locality capacity. Step 14G showed that v6",
        "can naturalize daughter-local topology, but not yet transport/readback",
        "consequence.",
        "",
        "## Qualitative Difference",
        "",
        "| Axis | v22/v23 fixed Cartesian mesh | voxel-v6 adaptive substrate |",
        "| --- | --- | --- |",
        "| Spatial capacity | Fixed pixel support; `dx` is global. | Local cell scale can change through refinement. |",
        "| Primitive mass | Field/projection semantics around `C` and metric mass. | Conserved Euclidean cell content `Q_E`; `C = Q_E / area`. |",
        "| Split support | Appendix-C split machinery is policy-gated field/event logic on the same mesh. | Split-owned leaves can retain daughter identity through refinement. |",
        "| Post-split topology | No new local cells are created by a split. | Daughter-local support contexts can persist and refine. |",
        "| Proven consequence so far | P30 showed split feedback can create PDE differences, but not native abundance. | v6 creates topology/event-pressure consequence, not material transport/readback consequence. |",
        "",
        "## Impact Outlook",
        "",
        "The more credible outlook is not that fixed dx is simply a numerical error.",
        "It is that fixed dx removes one possible RC degree of freedom: local support",
        "capacity. On a fixed mesh, concentration can only become higher authority",
        "in existing pixels, with a body/ghost footprint left behind. In the voxel",
        "line, the same concentration pressure can also allocate more local cells.",
        "",
        "That difference matters most for identity/split questions. v6 shows that",
        "daughter-local topology can become endogenous to the substrate without",
        "copying or moving `Q_E`. This is exactly the kind of thing a fixed-dx mesh",
        "cannot express natively.",
        "",
        "However, v6 also shows that topology alone is not enough. The daughter-local",
        "cell complex has not yet become a material transport/readback object. The",
        "next implementation question is therefore not whether to keep refining the",
        "same topology labels. It is how local adaptive topology couples into face",
        "flux, readback, curvature, and operator state.",
        "",
        "## Boundary",
        "",
        "A quantitative v22-v6 comparison is not currently supported without a",
        "matched bridge: same source fields, declared time/dt semantics, comparable",
        "mass accounting, comparable boundary conditions, and explicit treatment of",
        "v22 metric-mass projection versus voxel `Q_E` conservation.",
        "",
        "So the Step 15 result is qualitative but useful:",
        "",
        "```text",
        "fixed dx is now a supported substrate-capacity suspect,",
        "not a proven universal cause of RC collapse.",
        "```",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    inputs = {key: load_json(path) for key, path in INPUTS.items()}

    evidence = {
        "step12f": {
            "path": str(INPUTS["step12f"].relative_to(ROOT)),
            "classification": classification(inputs["step12f"]),
            "interpretation": inputs["step12f"].get("interpretation"),
        },
        "step12g": {
            "path": str(INPUTS["step12g"].relative_to(ROOT)),
            "classification": classification(inputs["step12g"]),
            "interpretation": inputs["step12g"].get("interpretation"),
            "pressure_ratios": extract_step12g_pressure(inputs["step12g"]),
        },
        "step13": {
            "path": str(INPUTS["step13"].relative_to(ROOT)),
            "classification": classification(inputs["step13"]),
            "interpretation": inputs["step13"].get("interpretation"),
        },
        "step14g": {
            "path": str(INPUTS["step14g"].relative_to(ROOT)),
            "classification": classification(inputs["step14g"]),
            "interpretation": inputs["step14g"].get("interpretation"),
            "materiality": extract_step14g_materiality(inputs["step14g"]),
        },
    }

    summary = {
        "schema_id": "p31_step15_qualitative_v22_fixed_dx_comparison_summary",
        "status": "completed_analysis_only",
        "claim_ceiling": "P31 qualitative comparison over existing evidence only; no new v22/v23 CUDA runs",
        "classification": "step15_fixed_dx_impact_narrow_topology_capacity_bottleneck_transport_unproven",
        "inputs": {key: str(path.relative_to(ROOT)) for key, path in INPUTS.items()},
        "comparison_support": {
            "direct_quantitative_v22_v6_comparison_supported_now": False,
            "qualitative_existing_evidence_comparison_supported_now": True,
            "fixed_dx_as_topology_capacity_bottleneck_supported": "narrow_supported",
            "fixed_dx_as_distributed_carrier_authority_cause_supported": False,
            "fixed_dx_as_material_transport_readback_cause_supported": False,
            "voxel_daughter_local_topology_naturalized": True,
            "voxel_material_transport_readback_naturalized": False,
        },
        "evidence": evidence,
        "interpretation": (
            "Existing evidence supports fixed dx as a narrow substrate-capacity "
            "bottleneck for local adaptive topology and split daughter support. "
            "It does not yet support fixed dx as the broad cause of missing "
            "distributed carrier authority or material post-split transport/readback "
            "consequence. Voxel-v6 changes what topology can exist, but the missing "
            "mechanism remains coupling that topology into the RC transport/readback "
            "loop."
        ),
        "next_object": (
            "topology_to_transport_readback_coupling, or a later matched v22-v6 "
            "bridge if the question becomes quantitative"
        ),
    }

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text(build_report(summary), encoding="utf-8")


if __name__ == "__main__":
    main()
