from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP21_SUMMARY = ROOT / "experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json"
DEFAULT_STEP22_SUMMARY = ROOT / "experiments/configs/p28_step22_true_l1_flux_on_geometry_qualified_targets_summary_v1.json"
DEFAULT_STEP24_SUMMARY = ROOT / "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
DEFAULT_STEP25_SUMMARY = ROOT / "experiments/configs/p28_step25_l1r_report_layer_decision_v1.json"
DEFAULT_STEP26_SUMMARY = ROOT / "experiments/configs/p28_step26_l1r_example_report_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step27-l1r-closeout-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step27_l1r_closeout_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build P28 Step 27 L1r closeout summary.")
    parser.add_argument("--step21-summary", default=str(DEFAULT_STEP21_SUMMARY))
    parser.add_argument("--step22-summary", default=str(DEFAULT_STEP22_SUMMARY))
    parser.add_argument("--step24-summary", default=str(DEFAULT_STEP24_SUMMARY))
    parser.add_argument("--step25-summary", default=str(DEFAULT_STEP25_SUMMARY))
    parser.add_argument("--step26-summary", default=str(DEFAULT_STEP26_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    return parser.parse_args()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _rel(path: Path | str) -> str:
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 27 - L1r Closeout",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- closed_layer: `{payload['closed_layer']['layer_key']}`",
        "",
        "## Closed Scope",
        "",
    ]
    for item in payload["closed_layer"]["is_scope"]:
        lines.append(f"- {item}")
    lines.extend(["", "## Explicitly Not Claimed", ""])
    for item in payload["closed_layer"]["not_scope"]:
        lines.append(f"- {item}")
    lines.extend(["", "## Emission Gates", ""])
    for gate in payload["emission_gates"]:
        lines.append(f"- {gate}")
    lines.extend(["", "## Allowed Language", ""])
    for item in payload["allowed_language"]:
        lines.append(f"- {item}")
    lines.extend(["", "## Blocked Language", ""])
    for item in payload["blocked_language"]:
        lines.append(f"- {item}")
    lines.extend(
        [
            "",
            "## Step 28 Direction",
            "",
            payload["next_step"]["rationale"],
            "",
            "Neutral L2 labels only:",
            "",
        ]
    )
    for label in payload["next_step"]["neutral_l2_labels"]:
        lines.append(f"- `{label}`")
    return "\n".join(lines) + "\n"


def build(
    *,
    step21_summary: Path,
    step22_summary: Path,
    step24_summary: Path,
    step25_summary: Path,
    step26_summary: Path,
    out_root: Path,
    summary_path: Path,
) -> dict[str, Any]:
    step21 = _read_json(step21_summary)
    step22 = _read_json(step22_summary)
    step24 = _read_json(step24_summary)
    step25 = _read_json(step25_summary)
    step26 = _read_json(step26_summary)

    payload: dict[str, Any] = {
        "schema_id": "p28_step27_l1r_closeout_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_27",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Close L1r as a narrow selected-region true-Hessian-direction layer before attempting L2.",
        "input_refs": {
            "step21_geometry_search": _rel(step21_summary),
            "step22_flux_test": _rel(step22_summary),
            "step24_active_null_replication": _rel(step24_summary),
            "step25_report_layer_decision": _rel(step25_summary),
            "step26_l1r_example": _rel(step26_summary),
        },
        "input_verdicts": {
            "step21": step21.get("verdict", {}).get("status", step21.get("verdict")),
            "step22": step22.get("verdict", {}).get("status", step22.get("verdict")),
            "step24": step24.get("verdict", {}).get("status", step24.get("verdict")),
            "step25": step25.get("verdict", {}).get("status", step25.get("verdict")),
            "step26": step26.get("verdict"),
        },
        "closed_layer": {
            "layer_key": "L1r_true_hessian_direction_geometry_qualified_region",
            "layer_short_name": "L1r",
            "status": "closed_selected_region_direction_layer",
            "is_scope": [
                "selected-region",
                "geometry-qualified",
                "active-null-replicated",
                "true Hessian direction alignment",
                "diagnostic-only",
                "non-semantic",
            ],
            "not_scope": [
                "global true L1",
                "L2 curvature classing",
                "basin/ridge/saddle semantics",
                "leakage proof",
                "transit proof",
                "persistent experience-like flux-curvature use",
                "subjective experience",
                "agency",
                "formal spark",
                "formal collapse",
                "semantic transfer",
                "PyGRC-equivalent event semantics",
            ],
        },
        "emission_gates": [
            "Step-21 geometry qualification passed for the selected target region",
            "Step-22 local-null true-L1 direction feasibility passed for the selected target region",
            "Step-24 active-null replication passed or reduced-but-still-feasible",
            "Step-25 report contract contains the L1r optional layer",
            "Step-26 example report validates with exactly one selected L1r region",
            "region id is selected and qualified",
            "source stratum and envelope are recorded",
            "active-null provenance is recorded",
            "claim_scope is selected_region_direction_only",
            "global L1_principal_curvature remains unavailable",
            "L2_curvature_classes remains unavailable",
        ],
        "allowed_language": [
            "selected-region L1r direction readback",
            "geometry-qualified regional true-Hessian-direction feasibility",
            "active-null-replicated regional flux-Hessian alignment",
            "diagnostic evidence that flux aligns with certified Hessian direction in selected regions",
        ],
        "blocked_language": [
            "global true L1 is established",
            "L1r proves curvature classes",
            "basin-like, ridge-like, or saddle-like semantics from L1r",
            "L1r proves leakage or transit",
            "L1r proves experience, agency, spark, collapse, transfer, or PyGRC-equivalent events",
            "persistent experience-like use from L1r without a separate persistence/L3 gate",
        ],
        "verdict": {
            "status": "L1r_selected_region_true_hessian_direction_closed",
            "interpretation": (
                "L1r is now closed as a selected-region, geometry-qualified, active-null-replicated, "
                "diagnostic-only true-Hessian-direction layer. No L2 or semantic curvature-class language is "
                "backfilled into L1r."
            ),
        },
        "next_step": {
            "recommended_step": "Step 29 - L2 Neutral Curvature-Class Feasibility on L1r Regions",
            "rationale": (
                "Only after L1r closeout should P28 attempt L2. The next attempt must be restricted to "
                "L1r-qualified regions and must start with neutral Hessian-shape labels rather than semantic "
                "basin/ridge/saddle names."
            ),
            "neutral_l2_labels": [
                "positive_definite",
                "negative_definite",
                "indefinite",
                "flat_or_weak",
                "ill_conditioned",
            ],
        },
    }

    out_root.mkdir(parents=True, exist_ok=True)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step27_l1r_closeout.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = build(
        step21_summary=Path(args.step21_summary),
        step22_summary=Path(args.step22_summary),
        step24_summary=Path(args.step24_summary),
        step25_summary=Path(args.step25_summary),
        step26_summary=Path(args.step26_summary),
        out_root=Path(args.out_root),
        summary_path=Path(args.summary),
    )
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
