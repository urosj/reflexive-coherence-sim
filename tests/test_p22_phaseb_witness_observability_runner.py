from __future__ import annotations

import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_phaseb_runner_emits_required_artifacts_and_metadata(tmp_path: Path) -> None:
    out_root = tmp_path / "p22-phaseb"
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "experiments/scripts/p22_phaseb_witness_observability_runner.py"),
        "--out-root",
        str(out_root),
        "--step-count",
        "9",
        "--grid-size",
        "97",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    assert proc.returncode == 0, proc.stdout

    summary_path = out_root / "reports" / "p22_phaseb_normal_form_observability_summary_v1.json"
    auth_rows_path = out_root / "reports" / "p22_phaseb_authoritative_per_step_rows_v1.json"
    comp_rows_path = out_root / "reports" / "p22_phaseb_comparison_per_step_rows_v1.json"
    disagreement_path = out_root / "reports" / "p22_phaseb_dual_surface_disagreement_v1.json"
    manifest_path = out_root / "p22_root_manifest_v1.json"

    for path in (summary_path, auth_rows_path, comp_rows_path, disagreement_path, manifest_path):
        assert path.exists(), str(path)

    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert summary["schema_id"] == "p22_phaseb_normal_form_observability_summary_v1"
    assert summary["checks"]["all_pass"] is True

    auth_rows_payload = json.loads(auth_rows_path.read_text(encoding="utf-8"))
    rows = auth_rows_payload["rows"]
    assert len(rows) == 9
    first = rows[0]
    assert first["authoritative_fitting_surface"] == summary["authoritative_fitting_surface"]
    assert first["policy_id"] == "p22_phaseb_normal_form_witness_observability_policy_v1"
    assert first["normal_form_witness_policy_id"] == "p22_normal_form_witness_policy_v1"
    assert first["authoritative_fitting_surface_policy_id"] == "p22_authoritative_fitting_surface_lock_v1"
    assert first["additive_only_fields"] is True

    disagreement = json.loads(disagreement_path.read_text(encoding="utf-8"))
    assert disagreement["mixed_surface_summary"] is True
    assert disagreement["disagreement_field_present"] is True
