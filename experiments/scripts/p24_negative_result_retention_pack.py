#!/usr/bin/env python3
"""Aggregate P24 near-miss/rejection evidence across campaign roots."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = "outputs/p24/S030-p24-negative-result-retention-pack-2026-03-31-r1"


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return (ROOT / p).resolve()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not path.exists():
        return rows
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(json.dumps(r, sort_keys=True) for r in rows) + ("\n" if rows else "")
    path.write_text(text, encoding="utf-8")


def digest(payload: Any) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path)


def _load_campaign_root(root: Path) -> dict[str, Any]:
    cand_rows = read_jsonl(root / "p24_candidate_vs_nearby_miss_rows_v1.jsonl")
    rej_rows = read_jsonl(root / "p24_rejected_regimes_v1.jsonl")
    stage_rows = read_jsonl(root / "p24_stage_rows_v1.jsonl")
    exp_rows = read_jsonl(root / "p24_expansion_trace_rows_v1.jsonl")
    branch = read_json(root / "p24_branch_summary_v1.json") if (root / "p24_branch_summary_v1.json").exists() else {}
    startup = read_json(root / "p24_campaign_startup_packet_v1.json") if (root / "p24_campaign_startup_packet_v1.json").exists() else {}
    return {
        "root": root,
        "candidate_rows": cand_rows,
        "rejected_rows": rej_rows,
        "stage_rows": stage_rows,
        "expansion_rows": exp_rows,
        "branch_summary": branch,
        "startup_packet": startup,
    }


def run(*, campaign_roots: list[Path], out_root: Path) -> dict[str, Path]:
    reports_dir = out_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    all_near_miss_rows: list[dict[str, Any]] = []
    linkage_rows: list[dict[str, Any]] = []
    branch_rollup: dict[str, Any] = defaultdict(lambda: Counter())
    audit_rows: list[dict[str, Any]] = []

    for root in campaign_roots:
        loaded = _load_campaign_root(root)
        candidate_rows = loaded["candidate_rows"]
        rejected_rows = loaded["rejected_rows"]
        stage_rows = loaded["stage_rows"]
        expansion_rows = loaded["expansion_rows"]
        startup_packet = loaded["startup_packet"].get("startup_packet", {})

        stage_by_id = {str(r.get("stage_id") or ""): r for r in stage_rows}
        stage_gate_rule_ids = sorted(
            {
                str(v)
                for row in stage_rows
                for key in ("triggered_pass_rule_ids", "triggered_downgrade_rule_ids", "triggered_insufficient_evidence_rule_ids")
                for v in (row.get(key) or [])
                if str(v)
            }
        )

        for idx, c in enumerate(candidate_rows):
            row = dict(c)
            row["campaign_root"] = rel(root)
            row["wave_key"] = f"{row.get('campaign_id','')}::{row.get('expansion_wave_id','')}"
            row["near_miss_registry_id"] = f"{row.get('campaign_id','')}:near_miss:{idx+1:03d}"
            row["comparator_package_id"] = str(row.get("comparator_package_id") or startup_packet.get("selected_comparator_package_id") or "")
            row["stage_gate_rule_ids"] = stage_gate_rule_ids
            row["row_digest"] = digest(row)
            all_near_miss_rows.append(row)

        for idx, r in enumerate(rejected_rows):
            row = dict(r)
            row["campaign_root"] = rel(root)
            row["rejection_linkage_id"] = f"{row.get('campaign_id','')}:rejection:{idx+1:03d}"
            row["comparator_package_id"] = str(startup_packet.get("selected_comparator_package_id") or "")
            row["comparator_match_group_id"] = ""
            row["stage_gate_rule_ids"] = stage_gate_rule_ids
            # link by near_miss_id if available
            nm_id = str(row.get("near_miss_id") or "")
            for c in candidate_rows:
                if str(c.get("near_miss_id") or "") == nm_id:
                    row["comparator_match_group_id"] = str(c.get("match_group_id") or "")
                    break
            row["row_digest"] = digest(row)
            linkage_rows.append(row)

        reason_codes = [str(v) for rr in rejected_rows for v in (rr.get("rejection_reason_codes") or []) if str(v)]
        rej_class = [str(rr.get("rejection_class") or "") for rr in rejected_rows if str(rr.get("rejection_class") or "")]
        wave = str(expansion_rows[0].get("expansion_wave_id") or "wave_001") if expansion_rows else "wave_001"
        camp = str(rejected_rows[0].get("campaign_id") or (candidate_rows[0].get("campaign_id") if candidate_rows else root.name))
        key = f"{camp}:{wave}"
        branch_rollup[key]["rejected_count"] += len(rejected_rows)
        for rc, cnt in Counter(reason_codes).items():
            branch_rollup[key][f"reason:{rc}"] += cnt
        for cc, cnt in Counter(rej_class).items():
            branch_rollup[key][f"class:{cc}"] += cnt

        stop_codes = [str(v) for er in expansion_rows for v in (er.get("stop_trigger_reason_codes") or []) if str(v)]
        ref_ok = True if not stop_codes else any(code in reason_codes for code in stop_codes)
        audit_rows.append(
            {
                "campaign_root": rel(root),
                "campaign_id": camp,
                "expansion_wave_id": wave,
                "stop_trigger_reason_codes": sorted(set(stop_codes)),
                "retained_rejection_reason_codes": sorted(set(reason_codes)),
                "expansion_references_retained_negative_evidence": bool(ref_ok),
            }
        )

    near_miss_registry_path = out_root / "p24_near_miss_registry_v1.jsonl"
    rejection_linkage_path = out_root / "p24_rejection_linkage_rows_v1.jsonl"
    branch_summary_path = out_root / "p24_negative_branch_summary_v1.json"
    expansion_audit_path = out_root / "p24_negative_result_expansion_audit_v1.json"

    write_jsonl(near_miss_registry_path, all_near_miss_rows)
    write_jsonl(rejection_linkage_path, linkage_rows)

    branch_rows = []
    for key, ctr in sorted(branch_rollup.items()):
        camp, wave = key.split(":", 1)
        class_counts = {k.split(":", 1)[1]: int(v) for k, v in ctr.items() if k.startswith("class:")}
        reason_counts = {k.split(":", 1)[1]: int(v) for k, v in ctr.items() if k.startswith("reason:")}
        rejected_count = int(ctr.get("rejected_count", 0))
        if rejected_count == 0:
            boundary = "deepen"
        elif any("REMERGE" in k for k in reason_counts):
            boundary = "rollback"
        elif rejected_count >= 3:
            boundary = "freeze"
        else:
            boundary = "close"
        branch_rows.append(
            {
                "campaign_id": camp,
                "expansion_wave_id": wave,
                "rejected_count": rejected_count,
                "rejection_class_counts": class_counts,
                "rejection_reason_counts": reason_counts,
                "boundary_update_decision": boundary,
            }
        )

    branch_doc = {
        "schema_id": "p24_negative_branch_summary_v1",
        "policy_id": "p24_negative_result_retention_contract_v1",
        "generated_at_utc": now_utc_iso(),
        "rows": branch_rows,
        "row_count": len(branch_rows),
        "summary_digest": digest(branch_rows),
    }
    write_json(branch_summary_path, branch_doc)

    expansion_doc = {
        "schema_id": "p24_negative_result_expansion_audit_v1",
        "policy_id": "p24_negative_result_retention_contract_v1",
        "generated_at_utc": now_utc_iso(),
        "rows": audit_rows,
        "all_pass": all(bool(r.get("expansion_references_retained_negative_evidence")) for r in audit_rows),
    }
    write_json(expansion_audit_path, expansion_doc)

    report = {
        "schema_id": "p24_negative_result_retention_pack_report_v1",
        "generated_at_utc": now_utc_iso(),
        "campaign_roots": [rel(r) for r in campaign_roots],
        "near_miss_registry_path": rel(near_miss_registry_path),
        "rejection_linkage_path": rel(rejection_linkage_path),
        "branch_summary_path": rel(branch_summary_path),
        "expansion_audit_path": rel(expansion_audit_path),
        "near_miss_count": len(all_near_miss_rows),
        "rejection_linkage_count": len(linkage_rows),
        "branch_summary_rows": len(branch_rows),
        "expansion_audit_all_pass": bool(expansion_doc["all_pass"]),
        "all_pass": bool(expansion_doc["all_pass"]) and len(all_near_miss_rows) > 0 and len(linkage_rows) > 0,
    }
    report_path = reports_dir / "p24_negative_result_retention_pack_report_v1.json"
    write_json(report_path, report)
    return {
        "near_miss_registry_path": near_miss_registry_path,
        "rejection_linkage_path": rejection_linkage_path,
        "branch_summary_path": branch_summary_path,
        "expansion_audit_path": expansion_audit_path,
        "report_path": report_path,
    }


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--campaign-roots", required=True, help="Comma-separated list of campaign output roots.")
    ap.add_argument("--out-root", default=DEFAULT_OUT)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    roots = [resolve(v.strip()) for v in str(args.campaign_roots).split(",") if v.strip()]
    out = run(campaign_roots=roots, out_root=resolve(args.out_root))
    print(str(out["report_path"]))
    payload = read_json(out["report_path"])
    print(f"all_pass={payload.get('all_pass')}")
    raise SystemExit(0 if payload.get("all_pass") else 2)


if __name__ == "__main__":
    main()
