#!/usr/bin/env python3
"""Build Paper 30 Step 2 existing artifact inventory.

This is a read-only filesystem inventory. It does not run simulations and does
not infer Paper-30 D-rungs beyond artifact availability.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "outputs/p30/step2-existing-artifact-inventory-v1"
CONFIG_OUT = ROOT / "experiments/configs/p30_existing_artifact_inventory_v1.json"


P30_STEP1_SUMMARIES = [
    ("p30_step1b_600", ROOT / "outputs/p30/step1b-background-coherence-baseline-v1/p30_step1b_quick_coherence_summary.json"),
    ("p30_step1b_120", ROOT / "outputs/p30/step1b-background-coherence-baseline-v1-120steps/p30_step1b_quick_coherence_summary.json"),
    ("p30_step1c", ROOT / "outputs/p30/step1c-background-foreground-ratio-sweep-v1/p30_step1c_ratio_sweep_summary.md"),
    ("p30_step1d", ROOT / "outputs/p30/step1d-selected-shape-operating-range-v1/p30_step1d_operating_range_summary.json"),
    ("p30_step1e", ROOT / "outputs/p30/step1e-resolution-total-mass-probe-v1/p30_step1e_resolution_total_mass_summary.json"),
    ("p30_step1f", ROOT / "outputs/p30/step1f-constant-total-mass-resolution-probe-v1/p30_step1f_constant_total_mass_resolution_summary.json"),
    ("p30_step1g", ROOT / "outputs/p30/step1g-selected-shape-operating-map-v1/p30_step1g_operating_map.json"),
    ("p30_step1h", ROOT / "outputs/p30/step1h-seed-envelope-robustness-v1/p30_step1h_seed_envelope_robustness_summary.json"),
]

P29_PRESSURE_STEPS = [
    ("p29_step26_delayed_window_probe", ROOT / "outputs/p29/step26-delayed-window-pressure-fingerprint-v1"),
    ("p29_step27_structure_tracking_gate", ROOT / "outputs/p29/step27-structure-tracking-gate-v1"),
    ("p29_step28_tracked_delayed_replay", ROOT / "outputs/p29/step28-tracked-best-match-delayed-replay-v1"),
    ("p29_step29_local_null_audit", ROOT / "outputs/p29/step29-local-null-audit-v1"),
    ("p29_step31_structured_candidate_rerun", ROOT / "outputs/p29/step31-structured-candidate-rerun-v1"),
]

P28_ECOLOGY_STEPS = [
    ("p28_step20_targeted_organelle_readback_probe", ROOT / "outputs/p28/step20-targeted-organelle-readback-probe-v1"),
    ("p28_step40_l4_l3a_target_rerun", ROOT / "outputs/p28/step40-l4-l3a-target-rerun-v1"),
    ("p28_step44_l2_tensor_candidate_rerun", ROOT / "outputs/p28/step44-l2-tensor-candidate-rerun-v1"),
    ("p28_step7b_localized_rows", ROOT / "outputs/p28/step7b-envelope-stratified-localized-v1"),
]

P26H_CONFIGS = [
    ("p26h_plan", ROOT / "experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json"),
    ("p26h_stage_a_summary", ROOT / "experiments/configs/p26h_stage_a_domain_homeostasis_matrix_summary_v1.json"),
    ("p26h_stage_b_summary", ROOT / "experiments/configs/p26h_stage_b_envelope_replicate_summary_v1.json"),
]


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def load_json(path: Path) -> Any | None:
    if not path.exists() or path.suffix.lower() != ".json":
        return None
    try:
        return json.loads(path.read_text())
    except Exception:
        return None


def count_files(root: Path, pattern: str) -> int:
    if not root.exists():
        return 0
    return sum(1 for _ in root.rglob(pattern))


def file_list(root: Path, patterns: list[str], limit: int = 12) -> list[str]:
    if not root.exists():
        return []
    paths: list[Path] = []
    for pattern in patterns:
        paths.extend(root.rglob(pattern))
    return [rel(p) for p in sorted(set(paths))[:limit]]


def capability_record(root: Path) -> dict[str, Any]:
    field_dumps = count_files(root, "*.fields.npz")
    masks = count_files(root, "*mask*.npz") + count_files(root, "*masks*.npz")
    summaries = count_files(root, "*summary*.json") + count_files(root, "*summary*.md")
    manifests = count_files(root, "*manifest*.json")
    logs = count_files(root, "*.log")
    return {
        "field_dump_count": field_dumps,
        "mask_artifact_count": masks,
        "summary_artifact_count": summaries,
        "manifest_count": manifests,
        "log_count": logs,
        "can_support": {
            "D0_whole_field_accounting": field_dumps > 0 or summaries > 0,
            "D1_regional_retention": field_dumps > 0 or masks > 0 or summaries > 0,
            "D2_support_migration": field_dumps > 0,
            "D3_basin_bottom_concentration": field_dumps > 0 or masks > 0,
            "D4_null_comparability": masks > 0 or "null" in root.name.lower() or summaries > 0,
        },
    }


def extract_operating_rows(path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    data = load_json(path)
    if not isinstance(data, dict):
        return [], {}
    rows = data.get("rows")
    if not isinstance(rows, list):
        return [], {}

    operating_rows: list[dict[str, Any]] = []
    lane_counts: Counter[str] = Counter()
    stability_counts: Counter[str] = Counter()
    for row in rows:
        if not isinstance(row, dict):
            continue
        op = {
            "artifact_row_id": row.get("step1h_row_id") or row.get("campaign_id") or row.get("run_id"),
            "shape_id": row.get("shape_id"),
            "seed": row.get("seed"),
            "envelope": row.get("envelope_short") or row.get("runtime_envelope"),
            "resolution": row.get("resolution"),
            "window_length": row.get("window_length"),
            "per_cell_background": row.get("background_value"),
            "foreground_delta": row.get("foreground_delta"),
            "local_foreground_background_ratio": row.get("local_foreground_background_ratio"),
            "total_background_mass": row.get("total_background_mass"),
            "foreground_added_mass": row.get("foreground_added_mass"),
            "mask_support_size": row.get("mask_support_size_native"),
            "lane_class": row.get("lane_class"),
            "stability_search_class": row.get("stability_search_class"),
            "field_dump": row.get("field_dump"),
        }
        operating_rows.append(op)
        if op["lane_class"]:
            lane_counts[str(op["lane_class"])] += 1
        if op["stability_search_class"]:
            stability_counts[str(op["stability_search_class"])] += 1
    return operating_rows, {
        "operating_row_count": len(operating_rows),
        "lane_class_counts": dict(sorted(lane_counts.items())),
        "stability_search_class_counts": dict(sorted(stability_counts.items())),
    }


def p30_step1_inventory() -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    artifacts: list[dict[str, Any]] = []
    operating_rows: list[dict[str, Any]] = []
    aggregate = {
        "operating_row_count": 0,
        "lane_class_counts": Counter(),
        "stability_search_class_counts": Counter(),
    }

    for artifact_id, path in P30_STEP1_SUMMARIES:
        root = path.parent
        caps = capability_record(root)
        if path.exists() and caps["summary_artifact_count"] == 0:
            caps["summary_artifact_count"] = 1
            caps["can_support"]["D0_whole_field_accounting"] = True
            caps["can_support"]["D1_regional_retention"] = True
        rows, row_summary = extract_operating_rows(path)
        operating_rows.extend(rows)
        aggregate["operating_row_count"] += row_summary.get("operating_row_count", 0)
        aggregate["lane_class_counts"].update(row_summary.get("lane_class_counts", {}))
        aggregate["stability_search_class_counts"].update(row_summary.get("stability_search_class_counts", {}))
        artifacts.append(
            {
                "artifact_id": artifact_id,
                "paper": "P30",
                "role": "step1_operating_regime_evidence",
                "path": rel(path),
                "exists": path.exists(),
                "artifact_root": rel(root),
                "native_or_downsampled_status": "mixed_or_summary_only",
                "capabilities": caps,
                "operating_regime_available": bool(rows),
                "summary": row_summary,
                "limitations": [
                    "selected-shape evidence only",
                    "not cross-landscape design rule",
                    "not aftereffect or learning evidence",
                ],
            }
        )

    aggregate_out = {
        "operating_row_count": aggregate["operating_row_count"],
        "lane_class_counts": dict(sorted(aggregate["lane_class_counts"].items())),
        "stability_search_class_counts": dict(sorted(aggregate["stability_search_class_counts"].items())),
    }
    return artifacts, operating_rows, aggregate_out


def directory_artifact(artifact_id: str, root: Path, paper: str, role: str, limitations: list[str]) -> dict[str, Any]:
    caps = capability_record(root)
    return {
        "artifact_id": artifact_id,
        "paper": paper,
        "role": role,
        "path": rel(root),
        "exists": root.exists(),
        "native_or_downsampled_status": "unknown_or_mixed",
        "available_summaries": file_list(root, ["*summary*.json", "*summary*.md"], limit=8),
        "available_manifests": file_list(root, ["*manifest*.json"], limit=8),
        "available_field_dumps": file_list(root, ["*.fields.npz"], limit=4),
        "available_masks": file_list(root, ["*mask*.npz", "*masks*.npz"], limit=6),
        "capabilities": caps,
        "operating_regime_available": False,
        "limitations": limitations,
    }


def config_artifact(artifact_id: str, path: Path, role: str) -> dict[str, Any]:
    data = load_json(path)
    return {
        "artifact_id": artifact_id,
        "paper": "P26H",
        "role": role,
        "path": rel(path),
        "exists": path.exists(),
        "native_or_downsampled_status": "config_summary_only",
        "available_summaries": [rel(path)] if path.exists() else [],
        "capabilities": {
            "field_dump_count": 0,
            "mask_artifact_count": 0,
            "summary_artifact_count": int(path.exists()),
            "manifest_count": 0,
            "log_count": 0,
            "can_support": {
                "D0_whole_field_accounting": False,
                "D1_regional_retention": False,
                "D2_support_migration": False,
                "D3_basin_bottom_concentration": False,
                "D4_null_comparability": False,
            },
        },
        "operating_regime_available": False,
        "summary_keys": sorted(data.keys()) if isinstance(data, dict) else [],
        "limitations": [
            "configuration or aggregate summary only",
            "not direct C-field ecology evidence without matching field dumps",
        ],
    }


def write_markdown(inventory: dict[str, Any], path: Path) -> None:
    artifacts = inventory["artifacts"]
    p30 = [a for a in artifacts if a["paper"] == "P30"]
    p29 = [a for a in artifacts if a["paper"] == "P29"]
    p28 = [a for a in artifacts if a["paper"] == "P28"]
    p26h = [a for a in artifacts if a["paper"] == "P26H"]

    lines: list[str] = [
        "# P30 Step 2 - Existing PDE Artifact Inventory",
        "",
        f"Date: {inventory['created_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        inventory["verdict"],
        "```",
        "",
        "Step 2 is an inventory only. It requests no new simulations and emits no",
        "learning, aftereffect, or landscape-design claim.",
        "",
        "## Inventory Counts",
        "",
        "| group | artifacts |",
        "|---|---:|",
        f"| P30 Step-1 operating-regime artifacts | {len(p30)} |",
        f"| P29 pressure-branch artifacts | {len(p29)} |",
        f"| P28 ecology-relevant artifacts | {len(p28)} |",
        f"| P26H envelope config summaries | {len(p26h)} |",
        f"| total | {len(artifacts)} |",
        "",
        "## P30 Operating-Regime Rows",
        "",
        f"Operating rows indexed: `{inventory['p30_operating_regime_aggregate']['operating_row_count']}`.",
        "",
        "Lane-class counts:",
        "",
        "```json",
        json.dumps(inventory["p30_operating_regime_aggregate"]["lane_class_counts"], indent=2, sort_keys=True),
        "```",
        "",
        "Stability-search counts:",
        "",
        "```json",
        json.dumps(inventory["p30_operating_regime_aggregate"]["stability_search_class_counts"], indent=2, sort_keys=True),
        "```",
        "",
        "## Key Boundary",
        "",
        "```text",
        "Step-1H rows are selected-shape evidence for east_organelle_pressure_baffle.",
        "They are not cross-landscape design rules.",
        "```",
        "",
        "## Artifact Table",
        "",
        "| artifact_id | paper | exists | field dumps | masks | summaries | role |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for artifact in artifacts:
        caps = artifact["capabilities"]
        lines.append(
            "| {artifact_id} | {paper} | {exists} | {fields} | {masks} | {summaries} | {role} |".format(
                artifact_id=artifact["artifact_id"],
                paper=artifact["paper"],
                exists="yes" if artifact["exists"] else "no",
                fields=caps.get("field_dump_count", 0),
                masks=caps.get("mask_artifact_count", 0),
                summaries=caps.get("summary_artifact_count", 0),
                role=artifact["role"],
            )
        )

    lines.extend(
        [
            "",
            "## D-Rung Availability Boundary",
            "",
            "```text",
            "D0/D1 availability is broad where summaries or field dumps exist.",
            "D2/D3 require field dumps or pocket/mask artifacts.",
            "D4 requires explicit null or mask artifacts; summary-only null language is",
            "diagnostic context until Step 9 support-regime comparability is run.",
            "```",
            "",
            "## Blocked Claims",
            "",
            "```text",
            "no learning claim",
            "no aftereffect claim",
            "no candidate geometric learning claim",
            "no global landscape quality ranking",
            "no cross-landscape design rule from Step-1 selected-baffle rows",
            "```",
            "",
        ]
    )
    path.write_text("\n".join(lines))


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_OUT.parent.mkdir(parents=True, exist_ok=True)

    artifacts, operating_rows, aggregate = p30_step1_inventory()

    for artifact_id, root in P29_PRESSURE_STEPS:
        artifacts.append(
            directory_artifact(
                artifact_id,
                root,
                "P29",
                "pressure_branch_ecology_context",
                [
                    "aftereffect reports are not Paper-30 ecology labels",
                    "requires Step-7/Step-9 ecology audit before reinterpretation",
                ],
            )
        )

    for artifact_id, root in P28_ECOLOGY_STEPS:
        artifacts.append(
            directory_artifact(
                artifact_id,
                root,
                "P28",
                "flux_curvature_and_envelope_context",
                [
                    "flux-curvature diagnostic evidence, not direct coherence-ecology conclusion",
                    "requires C-field availability check before D-rung use",
                ],
            )
        )

    for artifact_id, path in P26H_CONFIGS:
        artifacts.append(config_artifact(artifact_id, path, "domain_homeostasis_envelope_context"))

    inventory = {
        "schema_name": "p30_existing_artifact_inventory",
        "schema_version": 1,
        "paper_id": "P30",
        "step": "Step 2 - Inventory Existing PDE Artifacts",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "verdict": "existing_artifact_inventory_complete_no_new_simulations",
        "artifacts": artifacts,
        "p30_operating_regime_rows": operating_rows,
        "p30_operating_regime_aggregate": aggregate,
        "claim_boundary": [
            "inventory only",
            "no new simulations",
            "no learning claim",
            "no aftereffect claim",
            "no candidate geometric learning claim",
            "no cross-landscape design rule",
        ],
    }

    json_text = json.dumps(inventory, indent=2, sort_keys=True)
    (OUT_DIR / "p30_step2_existing_artifact_inventory.json").write_text(json_text)
    CONFIG_OUT.write_text(json_text)
    write_markdown(inventory, OUT_DIR / "p30_step2_existing_artifact_inventory.md")

    print(OUT_DIR / "p30_step2_existing_artifact_inventory.md")
    print(OUT_DIR / "p30_step2_existing_artifact_inventory.json")
    print(CONFIG_OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
