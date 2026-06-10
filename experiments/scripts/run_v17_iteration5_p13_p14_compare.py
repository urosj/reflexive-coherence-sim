#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"Expected JSON object at {path}")
    return payload


def _run_json_cmd(*, cmd: list[str], cwd: Path, env: dict[str, str], log_path: Path) -> dict[str, Any]:
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSee {log_path}")
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Expected JSON output from command: {' '.join(cmd)}\nSee {log_path}") from exc
    if not isinstance(payload, dict):
        raise RuntimeError(f"Expected dict JSON output from command: {' '.join(cmd)}\nSee {log_path}")
    return payload


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        out = float(value)
    except Exception:
        return None
    if out != out:
        return None
    return out


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    values_sorted = sorted(values)
    n = len(values_sorted)
    mid = n // 2
    if n % 2 == 1:
        return float(values_sorted[mid])
    return float(0.5 * (values_sorted[mid - 1] + values_sorted[mid]))


def _write_rows(rows: list[dict[str, Any]], out_root: Path) -> None:
    (out_root / "iteration5_p13_p14_rows.json").write_text(
        json.dumps({"rows": rows}, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    headers = [
        "run_id",
        "cell_id",
        "case_id",
        "group",
        "rotation_mode",
        "homeostat_mode",
        "homeostat_validity",
        "score_id",
        "score_field",
        "score_org",
        "decision_org",
        "hard_gate_pass",
        "FRG1_A",
        "FRG2_A",
        "FRG_ratio_A",
        "OCR_active_A",
        "LCE_C_auc",
        "DeltaRLI_auc",
        "readback_score",
        "FRG1_B",
        "FRG2_B",
        "FRG_ratio_B",
        "OCR_active_B",
        "decision_gain_stability",
        "decision_strict",
        "packet_dir",
        "p13_dir",
    ]
    lines = ["\t".join(headers)]
    for row in rows:
        values: list[str] = []
        for key in headers:
            value = row.get(key)
            if isinstance(value, bool):
                values.append("true" if value else "false")
            elif value is None:
                values.append("")
            else:
                values.append(str(value))
        lines.append("\t".join(values))
    (out_root / "iteration5_p13_p14_rows.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_comparison_note(rows: list[dict[str, Any]], out_root: Path) -> None:
    by_cell_group: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in rows:
        key = (str(row.get("cell_id")), str(row.get("group")))
        by_cell_group.setdefault(key, []).append(row)

    baseline_by_cell: dict[str, dict[str, Any]] = {}
    for row in rows:
        if str(row.get("group")) == "baseline":
            baseline_by_cell[str(row.get("cell_id"))] = row

    lines = [
        "# Iteration-5 P13/P14 Comparison",
        "",
        f"- rows: `{len(rows)}`",
        "- Paper-13 metrics sourced from `score_persistence.py` + `extract_field_persistence.py` + `score_organism_persistence.py` on each row `rb` branch.",
        "- Paper-14/readback metrics sourced from row packet `scores.json` and `tierC_scores.json`.",
        "",
    ]

    for cell_id in sorted({str(r.get('cell_id')) for r in rows}):
        lines.append(f"## {cell_id}")
        base = baseline_by_cell.get(cell_id)
        if base is not None:
            lines.append(
                "- baseline: "
                f"`score_org={base.get('score_org')}` "
                f"`readback_score={base.get('readback_score')}` "
                f"`FRG_ratio_B={base.get('FRG_ratio_B')}`"
            )
        for group in ("rotation_only", "homeostat_only", "combined"):
            bucket = by_cell_group.get((cell_id, group), [])
            if not bucket:
                continue
            score_org_vals = [float(v) for v in [r.get("score_org") for r in bucket] if isinstance(v, (int, float))]
            readback_vals = [float(v) for v in [r.get("readback_score") for r in bucket] if isinstance(v, (int, float))]
            frg_b_vals = [float(v) for v in [r.get("FRG_ratio_B") for r in bucket] if isinstance(v, (int, float))]
            lines.append(
                f"- {group}: "
                f"`score_org_median={_median(score_org_vals)}` "
                f"`readback_score_median={_median(readback_vals)}` "
                f"`FRG_ratio_B_median={_median(frg_b_vals)}`"
            )
            if base is not None:
                base_score_org = _to_float(base.get("score_org"))
                base_readback = _to_float(base.get("readback_score"))
                if base_score_org is not None:
                    deltas = []
                    for r in bucket:
                        v = _to_float(r.get("score_org"))
                        if v is not None:
                            deltas.append(v - base_score_org)
                    lines.append(f"  - `delta_score_org_vs_baseline_median={_median(deltas)}`")
                if base_readback is not None:
                    deltas_rb = []
                    for r in bucket:
                        v = _to_float(r.get("readback_score"))
                        if v is not None:
                            deltas_rb.append(v - base_readback)
                    lines.append(f"  - `delta_readback_score_vs_baseline_median={_median(deltas_rb)}`")
        lines.append("")

    (out_root / "comparison_note.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Join Paper-13 field persistence and Paper-14 readback metrics for Iteration-5 matrix.")
    ap.add_argument(
        "--matrix-root",
        default="outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004",
        help="Iteration-5 matrix root containing iteration5_matrix_rows.json",
    )
    ap.add_argument("--python-bin", default=str(ROOT / "venv" / "bin" / "python"))
    ap.add_argument("--out-dir", default="outputs/v17-v2-iter5-p13-p14-compare")
    args = ap.parse_args()

    matrix_root = (ROOT / args.matrix_root).resolve()
    rows_json = matrix_root / "iteration5_matrix_rows.json"
    if not rows_json.exists():
        raise FileNotFoundError(f"Missing rows file: {rows_json}")
    payload = _load_json(rows_json)
    rows_raw = payload.get("rows")
    if not isinstance(rows_raw, list):
        raise TypeError(f"Invalid rows payload in {rows_json}")

    python_path = Path(args.python_bin)
    if not python_path.is_absolute():
        python_path = ROOT / python_path
    python_bin = str(python_path)

    extract_script = ROOT / "experiments" / "scripts" / "extract_field_persistence.py"
    classify_script = ROOT / "experiments" / "scripts" / "classify_field_failure_mode.py"
    id_score_script = ROOT / "experiments" / "scripts" / "score_persistence.py"
    org_score_script = ROOT / "experiments" / "scripts" / "score_organism_persistence.py"

    out_root = (ROOT / args.out_dir / time.strftime("%Y%m%d-%H%M%S")).resolve()
    logs_dir = out_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    combined_rows: list[dict[str, Any]] = []

    for row in rows_raw:
        if not isinstance(row, dict):
            continue
        run_id = str(row.get("run_id"))
        packet_dir_raw = row.get("packet_dir")
        if not isinstance(packet_dir_raw, str):
            raise RuntimeError(f"{run_id}: missing packet_dir")
        packet_dir = Path(packet_dir_raw)
        rb_dir = packet_dir / "rb"
        if not rb_dir.exists():
            raise FileNotFoundError(f"{run_id}: missing rb branch dir: {rb_dir}")

        p13_out_dir = out_root / "p13_runs" / str(row.get("cell_id")) / str(row.get("case_id"))
        p13_out_dir.mkdir(parents=True, exist_ok=True)

        # Field metrics from Paper-13B
        subprocess.run(
            [
                python_bin,
                str(extract_script),
                "--artifact-dir",
                str(rb_dir),
                "--out-dir",
                str(p13_out_dir),
            ],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=True,
        )
        subprocess.run(
            [
                python_bin,
                str(classify_script),
                "--artifact-dir",
                str(p13_out_dir),
                "--update-field-scores",
            ],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=True,
        )
        persistence_payload = _run_json_cmd(
            cmd=[
                python_bin,
                str(id_score_script),
                "--artifact-dir",
                str(rb_dir),
                "--json",
            ],
            cwd=ROOT,
            env=env,
            log_path=logs_dir / f"{run_id}.score_persistence.log",
        )
        persistence_json_path = p13_out_dir / "persistence_score.json"
        persistence_json_path.write_text(
            json.dumps(persistence_payload, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        organism_payload = _run_json_cmd(
            cmd=[
                python_bin,
                str(org_score_script),
                "--field-scores-json",
                str(p13_out_dir / "field_scores.json"),
                "--persistence-json",
                str(persistence_json_path),
                "--field-series-npz",
                str(p13_out_dir / "field_series.npz"),
                "--classifier-json",
                str(p13_out_dir / "classifier.json"),
                "--out-json",
                str(p13_out_dir / "organism_scores.json"),
                "--json",
            ],
            cwd=ROOT,
            env=env,
            log_path=logs_dir / f"{run_id}.score_organism.log",
        )

        scores = _load_json(packet_dir / "scores.json")
        tierc_scores = _load_json(packet_dir / "tierC_scores.json")

        out_row = {
            "run_id": run_id,
            "cell_id": row.get("cell_id"),
            "case_id": row.get("case_id"),
            "group": row.get("group"),
            "rotation_mode": row.get("rotation_mode"),
            "homeostat_mode": row.get("homeostat_mode"),
            "homeostat_validity": row.get("homeostat_validity"),
            "score_id": organism_payload.get("score_id"),
            "score_field": organism_payload.get("score_field"),
            "score_org": organism_payload.get("score_org"),
            "decision_org": organism_payload.get("decision_org"),
            "hard_gate_pass": organism_payload.get("hard_gate_pass"),
            "FRG1_A": scores.get("FRG1_A"),
            "FRG2_A": scores.get("FRG2_A"),
            "FRG_ratio_A": scores.get("FRG_ratio_A"),
            "OCR_active_A": scores.get("OCR_active_A"),
            "LCE_C_auc": scores.get("LCE_C_auc"),
            "DeltaRLI_auc": scores.get("DeltaRLI_auc"),
            "readback_score": scores.get("readback_score"),
            "FRG1_B": tierc_scores.get("FRG1_B"),
            "FRG2_B": tierc_scores.get("FRG2_B"),
            "FRG_ratio_B": tierc_scores.get("FRG_ratio_B"),
            "OCR_active_B": tierc_scores.get("OCR_active_B"),
            "decision_gain_stability": tierc_scores.get("decision_gain_stability"),
            "decision_strict": tierc_scores.get("decision_strict"),
            "packet_dir": str(packet_dir),
            "p13_dir": str(p13_out_dir),
        }
        combined_rows.append(out_row)
        print(
            f"[OK] {run_id} score_org={out_row['score_org']} "
            f"readback={out_row['readback_score']} frgB={out_row['FRG_ratio_B']}",
            flush=True,
        )

    combined_rows.sort(key=lambda r: (str(r.get("cell_id")), str(r.get("case_id"))))
    _write_rows(combined_rows, out_root)
    _write_comparison_note(combined_rows, out_root)

    manifest = {
        "paper": "17",
        "lane": "v17-v2",
        "source_matrix_root": str(matrix_root),
        "source_rows_json": str(rows_json),
        "rows_json": str((out_root / "iteration5_p13_p14_rows.json").resolve()),
        "rows_tsv": str((out_root / "iteration5_p13_p14_rows.tsv").resolve()),
        "comparison_note": str((out_root / "comparison_note.md").resolve()),
        "p13_scripts": {
            "extract_field_persistence.py": str(extract_script),
            "classify_field_failure_mode.py": str(classify_script),
            "score_persistence.py": str(id_score_script),
            "score_organism_persistence.py": str(org_score_script),
        },
        "row_count": len(combined_rows),
    }
    (out_root / "p13_p14_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(f"[DONE] compare_root={out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
