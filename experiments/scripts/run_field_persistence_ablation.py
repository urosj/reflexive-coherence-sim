#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import subprocess
from typing import Any


def _canonicalize_sim_script(sim_script: str, root_dir: Path) -> str:
    sim_path = Path(sim_script)
    sim_name = sim_path.name
    canonical_rel = Path("simulations/active") / sim_name
    canonical_abs = root_dir / canonical_rel
    if not canonical_abs.exists():
        return sim_script
    if sim_script == sim_name or sim_script.startswith(f"./{sim_name}"):
        print(f"[DEPRECATED] simulator path '{sim_script}' is a legacy alias; use '{canonical_rel}'.")
        return str(canonical_rel)
    return sim_script


def _parse_csv(values: str) -> list[str]:
    return [v.strip() for v in values.split(",") if v.strip()]


def _slug(value: str) -> str:
    return value.replace(".", "p").replace("+", "").replace("/", "-").replace(" ", "-")


def _to_float_list(value: Any) -> list[float]:
    if not isinstance(value, list):
        return []
    out: list[float] = []
    for item in value:
        try:
            out.append(float(item))
        except Exception:
            continue
    return out


def _to_int_list(value: Any) -> list[int]:
    if not isinstance(value, list):
        return []
    out: list[int] = []
    for item in value:
        try:
            out.append(int(item))
        except Exception:
            continue
    return out


def _format_list_compact(values: list[Any], *, max_items: int = 6, float_fmt: str = ".6g") -> str:
    if not values:
        return "[]"
    shown = values[:max_items]
    parts: list[str] = []
    for v in shown:
        if isinstance(v, bool):
            parts.append("1" if v else "0")
        elif isinstance(v, int):
            parts.append(str(v))
        elif isinstance(v, float):
            parts.append(format(v, float_fmt))
        else:
            parts.append(str(v))
    if len(values) > max_items:
        parts.append("...")
    return "[" + ",".join(parts) + "]"


def _safe_stat(values: list[float], fn: str) -> float:
    import math

    clean = [v for v in values if isinstance(v, float) and math.isfinite(v)]
    if not clean:
        return float("nan")
    if fn == "min":
        return min(clean)
    if fn == "max":
        return max(clean)
    if fn == "mean":
        return sum(clean) / len(clean)
    return float("nan")


def _run(cmd: list[str], *, cwd: Path, log_path: Path) -> None:
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSee: {log_path}")


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload if isinstance(payload, dict) else {}


def _build_cases(args: argparse.Namespace) -> list[dict[str, str]]:
    domain_modes = _parse_csv(args.domain_modes)
    nonlocal_modes = _parse_csv(args.nonlocal_modes)
    if not domain_modes:
        raise ValueError("No domain modes resolved from --domain-modes")
    if not nonlocal_modes:
        raise ValueError("No nonlocal modes resolved from --nonlocal-modes")

    cases: list[dict[str, str]] = []
    for domain in domain_modes:
        interventions: list[tuple[str, str]] = [("baseline", "")]
        if domain == "adaptive":
            if args.adaptive_min_radius_args.strip():
                interventions.append(("min-radius", args.adaptive_min_radius_args.strip()))
            if args.adaptive_inertia_args.strip():
                interventions.append(("inertia", args.adaptive_inertia_args.strip()))
        if domain == "fixed":
            if args.fixed_homeostasis_args.strip():
                interventions.append(("homeostasis", args.fixed_homeostasis_args.strip()))
            if args.fixed_curvature_args.strip():
                interventions.append(("curvature", args.fixed_curvature_args.strip()))

        for nonlocal_mode in nonlocal_modes:
            for intervention_name, intervention_args in interventions:
                name = f"{domain}-nonlocal-{nonlocal_mode}-{intervention_name}"
                sim_args = f"--domain-mode {domain} --nonlocal-mode {nonlocal_mode}".strip()
                if intervention_args:
                    sim_args = f"{sim_args} {intervention_args}".strip()
                cases.append(
                    {
                        "name": name,
                        "domain_mode": domain,
                        "nonlocal_mode": nonlocal_mode,
                        "intervention": intervention_name,
                        "sim_args": sim_args,
                    }
                )

    for raw in args.extra_case:
        if "::" not in raw:
            raise ValueError(f"Invalid --extra-case '{raw}'. Expected name::arg string.")
        name, extra = raw.split("::", 1)
        name = name.strip()
        extra = extra.strip()
        if not name:
            raise ValueError(f"Invalid --extra-case '{raw}'. Empty case name.")
        cases.append(
            {
                "name": name,
                "domain_mode": "custom",
                "nonlocal_mode": "custom",
                "intervention": "custom",
                "sim_args": extra,
            }
        )
    return cases


def _write_summary(out_dir: Path, rows: list[dict[str, Any]]) -> None:
    summary_json = out_dir / "summary.json"
    summary_tsv = out_dir / "summary.tsv"
    summary_tsv_c_direct = out_dir / "summary_C_direct.tsv"
    summary_tsv_j_proxy = out_dir / "summary_J_proxy.tsv"
    summary_md = out_dir / "summary.md"
    summary_detailed_md = out_dir / "summary_detailed.md"

    summary_json.write_text(json.dumps({"rows": rows}, indent=2, sort_keys=True), encoding="utf-8")

    header = [
        "case",
        "status",
        "error",
        "domain_mode",
        "nonlocal_mode",
        "intervention",
        "delta_value",
        "source_field",
        "data_source_field",
        "score_id",
        "score_field",
        "score_org",
        "id_score",
        "fp_data_source_field",
        "fp_score_field",
        "fp_score_org",
        "fp_mode_classifier",
        "fp_failure_detected",
        "fp_mask_available",
        "fp_mask_is_synthetic",
        "fp_mask_evidence_source",
        "fp_mask_attempts_are_real",
        "fp_mode_evidence_missing",
        "undetermined_reason",
        "fp_mask_frames_seen",
        "fp_tail_samples",
        "fp_mask_update_attempts_observed",
        "fp_mask_update_events",
        "fp_mask_update_event_frac",
        "S_morph",
        "S_edge",
        "Rg_tail_cv",
        "Aq_tail_cv",
        "Hn_shortfall",
        "mask_churn_fullrun_mean",
        "mask_churn_max",
        "corr_RM_Rg_full",
        "slope_RM_full",
        "slope_RM_tail",
        "slope_Rg_full",
        "slope_Rg_tail",
        "corr_RM_lag1_Rg_full",
        "corr_RM_lag2_Rg_full",
        "corr_RM_lag5_Rg_full",
        "delta_Rg_after_update_mean",
        "delta_RM_at_update_mean",
        "mask_update_event_count_from_churn",
        "mask_update_steps_str",
        "delta_RM_per_update_str",
        "delta_Rg_per_update_str",
        "delta_RM_update_min",
        "delta_RM_update_max",
        "delta_RM_update_mean",
        "delta_RM_update_mean_abs",
        "delta_RM_update_mean_signed",
        "delta_RM_update_frac_negative",
        "delta_RM_update_frac_positive",
        "delta_Rg_update_mean",
        "delta_Rg_update_mean_given_RM_shrink",
        "contractile_evidence",
        "decision_org",
        "hard_gate_pass",
        "mode_classifier",
        "classifier_confidence",
        "Rg_tail_median",
        "Aq_tail_median",
        "Hn_tail_median",
        "ring_tail_median",
        "R_M_tail_median",
        "mask_churn_tail_median",
        "artifact_dir",
    ]

    def _write_tsv(path: Path, src_rows: list[dict[str, Any]]) -> None:
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=header, delimiter="\t", extrasaction="ignore")
            writer.writeheader()
            for row in src_rows:
                writer.writerow(row)

    for row in rows:
        if row.get("id_score") is None:
            row["id_score"] = row.get("score_id")
        if row.get("fp_data_source_field") is None:
            row["fp_data_source_field"] = row.get("data_source_field", row.get("source_field"))
        if row.get("fp_score_field") is None:
            row["fp_score_field"] = row.get("score_field")
        if row.get("fp_score_org") is None:
            row["fp_score_org"] = row.get("score_org")
        if row.get("fp_mode_classifier") is None:
            row["fp_mode_classifier"] = row.get("mode_classifier")

    _write_tsv(summary_tsv, rows)

    c_direct_rows = [r for r in rows if str(r.get("source_field")) == "C_direct"]
    j_proxy_rows = [r for r in rows if str(r.get("source_field")) == "J_proxy"]
    _write_tsv(summary_tsv_c_direct, c_direct_rows)
    _write_tsv(summary_tsv_j_proxy, j_proxy_rows)

    by_source: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_source.setdefault(str(row.get("source_field", "unknown")), []).append(row)

    lines = [
        "# Field Persistence Ablation Summary",
        "",
        "## 0) Notes",
        "",
        "- Identity and field persistence are separate axes; composite decision is shown in `decision_org`.",
        "- Sources are split by `source_field` to avoid mixing `C_direct` and `J_proxy` rows.",
        "- Prefer `fp_*` columns for field-persistence values in mixed-schema downstream tables.",
        "- Event-audit vectors stay in per-case `classifier.json`; tables expose compact strings and scalar aggregates only.",
        "",
        "## 1) Cases",
        "",
        f"- total_cases: `{len(rows)}`",
        f"- source_groups: `{', '.join(sorted(by_source.keys()))}`",
        "",
    ]
    for source in sorted(by_source.keys()):
        lines.extend(
            [
                f"## 2) Source: `{source}`",
                "",
                "| case | status | score_org | decision_org | mode_classifier | Rg_tail | Aq_tail |",
                "|---|---|---:|---|---|---:|---:|",
            ]
        )
        for row in by_source[source]:
            def _fnum(value: Any) -> float:
                if value is None:
                    return float("nan")
                try:
                    return float(value)
                except Exception:
                    return float("nan")

            lines.append(
                f"| {row.get('case')} | {row.get('status')} | "
                f"{_fnum(row.get('score_org')):.6g} | {row.get('decision_org')} | "
                f"{row.get('mode_classifier')} | "
                f"{_fnum(row.get('Rg_tail_median')):.6g} | "
                f"{_fnum(row.get('Aq_tail_median')):.6g} |"
            )
        lines.append("")

    lines.extend(
        [
            "## 3) Artifacts",
            "",
            f"- `summary.json`: `{summary_json}`",
            f"- `summary.tsv`: `{summary_tsv}`",
            f"- `summary_C_direct.tsv`: `{summary_tsv_c_direct}`",
            f"- `summary_J_proxy.tsv`: `{summary_tsv_j_proxy}`",
            f"- `summary.md`: `{summary_md}`",
            f"- `summary_detailed.md`: `{summary_detailed_md}`",
        ]
    )
    summary_md.write_text("\n".join(lines), encoding="utf-8")

    detailed: list[str] = [
        "# Field Persistence Ablation Detailed Summary",
        "",
        "## 0) Notes",
        "",
        "- Detailed report includes scoped (`fp_*`) and legacy columns for compatibility.",
        "- Sources are reported separately to avoid mixing `C_direct` and `J_proxy` rows.",
        "- `fp_mask_update_attempts_observed` counts observed frame-to-frame mask comparisons (`fp_mask_frames_seen - 1`), not policy-level update attempts.",
        "",
    ]

    for source in sorted(by_source.keys()):
        src_rows = by_source[source]
        n_total = len(src_rows)
        n_ok = sum(1 for r in src_rows if str(r.get("status")) == "ok")
        n_pass = sum(1 for r in src_rows if str(r.get("decision_org")) == "Pass")
        n_failure_detected = sum(1 for r in src_rows if bool(r.get("fp_failure_detected")))
        mode_counts: dict[str, int] = {}
        for r in src_rows:
            mode = str(r.get("fp_mode_classifier") or r.get("mode_classifier") or "unknown")
            mode_counts[mode] = mode_counts.get(mode, 0) + 1

        detailed.extend(
            [
                f"## 1) Source `{source}`",
                "",
                f"- cases: `{n_total}`",
                f"- status_ok: `{n_ok}`",
                f"- decision_pass: `{n_pass}`",
                f"- failure_detected: `{n_failure_detected}`",
                f"- mode_counts: `{mode_counts}`",
                "",
                "| case | status | id_score | fp_score_field | fp_score_org | decision_org | fp_mode_classifier | fp_failure_detected | fp_mask_available | fp_mask_is_synthetic | fp_mask_evidence_source | fp_mask_attempts_are_real | fp_mode_evidence_missing | undetermined_reason | fp_mask_frames_seen | fp_tail_samples | fp_mask_update_attempts_observed | fp_mask_update_events | fp_mask_update_event_frac | S_morph | S_edge | Rg_tail_cv | Aq_tail_cv | Hn_shortfall | Rg_tail | Aq_tail | Hn_tail | ring_tail | R_M_tail | mask_churn_tail | mask_churn_fullrun_mean | mask_churn_max | corr_RM_Rg_full | slope_RM_full | slope_RM_tail | slope_Rg_full | slope_Rg_tail | corr_RM_lag1_Rg_full | corr_RM_lag2_Rg_full | corr_RM_lag5_Rg_full | delta_Rg_after_update_mean | delta_RM_at_update_mean | mask_update_event_count_from_churn | mask_update_steps_str | delta_RM_per_update_str | delta_Rg_per_update_str | delta_RM_update_min | delta_RM_update_max | delta_RM_update_mean | delta_RM_update_mean_abs | delta_RM_update_mean_signed | delta_RM_update_frac_negative | delta_RM_update_frac_positive | delta_Rg_update_mean | delta_Rg_update_mean_given_RM_shrink | contractile_evidence | margin_Rg | margin_Aq | margin_score_org |",
                "|---|---|---:|---:|---:|---|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )

        def _fnum(value: Any) -> float:
            if value is None:
                return float("nan")
            try:
                return float(value)
            except Exception:
                return float("nan")

        for row in src_rows:
            detailed.append(
                f"| {row.get('case')} | {row.get('status')} | "
                f"{_fnum(row.get('id_score')):.6g} | "
                f"{_fnum(row.get('fp_score_field')):.6g} | "
                f"{_fnum(row.get('fp_score_org')):.6g} | "
                f"{row.get('decision_org')} | "
                f"{row.get('fp_mode_classifier')} | "
                f"{row.get('fp_failure_detected')} | "
                f"{row.get('fp_mask_available')} | "
                f"{row.get('fp_mask_is_synthetic')} | "
                f"{row.get('fp_mask_evidence_source')} | "
                f"{row.get('fp_mask_attempts_are_real')} | "
                f"{row.get('fp_mode_evidence_missing')} | "
                f"{row.get('undetermined_reason')} | "
                f"{_fnum(row.get('fp_mask_frames_seen')):.6g} | "
                f"{_fnum(row.get('fp_tail_samples')):.6g} | "
                f"{_fnum(row.get('fp_mask_update_attempts_observed')):.6g} | "
                f"{_fnum(row.get('fp_mask_update_events')):.6g} | "
                f"{_fnum(row.get('fp_mask_update_event_frac')):.6g} | "
                f"{_fnum(row.get('S_morph')):.6g} | "
                f"{_fnum(row.get('S_edge')):.6g} | "
                f"{_fnum(row.get('Rg_tail_cv')):.6g} | "
                f"{_fnum(row.get('Aq_tail_cv')):.6g} | "
                f"{_fnum(row.get('Hn_shortfall')):.6g} | "
                f"{_fnum(row.get('Rg_tail_median')):.6g} | "
                f"{_fnum(row.get('Aq_tail_median')):.6g} | "
                f"{_fnum(row.get('Hn_tail_median')):.6g} | "
                f"{_fnum(row.get('ring_tail_median')):.6g} | "
                f"{_fnum(row.get('R_M_tail_median')):.6g} | "
                f"{_fnum(row.get('mask_churn_tail_median')):.6g} | "
                f"{_fnum(row.get('mask_churn_fullrun_mean')):.6g} | "
                f"{_fnum(row.get('mask_churn_max')):.6g} | "
                f"{_fnum(row.get('corr_RM_Rg_full')):.6g} | "
                f"{_fnum(row.get('slope_RM_full')):.6g} | "
                f"{_fnum(row.get('slope_RM_tail')):.6g} | "
                f"{_fnum(row.get('slope_Rg_full')):.6g} | "
                f"{_fnum(row.get('slope_Rg_tail')):.6g} | "
                f"{_fnum(row.get('corr_RM_lag1_Rg_full')):.6g} | "
                f"{_fnum(row.get('corr_RM_lag2_Rg_full')):.6g} | "
                f"{_fnum(row.get('corr_RM_lag5_Rg_full')):.6g} | "
                f"{_fnum(row.get('delta_Rg_after_update_mean')):.6g} | "
                f"{_fnum(row.get('delta_RM_at_update_mean')):.6g} | "
                f"{_fnum(row.get('mask_update_event_count_from_churn')):.6g} | "
                f"{row.get('mask_update_steps_str')} | "
                f"{row.get('delta_RM_per_update_str')} | "
                f"{row.get('delta_Rg_per_update_str')} | "
                f"{_fnum(row.get('delta_RM_update_min')):.6g} | "
                f"{_fnum(row.get('delta_RM_update_max')):.6g} | "
                f"{_fnum(row.get('delta_RM_update_mean')):.6g} | "
                f"{_fnum(row.get('delta_RM_update_mean_abs')):.6g} | "
                f"{_fnum(row.get('delta_RM_update_mean_signed')):.6g} | "
                f"{_fnum(row.get('delta_RM_update_frac_negative')):.6g} | "
                f"{_fnum(row.get('delta_RM_update_frac_positive')):.6g} | "
                f"{_fnum(row.get('delta_Rg_update_mean')):.6g} | "
                f"{_fnum(row.get('delta_Rg_update_mean_given_RM_shrink')):.6g} | "
                f"{_fnum(row.get('contractile_evidence')):.6g} | "
                f"{_fnum(row.get('margin_Rg_gate')):.6g} | "
                f"{_fnum(row.get('margin_Aq_gate')):.6g} | "
                f"{_fnum(row.get('margin_score_org')):.6g} |"
            )

        detailed.extend(
            [
                "",
                "### Case Artifacts",
                "",
                "| case | organism_report | field_report | classifier_json | organism_scores |",
                "|---|---|---|---|---|",
            ]
        )
        for row in src_rows:
            detailed.append(
                f"| {row.get('case')} | "
                f"`{row.get('artifact_organism_report')}` | "
                f"`{row.get('artifact_field_report')}` | "
                f"`{row.get('artifact_classifier_json')}` | "
                f"`{row.get('artifact_organism_scores_json')}` |"
            )
        detailed.append("")

    detailed.extend(
        [
            "## 2) Summary Artifacts",
            "",
            f"- `summary.json`: `{summary_json}`",
            f"- `summary.tsv`: `{summary_tsv}`",
            f"- `summary_C_direct.tsv`: `{summary_tsv_c_direct}`",
            f"- `summary_J_proxy.tsv`: `{summary_tsv_j_proxy}`",
            f"- `summary.md`: `{summary_md}`",
        ]
    )
    summary_detailed_md.write_text("\n".join(detailed), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Run Paper-13B field-persistence ablation matrix and emit classifier/composite summaries.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--python-bin", type=str, default="./venv/bin/python")
    ap.add_argument("--sim-script", type=str, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)

    ap.add_argument("--steps", type=int, default=600)
    ap.add_argument("--nx", type=int, default=256)
    ap.add_argument("--ny", type=int, default=256)
    ap.add_argument("--dx", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--snapshot-interval", type=int, default=50)
    ap.add_argument("--storage-mode", choices=["memory", "disk"], default="memory")
    ap.add_argument("--field-interval", type=int, default=50)
    ap.add_argument("--field-downsample", type=int, default=2)

    ap.add_argument("--sim-extra-args", type=str, default="")
    ap.add_argument("--collect-animation", action="store_true")
    ap.add_argument("--animation-name", type=str, default="simulation_output.mp4")

    ap.add_argument("--domain-modes", type=str, default="fixed,adaptive")
    ap.add_argument("--nonlocal-modes", type=str, default="off,on")
    ap.add_argument("--adaptive-min-radius-args", type=str, default="")
    ap.add_argument("--adaptive-inertia-args", type=str, default="")
    ap.add_argument("--fixed-homeostasis-args", type=str, default="")
    ap.add_argument("--fixed-curvature-args", type=str, default="")
    ap.add_argument("--extra-case", action="append", default=[], help="Custom case in NAME::'args' form")

    ap.add_argument("--delta-values", type=str, default="", help="Optional comma list, e.g. '0.01,0.02'")
    ap.add_argument("--delta-flag", type=str, default="--beta-delta", help="Flag used with each delta value")

    ap.add_argument("--support-mode", choices=["topq", "tau"], default="topq")
    ap.add_argument("--support-q", type=float, default=0.05)
    ap.add_argument("--support-tau", type=float, default=0.0)
    ap.add_argument("--tail-fraction", type=float, default=0.25)
    ap.add_argument("--boundary-radius", type=int, default=1)

    ap.add_argument("--rg-min", type=float, default=8.0)
    ap.add_argument("--aq-min", type=float, default=0.03)
    ap.add_argument("--score-org-min", type=float, default=0.0)
    ap.add_argument("--ids-min", type=int, default=2)
    ap.add_argument("--ids-max", type=int, default=20)

    ap.add_argument("--continue-on-error", action="store_true", help="Continue remaining cases after failures")
    args = ap.parse_args()

    root_dir = Path(__file__).resolve().parents[2]
    sim_script = _canonicalize_sim_script(args.sim_script, root_dir)
    out_dir = args.out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    run_active_script = root_dir / "experiments/scripts/run_active.py"
    extract_script = root_dir / "experiments/scripts/extract_field_persistence.py"
    classify_script = root_dir / "experiments/scripts/classify_field_failure_mode.py"
    organism_script = root_dir / "experiments/scripts/score_organism_persistence.py"
    for p in (run_active_script, extract_script, classify_script, organism_script):
        if not p.exists():
            raise FileNotFoundError(f"Missing script: {p}")

    cases = _build_cases(args)
    delta_values = _parse_csv(args.delta_values)
    if not delta_values:
        delta_values = [""]

    rows: list[dict[str, Any]] = []
    for case in cases:
        for delta in delta_values:
            case_name = case["name"] if not delta else f"{case['name']}-delta-{_slug(delta)}"
            case_dir = out_dir / case_name
            case_dir.mkdir(parents=True, exist_ok=True)

            run_args = case["sim_args"]
            if args.sim_extra_args.strip():
                run_args = f"{args.sim_extra_args.strip()} {run_args}".strip()
            if delta:
                run_args = f"{run_args} {args.delta_flag} {delta}".strip()

            row: dict[str, Any] = {
                "case": case_name,
                "status": "ok",
                "error": "",
                "domain_mode": case["domain_mode"],
                "nonlocal_mode": case["nonlocal_mode"],
                "intervention": case["intervention"],
                "delta_value": delta if delta else None,
                "artifact_dir": str(case_dir),
            }
            try:
                run_cmd = [
                    args.python_bin,
                    str(run_active_script),
                    "--python-bin",
                    args.python_bin,
                    "--sim-script",
                    sim_script,
                    "--out-dir",
                    str(case_dir),
                    "--steps",
                    str(args.steps),
                    "--nx",
                    str(args.nx),
                    "--ny",
                    str(args.ny),
                    "--dx",
                    str(args.dx),
                    "--seed",
                    str(args.seed),
                    "--snapshot-interval",
                    str(args.snapshot_interval),
                    "--storage-mode",
                    args.storage_mode,
                    "--field-interval",
                    str(args.field_interval),
                    "--field-downsample",
                    str(args.field_downsample),
                    "--sim-extra-args",
                    run_args,
                    "--score-persistence",
                    "--ids-min",
                    str(args.ids_min),
                    "--ids-max",
                    str(args.ids_max),
                ]
                if args.collect_animation:
                    run_cmd.extend(["--collect-animation", "--animation-name", args.animation_name])
                _run(run_cmd, cwd=root_dir, log_path=case_dir / "step_run_active.log")

                extract_cmd = [
                    args.python_bin,
                    str(extract_script),
                    "--artifact-dir",
                    str(case_dir),
                    "--support-mode",
                    args.support_mode,
                    "--support-q",
                    str(args.support_q),
                    "--support-tau",
                    str(args.support_tau),
                    "--tail-fraction",
                    str(args.tail_fraction),
                    "--boundary-radius",
                    str(args.boundary_radius),
                ]
                _run(extract_cmd, cwd=root_dir, log_path=case_dir / "step_extract.log")

                classify_cmd = [
                    args.python_bin,
                    str(classify_script),
                    "--artifact-dir",
                    str(case_dir),
                    "--update-field-scores",
                    "--emit-report",
                ]
                _run(classify_cmd, cwd=root_dir, log_path=case_dir / "step_classify.log")

                organism_cmd = [
                    args.python_bin,
                    str(organism_script),
                    "--artifact-dir",
                    str(case_dir),
                    "--tail-fraction",
                    str(args.tail_fraction),
                    "--rg-min",
                    str(args.rg_min),
                    "--aq-min",
                    str(args.aq_min),
                    "--score-org-min",
                    str(args.score_org_min),
                    "--emit-report",
                ]
                _run(organism_cmd, cwd=root_dir, log_path=case_dir / "step_score_organism.log")

                field_scores = _load_json(case_dir / "field_scores.json")
                organism_scores = _load_json(case_dir / "organism_scores.json")
                components = organism_scores.get("components", {})
                if not isinstance(components, dict):
                    components = {}
                classifier = organism_scores.get("classifier_block", {})
                classifier_details = classifier.get("details") if isinstance(classifier, dict) else {}
                classifier_features = (
                    classifier_details.get("features") if isinstance(classifier_details, dict) else {}
                )
                classifier_event_audit = (
                    classifier_details.get("event_audit") if isinstance(classifier_details, dict) else {}
                )
                if not isinstance(classifier_event_audit, dict):
                    classifier_event_audit = {}
                metrics_tail = (organism_scores.get("field_block") or {}).get("metrics_tail") or {}
                rm_update_list = _to_float_list(classifier_event_audit.get("delta_RM_per_update"))
                rg_update_list = _to_float_list(classifier_event_audit.get("delta_Rg_per_update"))
                update_steps = _to_int_list(classifier_event_audit.get("mask_update_steps"))
                rm_eps = 1e-9
                rm_update_count = len(rm_update_list)
                rm_update_mean_signed = _safe_stat(rm_update_list, "mean")
                rm_update_abs_list = [abs(v) for v in rm_update_list]
                rm_update_mean_abs = _safe_stat(rm_update_abs_list, "mean")
                rm_update_frac_negative = (
                    float(sum(1 for v in rm_update_list if v < -rm_eps)) / float(rm_update_count)
                    if rm_update_count > 0
                    else float("nan")
                )
                rm_update_frac_positive = (
                    float(sum(1 for v in rm_update_list if v > rm_eps)) / float(rm_update_count)
                    if rm_update_count > 0
                    else float("nan")
                )
                rg_when_rm_shrink = [rg for rm, rg in zip(rm_update_list, rg_update_list) if rm < -rm_eps]
                contractile_evidence = (
                    max(0.0, -rm_update_mean_signed) * rm_update_frac_negative
                    if (rm_update_mean_signed == rm_update_mean_signed)
                    and (rm_update_frac_negative == rm_update_frac_negative)
                    else float("nan")
                )
                fp_mask_frames_seen_raw = field_scores.get("fp_mask_frames_seen")
                fp_mask_update_attempts_observed = None
                try:
                    if fp_mask_frames_seen_raw is not None:
                        fp_mask_update_attempts_observed = max(0, int(float(fp_mask_frames_seen_raw)) - 1)
                except Exception:
                    fp_mask_update_attempts_observed = None
                fp_mask_available = field_scores.get("fp_mask_available")
                fp_mask_is_synthetic = field_scores.get("fp_mask_is_synthetic")
                fp_mask_evidence_source = field_scores.get("fp_mask_evidence_source")
                if isinstance(classifier, dict):
                    details = classifier.get("details")
                    if isinstance(details, dict):
                        if fp_mask_available is None:
                            fp_mask_available = details.get("fp_mask_available")
                        if fp_mask_is_synthetic is None:
                            fp_mask_is_synthetic = details.get("fp_mask_is_synthetic")
                        if fp_mask_evidence_source is None:
                            fp_mask_evidence_source = details.get("fp_mask_evidence_source")
                row.update(
                    {
                        "source_field": (organism_scores.get("field_block") or {}).get("source_field"),
                        "data_source_field": (organism_scores.get("field_block") or {}).get("source_field"),
                        "score_id": organism_scores.get("score_id"),
                        "score_field": organism_scores.get("score_field"),
                        "score_org": organism_scores.get("score_org"),
                        "id_score": organism_scores.get("score_id"),
                        "fp_data_source_field": (organism_scores.get("field_block") or {}).get("source_field"),
                        "fp_score_field": organism_scores.get("score_field"),
                        "fp_score_org": organism_scores.get("score_org"),
                        "decision_org": organism_scores.get("decision_org"),
                        "hard_gate_pass": organism_scores.get("hard_gate_pass"),
                        "mode_classifier": classifier.get("mode"),
                        "fp_mode_classifier": classifier.get("mode"),
                        "fp_failure_detected": classifier.get(
                            "fp_failure_detected", classifier_details.get("fp_failure_detected")
                        ),
                        "fp_mask_available": fp_mask_available,
                        "fp_mask_is_synthetic": fp_mask_is_synthetic,
                        "fp_mask_evidence_source": fp_mask_evidence_source,
                        "fp_mask_attempts_are_real": bool(fp_mask_evidence_source == "telemetry"),
                        "fp_mode_evidence_missing": classifier_details.get("fp_mode_evidence_missing"),
                        "undetermined_reason": classifier_details.get("undetermined_reason"),
                        "fp_mask_frames_seen": fp_mask_frames_seen_raw,
                        "fp_tail_samples": classifier_details.get(
                            "fp_tail_samples", field_scores.get("fp_tail_samples")
                        ),
                        "fp_mask_update_attempts_observed": fp_mask_update_attempts_observed,
                        "fp_mask_update_events": field_scores.get("fp_mask_update_events"),
                        "fp_mask_update_event_frac": field_scores.get("fp_mask_update_event_frac"),
                        "S_morph": components.get("S_morph"),
                        "S_edge": components.get("S_edge"),
                        "Rg_tail_cv": components.get("Rg_tail_cv"),
                        "Aq_tail_cv": components.get("Aq_tail_cv"),
                        "Hn_shortfall": components.get("Hn_shortfall"),
                        "mask_churn_fullrun_mean": classifier_features.get("mask_churn_fullrun_mean"),
                        "mask_churn_max": classifier_features.get("mask_churn_max"),
                        "corr_RM_Rg_full": classifier_features.get("corr_RM_Rg_full"),
                        "slope_RM_full": classifier_features.get("slope_RM_full"),
                        "slope_RM_tail": classifier_features.get("slope_RM_tail"),
                        "slope_Rg_full": classifier_features.get("slope_Rg_full"),
                        "slope_Rg_tail": classifier_features.get("slope_Rg_tail"),
                        "corr_RM_lag1_Rg_full": classifier_features.get("corr_RM_lag1_Rg_full"),
                        "corr_RM_lag2_Rg_full": classifier_features.get("corr_RM_lag2_Rg_full"),
                        "corr_RM_lag5_Rg_full": classifier_features.get("corr_RM_lag5_Rg_full"),
                        "delta_Rg_after_update_mean": classifier_features.get("delta_Rg_after_update_mean"),
                        "delta_RM_at_update_mean": classifier_features.get("delta_RM_at_update_mean"),
                        "mask_update_event_count_from_churn": classifier_features.get(
                            "mask_update_event_count_from_churn"
                        ),
                        "mask_update_steps_str": _format_list_compact(update_steps, max_items=6),
                        "delta_RM_per_update_str": _format_list_compact(rm_update_list, max_items=6),
                        "delta_Rg_per_update_str": _format_list_compact(rg_update_list, max_items=6),
                        "delta_RM_update_min": _safe_stat(rm_update_list, "min"),
                        "delta_RM_update_max": _safe_stat(rm_update_list, "max"),
                        "delta_RM_update_mean": rm_update_mean_signed,
                        "delta_RM_update_mean_abs": rm_update_mean_abs,
                        "delta_RM_update_mean_signed": rm_update_mean_signed,
                        "delta_RM_update_frac_negative": rm_update_frac_negative,
                        "delta_RM_update_frac_positive": rm_update_frac_positive,
                        "delta_Rg_update_mean": _safe_stat(rg_update_list, "mean"),
                        "delta_Rg_update_mean_given_RM_shrink": _safe_stat(rg_when_rm_shrink, "mean"),
                        "contractile_evidence": contractile_evidence,
                        "classifier_confidence": classifier.get("confidence"),
                        "Rg_tail_median": metrics_tail.get("Rg_median"),
                        "Aq_tail_median": metrics_tail.get("Aq_median"),
                        "Hn_tail_median": metrics_tail.get("Hn_median"),
                        "ring_tail_median": metrics_tail.get("ring_median"),
                        "R_M_tail_median": metrics_tail.get("R_M_median"),
                        "mask_churn_tail_median": metrics_tail.get("mask_churn_median"),
                        "margin_Rg_gate": (organism_scores.get("margins") or {}).get("margin_Rg_gate"),
                        "margin_Aq_gate": (organism_scores.get("margins") or {}).get("margin_Aq_gate"),
                        "margin_score_org": (organism_scores.get("margins") or {}).get("margin_score_org"),
                        "artifact_organism_report": str(case_dir / "organism_report.md"),
                        "artifact_field_report": str(case_dir / "field_report.md"),
                        "artifact_classifier_json": str(case_dir / "classifier.json"),
                        "artifact_organism_scores_json": str(case_dir / "organism_scores.json"),
                    }
                )
                if not row.get("source_field"):
                    row["source_field"] = field_scores.get("source_field")
                if not row.get("data_source_field"):
                    row["data_source_field"] = row.get("source_field")
                if not row.get("fp_data_source_field"):
                    row["fp_data_source_field"] = row.get("data_source_field")
                if row.get("fp_mask_evidence_source") is None:
                    row["fp_mask_evidence_source"] = "none"
            except Exception as exc:
                row["status"] = "error"
                row["error"] = str(exc)
                if not args.continue_on_error:
                    rows.append(row)
                    _write_summary(out_dir, rows)
                    raise
            rows.append(row)
            print(
                f"[field_ablation] case={case_name} status={row['status']} "
                f"score_org={row.get('score_org')}"
            )

    _write_summary(out_dir, rows)
    print(f"[field_ablation] summary={out_dir / 'summary.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
