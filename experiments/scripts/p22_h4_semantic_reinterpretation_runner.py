#!/usr/bin/env python3
"""Appendix H-A H4 semantic reinterpretation runner (cadence stage-loss audit)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
PYTHON = ROOT / "venv" / "bin" / "python"

EVENT_POLICY_ID = "p22_appendix_c_event_policy_report_only_v1"
SEEDABLE_POLICY_ID = "p22_appendix_c_action_policy_bifurcation_seedable_v1"
INSTRUMENTATION_POLICY_ID = "p22_appendix_c_instrumentation_policy_split_era_validation_v1"
SEEDABLE_POLICY_PATH = (
    ROOT / "experiments" / "policies" / "v22" / "appendix_c_action" / f"{SEEDABLE_POLICY_ID}.json"
)
INSTRUMENTATION_POLICY_PATH = (
    ROOT
    / "experiments"
    / "policies"
    / "v22"
    / "appendix_c_instrumentation"
    / f"{INSTRUMENTATION_POLICY_ID}.json"
)

POLICY_ID = "p22_h4_semantic_reinterpretation_policy_v1"
SUMMARY_SCHEMA_ID = "p22_h4_semantic_reinterpretation_summary_v1"
ROWS_SCHEMA_ID = "p22_h4_cadence_stage_drop_rows_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S087-e043-i15-appendixha-h4-semantic-reinterpretation-2026-03-20-r1"
DEFAULT_PACKET_ID = "fs0p10-tb0p50-ss0p08-sl0p50::cell4"
DEFAULT_CADENCES = "5,10"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")

COMMON_ARGS = [
    str(PYTHON),
    str(SIM),
    "--headless",
    "--nx",
    "512",
    "--ny",
    "512",
    "--dx",
    "0.1",
    "--storage-mode",
    "memory",
    "--snapshot-interval",
    "200",
    "--no-vispy",
    "--seed",
    "1",
    "--closure-mode",
    "soft",
    "--nonlocal-mode",
    "on",
    "--operator-diagnostics",
    "--operator-diagnostics-interval",
    "10",
    "--domain-mode",
    "adaptive",
    "--domain-adapt-strength",
    "0.30",
    "--domain-adapt-interval",
    "3",
    "--homeostat-mode",
    "domain",
    "--homeostat-target",
    "A_active",
    "--homeostat-setpoint",
    "VALUE",
    "--homeostat-gain",
    "0.0005",
    "--homeostat-cap",
    "0.02",
    "--homeostat-ema-gamma",
    "0.02",
    "--homeostat-source-shape",
    "mask_high",
    "--homeostat-source-balance",
    "global",
    "--metric-blend",
    "0.05",
    "--k-iso-eps",
    "0.001",
    "--normal-form-witness-enabled",
    "--normal-form-authoritative-fitting-surface",
    "smoothed_C",
    "--normal-form-comparison-surface",
    "phi",
    "--normal-form-witness-smoothing-sigma",
    "1.1",
    "--normal-form-witness-policy-id",
    "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
    "--appendix-c-event-enabled",
    "--appendix-c-event-policy-id",
    EVENT_POLICY_ID,
    "--appendix-c-event-runtime-action-cap",
    "emit_only",
    "--appendix-c-event-primary-daughter-target-kind",
    "later_daughter_support_centroids",
    "--appendix-c-action-enabled",
    "--appendix-c-action-policy-id",
    SEEDABLE_POLICY_ID,
    "--appendix-c-action-policy-path",
    str(SEEDABLE_POLICY_PATH),
    "--appendix-c-instrumentation-enabled",
    "--appendix-c-instrumentation-policy-id",
    INSTRUMENTATION_POLICY_ID,
    "--appendix-c-instrumentation-policy-path",
    str(INSTRUMENTATION_POLICY_PATH),
    "--appendix-c-instrumentation-validation-path",
    "authoritative_acceptance",
]

CELL_INIT_FIELDS = {
    "cell1": str((ROOT / "outputs/landscapes/cell-1-nx512/init_field.npz").resolve()),
    "cell4": str((ROOT / "outputs/landscapes/cell-4-nx512/init_field.npz").resolve()),
}

COMBO_PARAMS = {
    "fs0p00-tb0p50-ss0p08-sl0p35": {
        "force_scale": "0.00",
        "spark_softness": "0.08",
        "spark_threshold_base": "0.50",
        "spark_threshold_closure_slope": "0.35",
    },
    "fs0p10-tb0p50-ss0p08-sl0p50": {
        "force_scale": "0.10",
        "spark_softness": "0.08",
        "spark_threshold_base": "0.50",
        "spark_threshold_closure_slope": "0.50",
    },
}


@dataclass(frozen=True)
class CadenceCase:
    cadence: int
    cuda_device: str


@dataclass(frozen=True)
class RunCfg:
    packet_id: str
    regime_label: str
    headless_steps: int
    telemetry_base_dir: Path


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _parse_cuda_devices(text: str) -> list[str]:
    devices = [tok.strip() for tok in str(text).split(",") if tok.strip()]
    if not devices:
        raise ValueError("--cuda-devices must provide at least one id")
    return devices


def _parse_cadences(text: str) -> list[int]:
    vals: list[int] = []
    for tok in str(text).split(","):
        tok = tok.strip()
        if not tok:
            continue
        try:
            val = int(tok)
        except ValueError as exc:
            raise ValueError(f"Invalid cadence value: {tok!r}") from exc
        if val < 1:
            raise ValueError(f"Cadence values must be >= 1, got {val}")
        vals.append(val)
    if not vals:
        raise ValueError("--cadences must contain at least one cadence")
    return sorted(set(vals))


def _extract_telemetry_path(stdout: str) -> Path | None:
    match = TELEMETRY_RE.search(stdout)
    if not match:
        return None
    path = Path(match.group("path"))
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def _parse_packet(packet_id: str) -> tuple[str, str]:
    parts = str(packet_id).split("::", 1)
    if len(parts) != 2:
        raise ValueError(f"Invalid packet id format: {packet_id!r}")
    combo_id = parts[0].strip()
    cell_id = parts[1].strip()
    if combo_id not in COMBO_PARAMS:
        raise ValueError(f"Unsupported combo in packet id for H4 runner: {combo_id!r}")
    if cell_id not in CELL_INIT_FIELDS:
        raise ValueError(f"Unsupported cell in packet id for H4 runner: {cell_id!r}")
    return combo_id, cell_id


def _load_rows_and_summary(path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    run_summary: dict[str, Any] | None = None
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            try:
                obj = json.loads(text)
            except json.JSONDecodeError:
                continue
            stage = str(obj.get("stage") or "")
            if stage == "post_core_pre_closure":
                rows.append(obj)
            elif stage == "run_summary":
                run_summary = obj
    if run_summary is None:
        raise ValueError(f"Missing run_summary stage in telemetry: {path}")
    if not rows:
        raise ValueError(f"Missing post_core_pre_closure rows in telemetry: {path}")
    return rows, run_summary


def _classify_packet(rows: list[dict[str, Any]]) -> str:
    statuses = [str(r.get("appendix_c_action_status") or "none") for r in rows]
    if any(s == "bifurcation_seedable_only" for s in statuses):
        return "bifurcation_seedable_only"
    if any(s == "bifurcation_preview_only" for s in statuses):
        return "bifurcation_preview_only"
    if any(s == "candidate" for s in statuses):
        return "candidate"
    return "none"


def _stage_counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    sampled_rows = sum(1 for r in rows if bool(r.get("normal_form_witness_sampled")))
    witness_positive_rows = sum(1 for r in rows if bool(r.get("appendix_c_event_witness_positive")))
    event_positive_rows = sum(1 for r in rows if str(r.get("appendix_c_event_status") or "none") != "none")
    packet_admissible_rows = sum(1 for r in rows if bool(r.get("appendix_c_action_packet_admissible")))
    seedable_rows = sum(1 for r in rows if str(r.get("appendix_c_action_status") or "") == "bifurcation_seedable_only")
    return {
        "sampled_rows": int(sampled_rows),
        "witness_positive_rows": int(witness_positive_rows),
        "event_positive_rows": int(event_positive_rows),
        "packet_admissible_rows": int(packet_admissible_rows),
        "seedable_rows": int(seedable_rows),
    }


def _loss_counts(stages: dict[str, int]) -> dict[str, int]:
    return {
        "loss_sampled_to_witness": int(stages["sampled_rows"] - stages["witness_positive_rows"]),
        "loss_witness_to_event": int(stages["witness_positive_rows"] - stages["event_positive_rows"]),
        "loss_event_to_packet": int(stages["event_positive_rows"] - stages["packet_admissible_rows"]),
        "loss_packet_to_seedable": int(stages["packet_admissible_rows"] - stages["seedable_rows"]),
    }


def _dominant_loss_stage(loss: dict[str, int]) -> str:
    items = [
        ("sampled_to_witness", int(loss["loss_sampled_to_witness"])),
        ("witness_to_event", int(loss["loss_witness_to_event"])),
        ("event_to_packet", int(loss["loss_event_to_packet"])),
        ("packet_to_seedable", int(loss["loss_packet_to_seedable"])),
    ]
    items.sort(key=lambda x: x[1], reverse=True)
    return items[0][0]


def _nonseedable_failure_mix(rows: list[dict[str, Any]]) -> dict[str, int]:
    out: dict[str, int] = {}
    for r in rows:
        if str(r.get("appendix_c_action_status") or "") == "bifurcation_seedable_only":
            continue
        code = str(r.get("appendix_c_action_failure_uncertainty_code") or "none")
        out[code] = int(out.get(code, 0)) + 1
    return dict(sorted(out.items(), key=lambda kv: (-kv[1], kv[0])))


def _run_case(case: CadenceCase, cfg: RunCfg) -> dict[str, Any]:
    combo_id, cell_id = _parse_packet(cfg.packet_id)
    combo = COMBO_PARAMS[combo_id]
    cmd = COMMON_ARGS + [
        "--headless-steps",
        str(int(cfg.headless_steps)),
        "--normal-form-witness-every-n-steps",
        str(int(case.cadence)),
        "--spark-softness",
        str(combo["spark_softness"]),
        "--spark-threshold-base",
        str(combo["spark_threshold_base"]),
        "--spark-threshold-closure-slope",
        str(combo["spark_threshold_closure_slope"]),
        "--init-mode",
        "field",
        "--init-field",
        str(CELL_INIT_FIELDS[cell_id]),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
        "--appendix-c-event-regime-label",
        cfg.regime_label,
        "--appendix-c-action-packet-id",
        cfg.packet_id,
    ]
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-h4")
    env["CUDA_VISIBLE_DEVICES"] = str(case.cuda_device)
    telemetry_dir = (cfg.telemetry_base_dir / f"cadence_{case.cadence}").resolve()
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_TELEMETRY_BASE_DIR"] = str(telemetry_dir)
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = str(combo["force_scale"])
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"H4 run failed (cadence={case.cadence}, cuda={case.cuda_device})\n{proc.stdout}\n{proc.stderr}"
        )
    out = proc.stdout + proc.stderr
    telemetry_path = _extract_telemetry_path(out)
    if telemetry_path is None:
        raise RuntimeError(f"Missing [TELEMETRY] hook stream marker for cadence={case.cadence}")
    rows, run_summary = _load_rows_and_summary(telemetry_path)
    rows_total = len(rows)
    stages = _stage_counts(rows)
    loss = _loss_counts(stages)
    nonseed_mix = _nonseedable_failure_mix(rows)
    packet_classification = _classify_packet(rows)
    return {
        "cadence": int(case.cadence),
        "cuda_device": str(case.cuda_device),
        "telemetry_path": str(telemetry_path),
        "rows_total": int(rows_total),
        "packet_classification": str(packet_classification),
        "stage_counts": stages,
        "stage_fractions": {
            "sampled_fraction": (float(stages["sampled_rows"]) / float(rows_total)) if rows_total else 0.0,
            "witness_positive_fraction": (float(stages["witness_positive_rows"]) / float(rows_total))
            if rows_total
            else 0.0,
            "event_positive_fraction": (float(stages["event_positive_rows"]) / float(rows_total))
            if rows_total
            else 0.0,
            "packet_admissible_fraction": (float(stages["packet_admissible_rows"]) / float(rows_total))
            if rows_total
            else 0.0,
            "seedable_fraction": (float(stages["seedable_rows"]) / float(rows_total)) if rows_total else 0.0,
        },
        "loss_counts": loss,
        "dominant_loss_stage": _dominant_loss_stage(loss),
        "nonseedable_failure_code_mix": nonseed_mix,
        "run_summary_focus": {
            "appendix_c_event_status_counts": run_summary.get("appendix_c_event_status_counts"),
            "appendix_c_action_status_counts": run_summary.get("appendix_c_action_status_counts"),
            "appendix_c_action_packet_admissible_fraction": run_summary.get(
                "appendix_c_action_packet_admissible_fraction"
            ),
            "appendix_c_action_seedable_action_fraction": run_summary.get(
                "appendix_c_action_seedable_action_fraction"
            ),
            "appendix_c_instrumentation_status_counts": run_summary.get(
                "appendix_c_instrumentation_status_counts"
            ),
            "appendix_c_instrumentation_reason_counts": run_summary.get(
                "appendix_c_instrumentation_reason_counts"
            ),
            "appendix_c_instrumentation_route_status_counts": run_summary.get(
                "appendix_c_instrumentation_route_status_counts"
            ),
            "appendix_c_instrumentation_window_status_counts": run_summary.get(
                "appendix_c_instrumentation_window_status_counts"
            ),
            "appendix_c_instrumentation_topology_status_counts": run_summary.get(
                "appendix_c_instrumentation_topology_status_counts"
            ),
            "appendix_c_instrumentation_blocked_status_counts": run_summary.get(
                "appendix_c_instrumentation_blocked_status_counts"
            ),
            "appendix_c_instrumentation_sample_denominator_kind": run_summary.get(
                "appendix_c_instrumentation_sample_denominator_kind"
            ),
        },
    }


def _summary_md(summary: dict[str, Any], rows_payload: dict[str, Any]) -> str:
    lines = [
        "# P22 H4 Semantic Reinterpretation",
        "",
        f"- schema_id: `{summary['schema_id']}`",
        f"- policy_id: `{summary['policy_id']}`",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- packet_id: `{summary['inputs']['packet_id']}`",
        f"- cadences: `{summary['inputs']['cadences']}`",
        f"- all_pass: `{summary['checks']['all_pass']}`",
        "",
        "## Cadence Stage-Loss Table",
        "",
        "| cadence | class | sampled | witness+ | event+ | packet_adm | seedable | dom_loss |",
        "|---:|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows_payload["rows"]:
        sc = row["stage_counts"]
        lines.append(
            f"| {row['cadence']} | {row['packet_classification']} | {sc['sampled_rows']} | "
            f"{sc['witness_positive_rows']} | {sc['event_positive_rows']} | "
            f"{sc['packet_admissible_rows']} | {sc['seedable_rows']} | {row['dominant_loss_stage']} |"
        )
    lines.extend(["", "## Checks", ""])
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Interpretation", ""])
    lines.append(
        "- This report isolates where positivity is lost per cadence: "
        "`sampled -> witness -> event -> packet_admissible -> seedable`."
    )
    for key, value in (summary.get("cadence_drop_vs_reference") or {}).items():
        lines.append(
            f"- `{key}`: dominant_drop_stage=`{value.get('dominant_drop_stage')}`, "
            f"drop={value.get('drop_counts_vs_reference')}"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet-id", default=DEFAULT_PACKET_ID)
    parser.add_argument("--regime-label", default="routeb_legible_split_support")
    parser.add_argument("--headless-steps", type=int, default=700)
    parser.add_argument("--cadences", type=str, default=DEFAULT_CADENCES)
    parser.add_argument(
        "--allow-cadence-1",
        action="store_true",
        help="Allow cadence 1 for escalation-only debugging. Default H4 authoritative run uses 5,10.",
    )
    parser.add_argument("--cuda-devices", type=str, default="0,1,2,3")
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if int(args.headless_steps) < 1:
        raise ValueError("--headless-steps must be >= 1")
    cadences = _parse_cadences(str(args.cadences))
    if 1 in cadences and not bool(args.allow_cadence_1):
        raise ValueError(
            "Cadence 1 is escalation-only for H4. Use --allow-cadence-1 to include it explicitly."
        )
    cuda_devices = _parse_cuda_devices(str(args.cuda_devices))
    _parse_packet(str(args.packet_id))

    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"
    cfg = RunCfg(
        packet_id=str(args.packet_id),
        regime_label=str(args.regime_label),
        headless_steps=int(args.headless_steps),
        telemetry_base_dir=(out_root / "telemetry"),
    )

    cases = [CadenceCase(cadence=c, cuda_device=cuda_devices[idx % len(cuda_devices)]) for idx, c in enumerate(cadences)]
    results: list[dict[str, Any]] = []
    max_workers = min(len(cases), len(cuda_devices))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(_run_case, case, cfg) for case in cases]
        for fut in as_completed(futures):
            results.append(fut.result())
    results.sort(key=lambda x: int(x["cadence"]))

    checks: dict[str, bool] = {}
    checks["all_cases_executed"] = len(results) == len(cases)
    checks["fixed_packet_classification_present"] = all(
        str(r.get("packet_classification") or "none") in {"none", "candidate", "bifurcation_preview_only", "bifurcation_seedable_only"}
        for r in results
    )
    checks["long_horizon_rows_match_steps"] = all(int(r["rows_total"]) == int(cfg.headless_steps) for r in results)
    checks["stage_ordering_nonincreasing_pass"] = all(
        int(r["stage_counts"]["sampled_rows"]) >= int(r["stage_counts"]["witness_positive_rows"])
        >= int(r["stage_counts"]["event_positive_rows"])
        >= int(r["stage_counts"]["packet_admissible_rows"])
        >= int(r["stage_counts"]["seedable_rows"])
        for r in results
    )
    checks["seedable_detected_in_all_cadences"] = all(int(r["stage_counts"]["seedable_rows"]) > 0 for r in results)
    checks["instrumentation_denominator_reported"] = all(
        str((r.get("run_summary_focus") or {}).get("appendix_c_instrumentation_sample_denominator_kind") or "") != ""
        for r in results
    )
    checks["all_pass"] = all(bool(v) for v in checks.values())

    reference = None
    for row in results:
        if int(row["cadence"]) == 1:
            reference = row
            break
    if reference is None and results:
        reference = results[0]

    cadence_drop_vs_reference: dict[str, Any] = {}
    if reference is not None:
        ref_stages = reference["stage_counts"]
        for row in results:
            c = int(row["cadence"])
            if c == int(reference["cadence"]):
                continue
            cur = row["stage_counts"]
            drop = {
                "sampled_rows": int(ref_stages["sampled_rows"] - cur["sampled_rows"]),
                "witness_positive_rows": int(ref_stages["witness_positive_rows"] - cur["witness_positive_rows"]),
                "event_positive_rows": int(ref_stages["event_positive_rows"] - cur["event_positive_rows"]),
                "packet_admissible_rows": int(ref_stages["packet_admissible_rows"] - cur["packet_admissible_rows"]),
                "seedable_rows": int(ref_stages["seedable_rows"] - cur["seedable_rows"]),
            }
            dominant = max(drop.items(), key=lambda kv: kv[1])[0] if drop else "none"
            cadence_drop_vs_reference[f"cadence_{reference['cadence']}_to_{c}"] = {
                "reference_cadence": int(reference["cadence"]),
                "target_cadence": c,
                "drop_counts_vs_reference": drop,
                "dominant_drop_stage": dominant,
            }

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h4_semantic_reinterpretation",
        },
        "inputs": {
            "packet_id": str(cfg.packet_id),
            "regime_label": str(cfg.regime_label),
            "headless_steps": int(cfg.headless_steps),
            "cadences": [int(c) for c in cadences],
            "cuda_devices": list(cuda_devices),
            "sim_path": _rel(SIM),
            "seedable_policy_path": _rel(SEEDABLE_POLICY_PATH),
            "seedable_policy_sha256": _sha256(SEEDABLE_POLICY_PATH),
            "instrumentation_policy_path": _rel(INSTRUMENTATION_POLICY_PATH),
            "instrumentation_policy_sha256": _sha256(INSTRUMENTATION_POLICY_PATH),
        },
        "checks": checks,
        "cadence_drop_vs_reference": cadence_drop_vs_reference,
        "validation_verdict": "pass" if checks["all_pass"] else "revision_required",
        "decision": "promote_h4_stage_drop_surface" if checks["all_pass"] else "investigate_h4_stage_drop_surface",
    }

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "rows": results,
    }

    summary_json = reports / "p22_h4_semantic_reinterpretation_summary_v1.json"
    rows_json = reports / "p22_h4_cadence_stage_drop_rows_v1.json"
    csv_path = reports / "p22_h4_cadence_stage_drop_rows_v1.csv"
    md_path = reports / "p22_h4_semantic_reinterpretation_summary_v1.md"
    _write_json(summary_json, summary)
    _write_json(rows_json, rows_payload)
    _write_text(md_path, _summary_md(summary, rows_payload))

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "cadence",
                "cuda_device",
                "packet_classification",
                "rows_total",
                "sampled_rows",
                "witness_positive_rows",
                "event_positive_rows",
                "packet_admissible_rows",
                "seedable_rows",
                "loss_sampled_to_witness",
                "loss_witness_to_event",
                "loss_event_to_packet",
                "loss_packet_to_seedable",
                "dominant_loss_stage",
            ]
        )
        for row in results:
            sc = row["stage_counts"]
            lc = row["loss_counts"]
            writer.writerow(
                [
                    int(row["cadence"]),
                    str(row["cuda_device"]),
                    str(row["packet_classification"]),
                    int(row["rows_total"]),
                    int(sc["sampled_rows"]),
                    int(sc["witness_positive_rows"]),
                    int(sc["event_positive_rows"]),
                    int(sc["packet_admissible_rows"]),
                    int(sc["seedable_rows"]),
                    int(lc["loss_sampled_to_witness"]),
                    int(lc["loss_witness_to_event"]),
                    int(lc["loss_event_to_packet"]),
                    int(lc["loss_packet_to_seedable"]),
                    str(row["dominant_loss_stage"]),
                ]
            )

    artifacts = [summary_json, rows_json, csv_path, md_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h4_semantic_reinterpretation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
