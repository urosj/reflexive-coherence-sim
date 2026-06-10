#!/usr/bin/env python3
"""Paper-20 S102 cross-packet/cross-regime dt-collapse meta synthesis (explore-only)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

LEGACY_SCHEMA_ID = "v20_dt_collapse_hypothesis_assessment_v1"
ROUTEB_SCHEMA_ID = "v20_dt_collapse_routeb_evaluability_report_v1"
STABILITY_SCHEMA_ID = "v20_dt_collapse_routeb_window_stability_v1"
OUTPUT_SCHEMA_ID = "v20_dt_collapse_meta_synthesis_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object payload: {path}")
    return payload


def _require_schema(payload: Mapping[str, Any], *, expected: str, label: str) -> None:
    actual = str(payload.get("schema_id") or "")
    if actual != expected:
        raise ValueError(f"Unexpected schema for {label}: {actual!r}; expected {expected!r}")


def _legacy_summary(payload: Mapping[str, Any], *, label: str) -> dict[str, Any]:
    rows = payload.get("pair_rows")
    if not isinstance(rows, list):
        raise ValueError(f"{label}: missing pair_rows")
    summary_counts = payload.get("summary_counts")
    if not isinstance(summary_counts, Mapping):
        raise ValueError(f"{label}: missing summary_counts")
    computed_labels: list[str] = []
    insufficient_labels: list[str] = []
    h0_labels: list[str] = []
    h1_labels: list[str] = []
    for row in rows:
        if not isinstance(row, Mapping):
            continue
        status = str(row.get("status") or "")
        hypothesis = str(row.get("hypothesis_tag") or "")
        row_label = str(row.get("label") or "")
        if status == "computed":
            computed_labels.append(row_label)
        else:
            insufficient_labels.append(row_label)
        if hypothesis == "H0_generic_stiffness_or_mixed_candidate":
            h0_labels.append(row_label)
        elif hypothesis == "H1_collapse_adjacent_coupling_candidate":
            h1_labels.append(row_label)
    return {
        "total_pairs": int(summary_counts.get("total_pairs") or 0),
        "computed_pairs": int(summary_counts.get("computed_pairs") or 0),
        "insufficient_pairs": int(summary_counts.get("insufficient_pairs") or 0),
        "h0_or_mixed_pairs": int(summary_counts.get("h0_or_mixed_pairs") or 0),
        "h1_candidate_pairs": int(summary_counts.get("h1_candidate_pairs") or 0),
        "computed_labels": sorted(computed_labels),
        "insufficient_labels": sorted(insufficient_labels),
        "h0_or_mixed_labels": sorted(h0_labels),
        "h1_candidate_labels": sorted(h1_labels),
        "no_switch_events_regime": str(payload.get("no_switch_events_regime") or "unknown"),
    }


def _routeb_summary(payload: Mapping[str, Any]) -> dict[str, Any]:
    findings = payload.get("key_findings")
    if not isinstance(findings, Mapping):
        raise ValueError("routeb report missing key_findings")
    pair_rows = payload.get("pair_evaluations")
    if not isinstance(pair_rows, list):
        raise ValueError("routeb report missing pair_evaluations")
    informative_pairs = []
    for row in pair_rows:
        if not isinstance(row, Mapping):
            continue
        if bool(row.get("informative_axis")):
            informative_pairs.append(str(row.get("pair_label") or ""))
    return {
        "cell1_routeb_informative": bool(findings.get("cell1_routeb_informative")),
        "cell4_routeb_informative": bool(findings.get("cell4_routeb_informative")),
        "timeshift_falsification_pass": bool(findings.get("timeshift_falsification_pass")),
        "dip_window_hits": {
            "cell1": bool(findings.get("cell1_dip_window_hit")),
            "cell4": bool(findings.get("cell4_dip_window_hit")),
        },
        "informative_pair_count": len(informative_pairs),
        "informative_pair_labels": sorted(informative_pairs),
        "section12_watchlist": payload.get("section12_watchlist", {}),
    }


def _stability_summary(payload: Mapping[str, Any]) -> dict[str, Any]:
    findings = payload.get("key_findings")
    if not isinstance(findings, Mapping):
        raise ValueError("stability report missing key_findings")
    fam = payload.get("family_stability")
    if not isinstance(fam, Mapping):
        raise ValueError("stability report missing family_stability")
    return {
        "routeb_local_window_stability_pass": bool(findings.get("routeb_local_window_stability_pass")),
        "dip_positive_stable": {
            "cell1": bool(findings.get("cell1_dip_locally_stable_positive")),
            "cell4": bool(findings.get("cell4_dip_locally_stable_positive")),
        },
        "control_negative_stable": {
            "cell1": bool(findings.get("cell1_control_locally_stable_negative")),
            "cell4": bool(findings.get("cell4_control_locally_stable_negative")),
        },
        "shift_negative_stable": {
            "cell1": bool(findings.get("cell1_shift_locally_stable_negative")),
            "cell4": bool(findings.get("cell4_shift_locally_stable_negative")),
        },
        "family_stability": fam,
        "section12_watchlist": payload.get("section12_watchlist", {}),
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    legacy_s89 = payload["legacy_branch"]["s89"]
    legacy_s93e = payload["legacy_branch"]["s93e"]
    routeb = payload["routeb_branch"]["evaluability"]
    stability = payload["routeb_branch"]["window_stability"]
    lines = [
        "# Paper-20 S102 cross-packet/cross-regime meta synthesis",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- schema_id: `{payload['schema_id']}`",
        "",
        "## Legacy branch (S90/S93e)",
        f"- S89 computed_pairs: `{legacy_s89['computed_pairs']}`",
        f"- S89 h0_or_mixed_pairs: `{legacy_s89['h0_or_mixed_pairs']}`",
        f"- S89 insufficient_pairs: `{legacy_s89['insufficient_pairs']}`",
        f"- S93e computed_pairs: `{legacy_s93e['computed_pairs']}`",
        f"- S93e insufficient_pairs: `{legacy_s93e['insufficient_pairs']}`",
        "",
        "## Route-B branch (S100/S101)",
        f"- informative_pair_count: `{routeb['informative_pair_count']}`",
        f"- timeshift_falsification_pass: `{routeb['timeshift_falsification_pass']}`",
        f"- local_window_stability_pass: `{stability['routeb_local_window_stability_pass']}`",
        "",
        "## Meta findings",
        f"- window_policy_dependency_confirmed: `{payload['meta_findings']['window_policy_dependency_confirmed']}`",
        f"- regime_dependency_confirmed: `{payload['meta_findings']['regime_dependency_confirmed']}`",
        f"- branch_transition_state: `{payload['meta_findings']['branch_transition_state']}`",
        "",
        "## Non-promotion",
        f"- no_switch_events_regime: `{payload['non_promotion_and_scope']['no_switch_events_regime']}`",
        f"- spark/tension promotion remains gated: `{payload['non_promotion_and_scope']['spark_tension_promotion_gated']}`",
        "",
    ]
    return "\n".join(lines)


def build_meta_synthesis(
    *,
    legacy_s89_payload: Mapping[str, Any],
    legacy_s89_path: Path,
    legacy_s93e_payload: Mapping[str, Any],
    legacy_s93e_path: Path,
    routeb_payload: Mapping[str, Any],
    routeb_path: Path,
    stability_payload: Mapping[str, Any],
    stability_path: Path,
) -> dict[str, Any]:
    _require_schema(legacy_s89_payload, expected=LEGACY_SCHEMA_ID, label="legacy_s89")
    _require_schema(legacy_s93e_payload, expected=LEGACY_SCHEMA_ID, label="legacy_s93e")
    _require_schema(routeb_payload, expected=ROUTEB_SCHEMA_ID, label="routeb")
    _require_schema(stability_payload, expected=STABILITY_SCHEMA_ID, label="stability")

    legacy_s89 = _legacy_summary(legacy_s89_payload, label="legacy_s89")
    legacy_s93e = _legacy_summary(legacy_s93e_payload, label="legacy_s93e")
    routeb = _routeb_summary(routeb_payload)
    stability = _stability_summary(stability_payload)

    legacy_has_negative_pressure = (
        (legacy_s89["h0_or_mixed_pairs"] > 0)
        or (legacy_s89["insufficient_pairs"] > 0)
        or (legacy_s93e["insufficient_pairs"] > 0)
    )
    routeb_positive = bool(
        routeb["cell1_routeb_informative"]
        and routeb["cell4_routeb_informative"]
        and routeb["timeshift_falsification_pass"]
        and stability["routeb_local_window_stability_pass"]
    )
    no_switch_events_regime = legacy_s89.get("no_switch_events_regime") or legacy_s93e.get("no_switch_events_regime")

    non_promotion_contract = routeb_payload.get("non_promotion_contract")
    if not isinstance(non_promotion_contract, Mapping):
        non_promotion_contract = {}

    section11 = {
        "input_schema_hard_check_pass": True,
        "legacy_branch_present_hard_check_pass": bool(legacy_s89["total_pairs"] > 0),
        "routeb_branch_present_hard_check_pass": bool(routeb["informative_pair_count"] > 0),
        "cross_branch_transition_hard_check_pass": bool(legacy_has_negative_pressure and routeb_positive),
        "non_promotion_contract_present_hard_check_pass": bool(non_promotion_contract),
    }
    section12 = {
        "legacy_non_evaluable_pairs_present": "warn" if (legacy_s89["insufficient_pairs"] + legacy_s93e["insufficient_pairs"]) > 0 else "ok",
        "legacy_h0_or_mixed_pressure_present": "warn" if legacy_s89["h0_or_mixed_pairs"] > 0 else "ok",
        "routeb_metric_spike_overlap_watch": str((routeb.get("section12_watchlist") or {}).get("metric_spike_overlap_detected_any_window") or "unknown"),
        "no_switch_events_regime": str(no_switch_events_regime or "unknown"),
    }

    payload: dict[str, Any] = {
        "schema_id": OUTPUT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Paper-20 S102 cross-packet/cross-regime meta synthesis (explore-only, non-promoting)"
        ),
        "meta_synthesis_policy_id": "v20_dt_collapse_meta_synthesis_cross_packet_cross_regime_v1",
        "inputs": {
            "legacy_s89_hypothesis_report_path": str(legacy_s89_path),
            "legacy_s89_hypothesis_report_hash_sha256": f"sha256:{_sha256_path(legacy_s89_path)}",
            "legacy_s93e_hypothesis_report_path": str(legacy_s93e_path),
            "legacy_s93e_hypothesis_report_hash_sha256": f"sha256:{_sha256_path(legacy_s93e_path)}",
            "routeb_evaluability_report_path": str(routeb_path),
            "routeb_evaluability_report_hash_sha256": f"sha256:{_sha256_path(routeb_path)}",
            "routeb_window_stability_report_path": str(stability_path),
            "routeb_window_stability_report_hash_sha256": f"sha256:{_sha256_path(stability_path)}",
        },
        "legacy_branch": {
            "s89": legacy_s89,
            "s93e": legacy_s93e,
        },
        "routeb_branch": {
            "evaluability": routeb,
            "window_stability": stability,
        },
        "meta_findings": {
            "window_policy_dependency_confirmed": bool(routeb_positive and legacy_has_negative_pressure),
            "regime_dependency_confirmed": bool(routeb_positive and legacy_has_negative_pressure),
            "legacy_branch_negative_pressure_present": bool(legacy_has_negative_pressure),
            "routeb_branch_positive_informativeness_present": bool(routeb_positive),
            "branch_transition_state": (
                "science_complete_packaging_next"
                if (routeb_positive and legacy_has_negative_pressure)
                else "incomplete_or_mixed"
            ),
        },
        "non_promotion_and_scope": {
            "no_switch_events_regime": str(no_switch_events_regime or "unknown"),
            "spark_tension_promotion_gated": True,
            "explore_only_branch": True,
            "contract": non_promotion_contract,
        },
        "section11_checks": section11,
        "section12_watchlist": section12,
    }
    return payload


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-report", help="Build S102 cross-packet/cross-regime meta synthesis report.")
    p.add_argument("--legacy-s89-hypothesis-report", type=Path, required=True)
    p.add_argument("--legacy-s93e-hypothesis-report", type=Path, required=True)
    p.add_argument("--routeb-evaluability-report", type=Path, required=True)
    p.add_argument("--routeb-window-stability-report", type=Path, required=True)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")

    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    s89_path = _resolve(args.legacy_s89_hypothesis_report, repo_root=repo_root)
    s93e_path = _resolve(args.legacy_s93e_hypothesis_report, repo_root=repo_root)
    routeb_path = _resolve(args.routeb_evaluability_report, repo_root=repo_root)
    stability_path = _resolve(args.routeb_window_stability_report, repo_root=repo_root)

    payload = build_meta_synthesis(
        legacy_s89_payload=_load_json(s89_path),
        legacy_s89_path=s89_path,
        legacy_s93e_payload=_load_json(s93e_path),
        legacy_s93e_path=s93e_path,
        routeb_payload=_load_json(routeb_path),
        routeb_path=routeb_path,
        stability_payload=_load_json(stability_path),
        stability_path=stability_path,
    )

    md = _build_markdown(payload)
    out_json = out_dir / "reports" / "dt_collapse_meta_synthesis_v1.json"
    out_md = out_dir / "reports" / "dt_collapse_meta_synthesis_v1.md"
    _write_json(out_json, payload)
    _write_text(out_md, md)
    print(
        json.dumps(
            {
                "status": "ok",
                "artifact": "dt_collapse_meta_synthesis_v1",
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
