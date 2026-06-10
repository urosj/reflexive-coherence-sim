#!/usr/bin/env python3
"""Appendix I-A I0 true split semantic-boundary lock validator."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_i0_true_split_boundary_lock_summary_v1"
LOCK_POLICY_ID = "p22_i0_true_split_boundary_lock_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S097-e048-i16-appendixia-i0-boundary-lock-2026-03-21-r1"
DEFAULT_BOUNDARY_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_split/"
    "p22_appendix_c_true_split_boundary_lock_v1.json"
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
        "# P22 I0 True Split Semantic Boundary Lock",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Five-Stage Boundary",
        "",
    ]
    for row in pins["boundary_progression"]:
        lines.append(f"- `{row['appendix']}` -> `{row['semantic_role']}`")
    lines.extend(
        [
            "",
            "## Lock Pins",
            "",
            f"- `runtime_split_operator_in_scope`: `{pins['runtime_split_operator_in_scope']}`",
            f"- `required_prior_layers`: `{', '.join(pins['required_prior_layers'])}`",
            f"- `execution_requires_all_prior_layers_validated`: `{pins['execution_requires_all_prior_layers_validated']}`",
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
    lineage_requirements = boundary.get("lineage_requirements") or {}
    guardrails = boundary.get("boundary_guardrails") or {}
    non_claim = boundary.get("non_claim_boundary") or {}

    expected_progression = [
        ("F", "descriptive_preview_only_bounded_consequence"),
        ("G", "bounded_actionable_seedability_support_affecting_consequence"),
        ("H", "split_era_instrumentation_validation"),
        ("I_PROPOSAL", "true_split_semantics_contract_proposal"),
        ("I_EXEC", "first_execution_wave_true_split_semantics"),
    ]
    observed_progression = [
        (str(x.get("appendix") or ""), str(x.get("semantic_role") or "")) for x in progression
    ]
    expected_required_layers = [
        "witness",
        "event",
        "preview_action",
        "seedable_action",
        "instrumentation",
    ]
    observed_required_layers = [str(x) for x in (lineage_requirements.get("required_prior_layers") or [])]

    checks = {
        "boundary_schema_id_ok": (
            str(boundary.get("schema_id") or "")
            == "p22_appendix_c_true_split_boundary_lock_schema_v1"
        ),
        "boundary_policy_id_ok": (
            str(boundary.get("policy_id") or "")
            == "p22_appendix_c_true_split_boundary_lock_v1"
        ),
        "scope_explore_only_ok": bool(scope.get("explore_only")) is True,
        "scope_non_promotion_ok": bool(scope.get("non_promotion")) is True,
        "scope_runtime_split_operator_in_scope_ok": bool(scope.get("runtime_split_operator_in_scope")) is True,
        "five_stage_boundary_exact_order_ok": observed_progression == expected_progression,
        "prior_layer_requirements_exact_ok": observed_required_layers == expected_required_layers,
        "execution_requires_prior_layers_validated_ok": bool(
            lineage_requirements.get("execution_requires_all_prior_layers_validated")
        )
        is True,
        "proposal_non_executing_lock_ok": bool(guardrails.get("proposal_layer_is_non_executing")) is True,
        "execution_first_mutating_stage_lock_ok": bool(
            guardrails.get("execution_layer_is_first_mutating_stage")
        )
        is True,
        "inherited_lineages_required_lock_ok": bool(
            guardrails.get("witness_event_preview_seedable_instrumentation_lineages_inherited_required")
        )
        is True,
        "split_semantics_change_first_allowed_in_i_exec_ok": bool(
            guardrails.get("i_exec_first_stage_split_semantics_may_change_from_none")
        )
        is True,
        "execution_tranche_restricted_lock_ok": bool(
            guardrails.get("execution_tranche_must_remain_restricted")
        )
        is True,
        "non_claim_boundary_locked_ok": (
            bool(non_claim.get("claim_lane_promotion_allowed")) is False
            and bool(non_claim.get("unrestricted_branching_allowed")) is False
            and bool(non_claim.get("merge_semantics_without_separate_versioning_allowed")) is False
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
            "phase": "appendix_ia_i0_boundary_lock",
        },
        "inputs": {
            "boundary_policy_path": _rel(boundary_policy_path),
            "boundary_policy_sha256": _sha256(boundary_policy_path),
        },
        "locked_pins": {
            "boundary_progression": [
                {"appendix": a, "semantic_role": b} for a, b in observed_progression
            ],
            "runtime_split_operator_in_scope": bool(scope.get("runtime_split_operator_in_scope")),
            "required_prior_layers": observed_required_layers,
            "execution_requires_all_prior_layers_validated": bool(
                lineage_requirements.get("execution_requires_all_prior_layers_validated")
            ),
        },
        "checks": checks,
    }

    summary_json = reports / "p22_i0_true_split_boundary_lock_summary_v1.json"
    summary_md = reports / "p22_i0_true_split_boundary_lock_summary_v1.md"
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
            "phase": "appendix_ia_i0_boundary_lock",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    print(_rel(summary_json))


if __name__ == "__main__":
    main()
