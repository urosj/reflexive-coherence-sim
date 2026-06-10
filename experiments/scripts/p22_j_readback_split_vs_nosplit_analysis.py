#!/usr/bin/env python3
"""Analyze split-disabled vs split-enabled readback behavior on existing J roots (S141 + S136)."""

from __future__ import annotations

import argparse
import json
import math
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_S141_SUMMARY = (
    ROOT
    / "outputs"
    / "p22"
    / "S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2"
    / "reports"
    / "p22_j7_conservation_observer_closure_summary_v1.json"
)
DEFAULT_S136_SUMMARY = (
    ROOT
    / "outputs"
    / "p22"
    / "S136-e076-i17-appendixje-j3-video-cell1-initfield-homeostat-off-adapt50-2026-03-23-r1"
    / "reports"
    / "p22_j3_video_run_summary_v1.json"
)
DEFAULT_OUT_ROOT = (
    ROOT
    / "outputs"
    / "p22"
    / "S149-e082-i17-appendixje-readback-split-vs-nosplit-analysis-2026-03-24-r1"
)

SUMMARY_SCHEMA_ID = "p22_j_readback_split_vs_nosplit_analysis_summary_v1"
MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
POLICY_ID = "p22_j_readback_split_vs_nosplit_analysis_policy_v1"
STAGE_CORE = "post_core_pre_closure"
STAGE_FLUX = "post_divergence"
STAGE_KRAW = "post_K_raw"
TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")


@dataclass(frozen=True)
class PairCfg:
    label: str
    prepare_telemetry: Path
    execute_telemetry: Path


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _rel(path: Path) -> str:
    p = path.resolve()
    try:
        return str(p.relative_to(ROOT).as_posix())
    except ValueError:
        return str(p)


def _sha256(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _telemetry_from_prepare_log(log_path: Path) -> Path:
    txt = log_path.read_text(encoding="utf-8", errors="replace")
    m = TELEMETRY_RE.search(txt)
    if not m:
        raise ValueError(f"Missing telemetry marker in log: {log_path}")
    p = Path(m.group("path"))
    if not p.is_absolute():
        p = (ROOT / p).resolve()
    return p


def _read_stage_rows(path: Path, stage_name: str) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as f:
        for raw in f:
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


def _first_split_and_activation(core_rows: dict[int, dict[str, Any]]) -> tuple[int | None, int | None]:
    split_step: int | None = None
    activation_step: int | None = None
    for step in sorted(core_rows.keys()):
        row = core_rows[step]
        if split_step is None and str(row.get("appendix_c_split_status") or "none") == "split_executed":
            split_step = int(step)
        if activation_step is None:
            if bool(row.get("appendix_c_split_feedback_active")) or bool(
                row.get("appendix_c_split_feedback_core_coupling_applied")
            ):
                activation_step = int(step)
        if split_step is not None and activation_step is not None:
            break
    return split_step, activation_step


def _c_vec(row: dict[str, Any]) -> list[float]:
    return [
        float(row.get("p2r_C") or 0.0),
        float(row.get("Rg_C") or 0.0),
        float(row.get("C_rms") or 0.0),
        float(row.get("C_max") or 0.0),
    ]


def _l2_rel(a: list[float], b: list[float], eps: float = 1e-12) -> float:
    num = math.sqrt(sum((x - y) * (x - y) for x, y in zip(a, b)))
    den = max(math.sqrt(sum(y * y for y in b)), eps)
    return float(num / den)


def _stats(vals: list[float]) -> dict[str, float]:
    if not vals:
        return {"count": 0.0, "mean": 0.0, "max": 0.0}
    return {
        "count": float(len(vals)),
        "mean": float(sum(vals) / len(vals)),
        "max": float(max(vals)),
    }


def _window_compare(
    *,
    prep_core: dict[int, dict[str, Any]],
    exec_core: dict[int, dict[str, Any]],
    prep_flux: dict[int, dict[str, Any]],
    exec_flux: dict[int, dict[str, Any]],
    prep_kraw: dict[int, dict[str, Any]],
    exec_kraw: dict[int, dict[str, Any]],
    step_filter,
) -> dict[str, Any]:
    core_steps = sorted([s for s in set(prep_core) & set(exec_core) if step_filter(s)])
    flux_steps = sorted([s for s in set(prep_flux) & set(exec_flux) if step_filter(s)])
    kraw_steps = sorted([s for s in set(prep_kraw) & set(exec_kraw) if step_filter(s)])

    c_rel = [_l2_rel(_c_vec(exec_core[s]), _c_vec(prep_core[s])) for s in core_steps]
    dt_abs = [
        abs(float(exec_core[s].get("dt") or 0.0) - float(prep_core[s].get("dt") or 0.0))
        for s in core_steps
    ]
    flux_rel = [
        _l2_rel(
            [float(exec_flux[s].get("dCdt_flux_rms") or 0.0)],
            [float(prep_flux[s].get("dCdt_flux_rms") or 0.0)],
        )
        for s in flux_steps
    ]
    rb_norm_abs = [
        abs(
            float(exec_kraw[s].get("rb_term_metric_update_norm") or 0.0)
            - float(prep_kraw[s].get("rb_term_metric_update_norm") or 0.0)
        )
        for s in kraw_steps
    ]
    rb_vs_grad_abs = [
        abs(float(exec_kraw[s].get("rb_vs_grad") or 0.0) - float(prep_kraw[s].get("rb_vs_grad") or 0.0))
        for s in kraw_steps
    ]

    prep_rb_norm = [float(prep_kraw[s].get("rb_term_metric_update_norm") or 0.0) for s in kraw_steps]
    exec_rb_norm = [float(exec_kraw[s].get("rb_term_metric_update_norm") or 0.0) for s in kraw_steps]
    prep_rb_ratio = [float(prep_kraw[s].get("rb_vs_grad") or 0.0) for s in kraw_steps]
    exec_rb_ratio = [float(exec_kraw[s].get("rb_vs_grad") or 0.0) for s in kraw_steps]

    return {
        "c_field_rel_l2": _stats(c_rel),
        "dt_abs": _stats(dt_abs),
        "flux_rel_l2": _stats(flux_rel),
        "readback_metric_update_norm_abs": _stats(rb_norm_abs),
        "readback_vs_grad_abs": _stats(rb_vs_grad_abs),
        "prepare_readback_metric_update_norm": _stats(prep_rb_norm),
        "execute_readback_metric_update_norm": _stats(exec_rb_norm),
        "prepare_readback_vs_grad": _stats(prep_rb_ratio),
        "execute_readback_vs_grad": _stats(exec_rb_ratio),
    }


def _analyze_pair(pair: PairCfg) -> dict[str, Any]:
    prep_core = _read_stage_rows(pair.prepare_telemetry, STAGE_CORE)
    exec_core = _read_stage_rows(pair.execute_telemetry, STAGE_CORE)
    prep_flux = _read_stage_rows(pair.prepare_telemetry, STAGE_FLUX)
    exec_flux = _read_stage_rows(pair.execute_telemetry, STAGE_FLUX)
    prep_kraw = _read_stage_rows(pair.prepare_telemetry, STAGE_KRAW)
    exec_kraw = _read_stage_rows(pair.execute_telemetry, STAGE_KRAW)

    split_step, activation_step = _first_split_and_activation(exec_core)
    if activation_step is None:
        raise ValueError(f"{pair.label}: execute telemetry has no feedback activation step")

    pre = _window_compare(
        prep_core=prep_core,
        exec_core=exec_core,
        prep_flux=prep_flux,
        exec_flux=exec_flux,
        prep_kraw=prep_kraw,
        exec_kraw=exec_kraw,
        step_filter=lambda s: s < int(activation_step),
    )
    post = _window_compare(
        prep_core=prep_core,
        exec_core=exec_core,
        prep_flux=prep_flux,
        exec_flux=exec_flux,
        prep_kraw=prep_kraw,
        exec_kraw=exec_kraw,
        step_filter=lambda s: s >= int(activation_step),
    )

    pre_rb = float(pre["readback_metric_update_norm_abs"]["mean"])
    post_rb = float(post["readback_metric_update_norm_abs"]["mean"])
    pre_div = float(pre["c_field_rel_l2"]["mean"])
    post_div = float(post["c_field_rel_l2"]["mean"])
    eps = 1e-12

    return {
        "label": pair.label,
        "prepare_telemetry": _rel(pair.prepare_telemetry),
        "execute_telemetry": _rel(pair.execute_telemetry),
        "split_step_execute": split_step,
        "activation_step_execute": activation_step,
        "windows": {
            "pre_activation": pre,
            "post_activation": post,
        },
        "summary_ratios": {
            "post_vs_pre_readback_metric_update_norm_abs_mean": float(post_rb / max(pre_rb, eps)),
            "post_vs_pre_c_field_rel_l2_mean": float(post_div / max(pre_div, eps)),
        },
    }


def _pairs_from_s141(summary_path: Path) -> list[PairCfg]:
    data = _load_json(summary_path)
    cases = data.get("cases") or []
    by_name = {str(c.get("name") or ""): c for c in cases if isinstance(c, dict)}
    out: list[PairCfg] = []
    out.append(
        PairCfg(
            label="s141_cell1",
            prepare_telemetry=Path(by_name["prepare_cell1_700"]["telemetry_path"]).resolve(),
            execute_telemetry=Path(by_name["execute_cell1_r1_700"]["telemetry_path"]).resolve(),
        )
    )
    out.append(
        PairCfg(
            label="s141_cell4",
            prepare_telemetry=Path(by_name["prepare_cell4_700"]["telemetry_path"]).resolve(),
            execute_telemetry=Path(by_name["execute_cell4_r1_700"]["telemetry_path"]).resolve(),
        )
    )
    return out


def _pair_from_s136(summary_path: Path) -> PairCfg:
    data = _load_json(summary_path)
    root = Path(str(data.get("root") or "")).resolve()
    prep_log = root / "prepare" / "run.log"
    prep_tel = _telemetry_from_prepare_log(prep_log)
    exec_tel = Path(str(data.get("execute_r1", {}).get("telemetry_path") or ""))
    if not exec_tel.is_absolute():
        exec_tel = (ROOT / exec_tel).resolve()
    return PairCfg(label="s136_cell1", prepare_telemetry=prep_tel, execute_telemetry=exec_tel)


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Compare readback behavior split-disabled vs split-enabled on S141/S136.")
    ap.add_argument("--s141-summary", type=str, default=str(DEFAULT_S141_SUMMARY))
    ap.add_argument("--s136-summary", type=str, default=str(DEFAULT_S136_SUMMARY))
    ap.add_argument("--out-root", type=str, default=str(DEFAULT_OUT_ROOT))
    return ap.parse_args()


def main() -> int:
    args = _parse_args()
    s141_summary = Path(args.s141_summary).resolve()
    s136_summary = Path(args.s136_summary).resolve()
    out_root = Path(args.out_root).resolve()
    reports_dir = out_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    pairs = []
    pairs.extend(_pairs_from_s141(s141_summary))
    pairs.append(_pair_from_s136(s136_summary))
    results = [_analyze_pair(p) for p in pairs]

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "inputs": {
            "s141_summary": _rel(s141_summary),
            "s136_summary": _rel(s136_summary),
        },
        "results": results,
        "checks": {
            "all_pairs_have_activation_step": all(r.get("activation_step_execute") is not None for r in results),
            "all_pairs_have_post_windows": all(
                float(r.get("windows", {}).get("post_activation", {}).get("c_field_rel_l2", {}).get("count", 0.0))
                > 0.0
                for r in results
            ),
        },
    }
    summary["checks"]["all_pass"] = bool(all(summary["checks"].values()))

    summary_path = reports_dir / "p22_j_readback_split_vs_nosplit_analysis_summary_v1.json"
    _write_json(summary_path, summary)
    manifest = {
        "schema_id": MANIFEST_SCHEMA_ID,
        "generated_at_utc": _now_utc(),
        "phase": "appendix_je_readback_split_vs_nosplit_analysis",
        "root": _rel(out_root),
        "artifacts": [{"kind": "summary_json", "path": _rel(summary_path), "sha256": _sha256(summary_path)}],
    }
    manifest_path = reports_dir / "p22_j_readback_split_vs_nosplit_analysis_output_manifest_v1.json"
    _write_json(manifest_path, manifest)
    print(_rel(summary_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

