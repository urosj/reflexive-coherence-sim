#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP8 = ROOT / "experiments/configs/p29_step8_g0_g2_analyzer_summary_v1.json"
DEFAULT_STEP9 = ROOT / "experiments/configs/p29_step9_g3_g4_region_gate_summary_v1.json"
DEFAULT_OUT_DIR = ROOT / "outputs/p29/step10-g5-g6-persistence-retuning-v1"
SUMMARY_PATH = ROOT / "experiments/configs/p29_step10_g5_g6_persistence_retuning_summary_v1.json"
ANALYZER_VERSION = "p29_step10_g5_g6_persistence_retuning_v1"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze Paper 29 Step 10 G5/G6 persistence and functional-retuning gates.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step8-summary", type=Path, default=DEFAULT_STEP8)
    parser.add_argument("--step9-summary", type=Path, default=DEFAULT_STEP9)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--summary-path", type=Path, default=SUMMARY_PATH)
    parser.add_argument("--required-response-end-step", type=int, default=120)
    parser.add_argument("--required-recovery-end-step", type=int, default=600)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path | str) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _finite(value: Any) -> float | None:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    if not np.isfinite(out):
        return None
    return out


def _classify_delta(delta: float | None, *, improve_positive: bool = True, weak: float = 0.05, strong: float = 0.15) -> str:
    if delta is None:
        return "unavailable"
    oriented = delta if improve_positive else -delta
    if oriented >= strong:
        return "strong_positive_retuning"
    if oriented >= weak:
        return "weak_positive_retuning"
    if oriented <= -strong:
        return "strong_negative_retuning"
    if oriented <= -weak:
        return "weak_negative_retuning"
    return "mixed_or_neutral"


def _row_gates(
    *,
    row: dict[str, Any],
    required_response_end_step: int,
    required_recovery_end_step: int,
) -> dict[str, Any]:
    max_step = int(row.get("max_common_step") or 0)
    full_response = max_step >= required_response_end_step
    full_recovery = max_step >= required_recovery_end_step
    g4_available = row.get("G4_gate_status") == "emitted" and bool(row.get("response_window_satisfied"))
    target = row.get("target_metrics") or {}
    shifted = (row.get("shifted_local_null") or {}).get("metrics") or {}
    active_rows = [
        item
        for item in row.get("active_nulls", [])
        if item.get("eligibility_status") in {"eligible", "eligible_smoke_only"}
        and _finite(item.get("active_null_C_response_delta")) is not None
    ]
    max_active_c = max((_finite(item.get("active_null_C_response_delta")) for item in active_rows), default=None)
    target_c = _finite(target.get("C_response_delta"))
    target_j = _finite(target.get("J_response_delta"))
    target_rb = _finite(target.get("rb_term_frob_delta"))
    shifted_c = _finite(shifted.get("C_response_delta"))

    target_minus_shifted = None if target_c is None or shifted_c is None else target_c - shifted_c
    target_minus_active = None if target_c is None or max_active_c is None else target_c - max_active_c
    persistence_proxy = None
    if active_rows:
        wins = [
            1.0
            for item in active_rows
            if _finite(item.get("target_minus_active_null_C_response_delta")) is not None
            and float(item["target_minus_active_null_C_response_delta"]) >= 0.05
        ]
        persistence_proxy = float(sum(wins) / len(active_rows))

    return {
        "target_region": row.get("target_region"),
        "seed": row.get("seed"),
        "max_common_step": max_step,
        "full_response_window_satisfied": full_response,
        "full_recovery_window_satisfied": full_recovery,
        "G4_available": g4_available,
        "G5_status": "unavailable" if not (g4_available and full_recovery) else "computed",
        "G6_status": "unavailable" if not (g4_available and full_recovery) else "computed",
        "reason_codes": [] if (g4_available and full_recovery) else [
            *([] if full_recovery else ["response_windows_mismatch"]),
            *([] if g4_available else ["G4_required_for_selected_region_G5_G6"]),
        ],
        "persistence_proxy_active_null_win_fraction": persistence_proxy,
        "target_minus_shifted_C_response_delta": target_minus_shifted,
        "target_minus_max_active_null_C_response_delta": target_minus_active,
        "support_depth_proxy_C_response_delta": target_c,
        "flux_response_proxy_J_delta": target_j,
        "operator_retuning_proxy_rb_term_frob_delta": target_rb,
        "functional_retuning_classes": {
            "support_depth": _classify_delta(target_minus_active),
            "flux_response": _classify_delta(target_j),
            "operator_retuning": _classify_delta(target_rb),
            "active_null_specificity": _classify_delta(target_minus_active),
            "shifted_null_specificity": _classify_delta(target_minus_shifted),
        },
    }


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    lines = [
        "# P29 Step 10 - G5/G6 Persistence and Functional Retuning",
        "",
        f"Date: {payload['date']}",
        "",
        "## Verdict",
        "",
        f"`{payload['verdict']['status']}`",
        "",
        payload["verdict"]["interpretation"],
        "",
        "## Gate Status",
        "",
        f"- G5 emitted: `{payload['aggregate']['G5_emitted_count']}`",
        f"- G6 emitted: `{payload['aggregate']['G6_emitted_count']}`",
        f"- Rows analyzed: `{payload['aggregate']['row_count']}`",
        "",
        "G5/G6 remain unavailable on the 2-step smoke because full recovery windows and G4 active-null replication are required.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    step8_path = _repo_path(args.step8_summary)
    step9_path = _repo_path(args.step9_summary)
    step8 = _load_json(step8_path)
    step9 = _load_json(step9_path)
    out_dir = _repo_path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = [
        _row_gates(
            row=row,
            required_response_end_step=args.required_response_end_step,
            required_recovery_end_step=args.required_recovery_end_step,
        )
        for row in step9.get("rows", [])
    ]
    aggregate = {
        "row_count": len(rows),
        "G5_emitted_count": sum(1 for row in rows if row["G5_status"] == "computed"),
        "G6_emitted_count": sum(1 for row in rows if row["G6_status"] == "computed"),
        "full_recovery_window_count": sum(1 for row in rows if row["full_recovery_window_satisfied"]),
        "G4_available_count": sum(1 for row in rows if row["G4_available"]),
    }
    if aggregate["G5_emitted_count"] or aggregate["G6_emitted_count"]:
        verdict_status = "G5_G6_persistence_retuning_emitted_non_promoting"
        interpretation = "The analyzer emitted persistence/functional-retuning diagnostics only for rows with full recovery windows and G4 active-null replication. This remains bounded candidate-aftereffect evidence, not a learning claim."
    else:
        verdict_status = "G5_G6_persistence_retuning_gates_validated_unavailable_until_full_window_G4"
        interpretation = "The analyzer defines persistence and functional-retuning metrics, including positive and negative retuning classes, but emits no G5/G6 evidence until full recovery windows and G4 active-null replication are available."
    payload = {
        "schema_name": "P29Step10G5G6PersistenceRetuningSummary",
        "schema_version": "1.0.0",
        "step": "29A_step10",
        "date": "2026-05-13",
        "analyzer_version": ANALYZER_VERSION,
        "verdict": {
            "status": verdict_status,
            "interpretation": interpretation
        },
        "step8_summary_ref": _rel(step8_path),
        "step9_summary_ref": _rel(step9_path),
        "artifact_hashes": {
            _rel(step8_path): _sha256(step8_path),
            _rel(step9_path): _sha256(step9_path),
        },
        "dependencies": {
            "G5_requires": [
                "G4 active-null replication",
                "full response window",
                "full recovery/persistence window"
            ],
            "G6_requires": [
                "G4 active-null replication",
                "full recovery window",
                "functional metric direction policy"
            ]
        },
        "metric_contract": {
            "persistence_proxy": "fraction of eligible active-null comparisons where target-minus-active-null C response delta >= 0.05",
            "support_depth_proxy": "target-region C response delta relative to active-null max where available",
            "flux_response_proxy": "target-region J response delta",
            "operator_retuning_proxy": "target-region post_K_raw::rb_term Frobenius response delta",
            "retuning_classes": [
                "strong_positive_retuning",
                "weak_positive_retuning",
                "mixed_or_neutral",
                "weak_negative_retuning",
                "strong_negative_retuning",
                "unavailable"
            ]
        },
        "aggregate": aggregate,
        "rows": rows,
        "claim_boundary": {
            "G5_persistent_aftereffect_emitted": False,
            "G6_functional_retuning_emitted": False,
            "candidate_geometric_learning_claim_emitted": False,
            "negative_retuning_is_valid_boundary_evidence": True,
        },
        "next_valid_action": {
            "step": "29A_step11",
            "purpose": "Run the first narrow panel now that Steps 3-10 define capture, replay, analyzers, active-null gates, persistence, and retuning checks."
        },
        "step8_window_state": step8.get("aggregate", {}),
    }
    summary_path = _repo_path(args.summary_path)
    _write_json(summary_path, payload)
    _write_json(out_dir / "p29_step10_g5_g6_persistence_retuning_summary_v1.json", payload)
    _write_markdown(out_dir / "p29_step10_g5_g6_persistence_retuning.md", payload)
    print(f"[P29_STEP10] summary={_rel(summary_path)} rows={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
