from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
PRESETS_PATH = ROOT / "experiments" / "scripts" / "rotation_v1_presets.py"
MATRIX_RUNNER_PATH = ROOT / "experiments" / "scripts" / "run_rotation_iteration5_matrix.py"
SUMMARY_PATH = ROOT / "experiments" / "scripts" / "summarize_rotation_iteration5.py"


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_rotation_iteration5_canonical_presets_match_paper_16a_10a() -> None:
    mod = _load_module(PRESETS_PATH, "rotation_v1_presets_contract_mod")
    assert mod.CANONICAL_PRESETS == {
        "seed_only": (
            "--rotation-mode seed_only "
            "--rot-seed-kind ring "
            "--rot-seed-center auto_com "
            "--rot-seed-strength 1.0 "
            "--rot-seed-radius 0.32 "
            "--rot-seed-width 0.03"
        ),
        "warmup_vortex": (
            "--rotation-mode warmup_vortex "
            "--rot-warmup-steps 200 "
            "--rot-warmup-ramp 20 "
            "--rot-warmup-decay 20 "
            "--rot-cap-speed auto "
            "--rot-omega 0.5 "
            "--rot-sigma 0.05"
        ),
        "reflexive_gradC": (
            "--rotation-mode reflexive_gradC "
            "--rot-cap-speed auto "
            "--rot-omega 0.5 "
            "--rot-sigma 0.05"
        ),
        "reflexive_J2_memory": (
            "--rotation-mode reflexive_J2_memory "
            "--rot-cap-speed auto "
            "--rot-omega 0.5 "
            "--rot-sigma 0.05 "
            "--rot-memory-gamma 0.05"
        ),
    }


def test_rotation_iteration5_matrix_dry_run_emits_manifest_and_cases(tmp_path: Path) -> None:
    out_dir = tmp_path / "iter5-dry-run"
    cmd = [
        sys.executable,
        str(MATRIX_RUNNER_PATH),
        "--python-bin",
        sys.executable,
        "--conditions",
        "blob",
        "--nx",
        "32",
        "--ny",
        "32",
        "--steps",
        "2",
        "--warmup-steps",
        "10",
        "--omegas",
        "0.5",
        "--sigmas",
        "0.05",
        "--memory-gammas",
        "0.05",
        "--out-dir",
        str(out_dir),
        "--skip-summarize",
        "--dry-run",
    ]
    subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)

    manifest_path = out_dir / "matrix_manifest.json"
    assert manifest_path.exists()
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    case_ids = {row["case_id"] for row in payload["cases"]}
    assert "baseline-off" in case_ids
    assert "r1a-seed-canonical" in case_ids
    assert "r1a-seed-stronger" in case_ids
    assert "r1b-warmup10-omega0.5" in case_ids
    assert "r2-reflexive_gradC-omega0.5-sigma0.05" in case_ids
    assert "r2-reflexive_J2-omega0.5-sigma0.05" in case_ids
    assert payload["canonical_presets_10A"]["seed_only"].startswith("--rotation-mode seed_only")
    assert all("tier" in row for row in payload["cases"])
    assert all("cell_id" in row for row in payload["cases"])
    assert all("envelope_hash" in row for row in payload["cases"])

    ledger_path = out_dir / "iteration5_run_ledger.json"
    assert ledger_path.exists()
    ledger_payload = json.loads(ledger_path.read_text(encoding="utf-8"))
    assert ledger_payload.get("rows"), "expected non-empty run ledger rows"
    first = ledger_payload["rows"][0]
    for key in ("run_id", "tier", "cell_id", "envelope_hash", "rotation_config_hash"):
        assert key in first


def test_rotation_iteration5_matrix_preserves_requested_python_bin_path(tmp_path: Path) -> None:
    venv_python = ROOT / "venv" / "bin" / "python"
    if not venv_python.exists():
        pytest.skip("venv python path is not present in this environment")

    out_dir = tmp_path / "iter5-python-path"
    cmd = [
        sys.executable,
        str(MATRIX_RUNNER_PATH),
        "--python-bin",
        "venv/bin/python",
        "--conditions",
        "blob",
        "--warmup-steps",
        "10",
        "--omegas",
        "0.5",
        "--sigmas",
        "0.05",
        "--memory-gammas",
        "0.05",
        "--out-dir",
        str(out_dir),
        "--skip-summarize",
        "--dry-run",
    ]
    subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)

    baseline_log = out_dir / "logs" / "blob__baseline-off.log"
    assert baseline_log.exists()
    cmd_line = baseline_log.read_text(encoding="utf-8")
    assert "venv/bin/python" in cmd_line
    assert "/usr/bin/python3" not in cmd_line


def test_rotation_iteration5_summary_marks_envelope_dirty_rows_non_attributable(
    tmp_path: Path,
) -> None:
    sidecar_path = tmp_path / "rotation_config.json"
    sidecar_path.write_text(
        json.dumps(
            {
                "resolved": {"omega": 0.5, "sigma": 0.05},
                "audits": {"rot_cfl_warn": 0.25, "rot_cfl_fail": 0.50},
            }
        ),
        encoding="utf-8",
    )

    dirty_scores = tmp_path / "dirty_scores.json"
    clean_scores = tmp_path / "clean_scores.json"
    dirty_scores.write_text(
        json.dumps(
            {
                "frg_envelope_clean": False,
                "rotation_config_hash": "hash-dirty",
                "rotation_mode_by_branch": {"rb": "reflexive_gradC"},
                "OCR_active_median_rb": 0.21,
                "FRG1_median": 0.34,
                "FRG2_median": 0.19,
                "LCE_C_auc": 4.2,
                "DeltaRLI_auc": 0.08,
                "morphology_by_branch": {
                    "rb": {
                        "metrics_tail": {"core_mass_frac_median": 0.44, "ringness_median": 0.16},
                        "ratios": {
                            "R_tail_over_init": 1.02,
                            "A_tail_over_init": 0.93,
                            "p2r_tail_over_init": 0.84,
                        },
                    }
                },
                "forcing_like": False,
                "rot_cfl_status_rb": "ok",
                "validity_label": "valid",
                "decision_loose": "Effective",
                "decision_strict": "Effective",
                "thresholds": {"OCR_active_min": 0.05},
                "rotation_sidecar_by_branch": {"rb": str(sidecar_path)},
            }
        ),
        encoding="utf-8",
    )
    clean_scores.write_text(
        json.dumps(
            {
                "frg_envelope_clean": True,
                "rotation_config_hash": "hash-clean",
                "rotation_mode_by_branch": {"rb": "off"},
                "OCR_active_median_rb": 0.17,
                "FRG1_median": 0.22,
                "FRG2_median": 0.11,
                "LCE_C_auc": 3.0,
                "DeltaRLI_auc": 0.03,
                "morphology_by_branch": {},
                "forcing_like": False,
                "rot_cfl_status_rb": "ok",
                "validity_label": "valid",
                "decision_loose": "Effective",
                "decision_strict": "Effective",
            }
        ),
        encoding="utf-8",
    )

    manifest_path = tmp_path / "matrix_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "paper": "16",
                "iteration": "5",
                "canonical_presets_10A": {
                    "seed_only": "--rotation-mode seed_only --rot-seed-kind ring --rot-seed-center auto_com --rot-seed-strength 1.0 --rot-seed-radius 0.32 --rot-seed-width 0.03"
                },
                "cases": [
                    {
                        "condition": "blob",
                        "tier": "C",
                        "cell_id": "blob",
                        "envelope_hash": "env-hash-1",
                        "case_id": "dirty-row",
                        "group": "R2_stateless",
                        "preset_name": "reflexive_gradC",
                        "run_root": str(tmp_path / "run-dirty"),
                        "packet_dir": str(tmp_path / "packet-dirty"),
                        "scores_json": str(dirty_scores),
                    },
                    {
                        "condition": "blob",
                        "tier": "C",
                        "cell_id": "blob",
                        "envelope_hash": "env-hash-1",
                        "case_id": "clean-row",
                        "group": "baseline",
                        "preset_name": "baseline_off",
                        "run_root": str(tmp_path / "run-clean"),
                        "packet_dir": str(tmp_path / "packet-clean"),
                        "scores_json": str(clean_scores),
                    },
                ],
            }
        ),
        encoding="utf-8",
    )

    out_dir = tmp_path / "summary"
    subprocess.run(
        [
            sys.executable,
            str(SUMMARY_PATH),
            "--manifest-json",
            str(manifest_path),
            "--out-dir",
            str(out_dir),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    summary_json = json.loads((out_dir / "comparison_summary.json").read_text(encoding="utf-8"))
    dirty_row = next(r for r in summary_json["rows"] if r["case_id"] == "dirty-row")
    clean_row = next(r for r in summary_json["rows"] if r["case_id"] == "clean-row")
    assert dirty_row["tier"] == "C"
    assert dirty_row["cell_id"] == "blob"
    assert dirty_row["envelope_hash"] == "env-hash-1"
    assert dirty_row["rotation_config_hash"] == "hash-dirty"
    assert dirty_row["frg_attribution"] == "non_attributable_rotation_envelope"
    assert dirty_row["FRG1_attrib"] is None
    assert clean_row["rotation_config_hash"] == "hash-clean"
    assert clean_row["FRG1_attrib"] == clean_row["FRG1"]

    summary_md = (out_dir / "comparison_summary.md").read_text(encoding="utf-8")
    assert "n/a (envelope-dirty)" in summary_md
    assert "rotation_config_hash" in summary_md

    tsv_text = (out_dir / "comparison_metrics.tsv").read_text(encoding="utf-8")
    tsv_header = tsv_text.splitlines()[0]
    for key in ("tier", "cell_id", "envelope_hash", "rotation_config_hash", "run_dir"):
        assert key in tsv_header

    threshold_manifest = json.loads(
        (out_dir / "threshold_default_manifest.json").read_text(encoding="utf-8")
    )
    assert str(sidecar_path) in threshold_manifest["referenced_rotation_sidecars"]
