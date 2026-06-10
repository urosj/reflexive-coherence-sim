#!/usr/bin/env python3
"""Build E-005 (I5) Stage-B dossiers for promoted I4 regions.

Execution shape:
- one experiment root
- six promoted-region roots
- two cell packet roots under each region root (cell1, cell4)

This builder consumes authoritative E-002/E-003/E-004 artifacts and emits
the Stage-B packet/dossier contract artifacts with fail-closed manifests.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from v20_dt_collapse_context import build_context_index

ROOT = Path(__file__).resolve().parents[2]

CELL_WINDOWS: dict[str, dict[str, tuple[int, int]]] = {
    "cell1": {
        "dip": (500, 600),
        "control": (300, 400),
        "shift": (600, 700),
    },
    "cell4": {
        "dip": (400, 500),
        "control": (250, 350),
        "shift": (500, 600),
    },
}

LEGACY_S89_HYPOTHESIS = (
    "outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/"
    "reports/dt_collapse_hypothesis_assessment_v1.json"
)
LEGACY_S93E_HYPOTHESIS = (
    "outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/"
    "reports/dt_collapse_hypothesis_assessment_v1.json"
)

P19_ANCHOR_FALLBACK: dict[str, dict[str, str]] = {
    "cell1": {
        "dip": "outputs/v20-gic-dt-collapse-r6-cell1-500-600-2026-03-06-r1/reports/dt_collapse_summary_v1.json",
        "control": "outputs/v20-gic-dt-collapse-r6-cell1-300-400-2026-03-06-r1/reports/dt_collapse_summary_v1.json",
        "shift": "outputs/v20-gic-dt-collapse-r6-cell1-600-700-2026-03-06-r1/reports/dt_collapse_summary_v1.json",
    },
    "cell4": {
        "dip": "outputs/v20-gic-dt-collapse-r6-cell4-400-500-2026-03-06-r1/reports/dt_collapse_summary_v1.json",
        "control": "outputs/v20-gic-dt-collapse-r6-cell4-250-350-2026-03-06-r1/reports/dt_collapse_summary_v1.json",
        "shift": "outputs/v20-gic-dt-collapse-r6-cell4-500-600-2026-03-06-r1/reports/dt_collapse_summary_v1.json",
    },
}

LABEL_STABLE = "stable"
LABEL_AMBIGUOUS = "ambiguous"
LABEL_UNSTABLE = "unstable"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: dict[str, Any]) -> str:
    data = dict(payload)
    data.pop("manifest_hash_sha256", None)
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _run(cmd: list[str], *, cwd: Path) -> None:
    subprocess.run(cmd, cwd=cwd, check=True)


def _fmt_num(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    return f"{float(value):.12g}"


def _parse_region_id(region_id: str) -> tuple[float, float]:
    m = re.match(r"^fs(?P<fs>\d+p\d+)-tb(?P<tb>\d+p\d+)$", region_id)
    if m is None:
        raise ValueError(f"Invalid region_id format: {region_id}")
    fs = float(m.group("fs").replace("p", "."))
    tb = float(m.group("tb").replace("p", "."))
    return fs, tb


@dataclass(frozen=True)
class CellPacketInput:
    cell_id: str
    row_id: str
    source_row_root: Path
    stagea_summary_path: Path
    matrix_row_path: Path
    run_summary_path: Path
    section5_path: Path
    dt_dip_summary_path: Path
    dt_control_summary_path: Path
    dt_shift_summary_path: Path
    hook_stream_path: Path
    stagea_summary: dict[str, Any]
    matrix_row: dict[str, Any]
    run_summary: dict[str, Any]


def _collect_cell_packet_input(*, repo_root: Path, source_root: Path, cell_id: str, row_id: str) -> CellPacketInput:
    row_root = source_root / row_id
    stagea_summary_path = row_root / "reports" / "stageA_summary.json"
    matrix_row_path = row_root / "reports" / "matrix_row.json"
    run_summary_path = row_root / "reports" / "v21_run_summary_with_spark_provenance_v1.json"
    section5_path = row_root / "section5_levela" / "reports" / "v21_section5_levela_diagnostics_v1.json"
    dt_dip_summary_path = row_root / "dt_dip" / "reports" / "dt_collapse_summary_v1.json"
    dt_control_summary_path = row_root / "dt_control" / "reports" / "dt_collapse_summary_v1.json"
    dt_shift_summary_path = row_root / "dt_shift" / "reports" / "dt_collapse_summary_v1.json"
    stagea_summary = _read_json(stagea_summary_path)
    matrix_row = _read_json(matrix_row_path)
    run_summary = _read_json(run_summary_path)
    hook_stream_raw = str(run_summary.get("hook_stream") or "").strip()
    if not hook_stream_raw:
        raise ValueError(f"Missing hook_stream in run summary: {run_summary_path}")
    hook_stream_path = _resolve_hook_stream_path(
        hook_stream_raw=hook_stream_raw,
        row_root=row_root,
        repo_root=repo_root,
        run_summary_path=run_summary_path,
    )
    return CellPacketInput(
        cell_id=cell_id,
        row_id=row_id,
        source_row_root=row_root,
        stagea_summary_path=stagea_summary_path,
        matrix_row_path=matrix_row_path,
        run_summary_path=run_summary_path,
        section5_path=section5_path,
        dt_dip_summary_path=dt_dip_summary_path,
        dt_control_summary_path=dt_control_summary_path,
        dt_shift_summary_path=dt_shift_summary_path,
        hook_stream_path=hook_stream_path,
        stagea_summary=stagea_summary,
        matrix_row=matrix_row,
        run_summary=run_summary,
    )


def _resolve_hook_stream_path(
    *,
    hook_stream_raw: str,
    row_root: Path,
    repo_root: Path,
    run_summary_path: Path,
) -> Path:
    raw_path = Path(hook_stream_raw)
    if raw_path.is_absolute():
        resolved = raw_path.resolve()
        if resolved.exists():
            return resolved
        raise FileNotFoundError(
            f"Absolute hook_stream path does not exist: {resolved} (from {run_summary_path})"
        )

    candidates = [
        (row_root / raw_path).resolve(),
        (repo_root / raw_path).resolve(),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    raise FileNotFoundError(
        "Unable to resolve hook_stream path "
        f"'{hook_stream_raw}' from {run_summary_path}; checked: "
        + ", ".join(str(path) for path in candidates)
    )


def _cell_name(cell_id: str) -> str:
    return "cell1" if cell_id == "cell1" else "cell4"


def _build_cell_routeb_report(
    *,
    cell_id: str,
    routeb_payload: dict[str, Any],
    out_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    key = _cell_name(cell_id)
    pair_rows = [
        row
        for row in routeb_payload.get("pair_evaluations", [])
        if isinstance(row, dict) and str(row.get("cell") or "").lower() == key.replace("cell", "cell-")
    ]
    findings = routeb_payload.get("key_findings") or {}
    payload = {
        "schema_id": "p21e_i5_routeb_evaluability_cell_report_v1",
        "policy_id": "p21e_i5_stageb_packet_policy_v1",
        "generated_at_utc": _now_utc(),
        "cell_id": cell_id,
        "source_routeb_report": _rel(Path(routeb_payload["_source_path"]), repo_root),
        "routeb_informative": bool(findings.get(f"{key}_routeb_informative")),
        "dip_window_hit": bool(findings.get(f"{key}_dip_window_hit")),
        "control_non_dip": bool(findings.get(f"{key}_control_non_dip")),
        "shift_non_dip": bool(findings.get(f"{key}_shift_non_dip")),
        "timeshift_falsification_pass_global": bool(findings.get("timeshift_falsification_pass")),
        "pair_rows": pair_rows,
        "non_promotion": True,
    }
    _write_json(out_path, payload)
    return payload


def _build_cell_stability_report(
    *,
    cell_id: str,
    stability_payload: dict[str, Any],
    out_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    rows = [
        row
        for row in stability_payload.get("rows", [])
        if isinstance(row, dict) and str(row.get("cell") or "") == cell_id
    ]
    findings = stability_payload.get("key_findings") or {}
    payload = {
        "schema_id": "p21e_i5_routeb_local_window_stability_cell_report_v1",
        "policy_id": "p21e_i5_stageb_packet_policy_v1",
        "generated_at_utc": _now_utc(),
        "cell_id": cell_id,
        "source_window_stability_report": _rel(Path(stability_payload["_source_path"]), repo_root),
        "dip_locally_stable_positive": bool(findings.get(f"{cell_id}_dip_locally_stable_positive")),
        "control_locally_stable_negative": bool(findings.get(f"{cell_id}_control_locally_stable_negative")),
        "shift_locally_stable_negative": bool(findings.get(f"{cell_id}_shift_locally_stable_negative")),
        "routeb_local_window_stability_pass_global": bool(findings.get("routeb_local_window_stability_pass")),
        "rows": rows,
        "non_promotion": True,
    }
    _write_json(out_path, payload)
    return payload


def _build_cell_confidence_report(
    *,
    cell_id: str,
    confidence_payload: dict[str, Any],
    out_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    pair_rows = [
        row
        for row in confidence_payload.get("pair_confidence_rows", [])
        if isinstance(row, dict) and str(row.get("cell") or "") == cell_id
    ]
    labels = sorted({str(row.get("confidence_label") or "") for row in pair_rows if str(row.get("confidence_label") or "")})
    payload = {
        "schema_id": "p21e_i5_dt_confidence_cell_report_v1",
        "policy_id": "p21e_i5_stageb_packet_policy_v1",
        "generated_at_utc": _now_utc(),
        "cell_id": cell_id,
        "source_confidence_report": _rel(Path(confidence_payload["_source_path"]), repo_root),
        "pair_row_count": len(pair_rows),
        "confidence_labels": labels,
        "pair_rows": pair_rows,
        "summary_global": confidence_payload.get("summary"),
        "non_promotion": True,
    }
    _write_json(out_path, payload)
    return payload


def _build_cell_context_report(
    *,
    cell_id: str,
    context_by_cell: dict[str, dict[str, Any]],
    context_summary: dict[str, Any],
    context_inputs: dict[str, str],
    out_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    cell_row = context_by_cell.get(cell_id) or {}
    payload = {
        "schema_id": "p21e_i5_dt_context_cell_report_v1",
        "policy_id": "p21e_i5_stageb_packet_policy_v1",
        "generated_at_utc": _now_utc(),
        "cell_id": cell_id,
        "cell_context": cell_row,
        "context_summary_global": context_summary,
        "context_inputs": {
            key: _rel((repo_root / value).resolve(), repo_root) if value.startswith(str(repo_root)) else value
            for key, value in context_inputs.items()
        },
        "non_promotion": True,
    }
    _write_json(out_path, payload)
    return payload


def _build_cell_meta_coupling_report(
    *,
    cell_id: str,
    cell_row: dict[str, Any],
    other_row: dict[str, Any],
    meta_payload: dict[str, Any],
    out_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    dt = cell_row.get("dt") or {}
    spark = cell_row.get("spark") or {}
    other_dt = other_row.get("dt") or {}
    payload = {
        "schema_id": "p21e_i5_dt_meta_coupling_cell_report_v1",
        "policy_id": "p21e_i5_stageb_dossier_policy_v1",
        "generated_at_utc": _now_utc(),
        "cell_id": cell_id,
        "source_meta_report": _rel(Path(meta_payload["_source_path"]), repo_root),
        "meta_findings": meta_payload.get("meta_findings"),
        "dt_localization": {
            "first_dip_step": dt.get("first_dip_step"),
            "dip_step_delta_vs_baseline": dt.get("dip_step_delta_vs_baseline"),
            "dip_magnitude": dt.get("dip_magnitude"),
            "dip_magnitude_delta_vs_baseline": dt.get("dip_magnitude_delta_vs_baseline"),
        },
        "spark_sensitive_compact": {
            "identity_proxy_band_ratio_mean": spark.get("identity_proxy_band_ratio_mean"),
            "spark_proxy_active_step_fraction": spark.get("spark_proxy_active_step_fraction"),
            "spark_proxy_interface_concentration_mean": spark.get("spark_proxy_interface_concentration_mean"),
        },
        "cross_cell_context": {
            "other_cell_first_dip_step": other_dt.get("first_dip_step"),
            "other_cell_dip_step_delta_vs_baseline": other_dt.get("dip_step_delta_vs_baseline"),
            "cross_cell_dip_step_gap": (
                None
                if (dt.get("first_dip_step") is None or other_dt.get("first_dip_step") is None)
                else int(dt.get("first_dip_step")) - int(other_dt.get("first_dip_step"))
            ),
            "cross_cell_dip_magnitude_gap": (
                None
                if (dt.get("dip_magnitude") is None or other_dt.get("dip_magnitude") is None)
                else float(dt.get("dip_magnitude")) - float(other_dt.get("dip_magnitude"))
            ),
        },
        "non_promotion": True,
    }
    _write_json(out_path, payload)
    return payload


def _classify_cell_status(
    *,
    cell_id: str,
    stagea_summary: dict[str, Any],
    routeb_cell: dict[str, Any],
    stability_cell: dict[str, Any],
    section6_payload: dict[str, Any],
) -> tuple[str, list[str]]:
    reasons: list[str] = []
    checks = stagea_summary.get("stagea_checks") or {}
    semantic_ok = bool(
        checks.get("hook_source_authoritative")
        and checks.get("levela_all_pass")
        and checks.get("dip_detected")
        and checks.get("control_negative")
        and checks.get("shift_negative")
    )
    if not semantic_ok:
        reasons.append("semantic_or_config_guard_failed")
    section6_all_pass = bool((section6_payload.get("section11_checks") or {}).get("all_pass"))
    if not section6_all_pass:
        reasons.append("section6_levelb_fail_closed")
    routeb_ok = bool(routeb_cell.get("routeb_informative")) and bool(routeb_cell.get("control_non_dip")) and bool(
        routeb_cell.get("shift_non_dip")
    )
    stability_ok = bool(stability_cell.get("dip_locally_stable_positive")) and bool(
        stability_cell.get("control_locally_stable_negative")
    ) and bool(stability_cell.get("shift_locally_stable_negative"))
    if not routeb_ok:
        reasons.append("routeb_signal_mixed_or_weak")
    if not stability_ok:
        reasons.append("window_stability_mixed_or_weak")

    if not semantic_ok or not section6_all_pass:
        return LABEL_UNSTABLE, reasons
    if routeb_ok and stability_ok:
        return LABEL_STABLE, reasons
    return LABEL_AMBIGUOUS, reasons


def _load_anchor_summaries(repo_root: Path) -> dict[str, dict[str, dict[str, Any]]]:
    out: dict[str, dict[str, dict[str, Any]]] = {}
    for cell_id, window_map in P19_ANCHOR_FALLBACK.items():
        out[cell_id] = {}
        for family, rel_path in window_map.items():
            out[cell_id][family] = _read_json((repo_root / rel_path).resolve())
    return out


def _build_region_comparator_summary(
    *,
    region_id: str,
    cell_rows: dict[str, dict[str, Any]],
    anchor_payloads: dict[str, dict[str, dict[str, Any]]],
    out_json: Path,
    out_md: Path,
    repo_root: Path,
) -> dict[str, Any]:
    cell_records: list[dict[str, Any]] = []
    for cell_id in ("cell1", "cell4"):
        row = cell_rows[cell_id]
        dt = row.get("dt") or {}
        spark = row.get("spark") or {}
        anchor_dip = anchor_payloads[cell_id]["dip"].get("selected_range") or {}
        anchor_control = anchor_payloads[cell_id]["control"].get("selected_range") or {}
        anchor_shift = anchor_payloads[cell_id]["shift"].get("selected_range") or {}
        cell_records.append(
            {
                "cell_id": cell_id,
                "anchor_selection_mode": "closest_available_envelope_family_fallback",
                "anchor_source_family": "v20_r6_dt_collapse_baseline",
                "anchor_sources": {
                    "dip": P19_ANCHOR_FALLBACK[cell_id]["dip"],
                    "control": P19_ANCHOR_FALLBACK[cell_id]["control"],
                    "shift": P19_ANCHOR_FALLBACK[cell_id]["shift"],
                },
                "v21_dt_localization": {
                    "first_dip_step": dt.get("first_dip_step"),
                    "dip_step_delta_vs_baseline": dt.get("dip_step_delta_vs_baseline"),
                },
                "anchor_dt_localization": {
                    "first_dip_step": anchor_dip.get("first_dip_step"),
                },
                "v21_dip_magnitude": dt.get("dip_magnitude"),
                "anchor_dip_magnitude": anchor_dip.get("dt_collapse_ratio_baseline_over_min"),
                "dip_magnitude_delta_vs_anchor": (
                    None
                    if (dt.get("dip_magnitude") is None or anchor_dip.get("dt_collapse_ratio_baseline_over_min") is None)
                    else float(dt.get("dip_magnitude")) - float(anchor_dip.get("dt_collapse_ratio_baseline_over_min"))
                ),
                "compact_spark_sensitive_indicator_if_available": {
                    "identity_proxy_band_ratio_mean": spark.get("identity_proxy_band_ratio_mean"),
                    "spark_proxy_active_step_fraction": spark.get("spark_proxy_active_step_fraction"),
                },
                "anchor_support_family_rollup": {
                    "control_ratio": anchor_control.get("dt_collapse_ratio_baseline_over_min"),
                    "shift_ratio": anchor_shift.get("dt_collapse_ratio_baseline_over_min"),
                    "dip_detected_anchor": bool(anchor_dip.get("first_dip_step") is not None),
                },
            }
        )

    payload = {
        "schema_id": "p21e_i5_p19_bounded_comparator_summary_v1",
        "policy_id": "p21e_i5_p19_bounded_comparator_policy_v1",
        "generated_at_utc": _now_utc(),
        "region_id": region_id,
        "comparator_gate": {
            "required": True,
            "veto_gate_on_healthy_v21_evidence": False,
            "role": "interpretive_support_only",
        },
        "records": cell_records,
        "non_promotion": True,
    }
    _write_json(out_json, payload)
    lines = [
        "# P21E I5 Bounded P19 Comparator Summary",
        "",
        f"- region_id: `{region_id}`",
        "- comparator_role: `interpretive_support_only`",
        "- veto_gate_on_healthy_v21_evidence: `false`",
        "",
        "| cell | v21_first_dip_step | anchor_first_dip_step | v21_dip_magnitude | anchor_dip_magnitude | dip_magnitude_delta_vs_anchor |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for rec in cell_records:
        lines.append(
            "| "
            + f"{rec['cell_id']} | {_fmt_num((rec['v21_dt_localization'] or {}).get('first_dip_step'))} | "
            + f"{_fmt_num((rec['anchor_dt_localization'] or {}).get('first_dip_step'))} | "
            + f"{_fmt_num(rec.get('v21_dip_magnitude'))} | {_fmt_num(rec.get('anchor_dip_magnitude'))} | "
            + f"{_fmt_num(rec.get('dip_magnitude_delta_vs_anchor'))} |"
        )
    _write_text(out_md, "\n".join(lines) + "\n")
    return payload


def _build_region_crosscell_summary(
    *,
    region_id: str,
    cell1_row: dict[str, Any],
    cell4_row: dict[str, Any],
    out_json: Path,
    out_md: Path,
) -> dict[str, Any]:
    c1_dt = cell1_row.get("dt") or {}
    c4_dt = cell4_row.get("dt") or {}
    c1_sp = cell1_row.get("spark") or {}
    c4_sp = cell4_row.get("spark") or {}
    payload = {
        "schema_id": "p21e_i5_crosscell_comparison_summary_v1",
        "policy_id": "p21e_i5_stageb_dossier_policy_v1",
        "generated_at_utc": _now_utc(),
        "region_id": region_id,
        "cell1": {
            "first_dip_step": c1_dt.get("first_dip_step"),
            "dip_step_delta_vs_baseline": c1_dt.get("dip_step_delta_vs_baseline"),
            "dip_magnitude": c1_dt.get("dip_magnitude"),
            "dip_magnitude_delta_vs_baseline": c1_dt.get("dip_magnitude_delta_vs_baseline"),
            "identity_proxy_band_ratio_mean": c1_sp.get("identity_proxy_band_ratio_mean"),
        },
        "cell4": {
            "first_dip_step": c4_dt.get("first_dip_step"),
            "dip_step_delta_vs_baseline": c4_dt.get("dip_step_delta_vs_baseline"),
            "dip_magnitude": c4_dt.get("dip_magnitude"),
            "dip_magnitude_delta_vs_baseline": c4_dt.get("dip_magnitude_delta_vs_baseline"),
            "identity_proxy_band_ratio_mean": c4_sp.get("identity_proxy_band_ratio_mean"),
        },
        "cross_cell": {
            "dip_step_gap_cell1_minus_cell4": (
                None
                if (c1_dt.get("first_dip_step") is None or c4_dt.get("first_dip_step") is None)
                else int(c1_dt.get("first_dip_step")) - int(c4_dt.get("first_dip_step"))
            ),
            "dip_magnitude_gap_cell1_minus_cell4": (
                None
                if (c1_dt.get("dip_magnitude") is None or c4_dt.get("dip_magnitude") is None)
                else float(c1_dt.get("dip_magnitude")) - float(c4_dt.get("dip_magnitude"))
            ),
            "timing_pattern": "cell1_timing_sensitive_cell4_timing_stable"
            if (c1_dt.get("dip_step_delta_vs_baseline") not in (None, 0) and c4_dt.get("dip_step_delta_vs_baseline") == 0)
            else "mixed_or_flat",
        },
        "non_promotion": True,
    }
    _write_json(out_json, payload)
    _write_text(
        out_md,
        "\n".join(
            [
                "# P21E I5 Cross-Cell Comparison Summary",
                "",
                f"- region_id: `{region_id}`",
                f"- dip_step_gap_cell1_minus_cell4: `{_fmt_num((payload['cross_cell'] or {}).get('dip_step_gap_cell1_minus_cell4'))}`",
                f"- dip_magnitude_gap_cell1_minus_cell4: `{_fmt_num((payload['cross_cell'] or {}).get('dip_magnitude_gap_cell1_minus_cell4'))}`",
                f"- timing_pattern: `{(payload['cross_cell'] or {}).get('timing_pattern')}`",
                "",
            ]
        ),
    )
    return payload


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build P21E E-005 Stage-B dossiers for promoted I4 regions.")
    ap.add_argument(
        "--e004-root",
        default="outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1",
        help="Authoritative E-004 root.",
    )
    ap.add_argument(
        "--cell1-root",
        default="outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1",
        help="Authoritative E-002 root.",
    )
    ap.add_argument(
        "--cell4-root",
        default="outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1",
        help="Authoritative E-003 root.",
    )
    ap.add_argument("--out-root", required=True, help="Output root for E-005 artifacts.")
    ap.add_argument(
        "--offsets",
        default="-20,-10,0,10,20",
        help="Comma-separated local-window offsets (steps) for Route-B window stability.",
    )
    ap.add_argument("--bootstrap-resamples", type=int, default=800)
    ap.add_argument("--permutation-resamples", type=int, default=800)
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    e004_root = (repo_root / args.e004_root).resolve()
    cell1_root = (repo_root / args.cell1_root).resolve()
    cell4_root = (repo_root / args.cell4_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    reports_root = out_root / "reports"
    reports_root.mkdir(parents=True, exist_ok=True)

    offsets = [int(x.strip()) for x in args.offsets.split(",") if x.strip()]
    if 0 not in offsets:
        raise ValueError("offsets must include 0 for baseline window traces")

    promotion_payload = _read_json(e004_root / "reports" / "p21e_i4_promotion_set_v1.json")
    promoted_region_ids = list(promotion_payload.get("promoted_region_ids") or [])
    if not promoted_region_ids:
        raise ValueError("No promoted regions found in E-004 promotion set")

    e004_region_matrix = _read_json(e004_root / "reports" / "p21e_i4_crosscell_region_matrix_v1.json")
    e004_region_by_id = {
        str(row.get("region_id")): row for row in (e004_region_matrix.get("rows") or []) if isinstance(row, dict)
    }
    e004_run_matrix = _read_json(e004_root / "reports" / "p21e_i4_crosscell_run_matrix_v1.json")
    e004_run_by_row_id = {
        str(row.get("row_id")): row for row in (e004_run_matrix.get("rows") or []) if isinstance(row, dict)
    }
    cell1_matrix = _read_json(cell1_root / "reports" / "p21e_i2_cell1_grid_matrix_v1.json")
    cell4_matrix = _read_json(cell4_root / "reports" / "p21e_i3_cell4_grid_matrix_v1.json")
    cell1_matrix_by_row_id = {str(r.get("row_id")): r for r in (cell1_matrix.get("rows") or []) if isinstance(r, dict)}
    cell4_matrix_by_row_id = {str(r.get("row_id")): r for r in (cell4_matrix.get("rows") or []) if isinstance(r, dict)}

    s89_path = (repo_root / LEGACY_S89_HYPOTHESIS).resolve()
    s93e_path = (repo_root / LEGACY_S93E_HYPOTHESIS).resolve()
    s89_payload = _read_json(s89_path)
    s93e_payload = _read_json(s93e_path)
    anchor_payloads = _load_anchor_summaries(repo_root)

    status_rows: list[dict[str, Any]] = []
    dossier_index_rows: list[dict[str, Any]] = []
    region_manifest_paths: list[Path] = []
    cell_manifest_paths: list[Path] = []
    region_dossier_paths: list[Path] = []

    for region_id in promoted_region_ids:
        fs, tb = _parse_region_id(region_id)
        region_root = out_root / region_id
        region_reports = region_root / "reports"
        region_reports.mkdir(parents=True, exist_ok=True)

        cell_rows_input: dict[str, CellPacketInput] = {}
        for cell_id, src_root in (("cell1", cell1_root), ("cell4", cell4_root)):
            row_id = f"{cell_id}-{region_id}"
            cell_rows_input[cell_id] = _collect_cell_packet_input(
                repo_root=repo_root,
                source_root=src_root,
                cell_id=cell_id,
                row_id=row_id,
            )

        window_summary_paths: list[Path] = []
        central_window_paths: dict[str, dict[str, Path]] = {k: {} for k in ("cell1", "cell4")}
        for cell_id in ("cell1", "cell4"):
            cell_pkt = cell_rows_input[cell_id]
            for family in ("dip", "control", "shift"):
                base_s0, base_s1 = CELL_WINDOWS[cell_id][family]
                for offset in offsets:
                    s0 = base_s0 + offset
                    s1 = base_s1 + offset
                    out_dir = (
                        region_root
                        / "window_summaries"
                        / f"v21-gic-dt-collapse-r6-{cell_id}-{family}-{s0}-{s1}-e005-{region_id}"
                    )
                    _run(
                        [
                            str(repo_root / "venv/bin/python"),
                            "experiments/scripts/v20_dt_collapse_lens.py",
                            "analyze-range",
                            "--hook-stream",
                            _rel(cell_pkt.hook_stream_path, repo_root),
                            "--s0",
                            str(s0),
                            "--s1",
                            str(s1),
                            "--out-dir",
                            _rel(out_dir, repo_root),
                        ],
                        cwd=repo_root,
                    )
                    summary_path = out_dir / "reports" / "dt_collapse_summary_v1.json"
                    window_summary_paths.append(summary_path)
                    if offset == 0:
                        central_window_paths[cell_id][family] = summary_path

        routeb_eval_root = region_root / "routeb_evaluability"
        _run(
            [
                str(repo_root / "venv/bin/python"),
                "experiments/scripts/v21_dt_collapse_routeb_evaluability.py",
                "build-report",
                "--cell1-dip-summary",
                _rel(central_window_paths["cell1"]["dip"], repo_root),
                "--cell1-control-summary",
                _rel(central_window_paths["cell1"]["control"], repo_root),
                "--cell1-shift-summary",
                _rel(central_window_paths["cell1"]["shift"], repo_root),
                "--cell4-dip-summary",
                _rel(central_window_paths["cell4"]["dip"], repo_root),
                "--cell4-control-summary",
                _rel(central_window_paths["cell4"]["control"], repo_root),
                "--cell4-shift-summary",
                _rel(central_window_paths["cell4"]["shift"], repo_root),
                "--routeb-policy-id",
                "p21e_i5_stageb_packet_policy_v1",
                "--out-dir",
                _rel(routeb_eval_root, repo_root),
            ],
            cwd=repo_root,
        )
        routeb_payload = _read_json(routeb_eval_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.json")
        routeb_payload["_source_path"] = str((routeb_eval_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.json").resolve())

        routeb_stability_root = region_root / "routeb_window_stability"
        cmd = [
            str(repo_root / "venv/bin/python"),
            "experiments/scripts/v21_dt_collapse_routeb_window_stability.py",
            "build-report",
        ]
        for summary_path in window_summary_paths:
            cmd.extend(["--summary", _rel(summary_path, repo_root)])
        for offset in offsets:
            cmd.extend(["--expected-offset", str(offset)])
        cmd.extend(
            [
                "--window-stability-policy-id",
                "p21e_i5_stageb_packet_policy_v1",
                "--out-dir",
                _rel(routeb_stability_root, repo_root),
            ]
        )
        _run(cmd, cwd=repo_root)
        stability_payload = _read_json(routeb_stability_root / "reports" / "dt_collapse_routeb_window_stability_v1.json")
        stability_payload["_source_path"] = str((routeb_stability_root / "reports" / "dt_collapse_routeb_window_stability_v1.json").resolve())

        confidence_root = region_root / "dt_confidence"
        _run(
            [
                str(repo_root / "venv/bin/python"),
                "experiments/scripts/v20_dt_collapse_confidence_layer.py",
                "build-report",
                "--routeb-evaluability-report",
                _rel(routeb_eval_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.json", repo_root),
                "--routeb-window-stability-report",
                _rel(routeb_stability_root / "reports" / "dt_collapse_routeb_window_stability_v1.json", repo_root),
                "--bootstrap-resamples",
                str(int(args.bootstrap_resamples)),
                "--permutation-resamples",
                str(int(args.permutation_resamples)),
                "--random-seed",
                "20260311",
                "--out-dir",
                _rel(confidence_root, repo_root),
            ],
            cwd=repo_root,
        )
        confidence_payload = _read_json(confidence_root / "reports" / "dt_collapse_confidence_layer_v1.json")
        confidence_payload["_source_path"] = str((confidence_root / "reports" / "dt_collapse_confidence_layer_v1.json").resolve())

        meta_root = region_root / "dt_meta"
        _run(
            [
                str(repo_root / "venv/bin/python"),
                "experiments/scripts/v20_dt_collapse_meta_synthesis.py",
                "build-report",
                "--legacy-s89-hypothesis-report",
                _rel(s89_path, repo_root),
                "--legacy-s93e-hypothesis-report",
                _rel(s93e_path, repo_root),
                "--routeb-evaluability-report",
                _rel(routeb_eval_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.json", repo_root),
                "--routeb-window-stability-report",
                _rel(routeb_stability_root / "reports" / "dt_collapse_routeb_window_stability_v1.json", repo_root),
                "--out-dir",
                _rel(meta_root, repo_root),
            ],
            cwd=repo_root,
        )
        meta_payload = _read_json(meta_root / "reports" / "dt_collapse_meta_synthesis_v1.json")
        meta_payload["_source_path"] = str((meta_root / "reports" / "dt_collapse_meta_synthesis_v1.json").resolve())

        context_by_cell, context_summary, context_inputs = build_context_index(
            meta_synthesis_payload=meta_payload,
            meta_synthesis_path=Path(meta_payload["_source_path"]),
            confidence_layer_payload=confidence_payload,
            confidence_layer_path=Path(confidence_payload["_source_path"]),
            hypothesis_payload=s89_payload,
            hypothesis_path=s89_path,
        )
        _ = s93e_payload  # loaded for source auditing parity in root manifest.

        cell_statuses: dict[str, str] = {}
        cell_status_reasons: dict[str, list[str]] = {}
        cell_compact_summaries: dict[str, dict[str, Any]] = {}

        for cell_id in ("cell1", "cell4"):
            pkt = cell_rows_input[cell_id]
            other_id = "cell4" if cell_id == "cell1" else "cell1"
            cell_root = region_root / cell_id
            cell_reports = cell_root / "reports"
            cell_reports.mkdir(parents=True, exist_ok=True)

            routeb_cell = _build_cell_routeb_report(
                cell_id=cell_id,
                routeb_payload=routeb_payload,
                out_path=cell_reports / "p21e_i5_routeb_evaluability_cell_report_v1.json",
                repo_root=repo_root,
            )
            stability_cell = _build_cell_stability_report(
                cell_id=cell_id,
                stability_payload=stability_payload,
                out_path=cell_reports / "p21e_i5_routeb_local_window_stability_cell_report_v1.json",
                repo_root=repo_root,
            )
            confidence_cell = _build_cell_confidence_report(
                cell_id=cell_id,
                confidence_payload=confidence_payload,
                out_path=cell_reports / "p21e_i5_dt_confidence_cell_report_v1.json",
                repo_root=repo_root,
            )
            context_cell = _build_cell_context_report(
                cell_id=cell_id,
                context_by_cell=context_by_cell,
                context_summary=context_summary,
                context_inputs=context_inputs,
                out_path=cell_reports / "p21e_i5_dt_context_cell_report_v1.json",
                repo_root=repo_root,
            )
            meta_coupling_cell = _build_cell_meta_coupling_report(
                cell_id=cell_id,
                cell_row=pkt.matrix_row,
                other_row=cell_rows_input[other_id].matrix_row,
                meta_payload=meta_payload,
                out_path=cell_reports / "p21e_i5_dt_meta_coupling_cell_report_v1.json",
                repo_root=repo_root,
            )

            section6_root = cell_root / "section6_levelb"
            _run(
                [
                    str(repo_root / "venv/bin/python"),
                    "experiments/scripts/v21_section6_levelb_split_report.py",
                    "build-report",
                    "--routeb-evaluability-report",
                    _rel(routeb_eval_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.json", repo_root),
                    "--routeb-window-stability-report",
                    _rel(routeb_stability_root / "reports" / "dt_collapse_routeb_window_stability_v1.json", repo_root),
                    "--section5-levela-report",
                    _rel(pkt.section5_path, repo_root),
                    "--levelb-config",
                    "experiments/policies/v21/level_b/level_b_split_config_v1.json",
                    "--out-dir",
                    _rel(section6_root, repo_root),
                ],
                cwd=repo_root,
            )
            section6_payload = _read_json(section6_root / "reports" / "v21_section6_levelb_split_report_v1.json")

            status, reasons = _classify_cell_status(
                cell_id=cell_id,
                stagea_summary=pkt.stagea_summary,
                routeb_cell=routeb_cell,
                stability_cell=stability_cell,
                section6_payload=section6_payload,
            )
            cell_statuses[cell_id] = status
            cell_status_reasons[cell_id] = reasons

            compact = {
                "schema_id": "p21e_i5_compact_cell_summary_v1",
                "policy_id": "p21e_i5_stageb_packet_policy_v1",
                "generated_at_utc": _now_utc(),
                "region_id": region_id,
                "cell_id": cell_id,
                "source_row_id": pkt.row_id,
                "source_row_root": _rel(pkt.source_row_root, repo_root),
                "status": status,
                "status_reasons": reasons,
                "dt_localization": {
                    "first_dip_step": (pkt.matrix_row.get("dt") or {}).get("first_dip_step"),
                    "dip_step_delta_vs_baseline": (pkt.matrix_row.get("dt") or {}).get("dip_step_delta_vs_baseline"),
                    "dip_magnitude": (pkt.matrix_row.get("dt") or {}).get("dip_magnitude"),
                    "dip_magnitude_delta_vs_baseline": (pkt.matrix_row.get("dt") or {}).get("dip_magnitude_delta_vs_baseline"),
                },
                "spark_compact": {
                    "identity_proxy_band_ratio_mean": (pkt.matrix_row.get("spark") or {}).get("identity_proxy_band_ratio_mean"),
                    "spark_proxy_active_step_fraction": (pkt.matrix_row.get("spark") or {}).get("spark_proxy_active_step_fraction"),
                    "spark_proxy_interface_concentration_mean": (pkt.matrix_row.get("spark") or {}).get("spark_proxy_interface_concentration_mean"),
                },
                "routeb_informative": routeb_cell.get("routeb_informative"),
                "local_window_stable": bool(
                    stability_cell.get("dip_locally_stable_positive")
                    and stability_cell.get("control_locally_stable_negative")
                    and stability_cell.get("shift_locally_stable_negative")
                ),
                "section6_all_pass": bool((section6_payload.get("section11_checks") or {}).get("all_pass")),
                "non_promotion": True,
            }
            compact_path = cell_reports / "p21e_i5_compact_cell_summary_v1.json"
            _write_json(compact_path, compact)
            cell_compact_summaries[cell_id] = compact

            required = [
                cell_reports / "p21e_i5_routeb_evaluability_cell_report_v1.json",
                cell_reports / "p21e_i5_routeb_local_window_stability_cell_report_v1.json",
                cell_reports / "p21e_i5_dt_context_cell_report_v1.json",
                cell_reports / "p21e_i5_dt_confidence_cell_report_v1.json",
                cell_reports / "p21e_i5_dt_meta_coupling_cell_report_v1.json",
                section6_root / "reports" / "v21_section6_levelb_split_report_v1.json",
                compact_path,
            ]
            missing = [str(p) for p in required if not p.exists()]
            manifest = {
                "schema_id": "p21e_stageb_packet_manifest_v1",
                "manifest_version_id": "p21e_stageb_packet_manifest_v1",
                "policy_id": "p21e_i5_stageb_packet_policy_v1",
                "generated_at_utc": _now_utc(),
                "region_id": region_id,
                "cell_id": cell_id,
                "source_row_id": pkt.row_id,
                "source_row_root": _rel(pkt.source_row_root, repo_root),
                "required_artifacts": [_rel(p, repo_root) for p in required],
                "missing_artifacts": sorted(missing),
                "all_required_artifacts_present": len(missing) == 0,
                "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in required if p.exists()},
                "status": status,
                "status_reasons": reasons,
                "scope": {"lane": "explore_only", "non_promotion": True},
            }
            manifest["manifest_hash_sha256"] = _canonical_hash(manifest)
            packet_manifest_path = cell_root / "p21e_stageb_packet_manifest_v1.json"
            _write_json(packet_manifest_path, manifest)
            cell_manifest_paths.append(packet_manifest_path)

        c1_status = cell_statuses["cell1"]
        c4_status = cell_statuses["cell4"]
        if LABEL_UNSTABLE in (c1_status, c4_status):
            region_status = LABEL_UNSTABLE
        elif LABEL_AMBIGUOUS in (c1_status, c4_status):
            region_status = LABEL_AMBIGUOUS
        else:
            region_status = LABEL_STABLE

        crosscell_payload = _build_region_crosscell_summary(
            region_id=region_id,
            cell1_row=cell_rows_input["cell1"].matrix_row,
            cell4_row=cell_rows_input["cell4"].matrix_row,
            out_json=region_reports / "p21e_i5_crosscell_comparison_summary_v1.json",
            out_md=region_reports / "p21e_i5_crosscell_comparison_summary_v1.md",
        )
        comparator_payload = _build_region_comparator_summary(
            region_id=region_id,
            cell_rows={"cell1": cell_rows_input["cell1"].matrix_row, "cell4": cell_rows_input["cell4"].matrix_row},
            anchor_payloads=anchor_payloads,
            out_json=region_reports / "p21e_i5_p19_bounded_comparator_summary_v1.json",
            out_md=region_reports / "p21e_i5_p19_bounded_comparator_summary_v1.md",
            repo_root=repo_root,
        )

        region_matrix_row = e004_region_by_id.get(region_id) or {}
        carryover = {
            "schema_id": "p21e_i5_promotion_carryover_record_v1",
            "policy_id": "p21e_i5_stageb_dossier_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "e004_source_root": _rel(e004_root, repo_root),
            "e004_promotion_policy_id": promotion_payload.get("policy_id"),
            "e004_region_label": region_matrix_row.get("region_label"),
            "e004_promotion_eligible": region_matrix_row.get("promotion_eligible"),
            "e004_selection_rule": promotion_payload.get("selection_rule"),
            "non_promotion": True,
        }
        _write_json(region_reports / "p21e_i5_promotion_carryover_record_v1.json", carryover)

        status_summary = {
            "schema_id": "p21e_i5_stageb_status_summary_v1",
            "policy_id": "p21e_i5_unstable_ambiguous_split_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "cell_statuses": {
                "cell1": {"status": c1_status, "reasons": cell_status_reasons["cell1"]},
                "cell4": {"status": c4_status, "reasons": cell_status_reasons["cell4"]},
            },
            "region_status": region_status,
            "definitions": {
                "stable": "complete and semantically coherent",
                "ambiguous": "complete but mixed/insufficient evidence",
                "unstable": "incomplete, drifted, or failed key checks",
            },
            "single_run_note": (
                "E-005 does not certify replay robustness; rerun certification is deferred to I6."
            ),
            "non_promotion": True,
        }
        _write_json(region_reports / "p21e_i5_stageb_status_summary_v1.json", status_summary)
        _write_text(
            region_reports / "p21e_i5_stageb_status_summary_v1.md",
            "\n".join(
                [
                    "# P21E I5 Stage-B Status Summary",
                    "",
                    f"- region_id: `{region_id}`",
                    f"- cell1_status: `{c1_status}`",
                    f"- cell4_status: `{c4_status}`",
                    f"- region_status: `{region_status}`",
                    "",
                ]
            ),
        )

        dossier = {
            "schema_id": "p21e_i5_region_dossier_v1",
            "policy_id": "p21e_i5_stageb_dossier_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "force_scale": fs,
            "spark_threshold_base": tb,
            "status": region_status,
            "cell_compact_summaries": {
                "cell1": cell_compact_summaries["cell1"],
                "cell4": cell_compact_summaries["cell4"],
            },
            "crosscell_summary_path": _rel(region_reports / "p21e_i5_crosscell_comparison_summary_v1.json", repo_root),
            "comparator_summary_path": _rel(region_reports / "p21e_i5_p19_bounded_comparator_summary_v1.json", repo_root),
            "status_summary_path": _rel(region_reports / "p21e_i5_stageb_status_summary_v1.json", repo_root),
            "promotion_carryover_path": _rel(region_reports / "p21e_i5_promotion_carryover_record_v1.json", repo_root),
            "single_run_policy": {
                "determinism_certified_in_e005": False,
                "rerun_certification_deferred_to_i6": True,
            },
            "non_promotion": True,
        }
        dossier_json = region_reports / "p21e_i5_region_dossier_v1.json"
        dossier_md = region_reports / "p21e_i5_region_dossier_v1.md"
        _write_json(dossier_json, dossier)
        _write_text(
            dossier_md,
            "\n".join(
                [
                    "# P21E I5 Region Dossier",
                    "",
                    f"- region_id: `{region_id}`",
                    f"- force_scale: `{_fmt_num(fs)}`",
                    f"- spark_threshold_base: `{_fmt_num(tb)}`",
                    f"- status: `{region_status}`",
                    f"- cell1_status: `{c1_status}`",
                    f"- cell4_status: `{c4_status}`",
                    "",
                    "## Scope Guard",
                    "- Explore-only Stage-B packet assessment.",
                    "- P19 comparator is interpretive support, not a veto gate.",
                    "- Replay robustness is deferred to I6.",
                    "",
                ]
            ),
        )
        region_dossier_paths.append(dossier_json)

        region_required = [
            region_reports / "p21e_i5_region_dossier_v1.json",
            region_reports / "p21e_i5_region_dossier_v1.md",
            region_reports / "p21e_i5_crosscell_comparison_summary_v1.json",
            region_reports / "p21e_i5_p19_bounded_comparator_summary_v1.json",
            region_reports / "p21e_i5_stageb_status_summary_v1.json",
            region_reports / "p21e_i5_promotion_carryover_record_v1.json",
            region_root / "cell1" / "p21e_stageb_packet_manifest_v1.json",
            region_root / "cell4" / "p21e_stageb_packet_manifest_v1.json",
        ]
        region_missing = [str(p) for p in region_required if not p.exists()]
        region_manifest = {
            "schema_id": "p21e_region_manifest_v1",
            "manifest_version_id": "p21e_region_manifest_v1",
            "policy_id": "p21e_i5_stageb_dossier_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "region_root": _rel(region_root, repo_root),
            "required_artifacts": [_rel(p, repo_root) for p in region_required],
            "missing_artifacts": sorted(region_missing),
            "all_required_artifacts_present": len(region_missing) == 0,
            "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in region_required if p.exists()},
            "region_status": region_status,
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        region_manifest["manifest_hash_sha256"] = _canonical_hash(region_manifest)
        region_manifest_path = region_root / "p21e_region_manifest_v1.json"
        _write_json(region_manifest_path, region_manifest)
        region_manifest_paths.append(region_manifest_path)

        status_rows.append(
            {
                "region_id": region_id,
                "force_scale": fs,
                "spark_threshold_base": tb,
                "cell1_status": c1_status,
                "cell4_status": c4_status,
                "region_status": region_status,
                "e004_region_label": region_matrix_row.get("region_label"),
                "e004_promotion_eligible": region_matrix_row.get("promotion_eligible"),
            }
        )
        dossier_index_rows.append(
            {
                "region_id": region_id,
                "region_status": region_status,
                "region_dossier_json": _rel(dossier_json, repo_root),
                "region_status_summary_json": _rel(region_reports / "p21e_i5_stageb_status_summary_v1.json", repo_root),
                "region_comparator_summary_json": _rel(
                    region_reports / "p21e_i5_p19_bounded_comparator_summary_v1.json", repo_root
                ),
            }
        )

    status_rows.sort(key=lambda r: (r["force_scale"], r["spark_threshold_base"]))
    dossier_index_rows.sort(key=lambda r: r["region_id"])

    status_table_payload = {
        "schema_id": "p21e_i5_stageb_status_table_v1",
        "policy_id": "p21e_i5_unstable_ambiguous_split_policy_v1",
        "generated_at_utc": _now_utc(),
        "row_count": len(status_rows),
        "status_counts": {
            LABEL_STABLE: sum(1 for r in status_rows if r["region_status"] == LABEL_STABLE),
            LABEL_AMBIGUOUS: sum(1 for r in status_rows if r["region_status"] == LABEL_AMBIGUOUS),
            LABEL_UNSTABLE: sum(1 for r in status_rows if r["region_status"] == LABEL_UNSTABLE),
        },
        "rows": status_rows,
    }
    _write_json(reports_root / "p21e_i5_stageb_status_table_v1.json", status_table_payload)
    _write_csv(reports_root / "p21e_i5_stageb_status_table_v1.csv", status_rows)
    _write_text(
        reports_root / "p21e_i5_stageb_status_table_v1.md",
        "\n".join(
            [
                "# P21E I5 Stage-B Status Table",
                "",
                f"- row_count: `{len(status_rows)}`",
                f"- stable: `{status_table_payload['status_counts'][LABEL_STABLE]}`",
                f"- ambiguous: `{status_table_payload['status_counts'][LABEL_AMBIGUOUS]}`",
                f"- unstable: `{status_table_payload['status_counts'][LABEL_UNSTABLE]}`",
                "",
                "| region_id | force_scale | threshold_base | cell1_status | cell4_status | region_status |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
            + [
                f"| {r['region_id']} | {_fmt_num(r['force_scale'])} | {_fmt_num(r['spark_threshold_base'])} | "
                f"{r['cell1_status']} | {r['cell4_status']} | {r['region_status']} |"
                for r in status_rows
            ]
            + [""]
        ),
    )

    dossier_index_payload = {
        "schema_id": "p21e_i5_dossier_index_v1",
        "policy_id": "p21e_i5_stageb_dossier_policy_v1",
        "generated_at_utc": _now_utc(),
        "row_count": len(dossier_index_rows),
        "rows": dossier_index_rows,
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    _write_json(reports_root / "p21e_i5_dossier_index_v1.json", dossier_index_payload)
    _write_text(
        reports_root / "p21e_i5_dossier_index_v1.md",
        "\n".join(
            ["# P21E I5 Dossier Index", "", f"- row_count: `{len(dossier_index_rows)}`", ""]
            + [f"- `{row['region_id']}` -> `{row['region_dossier_json']}`" for row in dossier_index_rows]
            + [""]
        ),
    )

    completeness_rows = []
    for region_manifest_path in region_manifest_paths:
        payload = _read_json(region_manifest_path)
        completeness_rows.append(
            {
                "region_id": payload.get("region_id"),
                "all_required_artifacts_present": bool(payload.get("all_required_artifacts_present")),
                "missing_artifact_count": len(payload.get("missing_artifacts") or []),
            }
        )
    for cell_manifest_path in cell_manifest_paths:
        payload = _read_json(cell_manifest_path)
        completeness_rows.append(
            {
                "region_id": payload.get("region_id"),
                "cell_id": payload.get("cell_id"),
                "all_required_artifacts_present": bool(payload.get("all_required_artifacts_present")),
                "missing_artifact_count": len(payload.get("missing_artifacts") or []),
            }
        )
    all_pass = all(bool(r.get("all_required_artifacts_present")) for r in completeness_rows)
    completeness_payload = {
        "schema_id": "p21e_i5_packet_completeness_report_v1",
        "policy_id": "p21e_i5_stageb_packet_policy_v1",
        "generated_at_utc": _now_utc(),
        "all_pass": all_pass,
        "region_count_expected": len(promoted_region_ids),
        "region_count_observed": len(region_manifest_paths),
        "cell_packet_count_expected": len(promoted_region_ids) * 2,
        "cell_packet_count_observed": len(cell_manifest_paths),
        "rows": completeness_rows,
    }
    _write_json(reports_root / "p21e_i5_packet_completeness_report_v1.json", completeness_payload)
    _write_text(
        reports_root / "p21e_i5_packet_completeness_report_v1.md",
        "\n".join(
            [
                "# P21E I5 Packet Completeness Report",
                "",
                f"- all_pass: `{all_pass}`",
                f"- region_count_expected: `{len(promoted_region_ids)}`",
                f"- region_count_observed: `{len(region_manifest_paths)}`",
                f"- cell_packet_count_expected: `{len(promoted_region_ids) * 2}`",
                f"- cell_packet_count_observed: `{len(cell_manifest_paths)}`",
                "",
            ]
        ),
    )

    declared_root_artifacts = [
        reports_root / "p21e_i5_packet_completeness_report_v1.json",
        reports_root / "p21e_i5_packet_completeness_report_v1.md",
        reports_root / "p21e_i5_stageb_status_table_v1.json",
        reports_root / "p21e_i5_stageb_status_table_v1.csv",
        reports_root / "p21e_i5_stageb_status_table_v1.md",
        reports_root / "p21e_i5_dossier_index_v1.json",
        reports_root / "p21e_i5_dossier_index_v1.md",
    ] + region_manifest_paths + cell_manifest_paths + region_dossier_paths

    root_manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "experiment_id": "E-005",
        "iteration_context": ["I5"],
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "non_promotion": True,
        },
        "output_root": _rel(out_root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            _rel(e004_root / "reports" / "p21e_i4_promotion_set_v1.json", repo_root),
            _rel(e004_root / "reports" / "p21e_i4_crosscell_region_matrix_v1.json", repo_root),
            _rel(cell1_root / "reports" / "p21e_i2_cell1_grid_matrix_v1.json", repo_root),
            _rel(cell4_root / "reports" / "p21e_i3_cell4_grid_matrix_v1.json", repo_root),
            _rel(s89_path, repo_root),
            _rel(s93e_path, repo_root),
            _rel(Path(__file__).resolve(), repo_root),
            "experiments/policies/v21/level_b/level_b_split_config_v1.json",
            "experiments/papers/21F-PhenomenologyExperiments-Log.md",
        ],
        "declared_artifacts": [_rel(p, repo_root) for p in declared_root_artifacts],
        "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in declared_root_artifacts if p.exists()},
        "hash_meta": {
            "hash_alg": "sha256",
            "hash_canonicalization": "raw_bytes_for_files",
            "manifest_hash_canonicalization": "canonical_json_sorted_keys_without_manifest_hash_field",
        },
    }
    root_manifest["manifest_hash_sha256"] = _canonical_hash(root_manifest)
    _write_json(out_root / "p21e_root_manifest_v1.json", root_manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "region_count": len(promoted_region_ids),
                "cell_packet_count": len(cell_manifest_paths),
                "status_counts": status_table_payload["status_counts"],
                "all_artifacts_complete": all_pass,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
