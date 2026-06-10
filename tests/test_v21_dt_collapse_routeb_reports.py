from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_dt_collapse_routeb_evaluability as routeb_eval  # noqa: E402
import v21_dt_collapse_routeb_window_stability as routeb_stability  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _summary_payload(*, source_path: Path, ratio: float, first_dip_step: int | None, duration: int) -> dict:
    return {
        "schema_id": "v20_dt_collapse_summary_v1",
        "source_kind": "hook_stream",
        "source_path": str(source_path),
        "selected_range": {
            "dt_collapse_ratio_baseline_over_min": ratio,
            "first_dip_step": first_dip_step,
            "duration_below_threshold_steps": duration,
            "dt_fraction_below_0p8_baseline": 0.0,
            "candidate_class_counts": {"none": 1},
        },
        "section11_checks": {
            "rows_nonempty_hard_check_pass": True,
            "dt_source_present_hard_check_pass": True,
            "dt_policy_fail_closed_hard_check_pass": True,
        },
        "section12_watchlist": {"metric_spike_overlap_detected": "ok"},
    }


def test_v21_routeb_evaluability_build_report(tmp_path: Path) -> None:
    hook = tmp_path / "hook.jsonl"
    hook.write_text("{}\n", encoding="utf-8")

    c1_dip = _write_json(tmp_path / "c1_dip.json", _summary_payload(source_path=hook, ratio=12.0, first_dip_step=549, duration=6))
    c1_control = _write_json(tmp_path / "c1_control.json", _summary_payload(source_path=hook, ratio=1.0, first_dip_step=None, duration=0))
    c1_shift = _write_json(tmp_path / "c1_shift.json", _summary_payload(source_path=hook, ratio=9.0, first_dip_step=None, duration=0))
    c4_dip = _write_json(tmp_path / "c4_dip.json", _summary_payload(source_path=hook, ratio=8.0, first_dip_step=429, duration=7))
    c4_control = _write_json(tmp_path / "c4_control.json", _summary_payload(source_path=hook, ratio=1.0, first_dip_step=None, duration=0))
    c4_shift = _write_json(tmp_path / "c4_shift.json", _summary_payload(source_path=hook, ratio=5.0, first_dip_step=None, duration=0))

    report = routeb_eval.build_report(
        cell1_dip_path=c1_dip,
        cell1_control_path=c1_control,
        cell1_shift_path=c1_shift,
        cell4_dip_path=c4_dip,
        cell4_control_path=c4_control,
        cell4_shift_path=c4_shift,
        routeb_policy_id="v21_dt_collapse_routeb_evaluability_packets_v1",
    )
    assert report["schema_id"] == "v20_dt_collapse_routeb_evaluability_report_v1"
    assert report["key_findings"]["cell1_routeb_informative"] is True
    assert report["key_findings"]["cell4_routeb_informative"] is True
    assert report["key_findings"]["timeshift_falsification_pass"] is True
    assert report["section11_checks"]["all_windows_hook_authoritative_hard_check_pass"] is True
    assert report["interpretation_scope"]["level"] == "A"
    assert report["interpretation_scope"]["target"] == 1


def test_v21_routeb_window_stability_build_report(tmp_path: Path) -> None:
    hook = tmp_path / "hook.jsonl"
    hook.write_text("{}\n", encoding="utf-8")

    paths: list[Path] = []
    base = {
        ("cell1", "dip"): (500, 600, 549, 6, 12.0),
        ("cell1", "control"): (300, 400, None, 0, 1.0),
        ("cell1", "shift"): (600, 700, None, 0, 9.0),
        ("cell4", "dip"): (400, 500, 429, 7, 8.0),
        ("cell4", "control"): (250, 350, None, 0, 1.0),
        ("cell4", "shift"): (500, 600, None, 0, 5.5),
    }
    offsets = [-20, -10, 0, 10, 20]

    for (cell, family), (b0, b1, dip_step, duration, ratio) in base.items():
        for off in offsets:
            s0 = b0 + off
            s1 = b1 + off
            root = tmp_path / f"v21-gic-dt-collapse-r6-{cell}-{family}-{s0}-{s1}-2026-03-09-r1"
            path = root / "reports" / "dt_collapse_summary_v1.json"
            payload = _summary_payload(
                source_path=hook,
                ratio=ratio,
                first_dip_step=dip_step,
                duration=duration,
            )
            _write_json(path, payload)
            paths.append(path)

    report = routeb_stability.build_report(
        summary_paths=paths,
        expected_offsets=offsets,
        window_stability_policy_id="v21_dt_collapse_routeb_window_stability_local_neighborhood_v1",
    )
    assert report["schema_id"] == "v20_dt_collapse_routeb_window_stability_v1"
    assert report["key_findings"]["routeb_local_window_stability_pass"] is True
    assert len(report["rows"]) == 30
    assert report["section11_checks"]["all_hook_authoritative_source_hard_check_pass"] is True
    assert report["interpretation_scope"]["level"] == "A"
    assert report["interpretation_scope"]["target"] == 1
