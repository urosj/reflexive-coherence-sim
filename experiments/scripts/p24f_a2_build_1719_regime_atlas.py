#!/usr/bin/env python3
"""Build 24F 17.19I artifact: A2 regime atlas materialization (lane-level)."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_P3_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-time-structured-2026-04-08-r1/reports/p24f_17_19_a2_time_structured_feedback_v1.json"
DEFAULT_P5_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-z2c-dark-stratification-2026-04-08-r1/reports/p24f_17_19_a2_z2c_dark_stratification_v1.json"
DEFAULT_G_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-anchor-fixed-tuple-contrast-2026-04-08-r1/reports/p24f_17_19_a2_anchor_fixed_tuple_contrast_v1.json"
DEFAULT_PREP_STRUCT = ROOT / "outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1/reports/p24f_a2_a1_prepare_structural_observables_v1.json"
DEFAULT_T3_MANIFEST = ROOT / "experiments/configs/p24f_a2_execute_t3_manifest_v1.json"
DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1"

ANCHORS = ["anchora", "anchorb", "anchorc"]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--p3-report", default=str(DEFAULT_P3_REPORT))
    p.add_argument("--p5-report", default=str(DEFAULT_P5_REPORT))
    p.add_argument("--g-report", default=str(DEFAULT_G_REPORT))
    p.add_argument("--prepare-struct", default=str(DEFAULT_PREP_STRUCT))
    p.add_argument("--t3-manifest", default=str(DEFAULT_T3_MANIFEST))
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


def _row_key(family: str, anchor: str, xi: str, z: str) -> tuple[str, str, str, str]:
    return (family, anchor, xi, z)


def main() -> None:
    args = parse_args()
    p3_path = Path(args.p3_report).resolve()
    p5_path = Path(args.p5_report).resolve()
    g_path = Path(args.g_report).resolve()
    prep_path = Path(args.prepare_struct).resolve()
    t3_path = Path(args.t3_manifest).resolve()
    for p in [p3_path, p5_path, g_path, prep_path, t3_path]:
        if not p.exists():
            raise FileNotFoundError(p)

    p3 = _read_json(p3_path)
    p5 = _read_json(p5_path)
    g = _read_json(g_path)
    prep = _read_json(prep_path)
    t3 = _read_json(t3_path)

    p3_lane_rows = p3.get("lane_rows") or []
    p5_lane_rows = p5.get("lane_rows") or []
    g_tuple_rows = g.get("tuple_rows") or []
    prep_run_rows = prep.get("per_run_matrix") or []
    fam_anchor_rows = prep.get("family_anchor_summary") or []
    edge_rows = t3.get("edge_context_rows") or []

    # Index helpers.
    p5_lane_map: dict[tuple[str, str, str], dict[str, Any]] = {}
    for r in p5_lane_rows:
        p5_lane_map[(str(r.get("anchor")), str(r.get("xi")), str(r.get("z")))] = r

    fam_anchor_map: dict[tuple[str, str], dict[str, Any]] = {}
    for r in fam_anchor_rows:
        fam_anchor_map[(str(r.get("family")), str(r.get("anchor")))] = r

    tuple_map: dict[tuple[str, str, str], dict[str, Any]] = {}
    for r in g_tuple_rows:
        tuple_map[(str(r.get("family_label")), str(r.get("xi")), str(r.get("z")))] = r

    atlas_rows: list[dict[str, Any]] = []

    # 1) Execute-covered lanes (cell1, iii1, z2c) from P3.
    for lr in p3_lane_rows:
        family = str(lr.get("family_label"))
        anchor = str(lr.get("anchor"))
        xi = str(lr.get("xi"))
        z = str(lr.get("z"))
        strict = str(lr.get("strict_status"))
        lane_regime = str(lr.get("lane_regime_class"))
        reruns = int(lr.get("reruns") or 0)

        tuple_row = tuple_map.get((family, xi, z))
        selector_event = bool((tuple_row or {}).get("selector_event_present"))
        positive_anchor_count = int((tuple_row or {}).get("positive_anchor_count") or 0)
        strict_triplet = (tuple_row or {}).get("strict_status_triplet")

        prepare_context = fam_anchor_map.get((family, anchor), {})
        p5_lane = p5_lane_map.get((anchor, xi, z), {})

        tags: list[str] = ["execute_covered"]
        cls = "viable_dark"

        if strict == "2/2":
            if family == "cell1":
                cls = "anchor_redistributed_positive" if selector_event else "broad_carrier"
                tags.extend(["broad_carrier"])
                if selector_event:
                    tags.append("selector_event_positive")
            elif family == "iii1":
                cls = "narrow_carrier"
                tags.extend(["anchor_localized_positive" if positive_anchor_count == 1 else "positive"])
            else:
                cls = "anchor_redistributed_positive" if selector_event else "positive"
                tags.append("positive")
        else:
            if family == "z2c":
                near = int((p5_lane.get("readiness_band_distribution") or {}).get("near_threshold_dark", 0))
                dead_flat = int((p5_lane.get("dark_activity_class_distribution") or {}).get("dead_flat_dark", 0))
                if near > 0 and dead_flat == 0:
                    cls = "residual_dark_near_threshold"
                elif dead_flat > 0 and dead_flat == reruns:
                    cls = "dead_flat_dark"
                elif (
                    str(prepare_context.get("dominant_decision_note")) == "boundary_informative"
                    or str(prepare_context.get("support_persistence")) == "admissibility_shifted"
                ):
                    cls = "boundary_contact_suppressed"
                else:
                    cls = "viable_dark"
                tags.append("z2c_execute_suppressed")
            else:
                cls = "viable_dark"
                if (
                    str(prepare_context.get("dominant_decision_note")) == "boundary_informative"
                    or str(prepare_context.get("support_persistence")) == "admissibility_shifted"
                ):
                    tags.append("prepare_boundary_contact_context")

        row = {
            "family_label": family,
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "row_origin": "execute_lane",
            "atlas_primary_class": cls,
            "atlas_tags": sorted(set(tags)),
            "strict_status": strict,
            "lane_regime_class": lane_regime,
            "reruns": reruns,
            "strict_status_triplet": strict_triplet,
            "tuple_selector_event_present": selector_event,
            "tuple_positive_anchor_count": positive_anchor_count,
            "prepare_support_persistence": prepare_context.get("support_persistence"),
            "prepare_dominant_decision_note": prepare_context.get("dominant_decision_note"),
            "prepare_mechanism_note": prepare_context.get("mechanism_note"),
            "z2c_dark_activity_distribution": p5_lane.get("dark_activity_class_distribution")
            if family == "z2c"
            else None,
            "z2c_readiness_band_distribution": p5_lane.get("readiness_band_distribution")
            if family == "z2c"
            else None,
        }
        atlas_rows.append(row)

    # 2) Prepare-holdout lanes for canonical s6 from prepare structural rows.
    s6_groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in prep_run_rows:
        if str(r.get("family_label")) != "s6":
            continue
        key = (str(r.get("anchor")), str(r.get("xi")), str(r.get("z")))
        s6_groups[key].append(r)

    for (anchor, xi, z), rows in sorted(s6_groups.items()):
        a2_non_empty_total = sum(1 for rr in rows if bool(rr.get("a2_non_empty_prepare_hash")))
        cls = "prepare_holdout" if a2_non_empty_total == 0 else "prepare_non_holdout"
        prepare_context = fam_anchor_map.get(("s6", anchor), {})
        atlas_rows.append(
            {
                "family_label": "s6",
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "row_origin": "prepare_lane",
                "atlas_primary_class": cls,
                "atlas_tags": ["prepare_coverage", "canonical_s6"],
                "strict_status": "NA",
                "lane_regime_class": "NA",
                "reruns": len(rows),
                "a2_non_empty_prepare_hash_total": a2_non_empty_total,
                "prepare_support_persistence": prepare_context.get("support_persistence"),
                "prepare_dominant_decision_note": prepare_context.get("dominant_decision_note"),
                "prepare_mechanism_note": prepare_context.get("mechanism_note"),
            }
        )

    # 3) NA-context edge row from T3 manifest.
    # collapse reruns into a lane-level row
    edge_groups: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for e in edge_rows:
        name = str(e.get("case_name") or "")
        if "iii1_bridge_anchorc" not in name:
            continue
        edge_groups[("iii1", "anchorc", str(e.get("xi")), str(e.get("z")))].append(e)

    for (family, anchor, xi, z), rows in sorted(edge_groups.items()):
        all_hash_empty = all(not bool(r.get("expected_hash_nonempty")) for r in rows)
        atlas_rows.append(
            {
                "family_label": family,
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "row_origin": "edge_context",
                "atlas_primary_class": "na_context_edge",
                "atlas_tags": ["edge_context", "expected_hash_empty"],
                "strict_status": "NA-context",
                "lane_regime_class": "NA",
                "reruns": len(rows),
                "expected_hash_all_empty": all_hash_empty,
                "edge_context_sources": sorted(set(str(r.get("source_config")) for r in rows if r.get("source_config"))),
            }
        )

    atlas_rows = sorted(
        atlas_rows,
        key=lambda r: (str(r["family_label"]), str(r["anchor"]), str(r["xi"]), str(r["z"]), str(r["row_origin"])),
    )

    class_counts = Counter(str(r.get("atlas_primary_class")) for r in atlas_rows)
    class_by_family: dict[str, Counter[str]] = defaultdict(Counter)
    class_by_anchor: dict[str, Counter[str]] = defaultdict(Counter)
    for r in atlas_rows:
        cls = str(r.get("atlas_primary_class"))
        fam = str(r.get("family_label"))
        anc = str(r.get("anchor"))
        class_by_family[fam][cls] += 1
        class_by_anchor[anc][cls] += 1

    execute_rows = [r for r in atlas_rows if r["row_origin"] == "execute_lane"]
    prepare_rows = [r for r in atlas_rows if r["row_origin"] == "prepare_lane"]
    edge_ctx_rows = [r for r in atlas_rows if r["row_origin"] == "edge_context"]

    # canonical class presence check for decision-grade atlas
    required_classes = [
        "prepare_holdout",
        "anchor_redistributed_positive",
        "narrow_carrier",
        "viable_dark",
        "boundary_contact_suppressed",
        "residual_dark_near_threshold",
        "dead_flat_dark",
        "na_context_edge",
    ]
    required_class_presence = {
        c: int(class_counts.get(c, 0)) > 0 for c in required_classes
    }

    checks = {
        "execute_lane_rows_74": len(execute_rows) == 74,
        "prepare_holdout_rows_27": len(prepare_rows) == 27,
        "na_context_edge_rows_1": len(edge_ctx_rows) == 1,
        "atlas_total_rows_102": len(atlas_rows) == 102,
        "all_rows_have_class": all(bool(r.get("atlas_primary_class")) for r in atlas_rows),
        "required_class_presence": required_class_presence,
        "all_pass": False,
    }
    checks["all_pass"] = (
        checks["execute_lane_rows_74"]
        and checks["prepare_holdout_rows_27"]
        and checks["na_context_edge_rows_1"]
        and checks["atlas_total_rows_102"]
        and checks["all_rows_have_class"]
        and all(required_class_presence.values())
    )

    # Exemplar blocks.
    exemplars = {
        "cell1_anchor_redistributed_positive": [
            r
            for r in atlas_rows
            if r["family_label"] == "cell1" and r["atlas_primary_class"] == "anchor_redistributed_positive"
        ][:4],
        "iii1_narrow_carrier": [
            r
            for r in atlas_rows
            if r["family_label"] == "iii1" and r["atlas_primary_class"] == "narrow_carrier"
        ][:2],
        "z2c_residual_dark_near_threshold": [
            r
            for r in atlas_rows
            if r["family_label"] == "z2c" and r["atlas_primary_class"] == "residual_dark_near_threshold"
        ][:4],
        "s6_prepare_holdout": [
            r
            for r in atlas_rows
            if r["family_label"] == "s6" and r["atlas_primary_class"] == "prepare_holdout"
        ][:4],
        "na_context_edge": edge_ctx_rows[:1],
    }

    report = {
        "schema_id": "p24f_17_19_a2_regime_atlas_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "phase": "24f_17_19i_post_a2_regime_atlas",
            "question": "materialize a compact lane-level A2 regime atlas for decision-grade synthesis",
            "non_promotion": True,
            "discipline": {
                "descriptive_authority_only": True,
                "tranche_outcomes_override_forbidden": True,
            },
        },
        "inputs": {
            "p3_report": _rel(p3_path),
            "p5_report": _rel(p5_path),
            "g_report": _rel(g_path),
            "prepare_struct_report": _rel(prep_path),
            "t3_manifest": _rel(t3_path),
        },
        "outputs": {
            "atlas_row_count": len(atlas_rows),
            "execute_lane_count": len(execute_rows),
            "prepare_holdout_lane_count": len(prepare_rows),
            "na_context_edge_count": len(edge_ctx_rows),
            "class_distribution": _counter_dict(class_counts),
            "class_distribution_by_family": {
                fam: _counter_dict(cnt) for fam, cnt in sorted(class_by_family.items())
            },
            "class_distribution_by_anchor": {
                anc: _counter_dict(cnt) for anc, cnt in sorted(class_by_anchor.items())
            },
        },
        "atlas_rows": atlas_rows,
        "exemplars": exemplars,
        "checks": checks,
        "interpretation_note": {
            "focus": "decision-grade lane map after A2/P1..P5/G/H with explicit holdout/dark-subtype/edge-context retention",
            "bounded": "descriptive summary only; lane classes must not override tranche-authoritative outcomes",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    json_path = reports / "p24f_17_19_a2_regime_atlas_v1.json"
    md_path = reports / "p24f_17_19_a2_regime_atlas_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    md: list[str] = []
    md.append("# 24F 17.19I - A2 Regime Atlas (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={checks['all_pass']}")
    md.append(f"- atlas_row_count={report['outputs']['atlas_row_count']}")
    md.append(f"- execute_lane_count={report['outputs']['execute_lane_count']}")
    md.append(f"- prepare_holdout_lane_count={report['outputs']['prepare_holdout_lane_count']}")
    md.append(f"- na_context_edge_count={report['outputs']['na_context_edge_count']}")
    md.append("")
    md.append("Class distribution:")
    for k, v in report["outputs"]["class_distribution"].items():
        md.append(f"- {k}: {v}")
    md.append("")
    md.append("Class distribution by family:")
    for fam, d in report["outputs"]["class_distribution_by_family"].items():
        md.append(f"- {fam}: {json.dumps(d, sort_keys=True)}")
    md.append("")
    md.append("Interpretation note:")
    md.append(f"- {report['interpretation_note']['focus']}")
    md.append(f"- {report['interpretation_note']['bounded']}")
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"[ok] wrote {json_path}")
    print(f"[ok] wrote {md_path}")
    print(f"[ok] checks.all_pass={checks['all_pass']}")


if __name__ == "__main__":
    main()
