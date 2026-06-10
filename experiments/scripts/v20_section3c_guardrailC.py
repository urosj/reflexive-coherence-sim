#!/usr/bin/env python3
"""Paper-20 Section-3C: Guardrail-C noise-floor and leakage compliance."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

COMPLIANCE_SCHEMA_ID = "v20_guardrailC_noisefloor_leakage_compliance_v1"
DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"
DEVICE_CLASS_POLICY_ID = "v20_device_class_from_sim_device_v1"
DEVICE_CLASS_ALLOWED: frozenset[str] = frozenset({"cuda", "cpu", "other", "insufficient"})
NOISE_FLOOR_FAMILY_CANDIDATES = guardrails.NOISE_FLOOR_THRESHOLD_FAMILY_CANDIDATES
NOISE_FLOOR_FAMILY_CANONICAL_KEY = guardrails.NOISE_FLOOR_THRESHOLD_FAMILY_CANONICAL_KEY

LEAKAGE_ALLOWED = frozenset({"drift", "structural_leakage", "insufficient"})
STRUCTURAL_MARKER_KEYS: tuple[str, ...] = (
    "spark_cooccurs",
    "geometry_destabilization_cooccurs",
    "frozen_regime_cooccurs",
)
REQUIRED_LEAKAGE_KEYS: tuple[str, ...] = (
    "budget_proxy_name",
    "rb_off_noise_band",
    "redistribution_above_noise",
    "leakage_classification",
    "spark_cooccurs",
    "geometry_destabilization_cooccurs",
    "frozen_regime_cooccurs",
)
REQUIRED_COMPUTE_KEYS: tuple[str, ...] = ("sim_device",)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _as_bool(value: Any, *, key: str) -> bool:
    if isinstance(value, bool):
        return value
    raise ValueError(f"{key} must be boolean")


def _derive_device_class(sim_device: str) -> str:
    text = str(sim_device or "").strip().lower()
    if not text or text == "insufficient":
        return "insufficient"
    if "cuda" in text or text.startswith("gpu"):
        return "cuda"
    if "cpu" in text:
        return "cpu"
    return "other"


def _extract_gic_targets(assignments_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    targets: list[dict[str, Any]] = []
    for landscape in assignments_payload.get("landscapes", []):
        landscape_id = str(landscape.get("landscape_id") or "")
        assignments = landscape.get("assignments") or []
        by_gic: dict[str, dict[str, Any]] = {}
        for row in assignments:
            gic_id = str(row.get("gic_id") or f"gic_{int(row.get('cluster_index', 0))}")
            item = by_gic.setdefault(
                gic_id,
                {
                    "landscape_id": landscape_id,
                    "gic_id": gic_id,
                    "cluster_index": int(row.get("cluster_index", 0)),
                    "row_count": 0,
                },
            )
            item["row_count"] = int(item["row_count"]) + 1
        targets.extend(by_gic.values())
    targets.sort(key=lambda item: (str(item["landscape_id"]), str(item["gic_id"])))
    return targets


def _records_from_payload(payload: Any) -> list[Mapping[str, Any]]:
    if isinstance(payload, list):
        rows = payload
    elif isinstance(payload, Mapping):
        rows = payload.get("records")
    else:
        rows = None
    if not isinstance(rows, list):
        raise ValueError("redistribution payload must be a list or object with records list")
    out: list[Mapping[str, Any]] = []
    for idx, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise ValueError(f"redistribution records entry {idx} must be an object")
        out.append(row)
    return out


def _validate_noise_band(value: Any) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError("rb_off_noise_band must be an object")
    if "lower" not in value or "upper" not in value:
        raise ValueError("rb_off_noise_band must include lower and upper")
    return {"lower": value.get("lower"), "upper": value.get("upper")}


def _normalize_redistribution_record(
    row: Mapping[str, Any],
    *,
    strict_structural: bool,
) -> tuple[dict[str, Any], bool]:
    for key in REQUIRED_LEAKAGE_KEYS:
        if key not in row:
            raise ValueError(f"redistribution record missing required key: {key}")

    for key in REQUIRED_COMPUTE_KEYS:
        if key not in row:
            raise ValueError(f"redistribution record missing required key: {key}")

    sim_device = str(row.get("sim_device") or "").strip() or "insufficient"
    sim_device_class_raw = str(row.get("sim_device_class") or "").strip().lower()
    if sim_device_class_raw:
        sim_device_class = sim_device_class_raw
        sim_device_class_source = "provided"
    else:
        sim_device_class = _derive_device_class(sim_device)
        sim_device_class_source = "derived_from_sim_device"
    if sim_device_class not in DEVICE_CLASS_ALLOWED:
        raise ValueError(f"sim_device_class must be one of {sorted(DEVICE_CLASS_ALLOWED)}")

    record = {
        "landscape_id": str(row.get("landscape_id") or ""),
        "gic_id": str(row.get("gic_id") or ""),
        "budget_proxy_name": str(row.get("budget_proxy_name") or ""),
        "rb_off_noise_band": _validate_noise_band(row.get("rb_off_noise_band")),
        "sim_device": sim_device,
        "sim_device_class": sim_device_class,
        "sim_device_class_source": sim_device_class_source,
    }
    redistribution_above_noise_raw = row.get("redistribution_above_noise")
    if isinstance(redistribution_above_noise_raw, str):
        redistribution_above_noise = redistribution_above_noise_raw.strip()
        if redistribution_above_noise != "insufficient":
            raise ValueError("redistribution_above_noise string value must be 'insufficient'")
    else:
        redistribution_above_noise = _as_bool(redistribution_above_noise_raw, key="redistribution_above_noise")
    record["redistribution_above_noise"] = redistribution_above_noise

    leakage = str(row.get("leakage_classification") or "").strip()
    if leakage not in LEAKAGE_ALLOWED:
        raise ValueError("leakage_classification must be one of drift|structural_leakage|insufficient")

    markers = {
        "spark_cooccurs": _as_bool(row.get("spark_cooccurs"), key="spark_cooccurs"),
        "geometry_destabilization_cooccurs": _as_bool(
            row.get("geometry_destabilization_cooccurs"),
            key="geometry_destabilization_cooccurs",
        ),
        "frozen_regime_cooccurs": _as_bool(row.get("frozen_regime_cooccurs"), key="frozen_regime_cooccurs"),
    }
    record.update(markers)

    downgraded = False
    downgrade_reason = None
    if leakage == "structural_leakage":
        markers_present = any(bool(markers[key]) for key in STRUCTURAL_MARKER_KEYS)
        above_noise_true = redistribution_above_noise is True
        if (not markers_present) or (not above_noise_true):
            if strict_structural:
                raise ValueError("structural_leakage requires redistribution_above_noise=true and structural markers")
            leakage = "drift"
            downgraded = True
            downgrade_reason = "downgraded_structural_without_required_cooccurrence_or_noise_confirmation"
    if redistribution_above_noise is False and leakage == "insufficient":
        leakage = "drift"
        downgrade_reason = downgrade_reason or "below_noise_defaults_to_drift"

    if redistribution_above_noise == "insufficient":
        leakage = "insufficient"
        downgrade_reason = downgrade_reason or "insufficient_noise_floor_signal"

    record["leakage_classification"] = leakage
    record["leakage_downgraded"] = downgraded
    record["leakage_downgrade_reason"] = downgrade_reason
    return record, downgraded


def build_noisefloor_leakage_compliance_artifact(
    *,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    redistribution_payloads: Sequence[tuple[Path, Any]] = (),
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
    strict_structural: bool = False,
    allow_mixed_devices: bool = False,
) -> dict[str, Any]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload["threshold_policy_id"])
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )
    resolved_family_key, family_obj = guardrails.resolve_threshold_family(
        threshold_bundle_payload,
        candidate_keys=NOISE_FLOOR_FAMILY_CANDIDATES,
    )
    family_present = isinstance(family_obj, Mapping)
    family_status = str(family_obj.get("calibration_status") or "") if family_present else "absent"

    default_records = []
    for item in _extract_gic_targets(assignments_payload):
        default_records.append(
            {
                "landscape_id": str(item["landscape_id"]),
                "gic_id": str(item["gic_id"]),
                "cluster_index": int(item["cluster_index"]),
                "row_count": int(item["row_count"]),
                "threshold_policy_id": threshold_policy_id,
                "budget_proxy_name": "insufficient_missing_noise_floor",
                "rb_off_noise_band": {"lower": None, "upper": None},
                "redistribution_above_noise": "insufficient",
                "leakage_classification": "insufficient",
                "spark_cooccurs": False,
                "geometry_destabilization_cooccurs": False,
                "frozen_regime_cooccurs": False,
                "sim_device": "insufficient",
                "sim_device_class": "insufficient",
                "sim_device_class_source": "default_missing_noise_floor_assets",
                "insufficient_reason": "missing_noise_floor_artifacts",
            }
        )

    evaluated_records: list[dict[str, Any]] = []
    evaluated_sources: list[dict[str, Any]] = []
    downgrade_count = 0
    for path, payload in redistribution_payloads:
        rows = _records_from_payload(payload)
        for row in rows:
            normalized, downgraded = _normalize_redistribution_record(row, strict_structural=strict_structural)
            evaluated_records.append(normalized)
            if downgraded:
                downgrade_count += 1
        evaluated_sources.append(
            {
                "path": str(path),
                "hash_sha256": f"sha256:{_sha256_path(path)}",
                "record_count": len(rows),
            }
        )

    device_values = sorted(
        {
            str(row.get("sim_device_class"))
            for row in evaluated_records
            if str(row.get("sim_device_class") or "").strip()
            and str(row.get("sim_device_class")).strip() != "insufficient"
        }
    )
    mixed_devices = len(device_values) > 1
    if mixed_devices and not allow_mixed_devices:
        raise ValueError(f"Mixed-device aggregation rejected by default: devices={device_values}")

    all_required_present = True
    for row in evaluated_records if evaluated_records else default_records:
        if any(key not in row for key in REQUIRED_LEAKAGE_KEYS):
            all_required_present = False
            break
    structural_invalid_remaining = any(
        row.get("leakage_classification") == "structural_leakage"
        and (
            row.get("redistribution_above_noise") is not True
            or not any(bool(row.get(key)) for key in STRUCTURAL_MARKER_KEYS)
        )
        for row in evaluated_records
    )

    force_insufficient_due_missing_noise_floor_assets = not bool(redistribution_payloads)
    missing_assets: list[str] = []
    if not redistribution_payloads:
        missing_assets.append("no_noise_floor_payload_supplied")
    if not family_present:
        missing_assets.append(
            guardrails.missing_threshold_family_token(canonical_key=NOISE_FLOOR_FAMILY_CANONICAL_KEY)
        )
    elif family_status != "calibrated":
        missing_assets.append(f"uncalibrated_threshold_family:{resolved_family_key}")

    payload: dict[str, Any] = {
        "schema_id": COMPLIANCE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-3C Guardrail-C noise-floor and leakage compliance"
        ),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "assignments_path": str(assignments_path),
        "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
        "required_noise_floor_fields": list(REQUIRED_LEAKAGE_KEYS),
        "required_noise_floor_threshold_family_candidates": list(NOISE_FLOOR_FAMILY_CANDIDATES),
        "required_noise_floor_threshold_family_canonical_key": NOISE_FLOOR_FAMILY_CANONICAL_KEY,
        "resolved_noise_floor_threshold_family_key": resolved_family_key,
        "noise_floor_threshold_family_present": bool(family_present),
        "noise_floor_threshold_family_calibration_status": family_status,
        "required_compute_fields": list(REQUIRED_COMPUTE_KEYS),
        "cooccurrence_marker_fields": list(STRUCTURAL_MARKER_KEYS),
        "device_class_policy_id": DEVICE_CLASS_POLICY_ID,
        "device_class_allowed_values": sorted(DEVICE_CLASS_ALLOWED),
        "defaults": {
            "redistribution_above_noise": "insufficient",
            "leakage_classification": "insufficient",
        },
        "per_gic_defaults": default_records,
        "record_count": len(default_records),
        "evaluated_redistribution_records": evaluated_records,
        "n_evaluated": len(evaluated_records),
        "leakage_downgrade_count": int(downgrade_count),
        "missing_assets": missing_assets,
        "force_insufficient_due_missing_noise_floor_assets": bool(force_insufficient_due_missing_noise_floor_assets),
        "input_redistribution_sources": evaluated_sources,
        "mixed_device_classes": device_values,
        "mixed_device_allowed": bool(allow_mixed_devices),
    }
    if force_insufficient_due_missing_noise_floor_assets:
        if any(
            row.get("redistribution_above_noise") != "insufficient" or row.get("leakage_classification") != "insufficient"
            for row in default_records
        ):
            raise ValueError("Missing-noise-floor mode must force insufficient defaults for all per-GIC records")
    payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "missing_noise_floor_forces_insufficient_hard_check_pass": (
            (not force_insufficient_due_missing_noise_floor_assets)
            or all(
                row.get("redistribution_above_noise") == "insufficient"
                and row.get("leakage_classification") == "insufficient"
                for row in default_records
            )
        ),
        "noise_floor_fields_present_hard_check_pass": bool(all_required_present),
        "structural_leakage_gate_hard_check_pass": not structural_invalid_remaining,
        "mixed_device_rejection_hard_check_pass": bool((not mixed_devices) or allow_mixed_devices),
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    payload["section12_watchlist"] = {
        "missing_noise_floor_assets": "warn" if not redistribution_payloads else "ok",
        "missing_noise_floor_threshold_family": "warn" if not family_present else "ok",
        "uncalibrated_noise_floor_threshold_family": "warn" if family_present and family_status != "calibrated" else "ok",
        "leakage_downgrades": "warn" if downgrade_count > 0 else "ok",
        "mixed_device_classes": "warn" if mixed_devices else "ok",
        "narrative_overreach": "ok" if not structural_invalid_remaining else "warn",
    }
    payload["compliance_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("noisefloor-compliance", help="Emit Guardrail-C compliance artifact.")
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--redistribution-record", type=Path, action="append", default=[])
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    p.add_argument("--strict-structural", action="store_true")
    p.add_argument("--allow-mixed-devices", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "noisefloor-compliance":
        raise ValueError(f"Unsupported command: {args.cmd}")

    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
    out_path = _resolve(args.out, repo_root=ROOT)
    redistribution_paths = [_resolve(path, repo_root=ROOT) for path in args.redistribution_record]

    threshold_bundle_payload = _load_json(threshold_bundle_path)
    assignments_payload = _load_json(assignments_path)
    redistribution_payloads = [(path, _load_json(path)) for path in redistribution_paths]

    payload = build_noisefloor_leakage_compliance_artifact(
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        redistribution_payloads=redistribution_payloads,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        strict_structural=bool(args.strict_structural),
        allow_mixed_devices=bool(args.allow_mixed_devices),
    )
    _write_json(out_path, payload)
    print(
        json.dumps(
            {
                "status": "ok",
                "out": str(out_path),
                "schema_id": COMPLIANCE_SCHEMA_ID,
                "threshold_policy_id": payload["threshold_policy_id"],
                "n_evaluated": payload["n_evaluated"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
