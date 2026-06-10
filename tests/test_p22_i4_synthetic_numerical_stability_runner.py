from __future__ import annotations

import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_section4_runner_emits_all_pass(tmp_path: Path) -> None:
    out_root = tmp_path / "p22-section4"
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "experiments/scripts/p22_i4_synthetic_numerical_stability_runner.py"),
        "--out-root",
        str(out_root),
        "--grid-size",
        "97",
        "--mu-sweep=-0.30,-0.10,0.00,0.10,0.20,0.30",
        "--noise-scales=0.0000,0.0004,0.0008,0.0012",
        "--smoothing-scales=0.0,0.8,1.1",
        "--fit-window-radii=5,7,9",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    assert proc.returncode == 0, proc.stdout

    summary_path = out_root / "reports" / "p22_i4_synthetic_numerical_stability_summary_v1.json"
    payload = json.loads(summary_path.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "p22_i4_synthetic_numerical_stability_summary_v1"
    assert payload["checks"]["all_pass"] is True
    assert payload["checks"]["finite_difference_crosscheck_path_pass"] is True
    assert payload["checks"]["sign_convention_runtime_regression_pass"] is True
    assert payload["spectral_comparison_path"]["status"] == "deferred_nondefault"
