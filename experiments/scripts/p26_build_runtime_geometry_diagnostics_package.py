#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from landscape_compiler_core import dump_meta_json, iso_utc_now
from p26_compiled_field_adequacy_report_contract import validate_p26_compiled_field_adequacy_report
from p26_runtime_geometry_diagnostics_contract import validate_p26_runtime_geometry_diagnostics_package


K_TERMS_SCHEMA_NAME = "LandscapeKTermDiagnostics"
K_TERMS_SCHEMA_VERSION = "1.0.0"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lane-id", required=True, help="Lane identifier for the diagnostics package")
    parser.add_argument("--compiled-field-report", type=Path, required=True, help="Step-6 compiled-field adequacy report JSON")
    parser.add_argument("--k-terms-summary", type=Path, required=True, help="Offline K-term summary JSON")
    parser.add_argument("--out", type=Path, required=True, help="Output JSON path")
    parser.add_argument(
        "--transition-window-summary",
        type=Path,
        help="Optional transition-window summary JSON. If absent, an explicit placeholder is emitted.",
    )
    parser.add_argument(
        "--readback-flux-summary",
        type=Path,
        help="Optional runtime telemetry evidence JSON. If present, it upgrades readback/flux from placeholder to direct runtime measurement.",
    )
    return parser.parse_args()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _require_mapping(name: str, value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def _require_non_empty_string(name: str, value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _require_nonnegative_number(name: str, value: Any) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"{name} must be numeric")
    value_f = float(value)
    if value_f < 0.0:
        raise ValueError(f"{name} must be >= 0")
    return value_f


def _require_fraction(name: str, value: Any) -> float:
    value_f = _require_nonnegative_number(name, value)
    if value_f > 1.0:
        raise ValueError(f"{name} must satisfy 0 <= value <= 1")
    return value_f


def _validate_compiled_report_inputs(compiled_field_report: dict[str, Any]) -> None:
    if compiled_field_report.get("required_diagnostic_channels_emitted") is not True:
        raise ValueError("compiled_field_report must have required_diagnostic_channels_emitted=true")
    reports = _require_mapping("compiled_field_report.reports", compiled_field_report.get("reports"))
    for key in ("effective_measure_proxy_report", "compatibility_hints_report"):
        if key not in reports:
            raise ValueError(f"compiled_field_report.reports must include {key}")
    rich_report = reports.get("rich_region_descriptor_report")
    if rich_report is not None:
        _require_mapping("compiled_field_report.reports.rich_region_descriptor_report", rich_report)


def _validate_k_terms_summary(k_terms_summary: dict[str, Any]) -> None:
    if k_terms_summary.get("schema_name") != K_TERMS_SCHEMA_NAME:
        raise ValueError(f"k_terms_summary.schema_name must be {K_TERMS_SCHEMA_NAME}")
    if k_terms_summary.get("schema_version") != K_TERMS_SCHEMA_VERSION:
        raise ValueError(f"k_terms_summary.schema_version must be {K_TERMS_SCHEMA_VERSION}")

    xi = _require_mapping("k_terms_summary.xi", k_terms_summary.get("xi"))
    _require_nonnegative_number("k_terms_summary.xi.rms", xi.get("rms"))
    hotspot_threshold = xi.get("hotspot_threshold")
    if hotspot_threshold is not None:
        _require_nonnegative_number("k_terms_summary.xi.hotspot_threshold", hotspot_threshold)
    ridge_overlap = xi.get("hotspot_overlap_with_ridge")
    if ridge_overlap is not None:
        _require_fraction("k_terms_summary.xi.hotspot_overlap_with_ridge", ridge_overlap)

    zeta = _require_mapping("k_terms_summary.zeta", k_terms_summary.get("zeta"))
    available = zeta.get("available")
    if not isinstance(available, bool):
        raise ValueError("k_terms_summary.zeta.available must be boolean")
    if available:
        _require_nonnegative_number("k_terms_summary.zeta.rms", zeta.get("rms"))
        hotspot_threshold = zeta.get("hotspot_threshold")
        if hotspot_threshold is not None:
            _require_nonnegative_number("k_terms_summary.zeta.hotspot_threshold", hotspot_threshold)


def _validate_transition_window_summary(transition_window_summary: dict[str, Any]) -> None:
    _require_non_empty_string(
        "transition_window_summary.measurement_source",
        transition_window_summary.get("measurement_source"),
    )
    window_count = transition_window_summary.get("window_count")
    if not isinstance(window_count, int) or window_count < 0:
        raise ValueError("transition_window_summary.window_count must be a non-negative integer")


def _validate_readback_flux_summary(readback_flux_summary: dict[str, Any]) -> float:
    if readback_flux_summary.get("schema_name") != "P26RuntimeTelemetryEvidence":
        raise ValueError("readback_flux_summary.schema_name must be P26RuntimeTelemetryEvidence")
    readback = _require_mapping("readback_flux_summary.readback_flux_summary", readback_flux_summary.get("readback_flux_summary"))
    flux = _require_mapping("readback_flux_summary.readback_flux_summary.dCdt_flux_rms", readback.get("dCdt_flux_rms"))
    return _require_nonnegative_number("readback_flux_summary.readback_flux_summary.dCdt_flux_rms.mean", flux.get("mean"))


def _common_block(*, diagnostic_type: str, evidence_class: str, interpretation_boundary: str, artifact_ref: str, comparator_linked: bool, anchor_kind: str, anchor_id: str, realization_method: str, status: str) -> dict[str, Any]:
    return {
        "diagnostic_type": diagnostic_type,
        "evidence_class": evidence_class,
        "interpretation_boundary": interpretation_boundary,
        "artifact_ref": artifact_ref,
        "scope_linked": True,
        "comparator_linked": comparator_linked,
        "status": status,
        "anchor_metadata": {
            "anchor_kind": anchor_kind,
            "anchor_id": anchor_id,
            "realization_method": realization_method,
        },
    }


def build_package(*, lane_id: str, compiled_field_report: dict[str, Any], compiled_field_report_ref: str, k_terms_summary: dict[str, Any], k_terms_summary_ref: str, transition_window_summary: dict[str, Any] | None, transition_window_summary_ref: str | None, readback_flux_summary: dict[str, Any] | None, readback_flux_summary_ref: str | None) -> dict[str, Any]:
    _validate_compiled_report_inputs(compiled_field_report)
    _validate_k_terms_summary(k_terms_summary)
    if transition_window_summary is not None:
        _validate_transition_window_summary(transition_window_summary)
    readback_flux_rms: float | None = None
    if readback_flux_summary is not None:
        readback_flux_rms = _validate_readback_flux_summary(readback_flux_summary)

    comparator_linked = bool(compiled_field_report.get("matched_comparator_bundle_id"))
    reports = _require_mapping("compiled_field_report.reports", compiled_field_report.get("reports"))
    compatibility = _require_mapping("compiled_field_report.reports.compatibility_hints_report", reports.get("compatibility_hints_report"))
    effective = _require_mapping("compiled_field_report.reports.effective_measure_proxy_report", reports.get("effective_measure_proxy_report"))
    xi = _require_mapping("k_terms_summary.xi", k_terms_summary.get("xi"))
    zeta = _require_mapping("k_terms_summary.zeta", k_terms_summary.get("zeta"))

    claim_blockers: list[str] = []

    readback_available = bool(zeta.get("available")) or readback_flux_summary is not None
    if not readback_available:
        claim_blockers.append("readback/flux diagnostic remains proxy-placeholder until runtime flux-aligned evidence is present")
    if transition_window_summary is None:
        claim_blockers.append("transition-window summary remains a declared placeholder until Step 8 event artifacts are present")

    diagnostics: dict[str, Any] = {
        "effective_measure": {
            **_common_block(
                diagnostic_type="bounded_proxy",
                evidence_class="compile_attached_proxy",
                interpretation_boundary="Thresholded support area is a bounded proxy and not a closure witness by itself.",
                artifact_ref=f"{compiled_field_report_ref}#/reports/effective_measure_proxy_report",
                comparator_linked=comparator_linked,
                anchor_kind="global_support",
                anchor_id="thresholded_c0_support",
                realization_method="area_where_c0_exceeds_threshold",
                status="available",
            ),
            "summary": {
                "threshold": float(effective["threshold"]),
                "area_fraction": float(effective["area_fraction"]),
                "c0_max": float(effective["c0_max"]),
                "c0_mean": float(effective["c0_mean"]),
            },
        },
        "basin_compatibility": {
            **_common_block(
                diagnostic_type="bounded_proxy",
                evidence_class="compile_attached_proxy",
                interpretation_boundary="Declared corridor compatibility reflects authored geometry and does not by itself prove runtime transfer.",
                artifact_ref=f"{compiled_field_report_ref}#/reports/compatibility_hints_report",
                comparator_linked=comparator_linked,
                anchor_kind="declared_basin_graph",
                anchor_id="corridor_compatibility_table",
                realization_method="declared_valley_corridor_inventory",
                status="available",
            ),
            "summary": {
                "declared_corridors_count": int(len(compatibility.get("declared_corridors") or [])),
                "isolated_basins_count": int(len(compatibility.get("isolated_basins") or [])),
            },
        },
        "curvature_soft_mode": {
            **_common_block(
                diagnostic_type="bounded_proxy",
                evidence_class="offline_proxy",
                interpretation_boundary="Xi-map RMS and ridge overlap are curvature-like diagnostics, not a final Hessian object.",
                artifact_ref=f"{k_terms_summary_ref}#/xi",
                comparator_linked=comparator_linked,
                anchor_kind="ridge_overlap_proxy",
                anchor_id="xi_hotspot_vs_ridge",
                realization_method="quantile_hotspot_overlap",
                status="available",
            ),
            "summary": {
                "proxy_source": "xi_grad_sq_hotspot",
                "rms": float(xi["rms"]),
                "hotspot_threshold": xi.get("hotspot_threshold"),
                "ridge_overlap": xi.get("hotspot_overlap_with_ridge"),
            },
        },
    }

    if readback_flux_summary is not None:
        diagnostics["readback_flux"] = {
            **_common_block(
                diagnostic_type="direct_measurement",
                evidence_class="direct_runtime_measurement",
                interpretation_boundary="Runtime hook-stream flux/readback telemetry is direct runtime measurement; it does not by itself prove semantic transfer.",
                artifact_ref=f"{readback_flux_summary_ref}#/readback_flux_summary",
                comparator_linked=comparator_linked,
                anchor_kind="runtime_flux_readback",
                anchor_id="simulation_v22_dCdt_flux_rms",
                realization_method="hook_stream_post_divergence_flux_rms",
                status="available",
            ),
            "summary": {
                "proxy_source": "simulation_v22_hook_stream_post_divergence_dCdt_flux_rms",
                "available": True,
                "rms": float(readback_flux_rms),
                "placeholder_reason": None,
            },
        }
    elif bool(zeta.get("available")):
        diagnostics["readback_flux"] = {
            **_common_block(
                diagnostic_type="bounded_proxy",
                evidence_class="offline_proxy",
                interpretation_boundary="Zeta flux-hint RMS is a bounded readback/flux proxy, not an event-resolved runtime transfer proof.",
                artifact_ref=f"{k_terms_summary_ref}#/zeta",
                comparator_linked=comparator_linked,
                anchor_kind="flux_hint_proxy",
                anchor_id="zeta_rms",
                realization_method="gradient_hint_energy",
                status="available",
            ),
            "summary": {
                "proxy_source": "zeta_flux_hint",
                "available": True,
                "rms": float(zeta["rms"]),
                "placeholder_reason": None,
            },
        }
    else:
        diagnostics["readback_flux"] = {
            **_common_block(
                diagnostic_type="open_target_placeholder",
                evidence_class="open_target_placeholder",
                interpretation_boundary="Readback/flux alignment remains explicit placeholder work until runtime-aligned flux evidence is available.",
                artifact_ref=k_terms_summary_ref,
                comparator_linked=comparator_linked,
                anchor_kind="flux_alignment",
                anchor_id="step7_flux_placeholder",
                realization_method="placeholder_until_runtime_flux_diagnostic",
                status="placeholder",
            ),
            "summary": {
                "proxy_source": "step7_flux_placeholder",
                "available": None,
                "rms": None,
                "placeholder_reason": "k-term summary did not include zeta flux hints",
            },
        }

    if transition_window_summary is None:
        diagnostics["transition_window_summary"] = {
            **_common_block(
                diagnostic_type="open_target_placeholder",
                evidence_class="open_target_placeholder",
                interpretation_boundary="Transition windows are required for claim-ready collapse language but may remain explicit placeholders before Step 8 artifactization.",
                artifact_ref=transition_window_summary_ref or "step8_pending",
                comparator_linked=comparator_linked,
                anchor_kind="event_window",
                anchor_id="step8_pending",
                realization_method="placeholder_until_event_lifecycle_contract",
                status="placeholder",
            ),
            "summary": {
                "measurement_source": "step8_pending",
                "window_count": None,
                "placeholder_reason": "event lifecycle artifact contract not yet attached",
            },
        }
    else:
        diagnostics["transition_window_summary"] = {
            **_common_block(
                diagnostic_type="direct_measurement",
                evidence_class="direct_runtime_measurement",
                interpretation_boundary="Transition-window summaries are direct runtime measurements but still require later claim-control review.",
                artifact_ref=transition_window_summary_ref or "transition_window_summary.json",
                comparator_linked=comparator_linked,
                anchor_kind="event_window",
                anchor_id="runtime_transition_window",
                realization_method="declared_runtime_window_artifact",
                status="available",
            ),
            "summary": {
                "measurement_source": str(transition_window_summary["measurement_source"]),
                "window_count": int(transition_window_summary["window_count"]),
                "placeholder_reason": None,
            },
        }

    rich_descriptor = reports.get("rich_region_descriptor_report")
    if isinstance(rich_descriptor, dict):
        region_proxies = rich_descriptor.get("descriptor_region_proxies")
        if not isinstance(region_proxies, list):
            raise ValueError("rich_region_descriptor_report.descriptor_region_proxies must be an array")
        if rich_descriptor.get("source_authority") is not True:
            claim_blockers.append(
                "rich descriptor sidecar is non-authoritative source precondition, not runtime evidence"
            )
        diagnostics["rich_region_descriptor_proxies"] = {
            **_common_block(
                diagnostic_type="bounded_proxy",
                evidence_class="compile_attached_proxy",
                interpretation_boundary="Rich descriptor proxies are source/compile-attached region anchors and expected diagnostics, not runtime evidence or source-authoritative claim support.",
                artifact_ref=f"{compiled_field_report_ref}#/reports/rich_region_descriptor_report",
                comparator_linked=comparator_linked,
                anchor_kind="rich_region_descriptor",
                anchor_id=str(rich_descriptor["descriptor_bundle_id"]),
                realization_method="compiled_primitive_support_by_descriptor_id",
                status="available",
            ),
            "summary": {
                "descriptor_bundle_id": str(rich_descriptor["descriptor_bundle_id"]),
                "descriptor_status": str(rich_descriptor["descriptor_status"]),
                "source_authority": bool(rich_descriptor["source_authority"]),
                "lowering_status": str(rich_descriptor["lowering_status"]),
                "descriptor_count": int(len(rich_descriptor.get("descriptor_ids") or [])),
                "region_proxy_count": int(len(region_proxies)),
                "expected_diagnostics_count": int(len(rich_descriptor.get("expected_diagnostics") or [])),
                "non_claims_count": int(len(rich_descriptor.get("non_claims") or [])),
                "region_proxies": region_proxies,
            },
        }

    package = {
        "schema_id": "p26_runtime_geometry_diagnostics_package_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_26",
        "diagnostic_package_version": "1.0.0",
        "generated_at_utc": iso_utc_now(),
        "lane_id": lane_id,
        "compiled_field_adequacy_report_ref": compiled_field_report_ref,
        "compiled_field_adequacy_report_schema_id": "p26_compiled_field_adequacy_report_v1",
        "compiled_field_adequacy_report_schema_version": "1.0.0",
        "diagnostic_pack_version": str(compiled_field_report["diagnostic_pack_version"]),
        "provenance": {
            "declared_lane_role": str(compiled_field_report["declared_lane_role"]),
            "matched_comparator_bundle_id": str(compiled_field_report["matched_comparator_bundle_id"]),
            "source_bundle_id": str(compiled_field_report["source_bundle_id"]),
            "source_semantics_mode": str(compiled_field_report["source_semantics_mode"]),
            "translation_mode": str(compiled_field_report["translation_mode"]),
            "lowering_lane": str(compiled_field_report["lowering_lane"]),
            "semantic_authority": str(compiled_field_report["semantic_authority"]),
        },
        "package_status": "pass",
        "claim_readiness_blockers": claim_blockers,
        "diagnostics": diagnostics,
    }
    return package


def main() -> int:
    args = _parse_args()
    compiled_field_report = _load_json(args.compiled_field_report)
    compiled_errors = validate_p26_compiled_field_adequacy_report(compiled_field_report)
    if compiled_errors:
        raise ValueError("Invalid compiled-field adequacy report: " + "; ".join(compiled_errors))
    k_terms_summary = _load_json(args.k_terms_summary)
    transition_summary = _load_json(args.transition_window_summary) if args.transition_window_summary else None
    readback_summary = _load_json(args.readback_flux_summary) if args.readback_flux_summary else None

    package = build_package(
        lane_id=args.lane_id,
        compiled_field_report=compiled_field_report,
        compiled_field_report_ref=str(args.compiled_field_report),
        k_terms_summary=k_terms_summary,
        k_terms_summary_ref=str(args.k_terms_summary),
        transition_window_summary=transition_summary,
        transition_window_summary_ref=str(args.transition_window_summary) if args.transition_window_summary else None,
        readback_flux_summary=readback_summary,
        readback_flux_summary_ref=str(args.readback_flux_summary) if args.readback_flux_summary else None,
    )
    errors = validate_p26_runtime_geometry_diagnostics_package(package)
    if errors:
        raise ValueError("Invalid runtime geometry diagnostics package: " + "; ".join(errors))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    dump_meta_json(args.out, package)
    print(f"[OK] p26 runtime geometry diagnostics package written: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
