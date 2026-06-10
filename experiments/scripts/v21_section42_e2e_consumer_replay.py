#!/usr/bin/env python3
"""Paper-21 S42 e2e consumer replay witness."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section42_e2e_consumer_replay_v1"
POLICY_ID = "v21_section42_e2e_consumer_replay_policy_v1"
FORBIDDEN_PROMOTION_TOKENS: tuple[str, ...] = (
    "level-c",
    "level c",
    "basin birth",
    "attractor count",
    "attractor-count",
    "split occurred",
    "certified split",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _json_all_pass(payload: Mapping[str, Any]) -> bool:
    return bool((payload.get("hard_checks") or {}).get("all_pass"))


def _collect_text(value: Any) -> list[str]:
    out: list[str] = []
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, Mapping):
        for v in value.values():
            out.extend(_collect_text(v))
    elif isinstance(value, list):
        for v in value:
            out.extend(_collect_text(v))
    return out


def build_report(
    *,
    fresh_hook_stream: Path,
    section1_gate_payload: Mapping[str, Any],
    section7_payload: Mapping[str, Any],
) -> dict[str, Any]:
    section1_inputs = section1_gate_payload.get("inputs") or {}
    hook_paths = [str(x) for x in (section1_inputs.get("hook_stream_paths") or []) if isinstance(x, str)]

    cross = section1_gate_payload.get("cross_family_compare") or {}
    scope_guard_text = str(section1_gate_payload.get("scope_guard") or "")
    intent_text = str(section1_gate_payload.get("intent") or "")
    scope_guard_non_promotion_ok = (
        ("compatibility" in scope_guard_text.lower() or "compatibility" in intent_text.lower())
        and ("not phenomenological equivalence" in scope_guard_text.lower() or "consumer readability only" in intent_text.lower())
    )
    packet_rows = [r for r in (section1_gate_payload.get("packet_contract_checks") or []) if isinstance(r, Mapping)]
    packet_semantics_ok = (
        len(packet_rows) > 0
        and all(str(r.get("sim_family") or "") == "v21" for r in packet_rows)
        and all(str(r.get("spark_semantics") or "") == "proxy_instability" for r in packet_rows)
        and all(str(r.get("split_semantics") or "") in {"none", "level_b_effective"} for r in packet_rows)
    )
    section7_scope = section7_payload.get("scope") or {}
    section7_interp = section7_payload.get("interpretation_scope") or {}
    section7_non_promotion_semantics_ok = (
        bool(section7_scope.get("compatibility_only_not_promotion"))
        and str(section7_scope.get("lane") or "") == "explore_only"
        and bool(section7_interp.get("non_promotion"))
        and str(section7_interp.get("scope") or "") == "compatibility_control_surface_carryover_check"
        and str(section7_interp.get("level") or "") in {"A", "B"}
    )
    all_text = " ".join(_collect_text({"section1": section1_gate_payload, "section7": section7_payload})).lower()
    forbidden_hits = sorted({t for t in FORBIDDEN_PROMOTION_TOKENS if t in all_text})

    hard_checks = {
        "section1_gate_schema_hard_check_pass": str(section1_gate_payload.get("schema_id") or "") == "v21_explore_compatibility_gate_v1",
        "section1_gate_all_pass_hard_check_pass": _json_all_pass(section1_gate_payload),
        "section1_gate_consumed_fresh_hook_stream_hard_check_pass": str(fresh_hook_stream) in set(hook_paths),
        "section1_cross_family_optin_effective_hard_check_pass": bool(cross.get("cross_family_opt_in_effective")),
        "section1_scope_guard_non_promotion_hard_check_pass": bool(scope_guard_non_promotion_ok),
        "section1_packet_semantic_provenance_hard_check_pass": bool(packet_semantics_ok),
        "section7_schema_hard_check_pass": str(section7_payload.get("schema_id") or "") == "v21_section7_consumer_compatibility_v1",
        "section7_all_pass_hard_check_pass": _json_all_pass(section7_payload),
        "section7_non_promotion_hard_check_pass": bool(((section7_payload.get("scope") or {}).get("compatibility_only_not_promotion"))),
        "section7_interpretation_scope_non_promotion_hard_check_pass": bool(section7_non_promotion_semantics_ok),
        "summary_surface_promotion_token_absent_hard_check_pass": len(forbidden_hits) == 0,
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "s42_e2e_consumer_replay",
        },
        "summary": {
            "fresh_hook_stream": str(fresh_hook_stream),
            "section1_cross_family_compare_detected": bool(cross.get("cross_family_detected")),
            "section1_reference_family_set": list(cross.get("reference_family_set") or []),
            "section1_packet_semantics_row_count": len(packet_rows),
            "section1_packet_semantics_lock_pass": bool(packet_semantics_ok),
            "section7_consumed_shape_contract_pass": bool(
                ((section7_payload.get("hard_checks") or {}).get("consumed_shape_contract_hard_check_pass"))
            ),
            "section7_non_promotion_semantics_pass": bool(section7_non_promotion_semantics_ok),
            "summary_surface_forbidden_promotion_token_hits": forbidden_hits,
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 S42 E2E Consumer Replay",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- fresh_hook_stream: `{summary.get('fresh_hook_stream')}`",
        f"- section1_cross_family_compare_detected: `{summary.get('section1_cross_family_compare_detected')}`",
        f"- section1_reference_family_set: `{summary.get('section1_reference_family_set')}`",
        f"- section1_packet_semantics_row_count: `{summary.get('section1_packet_semantics_row_count')}`",
        f"- section1_packet_semantics_lock_pass: `{summary.get('section1_packet_semantics_lock_pass')}`",
        (
            "- section7_consumed_shape_contract_pass: "
            f"`{summary.get('section7_consumed_shape_contract_pass')}`"
        ),
        (
            "- section7_non_promotion_semantics_pass: "
            f"`{summary.get('section7_non_promotion_semantics_pass')}`"
        ),
        (
            "- summary_surface_forbidden_promotion_token_hits: "
            f"`{summary.get('summary_surface_forbidden_promotion_token_hits')}`"
        ),
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Compatibility/control-surface correctness witness only; not phenomenological equivalence claim.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--fresh-hook-stream", type=Path, required=True)
    parser.add_argument("--section1-gate-report", type=Path, required=True)
    parser.add_argument("--section7-compat-report", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        fresh_hook_stream=_resolve(args.fresh_hook_stream, repo_root=repo_root),
        section1_gate_payload=_load_json(_resolve(args.section1_gate_report, repo_root=repo_root)),
        section7_payload=_load_json(_resolve(args.section7_compat_report, repo_root=repo_root)),
    )
    out_json = out_dir / "reports" / f"{SCHEMA_ID}.json"
    out_md = out_dir / "reports" / f"{SCHEMA_ID}.md"
    _write_json(out_json, payload)
    _write_text(out_md, _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
