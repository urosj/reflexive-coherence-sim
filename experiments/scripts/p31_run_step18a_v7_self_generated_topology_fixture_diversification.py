#!/usr/bin/env python3
"""P31 Step 18A: v7 self-generated topology fixture diversification.

Step 18 showed self-generated topology response in one multi-gaussian fixture.
Step 18A keeps the same row family and classifier, but repeats it across a
small fixture set before any native/self-calibrated topology-memory claim.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
STEP18_SCRIPT = ROOT / "experiments" / "scripts" / "p31_run_step18_v7_self_generated_topology_coupling_response.py"
OUT = ROOT / "outputs" / "p31" / "step18a-v7-self-generated-topology-fixture-diversification-v1"


def load_step18_module() -> Any:
    spec = importlib.util.spec_from_file_location("p31_step18_for_step18a", STEP18_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {STEP18_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["p31_step18_for_step18a"] = module
    spec.loader.exec_module(module)
    return module


def make_blob_like_field(path: Path, *, kind: str) -> None:
    ny = nx = 16
    yy, xx = np.mgrid[0:ny, 0:nx]
    x = (xx + 0.5) / nx
    y = (yy + 0.5) / ny
    field = np.full((ny, nx), 0.45, dtype=np.float64)

    if kind == "legacy_blob_like":
        blobs = [
            (0.33, 0.38, 0.105, 0.045),
            (0.64, 0.58, 0.125, 0.038),
            (0.47, 0.70, 0.095, 0.024),
            (0.72, 0.30, 0.090, 0.018),
        ]
    elif kind == "bipolar_neck":
        blobs = [
            (0.34, 0.50, 0.095, 0.050),
            (0.66, 0.50, 0.095, 0.050),
            (0.50, 0.50, 0.070, 0.020),
        ]
    else:
        raise ValueError(f"unsupported fixture field kind {kind!r}")

    for cx, cy, sigma, amp in blobs:
        r2 = (x - cx) ** 2 + (y - cy) ** 2
        field += amp * np.exp(-0.5 * r2 / max(sigma**2, 1.0e-12))
    np.savez_compressed(path, C0=field)


def fixture_overrides(fixtures_dir: Path) -> dict[str, dict[str, Any]]:
    legacy_field = fixtures_dir / "legacy_blob_like_C0.npz"
    bipolar_field = fixtures_dir / "bipolar_neck_C0.npz"
    make_blob_like_field(legacy_field, kind="legacy_blob_like")
    make_blob_like_field(bipolar_field, kind="bipolar_neck")
    return {
        "multi_gaussian_reference": {
            "init_mode": "multi_gaussian",
            "background": 0.45,
            "amplitude": 0.10,
            "sigma": 3.0,
        },
        "single_gaussian": {
            "init_mode": "gaussian",
            "background": 0.45,
            "amplitude": 0.10,
            "sigma": 3.0,
        },
        "legacy_blob_like_field": {
            "init_mode": "field",
            "init_field": str(legacy_field),
            "init_field_key": "C0",
        },
        "bipolar_neck_field": {
            "init_mode": "field",
            "init_field": str(bipolar_field),
            "init_field_key": "C0",
        },
    }


def variant_configs(step18: Any, sim: Any, fixture: dict[str, Any]) -> list[tuple[str, Any]]:
    def cfg(**overrides: Any) -> Any:
        values = dict(fixture)
        values.update(overrides)
        return step18.base_config(sim, **values)

    return [
        ("hard_barrier_control", cfg(topology_coupling_mode="off")),
        (
            "owner_p001",
            cfg(
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.001,
                topology_owner_boundary_permeability=0.001,
            ),
        ),
        (
            "owner_p25",
            cfg(
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
            ),
        ),
        (
            "open_topology_p100",
            cfg(
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=1.0,
                topology_owner_boundary_permeability=1.0,
            ),
        ),
        (
            "metric_w0p01_p25",
            cfg(
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=0.01,
            ),
        ),
        (
            "readback_w50_p25",
            cfg(
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=50.0,
            ),
        ),
        (
            "combined_w1_p25",
            cfg(
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=1.0,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=1.0,
            ),
        ),
    ]


def run_fixture(step18: Any, sim: Any, fixture_id: str, fixture: dict[str, Any]) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    states: dict[str, Any] = {}
    configs: dict[str, Any] = {}
    for row_id, config in variant_configs(step18, sim, fixture):
        run_dir = OUT / "runs" / fixture_id / row_id
        state, telemetry = sim.run_simulation(config, output_dir=run_dir)
        rows.append(
            {
                "fixture_id": fixture_id,
                "row_id": row_id,
                "output_dir": str(run_dir.relative_to(ROOT)),
                "config": asdict(config),
                "final": telemetry[-1],
                "telemetry": telemetry,
                "clean": step18.clean(telemetry[-1]),
            }
        )
        states[row_id] = state
        configs[row_id] = config

    step18_classification, step18_interpretation, classifier = step18.classify(rows, states, configs)
    checks = classifier["checks"]
    material_classes: list[str] = []
    if checks.get("self_generated_transport_response"):
        material_classes.append("self_generated_topology_transport_response")
    if checks.get("self_generated_metric_response"):
        material_classes.append("self_generated_topology_metric_response")
    if checks.get("readback_policy_loop_effect_present"):
        material_classes.append("self_generated_topology_readback_policy_loop_effect")
    if not material_classes:
        material_classes.append("self_generated_topology_no_material_response")
    if not checks.get("all_clean") or not checks.get("all_rows_generate_split"):
        material_classes.append("self_generated_topology_unstable_or_mass_failure")

    if not checks.get("all_clean") or not checks.get("all_rows_generate_split"):
        classification = "self_generated_topology_unstable_or_mass_failure"
        interpretation = (
            f"{fixture_id} did not keep all rows clean and split-generating, so it cannot support "
            "self-generated topology response in Step 18A."
        )
    elif (
        checks.get("self_generated_transport_response")
        and checks.get("self_generated_metric_response")
        and checks.get("readback_policy_loop_effect_present")
        and checks.get("self_generated_operator_or_readback_localization")
    ):
        classification = "self_generated_topology_transport_metric_readback_policy_loop_fixture_pass"
        interpretation = (
            f"{fixture_id} reproduces the full Step 18A fixture class: generated topology produces transport "
            "response, metric/operator response, and readback policy-loop effect under the same declared "
            "v7 constitutive surfaces."
        )
    elif checks.get("self_generated_transport_response") and checks.get("self_generated_metric_response"):
        classification = "self_generated_topology_transport_metric_fixture_partial_readback_absent"
        interpretation = (
            f"{fixture_id} produces self-generated transport and metric/operator response, but the readback "
            "policy-loop effect is absent under this fixture. This is a partial topology-response fixture, not "
            "the full Step 18 class."
        )
    elif checks.get("self_generated_transport_response"):
        classification = "self_generated_topology_transport_response_fixture_partial"
        interpretation = (
            f"{fixture_id} produces self-generated transport response only; metric/readback response remains "
            "unsupported in this fixture."
        )
    else:
        classification = "self_generated_topology_no_material_response"
        interpretation = f"{fixture_id} did not produce a material self-generated topology response."

    return {
        "fixture_id": fixture_id,
        "fixture_overrides": fixture,
        "classification": classification,
        "interpretation": interpretation,
        "step18_classifier_classification": step18_classification,
        "step18_classifier_interpretation": step18_interpretation,
        "material_classes": material_classes,
        "rows": rows,
        "classifier": classifier,
    }


def aggregate(fixtures: list[dict[str, Any]]) -> tuple[str, str, dict[str, Any]]:
    pass_fixtures = [
        item["fixture_id"]
        for item in fixtures
        if item["classification"] == "self_generated_topology_transport_metric_readback_policy_loop_fixture_pass"
    ]
    partial_transport_metric_fixtures = [
        item["fixture_id"]
        for item in fixtures
        if item["classification"] == "self_generated_topology_transport_metric_fixture_partial_readback_absent"
    ]
    transport_fixtures = [
        item["fixture_id"]
        for item in fixtures
        if item["classifier"]["checks"].get("self_generated_transport_response")
    ]
    metric_fixtures = [
        item["fixture_id"]
        for item in fixtures
        if item["classifier"]["checks"].get("self_generated_metric_response")
    ]
    readback_policy_fixtures = [
        item["fixture_id"]
        for item in fixtures
        if item["classifier"]["checks"].get("readback_policy_loop_effect_present")
    ]
    clean_split_fixtures = [
        item["fixture_id"]
        for item in fixtures
        if item["classifier"]["checks"].get("all_clean") and item["classifier"]["checks"].get("all_rows_generate_split")
    ]
    non_reference_passes = [fixture_id for fixture_id in pass_fixtures if fixture_id != "multi_gaussian_reference"]

    checks = {
        "fixture_count": len(fixtures),
        "all_fixtures_clean_and_split": len(clean_split_fixtures) == len(fixtures),
        "reference_fixture_passed": "multi_gaussian_reference" in pass_fixtures,
        "at_least_one_non_reference_fixture_passed": bool(non_reference_passes),
        "transport_response_fixture_count": len(transport_fixtures),
        "metric_response_fixture_count": len(metric_fixtures),
        "readback_policy_loop_fixture_count": len(readback_policy_fixtures),
    }

    if checks["reference_fixture_passed"] and checks["at_least_one_non_reference_fixture_passed"]:
        classification = "step18a_self_generated_topology_response_diversifies_beyond_multi_fixture"
        interpretation = (
            "Step 18A shows that the Step 18 self-generated topology response class is not restricted to the "
            "original multi-gaussian fixture. At least one additional fixture generated split/refinement topology "
            "and expressed transport, metric/operator localization, and readback policy-loop effects under the "
            "same declared v7 constitutive surfaces. The result diversifies the fixture class; it still does not "
            "support native/self-calibrated topology memory."
        )
    elif checks["reference_fixture_passed"]:
        classification = "step18a_self_generated_topology_response_multi_fixture_only"
        interpretation = (
            "Step 18A reproduced the Step 18 class on the reference fixture but did not find the same full class "
            "outside that fixture. The result keeps Step 18 fixture-bounded."
        )
    else:
        classification = "step18a_self_generated_topology_response_reference_not_reproduced"
        interpretation = (
            "Step 18A did not reproduce the Step 18 full class in the reference fixture rerun, so the boundary "
            "must be rechecked before fixture diversification claims."
        )

    details = {
        "checks": checks,
        "pass_fixtures": pass_fixtures,
        "partial_transport_metric_fixtures": partial_transport_metric_fixtures,
        "non_reference_pass_fixtures": non_reference_passes,
        "clean_split_fixtures": clean_split_fixtures,
        "transport_fixtures": transport_fixtures,
        "metric_fixtures": metric_fixtures,
        "readback_policy_loop_fixtures": readback_policy_fixtures,
        "fixture_material_classes": {item["fixture_id"]: item["material_classes"] for item in fixtures},
    }
    return classification, interpretation, details


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 18A - v7 Self-Generated Topology Fixture Diversification",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        summary["interpretation"],
        "```",
        "",
        "Aggregate:",
        "",
        "```json",
        json.dumps(summary["aggregate"], indent=2, sort_keys=True),
        "```",
        "",
    ]
    for fixture in summary["fixtures"]:
        lines.extend(
            [
                f"## {fixture['fixture_id']}",
                "",
                "Classification:",
                "",
                "```text",
                fixture["classification"],
                "```",
                "",
                "Step 18 raw classifier:",
                "",
                "```text",
                fixture["step18_classifier_classification"],
                "```",
                "",
                "Material classes:",
                "",
                "```json",
                json.dumps(fixture["material_classes"], indent=2, sort_keys=True),
                "```",
                "",
                "Checks:",
                "",
                "```json",
                json.dumps(fixture["classifier"]["checks"], indent=2, sort_keys=True),
                "```",
                "",
                "Key rows:",
                "",
            ]
        )
        for row in fixture["rows"]:
            final = row["final"]
            lines.extend(
                [
                    f"### {row['row_id']}",
                    "",
                    "```text",
                    f"clean: {row['clean']}",
                    f"q_e_rel_error: {final['q_e_rel_error']}",
                    f"leaf_count: {final['leaf_count']}",
                    f"refinement_event_count: {final['refinement_event_count']}",
                    f"split_event_count: {final['split_event_count']}",
                    f"split_barrier_face_count: {final['split_barrier_face_count']}",
                    f"topology_boundary_actual_flux_l1: {final['topology_boundary_actual_flux_l1']}",
                    f"topology_boundary_tension_l1: {final['topology_boundary_tension_l1']}",
                    f"topology_readback_tension_signal_l1: {final['topology_readback_tension_signal_l1']}",
                    f"topology_tensor_norm_max: {final['topology_tensor_norm_max']}",
                    f"face_flux_l1: {final['face_flux_l1']}",
                    f"rb_vector_norm_p95: {final['rb_vector_norm_p95']}",
                    f"operator_det_k_mean: {final['operator_det_k_mean']}",
                    f"top_1pct_q_e_fraction: {final['top_1pct_q_e_fraction']}",
                    "```",
                    "",
                ]
            )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fixtures_dir = OUT / "fixtures"
    fixtures_dir.mkdir(parents=True, exist_ok=True)
    step18 = load_step18_module()
    sim = step18.load_sim_module()

    fixture_results = [
        run_fixture(step18, sim, fixture_id, overrides)
        for fixture_id, overrides in fixture_overrides(fixtures_dir).items()
    ]
    classification, interpretation, aggregate_details = aggregate(fixture_results)
    summary = {
        "schema_id": "p31_step18a_v7_self_generated_topology_fixture_diversification_summary",
        "status": "completed",
        "claim_ceiling": (
            "P31 CPU/reference self-generated topology coupling fixture diversification only; "
            "native/self-calibrated topology memory remains unsupported."
        ),
        "source_step": "outputs/p31/step18-v7-self-generated-topology-coupling-response-v1/",
        "classification": classification,
        "interpretation": interpretation,
        "aggregate": aggregate_details,
        "fixtures": fixture_results,
        "next_step": {
            "id": "Step 18B candidate",
            "title": "Topology response recurrence or native calibration boundary",
            "rationale": (
                "If fixture diversification passes, the next boundary should test whether generated topology "
                "surfaces can recur or self-calibrate rather than only respond under declared fixed gains."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
