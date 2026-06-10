from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
PY_BIN = str(ROOT / "venv/bin/python") if (ROOT / "venv/bin/python").exists() else sys.executable


def _write_series(
    dst: Path,
    *,
    rg: np.ndarray,
    rm: np.ndarray,
    p2r: np.ndarray,
    hn: np.ndarray,
    churn: np.ndarray,
) -> None:
    n = rg.size
    np.savez_compressed(
        dst,
        step=np.arange(n, dtype=np.int64),
        Rg=rg.astype(np.float64),
        Aq=np.full(n, 0.05, dtype=np.float64),
        perimeter=np.full(n, 0.02, dtype=np.float64),
        p2r=p2r.astype(np.float64),
        Hn=hn.astype(np.float64),
        ring=np.full(n, 1.0, dtype=np.float64),
        cortexJ=np.full(n, np.nan, dtype=np.float64),
        A_M=np.where(np.isfinite(rm), rm * rm * np.pi, np.nan),
        R_M=rm.astype(np.float64),
        mask_churn=churn.astype(np.float64),
    )


def _classify(series_path: Path, *, field_scores_json: Path | None = None) -> dict:
    out = series_path.with_name("classifier.json")
    cmd = [
        PY_BIN,
        str(ROOT / "experiments/scripts/classify_field_failure_mode.py"),
        "--field-series-npz",
        str(series_path),
        "--out-json",
        str(out),
    ]
    if field_scores_json is not None:
        cmd.extend(["--field-scores-json", str(field_scores_json)])
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return json.loads(out.read_text(encoding="utf-8"))


def test_classifier_identifies_internal_implosion_fixture(tmp_path: Path) -> None:
    n = 120
    rg = np.linspace(12.0, 8.0, n)
    rm = np.full(n, 0.62)
    p2r = np.linspace(4.0, 8.5, n)
    hn = np.linspace(0.92, 0.72, n)
    churn = np.zeros(n)
    series = tmp_path / "internal_series.npz"
    _write_series(series, rg=rg, rm=rm, p2r=p2r, hn=hn, churn=churn)

    payload = _classify(series)
    assert payload["mode"] == "internal_implosion"
    assert payload["confidence"] > 0.0
    assert payload["fp_mask_available"] is True
    assert payload["fp_mask_is_synthetic"] is False
    assert payload["fp_mask_evidence_source"] == "telemetry"
    assert payload["fp_mode_evidence_missing"] == []
    assert payload["fp_failure_detected"] is True
    # Invariant: internal_implosion requires size collapse AND (peak or entropy) evidence.
    features = payload["features"]
    assert features.get("internal_size_signal") is True
    assert (features.get("internal_peak_signal") is True) or (features.get("internal_entropy_signal") is True)


def test_classifier_identifies_domain_contractile_fixture(tmp_path: Path) -> None:
    n = 120
    rm = np.linspace(0.8, 0.45, n)
    rg = np.linspace(20.0, 11.0, n)  # correlated shrink
    p2r = np.linspace(5.0, 5.5, n)
    hn = np.linspace(0.86, 0.84, n)
    churn = np.where(np.arange(n) % 10 == 0, 0.3, 0.02).astype(np.float64)
    series = tmp_path / "domain_series.npz"
    _write_series(series, rg=rg, rm=rm, p2r=p2r, hn=hn, churn=churn)

    payload = _classify(series)
    assert payload["mode"] == "domain_contractile"
    assert payload["confidence"] > 0.0
    assert payload["fp_failure_detected"] is True
    features = payload["features"]
    assert "corr_RM_lag1_Rg_full" in features
    assert "corr_RM_lag2_Rg_full" in features
    assert "corr_RM_lag5_Rg_full" in features
    assert "delta_Rg_after_update_mean" in features
    assert "delta_RM_at_update_mean" in features
    assert "event_audit" in payload
    assert "mask_update_frame_idxs" in payload["event_audit"]
    assert "RM_before_update" in payload["event_audit"]
    assert "RM_after_update" in payload["event_audit"]
    assert len(payload["event_audit"]["mask_update_frame_idxs"]) > 0


def test_mode2_invariant_internal_implies_failure_and_implosion_signals(tmp_path: Path) -> None:
    n = 120
    rg = np.linspace(14.0, 8.0, n)
    rm = np.full(n, 0.62)
    p2r = np.linspace(3.5, 7.0, n)
    hn = np.linspace(0.93, 0.80, n)
    churn = np.zeros(n)
    series = tmp_path / "mode2_invariant_series.npz"
    _write_series(series, rg=rg, rm=rm, p2r=p2r, hn=hn, churn=churn)

    payload = _classify(series)
    if payload["mode"] == "internal_implosion":
        features = payload["features"]
        assert payload["fp_failure_detected"] is True
        assert features.get("internal_size_signal") is True
        assert (features.get("internal_peak_signal") is True) or (features.get("internal_entropy_signal") is True)


def test_mixed_requires_internal_size_signal_not_just_peak_entropy(tmp_path: Path) -> None:
    n = 120
    rm = np.linspace(0.8, 0.65, n)
    rg = np.linspace(10.0, 9.995, n)  # intentionally too small for size-collapse signal
    p2r = np.linspace(5.0, 8.5, n)  # peak signal strong
    hn = np.linspace(0.9, 0.75, n)  # entropy-drop signal strong
    churn = np.where(np.arange(n) % 10 == 0, 0.3, 0.02).astype(np.float64)
    series = tmp_path / "mixed_size_guard_series.npz"
    _write_series(series, rg=rg, rm=rm, p2r=p2r, hn=hn, churn=churn)

    payload = _classify(series)
    features = payload["features"]
    assert features.get("internal_size_signal") is False
    assert payload["mode"] != "mixed"
    assert payload["mode"] == "domain_contractile"


def test_mixed_invariants_and_mode_evidence_fields(tmp_path: Path) -> None:
    n = 120
    rm = np.linspace(0.8, 0.45, n)
    rg = np.linspace(20.0, 11.0, n)  # size collapse
    p2r = np.linspace(4.0, 7.0, n)  # peak signal
    hn = np.linspace(0.9, 0.78, n)  # entropy signal
    churn = np.where(np.arange(n) % 10 == 0, 0.3, 0.02).astype(np.float64)
    series = tmp_path / "mixed_series.npz"
    _write_series(series, rg=rg, rm=rm, p2r=p2r, hn=hn, churn=churn)

    payload = _classify(series)
    features = payload["features"]
    assert payload["mode"] == "mixed"
    assert payload["fp_failure_detected"] is True
    assert features.get("domain_driver_contractile") is True
    assert features.get("internal_signal") is True
    assert features.get("internal_size_signal") is True

    mode_evidence = payload.get("mode_evidence")
    assert isinstance(mode_evidence, dict)
    assert "domain" in mode_evidence
    assert "internal" in mode_evidence
    assert isinstance(mode_evidence["domain"], (int, float))
    assert isinstance(mode_evidence["internal"], (int, float))

    hint = payload.get("mixed_driver_hint")
    assert hint in {"domain_first", "internal_first", "unclear"}


def test_classifier_leaves_stable_blob_undetermined(tmp_path: Path) -> None:
    n = 120
    rg = np.full(n, 10.0)
    rm = np.full(n, 0.6)
    p2r = np.full(n, 5.0)
    hn = np.full(n, 0.88)
    churn = np.zeros(n)
    series = tmp_path / "stable_series.npz"
    _write_series(series, rg=rg, rm=rm, p2r=p2r, hn=hn, churn=churn)

    payload = _classify(series)
    assert payload["mode"] == "undetermined"
    assert payload["fp_failure_detected"] is False
    assert "undetermined_reason" in payload
    assert isinstance(payload["undetermined_reason"], list)
    assert "no_strong_Rg_slope" in payload["undetermined_reason"]
    assert "no_entropy_drop" in payload["undetermined_reason"]


def test_classifier_reports_missing_mask_evidence_when_mask_is_derived(tmp_path: Path) -> None:
    n = 40
    rg = np.linspace(10.0, 9.0, n)
    rm = np.full(n, 0.6)
    p2r = np.linspace(5.0, 5.5, n)
    hn = np.linspace(0.9, 0.88, n)
    churn = np.zeros(n)
    series = tmp_path / "derived_series.npz"
    _write_series(series, rg=rg, rm=rm, p2r=p2r, hn=hn, churn=churn)

    field_scores = tmp_path / "field_scores.json"
    field_scores.write_text(
        json.dumps(
            {
                "fp_mask_available": True,
                "fp_mask_is_synthetic": True,
                "fp_mask_evidence_source": "derived",
            }
        ),
        encoding="utf-8",
    )

    payload = _classify(series, field_scores_json=field_scores)
    assert payload["fp_mask_evidence_source"] == "derived"
    assert payload["fp_mode_evidence_missing"] == ["mask"]


def test_classifier_marks_corr_insufficient_samples_on_short_series(tmp_path: Path) -> None:
    n = 6
    rg = np.linspace(10.0, 9.7, n)
    rm = np.full(n, 0.6)
    p2r = np.linspace(5.0, 5.05, n)
    hn = np.linspace(0.9, 0.899, n)
    churn = np.zeros(n)
    series = tmp_path / "short_series.npz"
    _write_series(series, rg=rg, rm=rm, p2r=p2r, hn=hn, churn=churn)

    payload = _classify(series)
    assert payload["mode"] == "undetermined"
    assert "corr_insufficient_samples" in payload["undetermined_reason"]


def test_update_field_scores_includes_mode_evidence_and_mixed_hint(tmp_path: Path) -> None:
    n = 120
    rm = np.linspace(0.8, 0.45, n)
    rg = np.linspace(20.0, 11.0, n)
    p2r = np.linspace(4.0, 7.0, n)
    hn = np.linspace(0.9, 0.78, n)
    churn = np.where(np.arange(n) % 10 == 0, 0.3, 0.02).astype(np.float64)
    series = tmp_path / "field_scores_contract_series.npz"
    _write_series(series, rg=rg, rm=rm, p2r=p2r, hn=hn, churn=churn)

    field_scores_path = tmp_path / "field_scores.json"
    field_scores_path.write_text(
        json.dumps(
            {
                "schema_name": "FieldPersistenceSample",
                "schema_version": "13B.1.1",
                "source_field": "C_direct",
                "fp_mask_available": True,
                "fp_mask_is_synthetic": False,
                "fp_mask_evidence_source": "telemetry",
                "support_mode": "topq",
                "tail_fraction": 0.25,
                "fp_tail_samples": 30,
                "boundary_radius": 2,
                "n_frames": int(n),
                "steps_first": 0,
                "steps_last": int(n - 1),
                "metrics_full": {},
                "metrics_tail": {},
                "classifier": {},
                "paths": {},
            }
        ),
        encoding="utf-8",
    )

    out = tmp_path / "classifier.json"
    cmd = [
        PY_BIN,
        str(ROOT / "experiments/scripts/classify_field_failure_mode.py"),
        "--field-series-npz",
        str(series),
        "--field-scores-json",
        str(field_scores_path),
        "--out-json",
        str(out),
        "--update-field-scores",
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    updated = json.loads(field_scores_path.read_text(encoding="utf-8"))
    classifier = updated.get("classifier", {})
    detailed = updated.get("classifier_detailed", {})
    assert "mode_evidence" in classifier
    assert "mixed_driver_hint" in classifier
    assert classifier.get("mixed_driver_hint") in {"domain_first", "internal_first", "unclear"}
    assert isinstance(classifier.get("mode_evidence"), dict)
    assert "domain" in classifier["mode_evidence"]
    assert "internal" in classifier["mode_evidence"]
    assert detailed.get("mixed_driver_hint") in {"domain_first", "internal_first", "unclear"}
