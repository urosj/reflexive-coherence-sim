#!/usr/bin/env python3
"""Paper-21 Section-6 summary-surface coherence gate."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section6_summary_coherence_gate_v1"
POLICY_ID = "v21_section6_summary_coherence_gate_v1"
SECTION6_SCHEMA_ID = "v21_section6_levelb_split_report_v1"
SECTION6_FAMILY_ORDER: tuple[str, ...] = (
    "persistent_two_lobe_organization",
    "neck_pinch_persistence",
    "side_specific_perturb_response_asymmetry",
    "interface_localized_spark_identity_concentration",
    "post_trigger_persistence_remerge_lifetime",
    "identity_mediated_stabilization_signatures",
)
SECTION6_REQUIRED_METRIC_KEYS = set(SECTION6_FAMILY_ORDER) | {"joint_support_contract"}
SECTION6_REQUIRED_JOINT_CONTRACT_KEYS = {
    "required_families_in_order",
    "standalone_family_proxy_forbidden",
    "scope",
}
SECTION6_FAMILY_HEADINGS: tuple[str, ...] = (
    "## Persistent Two-Lobe Organization Metrics",
    "## Neck / Pinch Persistence Metrics",
    "## Side-Specific Perturb-Response Asymmetry Metrics",
    "## Interface-Localized Spark/Identity Concentration Metrics",
    "## Post-Trigger Persistence / Re-Merge Lifetime Metrics",
    "## Identity-Mediated Stabilization Signatures",
)
PER_CELL_PREFIXES: tuple[str, ...] = (
    "- two_lobe_",
    "- neck_pinch_",
    "- asymmetry_",
    "- interface_concentration_",
    "- persistence_remerge_",
    "- identity_stabilization_",
)
REQUIRED_MARKDOWN_TOKENS: tuple[str, ...] = (
    "level: `B`",
    "target: `1`",
    "non_promotion: `True`",
    "small_packet_interpretation_risk: `warn`",
    "standalone_family_proxy_forbidden: `True`",
    "required_families_in_order:",
    "- Level-B effective split phenomenology only; no Level-C certification claim.",
    "- Front instability alone is fail-closed and cannot be labeled effective split.",
    "- Identity-mediated stabilization signatures are joint-support diagnostics and not standalone Level-C proxies.",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _count_prefixed_lines(lines: list[str], prefix: str) -> int:
    return sum(1 for line in lines if line.startswith(prefix))


def _extract_block(lines: list[str], *, start_header: str, end_header: str) -> list[str]:
    if start_header not in lines or end_header not in lines:
        return []
    start = lines.index(start_header) + 1
    end = lines.index(end_header)
    if end <= start:
        return []
    return [line for line in lines[start:end] if line.strip()]


def build_report(
    *,
    section6_payload: Mapping[str, Any],
    section6_report_path: Path,
    section6_markdown: str,
    section6_markdown_path: Path,
) -> dict[str, Any]:
    metrics = section6_payload.get("levelb_split_metrics") or {}
    checks = section6_payload.get("section11_checks") or {}
    watchlist = section6_payload.get("section12_watchlist") or {}
    interpretation_scope = section6_payload.get("interpretation_scope") or {}

    metric_keys = set(metrics.keys()) if isinstance(metrics, Mapping) else set()
    contract = metrics.get("joint_support_contract") if isinstance(metrics, Mapping) else None
    contract_map = contract if isinstance(contract, Mapping) else {}
    required_order = contract_map.get("required_families_in_order")
    required_order_ok = isinstance(required_order, list) and required_order == list(SECTION6_FAMILY_ORDER)

    family_semantics_ok = True
    family_aggregate_standalone_ok = True
    family_cells_standalone_ok = True
    for family in SECTION6_FAMILY_ORDER:
        payload = metrics.get(family) if isinstance(metrics, Mapping) else None
        if not isinstance(payload, Mapping):
            family_semantics_ok = False
            family_aggregate_standalone_ok = False
            family_cells_standalone_ok = False
            continue
        if str(payload.get("metric_semantics") or "") != "level_b_effective_split_phenomenology_non_levelc":
            family_semantics_ok = False
        aggregate = payload.get("aggregate") or {}
        if not isinstance(aggregate, Mapping) or bool(aggregate.get("standalone_levelc_proxy_forbidden")) is not True:
            family_aggregate_standalone_ok = False
        cells = payload.get("cells") or []
        if not isinstance(cells, list):
            family_cells_standalone_ok = False
            continue
        for row in cells:
            if not isinstance(row, Mapping) or bool(row.get("standalone_levelc_proxy_forbidden")) is not True:
                family_cells_standalone_ok = False
                break

    md = str(section6_markdown or "")
    lines = md.splitlines()
    per_cell_lines = _extract_block(
        lines,
        start_header="## Per-Cell Diagnostic Lines (Family-Prefixed)",
        end_header="## Scope Guard",
    )
    family_prefixed_only = bool(per_cell_lines) and all(
        any(line.startswith(prefix) for prefix in PER_CELL_PREFIXES) for line in per_cell_lines
    )
    per_family_balance_ok = all(_count_prefixed_lines(per_cell_lines, prefix) == 2 for prefix in PER_CELL_PREFIXES)

    checks_out = {
        "section6_schema_hard_check_pass": str(section6_payload.get("schema_id") or "") == SECTION6_SCHEMA_ID,
        "section6_source_all_pass_hard_check_pass": bool(checks.get("all_pass")),
        "interpretation_scope_level_target_non_promotion_hard_check_pass": bool(
            str(interpretation_scope.get("level") or "") == "B"
            and int(interpretation_scope.get("target") or 0) == 1
            and bool(interpretation_scope.get("non_promotion")) is True
        ),
        "json_metrics_keyset_hard_check_pass": metric_keys == SECTION6_REQUIRED_METRIC_KEYS,
        "json_joint_support_required_keys_hard_check_pass": (
            isinstance(contract_map, Mapping) and set(contract_map.keys()) == SECTION6_REQUIRED_JOINT_CONTRACT_KEYS
        ),
        "json_joint_support_family_order_hard_check_pass": bool(required_order_ok),
        "json_joint_support_standalone_forbidden_hard_check_pass": bool(
            bool(contract_map.get("standalone_family_proxy_forbidden")) is True
            and str(contract_map.get("scope") or "") == "level_b_effective_split_phenomenology_non_levelc"
        ),
        "json_family_semantics_hard_check_pass": family_semantics_ok,
        "json_family_aggregate_standalone_lock_hard_check_pass": family_aggregate_standalone_ok,
        "json_family_cell_standalone_lock_hard_check_pass": family_cells_standalone_ok,
        "markdown_single_rollup_section_hard_check_pass": md.count("## Diagnostic Family Rollup") == 1,
        "markdown_single_joint_support_section_hard_check_pass": md.count("## Joint Support Contract") == 1,
        "markdown_single_per_cell_block_hard_check_pass": md.count("## Per-Cell Diagnostic Lines (Family-Prefixed)") == 1,
        "markdown_family_headings_balance_hard_check_pass": all(md.count(h) == 1 for h in SECTION6_FAMILY_HEADINGS),
        "markdown_family_prefixed_per_cell_lines_only_hard_check_pass": family_prefixed_only,
        "markdown_per_family_line_balance_hard_check_pass": per_family_balance_ok,
        "markdown_verdict_phrase_sprawl_hard_check_pass": bool(
            md.count("effective_split_behavior_status") == 1
            and md.count("effective_split_status") == 1
            and md.count("criteria_met_effective_split_behavior") <= 1
            and md.count("criteria_not_met_effective_split_behavior") <= 1
        ),
        "markdown_required_narrative_tokens_hard_check_pass": all(token in md for token in REQUIRED_MARKDOWN_TOKENS),
        "markdown_small_packet_watchlist_visible_hard_check_pass": "small_packet_interpretation_risk: `warn`" in md,
        "json_small_packet_watchlist_present_hard_check_pass": (
            str(watchlist.get("small_packet_interpretation_risk") or "") == "warn"
        ),
    }
    checks_out["all_pass"] = all(bool(v) for v in checks_out.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "section6_summary_coherence_guard",
        },
        "interpretation_scope": {
            "level": "B",
            "target": 1,
            "scope": "effective_split_phenomenology_non_levelc",
            "non_promotion": True,
        },
        "inputs": {
            "section6_report_path": str(section6_report_path),
            "section6_report_hash_sha256": f"sha256:{_sha256_path(section6_report_path)}",
            "section6_markdown_path": str(section6_markdown_path),
            "section6_markdown_hash_sha256": f"sha256:{_sha256_path(section6_markdown_path)}",
        },
        "summary": {
            "required_family_order": list(SECTION6_FAMILY_ORDER),
            "metric_key_count_observed": len(metric_keys),
            "per_cell_line_count_observed": len(per_cell_lines),
            "per_cell_line_prefixes": list(PER_CELL_PREFIXES),
        },
        "hard_checks": checks_out,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 Section-6 Summary Coherence Gate",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- required_family_order: `{summary.get('required_family_order')}`",
        f"- metric_key_count_observed: `{summary.get('metric_key_count_observed')}`",
        f"- per_cell_line_count_observed: `{summary.get('per_cell_line_count_observed')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Coherence/balance gate only; no new phenomenological claims are introduced.",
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
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Build Section-6 summary-surface coherence gate report.")
    p.add_argument("--section6-report-json", type=Path, required=True)
    p.add_argument("--section6-report-md", type=Path, required=True)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    section6_json = _resolve(args.section6_report_json, repo_root=repo_root)
    section6_md = _resolve(args.section6_report_md, repo_root=repo_root)
    payload = build_report(
        section6_payload=_load_json(section6_json),
        section6_report_path=section6_json,
        section6_markdown=section6_md.read_text(encoding="utf-8"),
        section6_markdown_path=section6_md,
    )
    _write_json(out_dir / "reports" / "v21_section6_summary_coherence_gate_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section6_summary_coherence_gate_v1.md", _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "out_dir": str(out_dir),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
