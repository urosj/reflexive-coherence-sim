#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


LEGACY_COMPAT_KEYS = (
    "FRG1_median",
    "FRG2_median",
    "FRG_saturation_ratio",
    "decision",
    "decision_loose",
    "decision_strict",
)

REQUIRED_A_KEYS = (
    "frg_suite",
    "beta_rb_baseline",
    "beta_rb_test",
    "beta_rb_frg2",
    "delta_beta1",
    "delta_beta2",
    "FRG1_A",
    "FRG2_A",
    "FRG_ratio_A",
    "ocr_mask_q",
    "ocr_mask_source",
)


def _safe_float(x: Any) -> float | None:
    try:
        return float(x)
    except Exception:
        return None


def _close(a: Any, b: Any, atol: float = 1e-12) -> bool:
    af = _safe_float(a)
    bf = _safe_float(b)
    if af is not None and bf is not None:
        return abs(af - bf) <= atol
    return a == b


def _load_scores(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Check FRG-suite migration compatibility between before/after packet roots.")
    parser.add_argument("--before-root", type=Path, required=True, help="Before packets root (e.g. old TierB output root).")
    parser.add_argument("--after-root", type=Path, required=True, help="After packets root (new TierB output root).")
    parser.add_argument(
        "--sims-csv",
        type=str,
        default="simulation-v12-cuda,simulation-v13-cuda,simulation-v14-cuda,simulation-v15-cuda,simulation-v16-cuda",
    )
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--out-json", type=Path, default=None)
    parser.add_argument("--out-md", type=Path, default=None)
    args = parser.parse_args()

    sims = [s.strip() for s in args.sims_csv.split(",") if s.strip()]
    rows: list[dict[str, Any]] = []
    for sim in sims:
        before = args.before_root / sim / f"seed-{args.seed}" / "scores.json"
        after = args.after_root / sim / f"seed-{args.seed}" / "scores.json"
        row: dict[str, Any] = {
            "sim": sim,
            "before_exists": before.exists(),
            "after_exists": after.exists(),
            "legacy_compat_ok": False,
            "suite_a_contract_ok": False,
            "issues": [],
        }
        if not before.exists() or not after.exists():
            rows.append(row)
            continue

        b = _load_scores(before)
        a = _load_scores(after)

        for key in LEGACY_COMPAT_KEYS:
            if key not in b or key not in a:
                row["issues"].append(f"missing_legacy_key:{key}")
                continue
            if not _close(b[key], a[key], atol=1e-9):
                row["issues"].append(f"legacy_key_changed:{key}")

        missing_a = [k for k in REQUIRED_A_KEYS if k not in a]
        if missing_a:
            row["issues"].extend([f"missing_after_key:{k}" for k in missing_a])
        if a.get("frg_suite") != "A":
            row["issues"].append(f"after_frg_suite_not_A:{a.get('frg_suite')!r}")

        alias_checks = [
            ("FRG1_A", "FRG1_median"),
            ("FRG2_A", "FRG2_median"),
            ("FRG_ratio_A", "FRG_saturation_ratio"),
        ]
        for left, right in alias_checks:
            if left in a and right in a and not _close(a[left], a[right], atol=1e-12):
                row["issues"].append(f"alias_mismatch:{left}!={right}")

        row["legacy_compat_ok"] = not any(x.startswith("missing_legacy_key") or x.startswith("legacy_key_changed") for x in row["issues"])
        row["suite_a_contract_ok"] = not any(
            x.startswith("missing_after_key") or x.startswith("after_frg_suite_not_A") or x.startswith("alias_mismatch")
            for x in row["issues"]
        )
        rows.append(row)

    passed = sum(1 for r in rows if r["before_exists"] and r["after_exists"] and r["legacy_compat_ok"] and r["suite_a_contract_ok"])
    failed = len(rows) - passed
    summary = {
        "before_root": str(args.before_root.resolve()),
        "after_root": str(args.after_root.resolve()),
        "seed": int(args.seed),
        "sim_count": len(rows),
        "passed": passed,
        "failed": failed,
        "rows": rows,
    }

    out_json = args.out_json or (args.after_root / "migration_check.json")
    out_md = args.out_md or (args.after_root / "migration_check.md")
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")

    lines = [
        "# FRG Suite Migration Check",
        "",
        f"- before_root: `{summary['before_root']}`",
        f"- after_root: `{summary['after_root']}`",
        f"- seed: `{summary['seed']}`",
        f"- passed: `{passed}`",
        f"- failed: `{failed}`",
        "",
        "| sim | before_exists | after_exists | legacy_compat_ok | suite_a_contract_ok | issues |",
        "|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['sim']} | {row['before_exists']} | {row['after_exists']} | {row['legacy_compat_ok']} | {row['suite_a_contract_ok']} | {','.join(row['issues']) or 'none'} |"
        )
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"[OK] migration json: {out_json}")
    print(f"[OK] migration md: {out_md}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
