#!/usr/bin/env python3
"""Step-18 closure check: plateau authority is explicit and fail-closed on ambiguity."""

from __future__ import annotations

import argparse
import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from p24_plateau_authority import check_plateau_authority_preflight


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONTRACT = "experiments/policies/p24/p24_plateau_authority_contract_v1.json"
DEFAULT_OUT = "outputs/p24/S033-p24-step18-plateau-authority-2026-04-01-r1/reports/p24_step18_plateau_authority_check_report_v1.json"


def _resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return (ROOT / p).resolve()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def run(*, contract_path: Path, out_report_path: Path) -> Path:
    contract = _read_json(contract_path)
    pass_errors, pass_warnings, pass_details = check_plateau_authority_preflight(
        plateau_authority_contract=contract
    )

    ambiguous_contract = deepcopy(contract)
    ambiguous_contract.setdefault("contract", {})
    ambiguous_contract["contract"]["selected_authority_source"] = "p23_policy_bundle_primitive_vocabulary"
    # Keep p23 bundle hash/path pinned; only flip authority source to create an ambiguity/fail case.
    fail_errors, fail_warnings, fail_details = check_plateau_authority_preflight(
        plateau_authority_contract=ambiguous_contract
    )

    baseline_pass = len(pass_errors) == 0
    ambiguous_fail_closed = len(fail_errors) > 0
    all_pass = bool(baseline_pass and ambiguous_fail_closed)

    report = {
        "schema_id": "p24_step18_plateau_authority_check_report_v1",
        "policy_id": "p24_plateau_authority_contract_v1",
        "generated_at_utc": _now_utc_iso(),
        "contract_path": str(contract_path.relative_to(ROOT)),
        "checks": {
            "baseline_contract_pass": baseline_pass,
            "ambiguous_contract_fail_closed": ambiguous_fail_closed
        },
        "baseline": {
            "errors": pass_errors,
            "warnings": pass_warnings,
            "details": pass_details
        },
        "ambiguous_probe": {
            "errors": fail_errors,
            "warnings": fail_warnings,
            "details": fail_details
        },
        "all_pass": all_pass
    }
    _write_json(out_report_path, report)
    return out_report_path


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--contract-path", default=DEFAULT_CONTRACT)
    ap.add_argument("--out-report-path", default=DEFAULT_OUT)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out = run(contract_path=_resolve(args.contract_path), out_report_path=_resolve(args.out_report_path))
    payload = _read_json(out)
    print(str(out))
    print(f"all_pass={payload.get('all_pass')}")
    raise SystemExit(0 if payload.get("all_pass") else 2)


if __name__ == "__main__":
    main()
