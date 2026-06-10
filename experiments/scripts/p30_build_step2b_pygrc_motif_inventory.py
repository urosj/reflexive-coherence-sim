#!/usr/bin/env python3
"""Build Paper 30 Step 2B PyGRC-informed geometry motif inventory.

The output is a design-prior inventory only. It does not emit PDE evidence.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
PYGRC_ROOT = ROOT.parent / "PyGRC"
N04 = PYGRC_ROOT / "experiments/2026-05-N04-grc9v3-movement-ladders"
N03 = PYGRC_ROOT / "experiments/2026-05-N03-grc9v3-polarized-basin-loops"
OUT_DIR = ROOT / "outputs/p30/step2b-pygrc-geometry-motifs-v1"
CONFIG_OUT = ROOT / "experiments/configs/p30_pygrc_geometry_motif_inventory_v1.json"


def rel(path: Path) -> str:
    for base in (ROOT, PYGRC_ROOT.parent):
        try:
            return str(path.relative_to(base))
        except ValueError:
            pass
    return str(path)


def exists(paths: list[Path]) -> bool:
    return all(path.exists() for path in paths)


def motif_inventory() -> list[dict[str, Any]]:
    return [
        {
            "motif_id": "reservoir_buffered_basin",
            "priority": 1,
            "source_experiment": "2026-05-N04-grc9v3-movement-ladders",
            "source_artifacts": [
                rel(N04 / "reports/n04_iter15e_large_shock_absorber_geometry_report.md"),
                rel(N04 / "outputs/n04_iter15e_large_shock_absorber_geometry_report.json"),
            ],
            "source_artifacts_available": exists(
                [
                    N04 / "reports/n04_iter15e_large_shock_absorber_geometry_report.md",
                    N04 / "outputs/n04_iter15e_large_shock_absorber_geometry_report.json",
                ]
            ),
            "source_claim_ceiling": "large_shock_absorber_same_family_recovery_candidate",
            "source_boundary": [
                "PyGRC fixed-topology/native packet result only",
                "not PDE-RC evidence",
                "not broad geometry-transfer evidence",
            ],
            "pde_translation_hypothesis": (
                "central coherence capacity plus side/boundary reservoirs may reduce "
                "authored-mask depletion and provide recovery capacity under perturbation."
            ),
            "expected_support_regime": "retained_scaffold_support_with_buffered_basin_capacity",
            "expected_failure_mode": "buffer absorbs mass but does not preserve target-lane contrast; basin-bottom pocket may dominate",
            "required_pde_calibration": [
                "start near Step-1H selected-baffle prior only if shape support is comparable",
                "run bg/fg/resolution calibration before aftereffect use",
                "audit target, reservoir, spill, and pocket lanes",
                "check E1/E2 adaptive-i3 and fixed/slow envelopes separately",
            ],
            "blocked_interpretations": [
                "PyGRC recovery transfers to PDE-RC",
                "reservoir geometry is sufficient for learning",
                "shock recovery implies survivability without C-field lane audit",
            ],
        },
        {
            "motif_id": "widened_corridor_with_side_shoulders",
            "priority": 2,
            "source_experiment": "2026-05-N04-grc9v3-movement-ladders",
            "source_artifacts": [
                rel(N04 / "reports/n04_iter16c_high_shock_corridor_resilience.md"),
                rel(N04 / "outputs/n04_iter16c_high_shock_corridor_resilience.json"),
                rel(N03 / "outputs/b3_conductance_corridor_report.json"),
            ],
            "source_artifacts_available": exists(
                [
                    N04 / "reports/n04_iter16c_high_shock_corridor_resilience.md",
                    N04 / "outputs/n04_iter16c_high_shock_corridor_resilience.json",
                    N03 / "outputs/b3_conductance_corridor_report.json",
                ]
            ),
            "source_claim_ceiling": "corridor_capacity_requirement_design_prior",
            "source_boundary": [
                "corridor high-shock recovery was capacity-limited under N04",
                "N03 conductance-corridor diagnostics did not create role-gated loop evidence",
                "corridor/conductance shape alone is not sufficient",
            ],
            "pde_translation_hypothesis": (
                "wider channels with side shoulders may prevent one-pixel drainage and "
                "make local nulls more support-regime comparable, but only if capacity "
                "and background substrate are calibrated."
            ),
            "expected_support_regime": "broad_channel_with_shoulders_or_spill_competition",
            "expected_failure_mode": "spill/background lane competition or capacity-limited drainage",
            "required_pde_calibration": [
                "do not use as first PDE motif without reservoir comparator",
                "calibrate channel width and shoulder mass against background",
                "run lane audit for channel center, shoulders, and local nulls",
                "treat high retention as invalid if near-ring support dominates",
            ],
            "blocked_interpretations": [
                "corridor shape implies transport/learning",
                "conductance corridor transfers from PyGRC to PDE-RC",
                "higher capacity alone proves landscape survivability",
            ],
        },
        {
            "motif_id": "closed_loop_source_sink_return",
            "priority": 3,
            "source_experiment": "2026-05-N03-grc9v3-polarized-basin-loops",
            "source_artifacts": [
                rel(N03 / "implementation/E3-LGRC9V3-NativePacketLoopReproductionChecklist.md"),
                rel(N03 / "outputs/e3_native_lgrc9v3_packet_loop_closeout.json"),
                rel(N03 / "configs/e3_native_lgrc9v3_packet_loop_route_manifest.json"),
            ],
            "source_artifacts_available": exists(
                [
                    N03 / "implementation/E3-LGRC9V3-NativePacketLoopReproductionChecklist.md",
                    N03 / "outputs/e3_native_lgrc9v3_packet_loop_closeout.json",
                    N03 / "configs/e3_native_lgrc9v3_packet_loop_route_manifest.json",
                ]
            ),
            "source_claim_ceiling": "native_lgrc9v3_packet_loop_branch_reproduced",
            "source_boundary": [
                "native packet-loop surface only",
                "not native GRC9V3 proposal-flux loop evidence",
                "not movement, agency, or biological behavior",
            ],
            "pde_translation_hypothesis": (
                "source-aspect, sink-aspect, and return-channel organization may reduce "
                "one-way drainage by creating a closed support ecology."
            ),
            "expected_support_regime": "closed_loop_or_return_channel_support",
            "expected_failure_mode": "PDE diffusion erases route roles; return channel becomes diffuse background or local-null-competitive support",
            "required_pde_calibration": [
                "translate route aspects into PDE masks before simulation",
                "calibrate background and foreground per segment",
                "audit source, sink, return, and loop-interior lanes separately",
                "do not use packet-loop event semantics as PDE evidence",
            ],
            "blocked_interpretations": [
                "packet loop implies PDE learning",
                "self-rearm maps to PDE memory",
                "closed loop implies agency or choice",
            ],
        },
        {
            "motif_id": "fixed_2d_composed_gate",
            "priority": 4,
            "source_experiment": "2026-05-N04-grc9v3-movement-ladders",
            "source_artifacts": [
                rel(N04 / "reports/n04_iter18h_s3_grid_series_closeout.md"),
                rel(N04 / "outputs/n04_iter18h_s3_grid_series_closeout.json"),
            ],
            "source_artifacts_available": exists(
                [
                    N04 / "reports/n04_iter18h_s3_grid_series_closeout.md",
                    N04 / "outputs/n04_iter18h_s3_grid_series_closeout.json",
                ]
            ),
            "source_claim_ceiling": "s3_grid_integrated_2d_composed_gate_candidate",
            "source_boundary": [
                "scoped fixed-topology 2D composed-gate candidate",
                "not native LGRC choice selection",
                "not adaptive topology or movement",
            ],
            "pde_translation_hypothesis": (
                "branch/gate structures may provide multi-lane support after simpler "
                "reservoir and widened-channel motifs pass coherence-ecology calibration."
            ),
            "expected_support_regime": "multi_lane_gate_with_branch_competition",
            "expected_failure_mode": "branch competition causes spill or local-null stronger support before target survivability is established",
            "required_pde_calibration": [
                "defer until reservoir and widened-corridor motifs pass basic survivability",
                "calibrate each branch as its own operating regime",
                "audit branch competition and null comparability",
                "block choice/selection language",
            ],
            "blocked_interpretations": [
                "PDE-RC choice selection",
                "semantic routing",
                "adaptive topology",
                "landscape suitability without branch-lane audit",
            ],
        },
    ]


def write_md(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# P30 Step 2B - PyGRC-Informed Geometry Motif Inventory",
        "",
        f"Date: {payload['created_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        payload["verdict"],
        "```",
        "",
        "Step 2B records PyGRC motifs as PDE design priors only. It emits no",
        "PDE D-rung, no aftereffect claim, and no learning claim.",
        "",
        "## Motif Priority",
        "",
        "| priority | motif | source ceiling | PDE use |",
        "|---:|---|---|---|",
    ]
    for motif in payload["motifs"]:
        lines.append(
            f"| {motif['priority']} | `{motif['motif_id']}` | `{motif['source_claim_ceiling']}` | {motif['expected_support_regime']} |"
        )
    lines.extend(
        [
            "",
            "## Critical Boundary",
            "",
            "```text",
            "PyGRC behavior does not transfer to PDE-RC as evidence.",
            "Every motif must pass Paper-30 operating-regime calibration, lane audit,",
            "and envelope checks before it can become a PDE landscape candidate.",
            "```",
            "",
            "## Negative Lesson",
            "",
            "```text",
            "Corridor/conductance shape alone must not be treated as sufficient.",
            "N04 records high-shock corridor behavior as capacity-limited, and N03",
            "conductance-corridor diagnostics did not create role-gated loop evidence.",
            "```",
            "",
            "## Motif Details",
            "",
        ]
    )
    for motif in payload["motifs"]:
        lines.extend(
            [
                f"### {motif['priority']}. `{motif['motif_id']}`",
                "",
                f"- source experiment: `{motif['source_experiment']}`",
                f"- source ceiling: `{motif['source_claim_ceiling']}`",
                f"- artifacts available: `{motif['source_artifacts_available']}`",
                f"- PDE hypothesis: {motif['pde_translation_hypothesis']}",
                f"- expected failure mode: {motif['expected_failure_mode']}",
                "- required PDE calibration:",
            ]
        )
        for item in motif["required_pde_calibration"]:
            lines.append(f"  - {item}")
        lines.append("- blocked interpretations:")
        for item in motif["blocked_interpretations"]:
            lines.append(f"  - {item}")
        lines.append("")
    path.write_text("\n".join(lines))


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_name": "p30_pygrc_geometry_motif_inventory",
        "schema_version": 1,
        "paper_id": "P30",
        "step": "Step 2B - Inventory PyGRC-Informed Geometry Motifs",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "verdict": "pygrc_motif_inventory_complete_design_priors_only",
        "motifs": motif_inventory(),
        "claim_boundary": [
            "design priors only",
            "no PDE evidence emitted",
            "no D-rung emitted",
            "no learning claim",
            "no aftereffect claim",
            "no PyGRC-to-PDE transfer claim",
        ],
    }
    text = json.dumps(payload, indent=2, sort_keys=True)
    (OUT_DIR / "p30_step2b_pygrc_geometry_motifs.json").write_text(text)
    CONFIG_OUT.write_text(text)
    write_md(payload, OUT_DIR / "p30_step2b_pygrc_geometry_motifs.md")
    print(OUT_DIR / "p30_step2b_pygrc_geometry_motifs.md")
    print(OUT_DIR / "p30_step2b_pygrc_geometry_motifs.json")
    print(CONFIG_OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
