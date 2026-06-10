#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
import os


REQUIRED_REPORT_SECTIONS = [
    "#### 0) Run metadata",
    "#### 1) Parameter summary",
    "#### 2) Executive summary (1 screen)",
    "#### 3) Tier A: Counterfactual snapshot results",
    "#### 4) OCR: Term dominance over time",
    "#### 5) FRG: Gain and saturation",
    "#### 6) Tier B: Lagged causal effects (experience accumulation)",
    "#### 7) RLI: Return / loop closure",
    "#### 8) CAI: Attenuation bottleneck",
    "#### 9) ALI: Redundancy / alignment",
    "#### 10) Cross-version fingerprints (when running experiment matrix)",
    "#### 11) Notes / anomalies (auto + manual)",
]

REQUIRED_FIGURE_EXACT = [
    "ocr_term_energy_stack.png",
    "ocr_over_time.png",
    "frg_vs_beta.png",
    "frg_saturation_ratio.png",
    "lce_lag_curves.png",
    "rli_curves.png",
    "ali_over_time.png",
    "ali_hist.png",
]

REQUIRED_FIGURE_GLOBS = [
    "tierA_deltaJ_heatmap_t*.png",
    "tierA_deltaG_heatmap_t*.png",
    "tierA_delta_distributions_t*.png",
    "cai_waterfall_t*.png",
]

REQUIRED_SCORE_FIELDS = [
    "frg_suite",
]

REQUIRED_SUITE_B_FIELDS = [
    "beta_star",
    "beta_delta",
    "beta_triplet",
    "ocr_mask_q",
    "ocr_mask_source",
    "decision_gain_stability",
]

MATRIX_TSV_REQUIRE_FRG_SUITE = {
    "summary.tsv",
    "comparison_metrics.tsv",
    "seed_robustness_rows.tsv",
    "seed_robustness_aggregate.tsv",
}
CANON_FLOAT_SIG_DIGITS = 12
CANON_FLOAT_ZERO_EPS = 1e-15
HOMEOSTAT_SEMANTIC_REQUIRED_KEYS = (
    "homeostat_saturation_invalid_threshold",
    "domain_cap_hit_invalid_threshold",
    "homeostat_saturation_step_policy_id",
    "homeostat_validity_precedence_policy_id",
    "low_bandwidth_policy_id",
    "A_active_policy_id",
)
HOMEOSTAT_THRESHOLD_MANIFEST_REQUIRED_KEYS = (
    "saturation_eps",
    "saturation_invalid_threshold",
    "domain_cap_hit_invalid_threshold",
    "validity_precedence_policy_id",
)


def _validate_scores_contract(
    *,
    scores: dict[str, Any],
    source_name: str,
    require_suite_b: bool = False,
) -> tuple[list[str], list[str]]:
    score_errors: list[str] = []
    score_fields_missing: list[str] = []
    for key in REQUIRED_SCORE_FIELDS:
        if key not in scores:
            score_fields_missing.append(f"{source_name}:{key}")
    frg_suite = scores.get("frg_suite")
    if frg_suite not in {"A", "B"}:
        score_errors.append(f"{source_name}: invalid frg_suite: {frg_suite!r}")
    if require_suite_b and frg_suite != "B":
        score_errors.append(f"{source_name}: expected frg_suite == 'B', got {frg_suite!r}")
    if frg_suite == "B":
        for key in REQUIRED_SUITE_B_FIELDS:
            if key not in scores:
                score_fields_missing.append(f"{source_name}:{key}")
        if scores.get("ocr_mask_source") != "reference":
            score_errors.append(f"{source_name}: Suite B requires ocr_mask_source == 'reference'")
    return score_errors, score_fields_missing


def _canonicalize_jsonish(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _canonicalize_jsonish(v) for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))}
    if isinstance(value, list):
        return [_canonicalize_jsonish(v) for v in value]
    if isinstance(value, tuple):
        return [_canonicalize_jsonish(v) for v in value]
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            return None
        out = float(f"{float(value):.{CANON_FLOAT_SIG_DIGITS}g}")
        if abs(out) < CANON_FLOAT_ZERO_EPS:
            out = 0.0
        return out
    if isinstance(value, (int, str, bool)) or value is None:
        return value
    return str(value)


def _eq_jsonish(a: Any, b: Any) -> bool:
    return _canonicalize_jsonish(a) == _canonicalize_jsonish(b)


def _normalize_identity_path(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    text = os.path.normpath(text.replace("\\", "/"))
    return text.replace("\\", "/")


def _normalize_vortex_hash(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip().lower()
    return text if text else None


def _normalize_rot_params_for_envelope(params: Any) -> Any:
    if not isinstance(params, dict):
        return params
    out = dict(params)
    vortex_hash = _normalize_vortex_hash(out.get("rot_vortex_json_hash"))
    out["rot_vortex_json_hash"] = vortex_hash
    if vortex_hash is not None:
        out["rot_vortex_json_path"] = None
    else:
        out["rot_vortex_json_path"] = _normalize_identity_path(out.get("rot_vortex_json_path"))
    return out


def _normalize_homeostat_params_for_envelope(params: Any) -> Any:
    if not isinstance(params, dict):
        return params
    return _canonicalize_jsonish(params)


def _first_not_none(*values: Any) -> Any:
    for value in values:
        if value is not None:
            return value
    return None


def _safe_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        out = float(value)
    except Exception:
        return None
    if out != out or out in (float("inf"), float("-inf")):
        return None
    return out


def _build_homeostat_semantics_manifest(
    *,
    metadata: dict[str, Any],
    run_summary: dict[str, Any],
    homeostat_params: dict[str, Any] | None,
) -> dict[str, Any]:
    params = homeostat_params if isinstance(homeostat_params, dict) else {}
    metadata_semantics = metadata.get("homeostat_semantics_manifest")
    metadata_semantics_dict = metadata_semantics if isinstance(metadata_semantics, dict) else {}
    threshold_manifest = params.get("homeostat_threshold_manifest")
    if not isinstance(threshold_manifest, dict):
        threshold_manifest = metadata_semantics_dict.get("homeostat_threshold_manifest")
    if not isinstance(threshold_manifest, dict):
        threshold_manifest = {
            "saturation_eps": None,
            "saturation_invalid_threshold": _safe_float(
                _first_not_none(
                    run_summary.get("homeostat_saturation_invalid_threshold"),
                    params.get("homeostat_saturation_invalid_threshold"),
                    metadata_semantics_dict.get("homeostat_saturation_invalid_threshold"),
                )
            ),
            "domain_cap_hit_invalid_threshold": _safe_float(
                _first_not_none(
                    run_summary.get("domain_cap_hit_invalid_threshold"),
                    params.get("domain_cap_hit_invalid_threshold"),
                    metadata_semantics_dict.get("domain_cap_hit_invalid_threshold"),
                )
            ),
            "validity_precedence_policy_id": _first_not_none(
                run_summary.get("homeostat_validity_precedence_policy_id"),
                params.get("homeostat_validity_precedence_policy_id"),
                metadata_semantics_dict.get("homeostat_validity_precedence_policy_id"),
            ),
        }
    low_bandwidth = _first_not_none(
        run_summary.get("low_bandwidth_policy_id"),
        metadata.get("low_bandwidth_policy_id"),
        metadata.get("homeostat_low_bandwidth_policy_id"),
        params.get("low_bandwidth_policy_id"),
        metadata_semantics_dict.get("low_bandwidth_policy_id"),
    )
    manifest = {
        "homeostat_saturation_invalid_threshold": _safe_float(
            _first_not_none(
                run_summary.get("homeostat_saturation_invalid_threshold"),
                params.get("homeostat_saturation_invalid_threshold"),
                metadata_semantics_dict.get("homeostat_saturation_invalid_threshold"),
            )
        ),
        "domain_cap_hit_invalid_threshold": _safe_float(
            _first_not_none(
                run_summary.get("domain_cap_hit_invalid_threshold"),
                params.get("domain_cap_hit_invalid_threshold"),
                metadata_semantics_dict.get("domain_cap_hit_invalid_threshold"),
            )
        ),
        "homeostat_saturation_step_policy_id": _first_not_none(
            run_summary.get("homeostat_saturation_step_policy_id"),
            params.get("homeostat_saturation_step_policy_id"),
            metadata_semantics_dict.get("homeostat_saturation_step_policy_id"),
        ),
        "homeostat_validity_precedence_policy_id": _first_not_none(
            run_summary.get("homeostat_validity_precedence_policy_id"),
            params.get("homeostat_validity_precedence_policy_id"),
            metadata_semantics_dict.get("homeostat_validity_precedence_policy_id"),
        ),
        "low_bandwidth_policy_id": low_bandwidth,
        "A_active_policy_id": _first_not_none(
            run_summary.get("A_active_policy_id"),
            metadata.get("A_active_policy_id"),
            params.get("A_active_policy_id"),
            metadata_semantics_dict.get("A_active_policy_id"),
        ),
        "homeostat_threshold_manifest": threshold_manifest if isinstance(threshold_manifest, dict) else None,
    }
    return _canonicalize_jsonish(manifest)


def _missing_homeostat_semantics_keys(semantics_manifest: Any) -> list[str]:
    if not isinstance(semantics_manifest, dict):
        return ["homeostat_semantics_manifest"]
    missing: list[str] = []
    for key in HOMEOSTAT_SEMANTIC_REQUIRED_KEYS:
        if semantics_manifest.get(key) is None:
            missing.append(key)
    thresholds = semantics_manifest.get("homeostat_threshold_manifest")
    if not isinstance(thresholds, dict):
        missing.append("homeostat_threshold_manifest")
    else:
        for key in HOMEOSTAT_THRESHOLD_MANIFEST_REQUIRED_KEYS:
            if thresholds.get(key) is None:
                missing.append(f"homeostat_threshold_manifest.{key}")
    return sorted(set(missing))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                continue
    return rows


def _extract_rotation_packet(telemetry_path: Path) -> dict[str, Any] | None:
    if not telemetry_path.exists():
        return None
    rows = _read_jsonl(telemetry_path)
    metadata: dict[str, Any] = {}
    run_summary: dict[str, Any] = {}
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            metadata = row
            continue
        if row.get("stage") == "run_summary":
            run_summary = row
    if not metadata:
        return None
    rot_params = metadata.get("rot_params_resolved")
    rot_params_dict = rot_params if isinstance(rot_params, dict) else {}
    return {
        "rotation_mode": metadata.get("rotation_mode"),
        "rotation_source": metadata.get("rotation_source"),
        "psi_builder_source": metadata.get("psi_builder_source"),
        "warmup_steps": metadata.get("warmup_steps"),
        "memory_gamma": metadata.get("memory_gamma"),
        "rot_params_resolved": rot_params if isinstance(rot_params, dict) else None,
        "rot_params_resolved_norm": _normalize_rot_params_for_envelope(rot_params),
        "rot_vortex_json_hash": _normalize_vortex_hash(
            metadata.get("rot_vortex_json_hash") or rot_params_dict.get("rot_vortex_json_hash")
        ),
        "rot_vortex_json_path": _normalize_identity_path(
            metadata.get("rot_vortex_json_path") or rot_params_dict.get("rot_vortex_json_path")
        ),
        "dt_policy": run_summary.get("dt_policy"),
        "rot_outside_domain_l1": run_summary.get("rot_outside_domain_l1_max"),
    }


def _extract_homeostat_packet(telemetry_path: Path) -> dict[str, Any] | None:
    if not telemetry_path.exists():
        return None
    rows = _read_jsonl(telemetry_path)
    metadata: dict[str, Any] = {}
    run_summary: dict[str, Any] = {}
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            metadata = row
            continue
        if row.get("stage") == "run_summary":
            run_summary = row
    if not metadata and not run_summary:
        return None
    homeostat_mode = metadata.get("homeostat_mode")
    homeostat_params = metadata.get("homeostat_params_resolved")
    if homeostat_mode is None and not isinstance(homeostat_params, dict):
        return None
    homeostat_params_dict = homeostat_params if isinstance(homeostat_params, dict) else {}
    semantics_manifest = _build_homeostat_semantics_manifest(
        metadata=metadata,
        run_summary=run_summary,
        homeostat_params=homeostat_params_dict,
    )
    return {
        "homeostat_mode": homeostat_mode if homeostat_mode is not None else run_summary.get("homeostat_mode"),
        "homeostat_source": (
            metadata.get("homeostat_source")
            if metadata.get("homeostat_source") is not None
            else run_summary.get("homeostat_source")
        ),
        "model_class": metadata.get("model_class") if metadata.get("model_class") is not None else run_summary.get("model_class"),
        "homeostat_params_resolved": homeostat_params if isinstance(homeostat_params, dict) else None,
        "homeostat_params_resolved_norm": _normalize_homeostat_params_for_envelope(homeostat_params),
        "homeostat_semantics_manifest": semantics_manifest,
        "homeostat_semantics_missing_keys": _missing_homeostat_semantics_keys(semantics_manifest),
        "homeostat_params_hash": metadata.get("homeostat_params_hash"),
        "dt_policy": run_summary.get("dt_policy"),
        "dt_hash": run_summary.get("dt_hash"),
        "homeostat_config_hash": run_summary.get("homeostat_config_hash"),
        "homeostat_source_scope": (
            run_summary.get("homeostat_source_scope")
            if run_summary.get("homeostat_source_scope") is not None
            else metadata.get("homeostat_source_scope")
        ),
        "homeostat_allow_post_intervention_source": bool(
            run_summary.get("homeostat_allow_post_intervention_source")
            if run_summary.get("homeostat_allow_post_intervention_source") is not None
            else metadata.get("homeostat_allow_post_intervention_source", False)
        ),
        "homeostat_uses_post_intervention_source": bool(
            run_summary.get("homeostat_uses_post_intervention_source")
            if run_summary.get("homeostat_uses_post_intervention_source") is not None
            else metadata.get("homeostat_uses_post_intervention_source", False)
        ),
        "homeostat_source_guard_policy_id": (
            run_summary.get("homeostat_source_guard_policy_id")
            if run_summary.get("homeostat_source_guard_policy_id") is not None
            else metadata.get("homeostat_source_guard_policy_id")
        ),
    }


def _validate_rotation_envelope_from_scores(
    scores: dict[str, Any],
    *,
    mismatch_allowed: bool,
    collect_warnings: list[str] | None = None,
) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []
    artifacts = scores.get("artifacts")
    if not isinstance(artifacts, dict):
        return errors
    branch_paths = {
        "baseline": artifacts.get("baseline_telemetry"),
        "rb": artifacts.get("rb_telemetry"),
        "rb2": artifacts.get("rb2_telemetry"),
    }
    if any(not isinstance(path, str) or not path for path in branch_paths.values()):
        return errors
    branch_packets: dict[str, dict[str, Any]] = {}
    for name, path_str in branch_paths.items():
        packet = _extract_rotation_packet(Path(path_str))
        if packet is None:
            errors.append(f"rotation_envelope_missing:{name}")
            continue
        branch_packets[name] = packet
    if len(branch_packets) != 3:
        return errors

    ref = branch_packets["baseline"]
    for name in ("rb", "rb2"):
        cur = branch_packets[name]
        if cur.get("rotation_mode") != ref.get("rotation_mode"):
            errors.append(f"rotation_mode_mismatch:{name}")
        for key in ("rotation_source", "psi_builder_source", "warmup_steps", "memory_gamma", "dt_policy"):
            if cur.get(key) != ref.get(key):
                errors.append(f"{key}_mismatch:{name}")
        if not _eq_jsonish(cur.get("rot_params_resolved_norm"), ref.get("rot_params_resolved_norm")):
            errors.append(f"rot_params_resolved_mismatch:{name}")

    rot_mode = ref.get("rotation_mode")
    if rot_mode in {"reflexive_J2", "reflexive_J2_memory"}:
        for name, packet in branch_packets.items():
            if packet.get("psi_builder_source") != "J_RC":
                errors.append(f"psi_builder_source_invalid:{name}")

    for name, packet in branch_packets.items():
        outside = packet.get("rot_outside_domain_l1")
        if outside is None:
            continue
        try:
            val = float(outside)
        except Exception:
            continue
        if abs(val) > 1e-12:
            errors.append(f"rot_outside_domain_l1_nonzero:{name}")

    ref_vortex_hash = _normalize_vortex_hash(ref.get("rot_vortex_json_hash"))
    ref_vortex_path = _normalize_identity_path(ref.get("rot_vortex_json_path"))
    for name in ("rb", "rb2"):
        cur = branch_packets[name]
        cur_vortex_hash = _normalize_vortex_hash(cur.get("rot_vortex_json_hash"))
        cur_vortex_path = _normalize_identity_path(cur.get("rot_vortex_json_path"))
        identity_used = any(v is not None for v in (ref_vortex_hash, ref_vortex_path, cur_vortex_hash, cur_vortex_path))
        if not identity_used:
            continue
        if ref_vortex_hash is not None and cur_vortex_hash is not None:
            if cur_vortex_hash != ref_vortex_hash:
                errors.append(f"rot_vortex_json_hash_mismatch:{name}")
            continue
        if cur_vortex_path != ref_vortex_path:
            errors.append(f"rot_vortex_json_path_mismatch:{name}")
        else:
            warnings.append(f"rot_vortex_json_hash_missing_fallback_path:{name}")

    unique_errors = sorted(set(errors))
    unique_warnings = sorted(set(warnings))
    if collect_warnings is not None:
        collect_warnings.extend(unique_warnings)
    if unique_errors and not mismatch_allowed:
        return unique_errors
    return []


def _validate_homeostat_envelope_from_scores(
    scores: dict[str, Any],
    *,
    mismatch_allowed: bool,
    collect_warnings: list[str] | None = None,
) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []
    artifacts = scores.get("artifacts")
    if not isinstance(artifacts, dict):
        return errors
    branch_paths = {
        "baseline": artifacts.get("baseline_telemetry"),
        "rb": artifacts.get("rb_telemetry"),
        "rb2": artifacts.get("rb2_telemetry"),
    }
    if any(not isinstance(path, str) or not path for path in branch_paths.values()):
        return errors
    branch_packets: dict[str, dict[str, Any] | None] = {}
    for name, path_str in branch_paths.items():
        branch_packets[name] = _extract_homeostat_packet(Path(path_str))

    if not any(packet is not None for packet in branch_packets.values()):
        return errors
    if any(packet is None for packet in branch_packets.values()):
        for name, packet in branch_packets.items():
            if packet is None:
                errors.append(f"homeostat_envelope_missing:{name}")
        unique_errors = sorted(set(errors))
        if unique_errors and not mismatch_allowed:
            return unique_errors
        return []

    ref = branch_packets["baseline"] or {}
    for name in ("rb", "rb2"):
        cur = branch_packets[name] or {}
        for key in ("homeostat_mode", "homeostat_source", "model_class", "dt_policy", "dt_hash"):
            if cur.get(key) != ref.get(key):
                errors.append(f"{key}_mismatch:{name}")
        if not _eq_jsonish(cur.get("homeostat_params_resolved_norm"), ref.get("homeostat_params_resolved_norm")):
            errors.append(f"homeostat_params_resolved_mismatch:{name}")
        if not _eq_jsonish(cur.get("homeostat_semantics_manifest"), ref.get("homeostat_semantics_manifest")):
            errors.append(f"homeostat_semantics_manifest_mismatch:{name}")

    for name, packet_obj in branch_packets.items():
        packet = packet_obj or {}
        missing_semantics = packet.get("homeostat_semantics_missing_keys")
        if isinstance(missing_semantics, list):
            for key in missing_semantics:
                errors.append(f"homeostat_semantics_missing:{name}:{key}")

    ref_hash = ref.get("homeostat_config_hash")
    if ref_hash is not None:
        for name in ("rb", "rb2"):
            cur_hash = (branch_packets[name] or {}).get("homeostat_config_hash")
            if cur_hash is not None and cur_hash != ref_hash:
                errors.append(f"homeostat_config_hash_mismatch:{name}")

    for name, packet_obj in branch_packets.items():
        packet = packet_obj or {}
        scope = str(packet.get("homeostat_source_scope") or "")
        uses_post = bool(packet.get("homeostat_uses_post_intervention_source"))
        allow_post = bool(packet.get("homeostat_allow_post_intervention_source"))
        if scope == "rc_only" and uses_post:
            errors.append(f"homeostat_provenance_violation_post_intervention_in_rc_only:{name}")
        if uses_post and not allow_post:
            errors.append(f"homeostat_provenance_violation_post_intervention_not_allowed:{name}")
        if scope == "rc_only" and not allow_post and not packet.get("homeostat_source_guard_policy_id"):
            warnings.append(f"homeostat_provenance_guard_policy_id_missing:{name}")

    unique_errors = sorted(set(errors))
    unique_warnings = sorted(set(warnings))
    if collect_warnings is not None:
        collect_warnings.extend(unique_warnings)
    if unique_errors and not mismatch_allowed:
        return unique_errors
    return []


def _check_run_dir(
    run_dir: Path,
    *,
    rotation_mode_mismatch_allowed: bool,
    homeostat_mode_mismatch_allowed: bool,
) -> dict[str, Any]:
    report_path = run_dir / "report.md"
    scores_path = run_dir / "scores.json"
    figures_dir = run_dir / "figures"

    missing_files: list[str] = []
    if not scores_path.exists():
        missing_files.append("scores.json")
    if not report_path.exists():
        missing_files.append("report.md")
    if not figures_dir.is_dir():
        missing_files.append("figures/")

    missing_sections: list[str] = []
    if report_path.exists():
        report_text = report_path.read_text(encoding="utf-8")
        for section in REQUIRED_REPORT_SECTIONS:
            if section not in report_text:
                missing_sections.append(section)

    missing_figures: list[str] = []
    if figures_dir.is_dir():
        for name in REQUIRED_FIGURE_EXACT:
            if not (figures_dir / name).exists():
                missing_figures.append(name)
        for pattern in REQUIRED_FIGURE_GLOBS:
            if not list(figures_dir.glob(pattern)):
                missing_figures.append(pattern)

    score_errors: list[str] = []
    score_warnings: list[str] = []
    score_fields_missing: list[str] = []
    scores_payload: dict[str, Any] | None = None
    if scores_path.exists():
        try:
            scores = json.loads(scores_path.read_text(encoding="utf-8"))
        except Exception as exc:
            scores = None
            score_errors.append(f"scores.json parse error: {exc}")
        if isinstance(scores, dict):
            scores_payload = scores
            errs, missing = _validate_scores_contract(scores=scores, source_name="scores.json")
            score_errors.extend(errs)
            score_fields_missing.extend(missing)
            rotation_errs = _validate_rotation_envelope_from_scores(
                scores=scores,
                mismatch_allowed=rotation_mode_mismatch_allowed,
                collect_warnings=score_warnings,
            )
            score_errors.extend(rotation_errs)
            if rotation_errs and bool(scores.get("frg_envelope_clean", True)):
                score_errors.append(
                    "scores.json: frg_envelope_clean=true but strict rotation envelope checks failed"
                )
            homeostat_errs = _validate_homeostat_envelope_from_scores(
                scores=scores,
                mismatch_allowed=homeostat_mode_mismatch_allowed,
                collect_warnings=score_warnings,
            )
            score_errors.extend(homeostat_errs)
            if homeostat_errs and bool(scores.get("frg_envelope_clean", True)):
                score_errors.append(
                    "scores.json: frg_envelope_clean=true but strict homeostat envelope checks failed"
                )

    tierc_packets_checked: list[str] = []
    for name in ("tierC_scores.json", "scores_B.json"):
        path = run_dir / name
        if not path.exists():
            continue
        tierc_packets_checked.append(name)
        try:
            packet = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            score_errors.append(f"{name} parse error: {exc}")
            continue
        if not isinstance(packet, dict):
            score_errors.append(f"{name} parse error: expected object")
            continue
        errs, missing = _validate_scores_contract(scores=packet, source_name=name, require_suite_b=True)
        score_errors.extend(errs)
        score_fields_missing.extend(missing)

    if (run_dir / "report_B.md").exists() and not tierc_packets_checked:
        score_errors.append("report_B.md present but tierC_scores.json/scores_B.json missing")
    if scores_payload is not None:
        if "frg_envelope_clean" in scores_payload and not isinstance(scores_payload.get("frg_envelope_clean"), bool):
            score_errors.append("scores.json: frg_envelope_clean must be boolean")

    ok = not (missing_files or missing_sections or missing_figures or score_errors or score_fields_missing)
    return {
        "run_dir": str(run_dir),
        "ok": ok,
        "missing_files": missing_files,
        "missing_sections": missing_sections,
        "missing_figures": missing_figures,
        "score_errors": score_errors,
        "score_warnings": score_warnings,
        "score_fields_missing": score_fields_missing,
        "tierc_packets_checked": tierc_packets_checked,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Paper-14 audit packet completeness.")
    parser.add_argument("--packets-root", required=True, help="Root containing packets/<sim>/seed-*/")
    parser.add_argument("--matrix-root", default="", help="Optional matrix root to verify version fingerprint artifacts.")
    parser.add_argument("--out-json", default="", help="Output JSON path (default: <packets-root>/verification.json)")
    parser.add_argument("--out-md", default="", help="Output Markdown path (default: <packets-root>/verification.md)")
    parser.add_argument(
        "--rotation-mode-mismatch-allowed",
        action="store_true",
        help="Allow rotation envelope mismatch across baseline/rb/rb2 (default: strict disallow).",
    )
    parser.add_argument(
        "--homeostat-mode-mismatch-allowed",
        action="store_true",
        help="Allow homeostat envelope mismatch across baseline/rb/rb2 (default: strict disallow).",
    )
    args = parser.parse_args()

    packets_root = Path(args.packets_root).resolve()
    run_dirs = sorted([p for p in packets_root.glob("*/seed-*") if p.is_dir()])
    if not run_dirs:
        raise SystemExit(f"No run directories found under {packets_root}")

    run_results = [
        _check_run_dir(
            run_dir,
            rotation_mode_mismatch_allowed=bool(args.rotation_mode_mismatch_allowed),
            homeostat_mode_mismatch_allowed=bool(args.homeostat_mode_mismatch_allowed),
        )
        for run_dir in run_dirs
    ]
    passed = sum(1 for r in run_results if r["ok"])
    failed = len(run_results) - passed

    matrix_checks: dict[str, Any] = {}
    matrix_ok = True
    if args.matrix_root:
        matrix_root = Path(args.matrix_root).resolve()
        fp_grid = matrix_root / "figures" / "version_fingerprint_grid.png"
        matrix_report = matrix_root / "report.md"
        tsv_paths_all = sorted(matrix_root.rglob("*.tsv"))
        tsv_paths = [p for p in tsv_paths_all if p.name in MATRIX_TSV_REQUIRE_FRG_SUITE]
        tsv_missing_frg_suite: list[str] = []
        for tsv in tsv_paths:
            try:
                with tsv.open("r", encoding="utf-8") as handle:
                    header = handle.readline().strip()
            except Exception:
                header = ""
            cols = [c.strip() for c in header.split("\t")] if header else []
            if "frg_suite" not in cols:
                tsv_missing_frg_suite.append(str(tsv))
        matrix_checks = {
            "matrix_root": str(matrix_root),
            "version_fingerprint_grid_exists": fp_grid.exists(),
            "matrix_report_exists": matrix_report.exists(),
            "summary_tsv_count": len(tsv_paths),
            "summary_tsv_with_frg_suite": len(tsv_paths) - len(tsv_missing_frg_suite),
            "summary_tsv_missing_frg_suite": tsv_missing_frg_suite,
            "all_tsv_count": len(tsv_paths_all),
        }
        if matrix_report.exists():
            txt = matrix_report.read_text(encoding="utf-8")
            matrix_checks["has_version_fingerprints_section"] = "## Version Fingerprints" in txt
        else:
            matrix_checks["has_version_fingerprints_section"] = False
        matrix_ok = (
            matrix_checks["version_fingerprint_grid_exists"]
            and matrix_checks["matrix_report_exists"]
            and matrix_checks["has_version_fingerprints_section"]
            and len(tsv_missing_frg_suite) == 0
        )

    summary = {
        "packets_root": str(packets_root),
        "run_count": len(run_results),
        "passed": passed,
        "failed": failed,
        "matrix_ok": matrix_ok,
        "matrix_checks": matrix_checks,
        "runs": run_results,
    }

    out_json = Path(args.out_json).resolve() if args.out_json else packets_root / "verification.json"
    out_md = Path(args.out_md).resolve() if args.out_md else packets_root / "verification.md"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_md.parent.mkdir(parents=True, exist_ok=True)

    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    lines = [
        "# Read-Back Audit Packet Verification",
        "",
        f"- packets_root: `{packets_root}`",
        f"- run_count: `{len(run_results)}`",
        f"- passed: `{passed}`",
        f"- failed: `{failed}`",
        "",
        "| run_dir | ok | missing_files | missing_sections | missing_figures | score_errors | score_warnings |",
        "|---|---|---|---|---|---|---|",
    ]
    for run in run_results:
        lines.append(
            f"| `{run['run_dir']}` | `{run['ok']}` | `{len(run['missing_files'])}` | `{len(run['missing_sections'])}` | `{len(run['missing_figures'])}` | `{len(run['score_errors'])}` | `{len(run.get('score_warnings') or [])}` |"
        )
    if matrix_checks:
        lines.extend(
            [
                "",
                "## Matrix Checks",
                "",
                f"- version_fingerprint_grid_exists: `{matrix_checks.get('version_fingerprint_grid_exists')}`",
                f"- matrix_report_exists: `{matrix_checks.get('matrix_report_exists')}`",
                f"- has_version_fingerprints_section: `{matrix_checks.get('has_version_fingerprints_section')}`",
                f"- summary_tsv_count: `{matrix_checks.get('summary_tsv_count')}`",
                f"- summary_tsv_with_frg_suite: `{matrix_checks.get('summary_tsv_with_frg_suite')}`",
                f"- summary_tsv_missing_frg_suite: `{len(matrix_checks.get('summary_tsv_missing_frg_suite') or [])}`",
                f"- matrix_ok: `{matrix_ok}`",
            ]
        )
    out_md.write_text("\n".join(lines), encoding="utf-8")

    return 0 if failed == 0 and matrix_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
