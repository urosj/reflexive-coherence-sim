#!/usr/bin/env python3
"""Build 24F-C (Section 19.12) domain-policy synthesis artifacts."""

from __future__ import annotations

import argparse
import csv
import glob
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PREP = ROOT / "outputs/p22/S24f-c-prepare-dispatch-2026-04-09-r1/reports/p24f_c_prepare_executehash_eligibility_v1.json"
DEFAULT_EXEC_GLOB = str(ROOT / "outputs/p22/S24f-c-execute-*-1000steps-2026-04-09-r1")
DEFAULT_DISPATCH = ROOT / "outputs/p22/S24f-c-execute-dispatch-2026-04-09-r1/logs/dispatch_summary.tsv"
DEFAULT_MANIFEST = ROOT / "experiments/configs/p24f_c_condition_manifest_v1.json"
DEFAULT_OUT = ROOT / "outputs/p22/S24f-c-19_12-policy-synthesis-2026-04-09-r1/reports"

POLICY_ORDER = ["pc1_adapt015", "pc2_adapt030", "pc3_adapt045", "pc4_fixed000"]
ANCHOR_ORDER = ["anchora", "anchorb", "anchorc"]
FAMILY_ORDER = ["cell1", "s6", "iii1", "z2c"]
BASELINE_POLICY = "pc2_adapt030"


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path.resolve())


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prepare-eligibility-json", type=Path, default=DEFAULT_PREP)
    p.add_argument("--execute-root-glob", default=DEFAULT_EXEC_GLOB)
    p.add_argument("--dispatch-summary-tsv", type=Path, default=DEFAULT_DISPATCH)
    p.add_argument("--condition-manifest-json", type=Path, default=DEFAULT_MANIFEST)
    p.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    return p.parse_args()


def class_score(class_label: str) -> float:
    if class_label == "NA":
        return -1.0
    if "/" not in class_label:
        return -1.0
    left, right = class_label.split("/", 1)
    try:
        num = float(left)
        den = float(right)
    except ValueError:
        return -1.0
    if den <= 0:
        return -1.0
    return num / den


def family_from_case_name(case_name: str) -> str:
    if "l1_cell1_baseline" in case_name:
        return "cell1"
    if "l2_s6_canonical" in case_name:
        return "s6"
    if "l3_iii1_bridge" in case_name:
        return "iii1"
    if "l4_z2c_negative" in case_name:
        return "z2c"
    return "unknown"


def load_prepare(prepare_json: Path) -> tuple[dict[tuple[str, str, str], dict[str, Any]], dict[str, Any]]:
    payload = json.loads(prepare_json.read_text(encoding="utf-8"))
    out: dict[tuple[str, str, str], dict[str, Any]] = {}
    for cell in payload.get("cells", []):
        pc = str(cell.get("policy_cell") or "")
        anchor = str(cell.get("anchor") or "")
        breakdown = cell.get("family_breakdown") or {}
        for fam, block in breakdown.items():
            total = int(block.get("total") or 0)
            non_empty = int(block.get("non_empty_hash") or 0)
            out[(pc, anchor, fam)] = {
                "total": total,
                "non_empty_hash": non_empty,
                "class": f"{non_empty}/{total}",
            }
    return out, payload


def load_execute(execute_glob: str) -> tuple[dict[tuple[str, str, str], dict[str, Any]], dict[str, Any]]:
    out: dict[tuple[str, str, str], dict[str, Any]] = {}
    roots = [Path(p) for p in sorted(glob.glob(execute_glob))]
    cell_pattern = re.compile(r"S24f-c-execute-(pc\d_[^-]+)-1000steps-\d{4}-\d{2}-\d{2}-r1")
    run_cells_found = 0
    run_rows_total = 0
    for root in roots:
        m = cell_pattern.search(root.name)
        if not m:
            continue
        slug = m.group(1)
        parts = slug.split("_")
        policy_cell = "_".join(parts[:2])
        anchor = "_".join(parts[2:])
        rows_path = root / "reports/p22_j7_conservation_observer_closure_rows_v1.json"
        if not rows_path.exists():
            continue
        rows = json.loads(rows_path.read_text(encoding="utf-8")).get("rows", [])
        run_cells_found += 1
        run_rows_total += len(rows)
        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in rows:
            fam = family_from_case_name(str(row.get("name") or ""))
            grouped[fam].append(row)
        for fam, fam_rows in grouped.items():
            executed_rows = [r for r in fam_rows if str(r.get("dt_hash") or "").strip()]
            executed = len(executed_rows)
            split_pos = sum(1 for r in executed_rows if float(r.get("split_executed_count") or 0.0) > 0.0)
            fb_mean = (
                sum(float(r.get("feedback_active_fraction") or 0.0) for r in executed_rows) / executed
                if executed
                else 0.0
            )
            class_label = "NA" if executed == 0 else f"{split_pos}/{executed}"
            out[(policy_cell, anchor, fam)] = {
                "rows_total": len(fam_rows),
                "executed_rows": executed,
                "split_positive_rows": split_pos,
                "feedback_active_fraction_mean": fb_mean,
                "class": class_label,
            }
    return out, {"run_cells_found": run_cells_found, "run_rows_total": run_rows_total}


def load_dispatch(dispatch_tsv: Path) -> dict[str, Any]:
    per_cell_last: dict[str, dict[str, str]] = {}
    with dispatch_tsv.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        for row in reader:
            cell = str(row.get("cell_slug") or "")
            if not cell:
                continue
            per_cell_last[cell] = row
    all_pass = bool(per_cell_last) and all(str(r.get("status") or "") == "pass" for r in per_cell_last.values())
    return {"per_cell_last": per_cell_last, "all_pass": all_pass}


def build_maps(
    prepare_map: dict[tuple[str, str, str], dict[str, Any]],
    execute_map: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    admissibility_map: dict[str, dict[str, dict[str, str]]] = {}
    strict_split_map: dict[str, dict[str, dict[str, str]]] = {}
    feedback_map: dict[str, dict[str, dict[str, float]]] = {}
    for fam in FAMILY_ORDER:
        admissibility_map[fam] = {}
        strict_split_map[fam] = {}
        feedback_map[fam] = {}
        for anchor in ANCHOR_ORDER:
            admissibility_map[fam][anchor] = {}
            strict_split_map[fam][anchor] = {}
            feedback_map[fam][anchor] = {}
            for pc in POLICY_ORDER:
                p = prepare_map.get((pc, anchor, fam), {})
                e = execute_map.get((pc, anchor, fam), {})
                admissibility_map[fam][anchor][pc] = str(p.get("class") or "NA")
                strict_split_map[fam][anchor][pc] = str(e.get("class") or "NA")
                feedback_map[fam][anchor][pc] = float(e.get("feedback_active_fraction_mean") or 0.0)
    return {
        "admissibility_map": admissibility_map,
        "strict_split_map": strict_split_map,
        "feedback_map": feedback_map,
    }


def build_transitions(
    prepare_map: dict[tuple[str, str, str], dict[str, Any]],
    execute_map: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    family_summary: dict[str, dict[str, int]] = {}
    for fam in FAMILY_ORDER:
        prep_shift = 0
        exec_shift = 0
        for anchor in ANCHOR_ORDER:
            base_p = str(prepare_map[(BASELINE_POLICY, anchor, fam)]["class"])
            base_e = str(execute_map[(BASELINE_POLICY, anchor, fam)]["class"])
            for pc in POLICY_ORDER:
                if pc == BASELINE_POLICY:
                    continue
                cur_p = str(prepare_map[(pc, anchor, fam)]["class"])
                cur_e = str(execute_map[(pc, anchor, fam)]["class"])
                if cur_p != base_p:
                    prep_shift += 1
                if cur_e != base_e:
                    exec_shift += 1
                if cur_p != base_p or cur_e != base_e:
                    entries.append(
                        {
                            "family": fam,
                            "anchor": anchor,
                            "policy_cell": pc,
                            "prepare_transition": f"{base_p}->{cur_p}",
                            "execute_transition": f"{base_e}->{cur_e}",
                            "feedback_delta_vs_baseline": round(
                                float(execute_map[(pc, anchor, fam)]["feedback_active_fraction_mean"])
                                - float(execute_map[(BASELINE_POLICY, anchor, fam)]["feedback_active_fraction_mean"]),
                                6,
                            ),
                        }
                    )
        family_summary[fam] = {"prepare_shift_count": prep_shift, "execute_shift_count": exec_shift}
    return {"entries": entries, "family_summary": family_summary}


def build_policy_sensitivity(
    prepare_map: dict[tuple[str, str, str], dict[str, Any]],
    execute_map: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for fam in FAMILY_ORDER:
        promote = 0
        suppress = 0
        fragility = 0
        null = 0
        for anchor in ANCHOR_ORDER:
            base_p = str(prepare_map[(BASELINE_POLICY, anchor, fam)]["class"])
            base_e = str(execute_map[(BASELINE_POLICY, anchor, fam)]["class"])
            base_fb = float(execute_map[(BASELINE_POLICY, anchor, fam)]["feedback_active_fraction_mean"])
            base_p_score = class_score(base_p)
            base_e_score = class_score(base_e)
            for pc in POLICY_ORDER:
                if pc == BASELINE_POLICY:
                    continue
                cur_p = str(prepare_map[(pc, anchor, fam)]["class"])
                cur_e = str(execute_map[(pc, anchor, fam)]["class"])
                cur_fb = float(execute_map[(pc, anchor, fam)]["feedback_active_fraction_mean"])
                cur_p_score = class_score(cur_p)
                cur_e_score = class_score(cur_e)
                improved = (cur_p_score > base_p_score) or (cur_e_score > base_e_score)
                worsened = (cur_p_score < base_p_score) or (cur_e_score < base_e_score)
                fragile = (cur_e == base_e) and (cur_e not in {"NA", "0/2"}) and ((cur_fb - base_fb) < -0.40)
                if improved and not worsened:
                    promote += 1
                elif worsened and not improved:
                    suppress += 1
                elif fragile and not improved and not worsened:
                    fragility += 1
                elif (improved and worsened) or (fragile and (improved or worsened)):
                    # Mixed directional response for this comparison point.
                    promote += int(improved)
                    suppress += int(worsened)
                    fragility += int(fragile)
                else:
                    null += 1

        if promote == 0 and suppress == 0 and fragility == 0:
            label = "null"
        elif promote > 0 and suppress == 0 and fragility == 0:
            label = "promote"
        elif suppress > 0 and promote == 0 and fragility == 0:
            label = "suppress"
        elif fragility > 0 and promote == 0 and suppress == 0:
            label = "fragility_increase"
        else:
            label = "mixed"

        rows.append(
            {
                "family": fam,
                "policy_sensitivity_label": label,
                "counts": {
                    "promote": promote,
                    "suppress": suppress,
                    "fragility_increase": fragility,
                    "null": null,
                },
            }
        )
    return {"rows": rows}


def build_retained_negatives(
    prepare_map: dict[tuple[str, str, str], dict[str, Any]],
    execute_map: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    retained: list[dict[str, Any]] = []
    for fam in FAMILY_ORDER:
        for anchor in ANCHOR_ORDER:
            for pc in POLICY_ORDER:
                p = prepare_map[(pc, anchor, fam)]
                e = execute_map[(pc, anchor, fam)]
                p_class = str(p["class"])
                e_class = str(e["class"])
                if p_class != "2/2" or e_class in {"NA", "0/2", "1/2"}:
                    retained.append(
                        {
                            "family": fam,
                            "anchor": anchor,
                            "policy_cell": pc,
                            "prepare_class": p_class,
                            "execute_class": e_class,
                            "feedback_active_fraction_mean": round(float(e["feedback_active_fraction_mean"]), 6),
                        }
                    )
    return {"rows": retained, "count": len(retained)}


def build_gates(
    *,
    dispatch: dict[str, Any],
    transitions: dict[str, Any],
    retained_negatives: dict[str, Any],
) -> dict[str, Any]:
    c_g0 = bool(dispatch.get("all_pass"))
    c_g1 = any(
        row.get("prepare_shift_count", 0) > 0 for row in transitions.get("family_summary", {}).values()
    )
    c_g2 = any(
        row.get("execute_shift_count", 0) > 0 for row in transitions.get("family_summary", {}).values()
    )
    c_g3 = c_g0 and (c_g1 or c_g2) and int(retained_negatives.get("count", 0)) > 0
    return {
        "C-G0": c_g0,
        "C-G1": c_g1,
        "C-G2": c_g2,
        "C-G3": c_g3,
        "overall_status": "pass" if c_g3 else "fail",
    }


def map_table_md(title: str, matrix: dict[str, dict[str, dict[str, Any]]], fmt=float) -> list[str]:
    lines = [f"#### {title}"]
    for fam in FAMILY_ORDER:
        lines.append(f"- family: `{fam}`")
        lines.append("| anchor | pc1_adapt015 | pc2_adapt030 | pc3_adapt045 | pc4_fixed000 |")
        lines.append("|---|---:|---:|---:|---:|")
        for anchor in ANCHOR_ORDER:
            vals = []
            for pc in POLICY_ORDER:
                v = matrix[fam][anchor][pc]
                if isinstance(v, float):
                    vals.append(f"{v:.3f}")
                else:
                    vals.append(str(v))
            lines.append(f"| `{anchor}` | {vals[0]} | {vals[1]} | {vals[2]} | {vals[3]} |")
        lines.append("")
    return lines


def build_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# 24F-C domain-scale policy synthesis (`19.12`, v1)")
    lines.append("")
    lines.append("Status:")
    lines.append(f"- `overall_status={report['gates']['overall_status']}`")
    lines.append(f"- `C-G0={str(report['gates']['C-G0']).lower()}`")
    lines.append(f"- `C-G1={str(report['gates']['C-G1']).lower()}`")
    lines.append(f"- `C-G2={str(report['gates']['C-G2']).lower()}`")
    lines.append(f"- `C-G3={str(report['gates']['C-G3']).lower()}`")
    lines.append("")
    lines.append("Coverage:")
    lines.append(
        f"- prepare lanes: `{report['coverage']['prepare_cases_non_empty_hash']}/{report['coverage']['prepare_cases_total']}` non-empty hash"
    )
    lines.append(
        f"- execute run cells found: `{report['coverage']['execute_run_cells_found']}` (`rows_total={report['coverage']['execute_rows_total']}`)"
    )
    lines.append("")
    lines.extend(map_table_md("Admissibility map (`hash-ready` class)", report["maps"]["admissibility_map"]))
    lines.extend(map_table_md("Strict split-entry map (execute class)", report["maps"]["strict_split_map"]))
    lines.extend(map_table_md("Feedback-active mean map", report["maps"]["feedback_map"]))
    lines.append("#### Response-class transitions vs baseline (`pc2_adapt030`)")
    lines.append("| family | anchor | policy_cell | prepare | execute | feedback delta |")
    lines.append("|---|---|---|---|---|---:|")
    for row in report["transitions"]["entries"]:
        lines.append(
            f"| `{row['family']}` | `{row['anchor']}` | `{row['policy_cell']}` | `{row['prepare_transition']}` | "
            f"`{row['execute_transition']}` | {row['feedback_delta_vs_baseline']:.3f} |"
        )
    if not report["transitions"]["entries"]:
        lines.append("| _none_ | _none_ | _none_ | _none_ | _none_ | 0.000 |")
    lines.append("")
    lines.append("#### Policy-sensitivity summary")
    lines.append("| family | label | promote | suppress | fragility_increase | null |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for row in report["policy_sensitivity"]["rows"]:
        c = row["counts"]
        lines.append(
            f"| `{row['family']}` | `{row['policy_sensitivity_label']}` | {c['promote']} | {c['suppress']} | "
            f"{c['fragility_increase']} | {c['null']} |"
        )
    lines.append("")
    lines.append("#### Retained negatives/nulls")
    lines.append(f"- retained rows: `{report['retained_negatives']['count']}`")
    lines.append("")
    lines.append("Interpretation lock:")
    lines.append(
        "- domain-policy variation is selective: it preserves prepare admissibility for most rows while reallocating execute competence by family/anchor."
    )
    lines.append(
        "- result is non-universal: canonical `s6` remains partial holdout in multiple anchor/policy cells, while specific policy cells unlock `s6`/`z2c` under `anchorb`."
    )
    lines.append(
        "- this remains stage-local (`admissibility/split-semantic`) and does not promote topology-stage claims."
    )
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    args = parse_args()
    prepare_json = args.prepare_eligibility_json.resolve()
    dispatch_tsv = args.dispatch_summary_tsv.resolve()
    manifest_json = args.condition_manifest_json.resolve()
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    prepare_map, prepare_payload = load_prepare(prepare_json)
    execute_map, execute_cov = load_execute(args.execute_root_glob)
    dispatch = load_dispatch(dispatch_tsv)
    manifest = json.loads(manifest_json.read_text(encoding="utf-8"))
    maps = build_maps(prepare_map, execute_map)
    transitions = build_transitions(prepare_map, execute_map)
    policy_sensitivity = build_policy_sensitivity(prepare_map, execute_map)
    retained_negatives = build_retained_negatives(prepare_map, execute_map)
    gates = build_gates(dispatch=dispatch, transitions=transitions, retained_negatives=retained_negatives)

    report = {
        "schema_id": "p24f_c_19_12_policy_synthesis_v1",
        "generated_at_utc": now_utc(),
        "batch_id": str(manifest.get("batch_id") or "24f_c_domain_scale_policy_sensitivity_v1"),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "24f_c_domain_scale_policy_sensitivity",
            "baseline_policy_cell": BASELINE_POLICY,
        },
        "inputs": {
            "prepare_eligibility_json": rel(prepare_json),
            "execute_root_glob": args.execute_root_glob,
            "dispatch_summary_tsv": rel(dispatch_tsv),
            "condition_manifest_json": rel(manifest_json),
        },
        "coverage": {
            "policy_cells": manifest.get("policy_cells", []),
            "anchors": manifest.get("anchors", []),
            "families": [f.get("family_label") for f in manifest.get("families", [])],
            "condition_count": int(manifest.get("condition_count") or 0),
            "prepare_cases_total": int((prepare_payload.get("totals") or {}).get("cases_total") or 0),
            "prepare_cases_non_empty_hash": int((prepare_payload.get("totals") or {}).get("cases_non_empty_hash") or 0),
            "execute_run_cells_found": int(execute_cov.get("run_cells_found") or 0),
            "execute_rows_total": int(execute_cov.get("run_rows_total") or 0),
            "dispatch_all_pass": bool(dispatch.get("all_pass")),
        },
        "maps": maps,
        "transitions": transitions,
        "policy_sensitivity": policy_sensitivity,
        "retained_negatives": retained_negatives,
        "gates": gates,
    }

    json_path = out_dir / "p24f_c_19_12_policy_synthesis_v1.json"
    md_path = out_dir / "p24f_c_19_12_policy_synthesis_v1.md"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    md_path.write_text(build_markdown(report), encoding="utf-8")

    print(f"wrote_json={rel(json_path)}")
    print(f"wrote_md={rel(md_path)}")
    print(f"overall_status={report['gates']['overall_status']}")


if __name__ == "__main__":
    main()
