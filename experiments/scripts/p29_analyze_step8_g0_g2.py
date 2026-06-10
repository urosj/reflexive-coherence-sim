#!/usr/bin/env python3
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = ROOT / "outputs/p29/step7-replay-harness-smoke-v2/p29_step7_replay_harness_manifest_v1.json"
DEFAULT_FIXTURE = ROOT / "experiments/fixtures/p29/p29_geometric_aftereffect_report_pre_execution_fixture_v1.json"
DEFAULT_OUT_DIR = ROOT / "outputs/p29/step8-g0-g2-analyzer-v1"
SUMMARY_PATH = ROOT / "experiments/configs/p29_step8_g0_g2_analyzer_summary_v1.json"
CHECKPOINT_AUTHORITY = "C_initialized_replay_only"
ANALYZER_VERSION = "p29_step8_g0_g2_analyzer_v1"

C_KEY = "post_core_pre_closure__C_field"
J_KEY = "post_J_postclamp__J_mag_field"
RB_XX = "post_K_raw__rb_term_xx_field"
RB_XY = "post_K_raw__rb_term_xy_field"
RB_YY = "post_K_raw__rb_term_yy_field"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze Paper 29 Step 7 replay-harness artifacts for G0-G2 diagnostics.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--fixture", type=Path, default=DEFAULT_FIXTURE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--summary-path", type=Path, default=SUMMARY_PATH)
    parser.add_argument("--expected-aftereffect-step", type=int, default=600)
    parser.add_argument("--required-response-end-step", type=int, default=120)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path | str) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_c0(path: Path) -> np.ndarray:
    with np.load(path) as npz:
        if "C0" not in npz:
            raise KeyError(f"{path} missing C0")
        arr = np.asarray(npz["C0"], dtype=np.float64)
    if arr.ndim != 2:
        raise ValueError(f"{path} C0 must be rank 2")
    return arr


def _load_series(path: Path, key: str) -> tuple[np.ndarray, np.ndarray]:
    with np.load(path) as npz:
        if key not in npz:
            raise KeyError(f"{path} missing {key}")
        steps_key = f"{key}__steps"
        if steps_key not in npz:
            raise KeyError(f"{path} missing {steps_key}")
        return np.asarray(npz[key], dtype=np.float64), np.asarray(npz[steps_key], dtype=np.int64)


def _common_step_series(path_a: Path, path_b: Path, key: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    a, steps_a = _load_series(path_a, key)
    b, steps_b = _load_series(path_b, key)
    common = sorted(set(int(x) for x in steps_a).intersection(int(x) for x in steps_b))
    if not common:
        return np.empty((0,), dtype=np.int64), np.empty((0,), dtype=np.float64), np.empty((0,), dtype=np.float64)
    idx_a = {int(step): i for i, step in enumerate(steps_a)}
    idx_b = {int(step): i for i, step in enumerate(steps_b)}
    common_arr = np.asarray(common, dtype=np.int64)
    return common_arr, a[[idx_a[int(step)] for step in common]], b[[idx_b[int(step)] for step in common]]


def _support_fraction(c: np.ndarray, threshold: float = 0.02) -> float:
    return float(np.mean(c > threshold))


def _norm_mean_abs_delta(a: np.ndarray, b: np.ndarray) -> float:
    denom = float(np.mean(np.abs(a))) + 1e-12
    return float(np.mean(np.abs(b - a)) / denom)


def _rb_frob(path: Path) -> tuple[np.ndarray, np.ndarray]:
    xx, sx = _load_series(path, RB_XX)
    xy, sy = _load_series(path, RB_XY)
    yy, syy = _load_series(path, RB_YY)
    if not (np.array_equal(sx, sy) and np.array_equal(sx, syy)):
        raise ValueError(f"{path} rb-term tensor steps are not aligned")
    frob = np.sqrt(xx * xx + 2.0 * xy * xy + yy * yy)
    return frob, sx


def _g2_operator_correlation(path_a: Path, path_b: Path) -> dict[str, Any]:
    common_c, c_a, c_b = _common_step_series(path_a, path_b, C_KEY)
    rb_a, rb_steps_a = _rb_frob(path_a)
    rb_b, rb_steps_b = _rb_frob(path_b)
    common_rb = sorted(set(int(x) for x in rb_steps_a).intersection(int(x) for x in rb_steps_b).intersection(int(x) for x in common_c))
    if len(common_rb) < 3:
        return {
            "status": "unavailable",
            "reason": "fewer_than_3_common_steps",
            "common_step_count": len(common_rb)
        }
    c_idx = {int(step): i for i, step in enumerate(common_c)}
    rb_idx_a = {int(step): i for i, step in enumerate(rb_steps_a)}
    rb_idx_b = {int(step): i for i, step in enumerate(rb_steps_b)}
    c_delta = []
    rb_delta = []
    for step in common_rb:
        c_delta.append(float(np.mean(np.abs(c_b[c_idx[step]] - c_a[c_idx[step]]))))
        rb_delta.append(float(np.mean(np.abs(rb_b[rb_idx_b[step]] - rb_a[rb_idx_a[step]]))))
    corr = float(np.corrcoef(c_delta, rb_delta)[0, 1]) if np.std(c_delta) > 0 and np.std(rb_delta) > 0 else 0.0
    return {
        "status": "computed",
        "common_step_count": len(common_rb),
        "mean_C_response_delta": float(np.mean(c_delta)),
        "mean_rb_term_frob_delta": float(np.mean(rb_delta)),
        "C_delta_rb_delta_corr": corr,
    }


def _state_ref(state_id: str, status: str, artifact: str | None, reason_codes: list[str] | None = None) -> dict[str, Any]:
    path = _repo_path(artifact) if artifact else None
    return {
        "state_id": state_id,
        "status": status,
        "artifact_ref": artifact,
        "sha256": _sha256(path) if path and path.exists() else None,
        "reason_codes": reason_codes or [],
    }


def _g(status: str, reasons: list[str], evidence: list[str] | None = None, controls: list[str] | None = None) -> dict[str, Any]:
    return {
        "status": status,
        "reason_codes": reasons,
        "evidence_refs": evidence or [],
        "control_refs": controls or [],
    }


def _metric(metric_id: str, family: str, status: str, value: float | None, reasons: list[str] | None = None) -> dict[str, Any]:
    return {
        "metric_id": metric_id,
        "metric_family": family,
        "status": status,
        "value": value,
        "direction": "higher_is_stronger_after_normalization" if status == "emitted" else "not_applicable",
        "reason_codes": reasons or [],
    }


def _build_report(
    *,
    fixture: dict[str, Any],
    manifest: dict[str, Any],
    run: dict[str, Any],
    diagnostics: dict[str, Any],
    manifest_path: Path,
    report_path: Path,
    expected_aftereffect_step: int,
    required_response_end_step: int,
) -> dict[str, Any]:
    report = deepcopy(fixture)
    seed = int(run["seed"])
    source = report["source_context"]
    source["seed"] = seed
    source["source_family"] = f"p26h_stage_b_envelope_replicate::{run['alias_id']}"
    source["runtime_envelope"] = run["envelope_id"]
    source["target_region"] = run["target_region"]
    source["source_landscape_ref"] = run["landscape_ref"]
    report["report_id"] = f"p29_step8_g0_g2_{run['alias_id']}_{run['envelope_id']}_seed{seed}"
    report["generated_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    p_s0 = run["runs"].get("P_at_S0", {})
    p_s1 = run["runs"].get("P_at_S1", {})
    s1_ckpt = run.get("S1_checkpoint") or {}
    report["states"] = {
        "S0": _state_ref("S0", "available", manifest["inputs"]["initial_field"]),
        "S1": _state_ref("S1", "available" if s1_ckpt.get("npz_path") else "unavailable", s1_ckpt.get("npz_path"), ["metric_not_computed"] if not s1_ckpt.get("npz_path") else []),
        "S1_replay": _state_ref("S1_replay", "available" if p_s1.get("log_path") else "unavailable", p_s1.get("log_path"), ["P_at_S1_execution_not_yet_run"] if not p_s1.get("log_path") else []),
        "state_replay_mode": "C_only",
        "replay_authority": CHECKPOINT_AUTHORITY,
        "native_C_replay_checkpoint_available": bool(s1_ckpt.get("npz_path")),
        "operator_state_available": False,
        "operator_readback_available": bool(p_s0.get("field_dump") and p_s1.get("field_dump")),
        "domain_state_available": False,
        "domain_config_available": True,
        "random_state_available": False,
    }
    report["execution_state"] = {
        "controls_locked": True,
        "controls_executed": all(
            run.get("runs", {}).get(stage, {}).get("status") == "pass"
            for stage in ("no_exposure", "sham", "reset_P_at_S0")
        ),
        "aftereffect_claims_emitted": False,
        "P_at_S1_execution_authority": "available_C_initialized_replay_only" if p_s1.get("status") == "pass" else "blocked_validation_error",
    }
    control_stage_map = {
        "no_exposure": "no_exposure",
        "sham_perturbation": "sham",
        "reset_replay": "reset_P_at_S0",
    }
    for control_key, stage_key in control_stage_map.items():
        status = run.get("runs", {}).get(stage_key, {}).get("status")
        report["controls"][control_key]["execution_status"] = "executed" if status == "pass" else "failed" if status == "fail" else "not_executed"
        report["controls"][control_key]["reason_codes"] = [] if status == "pass" else ["controls_not_executed"]
    report["controls"]["shifted_local_null"]["execution_status"] = "not_executed"
    report["controls"]["shifted_local_null"]["reason_codes"] = ["controls_not_executed"]
    report["controls"]["active_null"]["execution_status"] = "not_executed"
    report["controls"]["active_null"]["reason_codes"] = ["active_null_execution_missing"]

    after_step = diagnostics["G0"].get("checkpoint_step")
    max_response_step = diagnostics["G1"].get("max_common_step")
    g0_window_ok = after_step is not None and int(after_step) >= expected_aftereffect_step
    g1_window_ok = max_response_step is not None and int(max_response_step) >= required_response_end_step
    g2_ready = g1_window_ok and diagnostics["G2"].get("status") == "computed"

    evidence_ref = _rel(report_path)
    report["g_ladder_status"]["G0"] = _g(
        "emitted" if g0_window_ok else "unavailable",
        [] if g0_window_ok else ["response_windows_mismatch"],
        [evidence_ref] if g0_window_ok else [],
        ["P29_C0_no_exposure_same_elapsed_E1_v1"],
    )
    report["g_ladder_status"]["G1"] = _g(
        "emitted" if g1_window_ok else "unavailable",
        [] if g1_window_ok else ["response_windows_mismatch"],
        [evidence_ref] if g1_window_ok else [],
        ["P29_C2_reset_replay_P_at_S0_v1"],
    )
    report["g_ladder_status"]["G2"] = _g(
        "emitted" if g2_ready else "blocked",
        [] if g2_ready else ["operator_state_unavailable", "controls_not_executed"] + ([] if diagnostics["G2"].get("status") == "computed" else ["metric_not_computed"]),
        [evidence_ref] if g2_ready else [],
        [],
    )
    for rung in ("G3", "G4", "G5", "G6", "G7"):
        reasons = ["active_null_execution_missing"] if rung in {"G4", "G5", "G6"} else ["not_applicable_for_first_panel"]
        if rung == "G3":
            reasons = ["controls_not_executed"]
        report["g_ladder_status"][rung] = _g("unavailable", reasons, [], [])

    metrics = [
        _metric("G0_global_C_mean_abs_delta_S1_minus_S0", "state_aftereffect", "emitted" if g0_window_ok else "unavailable", diagnostics["G0"].get("global_C_mean_abs_delta") if g0_window_ok else None, [] if g0_window_ok else ["response_windows_mismatch"]),
        _metric("G0_global_C_mass_delta_S1_minus_S0", "state_aftereffect", "emitted" if g0_window_ok else "unavailable", diagnostics["G0"].get("global_C_mass_delta") if g0_window_ok else None, [] if g0_window_ok else ["response_windows_mismatch"]),
        _metric("G1_C_response_normalized_mean_abs_delta", "response_aftereffect", "emitted" if g1_window_ok else "unavailable", diagnostics["G1"].get("C_response_normalized_mean_abs_delta") if g1_window_ok else None, [] if g1_window_ok else ["response_windows_mismatch"]),
        _metric("G1_J_response_normalized_mean_abs_delta", "response_aftereffect", "emitted" if g1_window_ok else "unavailable", diagnostics["G1"].get("J_response_normalized_mean_abs_delta") if g1_window_ok else None, [] if g1_window_ok else ["response_windows_mismatch"]),
        _metric("G2_C_response_delta_rb_term_delta_corr", "geometry_mediated_response", "emitted" if g2_ready else "blocked", diagnostics["G2"].get("C_delta_rb_delta_corr") if g2_ready else None, [] if g2_ready else ["operator_state_unavailable"]),
    ]
    report["aftereffect_metrics"] = metrics
    report["active_null_results"] = []
    report["claim_ceiling"] = "diagnostic_response_only" if g1_window_ok else "design_protocol_only"
    report["claim_ceiling_derivation"] = {
        "derived_from_replay_authority": CHECKPOINT_AUTHORITY,
        "native_C_replay_checkpoint_available": bool(s1_ckpt.get("npz_path")),
        "derived_from_controls": "controls locked; Step 8 analyzer smoke has no executed no-exposure/reset/active-null controls",
        "controls_executed": bool(report["execution_state"]["controls_executed"]),
        "active_null_execution": "missing",
        "derived_from_readback_availability": "operator readbacks available for diagnostics only; operator runtime state is not restored",
        "result": report["claim_ceiling"],
    }
    report["claim_downgrades"] = [
        "missing_operator_state",
        "missing_domain_state",
        "missing_random_state",
        "partial_replay",
        "C_initialized_replay_only",
        "controls_not_executed",
        "active_null_execution_missing",
        "operator_readback_only_not_operator_state",
    ]
    report["analysis_provenance"] = {
        "analyzer_version": ANALYZER_VERSION,
        "contract_refs": [
            "experiments/papers/29A-LearningAsGeometricAftereffect-ImplementationChecklist.md",
            "experiments/schemas/p29/p29_geometric_aftereffect_report_schema_v1.json",
            _rel(manifest_path),
        ],
        "artifact_hashes": {
            _rel(manifest_path): _sha256(manifest_path),
        },
    }
    report["report_status"] = "diagnostic_partial"
    return report


def _analyze_run(manifest: dict[str, Any], run: dict[str, Any], expected_aftereffect_step: int) -> dict[str, Any]:
    s0_path = _repo_path(manifest["inputs"]["initial_field"])
    s1_path = _repo_path(run.get("S1_checkpoint", {}).get("npz_path", "")) if run.get("S1_checkpoint") else None
    g0: dict[str, Any] = {"status": "unavailable"}
    if s1_path and s1_path.exists():
        s0 = _load_c0(s0_path)
        s1 = _load_c0(s1_path)
        sidecar = run.get("S1_checkpoint", {})
        step = sidecar.get("checkpoint_step") or sidecar.get("step")
        if step is None:
            # Current sidecar uses checkpoint_id and path with step token; use manifest run length as fallback.
            step = manifest["inputs"].get("steps")
        g0 = {
            "status": "computed",
            "checkpoint_step": int(step) if step is not None else None,
            "window_satisfied": bool(step is not None and int(step) >= expected_aftereffect_step),
            "global_C_mean_abs_delta": _norm_mean_abs_delta(s0, s1),
            "global_C_mass_S0": float(np.sum(s0)),
            "global_C_mass_S1": float(np.sum(s1)),
            "global_C_mass_delta": float(np.sum(s1) - np.sum(s0)),
            "support_fraction_S0": _support_fraction(s0),
            "support_fraction_S1": _support_fraction(s1),
        }

    p0 = run.get("runs", {}).get("P_at_S0", {})
    p1 = run.get("runs", {}).get("P_at_S1", {})
    g1: dict[str, Any] = {"status": "unavailable"}
    g2: dict[str, Any] = {"status": "unavailable"}
    if p0.get("field_dump") and p1.get("field_dump"):
        f0 = _repo_path(p0["field_dump"])
        f1 = _repo_path(p1["field_dump"])
        common_c, c0, c1 = _common_step_series(f0, f1, C_KEY)
        common_j, j0, j1 = _common_step_series(f0, f1, J_KEY)
        g1 = {
            "status": "computed",
            "common_C_steps": [int(x) for x in common_c.tolist()],
            "common_J_steps": [int(x) for x in common_j.tolist()],
            "max_common_step": int(max(common_c.tolist())) if len(common_c) else None,
            "window_satisfied": bool(len(common_c) and int(max(common_c.tolist())) >= 120),
            "C_response_normalized_mean_abs_delta": _norm_mean_abs_delta(c0, c1) if len(common_c) else None,
            "J_response_normalized_mean_abs_delta": _norm_mean_abs_delta(j0, j1) if len(common_j) else None,
        }
        g2 = _g2_operator_correlation(f0, f1)
    return {"G0": g0, "G1": g1, "G2": g2}


def _write_markdown(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# P29 Step 8 - G0-G2 Analyzer",
        "",
        f"Date: {summary['date']}",
        "",
        "## Verdict",
        "",
        f"`{summary['verdict']['status']}`",
        "",
        summary["verdict"]["interpretation"],
        "",
        "## Smoke Result",
        "",
        f"- Manifest: `{summary['manifest_ref']}`",
        f"- Reports: `{len(summary['reports'])}`",
        f"- G0 emitted: `{summary['aggregate']['G0_emitted_count']}`",
        f"- G1 emitted: `{summary['aggregate']['G1_emitted_count']}`",
        f"- G2 emitted: `{summary['aggregate']['G2_emitted_count']}`",
        "",
        "The 2-step Step-7 smoke is intentionally window-limited. It validates analyzer wiring and metric extraction, but does not satisfy the declared 120/600-step Paper-29 response windows.",
        "",
        "## Boundary",
        "",
        "No aftereffect, G-rung, or candidate geometric learning claim is promoted from the Step-8 smoke.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    manifest_path = _repo_path(args.manifest)
    fixture_path = _repo_path(args.fixture)
    out_dir = _repo_path(args.out_dir)
    manifest = _load_json(manifest_path)
    fixture = _load_json(fixture_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    reports = []
    rows = []
    for run in manifest.get("runs", []):
        diagnostics = _analyze_run(manifest, run, args.expected_aftereffect_step)
        report_path = out_dir / f"p29_step8_g0_g2_report_seed{int(run['seed'])}_v1.json"
        report = _build_report(
            fixture=fixture,
            manifest=manifest,
            run=run,
            diagnostics=diagnostics,
            manifest_path=manifest_path,
            report_path=report_path,
            expected_aftereffect_step=args.expected_aftereffect_step,
            required_response_end_step=args.required_response_end_step,
        )
        _write_json(report_path, report)
        reports.append(_rel(report_path))
        rows.append(
            {
                "seed": int(run["seed"]),
                "report": _rel(report_path),
                "diagnostics": diagnostics,
                "g_status": {key: report["g_ladder_status"][key]["status"] for key in ("G0", "G1", "G2")},
            }
        )

    aggregate = {
        "run_count": len(rows),
        "G0_emitted_count": sum(1 for row in rows if row["g_status"]["G0"] == "emitted"),
        "G1_emitted_count": sum(1 for row in rows if row["g_status"]["G1"] == "emitted"),
        "G2_emitted_count": sum(1 for row in rows if row["g_status"]["G2"] == "emitted"),
    }
    if aggregate["G2_emitted_count"]:
        verdict_status = "G0_G2_diagnostic_response_emitted_non_promoting"
        interpretation = "The analyzer emitted G0-G2 diagnostics from the full replay panel under C-initialized replay authority. These remain diagnostic association metrics and do not emit candidate geometric learning."
    elif aggregate["G1_emitted_count"]:
        verdict_status = "G0_G1_response_diagnostics_emitted_G2_blocked"
        interpretation = "The analyzer emitted state/response diagnostics but did not emit G2 geometry/readback association."
    else:
        verdict_status = "G0_G2_analyzer_validated_window_limited_no_claim_emission"
        interpretation = "The analyzer can read replay artifacts, but the provided panel does not satisfy declared response windows and emits no Paper-29 aftereffect claim."

    summary = {
        "schema_name": "P29Step8G0G2AnalyzerSummary",
        "schema_version": "1.0.0",
        "step": "29A_step8",
        "date": "2026-05-13",
        "verdict": {
            "status": verdict_status,
            "interpretation": interpretation
        },
        "manifest_ref": _rel(manifest_path),
        "reports": reports,
        "rows": rows,
        "aggregate": aggregate,
        "claim_boundary": {
            "aftereffect_claims_emitted": False,
            "candidate_geometric_learning_claim_emitted": False,
            "G3_G4_not_attempted": True,
            "G5_G7_not_attempted": True,
        },
        "next_valid_action": {
            "step": "29A_step9",
            "purpose": "Add region-specific and active-null gates for G3-G4 before any selected-region aftereffect claim."
        },
    }
    summary_path = _repo_path(args.summary_path)
    _write_json(summary_path, summary)
    _write_markdown(out_dir / "p29_step8_g0_g2_analyzer.md", summary)
    print(f"[P29_STEP8] summary={_rel(summary_path)} reports={len(reports)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
