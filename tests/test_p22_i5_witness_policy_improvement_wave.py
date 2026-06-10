from __future__ import annotations

import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_i5_wave_runner_emits_expected_summary(tmp_path: Path) -> None:
    out_root = tmp_path / "p22-i5"
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "experiments/scripts/p22_i5_witness_policy_improvement_wave.py"),
        "--out-root",
        str(out_root),
    ]
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    assert proc.returncode == 0, proc.stdout

    summary_path = out_root / "reports" / "p22_i5_witness_policy_improvement_wave_summary_v1.json"
    payload = json.loads(summary_path.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "p22_i5_witness_policy_improvement_wave_summary_v1"
    assert payload["checks"]["all_pass"] is True
    assert payload["promotion_gate"]["status"] in {
        "candidate_upgrade_available_explore_only",
        "no_upgrade_justified",
    }
    assert payload["daughter_prediction_target_semantics"]["primary_target"] == "later_daughter_support_centroids"
