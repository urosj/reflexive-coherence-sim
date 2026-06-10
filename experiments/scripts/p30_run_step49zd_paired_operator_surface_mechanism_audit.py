#!/usr/bin/env python3
"""P30 Step 49ZD: paired operator-surface mechanism audit."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402


SOURCE_49ZC_ROOT = ROOT / "outputs/p30/step49zc-dual-boundary-complementarity-classifier-v1"
SOURCE_49ZC_SUMMARY = SOURCE_49ZC_ROOT / "p30_step49zc_dual_boundary_complementarity_classifier_summary.json"
SOURCE_49ZC_ROWS = SOURCE_49ZC_ROOT / "p30_step49zc_dual_boundary_complementarity_classifier_classified_rows.jsonl"
SOURCE_49Y_ROOT = ROOT / "outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1"
SOURCE_49Y_NO_FEEDBACK_MANIFEST = SOURCE_49Y_ROOT / "no_feedback_execute/p30_step49y_no_feedback_execute_manifest.json"
SOURCE_49Y_FEEDBACK_MANIFEST = SOURCE_49Y_ROOT / "feedback_execute/p30_step49y_feedback_execute_manifest.json"
SOURCE_49Y_FEEDBACK_SUMMARY = SOURCE_49Y_ROOT / "feedback_execute/p30_step49y_feedback_execute_summary.json"
SOURCE_LADDER = SOURCE_49ZC_ROOT / "p30_step49zc_classification_ladder_v47.json"
SIM_V22 = ROOT / "simulations/active/simulation-v22-cuda.py"

OUT_ROOT = ROOT / "outputs/p30/step49zd-paired-operator-surface-mechanism-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zd_paired_operator_surface_mechanism_audit_summary_v1.json"


INTRO = """\
Step 49ZD follows directly from 49ZC.

49ZC classified a complementary dual-boundary reinterpretation:

  checkpoint scalar C pair proxy
  -> staged C-restart early polarity without pair-readable relation

  no-feedback endpoint pair proxy
  -> split-feedback single-bipolar scar

The next question is not which boundary to choose. It is what v22 mechanism
makes these two observations compatible.

49ZD audits the paired operator surfaces together:

  C-restart/readback surface:
    What state is actually restored when a candidate-time checkpoint is used as
    a staged generation-2 init?

  split-feedback surface:
    What object does the existing split-feedback coupling actually act on?

This is classification-only. It reads existing 49Y/49ZC artifacts and the
v22 implementation. It does not run CUDA and does not modify
simulation-v22-cuda.py.
"""


CLASSES = [
    {
        "class_id": "step49zd_paired_operator_surface_mechanism_audit",
        "definition": "Audits C-restart/readback and split-feedback mechanisms as paired v22 operator surfaces.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZD",
    },
    {
        "class_id": "step49zd_c_initialized_scalar_only_restart_recomputes_operator_state",
        "definition": "Staged restart restores scalar C only and recomputes flux/operator state rather than restoring source delta-J identity.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZD",
    },
    {
        "class_id": "step49zd_global_hashed_flux_coefficient_feedback_not_scalar_pair_targeted",
        "definition": "Existing split feedback attenuates J with a policy/digest-derived coefficient map rather than targeting the scalar C pair object.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZD",
    },
    {
        "class_id": "step49zd_operator_surface_mismatch_explains_dual_reinterpretation",
        "definition": "The observed pair-like proxies are reinterpreted because restart and feedback operate on different representations.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZD",
    },
    {
        "class_id": "step49zd_no_recurrent_polarity_generation_claim",
        "definition": "49ZD is an implementation/telemetry mechanism audit and does not promote recurrence or identity.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZD",
    },
]


PATTERNS = {
    "compiled_field_loader": "load_compiled_init_field(",
    "metric_reinitialized_flat": "g_xx = torch.ones_like(C)",
    "structured_mass_from_c0": "structured_C0 = torch.clamp(C - coherence_bg_floor",
    "feedback_map_builder": "def _build_split_feedback_maps(",
    "feedback_coeff_neck": "coeff = torch.clamp(1.0 - beta * neck_overlap",
    "feedback_jx_multiplier": "Jx = Jx * coeff_map_t",
    "feedback_jy_multiplier": "Jy = Jy * coeff_map_t",
    "feedback_digest_seed": "seed_digest=(coefficient_map_digest or owner_mask_digest",
    "coefficient_map_basis": "coefficient_map_basis = {",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZD paired operator-surface mechanism audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49zc-summary", type=Path, default=SOURCE_49ZC_SUMMARY)
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--source-49y-no-feedback-manifest", type=Path, default=SOURCE_49Y_NO_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49y-feedback-manifest", type=Path, default=SOURCE_49Y_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49y-feedback-summary", type=Path, default=SOURCE_49Y_FEEDBACK_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--sim-v22", type=Path, default=SIM_V22)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zd_paired_operator_surface_mechanism_audit")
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


def _load_json(path: Path | str) -> Any:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path | str, payload: Any) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path | str, rows: list[dict[str, Any]]) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")


def _find_pattern_lines(path: Path, patterns: dict[str, str]) -> dict[str, Any]:
    lines = path.read_text(encoding="utf-8").splitlines()
    evidence: dict[str, Any] = {}
    for key, pattern in patterns.items():
        hits = []
        for idx, line in enumerate(lines, start=1):
            if pattern in line:
                hits.append({"line": idx, "text": line.strip()[:240]})
        evidence[key] = {
            "pattern": pattern,
            "present": bool(hits),
            "hits": hits[:8],
            "hit_count": len(hits),
        }
    return evidence


def _command_flag_count(manifest: dict[str, Any], flag: str, value: str | None = None) -> int:
    count = 0
    for row in manifest.get("runs", []):
        cmd = [str(x) for x in row.get("command", [])]
        if flag not in cmd:
            continue
        if value is None:
            count += 1
            continue
        idx = cmd.index(flag)
        if idx + 1 < len(cmd) and cmd[idx + 1] == value:
            count += 1
    return count


def _command_values(manifest: dict[str, Any], flag: str) -> list[str]:
    values = []
    for row in manifest.get("runs", []):
        cmd = [str(x) for x in row.get("command", [])]
        if flag not in cmd:
            continue
        idx = cmd.index(flag)
        if idx + 1 < len(cmd):
            values.append(str(cmd[idx + 1]))
    return values


def _hook_digest_audit(feedback_manifest: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for run in feedback_manifest.get("runs", []):
        hook_path = _repo(str(run.get("hook_stream") or ""))
        coefficient_digests = []
        owner_digests = []
        footprint_digests = []
        active_steps = []
        coeff_mean_values = []
        coeff_min_values = []
        coeff_max_values = []
        if hook_path.exists():
            for line in hook_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                record = json.loads(line)
                if record.get("stage") != "post_core_pre_closure":
                    continue
                step = int(record.get("step") or 0)
                coeff = str(record.get("appendix_c_split_feedback_coefficient_map_digest") or "")
                owner = str(record.get("appendix_c_split_feedback_owner_mask_digest") or "")
                footprint = str(record.get("appendix_c_split_feedback_daughter_footprint_digest") or "")
                if coeff:
                    coefficient_digests.append(coeff)
                if owner:
                    owner_digests.append(owner)
                if footprint:
                    footprint_digests.append(footprint)
                if bool(record.get("appendix_c_split_feedback_core_coupling_applied")):
                    active_steps.append(step)
                coeff_mean_values.append(float(record.get("appendix_c_split_feedback_core_coefficient_mean") or 1.0))
                coeff_min_values.append(float(record.get("appendix_c_split_feedback_core_coefficient_min") or 1.0))
                coeff_max_values.append(float(record.get("appendix_c_split_feedback_core_coefficient_max") or 1.0))
        rows.append(
            {
                "row_id": run.get("row_id"),
                "source_prepare_row_id": run.get("source_prepare_row_id"),
                "row_role": run.get("row_role"),
                "seed": run.get("seed"),
                "hook_stream": _rel(hook_path),
                "coefficient_map_digest_unique": sorted(set(coefficient_digests)),
                "owner_mask_digest_unique": sorted(set(owner_digests)),
                "daughter_footprint_digest_unique": sorted(set(footprint_digests)),
                "active_step_count": len(active_steps),
                "active_step_min": min(active_steps) if active_steps else None,
                "active_step_max": max(active_steps) if active_steps else None,
                "coefficient_mean_min": min(coeff_mean_values) if coeff_mean_values else None,
                "coefficient_mean_max": max(coeff_mean_values) if coeff_mean_values else None,
                "coefficient_min_min": min(coeff_min_values) if coeff_min_values else None,
                "coefficient_max_max": max(coeff_max_values) if coeff_max_values else None,
            }
        )
    all_coeff = sorted({digest for row in rows for digest in row["coefficient_map_digest_unique"]})
    all_owner = sorted({digest for row in rows for digest in row["owner_mask_digest_unique"]})
    all_footprint = sorted({digest for row in rows for digest in row["daughter_footprint_digest_unique"]})
    return {
        "row_count": len(rows),
        "rows": rows,
        "unique_coefficient_map_digest_count": len(all_coeff),
        "unique_owner_mask_digest_count": len(all_owner),
        "unique_daughter_footprint_digest_count": len(all_footprint),
        "unique_coefficient_map_digests": all_coeff,
        "unique_owner_mask_digests": all_owner,
        "unique_daughter_footprint_digests": all_footprint,
    }


def _classify_rows(
    rows_49zc: list[dict[str, Any]],
    digest_audit: dict[str, Any],
) -> list[dict[str, Any]]:
    digest_by_prepare = {
        str(row["source_prepare_row_id"]): row for row in digest_audit.get("rows", [])
    }
    out = []
    for row in rows_49zc:
        digest_row = digest_by_prepare.get(str(row.get("candidate_id")), {})
        source_pair = bool(row.get("source_pair_relation_observed"))
        scalar_pair = bool(row.get("checkpoint_scalar_pair_proxy"))
        c_restart_pair = bool(row.get("c_restart_pair_relation_readable_proxy"))
        endpoint_pair = bool(row.get("no_feedback_endpoint_pair_proxy"))
        split_single = bool(row.get("split_feedback_single_bipolar_observed"))
        if source_pair and scalar_pair and not c_restart_pair and endpoint_pair and split_single:
            cls = "source_pair_proxy_reinterpreted_by_scalar_restart_and_flux_feedback_surfaces"
        elif (not source_pair) and (not scalar_pair) and endpoint_pair and not split_single:
            cls = "control_vector_proxy_non_specific_under_same_feedback_surface"
        else:
            cls = "mixed_operator_surface_case"
        out.append(
            {
                "candidate_id": row.get("candidate_id"),
                "selection_role": row.get("selection_role"),
                "source_pair_relation_observed": source_pair,
                "checkpoint_scalar_pair_proxy": scalar_pair,
                "c_restart_readable_early_polarity": bool(row.get("c_restart_readable_early_polarity")),
                "c_restart_pair_relation_readable_proxy": c_restart_pair,
                "no_feedback_endpoint_pair_proxy": endpoint_pair,
                "split_feedback_single_bipolar_observed": split_single,
                "split_feedback_pair_relation_observed": bool(row.get("split_feedback_pair_relation_observed")),
                "operator_surface_class": cls,
                "feedback_coefficient_map_digest_unique": digest_row.get("coefficient_map_digest_unique") or [],
                "feedback_owner_mask_digest_unique": digest_row.get("owner_mask_digest_unique") or [],
                "feedback_daughter_footprint_digest_unique": digest_row.get("daughter_footprint_digest_unique") or [],
                "feedback_active_step_count": digest_row.get("active_step_count"),
                "feedback_coefficient_mean_min": digest_row.get("coefficient_mean_min"),
                "feedback_coefficient_mean_max": digest_row.get("coefficient_mean_max"),
                "feedback_coefficient_min_min": digest_row.get("coefficient_min_min"),
                "feedback_coefficient_max_max": digest_row.get("coefficient_max_max"),
            }
        )
    return out


def _post_result_classification(
    *,
    rows: list[dict[str, Any]],
    c_restart_command_audit: dict[str, Any],
    source_evidence: dict[str, Any],
    digest_audit: dict[str, Any],
) -> dict[str, Any]:
    source_rows = [row for row in rows if bool(row["source_pair_relation_observed"])]
    control_rows = [row for row in rows if not bool(row["source_pair_relation_observed"])]
    c_scalar_only = (
        c_restart_command_audit["row_count"] > 0
        and c_restart_command_audit["init_mode_field_count"] == c_restart_command_audit["row_count"]
        and c_restart_command_audit["init_field_key_c0_count"] == c_restart_command_audit["row_count"]
        and c_restart_command_audit["init_flux_hints_off_count"] == c_restart_command_audit["row_count"]
        and bool(source_evidence["compiled_field_loader"]["present"])
        and bool(source_evidence["metric_reinitialized_flat"]["present"])
    )
    feedback_flux_coeff = (
        bool(source_evidence["feedback_map_builder"]["present"])
        and bool(source_evidence["feedback_coeff_neck"]["present"])
        and bool(source_evidence["feedback_jx_multiplier"]["present"])
        and bool(source_evidence["feedback_jy_multiplier"]["present"])
    )
    coeff_digest_shared = int(digest_audit["unique_coefficient_map_digest_count"]) == 1
    owner_or_footprint_varies = (
        int(digest_audit["unique_owner_mask_digest_count"]) > 1
        or int(digest_audit["unique_daughter_footprint_digest_count"]) > 1
    )
    source_reinterpreted = sum(
        1 for row in source_rows
        if row["operator_surface_class"]
        == "source_pair_proxy_reinterpreted_by_scalar_restart_and_flux_feedback_surfaces"
    )
    controls_non_specific = sum(
        1 for row in control_rows
        if row["operator_surface_class"] == "control_vector_proxy_non_specific_under_same_feedback_surface"
    )
    return {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "c_restart_channel": {
            "class": (
                "c_initialized_scalar_only_restart_recomputes_operator_state"
                if c_scalar_only
                else "c_restart_channel_mixed_or_unclassified"
            ),
            "all_rows_use_init_mode_field": c_restart_command_audit["init_mode_field_count"],
            "all_rows_use_init_field_key_c0": c_restart_command_audit["init_field_key_c0_count"],
            "all_rows_use_init_flux_hints_off": c_restart_command_audit["init_flux_hints_off_count"],
            "row_count": c_restart_command_audit["row_count"],
        },
        "split_feedback_channel": {
            "class": (
                "global_hashed_flux_coefficient_feedback_not_scalar_pair_targeted"
                if feedback_flux_coeff and coeff_digest_shared
                else "split_feedback_channel_mixed_or_unclassified"
            ),
            "feedback_flux_coefficients_present": feedback_flux_coeff,
            "unique_coefficient_map_digest_count": digest_audit["unique_coefficient_map_digest_count"],
            "unique_owner_mask_digest_count": digest_audit["unique_owner_mask_digest_count"],
            "unique_daughter_footprint_digest_count": digest_audit["unique_daughter_footprint_digest_count"],
            "coefficient_digest_shared": coeff_digest_shared,
            "owner_or_footprint_digest_varies": owner_or_footprint_varies,
        },
        "paired_operator_surface": {
            "class": (
                "operator_surface_mismatch_explains_dual_boundary_reinterpretation"
                if c_scalar_only and feedback_flux_coeff and source_reinterpreted == len(source_rows)
                else "paired_operator_surface_mixed"
            ),
            "source_pair_rows": len(source_rows),
            "source_reinterpreted_rows": source_reinterpreted,
            "control_rows": len(control_rows),
            "control_vector_proxy_non_specific_rows": controls_non_specific,
        },
        "claim_boundary": {
            "class": "mechanism_audit_not_recurrent_polarity_generation",
            "native_recurrent_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
            "v22_modified": False,
        },
    }


def _build_ladder(source_ladder: dict[str, Any]) -> dict[str, Any]:
    out = dict(source_ladder)
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZDOperatorSurfaceMechanismLadderV48"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zd_paired_operator_surface_mechanism_audit"
    out["classes"] = classes
    out["step49zd_ladder"] = [
        "dual_boundary_reinterpretation_observed",
        "c_initialized_scalar_only_restart",
        "operator_state_recomputed_after_restart",
        "global_hashed_flux_coefficient_feedback",
        "scalar_pair_object_not_targeted_by_existing_feedback",
        "future_pair-coupled_readback_feedback_instrument",
    ]
    return out


def _make_summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    sim_path = _repo(args.sim_v22)
    source_evidence = _find_pattern_lines(sim_path, PATTERNS)
    no_feedback_manifest = _load_json(args.source_49y_no_feedback_manifest)
    feedback_manifest = _load_json(args.source_49y_feedback_manifest)
    feedback_summary = _load_json(args.source_49y_feedback_summary)
    source_49zc = _load_json(args.source_49zc_summary)
    rows_49zc = _load_jsonl(args.source_49zc_rows)
    digest_audit = _hook_digest_audit(feedback_manifest)
    classified_rows = _classify_rows(rows_49zc, digest_audit)
    command_audit = {
        "row_count": len(no_feedback_manifest.get("runs", [])),
        "init_mode_field_count": _command_flag_count(no_feedback_manifest, "--init-mode", "field"),
        "init_field_key_c0_count": _command_flag_count(no_feedback_manifest, "--init-field-key", "C0"),
        "init_flux_hints_off_count": _command_flag_count(no_feedback_manifest, "--init-flux-hints", "off"),
        "init_fields": sorted(set(_command_values(no_feedback_manifest, "--init-field"))),
        "init_field_keys": sorted(set(_command_values(no_feedback_manifest, "--init-field-key"))),
        "init_flux_hints_values": sorted(set(_command_values(no_feedback_manifest, "--init-flux-hints"))),
    }
    post = _post_result_classification(
        rows=classified_rows,
        c_restart_command_audit=command_audit,
        source_evidence=source_evidence,
        digest_audit=digest_audit,
    )
    paired_class = post["paired_operator_surface"]["class"]
    c_class = post["c_restart_channel"]["class"]
    f_class = post["split_feedback_channel"]["class"]
    verdict = f"step49zd_{paired_class}_{c_class}_and_{f_class}_non_promoting"
    source_rows = int(post["paired_operator_surface"]["source_pair_rows"])
    interpretation = (
        "49ZD explains why the two 49ZC observations are compatible. "
        "The staged C-restart channel is scalar-C initialized: the 49Y execute commands restore C0, turn flux hints off, "
        "and v22 initializes the metric/operator path again from that scalar C field. "
        f"{command_audit['init_field_key_c0_count']} / {command_audit['row_count']} no-feedback execute rows use --init-field-key C0. "
        "So the checkpoint can contain a scalar pair proxy without restoring the source delta-J pair relation as an operational object. "
        "The split-feedback channel then acts on a different representation: v22 builds a bounded coefficient map and multiplies Jx/Jy by it. "
        f"The 49Y feedback hooks show {digest_audit['unique_coefficient_map_digest_count']} unique coefficient-map digest(s) across "
        f"{digest_audit['row_count']} rows, while owner/footprint digests can vary by row. "
        "That makes the existing split-feedback layer a global hashed flux-coefficient coupling, not a scalar-pair-targeted coupling. "
        f"All {source_rows} source rows therefore fit the same mechanism class: scalar pair proxy survives checkpoint storage, "
        "is re-read as early polarity at C restart, and becomes scar resolution under the current feedback coupling rather than "
        "pair preservation or multiplication."
    )
    summary = {
        "schema_name": "P30Step49ZDOperatorSurfaceMechanismAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "classification_only_paired_operator_surface_mechanism_audit",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "source_steps": ["49Y", "49ZC"],
            "sim_v22": _rel(sim_path),
        },
        "sources": {
            "source_49zc_summary": _rel(args.source_49zc_summary),
            "source_49zc_rows": _rel(args.source_49zc_rows),
            "source_49y_no_feedback_manifest": _rel(args.source_49y_no_feedback_manifest),
            "source_49y_feedback_manifest": _rel(args.source_49y_feedback_manifest),
            "source_49y_feedback_summary": _rel(args.source_49y_feedback_summary),
        },
        "source_49zc_verdict": source_49zc.get("verdict"),
        "source_49y_feedback_verdict": feedback_summary.get("verdict"),
        "implementation_evidence": {
            "sim_v22_pattern_evidence": source_evidence,
            "c_restart_command_audit": command_audit,
            "feedback_hook_digest_audit": {
                key: value for key, value in digest_audit.items() if key != "rows"
            },
        },
        "aggregate": {
            "row_count": len(classified_rows),
            "operator_surface_class_counts": dict(
                sorted(Counter(str(row["operator_surface_class"]) for row in classified_rows).items())
            ),
            "source_pair_rows": post["paired_operator_surface"]["source_pair_rows"],
            "control_rows": post["paired_operator_surface"]["control_rows"],
            "feedback_digest_rows": digest_audit["row_count"],
            "unique_coefficient_map_digest_count": digest_audit["unique_coefficient_map_digest_count"],
            "unique_owner_mask_digest_count": digest_audit["unique_owner_mask_digest_count"],
            "unique_daughter_footprint_digest_count": digest_audit["unique_daughter_footprint_digest_count"],
        },
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "paired_operator_surface_class": paired_class,
            "c_restart_channel_class": c_class,
            "split_feedback_channel_class": f_class,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; classification-only implementation and telemetry mechanism audit. "
                "No CUDA, no v22 modification, no native recurrent execution, no recurrent polarity generation, "
                "no identity, abundance, basin, learning, collapse, or reproduction claim is promoted."
            ),
            "paper_30_extension_only": True,
            "classification_only": True,
            "simulator_v22_unchanged": True,
            "no_native_recurrent_execute_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_basin_object": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "If staying inside unchanged v22, the next executable probe should vary only existing feedback/readback knobs "
            "(for example feedback beta or activation timing) and classify whether scar resolution changes; it cannot make "
            "feedback target the scalar pair object. If the goal is scalar-pair-preserving feedback, that is a new explicit "
            "coupling layer, not a parameter setting of current v22."
        ),
    }
    return summary, _build_ladder(_load_json(args.source_ladder)), classified_rows


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P30 Step 49ZD - Paired Operator-Surface Mechanism Audit",
        "",
        "## Intro",
        "",
        "```text",
        summary["intro"].strip(),
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Aggregate",
        "",
        "```json",
        json.dumps(summary["aggregate"], indent=2, sort_keys=True),
        "```",
        "",
        "## Post-Result Classification",
        "",
        "```json",
        json.dumps(summary["post_result_classification"], indent=2, sort_keys=True),
        "```",
        "",
        "## Interpretation",
        "",
        "```text",
        summary["classification"]["result_interpretation"],
        "```",
        "",
        "## Boundary",
        "",
        "```text",
        summary["claim_boundary"]["summary"],
        "```",
        "",
        "## Next",
        "",
        "```text",
        summary["next_recommended_step"],
        "```",
    ]
    return "\n".join(lines) + "\n"


def _update_manifest(summary: dict[str, Any]) -> None:
    manifest_path = ROOT / "outputs/p30/cross-paper-rc-property-audit-v1/manifest.json"
    if not manifest_path.exists():
        return
    manifest = _load_json(manifest_path)
    manifest["date"] = "2026-05-26"
    manifest["latest_p30_extension_step"] = "49ZD"
    manifest["latest_p30_extension_result"] = {
        "step": "49ZD",
        "name": "Paired Operator-Surface Mechanism Audit",
        "runner": "experiments/scripts/p30_run_step49zd_paired_operator_surface_mechanism_audit.py",
        "output_root": "outputs/p30/step49zd-paired-operator-surface-mechanism-audit-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "classification_only": True,
        },
        "classification": summary["post_result_classification"],
        "interpretation": summary["classification"]["result_interpretation"],
        "claim_boundary": summary["claim_boundary"],
    }
    manifest["next_recommended_executable_step"] = summary["next_recommended_step"]
    manifest["next_recommended_executable_output_root"] = "to_be_defined_after_step49zd"
    manifest["next_recommended_experiment_shape"] = (
        "unchanged-v22 feedback/readback knob audit or explicit scalar-pair feedback design"
    )
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, ladder, classified_rows = _make_summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49zd_classification_ladder_v48.json", ladder)
    _write_jsonl(out_root / f"{args.artifact_stem}_classified_rows.jsonl", classified_rows)
    (out_root / f"{args.artifact_stem}_summary.md").write_text(_summary_md(summary), encoding="utf-8")
    _update_manifest(summary)
    print(
        json.dumps(
            {
                "verdict": summary["verdict"],
                "post_result_classification": summary["post_result_classification"],
                "out_root": _rel(out_root),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
