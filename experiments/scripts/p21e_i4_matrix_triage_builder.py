#!/usr/bin/env python3
"""Build E-004 (I4) cross-cell Stage-A matrix + triage labeling artifacts.

This script consumes authoritative E-002 (cell1) and E-003 (cell4) matrix outputs
and emits:
1) run-level labeled matrix (one row per run),
2) region-level labeled matrix (one row per force/threshold pair across both cells),
3) explicit promotion-set report driven by a declared rule,
4) axis-flatness guard report,
5) root manifest for deterministic packaging.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


LABEL_DT_UNINFORMATIVE = "dt-uninformative"
LABEL_SPARK_ONLY = "spark-sensitive only"
LABEL_DT_ONLY = "dt-informative only"
LABEL_JOINT = "joint P20/P21 promising"
LABEL_AMBIGUOUS = "unstable / ambiguous"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _canonical_manifest_hash(payload: dict[str, Any]) -> str:
    data = deepcopy(payload)
    data.pop("manifest_hash_sha256", None)
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _fmt_num(v: Any) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    return f"{float(v):.12g}"


@dataclass(frozen=True)
class GridKey:
    force_scale: float
    threshold_base: float

    def key_id(self) -> str:
        fs = f"{self.force_scale:.2f}".replace(".", "p")
        tb = f"{self.threshold_base:.2f}".replace(".", "p")
        return f"fs{fs}-tb{tb}"


def _bool(value: Any) -> bool:
    return bool(value is True)


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"JSON object required: {path}")
    return payload


def _get_rows_by_key(matrix_payload: dict[str, Any], *, cell_id: str) -> dict[GridKey, dict[str, Any]]:
    rows = matrix_payload.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError("matrix rows missing or empty")
    out: dict[GridKey, dict[str, Any]] = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("matrix row must be object")
        row_id = str(row.get("row_id") or "")
        if not row_id.startswith(f"{cell_id}-"):
            raise ValueError(f"Unexpected row_id for {cell_id}: {row_id}")
        knobs = row.get("knobs") or {}
        fs = float(knobs.get("force_scale"))
        tb = float(knobs.get("spark_threshold_base"))
        key = GridKey(force_scale=fs, threshold_base=tb)
        if key in out:
            raise ValueError(f"Duplicate grid key for {cell_id}: {key}")
        out[key] = row
    return out


def _classify_run_row(
    row: dict[str, Any],
    *,
    cell_id: str,
    baseline_spark: dict[str, float],
    spark_rel_threshold: float,
) -> dict[str, Any]:
    stagea = row.get("stagea_checks") or {}
    dt = row.get("dt") or {}
    spark = row.get("spark") or {}

    hook_ok = _bool(stagea.get("hook_source_authoritative"))
    levela_ok = _bool(stagea.get("levela_all_pass"))
    dip_detected = _bool(stagea.get("dip_detected"))
    control_negative = _bool(stagea.get("control_negative"))
    shift_negative = _bool(stagea.get("shift_negative"))
    windows_informative = _bool(stagea.get("windows_informative"))
    missing_in_locked_window = bool(dt.get("missing_in_locked_window") is True)
    first_dip_step = dt.get("first_dip_step")

    required_keys_present = all(
        k in spark and spark.get(k) is not None
        for k in (
            "spark_proxy_active_step_fraction",
            "spark_proxy_interface_concentration_mean",
            "identity_proxy_band_ratio_mean",
        )
    )

    fail_closed_issue = not (hook_ok and levela_ok and required_keys_present)
    dt_informative = (
        windows_informative
        and dip_detected
        and control_negative
        and shift_negative
        and (not missing_in_locked_window)
        and isinstance(first_dip_step, int)
    )

    spark_metrics = {
        "spark_proxy_active_step_fraction": float(spark.get("spark_proxy_active_step_fraction", 0.0)),
        "spark_proxy_interface_concentration_mean": float(spark.get("spark_proxy_interface_concentration_mean", 0.0)),
        "identity_proxy_band_ratio_mean": float(spark.get("identity_proxy_band_ratio_mean", 0.0)),
    }
    spark_rel_delta = {}
    for name, value in spark_metrics.items():
        base = float(baseline_spark[name])
        denom = max(abs(base), 1e-12)
        spark_rel_delta[name] = abs(value - base) / denom

    spark_material_metric = max(spark_rel_delta, key=spark_rel_delta.get)
    spark_material_rel_delta = float(spark_rel_delta[spark_material_metric])
    spark_sensitive = spark_material_rel_delta >= spark_rel_threshold

    if fail_closed_issue:
        label = LABEL_AMBIGUOUS
    elif dt_informative and spark_sensitive:
        label = LABEL_JOINT
    elif dt_informative and (not spark_sensitive):
        label = LABEL_DT_ONLY
    elif (not dt_informative) and spark_sensitive:
        label = LABEL_SPARK_ONLY
    else:
        label = LABEL_DT_UNINFORMATIVE

    return {
        "cell_id": cell_id,
        "row_id": row.get("row_id"),
        "force_scale": float((row.get("knobs") or {}).get("force_scale")),
        "spark_threshold_base": float((row.get("knobs") or {}).get("spark_threshold_base")),
        "first_dip_step": dt.get("first_dip_step"),
        "dip_step_delta_vs_baseline": dt.get("dip_step_delta_vs_baseline"),
        "dip_magnitude": dt.get("dip_magnitude"),
        "dip_magnitude_delta_vs_baseline": dt.get("dip_magnitude_delta_vs_baseline"),
        "dip_magnitude_ratio_vs_baseline": dt.get("dip_magnitude_ratio_vs_baseline"),
        "missing_in_locked_window": missing_in_locked_window,
        "dip_detected": dip_detected,
        "control_negative": control_negative,
        "shift_negative": shift_negative,
        "windows_informative": windows_informative,
        "hook_source_authoritative": hook_ok,
        "levela_all_pass": levela_ok,
        "dt_informative": dt_informative,
        "spark_sensitive": spark_sensitive,
        "spark_material_metric": spark_material_metric,
        "spark_material_rel_delta": spark_material_rel_delta,
        "spark_rel_delta_active_step_fraction": spark_rel_delta["spark_proxy_active_step_fraction"],
        "spark_rel_delta_interface_concentration": spark_rel_delta["spark_proxy_interface_concentration_mean"],
        "spark_rel_delta_identity_proxy_band_ratio": spark_rel_delta["identity_proxy_band_ratio_mean"],
        "fail_closed_issue": fail_closed_issue,
        "label": label,
        "source_stagea_summary_path": row.get("stagea_summary_path"),
        "source_row_manifest_path": row.get("row_manifest_path"),
    }


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _to_rel(path: Path, repo_root: Path) -> str:
    return str(path.relative_to(repo_root).as_posix())


def main() -> int:
    ap = argparse.ArgumentParser(description="Build P21E I4 cross-cell matrix + triage labeling artifacts.")
    ap.add_argument(
        "--cell1-root",
        default="outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1",
        help="Authoritative E-002 root.",
    )
    ap.add_argument(
        "--cell4-root",
        default="outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1",
        help="Authoritative E-003 root.",
    )
    ap.add_argument(
        "--out-root",
        required=True,
        help="Output root for E-004 artifacts (immutable).",
    )
    ap.add_argument(
        "--spark-rel-threshold",
        type=float,
        default=0.10,
        help="Material spark delta threshold (relative, vs per-cell baseline row).",
    )
    ap.add_argument(
        "--baseline-force-scale",
        type=float,
        default=0.05,
        help="Baseline force-scale key for per-cell spark deltas.",
    )
    ap.add_argument(
        "--baseline-threshold-base",
        type=float,
        default=0.50,
        help="Baseline threshold-base key for per-cell spark deltas.",
    )
    args = ap.parse_args()

    repo_root = Path.cwd().resolve()
    cell1_root = (repo_root / args.cell1_root).resolve()
    cell4_root = (repo_root / args.cell4_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    reports_dir = out_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    cell1_matrix_path = cell1_root / "reports/p21e_i2_cell1_grid_matrix_v1.json"
    cell4_matrix_path = cell4_root / "reports/p21e_i3_cell4_grid_matrix_v1.json"
    cell1_matrix = _load_json(cell1_matrix_path)
    cell4_matrix = _load_json(cell4_matrix_path)
    cell1_rows_by_key = _get_rows_by_key(cell1_matrix, cell_id="cell1")
    cell4_rows_by_key = _get_rows_by_key(cell4_matrix, cell_id="cell4")

    keys = sorted(cell1_rows_by_key.keys(), key=lambda k: (k.force_scale, k.threshold_base))
    if set(keys) != set(cell4_rows_by_key.keys()):
        raise ValueError("cell1/cell4 grid keys mismatch")

    baseline_key = GridKey(force_scale=args.baseline_force_scale, threshold_base=args.baseline_threshold_base)
    if baseline_key not in cell1_rows_by_key or baseline_key not in cell4_rows_by_key:
        raise ValueError(f"Baseline key missing in matrices: {baseline_key}")

    def _baseline_spark(rows_by_key: dict[GridKey, dict[str, Any]]) -> dict[str, float]:
        spark = (rows_by_key[baseline_key].get("spark") or {})
        return {
            "spark_proxy_active_step_fraction": float(spark.get("spark_proxy_active_step_fraction")),
            "spark_proxy_interface_concentration_mean": float(spark.get("spark_proxy_interface_concentration_mean")),
            "identity_proxy_band_ratio_mean": float(spark.get("identity_proxy_band_ratio_mean")),
        }

    cell1_base_spark = _baseline_spark(cell1_rows_by_key)
    cell4_base_spark = _baseline_spark(cell4_rows_by_key)

    run_rows: list[dict[str, Any]] = []
    region_rows: list[dict[str, Any]] = []
    promoted_region_ids: list[str] = []

    for key in keys:
        c1 = _classify_run_row(
            cell1_rows_by_key[key],
            cell_id="cell1",
            baseline_spark=cell1_base_spark,
            spark_rel_threshold=args.spark_rel_threshold,
        )
        c4 = _classify_run_row(
            cell4_rows_by_key[key],
            cell_id="cell4",
            baseline_spark=cell4_base_spark,
            spark_rel_threshold=args.spark_rel_threshold,
        )
        run_rows.extend([c1, c4])

        fail_closed_region = bool(c1["fail_closed_issue"] or c4["fail_closed_issue"])
        dt_informative_region = bool(c1["dt_informative"] and c4["dt_informative"])
        control_shift_negative_region = bool(
            c1["control_negative"] and c1["shift_negative"] and c4["control_negative"] and c4["shift_negative"]
        )
        spark_sensitive_runtime_delta_present = bool(c1["spark_sensitive"] or c4["spark_sensitive"])

        if fail_closed_region:
            region_label = LABEL_AMBIGUOUS
        elif dt_informative_region and spark_sensitive_runtime_delta_present:
            region_label = LABEL_JOINT
        elif dt_informative_region and (not spark_sensitive_runtime_delta_present):
            region_label = LABEL_DT_ONLY
        elif (not dt_informative_region) and spark_sensitive_runtime_delta_present:
            region_label = LABEL_SPARK_ONLY
        else:
            region_label = LABEL_DT_UNINFORMATIVE

        promotion_eligible = bool(
            dt_informative_region
            and control_shift_negative_region
            and spark_sensitive_runtime_delta_present
            and (not fail_closed_region)
        )
        if promotion_eligible:
            promoted_region_ids.append(key.key_id())

        region_rows.append(
            {
                "region_id": key.key_id(),
                "force_scale": key.force_scale,
                "spark_threshold_base": key.threshold_base,
                "cell1_row_id": c1["row_id"],
                "cell4_row_id": c4["row_id"],
                "cell1_label": c1["label"],
                "cell4_label": c4["label"],
                "region_label": region_label,
                "dt_informative_region": dt_informative_region,
                "control_shift_negative_region": control_shift_negative_region,
                "spark_sensitive_runtime_delta_present": spark_sensitive_runtime_delta_present,
                "fail_closed_region": fail_closed_region,
                "promotion_eligible": promotion_eligible,
                "cell1_first_dip_step": c1["first_dip_step"],
                "cell1_dip_step_delta_vs_baseline": c1["dip_step_delta_vs_baseline"],
                "cell1_dip_magnitude": c1["dip_magnitude"],
                "cell1_dip_magnitude_delta_vs_baseline": c1["dip_magnitude_delta_vs_baseline"],
                "cell1_spark_material_metric": c1["spark_material_metric"],
                "cell1_spark_material_rel_delta": c1["spark_material_rel_delta"],
                "cell4_first_dip_step": c4["first_dip_step"],
                "cell4_dip_step_delta_vs_baseline": c4["dip_step_delta_vs_baseline"],
                "cell4_dip_magnitude": c4["dip_magnitude"],
                "cell4_dip_magnitude_delta_vs_baseline": c4["dip_magnitude_delta_vs_baseline"],
                "cell4_spark_material_metric": c4["spark_material_metric"],
                "cell4_spark_material_rel_delta": c4["spark_material_rel_delta"],
            }
        )

    run_rows.sort(key=lambda r: (r["cell_id"], r["force_scale"], r["spark_threshold_base"]))
    region_rows.sort(key=lambda r: (r["force_scale"], r["spark_threshold_base"]))
    promoted_region_ids = sorted(set(promoted_region_ids))

    # Axis-flatness guard summary.
    axis_guard_rows = []
    for cell_id in ("cell1", "cell4"):
        for fs in sorted({r["force_scale"] for r in run_rows if r["cell_id"] == cell_id}):
            subset = [r for r in run_rows if r["cell_id"] == cell_id and abs(r["force_scale"] - fs) < 1e-12]
            subset.sort(key=lambda r: r["spark_threshold_base"])
            axis_guard_rows.append(
                {
                    "cell_id": cell_id,
                    "force_scale": fs,
                    "threshold_values": [r["spark_threshold_base"] for r in subset],
                    "dip_step_values": [r["first_dip_step"] for r in subset],
                    "dip_magnitude_values": [r["dip_magnitude"] for r in subset],
                    "dip_step_unique_count": len(set(r["first_dip_step"] for r in subset)),
                    "dip_magnitude_unique_count": len(set(r["dip_magnitude"] for r in subset)),
                }
            )

    run_matrix_payload = {
        "schema_id": "p21e_i4_crosscell_run_matrix_v1",
        "policy_id": "p21e_i4_crosscell_run_matrix_policy_v1",
        "experiment_id": "E-004",
        "iteration_context": ["I4"],
        "generated_at_utc": _now_utc(),
        "labels": [
            LABEL_DT_UNINFORMATIVE,
            LABEL_SPARK_ONLY,
            LABEL_DT_ONLY,
            LABEL_JOINT,
            LABEL_AMBIGUOUS,
        ],
        "spark_material_rule": {
            "policy_id": "p21e_i4_spark_material_delta_rule_v1",
            "relative_delta_threshold": args.spark_rel_threshold,
            "observables": [
                "spark_proxy_active_step_fraction",
                "spark_proxy_interface_concentration_mean",
                "identity_proxy_band_ratio_mean",
            ],
            "baseline_key": {
                "force_scale": args.baseline_force_scale,
                "spark_threshold_base": args.baseline_threshold_base,
            },
        },
        "source_roots": {
            "cell1": _to_rel(cell1_root, repo_root),
            "cell4": _to_rel(cell4_root, repo_root),
        },
        "row_count": len(run_rows),
        "rows": run_rows,
    }
    run_matrix_json = reports_dir / "p21e_i4_crosscell_run_matrix_v1.json"
    run_matrix_csv = reports_dir / "p21e_i4_crosscell_run_matrix_v1.csv"
    run_matrix_md = reports_dir / "p21e_i4_crosscell_run_matrix_v1.md"
    run_matrix_json.write_text(json.dumps(run_matrix_payload, indent=2) + "\n", encoding="utf-8")
    _write_csv(run_matrix_csv, run_rows)
    md_lines = [
        "# P21E I4 Cross-Cell Run Matrix",
        "",
        f"- row_count: `{len(run_rows)}`",
        f"- spark_relative_delta_threshold: `{args.spark_rel_threshold}`",
        "",
        "| cell_id | row_id | force_scale | threshold_base | label | dt_informative | spark_sensitive | spark_material_metric | spark_material_rel_delta |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in run_rows:
        md_lines.append(
            f"| {r['cell_id']} | {r['row_id']} | {_fmt_num(r['force_scale'])} | {_fmt_num(r['spark_threshold_base'])} | {r['label']} | {_fmt_num(r['dt_informative'])} | {_fmt_num(r['spark_sensitive'])} | {r['spark_material_metric']} | {_fmt_num(r['spark_material_rel_delta'])} |"
        )
    run_matrix_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    region_matrix_payload = {
        "schema_id": "p21e_i4_crosscell_region_matrix_v1",
        "policy_id": "p21e_i4_crosscell_region_matrix_policy_v1",
        "experiment_id": "E-004",
        "generated_at_utc": _now_utc(),
        "row_count": len(region_rows),
        "rows": region_rows,
    }
    region_matrix_json = reports_dir / "p21e_i4_crosscell_region_matrix_v1.json"
    region_matrix_csv = reports_dir / "p21e_i4_crosscell_region_matrix_v1.csv"
    region_matrix_md = reports_dir / "p21e_i4_crosscell_region_matrix_v1.md"
    region_matrix_json.write_text(json.dumps(region_matrix_payload, indent=2) + "\n", encoding="utf-8")
    _write_csv(region_matrix_csv, region_rows)
    md_lines = [
        "# P21E I4 Cross-Cell Region Matrix",
        "",
        f"- region_count: `{len(region_rows)}`",
        "",
        "| region_id | force_scale | threshold_base | cell1_label | cell4_label | region_label | promotion_eligible |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in region_rows:
        md_lines.append(
            f"| {r['region_id']} | {_fmt_num(r['force_scale'])} | {_fmt_num(r['spark_threshold_base'])} | {r['cell1_label']} | {r['cell4_label']} | {r['region_label']} | {_fmt_num(r['promotion_eligible'])} |"
        )
    region_matrix_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    promotion_payload = {
        "schema_id": "p21e_i4_promotion_set_v1",
        "policy_id": "p21e_i4_promotion_set_policy_v1",
        "experiment_id": "E-004",
        "generated_at_utc": _now_utc(),
        "labels": [
            LABEL_DT_UNINFORMATIVE,
            LABEL_SPARK_ONLY,
            LABEL_DT_ONLY,
            LABEL_JOINT,
            LABEL_AMBIGUOUS,
        ],
        "minimum_promotion_condition": {
            "dt_window_informative": True,
            "control_and_shift_negative": True,
            "spark_sensitive_runtime_observable_delta_present": True,
            "no_fail_closed_semantic_or_config_issue": True,
        },
        "selection_rule": "promotion_eligible = dt_informative_region AND control_shift_negative_region AND spark_sensitive_runtime_delta_present AND (NOT fail_closed_region)",
        "promotion_count": len(promoted_region_ids),
        "promoted_region_ids": promoted_region_ids,
    }
    promotion_json = reports_dir / "p21e_i4_promotion_set_v1.json"
    promotion_md = reports_dir / "p21e_i4_promotion_set_v1.md"
    promotion_json.write_text(json.dumps(promotion_payload, indent=2) + "\n", encoding="utf-8")
    md_lines = [
        "# P21E I4 Promotion Set",
        "",
        f"- policy_id: `{promotion_payload['policy_id']}`",
        f"- promotion_count: `{len(promoted_region_ids)}`",
        f"- selection_rule: `{promotion_payload['selection_rule']}`",
        "",
        "## Promoted Region IDs",
    ]
    for rid in promoted_region_ids:
        md_lines.append(f"- `{rid}`")
    promotion_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    axis_guard_payload = {
        "schema_id": "p21e_i4_axis_flatness_guard_v1",
        "policy_id": "p21e_i4_axis_flatness_guard_policy_v1",
        "experiment_id": "E-004",
        "generated_at_utc": _now_utc(),
        "note": "Guard check for projection/rounding collapse risk on threshold-base axis.",
        "spark_threshold_base_values_expected": [0.45, 0.5, 0.55],
        "spark_threshold_base_values_observed": sorted(
            {float(r["spark_threshold_base"]) for r in run_rows}
        ),
        "rows": axis_guard_rows,
    }
    axis_guard_json = reports_dir / "p21e_i4_axis_flatness_guard_v1.json"
    axis_guard_md = reports_dir / "p21e_i4_axis_flatness_guard_v1.md"
    axis_guard_json.write_text(json.dumps(axis_guard_payload, indent=2) + "\n", encoding="utf-8")
    md_lines = [
        "# P21E I4 Axis Flatness Guard",
        "",
        f"- observed_threshold_values: `{axis_guard_payload['spark_threshold_base_values_observed']}`",
        "",
        "| cell_id | force_scale | dip_step_unique_count | dip_magnitude_unique_count |",
        "| --- | --- | --- | --- |",
    ]
    for row in axis_guard_rows:
        md_lines.append(
            f"| {row['cell_id']} | {_fmt_num(row['force_scale'])} | {row['dip_step_unique_count']} | {row['dip_magnitude_unique_count']} |"
        )
    axis_guard_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    # Root manifest.
    try:
        git_rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root).decode().strip()
    except Exception:
        git_rev = ""
    repo_dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=repo_root).decode().strip())

    declared_artifacts = [
        run_matrix_json,
        run_matrix_csv,
        run_matrix_md,
        region_matrix_json,
        region_matrix_csv,
        region_matrix_md,
        promotion_json,
        promotion_md,
        axis_guard_json,
        axis_guard_md,
    ]
    declared_artifact_rels = [_to_rel(p, repo_root) for p in declared_artifacts]
    artifact_hashes = {rel: _sha256_file(repo_root / rel) for rel in declared_artifact_rels}

    root_manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "experiment_id": "E-004",
        "iteration_context": ["I4"],
        "generated_at_utc": _now_utc(),
        "scope": {
            "claim_surface_change_allowed": False,
            "lane": "explore_only",
            "non_promotion": True,
        },
        "output_root": _to_rel(out_root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            _to_rel(cell1_matrix_path, repo_root),
            _to_rel(cell4_matrix_path, repo_root),
            "experiments/scripts/p21e_i4_matrix_triage_builder.py",
            "experiments/papers/21F-PhenomenologyExperiments-Log.md",
        ],
        "declared_artifacts": declared_artifact_rels,
        "artifact_hashes": artifact_hashes,
        "repo_git_rev": git_rev,
        "repo_dirty": repo_dirty,
        "hash_meta": {
            "hash_alg": "sha256",
            "hash_canonicalization": "raw_bytes_for_files",
            "manifest_hash_canonicalization": "canonical_json_sorted_keys_without_manifest_hash_field",
        },
    }
    root_manifest["manifest_hash_sha256"] = _canonical_manifest_hash(root_manifest)
    root_manifest_path = out_root / "p21e_root_manifest_v1.json"
    root_manifest_path.write_text(json.dumps(root_manifest, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "out_root": str(out_root),
                "run_rows": len(run_rows),
                "region_rows": len(region_rows),
                "promotion_count": len(promoted_region_ids),
                "promoted_region_ids": promoted_region_ids,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
