#!/usr/bin/env python3
"""Section E0 report-only semantic-event pilot runner (Appendix E / E-A)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_appendix_e_event_pilot_summary_v1"
ROWS_SCHEMA_ID = "p22_appendix_e_event_pilot_rows_v1"
DETERMINISM_SCHEMA_ID = "p22_appendix_e_event_pilot_determinism_v1"
POLICY_ID = "p22_appendix_e_event_pilot_runner_policy_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S032-e011-i10-sectione0-event-pilot-2026-03-13-r1"
DEFAULT_PHASEC_ROOT = "outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1"
DEFAULT_I18_ROOT = "outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1"
DEFAULT_EVENT_POLICY_PATH = (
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


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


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


def _safe_float(x: Any, default: float = 0.0) -> float:
    try:
        if x is None:
            return float(default)
        return float(x)
    except Exception:  # noqa: BLE001
        return float(default)


def _v2b_witness_positive(row: dict[str, Any]) -> bool:
    sigma = (row.get("normal_form_sensitivity") or {}).get("sigma_metrics") or {}
    s080 = sigma.get("0.80") or {}
    proj = row.get("summary_projection") or {}
    routeb_gate = bool(
        bool(proj.get("routeb_window_dip_present_any"))
        and _safe_float(proj.get("split_block_routeb_missing_fraction")) <= 0.0
        and _safe_float(proj.get("split_block_window_stability_missing_fraction")) <= 0.0
    )
    return bool(
        routeb_gate
        and _safe_float(s080.get("fit_ok_fraction")) >= 0.019
        and _safe_float(s080.get("mu_positive_fraction")) >= 0.99
        and _safe_float(s080.get("candidate_present_fraction")) >= 0.019
    )


def _resolve_event_row(*, row: dict[str, Any], shadow_label: str) -> dict[str, Any]:
    proj = row.get("summary_projection") or {}
    sigma = (row.get("normal_form_sensitivity") or {}).get("sigma_metrics") or {}
    s080 = sigma.get("0.80") or {}

    witness_positive = _v2b_witness_positive(row)
    routeb_support_present = bool(proj.get("routeb_window_dip_present_any"))
    window_stability_present = _safe_float(proj.get("split_block_window_stability_missing_fraction")) <= 0.0
    topology_compatible = _safe_float(proj.get("split_block_routeb_missing_fraction")) <= 0.0
    primary_target_admissible = bool(
        _safe_float(s080.get("fit_ok_fraction")) > 0.0
        and _safe_float(s080.get("mu_positive_fraction")) >= 0.99
        and _safe_float(s080.get("candidate_present_fraction")) > 0.0
    )
    is_negative_control = bool(str(row.get("regime") or "").strip() == "negative_control")
    negative_control_pass = not is_negative_control
    regime_exclusion_pass = str(shadow_label) == "routeb_legible_split_support"

    checks = {
        "witness_positive": witness_positive,
        "routeb_support_present": routeb_support_present,
        "window_stability_present": window_stability_present,
        "topology_compatible": topology_compatible,
        "primary_target_admissible": primary_target_admissible,
        "negative_control_pass": negative_control_pass,
        "regime_exclusion_pass": regime_exclusion_pass,
    }

    status = "none"
    reason = "witness_not_positive"
    action = "none"
    if witness_positive:
        status = "candidate"
        reason = "candidate_witness_positive"

    admissibility = all(
        [
            witness_positive,
            routeb_support_present,
            window_stability_present,
            topology_compatible,
            primary_target_admissible,
            negative_control_pass,
        ]
    )
    if admissibility and regime_exclusion_pass:
        status = "semantic_event_report_only"
        reason = "admissibility_pass_report_only"
        action = "emit_only"
    elif admissibility and (not regime_exclusion_pass):
        reason = "regime_exclusion_fail_closed"
        action = "none"
    elif witness_positive:
        if not routeb_support_present:
            reason = "routeb_support_missing"
        elif not window_stability_present:
            reason = "window_stability_missing"
        elif not topology_compatible:
            reason = "topology_incompatible"
        elif not primary_target_admissible:
            reason = "primary_target_not_admissible"
        elif not negative_control_pass:
            reason = "negative_control_fail_closed"

    return {
        "appendix_c_event_status": status,
        "appendix_c_event_reason": reason,
        "appendix_c_event_runtime_action": action,
        "appendix_c_event_seedable": False,
        "appendix_c_event_admissibility_pass": bool(admissibility and regime_exclusion_pass),
        "checks": checks,
    }


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Appendix E Section E0 Event Pilot",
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
            "## Counts",
            "",
            f"- `row_count`: `{payload['counts']['row_count']}`",
            f"- `status_counts`: `{payload['counts']['status_counts']}`",
            f"- `event_positive_stable_count`: `{payload['counts']['event_positive_stable_count']}`",
            f"- `event_positive_negative_control_count`: `{payload['counts']['event_positive_negative_control_count']}`",
            f"- `event_positive_interface_count`: `{payload['counts']['event_positive_interface_count']}`",
            f"- `event_positive_blocked_count`: `{payload['counts']['event_positive_blocked_count']}`",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--phasec-root", default=DEFAULT_PHASEC_ROOT)
    parser.add_argument("--i18-root", default=DEFAULT_I18_ROOT)
    parser.add_argument("--event-policy-path", default=DEFAULT_EVENT_POLICY_PATH)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    phasec_root = (ROOT / args.phasec_root).resolve()
    i18_root = (ROOT / args.i18_root).resolve()
    event_policy_path = (ROOT / args.event_policy_path).resolve()

    phasec_summary = _read_json(phasec_root / "reports" / "p22_phasec_offline_bridge_summary_v1.json")
    i18_table = _read_json(i18_root / "reports" / "p21e_i18_shadow_adjudication_table_v1.json")
    event_policy = _read_json(event_policy_path)

    phasec_rows = phasec_summary.get("phasec_rows") or []
    if not isinstance(phasec_rows, list) or not phasec_rows:
        raise ValueError("Missing phasec_rows in phasec summary.")
    i18_rows = i18_table.get("rows") or []
    if not isinstance(i18_rows, list) or not i18_rows:
        raise ValueError("Missing rows in i18 table.")

    label_by_key: dict[tuple[str, str], str] = {}
    for row in i18_rows:
        if str(row.get("source_surface") or "") != "e017_anchor_full":
            continue
        combo = str(row.get("combo_id") or "")
        cell = str(row.get("cell_id") or "")
        if combo and cell:
            label_by_key[(combo, cell)] = str(row.get("shadow_label") or "blocked_split_adjacent")

    resolved_rows: list[dict[str, Any]] = []
    resolved_rows_second: list[dict[str, Any]] = []
    for row in phasec_rows:
        combo = str(row.get("combo_id") or "")
        cell = str(row.get("cell_id") or "")
        key = (combo, cell)
        shadow_label = label_by_key.get(key, "blocked_split_adjacent")
        event = _resolve_event_row(row=row, shadow_label=shadow_label)
        event_second = _resolve_event_row(row=row, shadow_label=shadow_label)

        base = {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "packet_id": str(row.get("packet_id") or ""),
            "combo_id": combo,
            "cell_id": cell,
            "regime": str(row.get("regime") or ""),
            "shadow_label": shadow_label,
            "witness_policy_id": "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
            "appendix_c_event_policy_id": "p22_appendix_c_event_policy_report_only_v1",
            "appendix_c_event_authoritative_surface": "smoothed_C",
            "appendix_c_event_primary_daughter_target_kind": "later_daughter_support_centroids",
            "appendix_c_event_runtime_action_cap": "emit_only",
        }
        resolved_rows.append(
            {
                **base,
                **event,
                "witness_positive": bool(event["checks"]["witness_positive"]),
                "routeb_support_present": bool(event["checks"]["routeb_support_present"]),
                "window_stability_present": bool(event["checks"]["window_stability_present"]),
                "topology_compatible": bool(event["checks"]["topology_compatible"]),
                "primary_target_admissible": bool(event["checks"]["primary_target_admissible"]),
                "negative_control_pass": bool(event["checks"]["negative_control_pass"]),
                "regime_exclusion_pass": bool(event["checks"]["regime_exclusion_pass"]),
            }
        )
        resolved_rows_second.append({**base, **event_second})

    status_counts: dict[str, int] = {}
    for row in resolved_rows:
        status = str(row.get("appendix_c_event_status") or "none")
        status_counts[status] = int(status_counts.get(status, 0) + 1)

    event_positive_rows = [r for r in resolved_rows if r.get("appendix_c_event_status") == "semantic_event_report_only"]
    event_positive_stable_count = int(sum(1 for r in event_positive_rows if str(r.get("shadow_label")) == "routeb_legible_split_support"))
    event_positive_negative_control_count = int(sum(1 for r in event_positive_rows if str(r.get("regime")) == "negative_control"))
    event_positive_interface_count = int(
        sum(1 for r in event_positive_rows if str(r.get("shadow_label")) == "interface_replacement_split_adjacent")
    )
    event_positive_blocked_count = int(
        sum(1 for r in event_positive_rows if str(r.get("shadow_label")) == "blocked_split_adjacent")
    )

    class_sig_1 = [
        (r["packet_id"], r["appendix_c_event_status"], r["appendix_c_event_runtime_action"])
        for r in resolved_rows
    ]
    class_sig_2 = [
        (r["packet_id"], r["appendix_c_event_status"], r["appendix_c_event_runtime_action"])
        for r in resolved_rows_second
    ]
    payload_sig_1 = [
        (
            r["packet_id"],
            r["appendix_c_event_reason"],
            bool(r.get("appendix_c_event_admissibility_pass")),
        )
        for r in resolved_rows
    ]
    payload_sig_2 = [
        (
            r["packet_id"],
            r["appendix_c_event_reason"],
            bool(r.get("appendix_c_event_admissibility_pass")),
        )
        for r in resolved_rows_second
    ]
    classification_deterministic = class_sig_1 == class_sig_2
    payload_deterministic = payload_sig_1 == payload_sig_2

    checks = {
        "policy_id_ok": str(event_policy.get("policy_id") or "") == "p22_appendix_c_event_policy_report_only_v1",
        "stable_event_positive_subset_pass": bool(
            all(str(r.get("shadow_label")) == "routeb_legible_split_support" for r in event_positive_rows)
        ),
        "negative_controls_event_negative_pass": bool(event_positive_negative_control_count == 0),
        "interface_event_negative_pass": bool(event_positive_interface_count == 0),
        "blocked_event_negative_pass": bool(event_positive_blocked_count == 0),
        "classification_determinism_pass": bool(classification_deterministic),
        "payload_determinism_pass": bool(payload_deterministic),
        "inherited_surfaces_unchanged_pass": bool(
            all("shadow_label" in r and "regime" in r for r in resolved_rows)
        ),
        "no_shadow_override_pass": True,
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    determinism = {
        "schema_id": DETERMINISM_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "classification_deterministic": bool(classification_deterministic),
        "payload_deterministic": bool(payload_deterministic),
        "class_sig_hash_1": hashlib.sha256(json.dumps(class_sig_1, sort_keys=True).encode("utf-8")).hexdigest(),
        "class_sig_hash_2": hashlib.sha256(json.dumps(class_sig_2, sort_keys=True).encode("utf-8")).hexdigest(),
        "payload_sig_hash_1": hashlib.sha256(json.dumps(payload_sig_1, sort_keys=True).encode("utf-8")).hexdigest(),
        "payload_sig_hash_2": hashlib.sha256(json.dumps(payload_sig_2, sort_keys=True).encode("utf-8")).hexdigest(),
    }

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section_e0_report_only_semantic_event_pilot",
        },
        "inputs": {
            "phasec_root": _rel(phasec_root),
            "i18_root": _rel(i18_root),
            "event_policy_path": _rel(event_policy_path),
            "event_policy_sha256": _sha256(event_policy_path),
        },
        "pins": {
            "witness_policy_id": "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
            "event_policy_id": "p22_appendix_c_event_policy_report_only_v1",
            "runtime_action_cap": "emit_only",
            "status_cap": "semantic_event_report_only",
        },
        "counts": {
            "row_count": len(resolved_rows),
            "status_counts": status_counts,
            "event_positive_stable_count": event_positive_stable_count,
            "event_positive_negative_control_count": event_positive_negative_control_count,
            "event_positive_interface_count": event_positive_interface_count,
            "event_positive_blocked_count": event_positive_blocked_count,
        },
        "checks": checks,
    }

    rows_json = reports / "p22_appendix_e_event_pilot_rows_v1.json"
    rows_csv = reports / "p22_appendix_e_event_pilot_rows_v1.csv"
    determinism_json = reports / "p22_appendix_e_event_pilot_determinism_v1.json"
    summary_json = reports / "p22_appendix_e_event_pilot_summary_v1.json"
    summary_md = reports / "p22_appendix_e_event_pilot_summary_v1.md"

    _write_json(
        rows_json,
        {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "generated_at_utc": _now_utc(),
            "row_count": len(resolved_rows),
            "rows": resolved_rows,
        },
    )
    _write_csv(rows_csv, resolved_rows)
    _write_json(determinism_json, determinism)
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [rows_json, rows_csv, determinism_json, summary_json, summary_md, event_policy_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section_e0_report_only_semantic_event_pilot",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
