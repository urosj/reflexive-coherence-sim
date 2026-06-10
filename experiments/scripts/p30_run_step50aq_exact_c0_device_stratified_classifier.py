#!/usr/bin/env python3
"""P30 Step 50AQ: classify exact-C0 repeatability by GPU/device stratum."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50aq-exact-c0-device-stratified-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50aq_exact_c0_device_stratified_classifier_summary_v1.json"
SOURCE_50AP_SUMMARY = (
    ROOT
    / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
    / "p30_step50ap_exact_c0_repeatability_audit_summary.json"
)
SOURCE_50AP_MANIFEST = (
    ROOT
    / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
    / "p30_step50ap_exact_c0_repeatability_audit_manifest.json"
)
SOURCE_50AP_ROWS = (
    ROOT
    / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
    / "p30_step50ap_exact_c0_repeatability_audit_classified_rows.jsonl"
)


INTRO = """\
Step 50AQ classifies the 50AP exact-C0 repeatability audit.

50AP was intended to answer whether the lower-anchor near surface is durable
under exact C0 and seed replay. All four rows used the same init-field SHA256
and the same seed. The result split into two identical pairs: two rows
reproduced the selector-pool / strict-selector / numeric-near branch, and two
rows did not. The simulation logs show that the reproducing pair ran on RTX
5060 Ti devices, while the non-reproducing pair ran on RTX 3060 devices.

50AQ performs no CUDA. It classifies this as device-stratified exact-C0
repeatability, not as a geometry result. The next step must control device
stratum before any further naturalization or coupling claim is made from this
near surface.
"""


CLASSES = [
    {
        "class_id": "exact_c0_device_stratified_repeatability_classifier",
        "definition": "Classifies exact-C0 repeatability by GPU/device stratum after 50AP.",
        "introduced_by": "P30 Step 50AQ",
        "promotion_allowed": False,
    },
    {
        "class_id": "device_stratified_exact_c0_near_surface",
        "definition": "The same C0 and seed express the near selector surface on one GPU model stratum but not another.",
        "introduced_by": "P30 Step 50AQ",
        "promotion_allowed": False,
    },
    {
        "class_id": "runtime_stratum_precedes_geometry_continuation",
        "definition": "Before more geometry or coupling tests, the runtime/device stratum must be controlled or audited.",
        "introduced_by": "P30 Step 50AQ",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50AP exact-C0 repeatability by device stratum.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50ap-summary", type=Path, default=SOURCE_50AP_SUMMARY)
    parser.add_argument("--source-50ap-manifest", type=Path, default=SOURCE_50AP_MANIFEST)
    parser.add_argument("--source-50ap-rows", type=Path, default=SOURCE_50AP_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50aq_exact_c0_device_stratified_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _read_gpu_model(run_row: dict[str, Any]) -> str:
    row_id = str(run_row.get("row_id"))
    log_path = ROOT / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1/prepare_search" / row_id / "simulation.log"
    if not log_path.exists():
        return "unknown"
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("GPU:"):
            return line.split(":", 1)[1].strip()
    return "unknown"


def _load_id_from_run(row_id: str) -> str:
    prefix = "50ap_prepare_"
    suffix = "_seed2741"
    value = row_id
    if value.startswith(prefix):
        value = value[len(prefix) :]
    if value.endswith(suffix):
        value = value[: -len(suffix)]
    return value


def _classify(
    source_summary: dict[str, Any],
    manifest: dict[str, Any],
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    runs = manifest.get("prepare_runs") or []
    setup_variants = manifest.get("prepare_setup", {}).get("variants") or []
    init_hashes = sorted({str(item.get("init_field_sha256")) for item in setup_variants if item.get("init_field_sha256")})
    load_to_gpu: dict[str, str] = {}
    run_rows = []
    for run in runs:
        load_id = _load_id_from_run(str(run.get("row_id")))
        gpu_model = _read_gpu_model(run)
        load_to_gpu[load_id] = gpu_model
        run_rows.append(
            {
                "row_id": run.get("row_id"),
                "load_id": load_id,
                "gpu_model": gpu_model,
                "status": run.get("status"),
            }
        )

    by_gpu: dict[str, dict[str, Any]] = {}
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[load_to_gpu.get(str(row.get("load_id")), "unknown")].append(row)
    for gpu_model, items in sorted(grouped.items()):
        loads = sorted({str(row.get("load_id")) for row in items})
        selector_pool = [row for row in items if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
        strict = [row for row in items if bool(row.get("selector_competent"))]
        high_focus = [row for row in items if bool(row.get("high_field_focus"))]
        numeric_near = [
            row
            for row in items
            if str(row.get("phase_band")) == "mature_or_late"
            and str(row.get("role")) == "source"
            and _finite(row.get("selector_score")) >= 0.18713400950898618
            and _finite(row.get("field_focus_score")) >= 0.80 * 2.779744525090411
        ]
        by_gpu[gpu_model] = {
            "gpu_model": gpu_model,
            "load_ids": loads,
            "row_count": len(items),
            "selector_pool_rows": len(selector_pool),
            "strict_selector_rows": len(strict),
            "numeric_near_rows": len(numeric_near),
            "high_focus_rows": len(high_focus),
            "best_focus_score": max((_finite(row.get("field_focus_score")) for row in items), default=0.0),
            "best_selector_score": max((_finite(row.get("selector_score")) for row in items), default=0.0),
            "branch_class": (
                "near_selector_branch_reproduced"
                if numeric_near and strict
                else "near_selector_branch_absent"
            ),
        }

    branch_classes = Counter(str(item["branch_class"]) for item in by_gpu.values())
    if len(branch_classes) > 1:
        verdict = "step50aq_exact_c0_device_stratified_repeatability_split_non_promoting"
        overall = "device_stratified_exact_c0_near_surface"
        next_step = "step50ar_device_stratified_exact_c0_repeatability_audit_defined_not_run"
    elif branch_classes.get("near_selector_branch_reproduced"):
        verdict = "step50aq_exact_c0_near_surface_repeats_across_observed_devices_non_promoting"
        overall = "exact_c0_near_surface_repeats_in_observed_strata"
        next_step = "specificity_or_coupling_still_deferred_until_controls"
    else:
        verdict = "step50aq_exact_c0_near_surface_not_reproduced_non_promoting"
        overall = "exact_c0_near_surface_not_durable"
        next_step = "return_to_naturalization_boundary_without_using_near_surface"

    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "source_50ap_verdict": source_summary.get("verdict"),
        "source_50ap_class": (source_summary.get("post_result_classification") or {}).get("overall_class"),
        "unique_init_field_sha256_count": len(init_hashes),
        "init_field_sha256_values": init_hashes,
        "run_rows": run_rows,
        "gpu_model_summary": by_gpu,
        "branch_class_counts": dict(sorted(branch_classes.items())),
        "classification_boundary": {
            "geometry_claim_deferred": True,
            "native_surface_claim_deferred": True,
            "device_stratum_must_be_controlled": True,
            "no_coupling_until_repeatability_controlled": True,
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AQ - Exact-C0 Device-Stratified Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Unique init-field hashes: {post['unique_init_field_sha256_count']}",
        f"- Branch class counts: `{post['branch_class_counts']}`",
        "",
        "## GPU Strata",
        "",
    ]
    for gpu_model, item in sorted((post.get("gpu_model_summary") or {}).items()):
        lines.extend(
            [
                f"### {gpu_model}",
                "",
                f"- Branch class: `{item['branch_class']}`",
                f"- Loads: `{item['load_ids']}`",
                f"- Selector-pool rows: {item['selector_pool_rows']}",
                f"- Strict-selector rows: {item['strict_selector_rows']}",
                f"- Numeric-near rows: {item['numeric_near_rows']}",
                f"- High-focus rows: {item['high_focus_rows']}",
                "",
            ]
        )
    lines.extend(
        [
            "## Interpretation",
            "",
            summary["interpretation"],
            "",
            "## Next",
            "",
            summary["next_step_definition"],
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_summary = _load_json(args.source_50ap_summary)
    manifest = _load_json(args.source_50ap_manifest)
    rows = _load_jsonl(args.source_50ap_rows)
    post = _classify(source_summary, manifest, rows)
    interpretation = (
        "50AP shows that the lower-anchor near surface is not an ordinary geometry result yet. "
        "The exact same C0 and seed produced the near selector branch on the RTX 5060 Ti stratum "
        "and did not produce it on the RTX 3060 stratum. This does not prove that GPU model is the "
        "only cause, but it makes runtime/device stratum part of the declared regime. Step 50 cannot "
        "use this near surface for coupling or naturalization claims until repeatability is controlled."
    )
    next_step_definition = (
        "Step 50AR should be a CUDA device-stratified exact-C0 repeatability audit, but it is not run now. "
        "It should pin the same exact C0 and seed to each physical GPU/device stratum with multiple repeats, "
        "record GPU model/device identity in the manifest, and classify whether the near selector branch follows "
        "GPU model, physical device, process ordering, or remains unresolved. No geometry change, probe, feedback, "
        "or coupling should be added in 50AR."
    )
    checks = {
        "source_50ap_loaded": source_summary.get("verdict")
        == "step50ap_exact_c0_replicates_near_alignment_without_strict_class_non_promoting",
        "rows_loaded": bool(rows),
        "manifest_loaded": bool(manifest.get("prepare_runs")),
        "single_init_hash": post["unique_init_field_sha256_count"] == 1,
        "device_strata_detected": len(post["gpu_model_summary"]) >= 2,
        "branch_split_detected": len(post["branch_class_counts"]) >= 2,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step50AQExactC0DeviceStratifiedClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50AQ",
        "phase_status": "completed_exact_c0_device_stratified_classifier" if check_pass == len(checks) else "incomplete_exact_c0_device_stratified_classifier",
        "promotion_status": "non_promoting_analysis_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "classes": CLASSES,
        "source_artifacts": {
            "source_50ap_summary": _rel(args.source_50ap_summary),
            "source_50ap_manifest": _rel(args.source_50ap_manifest),
            "source_50ap_rows": _rel(args.source_50ap_rows),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_definition": next_step_definition,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "no_new_geometry": True,
            "no_probe": True,
            "no_feedback": True,
            "coupling_validation_deferred": True,
            "runtime_stratum_control_required": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        _repo(args.summary_config),
        {
            "schema_name": "P30Step50AQExactC0DeviceStratifiedClassifierConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "verdict": summary["verdict"],
            "post_result_classification": post,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "branch_class_counts": post["branch_class_counts"],
                "gpu_model_summary": post["gpu_model_summary"],
                "checks": f"{check_pass}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
