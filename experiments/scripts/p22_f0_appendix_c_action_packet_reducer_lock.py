#!/usr/bin/env python3
"""Appendix F-A W3 precondition: packet-reducer lock artifact validator."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_f0_appendix_c_action_packet_reducer_lock_summary_v1"
LOCK_POLICY_ID = "p22_f0_appendix_c_action_packet_reducer_lock_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S057-e026-i13-appendixfa-w3-precondition-packet-reducer-lock-2026-03-20-r1"
DEFAULT_ACTION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_preview_v1.json"
)
DEFAULT_REDUCER_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_packet_reducer_policy_v1.json"
)
DEFAULT_W2_ROOT = "outputs/p22/S056-e025-i13-appendixfa-w2-preview-runner-2026-03-20-r2"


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
    lines = [
        "# P22 F0 W3 Packet Reducer Lock",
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

    lines.extend(["", "## Stable Anchor Observations", ""])
    for row in payload.get("stable_anchor_observations") or []:
        lines.append(
            f"- `{row['packet_id']}`: positive_steps=`{row['positive_steps']}/{row['sampled_steps']}`, "
            f"fraction=`{row['positive_fraction']}`, class=`{row['packet_classification']}`"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--action-policy-path", default=DEFAULT_ACTION_POLICY_PATH)
    parser.add_argument("--reducer-policy-path", default=DEFAULT_REDUCER_POLICY_PATH)
    parser.add_argument("--w2-root", default=DEFAULT_W2_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    action_policy_path = (ROOT / args.action_policy_path).resolve()
    reducer_policy_path = (ROOT / args.reducer_policy_path).resolve()
    w2_root = (ROOT / args.w2_root).resolve()
    w2_summary_path = w2_root / "reports" / "p22_appendix_f_preview_summary_v1.json"
    w2_rows_path = w2_root / "reports" / "p22_appendix_f_preview_rows_v1.json"

    action_policy = _read_json(action_policy_path)
    reducer_policy = _read_json(reducer_policy_path)
    w2_summary = _read_json(w2_summary_path)
    w2_rows_payload = _read_json(w2_rows_path)

    rows = w2_rows_payload.get("rows") or []
    if not isinstance(rows, list):
        raise ValueError("Invalid W2 rows payload")

    stable_rows = [r for r in rows if str(r.get("tranche") or "") == "stable_trusted_anchor"]
    non_stable_rows = [r for r in rows if str(r.get("tranche") or "") != "stable_trusted_anchor"]

    stable_obs: list[dict[str, Any]] = []
    for r in stable_rows:
        counts = r.get("appendix_c_action_status_counts") or {}
        if not isinstance(counts, dict):
            counts = {}
        pos_steps = int(counts.get("bifurcation_preview_only", 0) or 0)
        sampled_steps = int(sum(int(v) for v in counts.values())) if counts else 0
        pos_frac = float(r.get("appendix_c_action_packet_admissible_fraction") or 0.0)
        stable_obs.append(
            {
                "packet_id": str(r.get("packet_id") or ""),
                "positive_steps": pos_steps,
                "sampled_steps": sampled_steps,
                "positive_fraction": pos_frac,
                "packet_classification": str(r.get("packet_action_classification") or "none"),
            }
        )

    observed_fractions = sorted({round(float(x.get("positive_fraction") or 0.0), 2) for x in stable_obs})
    expected_fractions = sorted(
        {
            round(float(x.get("positive_fraction") or 0.0), 2)
            for x in ((reducer_policy.get("observed_anchor_evidence") or {}).get("stable_anchor_step_density") or [])
            if isinstance(x, dict)
        }
    )

    contract = action_policy.get("policy_contract") or {}
    packet_level = contract.get("packet_level_action_admissibility") or {}
    freeze_rules = reducer_policy.get("freeze_rules") or {}

    checks = {
        "reducer_policy_schema_id_ok": str(reducer_policy.get("schema_id") or "")
        == "p22_appendix_c_action_packet_reducer_policy_v1",
        "reducer_policy_id_ok": str(reducer_policy.get("policy_id") or "")
        == "p22_appendix_c_action_packet_reducer_policy_v1",
        "action_policy_references_reducer_policy_ok": str(packet_level.get("packet_reducer_policy") or "")
        == str(reducer_policy.get("policy_id") or ""),
        "w2_summary_all_pass_ok": bool((w2_summary.get("checks") or {}).get("all_pass")) is True,
        "w2_row_count_ok": int(w2_summary.get("counts", {}).get("row_count", 0)) == 8,
        "stable_anchor_row_count_ok": len(stable_rows) == 4,
        "stable_all_packet_positive_ok": all(
            str(r.get("packet_action_classification") or "none") == "bifurcation_preview_only"
            for r in stable_rows
        ),
        "non_stable_packet_positive_zero_ok": all(bool(r.get("action_positive")) is False for r in non_stable_rows),
        "any_positive_step_rule_consistent_ok": all(
            int(obs.get("positive_steps") or 0) >= 1
            and str(obs.get("packet_classification") or "none") == "bifurcation_preview_only"
            for obs in stable_obs
        ),
        "heterogeneous_density_observed_ok": observed_fractions == [0.05, 0.3],
        "heterogeneous_density_matches_policy_ok": observed_fractions == expected_fractions,
        "sparse_positive_allowed_contract_ok": bool((reducer_policy.get("reducer_contract") or {}).get("sparse_step_positivity_admissible")) is True,
        "dense_step_requirement_none_ok": str((reducer_policy.get("reducer_contract") or {}).get("dense_step_requirement") or "") == "none",
        "freeze_rules_present_ok": (
            bool(freeze_rules.get("reducer_semantics_change_requires_new_policy_id")) is True
            and bool(freeze_rules.get("implicit_reducer_changes_forbidden")) is True
        ),
        "future_mode_declaration_required_ok": sorted(
            [str(x) for x in (freeze_rules.get("future_wave_must_declare_packet_positivity_mode") or [])]
        )
        == sorted(["any_positive_step", "minimum_positive_fraction_threshold", "other_explicitly_versioned_reducer"]),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": LOCK_POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_fa_w3_packet_reducer_lock",
        },
        "inputs": {
            "action_policy_path": _rel(action_policy_path),
            "action_policy_sha256": _sha256(action_policy_path),
            "reducer_policy_path": _rel(reducer_policy_path),
            "reducer_policy_sha256": _sha256(reducer_policy_path),
            "w2_root": _rel(w2_root),
            "w2_summary_path": _rel(w2_summary_path),
            "w2_summary_sha256": _sha256(w2_summary_path),
            "w2_rows_path": _rel(w2_rows_path),
            "w2_rows_sha256": _sha256(w2_rows_path),
        },
        "stable_anchor_observations": stable_obs,
        "observed_fraction_set": observed_fractions,
        "checks": checks,
    }

    summary_json = reports / "p22_f0_appendix_c_action_packet_reducer_lock_summary_v1.json"
    summary_md = reports / "p22_f0_appendix_c_action_packet_reducer_lock_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md, action_policy_path, reducer_policy_path, w2_summary_path, w2_rows_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": LOCK_POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_fa_w3_packet_reducer_lock",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
