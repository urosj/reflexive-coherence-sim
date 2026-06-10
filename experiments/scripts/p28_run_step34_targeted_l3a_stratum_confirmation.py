from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import statistics
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from p28_run_step33_l3a_update_correlation_replication import _load_json, _stats  # noqa: E402


DEFAULT_STEP33_SUMMARY = ROOT / "experiments/configs/p28_step33_l3a_update_correlation_replication_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step34-targeted-l3a-stratum-confirmation-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step34_targeted_l3a_stratum_confirmation_summary_v1.json"

TARGET_SOURCE = "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"
TARGET_ENVELOPE = "E1_p21e_dt_drop_adaptive_homeostat_i3"
ACCEPTED_SCALARS = ("direction_stability", "hessian_frobenius", "max_abs_eigenvalue")
WINDOWS = (1, 2, 3)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P28 Step 34 targeted L3a stratum confirmation.")
    parser.add_argument("--step33-summary", default=str(DEFAULT_STEP33_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    return parser.parse_args()


def _filtered_rows(step33: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for row in step33["rows"]:
        if row["source_family"] != TARGET_SOURCE:
            continue
        if row["envelope"] != TARGET_ENVELOPE:
            continue
        correlations = [
            item
            for item in row["correlations"]
            if item["scalar"] in ACCEPTED_SCALARS and item["window"] in WINDOWS
        ]
        wins = [item for item in correlations if item["real_beats_active_null"]]
        positive_windows = {item["window"] for item in wins}
        positive_scalars = {item["scalar"] for item in wins}
        mean_delta = statistics.fmean(
            item["corr_delta"] for item in correlations if item["corr_delta"] is not None
        )
        targeted_pass = (
            len(wins) >= 7
            and len(positive_windows) >= 2
            and len(positive_scalars) >= 2
            and mean_delta >= 0.15
        )
        rows.append(
            {
                **{key: row[key] for key in ("entry_id", "source_family", "envelope", "run_id", "seed", "region_id", "region_class")},
                "accepted_correlation_count": len(correlations),
                "win_count": len(wins),
                "positive_window_count": len(positive_windows),
                "positive_scalar_count": len(positive_scalars),
                "mean_corr_delta": mean_delta,
                "targeted_l3a_pass": targeted_pass,
                "correlations": correlations,
            }
        )
    return rows


def _summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    flat = [item for row in rows for item in row["correlations"]]
    return {
        "n": len(rows),
        "pass_count": sum(1 for row in rows if row["targeted_l3a_pass"]),
        "pass_fraction": (sum(1 for row in rows if row["targeted_l3a_pass"]) / len(rows)) if rows else 0.0,
        "correlation_count": len(flat),
        "correlation_win_count": sum(1 for item in flat if item["real_beats_active_null"]),
        "row_win_count": _stats([row["win_count"] for row in rows]),
        "positive_window_count": _stats([row["positive_window_count"] for row in rows]),
        "positive_scalar_count": _stats([row["positive_scalar_count"] for row in rows]),
        "mean_corr_delta_by_row": _stats([row["mean_corr_delta"] for row in rows]),
        "corr_delta": _stats([item["corr_delta"] for item in flat]),
        "real_corr": _stats([item["real_corr"] for item in flat]),
        "active_null_corr": _stats([item["active_null_corr"] for item in flat]),
    }


def _by_key(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[str(row[key])].append(row)
    return {name: _summarize(items) for name, items in sorted(groups.items())}


def _by_scalar_window(rows: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        for item in row["correlations"]:
            groups[f"{item['scalar']}__dt{item['window']}"].append(item)
    return {
        name: {
            "n": len(items),
            "win_count": sum(1 for item in items if item["real_beats_active_null"]),
            "corr_delta": _stats([item["corr_delta"] for item in items]),
            "real_corr": _stats([item["real_corr"] for item in items]),
            "active_null_corr": _stats([item["active_null_corr"] for item in items]),
        }
        for name, items in sorted(groups.items())
    }


def _verdict(rows: list[dict[str, Any]]) -> dict[str, str]:
    summary = _summarize(rows)
    if rows and summary["pass_fraction"] >= 0.75 and summary["correlation_win_count"] >= 42:
        status = "L3a_targeted_update_correlation_cell4_E1_confirmed"
        interpretation = (
            "Within the predeclared cell-4/E1 stratum and accepted scalars, the update-correlation advantage is strong "
            "enough for a narrow L3a targeted report-layer candidate."
        )
    elif rows and summary["pass_fraction"] >= 0.50:
        status = "L3a_targeted_update_correlation_cell4_E1_partial"
        interpretation = (
            "The targeted cell-4/E1 stratum improves over broad Step 33, but remains below the strict confirmation gate."
        )
    else:
        status = "L3a_targeted_update_correlation_cell4_E1_not_confirmed"
        interpretation = (
            "The targeted cell-4/E1 stratum does not confirm L3a strongly enough for a narrow report-layer candidate."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 34 tests a targeted L3a update-correlation advantage only. It does not emit L3b reinforcement/erosion/no-change "
            "classes, semantic curvature classes, experience, agency, spark, collapse, transfer, leakage proof, transit proof, "
            "or PyGRC-equivalent event semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    overall = payload["overall"]
    return "\n".join(
        [
            "# P28 Step 34 - Targeted L3a Stratum Confirmation",
            "",
            f"- generated_at_utc: `{payload['generated_at_utc']}`",
            f"- verdict: `{payload['verdict']['status']}`",
            f"- row_count: `{payload['row_count']}`",
            "",
            "## Overall",
            "",
            "| rows | pass count | pass fraction | correlations | correlation wins | mean corr delta |",
            "|---:|---:|---:|---:|---:|---:|",
            "| {n} | {passes} | {frac:.3f} | {corrs} | {wins} | {delta:.4f} |".format(
                n=overall["n"],
                passes=overall["pass_count"],
                frac=overall["pass_fraction"],
                corrs=overall["correlation_count"],
                wins=overall["correlation_win_count"],
                delta=overall["corr_delta"]["mean"] or 0.0,
            ),
            "",
            "## Boundary",
            "",
            payload["verdict"]["claim_boundary"],
            "",
        ]
    )


def main() -> None:
    args = _parse_args()
    step33 = _load_json(Path(args.step33_summary))
    rows = _filtered_rows(step33)
    payload = {
        "schema_id": "p28_step34_targeted_l3a_stratum_confirmation_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_34",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Confirm whether the Step-33 L3a signal becomes reportable in the targeted cell-4/E1 stratum.",
        "step33_l3a_replication_ref": _rel(Path(args.step33_summary)),
        "step33_verdict": step33["verdict"]["status"],
        "target_policy": {
            "source_family": TARGET_SOURCE,
            "envelope": TARGET_ENVELOPE,
            "accepted_scalars": list(ACCEPTED_SCALARS),
            "excluded_scalars": ["hessian_anisotropy"],
            "windows": list(WINDOWS),
            "row_gate": ">=7 accepted scalar-window wins, >=2 windows, >=2 scalars, mean corr delta >=0.15",
            "promotion_gate": ">=75% rows pass and >=42 accepted scalar-window wins",
        },
        "row_count": len(rows),
        "overall": _summarize(rows),
        "by_region_id": _by_key(rows, "region_id"),
        "by_region_class": _by_key(rows, "region_class"),
        "by_scalar_window": _by_scalar_window(rows),
        "verdict": _verdict(rows),
        "rows": rows,
    }
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    markdown_path = out_root / "p28_step34_targeted_l3a_stratum_confirmation.md"
    markdown_path.write_text(_markdown(payload), encoding="utf-8")
    print(summary_path)
    print(markdown_path)


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


if __name__ == "__main__":
    main()
