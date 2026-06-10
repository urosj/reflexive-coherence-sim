from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_dt_collapse_lens as lens  # noqa: E402


def _write_jsonl(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    return path


def _hook_rows() -> list[dict]:
    rows: list[dict] = []
    rows.append({"record_type": "hook_stream_metadata", "schema_id": "test"})
    for step in range(1, 13):
        dt = 0.00625
        if step == 8:
            dt = 0.0010
        detg = 100.0 + float(step)
        if step == 8:
            detg = 250.0
        rb = 0.01
        if step == 8:
            rb = 0.50
        rows.append({"stage": "post_core_pre_closure", "step": step, "dt": dt})
        rows.append({"stage": "post_g_postblend", "step": step, "detg_mean": detg})
        rows.append({"stage": "post_K_raw", "step": step, "rb_term_metric_update_norm": rb})
    return rows


def _hook_rows_missing_geom() -> list[dict]:
    rows: list[dict] = []
    rows.append({"record_type": "hook_stream_metadata", "schema_id": "test"})
    for step in range(1, 13):
        dt = 0.00625
        if step == 8:
            dt = 0.0010
        rows.append({"stage": "post_core_pre_closure", "step": step, "dt": dt})
        rows.append({"stage": "post_K_raw", "step": step, "rb_term_metric_update_norm": 0.01})
    return rows


def test_choose_source_prefers_run_log_hook_stream(tmp_path: Path) -> None:
    hook_rel = Path("outputs/test-hook.jsonl")
    hook_path = _write_jsonl(tmp_path / hook_rel, _hook_rows())
    run_log = tmp_path / "run.log"
    run_log.write_text(f"Using device: cuda\n[TELEMETRY] hook_stream={hook_rel.as_posix()}\n", encoding="utf-8")

    selected, kind, run_log_resolved = lens._choose_source(  # noqa: SLF001
        run_log_path=run_log,
        hook_stream_path=None,
        telemetry_jsonl_path=None,
        repo_root=tmp_path,
    )

    assert selected == hook_path.resolve()
    assert kind == "hook_stream_from_run_log"
    assert run_log_resolved == run_log.resolve()


def test_build_dt_collapse_payloads_flags_dip_and_spikes(tmp_path: Path) -> None:
    hook_path = _write_jsonl(tmp_path / "hook.jsonl", _hook_rows())
    rows_payload, summary_payload = lens.build_dt_collapse_payloads(
        source_path=hook_path,
        source_kind="hook_stream",
        source_run_log_path=None,
        s0=5,
        s1=10,
        w_pre=4,
        w_post=2,
        k_dt=2.0,
        k_geom=2.0,
        k_metric=2.0,
        detg_floor=1e-30,
    )

    assert rows_payload["schema_id"] == "v20_dt_collapse_rows_v1"
    assert summary_payload["schema_id"] == "v20_dt_collapse_summary_v1"
    counts = summary_payload["selected_range"]["candidate_class_counts"]
    assert counts.get("strong", 0) >= 1
    assert summary_payload["selected_range"]["first_dip_step"] == 8
    assert summary_payload["section11_checks"]["dt_source_present_hard_check_pass"] is True
    assert summary_payload["section12_watchlist"]["dt_dip_detected"] == "warn"


def test_build_dt_collapse_payloads_marks_degraded_when_geom_surface_missing(tmp_path: Path) -> None:
    hook_path = _write_jsonl(tmp_path / "hook_missing_geom.jsonl", _hook_rows_missing_geom())
    rows_payload, summary_payload = lens.build_dt_collapse_payloads(
        source_path=hook_path,
        source_kind="hook_stream",
        source_run_log_path=None,
        s0=5,
        s1=10,
        w_pre=4,
        w_post=2,
        k_dt=2.0,
        k_geom=2.0,
        k_metric=2.0,
        detg_floor=1e-30,
    )

    row8 = next(rec for rec in rows_payload["rows"] if int(rec["step"]) == 8)
    assert row8["dt_dip_flag"] is True
    assert row8["candidate_class"] == "stiffness_only"
    assert "missing_geom_churn_surface" in row8["classification_degraded_due_to_missing_surfaces"]
    assert summary_payload["selected_range"]["classification_degraded_rows_count"] >= 1
    assert (
        summary_payload["selected_range"]["classification_degraded_reason_counts"]["missing_geom_churn_surface"] >= 1
    )
    assert summary_payload["section12_watchlist"]["missing_spike_surface_for_dt_dips"] == "warn"
