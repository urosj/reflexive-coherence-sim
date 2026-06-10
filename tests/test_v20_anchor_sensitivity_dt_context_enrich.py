from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_anchor_sensitivity_dt_context_enrich as enrich  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_jsonl(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    return path


def _hook_rows() -> list[dict]:
    rows: list[dict] = [{"record_type": "hook_stream_metadata", "schema_id": "test"}]
    for step in range(1, 13):
        dt = 0.00625
        if step in {8, 9}:
            dt = 0.001
        rows.append({"stage": "post_core_pre_closure", "step": step, "dt": dt})
        rows.append({"stage": "post_g_postblend", "step": step, "detg_mean": 100.0 + step})
        rows.append({"stage": "post_K_raw", "step": step, "rb_term_metric_update_norm": 0.1 if step in {8, 9} else 0.01})
    return rows


def test_enrich_context_adds_anchor_locality_and_intervals(tmp_path: Path) -> None:
    packet_root = tmp_path / "packet"
    run_dir = packet_root / "inputs" / "per_delta" / "delta_random" / "runs" / "cell-x__gic_0__delta_random__RB_on__eps_small__v1"
    hook_path = _write_jsonl(run_dir / "hook.jsonl", _hook_rows())
    run_log = run_dir / "run.log"
    run_log.write_text("[TELEMETRY] hook_stream=hook.jsonl\n", encoding="utf-8")

    comparison_payload = {
        "schema_id": "v20_anchor_sensitivity_dt_context_comparison_v1",
        "analysis_parameters": {"s0": 1, "s1": 12, "w_pre": 4, "w_post": 2, "k_dt": 2.0, "k_geom": 2.0, "k_metric": 2.0, "detg_floor": 1e-30},
        "anchor_policy_sensitivity_pairs": [],
        "packet_comparisons": {
            "packet_a": {
                "packet_root": str(packet_root),
                "t_star_policy_id": "v20_tstar_nonterminal_tail_anchor_v1",
                "threshold_policy_id": "v20_thresholds_v20b_v5",
                "run_count": 1,
                "switch_events_total": 0,
                "dt_source_kind_counts": {"hook_stream_from_run_log": 1},
                "dt_by_epsilon": {
                    "eps_small": {
                        "directionality": {"delta_delta_on_minus_off": 0.1},
                        "dt_collapse_ratio": {"median": 2.0},
                        "boundary_sensitive_by_delta": {
                            "delta_random": {"boundary_sensitive": True, "rb_contrast_abs": 0.11, "micro_variance": 0.01},
                            "delta_proxy_aligned": {"boundary_sensitive": True, "rb_contrast_abs": 0.14, "micro_variance": 0.015},
                        },
                        "run_count": 1,
                    }
                },
                "dt_by_delta_epsilon_lane": {},
            }
        },
    }
    comparison_path = _write_json(tmp_path / "comparison.json", comparison_payload)

    out = enrich.enrich_context_report(
        comparison_payload=comparison_payload,
        comparison_path=comparison_path,
        repo_root=tmp_path,
        anchor_reference_step=1,
        anchor_window_half_width_steps=4,
    )

    eps = out["packet_comparisons"]["packet_a"]["dt_by_epsilon"]["eps_small"]
    loc = eps["anchor_locality"]
    bmag = eps["boundary_magnitude"]
    assert loc["status"] == "computed"
    assert loc["run_count_evaluated"] == 1
    assert loc["total_dip_intervals"] >= 1
    assert bmag["status"] == "computed"
    assert bmag["primary_metric_id"] == "rb_contrast_abs_max_across_delta_types"
    assert bmag["primary_magnitude"] == 0.14
    assert "dt_collapse_band_intervals_by_run" in out["packet_comparisons"]["packet_a"]
    run_records = out["packet_comparisons"]["packet_a"]["dt_collapse_band_intervals_by_run"]
    assert len(run_records) == 1
    assert run_records[0]["dt_source_authoritative"] is True
    assert run_records[0]["dip_intervals"]
