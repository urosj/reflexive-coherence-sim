#!/usr/bin/env python3
"""Build 24F-D0 tuple-ledger artifact from reuse-first C artifacts."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

MANIFEST_PATH = ROOT / "experiments/configs/p24f_c_condition_manifest_v1.json"
PREP_PATH = ROOT / "outputs/p22/S24f-c-prepare-dispatch-2026-04-09-r1/reports/p24f_c_prepare_executehash_eligibility_v1.json"
OUT_DIR = ROOT / "outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports"

EXEC_ROOT_TMPL = "outputs/p22/S24f-c-execute-{policy}_{anchor}-1000steps-2026-04-09-r1"


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path.resolve())


TUPLE_PACK = [
    # Core pack: z2c@anchorb
    {"tuple_id": 1, "bucket": "primary_z2c_anchorb", "family": "z2c", "anchor": "anchorb", "policy": "pc2_adapt030", "role": "dark_baseline"},
    {"tuple_id": 2, "bucket": "primary_z2c_anchorb", "family": "z2c", "anchor": "anchorb", "policy": "pc1_adapt015", "role": "recovered_positive"},
    {"tuple_id": 3, "bucket": "primary_z2c_anchorb", "family": "z2c", "anchor": "anchorb", "policy": "pc3_adapt045", "role": "recovered_positive"},
    {"tuple_id": 4, "bucket": "primary_z2c_anchorb", "family": "z2c", "anchor": "anchorb", "policy": "pc4_fixed000", "role": "recovered_positive"},
    # Holdout-to-unlock: s6
    {"tuple_id": 5, "bucket": "secondary_s6_unlock_contrast", "family": "s6", "anchor": "anchorb", "policy": "pc2_adapt030", "role": "dark_baseline"},
    {"tuple_id": 6, "bucket": "secondary_s6_unlock_contrast", "family": "s6", "anchor": "anchorb", "policy": "pc3_adapt045", "role": "unlocked_positive"},
    {"tuple_id": 7, "bucket": "secondary_s6_unlock_contrast", "family": "s6", "anchor": "anchorb", "policy": "pc4_fixed000", "role": "unlocked_positive"},
    {"tuple_id": 8, "bucket": "secondary_s6_unlock_contrast", "family": "s6", "anchor": "anchorc", "policy": "pc2_adapt030", "role": "dark_baseline"},
    {"tuple_id": 9, "bucket": "secondary_s6_unlock_contrast", "family": "s6", "anchor": "anchorc", "policy": "pc4_fixed000", "role": "unlocked_positive"},
    {"tuple_id": 10, "bucket": "secondary_s6_unlock_contrast", "family": "s6", "anchor": "anchorc", "policy": "pc3_adapt045", "role": "dark_neighbor_control"},
    {"tuple_id": 11, "bucket": "secondary_s6_unlock_contrast", "family": "s6", "anchor": "anchora", "policy": "pc2_adapt030", "role": "persistent_dark_comparator"},
    # Optional robust controls
    {"tuple_id": 12, "bucket": "optional_robust_controls", "family": "cell1", "anchor": "anchora", "policy": "pc2_adapt030", "role": "stable_positive_control"},
    {"tuple_id": 13, "bucket": "optional_robust_controls", "family": "iii1", "anchor": "anchora", "policy": "pc2_adapt030", "role": "stable_positive_control"},
]


def family_tag(family: str) -> str:
    return {
        "cell1": "l1_cell1_baseline",
        "s6": "l2_s6_canonical",
        "iii1": "l3_iii1_bridge",
        "z2c": "l4_z2c_negative",
    }[family]


def load_manifest() -> dict[str, Any]:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def load_prepare_map() -> dict[tuple[str, str, str], dict[str, Any]]:
    payload = json.loads(PREP_PATH.read_text(encoding="utf-8"))
    out: dict[tuple[str, str, str], dict[str, Any]] = {}
    for cell in payload["cells"]:
        policy = str(cell["policy_cell"])
        anchor = str(cell["anchor"])
        breakdown = cell["family_breakdown"]
        cases_by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for c in cell["cases"]:
            fam = str(c["family"])
            cases_by_family[fam].append(c)
        for family, b in breakdown.items():
            out[(family, anchor, policy)] = {
                "prepare_class": f"{int(b['non_empty_hash'])}/{int(b['total'])}",
                "non_empty_hash": int(b["non_empty_hash"]),
                "total": int(b["total"]),
                "cases": cases_by_family.get(family, []),
            }
    return out


def load_condition_index(manifest: dict[str, Any]) -> dict[tuple[str, str, str], dict[str, Any]]:
    out: dict[tuple[str, str, str], dict[str, Any]] = {}
    for c in manifest["conditions"]:
        key = (str(c["family_label"]), str(c["anchor_id"]), str(c["policy_cell_id"]))
        out[key] = c
    return out


def extract_execute_summary(family: str, anchor: str, policy: str) -> dict[str, Any]:
    exec_root = ROOT / EXEC_ROOT_TMPL.format(policy=policy, anchor=anchor)
    rows_path = exec_root / "reports/p22_j7_conservation_observer_closure_rows_v1.json"
    src_path = exec_root / "reports/p22_j7_custom_family_source_summary_v1.json"
    rows = json.loads(rows_path.read_text(encoding="utf-8"))["rows"]
    source_cases = json.loads(src_path.read_text(encoding="utf-8"))["cases"]
    by_name = {str(c["name"]): c for c in source_cases}

    tag = family_tag(family)
    fam_rows = [r for r in rows if tag in str(r.get("name") or "")]
    executed = [r for r in fam_rows if str(r.get("dt_hash") or "").strip()]
    split_positive = sum(1 for r in executed if float(r.get("split_executed_count") or 0.0) > 0.0)
    strict_class = "NA" if not executed else f"{split_positive}/{len(executed)}"

    run_rows: list[dict[str, Any]] = []
    for r in sorted(fam_rows, key=lambda x: str(x["name"])):
        name = str(r["name"])
        sc = by_name.get(name, {})
        run_rows.append(
            {
                "name": name,
                "dt_hash_present": bool(str(r.get("dt_hash") or "").strip()),
                "split_executed_count": int(r.get("split_executed_count") or 0),
                "feedback_active_fraction": float(r.get("feedback_active_fraction") or 0.0),
                "feedback_core_coupling_applied_fraction": float(
                    r.get("feedback_core_coupling_applied_fraction") or 0.0
                ),
                "cumulative_support_budget_used_max": float(r.get("cumulative_support_budget_used_max") or 0.0),
                "cumulative_daughter_count_max": float(r.get("cumulative_daughter_count_max") or 0.0),
                "divergence_report_id_hash": str(r.get("divergence_report_id_hash") or ""),
                "telemetry_path": sc.get("telemetry_path"),
                "stdout_stderr_log": sc.get("stdout_stderr_log"),
            }
        )

    fb_mean = (
        sum(float(r.get("feedback_active_fraction") or 0.0) for r in executed) / len(executed)
        if executed
        else 0.0
    )
    coupling_mean = (
        sum(float(r.get("feedback_core_coupling_applied_fraction") or 0.0) for r in executed) / len(executed)
        if executed
        else 0.0
    )
    return {
        "execute_root": rel(exec_root),
        "strict_split_class": strict_class,
        "executed_rows": len(executed),
        "split_positive_rows": split_positive,
        "feedback_active_fraction_mean": round(fb_mean, 6),
        "feedback_core_coupling_applied_fraction_mean": round(coupling_mean, 6),
        "run_rows": run_rows,
    }


def decision_for_bucket(bucket: str) -> tuple[str, str]:
    if bucket in {"primary_z2c_anchorb", "secondary_s6_unlock_contrast"}:
        return (
            "requires_intervention",
            "Policy-sensitive boundary tuple; intervention may be needed to test read-back causal contribution.",
        )
    return (
        "resolved_without_intervention",
        "Calibration control tuple; retain as robust reference unless primary/secondary reads remain ambiguous.",
    )


def intervention_question(tuple_entry: dict[str, str]) -> str:
    family = tuple_entry["family"]
    anchor = tuple_entry["anchor"]
    policy = tuple_entry["policy"]
    role = tuple_entry["role"]
    bucket = tuple_entry["bucket"]
    if bucket == "primary_z2c_anchorb":
        if role == "dark_baseline":
            return (
                "If read-back gain changes from 1.0, does the z2c/anchorb dark baseline "
                f"({policy}) stay dark or transition toward competence?"
            )
        return (
            "If read-back gain changes from 1.0, does recovered z2c/anchorb "
            f"({policy}) retain competence or collapse toward the dark baseline?"
        )
    if bucket == "secondary_s6_unlock_contrast":
        if role in {"dark_baseline", "dark_neighbor_control", "persistent_dark_comparator"}:
            return (
                "Can read-back gain perturbation convert dark s6 "
                f"({anchor}/{policy}, role={role}) into non-dark behavior?"
            )
        return (
            "Can read-back gain perturbation erase the s6 unlock at "
            f"{anchor}/{policy} and return it to dark behavior?"
        )
    return (
        "As a robust positive control, does changing read-back gain preserve class for "
        f"{family}/{anchor}/{policy}?"
    )


def build_md(payload: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# 24F-D0 tuple ledger (reuse-first, v1)")
    lines.append("")
    lines.append("Status:")
    lines.append(f"- `entries_total={payload['summary']['entries_total']}`")
    lines.append(f"- `requires_intervention={payload['summary']['requires_intervention']}`")
    lines.append(f"- `resolved_without_intervention={payload['summary']['resolved_without_intervention']}`")
    lines.append("")
    lines.append("## Tuple table")
    lines.append("| id | bucket | family | anchor | policy | role | prepare | execute | feedback_mean | decision | intervention_question |")
    lines.append("|---:|---|---|---|---|---|---:|---:|---:|---|---|")
    for e in payload["entries"]:
        lines.append(
            f"| {e['tuple_id']} | `{e['bucket']}` | `{e['family']}` | `{e['anchor']}` | `{e['policy_cell']}` | "
            f"`{e['role']}` | `{e['prepare']['prepare_class']}` | `{e['execute']['strict_split_class']}` | "
            f"{e['execute']['feedback_active_fraction_mean']:.3f} | `{e['d0_decision']}` | {e['intervention_question']} |"
        )
    lines.append("")
    lines.append("## Decision note")
    lines.append("- Primary (`z2c@anchorb`) and secondary (`s6` unlock-vs-dark) buckets are flagged `requires_intervention` by design.")
    lines.append("- Optional robust controls (`cell1`, `iii1`) are `resolved_without_intervention` calibration references.")
    lines.append("- Secondary bucket now includes explicit persistent-dark comparators (`s6/anchora/pc2_adapt030`, `s6/anchorc/pc3_adapt045`).")
    lines.append("- Baseline `beta_rb` is reused (`1.0`) from source campaigns; no new CUDA runs are included in this artifact.")
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest()
    cond_index = load_condition_index(manifest)
    prep_map = load_prepare_map()

    entries: list[dict[str, Any]] = []
    for t in TUPLE_PACK:
        key = (t["family"], t["anchor"], t["policy"])
        cond = cond_index[key]
        prep = prep_map[key]
        exe = extract_execute_summary(t["family"], t["anchor"], t["policy"])
        decision, reason = decision_for_bucket(t["bucket"])

        entries.append(
            {
                "tuple_id": t["tuple_id"],
                "bucket": t["bucket"],
                "family": t["family"],
                "anchor": t["anchor"],
                "policy_cell": t["policy"],
                "role": t["role"],
                "source": {
                    "campaign": "24F-C",
                    "condition_id": cond["condition_id"],
                    "domain_mode": cond["domain_mode"],
                    "domain_adapt_strength": cond["domain_adapt_strength"],
                    "domain_adapt_interval": cond["domain_adapt_interval"],
                    "spark_threshold_closure_slope": cond["spark_threshold_closure_slope"],
                    "packet_id": cond["packet_id"],
                    "init_field": cond["init_field"],
                    "readback_beta_rb_reused": 1.0,
                    "readback_beta_rb_source_note": "Reuse-first baseline from existing A/B/C artifacts; no new CUDA runs.",
                },
                "prepare": prep,
                "execute": exe,
                "d0_decision": decision,
                "d0_decision_reason": reason,
                "intervention_question": intervention_question(t),
            }
        )

    req = sum(1 for e in entries if e["d0_decision"] == "requires_intervention")
    res = sum(1 for e in entries if e["d0_decision"] == "resolved_without_intervention")
    payload = {
        "schema_id": "p24f_d0_tuple_ledger_v1",
        "generated_at_utc": now_utc(),
        "batch_id": "24f_d_readback_case_reuse_v1",
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "24f_d_reuse_first_tuple_ledger",
        },
        "inputs": {
            "condition_manifest_json": rel(MANIFEST_PATH),
            "prepare_eligibility_json": rel(PREP_PATH),
            "execute_root_template": EXEC_ROOT_TMPL,
        },
        "summary": {
            "entries_total": len(entries),
            "requires_intervention": req,
            "resolved_without_intervention": res,
        },
        "entries": entries,
    }

    json_path = OUT_DIR / "p24f_d0_tuple_ledger_v1.json"
    md_path = OUT_DIR / "p24f_d0_tuple_ledger_v1.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    md_path.write_text(build_md(payload), encoding="utf-8")
    print(f"wrote_json={rel(json_path)}")
    print(f"wrote_md={rel(md_path)}")
    print(f"entries_total={len(entries)} requires_intervention={req} resolved_without_intervention={res}")


if __name__ == "__main__":
    main()
