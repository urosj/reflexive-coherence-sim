#!/usr/bin/env python3
"""Build concrete 24F-A1 executehash config from prepare run telemetry.

Reads:
- prepare summary artifact from a prepare run root
- executehash template config (expected_hash placeholders)

Writes:
- concrete executehash config with expected_hash populated
- hash map artifact for audit
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SUMMARY_NAME = "p22_j7_custom_family_source_summary_v1.json"


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prepare-root", required=True)
    ap.add_argument("--execute-template-config", required=True)
    ap.add_argument("--out-execute-config", required=True)
    ap.add_argument("--out-hash-map", required=True)
    return ap.parse_args()


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _extract_first_execution_eligible_hash(telemetry_path: Path) -> tuple[str, int]:
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if str(row.get("appendix_c_split_status") or "") != "execution_eligible":
                continue
            h = str(row.get("appendix_c_split_prepare_hash") or "").strip()
            if not h:
                continue
            step = int(row.get("normal_form_step") or 0)
            return h, step
    return "", -1


def _prepare_to_execute_name(name: str) -> str:
    if not name.startswith("prepare_"):
        raise ValueError(f"Unexpected prepare case name format: {name}")
    return "execute_" + name[len("prepare_") :]


def main() -> None:
    args = parse_args()
    prepare_root = (ROOT / str(args.prepare_root)).resolve()
    summary_path = prepare_root / "reports" / SUMMARY_NAME
    if not summary_path.exists():
        raise FileNotFoundError(f"Missing prepare summary: {summary_path}")

    execute_template_path = (ROOT / str(args.execute_template_config)).resolve()
    if not execute_template_path.exists():
        raise FileNotFoundError(f"Missing execute template config: {execute_template_path}")

    out_execute_path = (ROOT / str(args.out_execute_config)).resolve()
    out_hash_map_path = (ROOT / str(args.out_hash_map)).resolve()

    summary = _read_json(summary_path)
    template = _read_json(execute_template_path)

    cases = summary.get("cases")
    if not isinstance(cases, list):
        raise ValueError("Prepare summary missing 'cases' list")

    execute_hash_by_name: dict[str, str] = {}
    hash_rows: list[dict] = []
    for case in cases:
        if not isinstance(case, dict):
            continue
        prepare_name = str(case.get("name") or "").strip()
        telemetry_path_raw = str(case.get("telemetry_path") or "").strip()
        if not prepare_name or not telemetry_path_raw:
            continue
        telemetry_path = Path(telemetry_path_raw)
        if not telemetry_path.is_absolute():
            telemetry_path = (ROOT / telemetry_path).resolve()
        if not telemetry_path.exists():
            raise FileNotFoundError(f"Missing telemetry for {prepare_name}: {telemetry_path}")
        first_hash, first_step = _extract_first_execution_eligible_hash(telemetry_path)
        execute_name = _prepare_to_execute_name(prepare_name)
        execute_hash_by_name[execute_name] = first_hash
        hash_rows.append(
            {
                "prepare_case_name": prepare_name,
                "execute_case_name": execute_name,
                "telemetry_path": str(telemetry_path),
                "first_execution_eligible_step": first_step,
                "expected_hash": first_hash,
            }
        )

    template_cases = template.get("cases")
    if not isinstance(template_cases, list):
        raise ValueError("Execute template missing 'cases' list")

    missing_mappings: list[str] = []
    missing_hashes: list[str] = []
    for case in template_cases:
        if not isinstance(case, dict):
            continue
        name = str(case.get("name") or "").strip()
        h = execute_hash_by_name.get(name, "")
        if not h:
            if name not in execute_hash_by_name:
                missing_mappings.append(name)
            else:
                missing_hashes.append(name)
        case["expected_hash"] = h

    payload = {
        "schema_id": "p24f_a1_prepare_hash_map_v1",
        "prepare_root": str(prepare_root),
        "prepare_summary_path": str(summary_path),
        "execute_template_config_path": str(execute_template_path),
        "generated_execute_config_path": str(out_execute_path),
        "hash_rows": hash_rows,
        "missing_mappings": missing_mappings,
        "missing_hashes": missing_hashes,
    }

    _write_json(out_execute_path, template)
    _write_json(out_hash_map_path, payload)

    print(f"rows={len(hash_rows)}")
    print(f"missing_mappings={len(missing_mappings)}")
    print(f"missing_hashes={len(missing_hashes)}")
    print(f"out_execute_config={out_execute_path}")
    print(f"out_hash_map={out_hash_map_path}")


if __name__ == "__main__":
    main()
