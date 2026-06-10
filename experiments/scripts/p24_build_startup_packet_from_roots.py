#!/usr/bin/env python3
"""Build a P24 startup packet from explicit reconstructed P22/P23 roots.

This builder is reconstruction-safe:
- no implicit historical output roots,
- explicit envelope checks (adapt3/adapt50),
- explicit upstream summary hash materialization.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_POLICY_BUNDLE = "experiments/policies/p24/p24_policy_bundle_v1.json"

P23_SUMMARY_LAYOUT = {
    "p1d": "p1d-taxonomy-readout/reports/p23_taxonomy_readout_summary_v1.json",
    "p1e": "p1e-v3-primitive-composition-observer/reports/p23_primitive_composition_observer_v3_summary_v1.json",
    "p1fa": "p1f-a-reinforcement-observer/reports/p23_p1f_reinforcement_observer_summary_v1.json",
    "p1fb": "p1f-b-reinforcement-regime/reports/p23_p1f_reinforcement_regime_summary_v1.json",
}
P22_SUMMARY_REL = "reports/p22_j7_conservation_observer_closure_summary_v1.json"

ENVELOPE_EXPECT = {
    "adapt3": {
        "domain_adapt_interval": 3,
        "p23_envelope_class": "domain_adapt_interval_3",
    },
    "adapt50": {
        "domain_adapt_interval": 50,
        "p23_envelope_class": "domain_adapt_interval_50",
    },
}


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return (ROOT / p).resolve()


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path.resolve())


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _check(checks: list[dict[str, Any]], check_id: str, passed: bool, detail: str) -> None:
    checks.append({
        "check_id": check_id,
        "passed": bool(passed),
        "detail": str(detail),
    })


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--envelope", required=True, choices=["adapt3", "adapt50"])
    ap.add_argument("--p22-root", required=True)
    ap.add_argument("--p23-envelope-root", required=True)
    ap.add_argument("--out-packet-path", required=True)
    ap.add_argument("--out-report-path")
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE)
    ap.add_argument("--selected-tier", default="extended")
    ap.add_argument("--selected-cells", default="cell1,cell4")
    ap.add_argument("--campaign-horizon-steps", type=int, default=1000)
    ap.add_argument("--allow-probe-split-diagnostics", action="store_true")
    ap.add_argument("--allow-envelope-mismatch", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()

    env = str(args.envelope)
    expect = ENVELOPE_EXPECT[env]

    p22_root = resolve(args.p22_root)
    p23_env_root = resolve(args.p23_envelope_root)
    out_packet_path = resolve(args.out_packet_path)
    out_report_path = resolve(args.out_report_path) if args.out_report_path else None
    policy_bundle_path = resolve(args.policy_bundle_path)

    checks: list[dict[str, Any]] = []
    errors: list[str] = []

    p22_summary = p22_root / P22_SUMMARY_REL
    p23_p1d = p23_env_root / P23_SUMMARY_LAYOUT["p1d"]
    p23_p1e = p23_env_root / P23_SUMMARY_LAYOUT["p1e"]
    p23_p1fa = p23_env_root / P23_SUMMARY_LAYOUT["p1fa"]
    p23_p1fb = p23_env_root / P23_SUMMARY_LAYOUT["p1fb"]

    required_paths = [
        ("p22_root_exists", p22_root),
        ("p23_envelope_root_exists", p23_env_root),
        ("p22_summary_exists", p22_summary),
        ("p23_p1d_summary_exists", p23_p1d),
        ("p23_p1e_summary_exists", p23_p1e),
        ("p23_p1fa_summary_exists", p23_p1fa),
        ("p23_p1fb_summary_exists", p23_p1fb),
        ("policy_bundle_exists", policy_bundle_path),
    ]
    for cid, p in required_paths:
        ok = p.exists()
        _check(checks, cid, ok, f"{cid}: {rel(p)}")
        if not ok:
            errors.append(f"MISSING:{cid}:{rel(p)}")

    if errors:
        report = {
            "schema_id": "p24_build_startup_packet_from_roots_report_v1",
            "generated_at_utc": now_utc_iso(),
            "envelope": env,
            "checks": checks,
            "errors": errors,
            "all_pass": False,
            "packet_written": False,
        }
        if out_report_path:
            write_json(out_report_path, report)
            print(rel(out_report_path))
        print(f"all_pass={report['all_pass']}")
        raise SystemExit(2)

    p22_payload = read_json(p22_summary)
    p1d_payload = read_json(p23_p1d)

    p22_interval = int((p22_payload.get("inputs") or {}).get("domain_adapt_interval") or -1)
    expected_interval = int(expect["domain_adapt_interval"])
    interval_ok = p22_interval == expected_interval
    _check(
        checks,
        "p22_domain_adapt_interval_match",
        interval_ok,
        f"expected={expected_interval}, observed={p22_interval}",
    )
    if not interval_ok:
        errors.append(f"P22_INTERVAL_MISMATCH:expected={expected_interval}:observed={p22_interval}")

    expected_class = str(expect["p23_envelope_class"])
    envelope_summary = (p1d_payload.get("envelope_summary") or {})
    cls_block = envelope_summary.get(expected_class) or {}
    cls_steps_total = int(cls_block.get("steps_total") or 0)
    p23_class_ok = cls_steps_total > 0
    _check(
        checks,
        "p23_envelope_summary_steps_total_positive",
        p23_class_ok,
        f"class={expected_class}, steps_total={cls_steps_total}",
    )
    if not p23_class_ok:
        errors.append(f"P23_ENVELOPE_CLASS_EMPTY:{expected_class}:steps_total={cls_steps_total}")

    expected_classes = [str(x) for x in (p1d_payload.get("expected_envelope_classes") or [])]
    expected_class_ok = expected_class in expected_classes
    _check(
        checks,
        "p23_expected_envelope_class_present",
        expected_class_ok,
        f"expected_class={expected_class}, available={expected_classes}",
    )
    if not expected_class_ok:
        errors.append(f"P23_EXPECTED_CLASS_MISSING:{expected_class}")

    p22_root_name = p22_root.name.lower()
    p23_env_name = p23_env_root.name.lower()
    if env == "adapt3":
        name_hint_ok = ("adapt3" in p23_env_name) and ("adapt50" not in p22_root_name)
    else:
        name_hint_ok = ("adapt50" in p23_env_name) and ("adapt50" in p22_root_name)
    _check(
        checks,
        "root_name_envelope_hint",
        name_hint_ok,
        f"envelope={env}, p22_root={p22_root.name}, p23_env_root={p23_env_root.name}",
    )
    if not name_hint_ok:
        errors.append("ROOT_NAME_ENVELOPE_HINT_MISMATCH")

    all_pass = not errors
    strict = not bool(args.allow_envelope_mismatch)

    summary_paths = [p22_summary, p23_p1d, p23_p1e, p23_p1fa, p23_p1fb]
    summary_hashes = [f"sha256:{sha256_file(p)}" for p in summary_paths]
    inherited_roots = [
        rel(p22_root),
        rel(p23_p1d.parents[1]),
        rel(p23_p1e.parents[1]),
        rel(p23_p1fa.parents[1]),
        rel(p23_p1fb.parents[1]),
    ]

    selected_cells = [c.strip() for c in str(args.selected_cells).split(",") if c.strip()]

    packet = {
        "inherited_root_ids": inherited_roots,
        "upstream_summary_paths": [rel(p) for p in summary_paths],
        "upstream_summary_hashes": summary_hashes,
        "selected_cells": selected_cells,
        "selected_envelopes": [env],
        "selected_tier": str(args.selected_tier),
        "selected_prior_band": "p24_axis1_prior_band_a",
        "selected_prior_registry_policy_id": "p24_axis1_prior_registry_v1",
        "selected_prior_source_ids": ["p14", "p18", "p19"],
        "selected_comparator_package": "experiments/configs/p24_comparator_package_minimum_v1.json",
        "selected_comparator_package_id": "p24_cmp_pkg_example_v1",
        "selected_window_profile": "p24_window_checkpoint_contract_v1",
        "selected_checkpoint_profile": "p24_window_checkpoint_contract_v1",
        "selected_canonicalization_profile_id": "p24_stage_canonicalization_v1",
        "selected_search_budget_profile_id": "p24_search_budget_profile_v1",
        "expansion_context": {
            "axis_radius_by_family": {"axis_I": 0, "axis_II": 0, "axis_III": 0},
            "free_axis_count": 0,
            "stop_trigger_reason_codes": [],
            "rollback_target_band_id": "",
            "frozen_band_id": "",
        },
        "campaign_horizon_steps": int(args.campaign_horizon_steps),
        "allow_probe_split_diagnostics": bool(args.allow_probe_split_diagnostics),
        "policy_bundle_hash": sha256_file(policy_bundle_path),
    }

    packet_written = all_pass or (not strict)
    if packet_written:
        write_json(out_packet_path, packet)

    report = {
        "schema_id": "p24_build_startup_packet_from_roots_report_v1",
        "generated_at_utc": now_utc_iso(),
        "envelope": env,
        "strict_envelope_validation": strict,
        "checks": checks,
        "errors": errors,
        "all_pass": all_pass,
        "packet_written": packet_written,
        "packet_path": rel(out_packet_path),
    }

    if out_report_path:
        write_json(out_report_path, report)
        print(rel(out_report_path))
    if packet_written:
        print(rel(out_packet_path))
    print(f"all_pass={all_pass}")

    if strict and not all_pass:
        raise SystemExit(2)
    raise SystemExit(0)


if __name__ == "__main__":
    main()
