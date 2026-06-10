#!/usr/bin/env python3
"""Appendix H-A H0 split-era instrumentation boundary lock validator."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_h0_split_era_instrumentation_boundary_lock_summary_v1"
LOCK_POLICY_ID = "p22_h0_split_era_instrumentation_boundary_lock_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S073-e035-i15-appendixha-h0-boundary-lock-2026-03-20-r1"
DEFAULT_BOUNDARY_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_instrumentation/"
    "p22_appendix_c_split_era_instrumentation_boundary_lock_v1.json"
)


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    pins = payload["locked_pins"]
    lines = [
        "# P22 H0 Split-Era Instrumentation Boundary Lock",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Four-Stage Boundary",
        "",
    ]
    for row in pins["boundary_progression"]:
        lines.append(f"- `{row['appendix']}` -> `{row['semantic_role']}`")
    lines.extend(
        [
            "",
            "## Guardrails",
            "",
            f"- `instrumentation_layer_may_relate_to_prior_layers_but_may_not_redefine_them`: `{pins['instrumentation_layer_relation_not_redefinition']}`",
            f"- `legacy_no_split_and_split_aware_observer_dual_track_required`: `{pins['legacy_splitaware_dual_track_required']}`",
        ]
    )
    lines.extend(["", "## Checks", ""])
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--boundary-policy-path", default=DEFAULT_BOUNDARY_POLICY_PATH)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    boundary_policy_path = (ROOT / args.boundary_policy_path).resolve()
    boundary = _read_json(boundary_policy_path)

    scope = boundary.get("scope") or {}
    progression = list(boundary.get("boundary_progression") or [])
    guardrails = boundary.get("boundary_guardrails") or {}
    non_claim = boundary.get("non_claim_boundary") or {}

    expected_progression = [
        ("F", "descriptive_preview_only_bounded_consequence"),
        ("G", "bounded_actionable_seedability_support_affecting_consequence"),
        ("H", "split_era_instrumentation_validation"),
        ("I", "true_split_semantics_contract_execution_proposal"),
    ]
    observed_progression = [
        (str(x.get("appendix") or ""), str(x.get("semantic_role") or "")) for x in progression
    ]

    checks = {
        "boundary_schema_id_ok": (
            str(boundary.get("schema_id") or "")
            == "p22_appendix_c_split_era_instrumentation_boundary_lock_schema_v1"
        ),
        "boundary_policy_id_ok": (
            str(boundary.get("policy_id") or "")
            == "p22_appendix_c_split_era_instrumentation_boundary_lock_v1"
        ),
        "scope_explore_only_ok": bool(scope.get("explore_only")) is True,
        "scope_non_promotion_ok": bool(scope.get("non_promotion")) is True,
        "scope_runtime_split_disabled_ok": bool(scope.get("runtime_split_operator_in_scope")) is False,
        "four_stage_boundary_exact_order_ok": observed_progression == expected_progression,
        "h_stage_split_execution_disallowed_ok": bool(
            guardrails.get("h_stage_split_execution_allowed")
        )
        is False,
        "i_stage_only_split_execution_proposal_ok": bool(
            guardrails.get("i_stage_only_split_execution_proposal_allowed")
        )
        is True,
        "semantic_inheritance_non_override_ok": bool(
            guardrails.get("witness_event_preview_seedable_semantics_inherited_non_overridden")
        )
        is True,
        "instrumentation_semantics_versioned_separately_ok": bool(
            guardrails.get("instrumentation_semantics_versioned_separately")
        )
        is True,
        "instrumentation_layer_relation_not_redefinition_ok": bool(
            guardrails.get("instrumentation_layer_may_relate_to_prior_layers_but_may_not_redefine_them")
        )
        is True,
        "legacy_splitaware_dual_track_required_ok": bool(
            guardrails.get("legacy_no_split_and_split_aware_observer_dual_track_required")
        )
        is True,
        "non_claim_boundary_locked_ok": (
            bool(non_claim.get("split_occurrence_claim_allowed")) is False
            and bool(non_claim.get("split_execution_claim_allowed")) is False
            and bool(non_claim.get("support_severance_claim_allowed")) is False
            and bool(non_claim.get("lineage_transition_claim_allowed")) is False
            and bool(non_claim.get("autonomous_daughter_realization_claim_allowed")) is False
        ),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": LOCK_POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h0_boundary_lock",
        },
        "inputs": {
            "boundary_policy_path": _rel(boundary_policy_path),
            "boundary_policy_sha256": _sha256(boundary_policy_path),
        },
        "locked_pins": {
            "boundary_progression": [
                {"appendix": a, "semantic_role": b} for a, b in observed_progression
            ],
            "instrumentation_layer_relation_not_redefinition": bool(
                guardrails.get("instrumentation_layer_may_relate_to_prior_layers_but_may_not_redefine_them")
            ),
            "legacy_splitaware_dual_track_required": bool(
                guardrails.get("legacy_no_split_and_split_aware_observer_dual_track_required")
            ),
        },
        "checks": checks,
    }

    summary_json = reports / "p22_h0_split_era_instrumentation_boundary_lock_summary_v1.json"
    summary_md = reports / "p22_h0_split_era_instrumentation_boundary_lock_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": LOCK_POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h0_boundary_lock",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    print(_rel(summary_json))


if __name__ == "__main__":
    main()
