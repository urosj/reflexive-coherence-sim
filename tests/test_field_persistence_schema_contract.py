from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from experiments.scripts.field_persistence_schema import (
    SCHEMA_NAME,
    SCHEMA_VERSION,
    validate_field_scores_packet,
)


ROOT = Path(__file__).resolve().parents[1]
PY_BIN = str(ROOT / "venv/bin/python") if (ROOT / "venv/bin/python").exists() else sys.executable


def _valid_packet(tmp_path: Path) -> dict:
    return {
        "schema_name": SCHEMA_NAME,
        "schema_version": SCHEMA_VERSION,
        "source_field": "C_direct",
        "fp_mask_available": True,
        "fp_mask_is_synthetic": False,
        "fp_mask_evidence_source": "telemetry",
        "support_mode": "topq",
        "tail_fraction": 0.25,
        "fp_tail_samples": 3,
        "boundary_radius": 1,
        "n_frames": 4,
        "steps_first": 0,
        "steps_last": 3,
        "metrics_full": {
            "Rg_median": 1.0,
            "Aq_median": 0.1,
            "perimeter_median": 0.2,
            "p2r_median": 2.0,
            "Hn_median": 0.8,
            "ring_median": 1.1,
        },
        "metrics_tail": {
            "Rg_median": 1.0,
            "Aq_median": 0.1,
            "perimeter_median": 0.2,
            "p2r_median": 2.0,
            "Hn_median": 0.8,
            "ring_median": 1.1,
        },
        "classifier": {
            "mode": "undetermined",
            "corr_RM_Rg_tail": 0.0,
            "delta_Rg_tail": 0.0,
            "delta_RM_tail": 0.0,
            "delta_p2r_tail": 0.0,
            "delta_Hn_tail": 0.0,
        },
        "paths": {
            "artifact_dir": str(tmp_path),
            "fields_npz": str(tmp_path / "fields.npz"),
            "telemetry_jsonl": str(tmp_path / "telemetry.jsonl"),
            "field_series_npz": str(tmp_path / "field_series.npz"),
            "field_scores_json": str(tmp_path / "field_scores.json"),
            "field_report_md": str(tmp_path / "field_report.md"),
        },
    }


def test_validate_field_scores_packet_accepts_valid_contract(tmp_path: Path) -> None:
    packet = _valid_packet(tmp_path)
    errors = validate_field_scores_packet(packet)
    assert errors == []


def test_validate_field_scores_packet_rejects_missing_required_keys(tmp_path: Path) -> None:
    packet = _valid_packet(tmp_path)
    del packet["classifier"]["delta_Hn_tail"]
    errors = validate_field_scores_packet(packet)
    assert any("classifier.delta_Hn_tail" in err for err in errors)


def test_schema_validator_cli_checks_series_keys(tmp_path: Path) -> None:
    packet = _valid_packet(tmp_path)
    scores = tmp_path / "field_scores.json"
    scores.write_text(json.dumps(packet), encoding="utf-8")

    np.savez_compressed(
        tmp_path / "field_series.npz",
        step=np.arange(4, dtype=np.int64),
        Rg=np.ones(4),
        Aq=np.ones(4),
        perimeter=np.ones(4),
        p2r=np.ones(4),
        Hn=np.ones(4),
        ring=np.ones(4),
        cortexJ=np.ones(4),
        A_M=np.ones(4),
        R_M=np.ones(4),
        # mask_churn intentionally missing
    )

    cmd = [
        PY_BIN,
        str(ROOT / "experiments/scripts/validate_field_persistence_schema.py"),
        "--scores-json",
        str(scores),
        "--check-series",
    ]
    proc = subprocess.run(cmd, check=False, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    assert proc.returncode != 0
    assert "missing series key: mask_churn" in proc.stdout
