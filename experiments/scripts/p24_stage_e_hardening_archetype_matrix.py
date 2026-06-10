#!/usr/bin/env python3
"""Stage-E hardening matrix for redistribution archetypes + rerun stability.

Runs:
- natural collapse-dominant case,
- synthetic fragmentation-dominant case,
- synthetic mixed-with-disruption case,
- synthetic daughter-supported-redistribution case.

For each archetype, executes Stage-E twice with identical campaign id and
compares emitted redistribution decision rows for deterministic stability.
"""

from __future__ import annotations

import argparse
import copy
import json
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")


def _select_case(summary: dict[str, Any], case_id: str) -> dict[str, Any]:
    for case in summary.get("case_summaries") or []:
        if str(case.get("row_id") or "") == case_id:
            return case
    raise ValueError(f"Case id not found in persistence summary: {case_id}")


def _set_panel_status(summary: dict[str, Any], row_id: str, status: str) -> None:
    found = False
    for case in summary.get("case_summaries") or []:
        if str(case.get("row_id") or "") != row_id:
            continue
        if str(case.get("reinforcement_object_kind") or "") != "daughter_pair":
            continue
        case["reinforcement_panel_agreement_status"] = status
        found = True
    if not found:
        raise ValueError(f"Daughter-pair case summary not found for row_id={row_id}")


def _patch_taxonomy(
    *,
    rows: list[dict[str, Any]],
    row_id: str,
    red_steps: set[int],
    class_name: str,
    division_status: str,
    support_component_count: int,
) -> None:
    changed = 0
    for row in rows:
        if str(row.get("row_id") or "") != row_id:
            continue
        step = int(row.get("step") or -1)
        if step not in red_steps:
            continue
        row["taxonomy_shape_class"] = class_name
        row["shape_class_from_p1"] = class_name
        row["division_like_separation_audit_status"] = division_status
        row["support_component_count"] = int(support_component_count)
        if class_name.startswith("two_basin_"):
            row["basin_region_count"] = 2
        changed += 1
    if changed != len(red_steps):
        raise ValueError(f"Expected to patch {len(red_steps)} redistribution-window taxonomy rows, patched={changed}")


def _patch_support_area(
    *,
    rows: list[dict[str, Any]],
    row_id: str,
    steps: set[int],
    support_value: float,
) -> None:
    basin_rows = [
        r for r in rows if str(r.get("row_id") or "") == row_id and str(r.get("reinforcement_object_kind") or "") == "basin_region"
    ]
    if not basin_rows:
        raise ValueError(f"No basin_region rows found for row_id={row_id}")

    by_step = {int(r.get("step") or -1): r for r in basin_rows}
    template = copy.deepcopy(basin_rows[0])
    for step in sorted(steps):
        if step in by_step:
            target = by_step[step]
        else:
            target = copy.deepcopy(template)
            target["step"] = int(step)
            target["row_id"] = row_id
            target["reinforcement_object_kind"] = "basin_region"
            rows.append(target)
            by_step[step] = target
        target["reinforce_support_area_obs"] = float(support_value)


def _run_stage_e(
    *,
    campaign_id: str,
    out_root: Path,
    startup_packet_path: Path,
    taxonomy_rows_path: Path,
    primitive_rows_path: Path,
    reinforcement_rows_path: Path,
    reinforcement_regime_summary_path: Path,
    persistence_summary_path: Path,
    stage_d_rows_path: Path,
    row_id: str,
) -> None:
    cmd = [
        "python3",
        str(ROOT / "experiments/scripts/p24_stage_e_redistribution_runner.py"),
        "--campaign-id",
        campaign_id,
        "--out-root",
        str(out_root),
        "--startup-packet-path",
        str(startup_packet_path),
        "--taxonomy-rows-path",
        str(taxonomy_rows_path),
        "--primitive-rows-path",
        str(primitive_rows_path),
        "--reinforcement-rows-path",
        str(reinforcement_rows_path),
        "--reinforcement-regime-summary-path",
        str(reinforcement_regime_summary_path),
        "--persistence-summary-path",
        str(persistence_summary_path),
        "--stage-d-rows-path",
        str(stage_d_rows_path),
        "--row-id",
        row_id,
        "--allow-overwrite",
    ]
    subprocess.run(cmd, check=True, cwd=str(ROOT))


def _read_single_row_jsonl(path: Path) -> dict[str, Any]:
    rows = _load_jsonl(path)
    if len(rows) != 1:
        raise ValueError(f"Expected exactly one row in {path}, got {len(rows)}")
    return rows[0]


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-root",
        default="outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1",
        help="Output root for fixtures, runs, and reports.",
    )
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    fixtures_dir = out_root / "fixtures"
    runs_dir = out_root / "runs"
    reports_dir = out_root / "reports"
    fixtures_dir.mkdir(parents=True, exist_ok=True)
    runs_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    base = {
        "startup_packet_path": ROOT / "experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json",
        "taxonomy_rows_path": ROOT / "outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl",
        "primitive_rows_path": ROOT / "outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl",
        "reinforcement_rows_path": ROOT / "outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl",
        "reinforcement_regime_summary_path": ROOT / "outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json",
        "persistence_summary_path": ROOT / "outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json",
        "stage_d_rows_path": ROOT / "outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/adapt50_s213_cell1_execute_r1/p24_stage_rows_v1.jsonl",
        "row_id": "s213_cell1_execute_r1",
        "persistence_case_id": "adapt50_cell1_execute_r1",
    }

    growth_len = 20
    maturation_len = 80
    differentiation_len = 40
    bifurcation_len = 30
    redistribution_len = 80

    pre_start = growth_len + maturation_len
    pre_end = pre_start + differentiation_len + bifurcation_len
    red_start = pre_end
    red_end = red_start + redistribution_len
    pre_steps = set(range(pre_start, pre_end))
    red_steps = set(range(red_start, red_end))
    support_steps = set(pre_steps | red_steps)

    base_tax_rows = _load_jsonl(base["taxonomy_rows_path"])
    base_p1fa_rows = _load_jsonl(base["reinforcement_rows_path"])
    base_p1fb_summary = _load_json(base["reinforcement_regime_summary_path"])
    base_p4_summary = _load_json(base["persistence_summary_path"])

    archetypes: list[dict[str, Any]] = []

    # Collapse-dominant fixture (contract coverage).
    tax_collapse = copy.deepcopy(base_tax_rows)
    p1fa_collapse = copy.deepcopy(base_p1fa_rows)
    p1fb_collapse = copy.deepcopy(base_p1fb_summary)
    p4_collapse = copy.deepcopy(base_p4_summary)
    _patch_taxonomy(
        rows=tax_collapse,
        row_id=base["row_id"],
        red_steps=red_steps,
        class_name="single_basin_rough",
        division_status="connected_body_with_dual_centers",
        support_component_count=1,
    )
    # Explicitly present support source slices while forcing a low post-split retained fraction.
    _patch_support_area(rows=p1fa_collapse, row_id=base["row_id"], steps=pre_steps, support_value=1.0)
    _patch_support_area(rows=p1fa_collapse, row_id=base["row_id"], steps=red_steps, support_value=0.1)
    _set_panel_status(p1fb_collapse, row_id=base["row_id"], status="mixed_with_disruption")
    _select_case(p4_collapse, base["persistence_case_id"])["persistence_decision"] = "persistent"
    collapse_tax_path = fixtures_dir / "tax_collapse_s213_cell1_execute_r1.jsonl"
    collapse_p1fa_path = fixtures_dir / "p1fa_collapse_s213_cell1_execute_r1.jsonl"
    collapse_p1fb_path = fixtures_dir / "p1fb_collapse_s213_cell1_execute_r1.json"
    collapse_p4_path = fixtures_dir / "p4_collapse_s213_cell1_execute_r1.json"
    _write_jsonl(collapse_tax_path, tax_collapse)
    _write_jsonl(collapse_p1fa_path, p1fa_collapse)
    _write_json(collapse_p1fb_path, p1fb_collapse)
    _write_json(collapse_p4_path, p4_collapse)
    archetypes.append(
        {
            "archetype_id": "collapse_dominant",
            "synthetic": True,
            "paths": {
                "taxonomy_rows_path": collapse_tax_path,
                "reinforcement_rows_path": collapse_p1fa_path,
                "reinforcement_regime_summary_path": collapse_p1fb_path,
                "persistence_summary_path": collapse_p4_path,
            },
            "expected_class": "collapse_dominant",
        }
    )

    # Fragmentation-dominant fixture.
    tax_fragmentation = copy.deepcopy(base_tax_rows)
    p1fa_fragmentation = copy.deepcopy(base_p1fa_rows)
    p1fb_fragmentation = copy.deepcopy(base_p1fb_summary)
    p4_fragmentation = copy.deepcopy(base_p4_summary)
    _patch_taxonomy(
        rows=tax_fragmentation,
        row_id=base["row_id"],
        red_steps=red_steps,
        class_name="two_basin_separated_persistent",
        division_status="division_like_separation_supported",
        support_component_count=3,
    )
    _patch_support_area(rows=p1fa_fragmentation, row_id=base["row_id"], steps=support_steps, support_value=1.0)
    _set_panel_status(p1fb_fragmentation, row_id=base["row_id"], status="mixed")
    _select_case(p4_fragmentation, base["persistence_case_id"])["persistence_decision"] = "persistent"
    frag_tax_path = fixtures_dir / "tax_fragmentation_s213_cell1_execute_r1.jsonl"
    frag_p1fa_path = fixtures_dir / "p1fa_fragmentation_s213_cell1_execute_r1.jsonl"
    frag_p1fb_path = fixtures_dir / "p1fb_fragmentation_s213_cell1_execute_r1.json"
    frag_p4_path = fixtures_dir / "p4_fragmentation_s213_cell1_execute_r1.json"
    _write_jsonl(frag_tax_path, tax_fragmentation)
    _write_jsonl(frag_p1fa_path, p1fa_fragmentation)
    _write_json(frag_p1fb_path, p1fb_fragmentation)
    _write_json(frag_p4_path, p4_fragmentation)
    archetypes.append(
        {
            "archetype_id": "fragmentation_dominant",
            "synthetic": True,
            "paths": {
                "taxonomy_rows_path": frag_tax_path,
                "reinforcement_rows_path": frag_p1fa_path,
                "reinforcement_regime_summary_path": frag_p1fb_path,
                "persistence_summary_path": frag_p4_path,
            },
            "expected_class": "fragmentation_dominant",
        }
    )

    # Mixed-with-disruption fixture.
    tax_mixed = copy.deepcopy(base_tax_rows)
    p1fa_mixed = copy.deepcopy(base_p1fa_rows)
    p1fb_mixed = copy.deepcopy(base_p1fb_summary)
    p4_mixed = copy.deepcopy(base_p4_summary)
    _patch_taxonomy(
        rows=tax_mixed,
        row_id=base["row_id"],
        red_steps=red_steps,
        class_name="two_basin_separated_persistent",
        division_status="division_like_separation_supported",
        support_component_count=1,
    )
    _patch_support_area(rows=p1fa_mixed, row_id=base["row_id"], steps=support_steps, support_value=1.0)
    _set_panel_status(p1fb_mixed, row_id=base["row_id"], status="mixed_with_disruption")
    p4_case_mixed = _select_case(p4_mixed, base["persistence_case_id"])
    p4_case_mixed["persistence_decision"] = "transient"
    p4_case_mixed["remerge_rate"] = 0.05
    mixed_tax_path = fixtures_dir / "tax_mixed_s213_cell1_execute_r1.jsonl"
    mixed_p1fa_path = fixtures_dir / "p1fa_mixed_s213_cell1_execute_r1.jsonl"
    mixed_p1fb_path = fixtures_dir / "p1fb_mixed_s213_cell1_execute_r1.json"
    mixed_p4_path = fixtures_dir / "p4_mixed_s213_cell1_execute_r1.json"
    _write_jsonl(mixed_tax_path, tax_mixed)
    _write_jsonl(mixed_p1fa_path, p1fa_mixed)
    _write_json(mixed_p1fb_path, p1fb_mixed)
    _write_json(mixed_p4_path, p4_mixed)
    archetypes.append(
        {
            "archetype_id": "mixed_with_disruption",
            "synthetic": True,
            "paths": {
                "taxonomy_rows_path": mixed_tax_path,
                "reinforcement_rows_path": mixed_p1fa_path,
                "reinforcement_regime_summary_path": mixed_p1fb_path,
                "persistence_summary_path": mixed_p4_path,
            },
            "expected_class": "mixed_with_disruption",
        }
    )

    # Daughter-supported redistribution fixture.
    tax_daughter = copy.deepcopy(base_tax_rows)
    p1fa_daughter = copy.deepcopy(base_p1fa_rows)
    p1fb_daughter = copy.deepcopy(base_p1fb_summary)
    p4_daughter = copy.deepcopy(base_p4_summary)
    _patch_taxonomy(
        rows=tax_daughter,
        row_id=base["row_id"],
        red_steps=red_steps,
        class_name="two_basin_separated_transient",
        division_status="division_like_separation_supported",
        support_component_count=1,
    )
    _patch_support_area(rows=p1fa_daughter, row_id=base["row_id"], steps=support_steps, support_value=1.0)
    _set_panel_status(p1fb_daughter, row_id=base["row_id"], status="mixed")
    p4_case_daughter = _select_case(p4_daughter, base["persistence_case_id"])
    p4_case_daughter["persistence_decision"] = "persistent"
    p4_case_daughter["separation_active_rows"] = 120
    daughter_tax_path = fixtures_dir / "tax_daughter_supported_s213_cell1_execute_r1.jsonl"
    daughter_p1fa_path = fixtures_dir / "p1fa_daughter_supported_s213_cell1_execute_r1.jsonl"
    daughter_p1fb_path = fixtures_dir / "p1fb_daughter_supported_s213_cell1_execute_r1.json"
    daughter_p4_path = fixtures_dir / "p4_daughter_supported_s213_cell1_execute_r1.json"
    _write_jsonl(daughter_tax_path, tax_daughter)
    _write_jsonl(daughter_p1fa_path, p1fa_daughter)
    _write_json(daughter_p1fb_path, p1fb_daughter)
    _write_json(daughter_p4_path, p4_daughter)
    archetypes.append(
        {
            "archetype_id": "daughter_supported_redistribution",
            "synthetic": True,
            "paths": {
                "taxonomy_rows_path": daughter_tax_path,
                "reinforcement_rows_path": daughter_p1fa_path,
                "reinforcement_regime_summary_path": daughter_p1fb_path,
                "persistence_summary_path": daughter_p4_path,
            },
            "expected_class": "daughter_supported_redistribution",
        }
    )

    results: list[dict[str, Any]] = []
    for spec in archetypes:
        archetype_id = str(spec["archetype_id"])
        campaign_id = f"p24_stage_e_10c_archetype_{archetype_id}"
        pass_roots = [
            runs_dir / archetype_id / "pass1",
            runs_dir / archetype_id / "pass2",
        ]
        for run_root in pass_roots:
            _run_stage_e(
                campaign_id=campaign_id,
                out_root=run_root,
                startup_packet_path=base["startup_packet_path"],
                taxonomy_rows_path=Path(spec["paths"]["taxonomy_rows_path"]),
                primitive_rows_path=base["primitive_rows_path"],
                reinforcement_rows_path=Path(spec["paths"]["reinforcement_rows_path"]),
                reinforcement_regime_summary_path=Path(spec["paths"]["reinforcement_regime_summary_path"]),
                persistence_summary_path=Path(spec["paths"]["persistence_summary_path"]),
                stage_d_rows_path=base["stage_d_rows_path"],
                row_id=base["row_id"],
            )

        decision_pass1 = _read_single_row_jsonl(pass_roots[0] / "p24_redistribution_decision_rows_v1.jsonl")
        decision_pass2 = _read_single_row_jsonl(pass_roots[1] / "p24_redistribution_decision_rows_v1.jsonl")
        stage_pass1 = _read_single_row_jsonl(pass_roots[0] / "p24_stage_rows_v1.jsonl")
        stage_pass2 = _read_single_row_jsonl(pass_roots[1] / "p24_stage_rows_v1.jsonl")
        verdict_pass1 = _read_single_row_jsonl(pass_roots[0] / "p24_verdict_rows_v1.jsonl")
        verdict_pass2 = _read_single_row_jsonl(pass_roots[1] / "p24_verdict_rows_v1.jsonl")

        decision_equal = decision_pass1 == decision_pass2
        stage_digest_equal = str(stage_pass1.get("stage_row_digest") or "") == str(stage_pass2.get("stage_row_digest") or "")
        verdict_digest_equal = str(verdict_pass1.get("verdict_row_digest") or "") == str(verdict_pass2.get("verdict_row_digest") or "")

        results.append(
            {
                "archetype_id": archetype_id,
                "synthetic": bool(spec["synthetic"]),
                "expected_class": str(spec["expected_class"]),
                "observed_class": str(decision_pass1.get("redistribution_class") or ""),
                "class_match_expected": str(decision_pass1.get("redistribution_class") or "") == str(spec["expected_class"]),
                "decision_reasons": list(decision_pass1.get("reason_codes") or []),
                "derivation_rule_ids": list(decision_pass1.get("derivation_rule_ids") or []),
                "interaction_rule_ids": list(decision_pass1.get("interaction_rule_ids") or []),
                "stage_status": str(stage_pass1.get("stage_status") or ""),
                "ladder_class": str(verdict_pass1.get("ladder_class") or ""),
                "rerun_stability": {
                    "decision_row_equal": bool(decision_equal),
                    "decision_row_digest_equal": str(decision_pass1.get("row_digest") or "") == str(decision_pass2.get("row_digest") or ""),
                    "stage_row_digest_equal": bool(stage_digest_equal),
                    "verdict_row_digest_equal": bool(verdict_digest_equal),
                    "all_pass": bool(decision_equal and stage_digest_equal and verdict_digest_equal),
                },
                "paths": {
                    "pass1_out_root": str(pass_roots[0].relative_to(ROOT)),
                    "pass2_out_root": str(pass_roots[1].relative_to(ROOT)),
                },
            }
        )

    class_counts = Counter(str(r["observed_class"]) for r in results)
    stability_counts = Counter("stable" if r["rerun_stability"]["all_pass"] else "unstable" for r in results)
    all_expected_present = {
        cls: bool(class_counts.get(cls, 0) > 0)
        for cls in [
            "collapse_dominant",
            "fragmentation_dominant",
            "mixed_with_disruption",
            "daughter_supported_redistribution",
        ]
    }
    report = {
        "schema_id": "p24_stage_e_archetype_stability_report_v1",
        "generated_at_utc": _now(),
        "campaign_id": "p24_stage_e_10c_hardening_archetype_matrix",
        "purpose": "Step-10C archetype coverage + redistribution decision row rerun stability.",
        "results": results,
        "summary": {
            "archetype_count": len(results),
            "observed_class_counts": dict(class_counts),
            "stability_counts": dict(stability_counts),
            "all_expected_archetypes_present": all_expected_present,
            "all_rerun_stability_checks_passed": all(r["rerun_stability"]["all_pass"] for r in results),
        },
    }
    _write_json(reports_dir / "p24_stage_e_archetype_stability_report_v1.json", report)

    md_lines = [
        "# P24 Stage-E Archetype Stability (Step 10C)",
        "",
        "## Coverage",
        f"- Archetypes executed: {len(results)}",
        f"- Class counts: {dict(class_counts)}",
        f"- Stability counts: {dict(stability_counts)}",
        f"- All expected archetypes present: {all_expected_present}",
        "",
        "## Rows",
    ]
    for row in results:
        md_lines.append(
            (
                f"- `{row['archetype_id']}` (`synthetic={str(row['synthetic']).lower()}`): "
                f"class=`{row['observed_class']}` expected=`{row['expected_class']}` "
                f"stage=`{row['stage_status']}` ladder=`{row['ladder_class']}` "
                f"stability=`{row['rerun_stability']['all_pass']}`"
            )
        )
    (reports_dir / "p24_stage_e_archetype_stability_report_v1.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"Wrote: {reports_dir / 'p24_stage_e_archetype_stability_report_v1.json'}")
    print(f"Wrote: {reports_dir / 'p24_stage_e_archetype_stability_report_v1.md'}")


if __name__ == "__main__":
    main()
