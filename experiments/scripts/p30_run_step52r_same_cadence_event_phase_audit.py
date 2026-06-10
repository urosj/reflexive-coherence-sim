#!/usr/bin/env python3
"""P30 Step 52R: same-cadence event-phase audit."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52M_SUMMARY = (
    ROOT
    / "outputs/p30/step52m-native-ca1-to-selector-maturation-path-audit-v1"
    / "p30_step52m_native_ca1_to_selector_maturation_path_audit_summary.json"
)
SOURCE_52Q_SUMMARY = (
    ROOT
    / "outputs/p30/step52q-rc-cadence-regime-validity-classifier-v1"
    / "p30_step52q_rc_cadence_regime_validity_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52r-same-cadence-event-phase-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52r_same_cadence_event_phase_audit_summary_v1.json"


INTRO = """\
Step 52R audits the locked baseline under the same RC cadence.

After 52Q, domain_adapt_interval is protected: slowing it would change the
RC regime rather than naturalize the same surface. 52R therefore inspects the
existing baseline telemetry at domain_adapt_interval=50 and asks how CA1,
selector competence, split eligibility, spark proxy surface, and domain-update
phase are actually arranged.

This is observation-first and analysis-only. It does not propose a new CUDA
row, and it does not treat split telemetry, spark proxy activity, or witness
events as promoted identity/basin evidence.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit Step 52 same-cadence event phases in the locked baseline.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52m-summary", type=Path, default=SOURCE_52M_SUMMARY)
    parser.add_argument("--source-52q-summary", type=Path, default=SOURCE_52Q_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52r_same_cadence_event_phase_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _baseline_run(summary_52e: dict[str, Any]) -> dict[str, Any]:
    for row in summary_52e.get("prepare_runs") or []:
        if row.get("load_id") == "52E_baseline_exact_c0_ring6_cap30":
            return row
    raise ValueError("52E baseline prepare run not found")


def _event_rows(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            step = record.get("step")
            if step is None:
                continue
            rows.append(
                {
                    "step": int(step),
                    "homeostat_enabled": float(record.get("homeostat_enabled") or 0.0),
                    "domain_scale_policy": float(record.get("domain_scale_policy") or 0.0),
                    "domain_scale_used": float(record.get("domain_scale_used") or 0.0),
                    "domain_cap_hit": float(record.get("domain_cap_hit") or 0.0),
                    "spark_proxy_direct_force_l1": float(record.get("spark_proxy_direct_force_l1") or 0.0),
                    "spark_proxy_interface_concentration": float(
                        record.get("spark_proxy_interface_concentration") or 0.0
                    ),
                    "normal_form_witness_sampled": bool(record.get("normal_form_witness_sampled")),
                    "normal_form_authoritative_candidate_count": int(
                        record.get("normal_form_authoritative_candidate_count") or 0
                    ),
                    "normal_form_authoritative_fit_ok": bool(record.get("normal_form_authoritative_fit_ok")),
                    "appendix_c_split_status": str(record.get("appendix_c_split_status") or "none"),
                    "appendix_c_split_reason": str(record.get("appendix_c_split_reason") or ""),
                    "appendix_c_split_prepare_hash_present": bool(record.get("appendix_c_split_prepare_hash")),
                }
            )
    return rows


def _group_bands(steps: list[int]) -> list[dict[str, Any]]:
    if not steps:
        return []
    ordered = sorted(set(int(step) for step in steps))
    bands: list[list[int]] = [[ordered[0]]]
    for step in ordered[1:]:
        if step == bands[-1][-1] + 10:
            bands[-1].append(step)
        else:
            bands.append([step])
    return [{"start": band[0], "end": band[-1], "steps": band, "length": len(band)} for band in bands]


def _nearest_domain_phase(step: int, update_steps: list[int]) -> dict[str, int | None]:
    prev = max((item for item in update_steps if item <= step), default=None)
    nxt = min((item for item in update_steps if item >= step), default=None)
    return {
        "previous_domain_update": prev,
        "next_domain_update": nxt,
        "steps_since_previous_update": None if prev is None else step - prev,
        "steps_until_next_update": None if nxt is None else nxt - step,
    }


def _phase_table(
    event_by_step: dict[int, dict[str, Any]],
    path_by_step: dict[int, dict[str, Any]],
    update_steps: list[int],
    selected_steps: list[int],
) -> list[dict[str, Any]]:
    table = []
    for step in selected_steps:
        event = event_by_step.get(step, {})
        path = path_by_step.get(step, {})
        table.append(
            {
                "step": step,
                **_nearest_domain_phase(step, update_steps),
                "domain_update_step": bool(event.get("homeostat_enabled") == 1.0),
                "split_status": event.get("appendix_c_split_status"),
                "split_reason": event.get("appendix_c_split_reason"),
                "split_prepare_hash_present": event.get("appendix_c_split_prepare_hash_present"),
                "spark_proxy_interface_concentration": event.get("spark_proxy_interface_concentration"),
                "spark_proxy_direct_force_l1": event.get("spark_proxy_direct_force_l1"),
                "normal_form_candidate_count": event.get("normal_form_authoritative_candidate_count"),
                "normal_form_fit_ok": event.get("normal_form_authoritative_fit_ok"),
                "field_focus_fraction": path.get("field_focus_fraction"),
                "selector_fraction": path.get("selector_fraction"),
                "selector_competent": path.get("selector_competent"),
                "component_alignment_class": path.get("alignment_class"),
            }
        )
    return table


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52m = args.source_52m_summary if args.source_52m_summary.is_absolute() else ROOT / args.source_52m_summary
    source_52q = args.source_52q_summary if args.source_52q_summary.is_absolute() else ROOT / args.source_52q_summary
    summary_52e = _load_json(source_52e)
    summary_52m = _load_json(source_52m)
    summary_52q = _load_json(source_52q)
    baseline = _baseline_run(summary_52e)
    hook_stream = ROOT / str(baseline["hook_stream"])
    events = _event_rows(hook_stream)
    event_by_step = {int(row["step"]): row for row in events}
    path_rows = (summary_52m.get("post_result_classification") or {}).get("path_rows") or []
    path_by_step = {int(row["prepare_step"]): row for row in path_rows}
    update_steps = [int(row["step"]) for row in events if float(row["homeostat_enabled"]) == 1.0]
    eligible_steps = [
        int(row["step"]) for row in events if row.get("appendix_c_split_status") == "execution_eligible"
    ]
    split_bands = _group_bands(eligible_steps)
    phase_steps = sorted(set([140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240, 250, 260, 270, 280, 290, 300, 310, 320, 330]))
    phase_table = _phase_table(event_by_step, path_by_step, update_steps, phase_steps)
    ca1_steps = (summary_52m.get("post_result_classification") or {}).get("ca1_bridge_steps") or []
    selector_steps = (summary_52m.get("post_result_classification") or {}).get("selector_competent_steps") or []
    band_classes = [
        {
            "band": [150, 190],
            "class": "pre_update_ca1_seedable_band",
            "evidence": "Split eligibility is present from 150-190 and includes the CA1 bridge at 190, but selector competence is absent.",
        },
        {
            "band": [200, 250],
            "class": "post_update_seedability_gap",
            "evidence": "After the domain update at 200, sampled rows through 250 are seedable_not_positive.",
        },
        {
            "band": [260, 320],
            "class": "late_selector_seedable_band_field_weakened",
            "evidence": "Split eligibility returns from 260-320 and selector competence appears from 280 onward, but field support is weakened.",
        },
    ]
    verdict = "step52r_same_cadence_two_band_event_phase_split_non_promoting"
    classification = "same_cadence_two_band_event_phase_split"
    checks = {
        "source_52q_protects_cadence": (summary_52q.get("post_result_classification") or {}).get("overall_class")
        == "rc_cadence_protected_timescale_boundary",
        "baseline_hook_stream_loaded": bool(events),
        "domain_update_schedule_detected": update_steps == [50, 100, 150, 200, 250, 300, 350],
        "ca1_step_present": ca1_steps == [190],
        "selector_steps_present": selector_steps == [280, 290, 300, 310, 320],
        "split_eligibility_bands_detected": split_bands
        == [
            {"start": 70, "end": 70, "steps": [70], "length": 1},
            {"start": 150, "end": 190, "steps": [150, 160, 170, 180, 190], "length": 5},
            {"start": 260, "end": 320, "steps": [260, 270, 280, 290, 300, 310, 320], "length": 7},
        ],
    }
    result = {
        "schema_name": "P30Step52RSameCadenceEventPhaseAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "domain_adapt_interval": 50,
            "domain_update_steps": update_steps,
            "split_eligibility_steps": eligible_steps,
            "split_eligibility_bands": split_bands,
            "split_status_counts": dict(Counter(row["appendix_c_split_status"] for row in events)),
            "split_reason_counts": dict(Counter(row["appendix_c_split_reason"] for row in events)),
            "ca1_bridge_steps": ca1_steps,
            "selector_competent_steps": selector_steps,
            "band_classes": band_classes,
            "phase_table": phase_table,
            "interpretation": (
                "The locked same-cadence baseline is not a single smooth CA1-to-selector maturation. It contains "
                "two useful split-eligible bands separated by a seedability gap: a pre-update CA1 band at 150-190 "
                "and a late selector band at 260-320 after field support has weakened."
            ),
            "method_decision": (
                "The next generator question is event-band coupling under the same RC cadence, not domain-cadence slowing."
            ),
            "next_step": {
                "step_id": "52S",
                "title": "Same-Cadence Event-Band Coupling Generator Design",
                "mode": "analysis_only_design",
                "purpose": (
                    "Define how a generator could couple the pre-update CA1 seedable band with the late selector "
                    "seedable band without changing protected cadence, support mass, or v22 PDE logic."
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52e_summary": _rel(source_52e),
            "source_52m_summary": _rel(source_52m),
            "source_52q_summary": _rel(source_52q),
            "baseline_hook_stream": _rel(hook_stream),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    table_path = out_root / f"{args.artifact_stem}_phase_table.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(table_path, phase_table)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52R - Same-Cadence Event-Phase Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Split-eligible bands: 70; 150-190; 260-320",
                "- CA1 bridge: 190",
                "- Selector competence: 280-320",
                "",
                "## Interpretation",
                "",
                result["post_result_classification"]["interpretation"],
                "",
            ]
        ),
    )
    config_path = args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config
    _write_json(config_path, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "split_bands": split_bands,
                "summary": _rel(summary_path),
                "next_step": "52S",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
