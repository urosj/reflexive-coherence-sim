from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_output_hygiene as hygiene  # noqa: E402


def test_list_v20_output_dirs_filters_to_canonical_prefixes(tmp_path: Path) -> None:
    (tmp_path / "outputs" / "v20-gic-a").mkdir(parents=True, exist_ok=True)
    (tmp_path / "outputs" / "v20-perturb-b").mkdir(parents=True, exist_ok=True)
    (tmp_path / "outputs" / "v20-basin-cards-c").mkdir(parents=True, exist_ok=True)
    (tmp_path / "outputs" / "v19-claim-lane").mkdir(parents=True, exist_ok=True)
    (tmp_path / "outputs" / "misc").mkdir(parents=True, exist_ok=True)

    rows = hygiene.list_v20_output_dirs(repo_root=tmp_path)
    assert rows == [
        "outputs/v20-basin-cards-c",
        "outputs/v20-gic-a",
        "outputs/v20-perturb-b",
    ]


def test_build_output_manifest_has_header_and_hashes(tmp_path: Path) -> None:
    repo = tmp_path
    output_dir = repo / "outputs" / "v20-gic-s0-contract"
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
    assert payload["schema_id"] == "v20_output_manifest_v1"
    assert payload["manifest_version_id"] == "v20_output_manifest_v1"
    header = payload["explore_only_header"]
    assert header["schema_id"] == "v20_explore_output_header_v1"
    assert header["claim_surface_change_allowed"] is False
    assert payload["output_root"] == "outputs/v20-gic-s0-contract"
    assert payload["output_root_family"] == "v20-gic-*"
    assert payload["canonical_output_root_families"]["gic"] == "outputs/v20-gic-*"
    assert payload["manifest_hash_sha256"].startswith("sha256:")
    assert payload["hash_meta"]["hash_alg"] == "sha256"
    assert isinstance(payload["repo_dirty"], bool)
    assert "outputs/v20-gic-s0-contract/reports/source.json" in payload["upstream_source_hashes"]
    assert "outputs/v20-gic-s0-contract/reports/artifact.json" in payload["artifact_hashes"]
    assert payload["declared_sources"] == ["outputs/v20-gic-s0-contract/reports/source.json"]
    assert payload["declared_artifacts"] == ["outputs/v20-gic-s0-contract/reports/artifact.json"]
    assert set(payload["declared_sources"]) == set(payload["upstream_source_hashes"].keys())
    assert set(payload["declared_artifacts"]) == set(payload["artifact_hashes"].keys())
    overlap_path = "outputs/v20-gic-s0-contract/reports/artifact.json"
    payload_overlap = hygiene.build_output_manifest(
        repo_root=repo,
        output_dir=output_dir,
        source_paths=[artifact],
        artifact_paths=[artifact],
    )
    assert payload_overlap["upstream_source_hashes"][overlap_path] == payload_overlap["artifact_hashes"][overlap_path]


def test_write_manifest_roundtrip(tmp_path: Path) -> None:
    repo = tmp_path
    output_dir = repo / "outputs" / "v20-perturb-s0-contract"
    reports = output_dir / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    source = reports / "source.json"
    source.write_text("{}", encoding="utf-8")
    artifact = reports / "artifact.json"
    artifact.write_text("{}", encoding="utf-8")

    payload = hygiene.build_output_manifest(
        repo_root=repo,
        output_dir=output_dir,
        source_paths=[source],
        artifact_paths=[artifact],
    )
    out = reports / "v20_output_manifest.json"
    hygiene.write_output_manifest(out_path=out, payload=payload)
    loaded = json.loads(out.read_text(encoding="utf-8"))
    assert loaded["schema_id"] == "v20_output_manifest_v1"
    assert loaded["output_root"] == "outputs/v20-perturb-s0-contract"
    assert loaded["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"


def test_build_output_manifest_fails_on_missing_source_and_bad_artifact_root(tmp_path: Path) -> None:
    repo = tmp_path
    output_dir = repo / "outputs" / "v20-gic-s0-contract"
    reports = output_dir / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    artifact = reports / "artifact.json"
    artifact.write_text("{}", encoding="utf-8")

    missing_source = reports / "missing.json"
    try:
        hygiene.build_output_manifest(
            repo_root=repo,
            output_dir=output_dir,
            source_paths=[missing_source],
            artifact_paths=[artifact],
        )
    except FileNotFoundError as exc:
        assert "source path missing" in str(exc).lower()
    else:
        raise AssertionError("Expected missing source path to fail.")

    bad_artifact = repo / "outputs" / "v19-claim-lane" / "artifact.json"
    bad_artifact.parent.mkdir(parents=True, exist_ok=True)
    bad_artifact.write_text("{}", encoding="utf-8")
    source = reports / "source.json"
    source.write_text("{}", encoding="utf-8")
    try:
        hygiene.build_output_manifest(
            repo_root=repo,
            output_dir=output_dir,
            source_paths=[source],
            artifact_paths=[bad_artifact],
        )
    except ValueError as exc:
        assert "outside allowed outputs/v20-* roots" in str(exc)
    else:
        raise AssertionError("Expected bad artifact root to fail.")


def test_v20_output_hygiene_reports_json_header_propagation(tmp_path: Path) -> None:
    repo = tmp_path
    script = ROOT / "experiments" / "scripts" / "v20_output_hygiene.py"

    out_inventory = repo / "outputs" / "v20-gic-s0-hdr" / "reports" / "inventory.json"
    (repo / "outputs" / "v20-gic-s0-hdr").mkdir(parents=True, exist_ok=True)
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
    assert inventory_payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"

    output_dir = repo / "outputs" / "v20-gic-s0-hdr"
    reports = output_dir / "reports"
    source = reports / "source.json"
    source.write_text("{}", encoding="utf-8")
    artifact = reports / "artifact.json"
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
    manifest_payload = json.loads(out_manifest.read_text(encoding="utf-8"))
    assert manifest_payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
