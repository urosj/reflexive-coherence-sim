from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_dt_collapse_phenomenology_synthesis as synth  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def test_build_synthesis_rolls_up_cells_pairs_and_ceiling(tmp_path: Path) -> None:
    context_payload = {"schema_id": "v20_anchor_sensitivity_dt_context_comparison_v1"}
    coupling_payload = {
        "schema_id": "anchor_sensitivity_dt_coupling_report_v1",
        "packet_summaries": [
            {
                "packet_id": "cell1_t500",
                "switch_events_total": 0,
                "coupling_hypothesis_tag": "phase_sensitive_coupled",
            },
            {
                "packet_id": "cell4_t400",
                "switch_events_total": 1,
                "coupling_hypothesis_tag": "phase_sensitive_coupled",
            },
            {
                "packet_id": "cell4_t500",
                "switch_events_total": 2,
                "coupling_hypothesis_tag": "mixed",
            },
        ],
        "anchor_pair_summaries": [
            {
                "label": "cell4_t400_to_t500",
                "packet_a": "cell4_t400",
                "packet_b": "cell4_t500",
                "computed_epsilon_count": 3,
                "dt_ratio_diff_summary": {"median": 1.2},
                "directionality_delta_diff_summary": {"median": 0.4},
                "coupling_spearman_over_eps_diffs": 0.5,
            }
        ],
        "section12_watchlist": {
            "no_switch_events_regime": "warn",
            "anchor_locality_inputs_missing": "ok",
            "boundary_magnitude_saturated": "ok",
        },
        "non_promotion_contract": {
            "spark_or_tension_claim_requires_switch_edge_evidence": True,
        },
    }
    context_path = _write_json(tmp_path / "context.json", context_payload)
    coupling_path = _write_json(tmp_path / "coupling.json", coupling_payload)

    out = synth.build_synthesis(
        context_payload=context_payload,
        context_path=context_path,
        coupling_payload=coupling_payload,
        coupling_path=coupling_path,
    )

    assert out["schema_id"] == "v20_dt_collapse_phenomenology_synthesis_note_v1"
    assert out["cell1_vs_cell4_summary"]["cell1"]["packet_count"] == 1
    assert out["cell1_vs_cell4_summary"]["cell4"]["packet_count"] == 2
    assert out["cell1_vs_cell4_summary"]["cell4"]["switch_events_total"] == 3
    assert out["cell1_vs_cell4_summary"]["cell4"]["coupling_tags"] == [
        "mixed",
        "phase_sensitive_coupled",
    ]
    pair = out["anchor_phase_coupling_summary"]["pair_rows"][0]
    assert pair["label"] == "cell4_t400_to_t500"
    assert pair["dt_ratio_diff_median"] == 1.2
    assert pair["directionality_delta_diff_median"] == 0.4
    assert pair["coupling_spearman_over_eps_diffs"] == 0.5
    assert out["no_switch_non_promotion_ceiling"]["switch_events_total_all_packets"] == 3
    assert out["no_switch_non_promotion_ceiling"]["no_switch_events_regime"] == "warn"
    md = synth._build_markdown(out)
    assert "## 1) dt-collapse in P20 terms" in md
    assert "## 4) No-switch / non-promotion ceiling" in md


def test_build_synthesis_requires_packet_and_pair_surfaces(tmp_path: Path) -> None:
    context_payload = {"schema_id": "v20_anchor_sensitivity_dt_context_comparison_v1"}
    context_path = _write_json(tmp_path / "context.json", context_payload)
    coupling_path = _write_json(tmp_path / "coupling.json", {"schema_id": "x"})

    try:
        synth.build_synthesis(
            context_payload=context_payload,
            context_path=context_path,
            coupling_payload={"schema_id": "x"},
            coupling_path=coupling_path,
        )
        assert False, "expected ValueError for missing packet/pair surfaces"
    except ValueError as exc:
        msg = str(exc)
        assert "packet_summaries" in msg or "anchor_pair_summaries" in msg
