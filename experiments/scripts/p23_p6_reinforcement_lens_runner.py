#!/usr/bin/env python3
"""P23/P6 reinforcement-lens runner (700 -> 1000).

Computes early-post (activation..700) vs tail (701..1000) spread for:
- geometry channel,
- identity channel,
- dt side channel,
- readback side channel.

This runner is diagnostic-only and non-certifying; Level-C decisions remain
owned by P5 primary/supporting channels.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from p23_lib import (
    canonical_hash,
    ensure_output_root,
    now_utc_iso,
    read_json,
    rel,
    resolve_from_root,
    sha256_path,
    write_json,
    write_jsonl,
    write_text,
)


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p23_reinforcement_lens_summary_v1"
ROWS_SCHEMA_ID = "p23_reinforcement_lens_rows_v1"
RUNNER_POLICY_ID = "p23_p6_reinforcement_lens_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S014-p6-reinforcement-lens-2026-03-25-r1"
DEFAULT_P5_ROOT = "outputs/p23/S007-p5-level-decision-table-2026-03-25-r4"
DEFAULT_J7_SUMMARY = (
    "outputs/p22/S150-e083-i17-appendixje-j7-conservation-observer-1000steps-2026-03-24-r1/"
    "reports/p22_j7_conservation_observer_closure_summary_v1.json"
)
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

STAGE_CORE = "post_core_pre_closure"
STAGE_FLUX = "post_divergence"
STAGE_KRAW = "post_K_raw"
STAGE_CLOSURE = "post_closure"


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p5-root", default=DEFAULT_P5_ROOT)
    ap.add_argument("--j7-summary-path", default=DEFAULT_J7_SUMMARY)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_reinforcement_lens_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--tail-window-start", type=int, default=701)
    ap.add_argument("--tail-window-end", type=int, default=1000)
    ap.add_argument("--early-window-end", type=int, default=700)
    ap.add_argument("--reinforcement-ratio-threshold", type=float, default=1.10)
    ap.add_argument("--reinforcement-abs-delta-threshold", type=float, default=1e-6)
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P6 Reinforcement Lens Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- rows_count: `{payload['counts']['rows_count']}`",
        f"- all_pass: `{payload['checks']['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in payload["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def _read_stage_rows(path: Path, stage_name: str) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if str(obj.get("stage") or "") != stage_name:
                continue
            step = int(obj.get("normal_form_step", obj.get("step", 0)))
            out[step] = obj
    return out


def _first_activation_step(exec_core: dict[int, dict[str, Any]]) -> int | None:
    for step in sorted(exec_core):
        row = exec_core[step]
        if bool(row.get("appendix_c_split_feedback_active")) or bool(
            row.get("appendix_c_split_feedback_core_coupling_applied")
        ):
            return int(step)
    for step in sorted(exec_core):
        row = exec_core[step]
        if str(row.get("appendix_c_split_status") or "none") == "split_executed":
            return int(step) + 1
    return None


def _l2_rel(a: list[float], b: list[float], eps: float = 1e-12) -> float:
    num = math.sqrt(sum((x - y) * (x - y) for x, y in zip(a, b)))
    den = max(math.sqrt(sum(y * y for y in b)), eps)
    return float(num / den)


def _stats(values: list[float]) -> dict[str, float]:
    if not values:
        return {"count": 0.0, "mean": 0.0, "max": 0.0}
    return {
        "count": float(len(values)),
        "mean": float(sum(values) / len(values)),
        "max": float(max(values)),
    }


def _window_steps(common_steps: list[int], lo: int, hi: int) -> list[int]:
    return [s for s in common_steps if lo <= s <= hi]


def _channel_payload(
    *,
    early_mean: float,
    tail_mean: float,
    ratio_threshold: float,
    abs_threshold: float,
) -> dict[str, Any]:
    delta = float(tail_mean - early_mean)
    ratio = float(tail_mean / max(early_mean, 1e-12))
    reinforced = bool(ratio >= ratio_threshold and abs(delta) >= abs_threshold)
    return {
        "early_mean": float(early_mean),
        "tail_mean": float(tail_mean),
        "delta_tail_minus_early": delta,
        "tail_to_early_ratio": ratio,
        "reinforced": reinforced,
    }


def _build_pair_row(
    *,
    row_id: str,
    decision: str,
    envelope: str,
    cell: str,
    authoritative_case: bool,
    non_authoritative_probe_case: bool,
    prepare_telemetry: Path,
    execute_telemetry: Path,
    early_window_end: int,
    tail_window_start: int,
    tail_window_end: int,
    ratio_threshold: float,
    abs_threshold: float,
) -> dict[str, Any]:
    prep_core = _read_stage_rows(prepare_telemetry, STAGE_CORE)
    exe_core = _read_stage_rows(execute_telemetry, STAGE_CORE)
    prep_flux = _read_stage_rows(prepare_telemetry, STAGE_FLUX)
    exe_flux = _read_stage_rows(execute_telemetry, STAGE_FLUX)
    prep_kraw = _read_stage_rows(prepare_telemetry, STAGE_KRAW)
    exe_kraw = _read_stage_rows(execute_telemetry, STAGE_KRAW)
    prep_closure = _read_stage_rows(prepare_telemetry, STAGE_CLOSURE)
    exe_closure = _read_stage_rows(execute_telemetry, STAGE_CLOSURE)

    activation_step = _first_activation_step(exe_core)
    if activation_step is None:
        raise ValueError(f"{row_id}: missing activation step in execute telemetry")

    core_common = sorted(set(prep_core) & set(exe_core))
    flux_common = sorted(set(prep_flux) & set(exe_flux))
    kraw_common = sorted(set(prep_kraw) & set(exe_kraw))
    closure_common = sorted(set(prep_closure) & set(exe_closure))

    early_core = _window_steps(core_common, activation_step, early_window_end)
    tail_core = _window_steps(core_common, tail_window_start, tail_window_end)
    early_flux = _window_steps(flux_common, activation_step, early_window_end)
    tail_flux = _window_steps(flux_common, tail_window_start, tail_window_end)
    early_kraw = _window_steps(kraw_common, activation_step, early_window_end)
    tail_kraw = _window_steps(kraw_common, tail_window_start, tail_window_end)
    early_closure = _window_steps(closure_common, activation_step, early_window_end)
    tail_closure = _window_steps(closure_common, tail_window_start, tail_window_end)

    c_early = [
        _l2_rel(
            [
                float(exe_core[s].get("p2r_C") or 0.0),
                float(exe_core[s].get("Rg_C") or 0.0),
                float(exe_core[s].get("C_rms") or 0.0),
                float(exe_core[s].get("C_max") or 0.0),
            ],
            [
                float(prep_core[s].get("p2r_C") or 0.0),
                float(prep_core[s].get("Rg_C") or 0.0),
                float(prep_core[s].get("C_rms") or 0.0),
                float(prep_core[s].get("C_max") or 0.0),
            ],
        )
        for s in early_core
    ]
    c_tail = [
        _l2_rel(
            [
                float(exe_core[s].get("p2r_C") or 0.0),
                float(exe_core[s].get("Rg_C") or 0.0),
                float(exe_core[s].get("C_rms") or 0.0),
                float(exe_core[s].get("C_max") or 0.0),
            ],
            [
                float(prep_core[s].get("p2r_C") or 0.0),
                float(prep_core[s].get("Rg_C") or 0.0),
                float(prep_core[s].get("C_rms") or 0.0),
                float(prep_core[s].get("C_max") or 0.0),
            ],
        )
        for s in tail_core
    ]

    flux_early = [
        _l2_rel(
            [float(exe_flux[s].get("dCdt_flux_rms") or 0.0)],
            [float(prep_flux[s].get("dCdt_flux_rms") or 0.0)],
        )
        for s in early_flux
    ]
    flux_tail = [
        _l2_rel(
            [float(exe_flux[s].get("dCdt_flux_rms") or 0.0)],
            [float(prep_flux[s].get("dCdt_flux_rms") or 0.0)],
        )
        for s in tail_flux
    ]

    n_active_early = [
        abs(float(exe_closure[s].get("n_active") or 0.0) - float(prep_closure[s].get("n_active") or 0.0))
        for s in early_closure
    ]
    n_active_tail = [
        abs(float(exe_closure[s].get("n_active") or 0.0) - float(prep_closure[s].get("n_active") or 0.0))
        for s in tail_closure
    ]

    dt_early = [
        abs(float(exe_core[s].get("dt") or 0.0) - float(prep_core[s].get("dt") or 0.0))
        for s in early_core
    ]
    dt_tail = [
        abs(float(exe_core[s].get("dt") or 0.0) - float(prep_core[s].get("dt") or 0.0))
        for s in tail_core
    ]

    rb_norm_early = [
        abs(
            float(exe_kraw[s].get("rb_term_metric_update_norm") or 0.0)
            - float(prep_kraw[s].get("rb_term_metric_update_norm") or 0.0)
        )
        for s in early_kraw
    ]
    rb_norm_tail = [
        abs(
            float(exe_kraw[s].get("rb_term_metric_update_norm") or 0.0)
            - float(prep_kraw[s].get("rb_term_metric_update_norm") or 0.0)
        )
        for s in tail_kraw
    ]

    rb_grad_early = [
        abs(float(exe_kraw[s].get("rb_vs_grad") or 0.0) - float(prep_kraw[s].get("rb_vs_grad") or 0.0))
        for s in early_kraw
    ]
    rb_grad_tail = [
        abs(float(exe_kraw[s].get("rb_vs_grad") or 0.0) - float(prep_kraw[s].get("rb_vs_grad") or 0.0))
        for s in tail_kraw
    ]

    geometry = _channel_payload(
        early_mean=_stats(c_early)["mean"],
        tail_mean=_stats(c_tail)["mean"],
        ratio_threshold=ratio_threshold,
        abs_threshold=abs_threshold,
    )
    identity = _channel_payload(
        early_mean=_stats(n_active_early)["mean"],
        tail_mean=_stats(n_active_tail)["mean"],
        ratio_threshold=ratio_threshold,
        abs_threshold=abs_threshold,
    )
    dt_side = _channel_payload(
        early_mean=_stats(dt_early)["mean"],
        tail_mean=_stats(dt_tail)["mean"],
        ratio_threshold=ratio_threshold,
        abs_threshold=abs_threshold,
    )
    readback = _channel_payload(
        early_mean=_stats(rb_norm_early)["mean"],
        tail_mean=_stats(rb_norm_tail)["mean"],
        ratio_threshold=ratio_threshold,
        abs_threshold=abs_threshold,
    )

    reinforced_map = {
        "geometry": bool(geometry["reinforced"]),
        "identity": bool(identity["reinforced"]),
        "dt": bool(dt_side["reinforced"]),
        "readback": bool(readback["reinforced"]),
    }
    reinforced_channels = [k for k, v in reinforced_map.items() if v]
    disagreement = len(set(reinforced_map.values())) > 1
    geometry_only = reinforced_map["geometry"] and not reinforced_map["identity"]
    identity_only = reinforced_map["identity"] and not reinforced_map["geometry"]

    interpretation_note = ""
    if disagreement:
        interpretation_note = (
            "Channel disagreement observed. Interpretation priority enforced: "
            "primary(basin-count+persistence) > supporting(localization+degeneracy) > "
            "sidecar(geometry/identity/readback/dt). Sidecar reinforcement is non-certifying."
        )
    elif reinforced_channels:
        interpretation_note = (
            "Reinforcement appears channel-consistent. Sidecar reinforcement remains non-certifying; "
            "Level-C ownership stays with P5 primary/supporting channels."
        )
    else:
        interpretation_note = (
            "No channel reinforcement in 700->1000 lens. This does not downgrade or certify Level-C by itself."
        )

    return {
        "schema_id": "p23_reinforcement_lens_row_v1",
        "row_id": row_id,
        "cell": cell,
        "decision": decision,
        "authoritative_case": bool(authoritative_case),
        "non_authoritative_probe_case": bool(non_authoritative_probe_case),
        "observation_envelope_class": envelope,
        "activation_step": int(activation_step),
        "window_contract": {
            "early_post_start": int(activation_step),
            "early_post_end": int(early_window_end),
            "tail_start": int(tail_window_start),
            "tail_end": int(tail_window_end),
        },
        "window_counts": {
            "core_early_count": len(early_core),
            "core_tail_count": len(tail_core),
            "flux_early_count": len(early_flux),
            "flux_tail_count": len(tail_flux),
            "readback_early_count": len(early_kraw),
            "readback_tail_count": len(tail_kraw),
            "identity_early_count": len(early_closure),
            "identity_tail_count": len(tail_closure),
        },
        "geometry_channel": {
            **geometry,
            "metric": "c_field_rel_l2_mean",
            "flux_early_mean": _stats(flux_early)["mean"],
            "flux_tail_mean": _stats(flux_tail)["mean"],
            "flux_delta_tail_minus_early": _stats(flux_tail)["mean"] - _stats(flux_early)["mean"],
        },
        "identity_channel": {
            **identity,
            "metric": "n_active_abs_delta_mean",
            "identity_mass_source": "proxy:n_active",
        },
        "dt_side_channel": {
            **dt_side,
            "metric": "dt_abs_mean",
        },
        "readback_side_channel": {
            **readback,
            "metric": "readback_metric_update_norm_abs_mean",
            "readback_vs_grad_early_mean": _stats(rb_grad_early)["mean"],
            "readback_vs_grad_tail_mean": _stats(rb_grad_tail)["mean"],
            "readback_vs_grad_delta_tail_minus_early": _stats(rb_grad_tail)["mean"] - _stats(rb_grad_early)["mean"],
        },
        "reinforcement_profile": {
            "reinforced_channels": reinforced_channels,
            "geometry_only_reinforcement": bool(geometry_only),
            "identity_only_reinforcement": bool(identity_only),
            "channels_disagree": bool(disagreement),
        },
        "single_channel_certification_forbidden": True,
        "reinforcement_non_certifying": True,
        "channel_priority_order": {
            "primary": "basin_count_plus_persistence",
            "supporting": "localization_plus_degeneracy",
            "sidecar": "geometry_identity_readback_dt",
        },
        "interpretation_note": interpretation_note,
        "prepare_telemetry": rel(prepare_telemetry),
        "execute_telemetry": rel(execute_telemetry),
    }


def _summary_per_envelope(rows: list[dict[str, Any]], expected_envelopes: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {
        env: {
            "row_count": 0,
            "authoritative_row_count": 0,
            "probe_row_count": 0,
            "rows_with_complete_700_to_1000_windows": 0,
            "rows_with_channel_disagreement": 0,
            "rows_with_geometry_only_reinforcement": 0,
            "rows_with_identity_only_reinforcement": 0,
        }
        for env in expected_envelopes
    }
    for row in rows:
        env = str(row.get("observation_envelope_class") or "unclassified")
        out.setdefault(
            env,
            {
                "row_count": 0,
                "authoritative_row_count": 0,
                "probe_row_count": 0,
                "rows_with_complete_700_to_1000_windows": 0,
                "rows_with_channel_disagreement": 0,
                "rows_with_geometry_only_reinforcement": 0,
                "rows_with_identity_only_reinforcement": 0,
            },
        )
        bucket = out[env]
        bucket["row_count"] += 1
        if bool(row.get("authoritative_case")):
            bucket["authoritative_row_count"] += 1
        if bool(row.get("non_authoritative_probe_case")):
            bucket["probe_row_count"] += 1
        wc = row.get("window_counts") or {}
        complete = all(
            int(wc.get(k) or 0) > 0
            for k in (
                "core_early_count",
                "core_tail_count",
                "flux_early_count",
                "flux_tail_count",
                "readback_early_count",
                "readback_tail_count",
                "identity_early_count",
                "identity_tail_count",
            )
        )
        if complete:
            bucket["rows_with_complete_700_to_1000_windows"] += 1
        profile = row.get("reinforcement_profile") or {}
        if bool(profile.get("channels_disagree")):
            bucket["rows_with_channel_disagreement"] += 1
        if bool(profile.get("geometry_only_reinforcement")):
            bucket["rows_with_geometry_only_reinforcement"] += 1
        if bool(profile.get("identity_only_reinforcement")):
            bucket["rows_with_identity_only_reinforcement"] += 1
    return out


def main() -> None:
    args = parse_args()
    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P6")

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    p5_root = resolve_from_root(args.p5_root)
    p5_table_path = p5_root / "reports" / "p23_level_decision_table_v1.json"
    p5_summary_path = p5_root / "reports" / "p23_level_decision_summary_v1.json"
    if not p5_table_path.exists() or not p5_summary_path.exists():
        raise FileNotFoundError("Missing P5 artifacts required for P6")
    p5_table = read_json(p5_table_path)
    p5_rows = p5_table.get("rows") or []
    if not isinstance(p5_rows, list):
        raise ValueError("P5 table rows must be a list")
    p5_summary = read_json(p5_summary_path)
    if bool((p5_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P5 summary not green; P6 requires closed P5 inputs")

    j7_summary_path = resolve_from_root(args.j7_summary_path)
    j7_summary = read_json(j7_summary_path)
    j7_cases = j7_summary.get("cases") or []
    if not isinstance(j7_cases, list):
        raise ValueError("J7 summary cases must be a list")

    policy_bundle = read_json(resolve_from_root(args.policy_bundle_path))
    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]

    case_by_name = {
        str(c.get("name") or ""): c for c in j7_cases if isinstance(c, dict) and str(c.get("name") or "")
    }

    lens_rows: list[dict[str, Any]] = []
    for row in p5_rows:
        if not isinstance(row, dict):
            continue
        if bool(row.get("authoritative_case")) is not True:
            continue
        if bool(row.get("non_authoritative_probe_case")):
            continue
        if str(row.get("decision") or "") != "level_c_supported_explore_only":
            continue
        cell = str(row.get("cell") or "")
        if cell not in {"cell1", "cell4"}:
            continue

        prep_case = case_by_name.get(f"prepare_{cell}_700")
        exe_case = case_by_name.get(f"execute_{cell}_r1_700")
        if prep_case is None or exe_case is None:
            raise ValueError(f"Missing prepare/execute r1 case for {cell} in J7 summary")

        prep_tel = Path(str(prep_case.get("telemetry_path") or ""))
        exe_tel = Path(str(exe_case.get("telemetry_path") or ""))
        if not prep_tel.is_absolute():
            prep_tel = (ROOT / prep_tel).resolve()
        if not exe_tel.is_absolute():
            exe_tel = (ROOT / exe_tel).resolve()
        if not prep_tel.exists() or not exe_tel.exists():
            raise FileNotFoundError(f"Missing telemetry files for {cell}")

        lens_rows.append(
            _build_pair_row(
                row_id=str(row.get("row_id") or ""),
                decision=str(row.get("decision") or ""),
                envelope=str(row.get("observation_envelope_class") or ""),
                cell=cell,
                authoritative_case=bool(row.get("authoritative_case")),
                non_authoritative_probe_case=bool(row.get("non_authoritative_probe_case")),
                prepare_telemetry=prep_tel,
                execute_telemetry=exe_tel,
                early_window_end=int(args.early_window_end),
                tail_window_start=int(args.tail_window_start),
                tail_window_end=int(args.tail_window_end),
                ratio_threshold=float(args.reinforcement_ratio_threshold),
                abs_threshold=float(args.reinforcement_abs_delta_threshold),
            )
        )

    lens_rows.sort(key=lambda r: str(r["row_id"]))

    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "decision": r["decision"],
                "geometry": r["geometry_channel"],
                "identity": r["identity_channel"],
                "dt": r["dt_side_channel"],
                "readback": r["readback_side_channel"],
                "window_counts": r["window_counts"],
                "reinforcement_profile": r["reinforcement_profile"],
            }
            for r in lens_rows
        ]
    )

    compare_pass = None
    if args.compare_summary_path:
        compare_summary = read_json(resolve_from_root(args.compare_summary_path))
        compare_pass = str(compare_summary.get("rows_digest") or "") == rows_digest

    per_envelope = _summary_per_envelope(lens_rows, expected_envelopes)
    complete_windows_pass = all(
        all(int((row.get("window_counts") or {}).get(k) or 0) > 0 for k in (
            "core_early_count",
            "core_tail_count",
            "flux_early_count",
            "flux_tail_count",
            "readback_early_count",
            "readback_tail_count",
            "identity_early_count",
            "identity_tail_count",
        ))
        for row in lens_rows
    )
    single_channel_forbidden_pass = all(bool(r.get("single_channel_certification_forbidden")) for r in lens_rows)
    disagreement_note_pass = all(
        (not bool((r.get("reinforcement_profile") or {}).get("channels_disagree")))
        or bool(str(r.get("interpretation_note") or "").strip())
        for r in lens_rows
    )
    channel_priority_order_pass = all(
        (r.get("channel_priority_order") or {}).get("primary") == "basin_count_plus_persistence"
        and (r.get("channel_priority_order") or {}).get("supporting") == "localization_plus_degeneracy"
        and (r.get("channel_priority_order") or {}).get("sidecar") == "geometry_identity_readback_dt"
        for r in lens_rows
    )
    no_single_sidecar_level_c_certification_pass = all(
        bool(r.get("reinforcement_non_certifying"))
        and bool(r.get("single_channel_certification_forbidden"))
        for r in lens_rows
    )

    checks: dict[str, Any] = {
        "p5_all_pass": bool((p5_summary.get("checks") or {}).get("all_pass")),
        "decisive_rows_present": len(lens_rows) > 0,
        "early_post_vs_tail_spread_emitted_all_channels_pass": complete_windows_pass,
        "single_channel_certification_forbidden_pass": single_channel_forbidden_pass,
        "disagreement_interpretation_note_present_pass": disagreement_note_pass,
        "channel_priority_order_enforced_pass": channel_priority_order_pass,
        "sidecar_non_certifying_enforced_pass": no_single_sidecar_level_c_certification_pass,
        "per_envelope_summary_present": all(env in per_envelope for env in expected_envelopes),
    }
    if compare_pass is not None:
        checks["reinforcement_rows_determinism_pass"] = bool(compare_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "rows": lens_rows,
    }
    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p6_reinforcement_lens",
        },
        "inputs": {
            "p5_root": rel(p5_root),
            "p5_table_sha256": sha256_path(p5_table_path),
            "p5_summary_sha256": sha256_path(p5_summary_path),
            "j7_summary_path": rel(j7_summary_path),
            "j7_summary_sha256": sha256_path(j7_summary_path),
            "policy_bundle_path": rel(resolve_from_root(args.policy_bundle_path)),
            "policy_bundle_sha256": sha256_path(resolve_from_root(args.policy_bundle_path)),
        },
        "window_contract": {
            "early_post_window": "activation..700",
            "tail_window": "701..1000",
            "early_window_end": int(args.early_window_end),
            "tail_window_start": int(args.tail_window_start),
            "tail_window_end": int(args.tail_window_end),
        },
        "threshold_contract": {
            "reinforcement_ratio_threshold": float(args.reinforcement_ratio_threshold),
            "reinforcement_abs_delta_threshold": float(args.reinforcement_abs_delta_threshold),
        },
        "counts": {
            "rows_count": len(lens_rows),
            "authoritative_rows_count": sum(1 for r in lens_rows if bool(r.get("authoritative_case"))),
            "probe_rows_count": sum(1 for r in lens_rows if bool(r.get("non_authoritative_probe_case"))),
        },
        "expected_envelope_classes": expected_envelopes,
        "per_envelope_summary": per_envelope,
        "rows_digest": rows_digest,
        "checks": checks,
    }

    summary_json = reports / "p23_reinforcement_lens_summary_v1.json"
    summary_md = reports / "p23_reinforcement_lens_summary_v1.md"
    rows_json = reports / "p23_reinforcement_lens_rows_v1.json"
    rows_jsonl = reports / "p23_reinforcement_lens_rows_v1.jsonl"
    write_json(summary_json, summary_payload)
    write_text(summary_md, _summary_markdown(summary_payload))
    write_json(rows_json, rows_payload)
    write_jsonl(rows_jsonl, lens_rows)

    artifacts = [summary_json, summary_md, rows_json, rows_jsonl]
    root_manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p6_reinforcement_lens",
        },
        "artifacts": [rel(p) for p in artifacts],
        "artifacts_sha256": {rel(p): sha256_path(p) for p in artifacts},
    }
    root_manifest = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest, root_manifest_payload)

    hash_paths = artifacts + [root_manifest]
    hash_lines = [f"{sha256_path(p)}  {rel(p)}" for p in sorted(hash_paths)]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_json))


if __name__ == "__main__":
    main()

