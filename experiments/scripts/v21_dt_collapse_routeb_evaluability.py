#!/usr/bin/env python3
"""Build v21 Route-B evaluability report from six dt-collapse summary windows."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "v20_dt_collapse_summary_v1"
OUTPUT_SCHEMA_ID = "v20_dt_collapse_routeb_evaluability_report_v1"
INTERPRETATION_SCOPE = {
    "level": "A",
    "target": 1,
    "scope": "compatibility_control_surface_carryover_check",
    "non_promotion": True,
}


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _require_schema(payload: Mapping[str, Any], *, expected: str, label: str) -> None:
    observed = str(payload.get("schema_id") or "")
    if observed != expected:
        raise ValueError(f"{label}: unexpected schema_id={observed!r}; expected={expected!r}")


def _is_dip_detected(selected_range: Mapping[str, Any]) -> bool:
    first = selected_range.get("first_dip_step")
    duration = selected_range.get("duration_below_threshold_steps")
    return isinstance(first, int) and isinstance(duration, int) and duration > 0


def _window_record(*, window_id: str, window_label: str, summary_path: Path, summary_payload: Mapping[str, Any]) -> dict[str, Any]:
    source_path = str(summary_payload.get("source_path") or "")
    source_hash = f"sha256:{_sha256_path(Path(source_path))}" if source_path else None
    return {
        "window_id": window_id,
        "window_label": window_label,
        "summary_path": str(summary_path),
        "source_kind": str(summary_payload.get("source_kind") or ""),
        "source_path": source_path,
        "source_path_hash_sha256": source_hash,
        "selected_range": dict(summary_payload.get("selected_range") or {}),
        "section11_checks": dict(summary_payload.get("section11_checks") or {}),
        "section12_watchlist": dict(summary_payload.get("section12_watchlist") or {}),
    }


def _pair_eval(*, pair_label: str, cell: str, a_window: Mapping[str, Any], b_window: Mapping[str, Any]) -> dict[str, Any]:
    a = dict(a_window.get("selected_range") or {})
    b = dict(b_window.get("selected_range") or {})
    a_ratio = float(a.get("dt_collapse_ratio_baseline_over_min") or 0.0)
    b_ratio = float(b.get("dt_collapse_ratio_baseline_over_min") or 0.0)
    return {
        "pair_label": pair_label,
        "cell": cell,
        "a_window_id": str(a_window.get("window_id") or ""),
        "b_window_id": str(b_window.get("window_id") or ""),
        "a_first_dip_step": a.get("first_dip_step"),
        "b_first_dip_step": b.get("first_dip_step"),
        "a_ratio": a_ratio,
        "b_ratio": b_ratio,
        "ratio_diff_a_minus_b": a_ratio - b_ratio,
        "a_duration": int(a.get("duration_below_threshold_steps") or 0),
        "b_duration": int(b.get("duration_below_threshold_steps") or 0),
        "a_dt_dip_detected": _is_dip_detected(a),
        "b_dt_dip_detected": _is_dip_detected(b),
        "informative_axis": bool(_is_dip_detected(a) and (not _is_dip_detected(b))),
    }


def build_report(
    *,
    cell1_dip_path: Path,
    cell1_control_path: Path,
    cell1_shift_path: Path,
    cell4_dip_path: Path,
    cell4_control_path: Path,
    cell4_shift_path: Path,
    routeb_policy_id: str,
) -> dict[str, Any]:
    payloads = {
        "cell1_dip": _load_json(cell1_dip_path),
        "cell1_control": _load_json(cell1_control_path),
        "cell1_shift": _load_json(cell1_shift_path),
        "cell4_dip": _load_json(cell4_dip_path),
        "cell4_control": _load_json(cell4_control_path),
        "cell4_shift": _load_json(cell4_shift_path),
    }
    for label, payload in payloads.items():
        _require_schema(payload, expected=SUMMARY_SCHEMA_ID, label=label)

    windows = [
        _window_record(
            window_id="cell1_dip_500_600",
            window_label="cell-1 dip window [500,600]",
            summary_path=cell1_dip_path,
            summary_payload=payloads["cell1_dip"],
        ),
        _window_record(
            window_id="cell1_control_300_400",
            window_label="cell-1 non-dip control [300,400]",
            summary_path=cell1_control_path,
            summary_payload=payloads["cell1_control"],
        ),
        _window_record(
            window_id="cell1_shift_600_700",
            window_label="cell-1 time-shift control [600,700]",
            summary_path=cell1_shift_path,
            summary_payload=payloads["cell1_shift"],
        ),
        _window_record(
            window_id="cell4_dip_400_500",
            window_label="cell-4 dip window [400,500]",
            summary_path=cell4_dip_path,
            summary_payload=payloads["cell4_dip"],
        ),
        _window_record(
            window_id="cell4_control_250_350",
            window_label="cell-4 non-dip control [250,350]",
            summary_path=cell4_control_path,
            summary_payload=payloads["cell4_control"],
        ),
        _window_record(
            window_id="cell4_shift_500_600",
            window_label="cell-4 time-shift control [500,600]",
            summary_path=cell4_shift_path,
            summary_payload=payloads["cell4_shift"],
        ),
    ]
    by_id = {w["window_id"]: w for w in windows}

    pairs = [
        _pair_eval(
            pair_label="cell1_dip_vs_control",
            cell="cell-1",
            a_window=by_id["cell1_dip_500_600"],
            b_window=by_id["cell1_control_300_400"],
        ),
        _pair_eval(
            pair_label="cell4_dip_vs_control",
            cell="cell-4",
            a_window=by_id["cell4_dip_400_500"],
            b_window=by_id["cell4_control_250_350"],
        ),
        _pair_eval(
            pair_label="cell1_dip_vs_shift",
            cell="cell-1",
            a_window=by_id["cell1_dip_500_600"],
            b_window=by_id["cell1_shift_600_700"],
        ),
        _pair_eval(
            pair_label="cell4_dip_vs_shift",
            cell="cell-4",
            a_window=by_id["cell4_dip_400_500"],
            b_window=by_id["cell4_shift_500_600"],
        ),
    ]

    findings = {
        "cell1_dip_window_hit": bool(pairs[0]["a_dt_dip_detected"]),
        "cell4_dip_window_hit": bool(pairs[1]["a_dt_dip_detected"]),
        "cell1_control_non_dip": not bool(pairs[0]["b_dt_dip_detected"]),
        "cell4_control_non_dip": not bool(pairs[1]["b_dt_dip_detected"]),
        "cell1_shift_non_dip": not bool(pairs[2]["b_dt_dip_detected"]),
        "cell4_shift_non_dip": not bool(pairs[3]["b_dt_dip_detected"]),
        "cell1_routeb_informative": bool(pairs[0]["informative_axis"] and pairs[2]["informative_axis"]),
        "cell4_routeb_informative": bool(pairs[1]["informative_axis"] and pairs[3]["informative_axis"]),
        "timeshift_falsification_pass": bool(pairs[2]["informative_axis"] and pairs[3]["informative_axis"]),
    }

    payload: dict[str, Any] = {
        "schema_id": OUTPUT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": {
            "schema_id": "v20_explore_output_header_v1",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "scope_contract": "v19_sealed_no_claim_surface_mutation",
            "note": "Paper-21 Route-B evaluability packet set on v21 r6 envelope (non-promoting)",
        },
        "routeb_policy_id": str(routeb_policy_id),
        "prereg_window_policy": {
            "cell1": {"dip_window": [500, 600], "control_window": [300, 400], "shift_window": [600, 700]},
            "cell4": {"dip_window": [400, 500], "control_window": [250, 350], "shift_window": [500, 600]},
        },
        "windows": windows,
        "pair_evaluations": pairs,
        "key_findings": findings,
        "interpretation_scope": dict(INTERPRETATION_SCOPE),
        "spark_semantics_lock": {
            "formal_paper_spark": "theorem-level bifurcation/attractor-structure event",
            "simulator_spark_proxy": "runtime instability proxy channel",
            "p20_phenomenology_spark_tension_language": "explore-only phenomenology labels gated by switch-edge evidence",
        },
        "section11_checks": {
            "all_windows_rows_nonempty_hard_check_pass": all(
                bool((w.get("section11_checks") or {}).get("rows_nonempty_hard_check_pass")) for w in windows
            ),
            "all_windows_hook_authoritative_hard_check_pass": all(
                str(w.get("source_kind") or "") == "hook_stream" for w in windows
            ),
            "routeb_pairs_computed_hard_check_pass": all("informative_axis" in row for row in pairs),
        },
        "section12_watchlist": {
            "control_windows_show_dip": (
                "warn" if (not findings["cell1_control_non_dip"] or not findings["cell4_control_non_dip"]) else "ok"
            ),
            "shifted_windows_show_dip": (
                "warn" if (not findings["cell1_shift_non_dip"] or not findings["cell4_shift_non_dip"]) else "ok"
            ),
            "metric_spike_overlap_detected_any_window": (
                "warn"
                if any(
                    str((w.get("section12_watchlist") or {}).get("metric_spike_overlap_detected") or "ok") == "warn"
                    for w in windows
                )
                else "ok"
            ),
        },
        "non_promotion_contract": {
            "spark_claim_requires_switch_edges": True,
            "tension_claim_requires_switch_edges": True,
            "routeb_packet_assessment_non_promoting": True,
            "status": "active",
        },
    }
    return payload


def _build_markdown(payload: Mapping[str, Any]) -> str:
    findings = payload.get("key_findings") or {}
    lines = [
        "# Paper-21 Route-B evaluability on v21 packet set",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- interpretation_level: `{((payload.get('interpretation_scope') or {}).get('level'))}`",
        f"- interpretation_target: `{((payload.get('interpretation_scope') or {}).get('target'))}`",
        f"- cell1_routeb_informative: `{findings.get('cell1_routeb_informative')}`",
        f"- cell4_routeb_informative: `{findings.get('cell4_routeb_informative')}`",
        f"- timeshift_falsification_pass: `{findings.get('timeshift_falsification_pass')}`",
        "",
        "## Pair Evaluations",
    ]
    for row in payload.get("pair_evaluations") or []:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- {row.get('pair_label')}: informative_axis=`{row.get('informative_axis')}`, "
            f"a_ratio=`{row.get('a_ratio')}`, b_ratio=`{row.get('b_ratio')}`"
        )
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Compatibility/control-surface correctness only; not phenomenological equivalence to v19.",
            "- Non-promoting explore semantics are enforced.",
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
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build-report", help="Build Route-B evaluability report from six summary windows.")
    b.add_argument("--cell1-dip-summary", type=Path, required=True)
    b.add_argument("--cell1-control-summary", type=Path, required=True)
    b.add_argument("--cell1-shift-summary", type=Path, required=True)
    b.add_argument("--cell4-dip-summary", type=Path, required=True)
    b.add_argument("--cell4-control-summary", type=Path, required=True)
    b.add_argument("--cell4-shift-summary", type=Path, required=True)
    b.add_argument("--routeb-policy-id", type=str, default="v21_dt_collapse_routeb_evaluability_packets_v1")
    b.add_argument("--repo-root", type=Path, default=ROOT)
    b.add_argument("--out-dir", type=Path, required=True)
    return p.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        cell1_dip_path=_resolve(args.cell1_dip_summary, repo_root=repo_root),
        cell1_control_path=_resolve(args.cell1_control_summary, repo_root=repo_root),
        cell1_shift_path=_resolve(args.cell1_shift_summary, repo_root=repo_root),
        cell4_dip_path=_resolve(args.cell4_dip_summary, repo_root=repo_root),
        cell4_control_path=_resolve(args.cell4_control_summary, repo_root=repo_root),
        cell4_shift_path=_resolve(args.cell4_shift_summary, repo_root=repo_root),
        routeb_policy_id=str(args.routeb_policy_id),
    )
    out_json = out_dir / "reports" / "dt_collapse_routeb_evaluability_report_v1.json"
    out_md = out_dir / "reports" / "dt_collapse_routeb_evaluability_report_v1.md"
    _write_json(out_json, payload)
    _write_text(out_md, _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "artifact": "dt_collapse_routeb_evaluability_report_v1",
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
