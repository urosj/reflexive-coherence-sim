from __future__ import annotations

import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _mk_row(*, combo: str, cell: str, regime: str, routeb: bool, routeb_missing: float, window_missing: float, fit080: float) -> dict:
    return {
        "packet_id": f"{combo}::{cell}",
        "combo_id": combo,
        "cell_id": cell,
        "regime": regime,
        "summary_projection": {
            "routeb_window_dip_present_any": routeb,
            "split_block_routeb_missing_fraction": routeb_missing,
            "split_block_window_stability_missing_fraction": window_missing,
        },
        "normal_form_sensitivity": {
            "sigma_metrics": {
                "0.80": {
                    "candidate_present_fraction": fit080,
                    "fit_ok_fraction": fit080,
                    "mu_positive_fraction": 1.0 if fit080 > 0.0 else 0.0,
                }
            }
        },
    }


def test_appendix_e_event_pilot_runner_emits_pass_on_mixed_tranche(tmp_path: Path) -> None:
    phasec_root = tmp_path / "phasec"
    i18_root = tmp_path / "i18"
    out_root = tmp_path / "event-pilot"
    phasec_reports = phasec_root / "reports"
    i18_reports = i18_root / "reports"
    phasec_reports.mkdir(parents=True, exist_ok=True)
    i18_reports.mkdir(parents=True, exist_ok=True)

    phasec_payload = {
        "schema_id": "p22_phasec_offline_bridge_summary_v1",
        "policy_id": "p22_phasec_offline_bridge_validation_policy_v1",
        "phasec_rows": [
            _mk_row(
                combo="fs0p00-tb0p50-ss0p08-sl0p35",
                cell="cell1",
                regime="stable",
                routeb=True,
                routeb_missing=0.0,
                window_missing=0.0,
                fit080=0.02,
            ),
            _mk_row(
                combo="fs0p10-tb0p50-ss0p08-sl0p50",
                cell="cell4",
                regime="stable",
                routeb=False,
                routeb_missing=1.0,
                window_missing=1.0,
                fit080=0.0,
            ),
            _mk_row(
                combo="fs0p00-tb0p50-ss0p05-sl0p50",
                cell="cell1",
                regime="unstable",
                routeb=True,
                routeb_missing=0.0,
                window_missing=0.0,
                fit080=0.02,
            ),
            _mk_row(
                combo="fs0p10-tb0p50-ss0p05-sl0p35",
                cell="cell4",
                regime="unstable",
                routeb=True,
                routeb_missing=0.0,
                window_missing=0.0,
                fit080=0.02,
            ),
        ],
    }
    (phasec_reports / "p22_phasec_offline_bridge_summary_v1.json").write_text(
        json.dumps(phasec_payload, indent=2) + "\n",
        encoding="utf-8",
    )

    i18_payload = {
        "schema_id": "p21e_i18_shadow_adjudication_table_v1",
        "policy_id": "p21e_i18_shadow_adjudication_test_policy_v1",
        "rows": [
            {
                "source_surface": "e017_anchor_full",
                "combo_id": "fs0p00-tb0p50-ss0p08-sl0p35",
                "cell_id": "cell1",
                "shadow_label": "routeb_legible_split_support",
            },
            {
                "source_surface": "e017_anchor_full",
                "combo_id": "fs0p10-tb0p50-ss0p08-sl0p50",
                "cell_id": "cell4",
                "shadow_label": "routeb_legible_split_support",
            },
            {
                "source_surface": "e017_anchor_full",
                "combo_id": "fs0p00-tb0p50-ss0p05-sl0p50",
                "cell_id": "cell1",
                "shadow_label": "interface_replacement_split_adjacent",
            },
            {
                "source_surface": "e017_anchor_full",
                "combo_id": "fs0p10-tb0p50-ss0p05-sl0p35",
                "cell_id": "cell4",
                "shadow_label": "blocked_split_adjacent",
            },
        ],
    }
    (i18_reports / "p21e_i18_shadow_adjudication_table_v1.json").write_text(
        json.dumps(i18_payload, indent=2) + "\n",
        encoding="utf-8",
    )

    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "experiments/scripts/p22_appendix_e_event_pilot_runner.py"),
        "--out-root",
        str(out_root),
        "--phasec-root",
        str(phasec_root),
        "--i18-root",
        str(i18_root),
    ]
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    assert proc.returncode == 0, proc.stdout

    summary_path = out_root / "reports" / "p22_appendix_e_event_pilot_summary_v1.json"
    rows_path = out_root / "reports" / "p22_appendix_e_event_pilot_rows_v1.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    rows = json.loads(rows_path.read_text(encoding="utf-8"))["rows"]

    assert summary["schema_id"] == "p22_appendix_e_event_pilot_summary_v1"
    assert summary["checks"]["all_pass"] is True
    assert summary["counts"]["event_positive_interface_count"] == 0
    assert summary["counts"]["event_positive_blocked_count"] == 0
    assert any(r["appendix_c_event_status"] == "semantic_event_report_only" for r in rows)
