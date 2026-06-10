from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section2_runner_audit as audit  # noqa: E402


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_analyze_entrypoint_detects_blocking_literal_without_sim_script(tmp_path: Path) -> None:
    repo = tmp_path
    path = _write(
        repo / "experiments" / "scripts" / "v20_blocker.py",
        'SIM = "simulations/active/simulation-v19-cuda.py"\n',
    )
    row = audit.analyze_entrypoint(path, repo_root=repo)
    assert row["status"] == "fail"
    assert row["is_blocking_for_v21"] is True


def test_analyze_entrypoint_warns_for_legacy_default_with_override(tmp_path: Path) -> None:
    repo = tmp_path
    path = _write(
        repo / "experiments" / "scripts" / "run_v19_readback_persistence_controls.py",
        'ap.add_argument("--sim-script", default="simulations/active/simulation-v19-cuda.py")\n',
    )
    row = audit.analyze_entrypoint(path, repo_root=repo)
    assert row["status"] == "warn"
    assert row["is_blocking_for_v21"] is False


def test_build_runner_audit_passes_for_parametric_required_entrypoints(tmp_path: Path) -> None:
    repo = tmp_path
    scripts = repo / "experiments" / "scripts"
    _write(
        scripts / "run_v19_readback_persistence_controls.py",
        'ap.add_argument("--sim-script", default="simulations/active/simulation-v19-cuda.py")\n',
    )
    _write(
        scripts / "run_v21_readback_persistence_controls.py",
        "DEFAULT_SIM_SCRIPT='simulations/active/simulation-v21-cuda.py'\n",
    )
    _write(
        scripts / "v20_section6c_perturb_tranche.py",
        'def x():\n'
        '  t="simulation-v19-cuda.py"\n'
        '  # has explicit override\n'
        '  print("--sim-script", t)\n',
    )
    _write(scripts / "v20_other.py", "print('no sim assumptions')\n")

    payload = audit.build_runner_audit(repo_root=repo)
    hard = payload["hard_checks"]
    assert hard["required_entrypoints_exist_hard_check_pass"] is True
    assert hard["required_entrypoints_parametric_hard_check_pass"] is True
    assert hard["v20_entrypoints_blocking_count_zero_hard_check_pass"] is True
    assert hard["all_pass"] is True

    dumped = json.dumps(payload, sort_keys=True)
    assert "run_v21_readback_persistence_controls.py" in dumped
