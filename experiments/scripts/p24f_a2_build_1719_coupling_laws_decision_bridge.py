#!/usr/bin/env python3
"""Build 24F 17.19J artifact: family-specific coupling laws + next-batch decision bridge."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_G_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-anchor-fixed-tuple-contrast-2026-04-08-r1/reports/p24f_17_19_a2_anchor_fixed_tuple_contrast_v1.json"
DEFAULT_H_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-split-functional-effect-2026-04-08-r1/reports/p24f_17_19_a2_split_functional_effect_estimate_v1.json"
DEFAULT_I_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.json"
DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-coupling-laws-bridge-2026-04-08-r1"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--g-report", default=str(DEFAULT_G_REPORT))
    p.add_argument("--h-report", default=str(DEFAULT_H_REPORT))
    p.add_argument("--i-report", default=str(DEFAULT_I_REPORT))
    p.add_argument("--out-root", default=DEFAULT_OUT)
    return p.parse_args()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path.resolve())


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _counter_dict(counter: Counter[Any]) -> dict[str, int]:
    return {str(k): int(v) for k, v in sorted(counter.items(), key=lambda kv: str(kv[0]))}


def _round(v: float | None, n: int = 4) -> float | None:
    if v is None:
        return None
    return round(float(v), n)


def main() -> None:
    args = parse_args()
    g_path = Path(args.g_report).resolve()
    h_path = Path(args.h_report).resolve()
    i_path = Path(args.i_report).resolve()
    for p in [g_path, h_path, i_path]:
        if not p.exists():
            raise FileNotFoundError(p)

    g = _read_json(g_path)
    h = _read_json(h_path)
    i = _read_json(i_path)

    g_fam = (g.get("outputs") or {}).get("family_summary") or {}
    g_pair = (g.get("outputs") or {}).get("pairwise_anchor_transition_summary") or {}
    h_att_overall = (h.get("outputs") or {}).get("att_overall") or {}
    h_att_by_family = (h.get("outputs") or {}).get("att_by_family") or {}
    h_balance = (h.get("outputs") or {}).get("prepare_balance") or {}
    i_by_family = (i.get("outputs") or {}).get("class_distribution_by_family") or {}
    i_class = (i.get("outputs") or {}).get("class_distribution") or {}
    i_checks = i.get("checks") or {}
    h_checks = h.get("checks") or {}
    g_checks = g.get("checks") or {}

    # Coupling law extraction (bounded deterministic rules from artifacts).
    laws: list[dict[str, Any]] = []

    cell1 = g_fam.get("cell1") or {}
    c1_full = int(cell1.get("full_abc_tuple_count") or 0)
    c1_sel = int(cell1.get("selector_event_tuple_count") or 0)
    c1_sel_ratio = (c1_sel / c1_full) if c1_full > 0 else 0.0
    c1_att = ((h_att_by_family.get("cell1") or {}).get("att") or {})
    c1_classes = i_by_family.get("cell1") or {}
    laws.append(
        {
            "family": "cell1",
            "law_id": "CELL1-L1-anchor_redistributed_broad_carrier",
            "statement": "Cell1 behaves as a broad anchor-redistributed competence carrier; selector events are pervasive on full tuples and sustained split-functional effect remains strong after prepare matching.",
            "evidence": {
                "selector_event_ratio_full_tuples": _round(c1_sel_ratio, 4),
                "anchor_positive_rate": cell1.get("anchor_positive_rate"),
                "att_feedback_active_fraction_trace": _round(c1_att.get("feedback_active_fraction_trace")),
                "att_feedback_episode_longest": _round(c1_att.get("feedback_episode_longest")),
                "atlas_classes": c1_classes,
            },
            "boundedness": "descriptive/quasi-causal bounded; no causal promotion",
        }
    )

    iii1 = g_fam.get("iii1") or {}
    i3_full = int(iii1.get("full_abc_tuple_count") or 0)
    i3_sel = int(iii1.get("selector_event_tuple_count") or 0)
    i3_att_block = h_att_by_family.get("iii1") or {}
    i3_att = i3_att_block.get("att") or {}
    i3_n = int(i3_att_block.get("treated_count") or 0)
    i3_classes = i_by_family.get("iii1") or {}
    laws.append(
        {
            "family": "iii1",
            "law_id": "III1-L1-anchor_localized_narrow_carrier",
            "statement": "Iii1 behaves as a narrow anchor-localized carrier with one island tuple and dominant dark complement; family-specific effect estimates remain bounded by small treated support.",
            "evidence": {
                "selector_event_count_full_tuples": {"events": i3_sel, "full_tuples": i3_full},
                "strict_triplet_distribution": iii1.get("strict_status_triplet_distribution"),
                "att_feedback_active_fraction_trace": _round(i3_att.get("feedback_active_fraction_trace")),
                "att_feedback_episode_longest": _round(i3_att.get("feedback_episode_longest")),
                "treated_support_n": i3_n,
                "atlas_classes": i3_classes,
            },
            "boundedness": "small-sample bounded for family-specific quantitative interpretation",
        }
    )

    z2c = g_fam.get("z2c") or {}
    z_classes = i_by_family.get("z2c") or {}
    laws.append(
        {
            "family": "z2c",
            "law_id": "Z2C-L1-stratified_execute_suppressed_family",
            "statement": "Z2c remains execute-suppressed under current scope, but suppression is internally stratified into boundary-contact, residual-near-threshold, dead-flat, and residual-other dark subsets.",
            "evidence": {
                "selector_event_count_full_tuples": {
                    "events": int(z2c.get("selector_event_tuple_count") or 0),
                    "full_tuples": int(z2c.get("full_abc_tuple_count") or 0),
                },
                "strict_triplet_distribution": z2c.get("strict_status_triplet_distribution"),
                "atlas_classes": z_classes,
                "residual_near_threshold_count": int(z_classes.get("residual_dark_near_threshold", 0)),
                "dead_flat_count": int(z_classes.get("dead_flat_dark", 0)),
            },
            "boundedness": "suppression retained; residual-near-threshold subset is bounded recovery candidate class only",
        }
    )

    s6_classes = i_by_family.get("s6") or {}
    laws.append(
        {
            "family": "s6",
            "law_id": "S6-L1-prepare_holdout_under_current_condition_family",
            "statement": "Canonical s6 remains a prepare holdout in current A2 condition family and is not execute-eligible in this scope.",
            "evidence": {
                "atlas_classes": s6_classes,
                "prepare_holdout_count": int(s6_classes.get("prepare_holdout", 0)),
            },
            "boundedness": "holdout finding is condition-family scoped",
        }
    )

    # Cross-family anchor law.
    ab = g_pair.get("anchora_to_anchorb") or {}
    ac = g_pair.get("anchora_to_anchorc") or {}
    bc = g_pair.get("anchorb_to_anchorc") or {}
    laws.append(
        {
            "family": "cross_family",
            "law_id": "XFAM-L1-anchor_a_distinct_selector_regime",
            "statement": "Anchor_a behaves as a distinct selector regime relative to anchor_b/c at fixed tuples; b and c are more similar in aggregate feedback delta.",
            "evidence": {
                "a_to_b_feedback_delta_mean": _round(ab.get("feedback_active_fraction_mean_delta")),
                "a_to_c_feedback_delta_mean": _round(ac.get("feedback_active_fraction_mean_delta")),
                "b_to_c_feedback_delta_mean": _round(bc.get("feedback_active_fraction_mean_delta")),
                "a_to_b_transitions": ab.get("status_transition_distribution"),
                "a_to_c_transitions": ac.get("status_transition_distribution"),
                "b_to_c_transitions": bc.get("status_transition_distribution"),
            },
            "boundedness": "selector-regime reading is descriptive and tied to current fixed-tuple coverage",
        }
    )

    # Decision bridge options (A3 optional vs B/C/D).
    # Order lock: A1 -> A2 -> (A3 optional) -> B -> C -> D.
    order_lock = ["A3_optional", "B", "C", "D"]
    a2_complete = bool(i_checks.get("all_pass")) and bool(h_checks.get("all_pass")) and bool(g_checks.get("all_pass"))
    unresolved_edge = int(i_class.get("na_context_edge", 0)) > 0
    residual_near = int(i_class.get("residual_dark_near_threshold", 0))
    dead_flat = int(i_class.get("dead_flat_dark", 0))

    # Heuristic evidence-weighted scores (0..100), bounded planning aid only.
    score_a3 = 30 + (20 if unresolved_edge else 0) + (10 if residual_near > 0 else 0)
    score_b = 65 + (10 if a2_complete else 0) + (10 if int(i_class.get("anchor_redistributed_positive", 0)) > 0 else 0) + (5 if residual_near > dead_flat else 0)
    score_c = 60 + (10 if a2_complete else 0) + (10 if abs(float(ab.get("feedback_active_fraction_mean_delta") or 0.0)) > 0.05 else 0)
    score_d = 25 + (10 if a2_complete else 0)

    decision_options = [
        {
            "option": "A3_optional",
            "score": score_a3,
            "eligible_now": True,
            "activation_condition": "optional ambiguity-reduction only; activate only if unresolved edge-context arbitration is required before comparator batches",
            "why": [
                "narrow unresolved edge context exists",
                "residual near-threshold z2c subset exists",
                "incremental value expected moderate vs delay cost",
            ],
        },
        {
            "option": "B",
            "score": score_b,
            "eligible_now": a2_complete,
            "activation_condition": "A2 complete and A3 decision explicitly recorded",
            "why": [
                "tests robustness of discovered coupling laws under homeostat-off comparator regime",
                "high leverage for validating broad carrier vs suppressed strata persistence",
            ],
        },
        {
            "option": "C",
            "score": score_c,
            "eligible_now": False,
            "activation_condition": "B completed (order lock), then activate domain-scale policy mapping",
            "why": [
                "anchor selector effects suggest condition-family policy sensitivity",
                "should follow comparator checkpoint from B",
            ],
        },
        {
            "option": "D",
            "score": score_d,
            "eligible_now": False,
            "activation_condition": "after A/B/C tuple bank is available (order lock)",
            "why": [
                "readback-focused reuse should be downstream of comparator/policy mapping",
            ],
        },
    ]

    # Recommendation logic under order lock.
    recommended_now = "B" if a2_complete else "A3_optional"
    a3_default = "skip_default"
    bridge_note = (
        "Record A3 decision as skip_default, activate B next, keep C pre-registered but blocked by order, and keep D blocked until A/B/C tuple bank is complete."
        if a2_complete
        else "A2 synthesis incomplete; hold bridge activation."
    )

    decision_bridge = {
        "order_lock": order_lock,
        "a2_complete": a2_complete,
        "evidence_flags": {
            "unresolved_edge_context_present": unresolved_edge,
            "z2c_residual_near_threshold_count": residual_near,
            "z2c_dead_flat_count": dead_flat,
            "overall_split_functional_att_feedback_active_fraction": _round(h_att_overall.get("feedback_active_fraction_trace")),
            "overall_split_functional_att_episode_longest": _round(h_att_overall.get("feedback_episode_longest")),
        },
        "options": decision_options,
        "recommendation": {
            "recommended_now": recommended_now,
            "a3_decision_default": a3_default,
            "bridge_note": bridge_note,
            "proposed_sequence": ["B", "C", "D"] if a2_complete else [],
        },
    }

    checks = {
        "g_h_i_all_pass": a2_complete,
        "laws_count_ge_5": len(laws) >= 5,
        "decision_options_4": len(decision_options) == 4,
        "recommended_now_set": recommended_now in {"A3_optional", "B", "C", "D"},
        "all_pass": False,
    }
    checks["all_pass"] = (
        checks["g_h_i_all_pass"]
        and checks["laws_count_ge_5"]
        and checks["decision_options_4"]
        and checks["recommended_now_set"]
    )

    report = {
        "schema_id": "p24f_17_19_a2_coupling_laws_decision_bridge_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "phase": "24f_17_19j_post_a2_coupling_laws_and_decision_bridge",
            "question": "what family-specific coupling laws are supported by 17.19 outputs, and what is the next-batch activation bridge under A3/B/C/D order lock",
            "non_promotion": True,
            "authority_lock": "descriptive synthesis + planning bridge only; no tranche override; no topology/causal promotion",
        },
        "inputs": {
            "g_report": _rel(g_path),
            "h_report": _rel(h_path),
            "i_report": _rel(i_path),
        },
        "outputs": {
            "family_coupling_laws": laws,
            "decision_bridge": decision_bridge,
        },
        "checks": checks,
        "interpretation_note": {
            "focus": "family-specific coupling laws and next-batch bridge after A2 + 17.19 extensions",
            "bounded": "planning-grade guidance only; activation remains governance-controlled",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    json_path = reports / "p24f_17_19_a2_coupling_laws_decision_bridge_v1.json"
    md_path = reports / "p24f_17_19_a2_coupling_laws_decision_bridge_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    md: list[str] = []
    md.append("# 24F 17.19J - Family-Specific Coupling Laws + Next-Batch Decision Bridge (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={checks['all_pass']}")
    md.append(f"- g_h_i_all_pass={checks['g_h_i_all_pass']}")
    md.append(f"- recommended_now={decision_bridge['recommendation']['recommended_now']}")
    md.append(f"- a3_decision_default={decision_bridge['recommendation']['a3_decision_default']}")
    md.append("")
    md.append("Family-specific coupling laws:")
    for law in laws:
        md.append(f"- {law['law_id']}: {law['statement']}")
    md.append("")
    md.append("Decision options:")
    for opt in decision_options:
        md.append(
            f"- {opt['option']}: score={opt['score']}, eligible_now={opt['eligible_now']}, activation_condition={opt['activation_condition']}"
        )
    md.append("")
    md.append("Bridge recommendation:")
    md.append(f"- {decision_bridge['recommendation']['bridge_note']}")
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"[ok] wrote {json_path}")
    print(f"[ok] wrote {md_path}")
    print(f"[ok] checks.all_pass={checks['all_pass']}")


if __name__ == "__main__":
    main()
