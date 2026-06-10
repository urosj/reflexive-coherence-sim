from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_output_hygiene as hygiene  # noqa: E402


def test_list_v21_output_dirs_supports_top_level_and_session_prefixed(tmp_path: Path) -> None:
    (tmp_path / "outputs" / "v21-root-a").mkdir(parents=True, exist_ok=True)
    (tmp_path / "outputs" / "S9" / "v21-root-b").mkdir(parents=True, exist_ok=True)
    (tmp_path / "outputs" / "S10" / "v21-root-c").mkdir(parents=True, exist_ok=True)
    (tmp_path / "outputs" / "v20-gic-old").mkdir(parents=True, exist_ok=True)
    (tmp_path / "outputs" / "Sx" / "v21-wrong").mkdir(parents=True, exist_ok=True)

    rows = hygiene.list_v21_output_dirs(repo_root=tmp_path)
    assert rows == [
        "outputs/S10/v21-root-c",
        "outputs/S9/v21-root-b",
        "outputs/v21-root-a",
    ]


def test_build_output_manifest_accepts_session_prefixed_v21_root(tmp_path: Path) -> None:
    repo = tmp_path
    output_dir = repo / "outputs" / "S9" / "v21-compat-check"
    reports = output_dir / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    source = reports / "source.json"
    source.write_text('{"x":1}\n', encoding="utf-8")
    artifact = reports / "artifact.json"
    artifact.write_text('{"y":2}\n', encoding="utf-8")

    payload = hygiene.build_output_manifest(
        repo_root=repo,
        output_dir=output_dir,
        source_paths=[source],
        artifact_paths=[artifact],
    )
    assert payload["schema_id"] == "v21_output_manifest_v1"
    assert payload["output_root"] == "outputs/S9/v21-compat-check"
    assert payload["output_root_family"] == "outputs/S*/v21-*"
    assert payload["manifest_hash_sha256"].startswith("sha256:")
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"


def test_v21_output_hygiene_cli_roundtrip(tmp_path: Path) -> None:
    repo = tmp_path
    script = ROOT / "experiments" / "scripts" / "v21_output_hygiene.py"

    out_inventory = repo / "outputs" / "S9" / "v21-cli" / "reports" / "inventory.json"
    (repo / "outputs" / "S9" / "v21-cli").mkdir(parents=True, exist_ok=True)
    proc_list = subprocess.run(
        [
            sys.executable,
            str(script),
            "list",
            "--repo-root",
            str(repo),
            "--out-json",
            str(out_inventory),
        ],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert proc_list.returncode == 0, proc_list.stdout
    inventory_payload = json.loads(out_inventory.read_text(encoding="utf-8"))
    assert inventory_payload["schema_id"] == "v21_output_roots_inventory_v1"

    output_dir = repo / "outputs" / "S9" / "v21-cli"
    reports = output_dir / "reports"
    source = reports / "source.json"
    artifact = reports / "artifact.json"
    source.write_text("{}", encoding="utf-8")
    artifact.write_text("{}", encoding="utf-8")
    out_manifest = reports / "manifest.json"
    proc_manifest = subprocess.run(
        [
            sys.executable,
            str(script),
            "write-manifest",
            "--repo-root",
            str(repo),
            "--output-dir",
            str(output_dir),
            "--source",
            str(source),
            "--artifact",
            str(artifact),
            "--out",
            str(out_manifest),
        ],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert proc_manifest.returncode == 0, proc_manifest.stdout
    payload = json.loads(out_manifest.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "v21_output_manifest_v1"
    assert payload["output_root"] == "outputs/S9/v21-cli"


def test_build_output_family_audit_passes_with_v21_witnesses(tmp_path: Path) -> None:
    repo = tmp_path
    output_dir = repo / "outputs" / "S10" / "v21-family"
    reports = output_dir / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "summary.json").write_text(
        json.dumps(
            {
                "schema_id": "example",
                "run_summary": {
                    "sim_family": "v21",
                    "sim_script_name": "simulation-v21-cuda.py",
                },
            }
        )
        + "\n",
        encoding="utf-8",
    )

    payload = hygiene.build_output_family_audit(repo_root=repo, output_dir=output_dir)
    assert payload["schema_id"] == "v21_output_family_audit_v1"
    assert payload["hard_checks"]["all_pass"] is True


def test_build_output_family_audit_fails_on_non_v21_witness(tmp_path: Path) -> None:
    repo = tmp_path
    output_dir = repo / "outputs" / "v21-family"
    reports = output_dir / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "summary.json").write_text(
        json.dumps(
            {
                "run_summary": {
                    "sim_family": "v19",
                    "sim_script_name": "simulation-v19-cuda.py",
                },
            }
        )
        + "\n",
        encoding="utf-8",
    )
    payload = hygiene.build_output_family_audit(repo_root=repo, output_dir=output_dir)
    assert payload["hard_checks"]["all_pass"] is False
    assert payload["sim_family_non_v21_values"] == ["v19"]
