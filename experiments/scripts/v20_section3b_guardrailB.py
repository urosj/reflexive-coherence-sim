#!/usr/bin/env python3
"""Paper-20 Section-3B: Guardrail-B terminology compliance."""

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

COMPLIANCE_SCHEMA_ID = "v20_guardrailB_terminology_compliance_v1"
DEFAULT_BASIN_TYPE = "geometric_identity_cluster"
DEFAULT_SPATIAL_EVIDENCE = "none"
SPATIAL_EVIDENCE_ALLOWED: frozenset[str] = frozenset({"none", "partial", "strong"})
SPATIAL_EVIDENCE_PAYLOAD_SCHEMA_ID = "v20_spatial_evidence_payload_v1"
SPATIAL_EVIDENCE_POLICY_ID = "v20_spatial_evidence_taxonomy_v1"
SPATIAL_EVIDENCE_REQUIRED_KEYS: tuple[str, ...] = ("evidence_kind", "artifact_ref", "method_id")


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
        raise ValueError("label records payload must be a list or an object with records list")
    out: list[Mapping[str, Any]] = []
    for idx, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise ValueError(f"label records entry {idx} must be an object")
        out.append(row)
    return out


def _validate_label_record(row: Mapping[str, Any]) -> dict[str, Any]:
    basin_type = str(row.get("basin_type") or DEFAULT_BASIN_TYPE).strip()
    spatial_evidence = str(row.get("spatial_basin_evidence") or DEFAULT_SPATIAL_EVIDENCE).strip()
    label_text = str(row.get("label_text") or row.get("label") or "")
    if spatial_evidence not in SPATIAL_EVIDENCE_ALLOWED:
        raise ValueError(
            "spatial_basin_evidence must be one of "
            + "|".join(sorted(SPATIAL_EVIDENCE_ALLOWED))
        )
    if basin_type != DEFAULT_BASIN_TYPE and spatial_evidence == DEFAULT_SPATIAL_EVIDENCE:
        raise ValueError("Non-default basin_type requires spatial_basin_evidence != none")
    evidence_payload = row.get("spatial_evidence_payload")
    if spatial_evidence == DEFAULT_SPATIAL_EVIDENCE:
        if evidence_payload not in (None, {}, []):
            raise ValueError("spatial_evidence_payload must be empty when spatial_basin_evidence=none")
    else:
        if not isinstance(evidence_payload, Mapping):
            raise ValueError("spatial_evidence_payload must be an object when spatial_basin_evidence is partial|strong")
        missing = [key for key in SPATIAL_EVIDENCE_REQUIRED_KEYS if not str(evidence_payload.get(key) or "").strip()]
        if missing:
            raise ValueError(f"spatial_evidence_payload missing required keys: {missing}")
    guardrails.assert_gic_terminology_guard(
        label_text,
        spatial_evidence={
            "basin_type": basin_type,
            "spatial_basin_evidence": spatial_evidence,
        },
    )
    return {
        "landscape_id": str(row.get("landscape_id") or ""),
        "gic_id": str(row.get("gic_id") or ""),
        "basin_type": basin_type,
        "spatial_basin_evidence": spatial_evidence,
        "spatial_evidence_payload": dict(evidence_payload) if isinstance(evidence_payload, Mapping) else None,
        "label_text": label_text,
        "validation": "pass",
    }


def build_terminology_compliance_artifact(
    *,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    label_records_payloads: Sequence[tuple[Path, Any]] = (),
) -> dict[str, Any]:
    gic_targets = _extract_gic_targets(assignments_payload)
    default_records = [
        {
            "landscape_id": str(item["landscape_id"]),
            "gic_id": str(item["gic_id"]),
            "cluster_index": int(item["cluster_index"]),
            "row_count": int(item["row_count"]),
            "basin_type": DEFAULT_BASIN_TYPE,
            "spatial_basin_evidence": DEFAULT_SPATIAL_EVIDENCE,
            "spatial_label_allowed": False,
            "terminology_default_reason": "Guardrail-B default: no spatial evidence payload in Section-3B packet.",
        }
        for item in gic_targets
    ]

    evaluated_records: list[dict[str, Any]] = []
    evaluated_sources: list[dict[str, Any]] = []
    spatial_label_attempt_count = 0
    for path, payload in label_records_payloads:
        rows = _records_from_payload(payload)
        for row in rows:
            label_text = str(row.get("label_text") or row.get("label") or "")
            if "spatial basin" in label_text.lower():
                spatial_label_attempt_count += 1
            evaluated_records.append(_validate_label_record(row))
        evaluated_sources.append(
            {
                "path": str(path),
                "hash_sha256": f"sha256:{_sha256_path(path)}",
                "record_count": len(rows),
            }
        )

    payload: dict[str, Any] = {
        "schema_id": COMPLIANCE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-3B Guardrail-B terminology compliance"),
        "spatial_evidence_policy_id": SPATIAL_EVIDENCE_POLICY_ID,
        "spatial_evidence_payload_schema_id": SPATIAL_EVIDENCE_PAYLOAD_SCHEMA_ID,
        "spatial_evidence_allowed_values": sorted(SPATIAL_EVIDENCE_ALLOWED),
        "spatial_evidence_required_payload_keys": list(SPATIAL_EVIDENCE_REQUIRED_KEYS),
        "assignments_path": str(assignments_path),
        "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
        "defaults": {
            "basin_type": DEFAULT_BASIN_TYPE,
            "spatial_basin_evidence": DEFAULT_SPATIAL_EVIDENCE,
            "spatial_label_allowed": False,
        },
        "per_gic_defaults": default_records,
        "record_count": len(default_records),
        "evaluated_label_records": evaluated_records,
        "n_evaluated": len(evaluated_records),
        "missing_assets": ([] if label_records_payloads else ["no_label_records_supplied"]),
        "input_label_sources": evaluated_sources,
    }
    expected_targets = len(gic_targets)
    per_gic_ids = {(str(item["landscape_id"]), str(item["gic_id"])) for item in default_records}
    payload["section11_checks"] = {
        "default_basin_type_hard_check_pass": all(item["basin_type"] == DEFAULT_BASIN_TYPE for item in default_records),
        "per_gic_default_coverage_hard_check_pass": len(per_gic_ids) == expected_targets and len(default_records) == expected_targets,
        "spatial_label_evidence_gate_hard_check_pass": True,
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    payload["section12_watchlist"] = {
        "spatial_label_attempt_count": int(spatial_label_attempt_count),
        "spatial_claim_attempts_without_evidence": "ok",
        "terminology_drift": "ok",
    }
    payload["compliance_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("terminology-compliance", help="Emit Guardrail-B terminology compliance artifact.")
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--label-record", type=Path, action="append", default=[])
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "terminology-compliance":
        raise ValueError(f"Unsupported command: {args.cmd}")

    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
    out_path = _resolve(args.out, repo_root=ROOT)
    label_paths = [_resolve(path, repo_root=ROOT) for path in args.label_record]

    assignments_payload = _load_json(assignments_path)
    label_payloads = [(path, _load_json(path)) for path in label_paths]

    payload = build_terminology_compliance_artifact(
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        label_records_payloads=label_payloads,
    )
    _write_json(out_path, payload)
    print(
        json.dumps(
            {
                "status": "ok",
                "out": str(out_path),
                "schema_id": COMPLIANCE_SCHEMA_ID,
                "n_evaluated": payload["n_evaluated"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
