#!/usr/bin/env python3
"""P24 startup replay helper.

Validates startup packet lineage before any stage runner call and emits a
startup parity report with explicit upstream summary path/hash checks.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from jsonschema import Draft7Validator  # type: ignore
except Exception:
    Draft7Validator = None  # type: ignore


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_CAMPAIGN_CONTRACT = "experiments/policies/p24/p24_campaign_contract_v1.json"
DEFAULT_STARTUP_PACKET = "experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json"
DEFAULT_SCHEMA = "experiments/schemas/p24/p24_startup_parity_report_schema_v1.json"
DEFAULT_OUT = "outputs/p24/S027-p24-startup-replay-helper-2026-03-31-r1/reports/p24_startup_parity_report_v1.json"


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return (ROOT / p).resolve()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def sha256_path(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_digest(payload: Any) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def norm_hash(raw: str) -> str:
    txt = str(raw or "").strip()
    if txt.startswith("sha256:"):
        return txt.split(":", 1)[1].strip()
    return txt


def payload_all_pass(payload: dict[str, Any]) -> tuple[bool, bool]:
    if "all_pass" in payload:
        return True, bool(payload.get("all_pass")) is True
    checks = payload.get("checks")
    if isinstance(checks, dict) and "all_pass" in checks:
        return True, bool(checks.get("all_pass")) is True
    return False, False


def validate_against_schema(payload: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    if Draft7Validator is None:
        return []
    validator = Draft7Validator(schema)
    errs = []
    for err in sorted(validator.iter_errors(payload), key=lambda e: list(e.path)):
        loc = ".".join(str(x) for x in err.path) or "<root>"
        errs.append(f"{loc}: {err.message}")
    return errs


def _tier_requirement_checks(
    *,
    selected_tier: str,
    inherited_roots: list[str],
    upstream_paths: list[str],
    campaign_contract: dict[str, Any],
) -> list[dict[str, Any]]:
    reqs = campaign_contract.get("contract", {}).get("tier_specific_upstream_requirements", {})
    tier_req = reqs.get(selected_tier) or {}
    joined_roots = "\n".join(inherited_roots)
    joined_paths = "\n".join(upstream_paths)
    out: list[dict[str, Any]] = []

    all_sub = [str(v) for v in (tier_req.get("required_root_substrings_all") or []) if str(v)]
    for sub in all_sub:
        ok = sub in joined_roots
        out.append(
            {
                "check_id": f"tier_root_contains:{sub}",
                "passed": bool(ok),
                "details": f"required root substring `{sub}` {'found' if ok else 'missing'} for tier `{selected_tier}`",
            }
        )

    any_sub = [str(v) for v in (tier_req.get("required_root_substrings_any") or []) if str(v)]
    if any_sub:
        ok = any(sub in joined_roots for sub in any_sub)
        out.append(
            {
                "check_id": "tier_root_contains_any",
                "passed": bool(ok),
                "details": f"required any root substrings {any_sub} {'matched' if ok else 'not matched'}",
            }
        )

    path_all = [str(v) for v in (tier_req.get("required_summary_path_substrings_all") or []) if str(v)]
    for sub in path_all:
        ok = sub in joined_paths
        out.append(
            {
                "check_id": f"tier_summary_path_contains:{sub}",
                "passed": bool(ok),
                "details": f"required summary-path substring `{sub}` {'found' if ok else 'missing'}",
            }
        )

    return out


def run(
    *,
    startup_packet_path: Path,
    campaign_contract_path: Path,
    schema_path: Path,
    out_report_path: Path,
) -> int:
    startup_packet = read_json(startup_packet_path)
    campaign_contract = read_json(campaign_contract_path)
    schema = read_json(schema_path)

    errors: list[str] = []
    warnings: list[str] = []

    required_fields = [str(v) for v in (campaign_contract.get("contract", {}).get("required_startup_packet_fields") or [])]
    for field in required_fields:
        if field not in startup_packet:
            errors.append(f"STARTUP_FIELD_MISSING:{field}")

    inherited_roots = [str(v) for v in (startup_packet.get("inherited_root_ids") or [])]
    upstream_hashes = [str(v) for v in (startup_packet.get("upstream_summary_hashes") or [])]
    upstream_paths = [str(v) for v in (startup_packet.get("upstream_summary_paths") or [])]

    if len(inherited_roots) != len(upstream_hashes):
        errors.append("UPSTREAM_SUMMARY_HASH_COUNT_MISMATCH")
    if len(inherited_roots) != len(upstream_paths):
        errors.append("UPSTREAM_SUMMARY_PATH_COUNT_MISMATCH")

    parity_rows: list[dict[str, Any]] = []
    n = min(len(inherited_roots), len(upstream_hashes), len(upstream_paths))
    for i in range(n):
        root_rel = inherited_roots[i]
        path_rel = upstream_paths[i]
        expected_hash = norm_hash(upstream_hashes[i])
        root_path = resolve(root_rel)
        summary_path = resolve(path_rel)

        if not root_path.exists():
            errors.append(f"UPSTREAM_ROOT_MISSING:{root_rel}")
        if not summary_path.exists():
            errors.append(f"UPSTREAM_SUMMARY_PATH_MISSING:{path_rel}")

        if summary_path.exists() and root_path.exists():
            if root_path not in summary_path.parents:
                errors.append(f"UPSTREAM_SUMMARY_PATH_NOT_UNDER_ROOT:{path_rel}")

        actual_hash = sha256_path(summary_path) if summary_path.exists() else ""
        hash_match = bool(expected_hash) and (actual_hash == expected_hash)
        if not expected_hash:
            errors.append(f"UPSTREAM_SUMMARY_HASH_MISSING:{root_rel}")
        elif not hash_match:
            errors.append(f"UPSTREAM_SUMMARY_HASH_MISMATCH:{root_rel}")

        declared = False
        all_ok = False
        if summary_path.exists():
            payload = read_json(summary_path)
            declared, all_ok = payload_all_pass(payload)
            if declared and not all_ok:
                errors.append(f"UPSTREAM_SUMMARY_NOT_ALL_PASS:{path_rel}")
            if not declared:
                warnings.append(f"UPSTREAM_SUMMARY_ALL_PASS_UNDECLARED:{path_rel}")

        parity_rows.append(
            {
                "root_id": root_rel,
                "summary_path": path_rel,
                "summary_exists": bool(summary_path.exists()),
                "hash_expected": expected_hash,
                "hash_actual": actual_hash,
                "hash_match": bool(hash_match),
                "all_pass_declared": bool(declared),
                "all_pass_ok": bool(all_ok),
            }
        )

    selected_tier = str(startup_packet.get("selected_tier") or "")
    tier_checks = _tier_requirement_checks(
        selected_tier=selected_tier,
        inherited_roots=inherited_roots,
        upstream_paths=upstream_paths,
        campaign_contract=campaign_contract,
    )
    for chk in tier_checks:
        if not bool(chk.get("passed")):
            errors.append(f"TIER_REQUIREMENT_FAILED:{chk.get('check_id')}")

    report = {
        "schema_id": "p24_startup_parity_report_v1",
        "policy_id": "p24_startup_provenance_contract_v1",
        "campaign_id": str(startup_packet.get("campaign_id") or "p24_startup_replay"),
        "generated_at_utc": now_utc_iso(),
        "selected_tier": selected_tier,
        "startup_packet_hash": canonical_digest(startup_packet),
        "startup_parity_rows": parity_rows,
        "tier_requirement_checks": tier_checks,
        "preflight_errors": sorted(set(errors)),
        "preflight_warnings": sorted(set(warnings)),
        "all_pass": not bool(errors),
    }

    schema_errors = validate_against_schema(report, schema)
    if schema_errors:
        report["preflight_errors"] = sorted(set(report["preflight_errors"] + [f"SCHEMA_ERROR:{e}" for e in schema_errors]))
        report["all_pass"] = False

    write_json(out_report_path, report)
    print(str(out_report_path))
    print(f"all_pass={report['all_pass']}")
    return 0 if report["all_pass"] else 2


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--startup-packet-path", default=DEFAULT_STARTUP_PACKET)
    ap.add_argument("--campaign-contract-path", default=DEFAULT_CAMPAIGN_CONTRACT)
    ap.add_argument("--schema-path", default=DEFAULT_SCHEMA)
    ap.add_argument("--out-report-path", default=DEFAULT_OUT)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    rc = run(
        startup_packet_path=resolve(args.startup_packet_path),
        campaign_contract_path=resolve(args.campaign_contract_path),
        schema_path=resolve(args.schema_path),
        out_report_path=resolve(args.out_report_path),
    )
    raise SystemExit(rc)


if __name__ == "__main__":
    main()
