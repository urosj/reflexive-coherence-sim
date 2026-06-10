#!/usr/bin/env python3
"""Appendix F-A semantic-layering lock artifact builder (documentation/policy lock only)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_f0_semantic_layering_lock_summary_v1"
LOCK_POLICY_ID = "p22_f0_semantic_layering_lock_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S049-e022-i13-appendixfa-semantic-layering-lock-2026-03-19-r1"
DEFAULT_LAYERING_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_semantic_layering_lock_v1.json"
)
DEFAULT_EVENT_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_event/p22_appendix_c_event_policy_report_only_v1.json"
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
        "# P22 F0 Semantic Layering Lock",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Locked Pins",
        "",
        f"- witness_policy_ids: `{', '.join(pins['witness_policy_ids'])}`",
        f"- event_policy_id: `{pins['event_policy_id']}`",
        f"- action_policy_id: `{pins['action_policy_id']}`",
        f"- action_status_ladder: `{', '.join(pins['action_status_ladder'])}`",
        f"- action_runtime_ladder: `{', '.join(pins['action_runtime_ladder'])}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--layering-policy-path", default=DEFAULT_LAYERING_POLICY_PATH)
    parser.add_argument("--event-policy-path", default=DEFAULT_EVENT_POLICY_PATH)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    layering_policy_path = (ROOT / args.layering_policy_path).resolve()
    event_policy_path = (ROOT / args.event_policy_path).resolve()
    layering = _read_json(layering_policy_path)
    event_policy = _read_json(event_policy_path)

    scope = layering.get("scope") or {}
    layers = layering.get("semantic_layers") or {}
    event_action_separation = layering.get("event_action_separation") or {}
    mechanical_neutrality = layering.get("mechanical_neutrality") or {}
    current_stage_caps = layering.get("current_stage_caps") or {}
    non_override = layering.get("non_override") or {}
    event_contract = event_policy.get("policy_contract") or {}

    witness_policy_ids = [str(x) for x in (layers.get("witness_policy_ids") or [])]
    action_status_ladder = [str(x) for x in (layers.get("action_status_ladder") or [])]
    action_runtime_ladder = [str(x) for x in (layers.get("action_runtime_ladder") or [])]
    event_policy_id = str(layers.get("event_policy_id") or "")
    action_policy_id = str(layers.get("action_policy_id") or "")
    expected_event_policy_id = str(event_policy.get("policy_id") or "")

    checks = {
        "layering_schema_id_ok": (
            str(layering.get("schema_id") or "") == "p22_appendix_c_action_semantic_layering_lock_schema_v1"
        ),
        "layering_policy_id_ok": str(layering.get("policy_id") or "") == "p22_appendix_c_action_semantic_layering_lock_v1",
        "scope_explore_only_ok": bool(scope.get("explore_only")) is True,
        "scope_non_promotion_ok": bool(scope.get("non_promotion")) is True,
        "scope_runtime_split_disabled_ok": bool(scope.get("runtime_split_operator_in_scope")) is False,
        "three_policy_separation_declared_ok": (
            len(witness_policy_ids) > 0 and bool(event_policy_id) and bool(action_policy_id)
        ),
        "event_policy_reference_ok": event_policy_id == expected_event_policy_id,
        "event_status_source_locked_to_appendix_e_ok": (
            str(layers.get("event_status_semantics_source") or "") == "appendix_e_policy_locked"
        ),
        "action_policy_id_distinct_ok": action_policy_id != event_policy_id,
        "action_status_ladder_ok": action_status_ladder == ["none", "candidate", "bifurcation_preview_only"],
        "action_runtime_ladder_ok": action_runtime_ladder == ["none", "emit_only", "bifurcation_preview_only"],
        "event_status_ladder_not_mutated_here_ok": (
            "semantic_event_report_only" in [str(x) for x in (event_contract.get("allowed_statuses") or [])]
            and str(event_contract.get("status_cap") or "") == "semantic_event_report_only"
        ),
        "event_action_separation_lock_ok": (
            bool(event_action_separation.get("event_status_mutated_by_action_layer")) is False
            and bool(event_action_separation.get("action_layer_may_depend_on_event_layer")) is True
            and bool(event_action_separation.get("action_layer_may_redefine_event_layer")) is False
        ),
        "mechanical_neutrality_lock_ok": (
            bool(mechanical_neutrality.get("pde_evolution_mutation_allowed")) is False
            and bool(mechanical_neutrality.get("support_mutation_allowed")) is False
            and bool(mechanical_neutrality.get("preview_fields_additive_only")) is True
        ),
        "current_stage_caps_lock_ok": (
            str(current_stage_caps.get("max_action_status") or "") == "bifurcation_preview_only"
            and str(current_stage_caps.get("max_action_runtime") or "") == "bifurcation_preview_only"
            and [str(x) for x in (current_stage_caps.get("prohibited_runtime_actions") or [])]
            == ["seed_daughters", "mutate_support", "execute_split"]
        ),
        "carryforward_non_override_ok": (
            bool(non_override.get("carryforward_surfaces_non_override")) is True
            and bool(non_override.get("shadow_partition_override_allowed")) is False
            and bool(non_override.get("split_block_taxonomy_override_allowed")) is False
            and bool(non_override.get("claim_lane_override_allowed")) is False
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
            "phase": "appendix_fa_semantic_layering_lock",
        },
        "inputs": {
            "layering_policy_path": _rel(layering_policy_path),
            "layering_policy_sha256": _sha256(layering_policy_path),
            "event_policy_path": _rel(event_policy_path),
            "event_policy_sha256": _sha256(event_policy_path),
        },
        "locked_pins": {
            "witness_policy_ids": witness_policy_ids,
            "event_policy_id": event_policy_id,
            "action_policy_id": action_policy_id,
            "action_status_ladder": action_status_ladder,
            "action_runtime_ladder": action_runtime_ladder,
            "event_status_semantics_source": str(layers.get("event_status_semantics_source") or ""),
            "max_action_status": str(current_stage_caps.get("max_action_status") or ""),
            "max_action_runtime": str(current_stage_caps.get("max_action_runtime") or ""),
        },
        "checks": checks,
    }

    summary_json = reports / "p22_f0_semantic_layering_lock_summary_v1.json"
    summary_md = reports / "p22_f0_semantic_layering_lock_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md, layering_policy_path, event_policy_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": LOCK_POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_fa_semantic_layering_lock",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
