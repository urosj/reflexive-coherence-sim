#!/usr/bin/env python3
"""Paper-20 Section-3A: Guardrail-A directionality fail-closed compliance."""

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

COMPLIANCE_SCHEMA_ID = "v20_guardrailA_directionality_compliance_v1"
DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"
DIRECTIONALITY_FAMILY_KEY = "directionality_materiality"

REQUIRED_DELTA_TYPES: tuple[str, ...] = ("delta_random", "delta_proxy_aligned")
REQUIRED_DELTA_TYPE_ALIASES: dict[str, tuple[str, ...]] = {
    "delta_proxy_aligned": ("delta_grad_aligned",),
}
OPTIONAL_DELTA_TYPES: tuple[str, ...] = ("delta_orthogonal",)
REQUIRED_PERTURB_ARTIFACTS: tuple[str, ...] = (
    "perturb_anchor_inventory_v1",
    "perturb_return_metrics_v1",
    "directionality_delta_payload_v1",
)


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


def _extract_delta_types(payload: Mapping[str, Any]) -> list[str]:
    out: list[str] = []
    raw_delta = payload.get("delta_types")
    if isinstance(raw_delta, list):
        out.extend(str(item) for item in raw_delta if str(item).strip())
    raw_families = payload.get("perturb_families")
    if isinstance(raw_families, list):
        out.extend(str(item) for item in raw_families if str(item).strip())
    return sorted(set(out))


def _extract_gic_targets(assignments_payload: Mapping[str, Any] | None) -> list[dict[str, Any]]:
    if not isinstance(assignments_payload, Mapping):
        return []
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


def _required_delta_type_satisfied(*, required_delta_type: str, attempted: set[str]) -> bool:
    if required_delta_type in attempted:
        return True
    aliases = REQUIRED_DELTA_TYPE_ALIASES.get(required_delta_type, ())
    return any(alias in attempted for alias in aliases)


def build_directionality_compliance_artifact(
    *,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
    assignments_payload: Mapping[str, Any] | None = None,
    assignments_path: Path | None = None,
    perturb_artifact_payloads: Sequence[tuple[Path, Mapping[str, Any]]] = (),
    requested_directionality_confirmed: str | None = None,
) -> dict[str, Any]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload["threshold_policy_id"])
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    families = threshold_bundle_payload.get("threshold_families")
    if not isinstance(families, Mapping) or DIRECTIONALITY_FAMILY_KEY not in families:
        raise ValueError(f"threshold_families.{DIRECTIONALITY_FAMILY_KEY} missing from threshold bundle")
    family_obj = families[DIRECTIONALITY_FAMILY_KEY]
    if not isinstance(family_obj, Mapping):
        raise ValueError(f"threshold_families.{DIRECTIONALITY_FAMILY_KEY} must be an object")
    directionality_family = dict(family_obj)

    calibration_status = str(directionality_family.get("calibration_status") or "").strip() or "insufficient"
    insufficient_reason = str(directionality_family.get("insufficient_reason") or "").strip() or "missing_calibration_assets"
    pre_defaults = threshold_bundle_payload.get("pre_calibration_safe_defaults")
    defaults_map = pre_defaults if isinstance(pre_defaults, Mapping) else {}
    default_verdict = (
        str(directionality_family.get("verdict_before_calibration") or "").strip()
        or str(defaults_map.get("directionality_confirmed") or "").strip()
        or "insufficient"
    )
    directionality_confirmed = str(requested_directionality_confirmed).strip() if requested_directionality_confirmed else default_verdict
    directionality_basis = f"insufficient: {insufficient_reason}"

    if calibration_status != "calibrated":
        guardrails.assert_threshold_family_fail_closed_verdict(
            threshold_bundle_payload,
            family_key=DIRECTIONALITY_FAMILY_KEY,
            verdict_key="directionality_confirmed",
            verdict_value=directionality_confirmed,
        )

    perturb_inventory: list[dict[str, Any]] = []
    attempted_delta_types: set[str] = set()
    seen_schema_ids: set[str] = set()
    for path, payload in perturb_artifact_payloads:
        schema_id = str(payload.get("schema_id") or "").strip()
        delta_types = _extract_delta_types(payload)
        attempted_delta_types.update(delta_types)
        if schema_id:
            seen_schema_ids.add(schema_id)
        perturb_inventory.append(
            {
                "path": str(path),
                "schema_id": schema_id or "unknown",
                "hash_sha256": f"sha256:{_sha256_path(path)}",
                "delta_types": delta_types,
            }
        )

    missing_assets: list[str] = []
    for schema_id in REQUIRED_PERTURB_ARTIFACTS:
        if schema_id not in seen_schema_ids:
            missing_assets.append(f"missing_artifact:{schema_id}")
    for delta_type in REQUIRED_DELTA_TYPES:
        if not _required_delta_type_satisfied(required_delta_type=delta_type, attempted=attempted_delta_types):
            missing_assets.append(f"missing_delta_type:{delta_type}")
    for delta_type in OPTIONAL_DELTA_TYPES:
        if delta_type not in attempted_delta_types:
            missing_assets.append(f"optional_delta_type_absent:{delta_type}")

    gic_targets = _extract_gic_targets(assignments_payload)
    basis_payload = {
        "directionality_confirmed": directionality_confirmed,
        "directionality_basis": directionality_basis,
        "directionality_calibration_status": calibration_status,
        "directionality_threshold_policy_id": threshold_policy_id,
        "directionality_effect_size": {},
        "insufficient_reason": insufficient_reason,
    }
    basin_card_directionality_records = [
        {
            "landscape_id": str(item["landscape_id"]),
            "gic_id": str(item["gic_id"]),
            "cluster_index": int(item["cluster_index"]),
            "row_count": int(item["row_count"]),
            **basis_payload,
        }
        for item in gic_targets
    ]

    payload: dict[str, Any] = {
        "schema_id": COMPLIANCE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-3A Guardrail-A directionality compliance"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "directionality_materiality": {
            "family_policy_id": str(directionality_family.get("family_policy_id") or ""),
            "calibration_status": calibration_status,
            "insufficient_reason": insufficient_reason,
            "primary_metrics": list(directionality_family.get("primary_metrics") or []),
            "effect_rule": str(directionality_family.get("effect_rule") or ""),
            "verdict_before_calibration": default_verdict,
        },
        "directionality_confirmed_default": directionality_confirmed,
        "directionality_basis_default": directionality_basis,
        "attempted_delta_types": sorted(attempted_delta_types),
        "missing_assets": missing_assets,
        "n_evaluated": 0,
        "verdict": "insufficient" if calibration_status != "calibrated" else "pending_calibrated_evaluation",
        "basin_card_directionality_contract": {
            "required_fields": [
                "directionality_confirmed",
                "directionality_basis",
                "directionality_calibration_status",
                "directionality_threshold_policy_id",
                "directionality_effect_size",
                "insufficient_reason",
            ],
            "default_record": dict(basis_payload),
            "records": basin_card_directionality_records,
            "record_count": len(basin_card_directionality_records),
        },
        "inputs": {
            "required_perturb_artifacts": list(REQUIRED_PERTURB_ARTIFACTS),
            "required_delta_types": list(REQUIRED_DELTA_TYPES),
            "optional_delta_types": list(OPTIONAL_DELTA_TYPES),
            "threshold_bundle_path": str(threshold_bundle_path),
            "assignments_path": str(assignments_path) if assignments_path is not None else None,
            "assignments_hash_sha256": (f"sha256:{_sha256_path(assignments_path)}" if assignments_path is not None else None),
            "perturb_artifacts": perturb_inventory,
        },
    }

    payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "directionality_fail_closed_hard_check_pass": calibration_status != "calibrated" and directionality_confirmed == default_verdict,
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    payload["section12_watchlist"] = {
        "directionality_false_positives": "warn" if directionality_confirmed in {"true", "True", "1"} else "ok",
        "narrative_overreach": "ok" if directionality_confirmed != "true" else "warn",
        "missing_perturb_assets": "warn" if missing_assets else "ok",
        "calibration_status": calibration_status,
    }

    payload["compliance_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("directionality-compliance", help="Emit Guardrail-A directionality compliance artifact.")
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    p.add_argument("--gic-assignments", type=Path, default=None)
    p.add_argument("--perturb-artifact", type=Path, action="append", default=[])
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "directionality-compliance":
        raise ValueError(f"Unsupported command: {args.cmd}")

    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    out_path = _resolve(args.out, repo_root=ROOT)
    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT) if args.gic_assignments else None
    perturb_paths = [_resolve(path, repo_root=ROOT) for path in args.perturb_artifact]

    threshold_bundle_payload = _load_json(threshold_bundle_path)
    assignments_payload = _load_json(assignments_path) if assignments_path else None
    perturb_payloads = [(path, _load_json(path)) for path in perturb_paths]

    payload = build_directionality_compliance_artifact(
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        perturb_artifact_payloads=perturb_payloads,
    )
    _write_json(out_path, payload)
    print(
        json.dumps(
            {
                "status": "ok",
                "out": str(out_path),
                "schema_id": COMPLIANCE_SCHEMA_ID,
                "threshold_policy_id": payload["threshold_policy_id"],
                "verdict": payload["verdict"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
