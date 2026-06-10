from __future__ import annotations

import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_e0_event_policy_lock_emits_expected_pins(tmp_path: Path) -> None:
    out_root = tmp_path / "p22-e0-policy-lock"
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "experiments/scripts/p22_e0_appendix_c_event_policy_lock.py"),
        "--out-root",
        str(out_root),
    ]
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    assert proc.returncode == 0, proc.stdout

    summary_path = out_root / "reports" / "p22_e0_appendix_c_event_policy_lock_v1.json"
    payload = json.loads(summary_path.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "p22_e0_appendix_c_event_policy_lock_v1"
    assert payload["checks"]["all_pass"] is True
    assert payload["locked_pins"]["witness_policy_id"] == "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1"
    assert payload["locked_pins"]["event_policy_id"] == "p22_appendix_c_event_policy_report_only_v1"
    assert payload["locked_pins"]["runtime_action_cap"] == "emit_only"
