#!/usr/bin/env python3
"""Compare P24 visualization bundles across two campaign roots."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]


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


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path)


def _load_bundle(root: Path) -> dict[str, Any]:
    summary = read_json(root / "p24_visualization_summary_v1.json")
    manifest = read_json(resolve(str(summary.get("panel_manifest_path") or "")))
    disagreement = read_json(resolve(str(summary.get("disagreement_panel_set_path") or "")))
    rows = manifest.get("rows") or []
    ids = sorted((str(r.get("window_id") or ""), str(r.get("checkpoint_id") or "")) for r in rows)
    return {
        "summary": summary,
        "manifest": manifest,
        "disagreement": disagreement,
        "window_checkpoint_ids": ids,
        "panel_count": int(summary.get("panels_generated_count") or 0),
    }


def run(*, left_root: Path, right_root: Path, out_report_path: Path) -> Path:
    left = _load_bundle(left_root)
    right = _load_bundle(right_root)

    checks = {
        "window_profile_parity": str(left["summary"].get("window_profile_id") or "") == str(right["summary"].get("window_profile_id") or ""),
        "checkpoint_profile_parity": str(left["summary"].get("checkpoint_profile_id") or "") == str(right["summary"].get("checkpoint_profile_id") or ""),
        "required_panel_labels_parity": list(left["summary"].get("required_panel_labels") or []) == list(right["summary"].get("required_panel_labels") or []),
        "panel_count_parity": int(left["panel_count"]) == int(right["panel_count"]),
        "window_checkpoint_panel_set_parity": left["window_checkpoint_ids"] == right["window_checkpoint_ids"],
        "manifest_digest_declared": bool(left["summary"].get("panel_manifest_digest")) and bool(right["summary"].get("panel_manifest_digest")),
        "disagreement_paths_declared": bool(left["summary"].get("disagreement_panel_set_path")) and bool(right["summary"].get("disagreement_panel_set_path")),
    }
    all_pass = all(bool(v) for v in checks.values())

    report = {
        "schema_id": "p24_visualization_parity_check_v1",
        "generated_at_utc": now_utc_iso(),
        "left_root": rel(left_root),
        "right_root": rel(right_root),
        "checks": checks,
        "all_pass": all_pass,
    }
    write_json(out_report_path, report)

    # stamp parity status in both summaries for downstream checks
    for root, bundle in ((left_root, left), (right_root, right)):
        summary = dict(bundle["summary"])
        summary["visualization_parity_status"] = "parity_pass" if all_pass else "parity_fail"
        write_json(root / "p24_visualization_summary_v1.json", summary)

    return out_report_path


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--left-root", required=True)
    ap.add_argument("--right-root", required=True)
    ap.add_argument("--out-report-path", required=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out = run(
        left_root=resolve(args.left_root),
        right_root=resolve(args.right_root),
        out_report_path=resolve(args.out_report_path),
    )
    print(str(out))


if __name__ == "__main__":
    main()
