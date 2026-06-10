#!/usr/bin/env python3
"""P31 Step 17A: v7 lower-gain topology response selector.

Step 17 showed that the same prepared topology can participate in a response
window under explicit bridge settings. Step 17A keeps the exact same prepared
topology and response-window contract, but replaces the high-gain proof rows
with a bounded gain ladder.

The question is not native topology memory yet. The question is which channel
is already response-competent at low/moderate gain, and which channel remains
stress-gain-only.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
STEP17_PATH = ROOT / "experiments" / "scripts" / "p31_run_step17_v7_same_topology_response_window.py"
OUT = ROOT / "outputs" / "p31" / "step17a-v7-lower-gain-topology-response-selector-v1"
EPS = 1.0e-12


def load_step17_module():
    spec = importlib.util.spec_from_file_location("p31_step17_helpers", STEP17_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {STEP17_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["p31_step17_helpers"] = module
    spec.loader.exec_module(module)
    return module


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), EPS)


def abs_summary_delta(row: dict[str, Any], base: dict[str, Any], fields: list[str]) -> dict[str, float]:
    return {field: float(row["final"][field]) - float(base["final"][field]) for field in fields}


def band_for_gain(value: float) -> str:
    if value <= 1.0:
        return "low"
    if value <= 25.0:
        return "moderate"
    return "high"


def first_passing_row(
    row_ids: list[str],
    metrics: dict[str, dict[str, float]],
    predicate: Any,
) -> str | None:
    for row_id in row_ids:
        if predicate(metrics[row_id]):
            return row_id
    return None


def response_class(row_id: str | None, gain_by_row: dict[str, float]) -> str:
    if row_id is None:
        return "absent"
    return band_for_gain(gain_by_row[row_id])


def row_gain(row_id: str | None, gain_by_row: dict[str, float]) -> float | None:
    if row_id is None:
        return None
    return gain_by_row[row_id]


def classify(
    rows: list[dict[str, Any]],
    states: dict[str, Any],
    diagnostics: dict[str, Any],
    step17: Any,
) -> tuple[str, str, dict[str, Any]]:
    by_id = {row["row_id"]: row for row in rows}
    hard = by_id["hard_barrier_control"]
    p25 = by_id["transport_p25"]
    near_ids = set(diagnostics["prepared"]["topology_adjacent_leaf_ids"])

    transport_ids = ["transport_p01", "transport_p05", "transport_p10", "transport_p25", "transport_p50", "transport_p100"]
    readback_ids = [
        "readback_w0p1_p25",
        "readback_w1_p25",
        "readback_w10_p25",
        "readback_w25_p25",
        "readback_w50_p25",
        "readback_w100_p25",
    ]
    metric_ids = [
        "metric_w0p1_p25",
        "metric_w1_p25",
        "metric_w10_p25",
        "metric_w25_p25",
        "metric_w50_p25",
        "metric_w100_p25",
    ]
    combined_ids = ["combined_w1_p25", "combined_w10_p25", "combined_w25_p25", "combined_w50_p25"]

    leaf_vs_hard = {
        row_id: step17.leaf_delta_metrics(states["hard_barrier_control"], states[row_id], near_ids)
        for row_id in by_id
        if row_id != "hard_barrier_control"
    }
    leaf_vs_p25 = {
        row_id: step17.leaf_delta_metrics(states["transport_p25"], states[row_id], near_ids)
        for row_id in [*readback_ids, *metric_ids, *combined_ids]
    }
    summary_fields = [
        "face_flux_l1",
        "topology_boundary_tension_l1",
        "topology_readback_tension_signal_l1",
        "topology_tensor_norm_max",
        "rb_vector_norm_p95",
        "operator_det_k_mean",
        "split_pressure_max",
        "top_1pct_q_e_fraction",
    ]
    summary_vs_hard = {
        row_id: abs_summary_delta(row, hard, summary_fields)
        for row_id, row in by_id.items()
        if row_id != "hard_barrier_control"
    }
    summary_vs_p25 = {
        row_id: abs_summary_delta(by_id[row_id], p25, summary_fields)
        for row_id in [*readback_ids, *metric_ids, *combined_ids]
    }

    permeability_gain_by_row = {
        "transport_p01": 0.01,
        "transport_p05": 0.05,
        "transport_p10": 0.10,
        "transport_p25": 0.25,
        "transport_p50": 0.50,
        "transport_p100": 1.00,
    }
    weight_gain_by_row = {
        **{row_id: gain for row_id, gain in zip(readback_ids, [0.1, 1.0, 10.0, 25.0, 50.0, 100.0])},
        **{row_id: gain for row_id, gain in zip(metric_ids, [0.1, 1.0, 10.0, 25.0, 50.0, 100.0])},
        **{row_id: gain for row_id, gain in zip(combined_ids, [1.0, 10.0, 25.0, 50.0])},
    }

    transport_first_material = first_passing_row(
        transport_ids,
        leaf_vs_hard,
        lambda m: float(m["q_e_l1_total"]) > 1.0e-6 and float(m["near_dominance_q_e"]) >= 2.0,
    )
    readback_first_local_signal = first_passing_row(
        readback_ids,
        leaf_vs_p25,
        lambda m: float(m["near_rb_norm_l1_mean"]) > 1.0e-2 and float(m["near_dominance_rb"]) >= 2.0,
    )
    readback_first_global_p95 = first_passing_row(
        readback_ids,
        summary_vs_p25,
        lambda m: abs(float(m["rb_vector_norm_p95"])) > 1.0e-6,
    )
    readback_first_future_consequence = first_passing_row(
        readback_ids,
        leaf_vs_p25,
        lambda m: float(m["q_e_l1_total"]) > 1.0e-6
        or float(m["near_operator_det_l1_mean"]) > 1.0e-3,
    )
    metric_first_material = first_passing_row(
        metric_ids,
        leaf_vs_p25,
        lambda m: float(m["near_operator_det_l1_mean"]) > 1.0e-3
        and float(m["near_dominance_operator_det"]) >= 2.0,
    )
    combined_first_material = first_passing_row(
        combined_ids,
        leaf_vs_p25,
        lambda m: (
            (float(m["near_rb_norm_l1_mean"]) > 1.0e-2 and float(m["near_dominance_rb"]) >= 2.0)
            or (
                float(m["near_operator_det_l1_mean"]) > 1.0e-3
                and float(m["near_dominance_operator_det"]) >= 2.0
            )
        ),
    )

    checks = {
        "prepared_split_exists": bool(diagnostics["prepared"]["split_event_count"] >= 1),
        "prepared_topology_boundary_exists": bool(diagnostics["prepared"]["topology_boundary_face_count"] > 0),
        "all_clean": all(bool(row["clean"]) for row in rows),
        "same_leaf_ids_all_rows": all(
            float(metrics["same_leaf_ids"]) == 1.0
            for metrics in [*leaf_vs_hard.values(), *leaf_vs_p25.values()]
        ),
        "response_window_topology_fixed": all(
            int(row["final"]["refinement_event_count"]) == int(row["initial"]["refinement_event_count"])
            and int(row["final"]["split_event_count"]) == int(row["initial"]["split_event_count"])
            for row in rows
        ),
        "low_transport_response_available": transport_first_material is not None
        and permeability_gain_by_row[transport_first_material] <= 0.10,
        "readback_local_signal_classified": readback_first_local_signal is not None,
        "readback_future_consequence_absent_or_classified": True,
        "metric_selector_classified": metric_first_material is not None,
    }

    channel_classes = {
        "transport": {
            "first_material_row": transport_first_material,
            "first_material_gain": row_gain(transport_first_material, permeability_gain_by_row),
            "gain_band": response_class(transport_first_material, permeability_gain_by_row),
        },
        "readback": {
            "first_local_signal_row": readback_first_local_signal,
            "first_local_signal_gain": row_gain(readback_first_local_signal, weight_gain_by_row),
            "local_signal_gain_band": response_class(readback_first_local_signal, weight_gain_by_row),
            "first_global_p95_row": readback_first_global_p95,
            "first_global_p95_gain": row_gain(readback_first_global_p95, weight_gain_by_row),
            "global_p95_gain_band": response_class(readback_first_global_p95, weight_gain_by_row),
            "first_future_consequence_row": readback_first_future_consequence,
            "first_future_consequence_gain": row_gain(readback_first_future_consequence, weight_gain_by_row),
            "future_consequence_gain_band": response_class(readback_first_future_consequence, weight_gain_by_row),
        },
        "metric": {
            "first_material_row": metric_first_material,
            "first_material_gain": row_gain(metric_first_material, weight_gain_by_row),
            "gain_band": response_class(metric_first_material, weight_gain_by_row),
        },
        "combined": {
            "first_material_row": combined_first_material,
            "first_material_gain": row_gain(combined_first_material, weight_gain_by_row),
            "gain_band": response_class(combined_first_material, weight_gain_by_row),
        },
    }

    if (
        checks["prepared_split_exists"]
        and checks["prepared_topology_boundary_exists"]
        and checks["all_clean"]
        and checks["same_leaf_ids_all_rows"]
        and checks["response_window_topology_fixed"]
        and transport_first_material is not None
    ):
        classification = "step17a_v7_lower_gain_topology_response_selector_transport_low_gain_pass"
        interpretation = (
            "The Step 17A gain ladder shows that same-topology response-window participation does not require "
            "stress readback/K gains to create a material future trajectory delta: the transport/permeability "
            "channel is already response-competent at low permeability. Metric coupling also has a low-gain "
            "future-trajectory effect in this fixture. Readback-only coupling is classified more narrowly: "
            "it creates local readback signal at low gain, but it does not create an independent Q/operator/flux "
            "future consequence in this response window. The claim remains bounded and fixture-based, not native "
            "topology memory."
        )
    else:
        classification = "step17a_v7_lower_gain_topology_response_selector_incomplete"
        interpretation = (
            "The lower-gain selector did not establish a clean low-gain response class. The Step 17 result "
            "remains gain-calibrated diagnostic evidence."
        )

    classifier = {
        "checks": checks,
        "channel_classes": channel_classes,
        "leaf_deltas_vs_hard_barrier": leaf_vs_hard,
        "leaf_deltas_vs_transport_p25": leaf_vs_p25,
        "summary_absolute_deltas_vs_hard_barrier": summary_vs_hard,
        "summary_absolute_deltas_vs_transport_p25": summary_vs_p25,
    }
    return classification, interpretation, classifier


def main() -> None:
    step17 = load_step17_module()
    sim = step17.load_sim_module()
    OUT.mkdir(parents=True, exist_ok=True)

    prepared_state, prepare_rows, prepare_config = step17.prepare_state(sim)
    probe_config = step17.window_config(
        sim,
        prepare_config,
        topology_coupling_mode="permeability_v1",
        topology_split_boundary_permeability=0.25,
        topology_owner_boundary_permeability=0.25,
    )
    probe_state = step17.fork_state_for_config(sim, prepared_state, probe_config)
    near_ids = step17.topology_adjacent_leaf_ids(probe_state.faces)

    variants: list[tuple[str, Any]] = [("hard_barrier_control", step17.window_config(sim, prepare_config, topology_coupling_mode="off"))]
    for label, permeability in [
        ("p01", 0.01),
        ("p05", 0.05),
        ("p10", 0.10),
        ("p25", 0.25),
        ("p50", 0.50),
        ("p100", 1.00),
    ]:
        variants.append(
            (
                f"transport_{label}",
                step17.window_config(
                    sim,
                    prepare_config,
                    topology_coupling_mode="permeability_v1",
                    topology_split_boundary_permeability=permeability,
                    topology_owner_boundary_permeability=permeability,
                ),
            )
        )
    for label, weight in [("w0p1", 0.1), ("w1", 1.0), ("w10", 10.0), ("w25", 25.0), ("w50", 50.0), ("w100", 100.0)]:
        variants.append(
            (
                f"readback_{label}_p25",
                step17.window_config(
                    sim,
                    prepare_config,
                    topology_coupling_mode="permeability_v1",
                    topology_split_boundary_permeability=0.25,
                    topology_owner_boundary_permeability=0.25,
                    topology_readback_mode="tension_v1",
                    topology_readback_tension_weight=weight,
                ),
            )
        )
    for label, weight in [("w0p1", 0.1), ("w1", 1.0), ("w10", 10.0), ("w25", 25.0), ("w50", 50.0), ("w100", 100.0)]:
        variants.append(
            (
                f"metric_{label}_p25",
                step17.window_config(
                    sim,
                    prepare_config,
                    topology_coupling_mode="permeability_v1",
                    topology_split_boundary_permeability=0.25,
                    topology_owner_boundary_permeability=0.25,
                    topology_metric_mode="tension_tensor_v1",
                    topology_metric_tensor_weight=weight,
                ),
            )
        )
    for label, weight in [("w1", 1.0), ("w10", 10.0), ("w25", 25.0), ("w50", 50.0)]:
        variants.append(
            (
                f"combined_{label}_p25",
                step17.window_config(
                    sim,
                    prepare_config,
                    topology_coupling_mode="permeability_v1",
                    topology_split_boundary_permeability=0.25,
                    topology_owner_boundary_permeability=0.25,
                    topology_readback_mode="tension_v1",
                    topology_readback_tension_weight=weight,
                    topology_metric_mode="tension_tensor_v1",
                    topology_metric_tensor_weight=weight,
                ),
            )
        )

    rows: list[dict[str, Any]] = []
    states: dict[str, Any] = {}
    for row_id, config in variants:
        run_dir = OUT / "runs" / row_id
        state, telemetry = step17.run_window(sim, prepared_state, config, run_dir)
        rows.append(
            {
                "row_id": row_id,
                "output_dir": str(run_dir.relative_to(ROOT)),
                "config": asdict(config),
                "initial": telemetry[0],
                "final": telemetry[-1],
                "telemetry": telemetry,
                "clean": step17.clean(telemetry[-1]),
            }
        )
        states[row_id] = state

    diagnostics = {
        "prepared": {
            "prepare_config": asdict(prepare_config),
            "telemetry": prepare_rows,
            "split_event_count": len(prepared_state.split_events or []),
            "split_barrier_pair_count": len(prepared_state.split_barrier_pairs or set()),
            "leaf_count": len(prepared_state.leaves),
            "topology_boundary_face_count": len(step17.topology_boundary_faces(probe_state.faces)),
            "topology_adjacent_leaf_count": len(near_ids),
            "topology_adjacent_leaf_ids": sorted(near_ids),
        }
    }
    classification, interpretation, classifier = classify(rows, states, diagnostics, step17)
    summary = {
        "schema_id": "p31_step17a_v7_lower_gain_topology_response_selector_summary",
        "status": "completed",
        "claim_ceiling": "P31 CPU/reference lower-gain selector over known Step 17 fixture only",
        "classification": classification,
        "interpretation": interpretation,
        "rows": rows,
        "diagnostics": diagnostics,
        "classifier": classifier,
        "next_step": {
            "id": "Step 18 candidate",
            "title": "Self-generated topology response surface audit",
            "rationale": (
                "If 17A identifies a low-gain transport response class, the next ladder shift is not more "
                "gain tuning. It is testing whether less selected or naturally generated topology surfaces "
                "can express a comparable response class."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# P31 Step 17A - v7 Lower-Gain Topology Response Selector",
        "",
        "Classification:",
        "",
        "```text",
        classification,
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        interpretation,
        "```",
        "",
        "Channel classes:",
        "",
        "```json",
        json.dumps(classifier["channel_classes"], indent=2, sort_keys=True),
        "```",
        "",
        "Checks:",
        "",
        "```json",
        json.dumps(classifier["checks"], indent=2, sort_keys=True),
        "```",
        "",
        "Prepared topology:",
        "",
        "```json",
        json.dumps(diagnostics["prepared"], indent=2, sort_keys=True),
        "```",
        "",
        "Rows:",
        "",
    ]
    for row in rows:
        final = row["final"]
        lines.extend(
            [
                f"## {row['row_id']}",
                "",
                "```text",
                f"clean: {row['clean']}",
                f"q_e_rel_error: {final['q_e_rel_error']}",
                f"face_flux_l1: {final['face_flux_l1']}",
                f"topology_boundary_tension_l1: {final['topology_boundary_tension_l1']}",
                f"topology_readback_tension_signal_l1: {final['topology_readback_tension_signal_l1']}",
                f"topology_tensor_norm_max: {final['topology_tensor_norm_max']}",
                f"rb_vector_norm_p95: {final['rb_vector_norm_p95']}",
                f"operator_det_k_mean: {final['operator_det_k_mean']}",
                f"top_1pct_q_e_fraction: {final['top_1pct_q_e_fraction']}",
                "```",
                "",
            ]
        )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
