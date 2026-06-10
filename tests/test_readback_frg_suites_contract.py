from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
PY_BIN = str(ROOT / "venv/bin/python") if (ROOT / "venv/bin/python").exists() else sys.executable


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_tierb_beta_triplet_defaults_and_deltas() -> None:
    tierb = _load_module(ROOT / "experiments/scripts/run_readback_tierB.py", "tierb_mod")
    baseline, beta1, beta2, d1, d2 = tierb._resolve_beta_triplet(
        beta_rb_baseline=0.0,
        beta_rb_test=1.0,
        frg_beta2=None,
    )
    assert baseline == 0.0
    assert beta1 == 1.0
    assert beta2 == 2.0
    assert d1 == 1.0
    assert d2 == 2.0
    assert tierb._baseline_branch_label(0.0).startswith("off branch")


def test_tierb_beta_triplet_custom_baseline() -> None:
    tierb = _load_module(ROOT / "experiments/scripts/run_readback_tierB.py", "tierb_mod_custom")
    baseline, beta1, beta2, d1, d2 = tierb._resolve_beta_triplet(
        beta_rb_baseline=1.0,
        beta_rb_test=1.1,
        frg_beta2=1.2,
    )
    assert baseline == 1.0
    assert beta1 == 1.1
    assert beta2 == 1.2
    assert abs(d1 - 0.1) < 1e-12
    assert abs(d2 - 0.2) < 1e-12
    assert tierb._baseline_branch_label(1.0).startswith("reference branch")


def test_tierb_beta_triplet_rejects_invalid_combinations() -> None:
    tierb = _load_module(ROOT / "experiments/scripts/run_readback_tierB.py", "tierb_mod_invalid")
    invalid = [
        dict(beta_rb_baseline=0.0, beta_rb_test=0.0, frg_beta2=2.0),
        dict(beta_rb_baseline=0.0, beta_rb_test=1.0, frg_beta2=0.0),
        dict(beta_rb_baseline=0.0, beta_rb_test=1.0, frg_beta2=1.0),
    ]
    for cfg in invalid:
        try:
            tierb._resolve_beta_triplet(**cfg)
        except ValueError:
            pass
        else:
            raise AssertionError(f"Expected ValueError for cfg={cfg}")


def test_tierc_gain_stability_classification() -> None:
    tierc = _load_module(ROOT / "experiments/scripts/run_readback_tierC.py", "tierc_mod")
    passed = tierc._classify_gain_stability(frg_ratio_b=1.0, ratio_min=0.8, ratio_max=1.25)
    failed_low = tierc._classify_gain_stability(frg_ratio_b=0.5, ratio_min=0.8, ratio_max=1.25)
    failed_high = tierc._classify_gain_stability(frg_ratio_b=1.4, ratio_min=0.8, ratio_max=1.25)
    unknown = tierc._classify_gain_stability(frg_ratio_b=None, ratio_min=0.8, ratio_max=1.25)

    assert passed[0] is True
    assert passed[1] == "Pass"
    assert passed[2] == "linear-ish"

    assert failed_low[0] is False
    assert failed_low[1] == "Fail"
    assert failed_low[2] == "concave/kink"

    assert failed_high[0] is False
    assert failed_high[1] == "Fail"
    assert failed_high[2] == "superlinear/kink"

    assert unknown[0] is None
    assert unknown[1] == "Insufficient-data"
    assert unknown[2] == "unknown"


def test_mixed_suite_aggregation_is_rejected_unless_opt_in(tmp_path: Path) -> None:
    runs_root = tmp_path / "runs"
    out_dir = tmp_path / "out"
    thresholds_path = tmp_path / "thresholds.json"
    thresholds_path.write_text(
        json.dumps(
            {
                "OCR_active_min": 0.05,
                "FRG1_min": 0.005,
                "FRG2_min": 0.005,
                "FRG_saturation_ratio_min": 0.6,
                "LCE_auc_min": 0.01,
                "DeltaRLI_auc_abs_min": 0.01,
            }
        ),
        encoding="utf-8",
    )

    a_dir = runs_root / "cA" / "simulation-v16-cuda" / "seed-1"
    b_dir = runs_root / "cB" / "simulation-v16-cuda" / "seed-1"
    a_dir.mkdir(parents=True, exist_ok=True)
    b_dir.mkdir(parents=True, exist_ok=True)
    (a_dir / "scores.json").write_text(
        json.dumps(
            {
                "frg_suite": "A",
                "OCR_active_median_rb": 0.06,
                "FRG1_median": 0.01,
                "FRG2_median": 0.01,
                "FRG_saturation_ratio": 0.7,
                "LCE_C_auc": 0.02,
                "DeltaRLI_auc": 0.02,
                "decision_loose": "Effective",
                "decision_strict": "Effective",
                "paper15_effective": True,
            }
        ),
        encoding="utf-8",
    )
    (b_dir / "scores.json").write_text(
        json.dumps(
            {
                "frg_suite": "B",
                "OCR_active_B": 0.01,
                "FRG1_B": 0.8,
                "FRG2_B": 0.82,
                "FRG_ratio_B": 1.025,
                "LCE_C_auc": 0.01,
                "DeltaRLI_auc": 0.01,
                "decision_gain_stability": "Pass",
                "decision_gain_stability_B": "Pass",
            }
        ),
        encoding="utf-8",
    )

    base_cmd = [
        PY_BIN,
        str(ROOT / "experiments/scripts/summarize_landscape_efficacy.py"),
        "--runs-root",
        str(runs_root),
        "--conditions",
        "cA,cB",
        "--sim-stem",
        "simulation-v16-cuda",
        "--seed",
        "1",
        "--thresholds-json",
        str(thresholds_path),
        "--out-dir",
        str(out_dir),
    ]
    proc = subprocess.run(base_cmd, capture_output=True, text=True, check=False)
    assert proc.returncode != 0
    assert "Mixed frg_suite rows detected" in (proc.stderr + proc.stdout)

    proc2 = subprocess.run([*base_cmd, "--allow-mixed-suites"], capture_output=True, text=True, check=False)
    assert proc2.returncode == 0

    tsv = out_dir / "comparison_metrics.tsv"
    text = tsv.read_text(encoding="utf-8")
    assert "\tfrg_suite\t" in text.splitlines()[0]
    assert "\tA\t" in text
    assert "\tB\t" in text
