#!/usr/bin/env python3
"""Paper-21 Section-3 direct spark-path constants/threshold inventory."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section3_spark_path_inventory_v1"
POLICY_ID = "v21_section3_spark_path_constant_inventory_v1"


INVENTORY_SPECS: tuple[dict[str, Any], ...] = (
    {
        "id": "spark_proxy_direct_force_scale",
        "classification": "exposed_runtime_parameter",
        "rationale": "Explicit same-step spark proxy forcing control is env-resolved and echoed in run_summary.",
        "tokens": (
            'SPARK_PROXY_DIRECT_FORCE_SCALE = float(',
            'RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE',
            'dV -= SPARK_PROXY_DIRECT_FORCE_SCALE * spark_mask',
            '"spark_proxy_direct_force_scale": float(SPARK_PROXY_DIRECT_FORCE_SCALE),',
        ),
    },
    {
        "id": "spark_softness",
        "classification": "exposed_runtime_parameter",
        "rationale": "Detector softness is CLI-configurable and feeds spark soft score computation.",
        "tokens": (
            'parser.add_argument("--spark-softness"',
            "spark_softness         = ARGS.spark_softness",
            "/ spark_softness)",
            "'spark_softness': spark_softness,",
        ),
    },
    {
        "id": "spark_rel_det_thresh",
        "classification": "frozen_detector_default",
        "rationale": "Hardcoded detector threshold used by intrinsic spark hard/soft detection.",
        "tokens": (
            "spark_rel_det_thresh  = 0.15",
            "rel_det < spark_rel_det_thresh",
            "'spark_rel_det_thresh': spark_rel_det_thresh,",
        ),
    },
    {
        "id": "spark_rel_grad_thresh",
        "classification": "frozen_detector_default",
        "rationale": "Hardcoded detector threshold used by intrinsic spark hard/soft detection.",
        "tokens": (
            "spark_rel_grad_thresh = 0.30",
            "rel_grad > spark_rel_grad_thresh",
            "'spark_rel_grad_thresh': spark_rel_grad_thresh,",
        ),
    },
    {
        "id": "spark_birth_sparks_min",
        "classification": "frozen_detector_default",
        "rationale": "Birth gate threshold for effective spark activity count is hardcoded.",
        "tokens": (
            "spark_birth_sparks_min = 20",
            "effective_sparks_t >= spark_birth_sparks_min",
            "'spark_birth_sparks_min': spark_birth_sparks_min,",
        ),
    },
    {
        "id": "spark_threshold_affine_formula",
        "classification": "exposed_runtime_parameter",
        "rationale": "Closure-local spark activity threshold formula is explicit via runtime coefficients and policy-traced provenance.",
        "tokens": (
            '"--spark-threshold-base",',
            '"--spark-threshold-closure-slope",',
            "spark_threshold_base   = float(ARGS.spark_threshold_base)",
            "spark_threshold_closure_slope = float(ARGS.spark_threshold_closure_slope)",
            "spark_threshold = compute_spark_threshold(",
            '"spark_threshold_policy_id": SPARK_THRESHOLD_FORMULA_POLICY_ID,',
            '"spark_threshold_base": float(spark_threshold_base),',
            '"spark_threshold_closure_slope": float(spark_threshold_closure_slope),',
        ),
    },
    {
        "id": "id_cont_source_scale",
        "classification": "frozen_detector_default",
        "rationale": "Continuous identity source coupling from spark soft field is fixed constant (direct spark-path coupling).",
        "tokens": (
            "id_cont_source_scale  = 0.15",
            "source = id_cont_source_scale * id_birth_amp * spark_soft",
            "'id_cont_source_scale': id_cont_source_scale,",
        ),
    },
    {
        "id": "id_cont_collapse_ref",
        "classification": "diagnostics_only_threshold",
        "rationale": "Reference threshold is used in collapse-score observability only (does not gate spark detection or forcing).",
        "tokens": (
            "id_cont_collapse_ref  = 0.08",
            "ref = max(1e-4, id_cont_collapse_ref * id_birth_amp)",
            "'id_cont_collapse_ref': id_cont_collapse_ref,",
        ),
    },
)

ALLOWED_TOP_LEVEL_SPARK_NUMERIC_ASSIGNMENTS: frozenset[str] = frozenset(
    {"spark_birth_sparks_min", "spark_rel_det_thresh", "spark_rel_grad_thresh"}
)
TOP_LEVEL_SPARK_NUMERIC_ASSIGNMENT_RE = re.compile(
    r"^(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*=\s*[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?\s*(?:#.*)?$"
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _find_line_number(source_text: str, token: str) -> int | None:
    for idx, line in enumerate(source_text.splitlines(), start=1):
        if token in line:
            return idx
    return None


def _top_level_spark_numeric_assignments(source_text: str) -> list[str]:
    out: list[str] = []
    for line in source_text.splitlines():
        if not line or line.startswith((" ", "\t")):
            continue
        match = TOP_LEVEL_SPARK_NUMERIC_ASSIGNMENT_RE.match(line)
        if match is None:
            continue
        name = str(match.group("name"))
        if "spark" in name.lower():
            out.append(name)
    return sorted(set(out))


def build_inventory(*, source_text: str, sim_source_path: str) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    missing: list[str] = []
    class_counts: dict[str, int] = {}

    for spec in INVENTORY_SPECS:
        token_rows: list[dict[str, Any]] = []
        row_missing: list[str] = []
        for token in spec["tokens"]:
            line_no = _find_line_number(source_text, token)
            token_rows.append({"token": token, "line": line_no})
            if line_no is None:
                row_missing.append(token)
        if row_missing:
            missing.extend([f"{spec['id']}::{token}" for token in row_missing])
        classification = str(spec["classification"])
        class_counts[classification] = int(class_counts.get(classification, 0) + 1)
        rows.append(
            {
                "id": str(spec["id"]),
                "classification": classification,
                "rationale": str(spec["rationale"]),
                "evidence_tokens": token_rows,
                "all_tokens_present": len(row_missing) == 0,
                "missing_tokens": row_missing,
            }
        )

    observed_top_level = _top_level_spark_numeric_assignments(source_text)
    unknown_top_level = sorted(set(observed_top_level) - set(ALLOWED_TOP_LEVEL_SPARK_NUMERIC_ASSIGNMENTS))

    hard_checks = {
        "all_inventory_tokens_present_hard_check_pass": len(missing) == 0,
        "all_classifications_nonempty_hard_check_pass": all(
            int(class_counts.get(class_name, 0)) > 0
            for class_name in (
                "exposed_runtime_parameter",
                "frozen_detector_default",
                "diagnostics_only_threshold",
            )
        ),
        "no_unknown_top_level_spark_numeric_assignments_hard_check_pass": len(unknown_top_level) == 0,
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "section3_spark_path_hygiene",
        },
        "sim_source_path": str(sim_source_path),
        "inventory_rows": rows,
        "classification_counts": dict(sorted(class_counts.items())),
        "top_level_spark_numeric_assignments": observed_top_level,
        "unknown_top_level_spark_numeric_assignments": unknown_top_level,
        "hard_checks": hard_checks,
        "future_work_3a": {
            "title": "Spark-Path Parameterization",
            "scope": "implemented_s30",
            "parameterized_formula_current": (
                "spark_threshold = spark_threshold_base - spark_threshold_closure_slope * closure_softness_local"
            ),
            "proposed_parameterization": {
                "spark_threshold_base": 0.5,
                "spark_threshold_closure_slope": 0.35,
            },
            "goal": "Implemented: formula-shaped defaults are explicit and emitted in runtime provenance.",
            "compatibility_guard": (
                "Baseline behavior should remain unchanged when proposed parameters resolve to current defaults."
            ),
        },
        "transition_note": (
            "From S10 onward, compatibility groundwork is no longer the main open risk; "
            "semantic interpretation of spark-path mechanics is."
        ),
    }


def _build_markdown(payload: dict[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    lines = [
        "# Paper-21 Section-3 Spark-Path Constants Inventory",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        f"- transition_note: {payload.get('transition_note')}",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.append("")
    lines.append("## Rows")
    for row in payload.get("inventory_rows") or []:
        lines.append(
            f"- `{row.get('id')}` class=`{row.get('classification')}` tokens_present=`{row.get('all_tokens_present')}`"
        )
    fw = payload.get("future_work_3a") or {}
    lines.extend(
        [
            "",
            "## 3A Status",
            f"- title: `{fw.get('title')}`",
            f"- parameterized_formula_current: `{fw.get('parameterized_formula_current')}`",
            f"- proposed spark_threshold_base: `{(fw.get('proposed_parameterization') or {}).get('spark_threshold_base')}`",
            f"- proposed spark_threshold_closure_slope: `{(fw.get('proposed_parameterization') or {}).get('spark_threshold_closure_slope')}`",
            f"- compatibility_guard: {fw.get('compatibility_guard')}",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Emit Section-3 spark-path constant/threshold inventory.")
    p.add_argument(
        "--sim-source",
        type=Path,
        default=Path("simulations/active/simulation-v21-cuda.py"),
    )
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")

    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    sim_source = _resolve(args.sim_source, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    source_text = sim_source.read_text(encoding="utf-8")
    payload = build_inventory(source_text=source_text, sim_source_path=str(sim_source))
    _write_json(out_dir / "reports" / "v21_section3_spark_path_inventory_v1.json", payload)
    _write_text(
        out_dir / "reports" / "v21_section3_spark_path_inventory_v1.md",
        _build_markdown(payload),
    )
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "out_dir": str(out_dir),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
