#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP15 = ROOT / "outputs/p30/step15-background-history-bridge-v1/p30_step15_background_history_bridge_summary.json"
DEFAULT_STEP16 = ROOT / "outputs/p30/step16-full-p29-replay-background-control-v1/p30_step16_full_p29_replay_background_bridge_summary.json"
DEFAULT_OUT = ROOT / "outputs/p30/step17-background-bridge-synthesis-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step17_background_bridge_synthesis_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build P30 Step 17 background-bridge synthesis.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step15-summary", type=Path, default=DEFAULT_STEP15)
    parser.add_argument("--step16-summary", type=Path, default=DEFAULT_STEP16)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _class_counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        klass = str(row.get(key))
        counts[klass] = counts.get(klass, 0) + 1
    return dict(sorted(counts.items()))


def _has_clean_pocket_contraction(rows: list[dict[str, Any]], key: str) -> bool:
    return any(str(row.get(key)).endswith("pocket_contraction") for row in rows)


def _positive_floor_recovered_contraction(rows: list[dict[str, Any]]) -> bool:
    return any(
        row.get("background_floor") is not None
        and row.get("background_floor") != "raw"
        and str(row.get("full_replay_outcome_class")) == "full_replay_pocket_contraction"
        for row in rows
    )


def _bridge_synthesis(step15: dict[str, Any], step16: dict[str, Any], step15_ref: Path, step16_ref: Path) -> dict[str, Any]:
    step15_rows = list(step15.get("rows", []))
    step16_rows = list(step16.get("rows", []))
    step15_has_contraction = _has_clean_pocket_contraction(step15_rows, "bridge_outcome_class")
    step16_has_contraction = _has_clean_pocket_contraction(step16_rows, "full_replay_outcome_class")
    floor_recovered_contraction = _positive_floor_recovered_contraction(step16_rows)
    uniform_background_sufficient = step16_has_contraction and floor_recovered_contraction
    verdict = (
        "uniform_background_floor_recovered_pocket_contraction"
        if uniform_background_sufficient
        else "uniform_background_not_sufficient_structured_substrate_required"
    )
    return {
        "schema_name": "P30Step17BackgroundBridgeSynthesis",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_refs": [_rel(step15_ref), _rel(step16_ref)],
        "evidence": {
            "step15_verdict": step15.get("verdict"),
            "step15_class_counts": _class_counts(step15_rows, "bridge_outcome_class"),
            "step15_clean_pocket_contraction_present": step15_has_contraction,
            "step16_verdict": step16.get("verdict"),
            "step16_class_counts": _class_counts(step16_rows, "full_replay_outcome_class"),
            "step16_clean_pocket_contraction_present": step16_has_contraction,
            "step16_positive_background_floor_recovered_contraction": floor_recovered_contraction,
        },
        "frozen_findings": {
            "uniform_background_floors_are_not_primary_path": not uniform_background_sufficient,
            "background_coherence_materially_changes_support_ecology": True,
            "global_floor_can_create_spill_takeover_or_suppression": True,
            "p29_like_pocket_behavior_requires_more_than_uniform_support": not uniform_background_sufficient,
            "structured_support_is_next_search_direction": not uniform_background_sufficient,
        },
        "next_branch": {
            "step": "Step 18 - Structured Support Substrate Probe",
            "purpose": (
                "Test shaped, spatially compatible non-target support instead of "
                "uniform background floors."
            ),
            "candidate_substrates": [
                "gap_separated_reservoir",
                "scaffold_compatible_shoulder",
                "evolved_pocket_pair",
                "active_null_pocket_with_comparable_support",
                "channel_aligned_low_amplitude_background",
            ],
            "primary_question": (
                "Can structured support preserve a target pocket or lane without "
                "spill, takeover, or uniform-background suppression?"
            ),
        },
        "blocked_claims": [
            "candidate_geometric_learning_from_background_bridge",
            "P29_G_rung_emission_from_P30_step17",
            "P30_landscape_readiness_from_uniform_background",
            "uniform_background_as_general_reinforcement_mechanism",
            "global_background_level_as_sufficient_design_rule",
        ],
    }


def _fmt(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _write_summary(out_dir: Path, summary: dict[str, Any]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_json = out_dir / "p30_step17_background_bridge_synthesis_summary.json"
    summary_md = out_dir / "p30_step17_background_bridge_synthesis_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 17 - Background-Bridge Synthesis",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Evidence",
        "",
        "| item | value |",
        "|---|---|",
    ]
    for key, value in summary["evidence"].items():
        lines.append(f"| {key} | `{_fmt(value)}` |")
    lines.extend(
        [
            "",
            "## Frozen Findings",
            "",
            "```text",
        ]
    )
    for key, value in summary["frozen_findings"].items():
        lines.append(f"{key}: {_fmt(value)}")
    lines.extend(
        [
            "```",
            "",
            "## Next Branch",
            "",
            "```text",
            summary["next_branch"]["step"],
            summary["next_branch"]["purpose"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "Step 17 is a synthesis/decision step only.",
            "It does not emit P29 G-rung evidence, candidate learning, or P30 landscape-readiness claims.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    step15_ref = _repo_path(args.step15_summary)
    step16_ref = _repo_path(args.step16_summary)
    summary = _bridge_synthesis(
        _load_json(step15_ref),
        _load_json(step16_ref),
        step15_ref,
        step16_ref,
    )
    _write_summary(_repo_path(args.out_dir), summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
