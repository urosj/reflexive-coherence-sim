#!/usr/bin/env python3
"""Section E0 policy lock artifact for Appendix-C report-only semantic-event pilot."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_e0_appendix_c_event_policy_lock_v1"
POLICY_ID = "p22_e0_appendix_c_event_policy_lock_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S031-e010-i9-sectione0-event-policy-lock-2026-03-13-r1"
DEFAULT_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_event/p22_appendix_c_event_policy_report_only_v1.json"
)


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload at {path}")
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
    lines = [
        "# P22 E0 Event Policy Lock",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(
        [
            "",
            "## Locked Pins",
            "",
            f"- witness_policy_id: `{payload['locked_pins']['witness_policy_id']}`",
            f"- event_policy_id: `{payload['locked_pins']['event_policy_id']}`",
            f"- runtime_action_cap: `{payload['locked_pins']['runtime_action_cap']}`",
            f"- primary_daughter_target_kind: `{payload['locked_pins']['primary_daughter_target_kind']}`",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--policy-path", default=DEFAULT_POLICY_PATH)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    policy_path = (ROOT / args.policy_path).resolve()
    policy = _read_json(policy_path)
    contract = policy.get("policy_contract") or {}
    scope = policy.get("scope") or {}
    admissibility = policy.get("admissibility") or {}
    non_override = policy.get("non_override") or {}

    checks = {
        "schema_id_ok": str(policy.get("schema_id") or "") == "p22_appendix_c_event_policy_v1",
        "policy_id_ok": str(policy.get("policy_id") or "") == "p22_appendix_c_event_policy_report_only_v1",
        "scope_explore_only_ok": bool(scope.get("explore_only")) is True,
        "scope_non_promotion_ok": bool(scope.get("non_promotion")) is True,
        "scope_runtime_split_disabled_ok": bool(scope.get("runtime_split_operator_in_scope")) is False,
        "witness_policy_pin_ok": (
            "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1"
            in [str(x) for x in (contract.get("allowed_witness_policy_ids") or [])]
        ),
        "status_cap_ok": str(contract.get("status_cap") or "") == "semantic_event_report_only",
        "runtime_action_cap_ok": str(contract.get("runtime_action_cap") or "") == "emit_only",
        "primary_target_kind_ok": (
            str(contract.get("primary_daughter_target_kind") or "") == "later_daughter_support_centroids"
        ),
        "secondary_non_override_ok": bool(contract.get("secondary_cannot_override_primary")) is True,
        "negative_control_hard_fail_ok": bool(admissibility.get("negative_controls_must_remain_negative")) is True,
        "fail_closed_ok": bool(admissibility.get("failure_taxonomy_fail_closed")) is True,
        "non_override_ok": (
            bool(non_override.get("event_layer_additive_only")) is True
            and bool(non_override.get("shadow_partition_override_allowed")) is False
            and bool(non_override.get("split_block_taxonomy_override_allowed")) is False
            and bool(non_override.get("claim_lane_override_allowed")) is False
        ),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section_e0_event_policy_lock",
        },
        "inputs": {
            "policy_path": _rel(policy_path),
            "policy_sha256": _sha256(policy_path),
        },
        "locked_pins": {
            "witness_policy_id": "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
            "event_policy_id": "p22_appendix_c_event_policy_report_only_v1",
            "runtime_action_cap": "emit_only",
            "primary_daughter_target_kind": "later_daughter_support_centroids",
        },
        "checks": checks,
    }

    summary_json = reports / "p22_e0_appendix_c_event_policy_lock_v1.json"
    summary_md = reports / "p22_e0_appendix_c_event_policy_lock_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md, policy_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section_e0_event_policy_lock",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
