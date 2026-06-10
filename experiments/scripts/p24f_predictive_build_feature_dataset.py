#!/usr/bin/env python3
"""Build 24G Phase-1 governed feature datasets (prepare / delta / assessment).

This tool is intentionally policy-driven and fail-closed by default.
It supports three dataset products:
1) prepare-only dataset (P1/P2a-compatible surface)
2) prepare+delta dataset (delta-aware pre-execute extension)
3) prepare+execute assessment dataset (P2b / retrospective surface)

Portability note:
- Canonical parser is attempted first.
- If case names are non-canonical, explicit parser config is required.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_OUT = "outputs/p22/S24g-predictive-feature-datasets-2026-04-08-r1"

DEFAULT_POLICIES = {
    "training_inclusion": "experiments/policies/p24g/p24g_training_inclusion_policy_v1.json",
    "taxonomy_score": "experiments/policies/p24g/p24g_p2_taxonomy_to_score_mapping_v1.json",
    "shift_threshold": "experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json",
    "categorical_encoding": "experiments/policies/p24g/p24g_categorical_encoding_policy_v1.json",
    "probability_band": "experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json",
}

CANONICAL_PREPARE_RE = re.compile(
    r"^prepare_(?P<family_id>l[0-9]+_[a-z0-9_]+)_(?P<anchor>anchor[abc])_da(?P<da>\d+)_s(?P<s>\d{3})_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<rerun>\d+)_\d+$"
)

# Prepare-side extraction keys (aligned to existing 24F scripts).
SUPPORT_KEYS = ["C_mass", "C_rms", "C_max", "Rg_C", "Aq_C", "p2r_C", "Hn_C"]
COUPLING_KEYS = ["gradC_rms", "T_rb_rms", "rb_vs_grad"]
REG_KEYS = ["detK_clamp_hit_frac", "detK_used_floor_frac", "eig_shift_rel_mean"]

PREPARE_EXTRA_NUMERIC_KEYS = [
    "prepare_packet_admissible_fraction",
    "prepare_time_to_peak_fraction",
    "prepare_late_decay_ratio",
    "prepare_oscillation_sign_changes_norm",
    "C_rms",
    "Aq_C",
    "Hn_C",
    "detK_clamp_hit_frac",
    "detK_used_floor_frac",
    "eig_shift_rel_mean",
]

PRE_EXEC_FORBIDDEN_FIELDS = {
    "atlas_primary_class",
    "atlas_tags",
    "strict_status",
    "lane_regime_class",
    "label_context_status",
    "p1_training_eligible_v1",
    "p1_training_exclusion_reason",
    "p2_source_score_band",
    "p2_source_score_value",
}

CANONICAL_FAMILY_LABELS = {
    "l1_cell1_baseline": "cell1",
    "l2_s6_canonical": "s6",
    "l3_iii1_bridge": "iii1",
    "l4_z2c_negative": "z2c",
}


@dataclass(frozen=True)
class ParserConfig:
    regex: re.Pattern[str]
    group_map: dict[str, str]


def _now_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r, sort_keys=True) for r in rows]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _rel(path: Path) -> str:
    p = path.resolve()
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _safe_mean(values: list[float]) -> float | None:
    if not values:
        return None
    return float(sum(values) / len(values))


def _safe_std(values: list[float]) -> float | None:
    if not values:
        return None
    if len(values) == 1:
        return 0.0
    mu = _safe_mean(values)
    assert mu is not None
    var = sum((v - mu) ** 2 for v in values) / len(values)
    return float(math.sqrt(var))


def _quantile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    if len(values) == 1:
        return float(values[0])
    vals = sorted(float(v) for v in values)
    pos = (len(vals) - 1) * float(q)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(vals[lo])
    frac = pos - lo
    return float(vals[lo] * (1.0 - frac) + vals[hi] * frac)


def _expand_globs(patterns: list[str]) -> list[Path]:
    out: list[Path] = []
    for raw in patterns:
        raw = str(raw).strip()
        if not raw:
            continue
        matched = sorted((ROOT.glob(raw)) if not Path(raw).is_absolute() else Path("/").glob(raw.lstrip("/")))
        if Path(raw).is_absolute():
            matched = sorted(Path("/").glob(raw.lstrip("/")))
        if not matched:
            # Fallback for explicit path strings that are not glob patterns.
            p = Path(raw)
            candidate = p if p.is_absolute() else (ROOT / p)
            if candidate.exists():
                matched = [candidate.resolve()]
        out.extend(Path(p).resolve() for p in matched)
    # Unique, stable order.
    seen: set[Path] = set()
    uniq: list[Path] = []
    for p in out:
        if p in seen:
            continue
        seen.add(p)
        uniq.append(p)
    return uniq


def _normalize_xz(value: Any, width: int = 3) -> str:
    iv = int(str(value).strip())
    return str(iv).zfill(width)


def _strict_status_to_regime(strict_status: str) -> str:
    s = str(strict_status or "").strip()
    if s == "2/2":
        return "sustained_single_episode"
    if s == "0/2":
        return "no_feedback_regime"
    if s == "1/2":
        return "multi_episode_intermittent"
    return "NA"


def _derive_family_label(family_id: str) -> str:
    if family_id in CANONICAL_FAMILY_LABELS:
        return CANONICAL_FAMILY_LABELS[family_id]
    # Generic fallback for portability: lN_<family>_... -> <family>
    m = re.match(r"^l\d+_([a-z0-9]+)(?:_.*)?$", family_id)
    if m:
        return str(m.group(1))
    return family_id


def _infer_homeostat_mode(case_name: str, summary_path: Path, default_mode: str) -> tuple[str, str]:
    lname = case_name.lower()
    lpath = str(summary_path).lower()

    m_name = re.search(r"homeostat(?:_|-)?(off|domain)", lname)
    if m_name:
        return (m_name.group(1), "case_name")
    m_path = re.search(r"homeostat(?:_|-)?(off|domain)", lpath)
    if m_path:
        return (m_path.group(1), "summary_path")
    return (default_mode, "default")


def _load_parser_config(path: Path) -> ParserConfig:
    payload = _read_json(path)
    regex_text = str(payload.get("regex") or "").strip()
    if not regex_text:
        raise ValueError(f"Parser config missing regex: {path}")
    group_map = payload.get("group_map")
    if not isinstance(group_map, dict):
        raise ValueError(f"Parser config missing group_map object: {path}")
    required = {"family_id", "anchor", "xi", "z", "rerun"}
    missing = [k for k in sorted(required) if k not in group_map]
    if missing:
        raise ValueError(f"Parser config missing group_map keys {missing}: {path}")
    return ParserConfig(regex=re.compile(regex_text), group_map={str(k): str(v) for k, v in group_map.items()})


def _parse_case_name(case_name: str, parser_cfg: ParserConfig | None) -> dict[str, Any] | None:
    m = CANONICAL_PREPARE_RE.match(case_name)
    if m:
        return {
            "family_id": str(m.group("family_id")),
            "anchor": str(m.group("anchor")),
            "xi": str(m.group("xi")),
            "z": str(m.group("z")),
            "rerun": int(m.group("rerun")),
            "parser_used": "canonical",
        }

    if parser_cfg is None:
        return None

    m2 = parser_cfg.regex.match(case_name)
    if not m2:
        return None

    gm = parser_cfg.group_map

    def _g(name: str) -> Any:
        group_name = gm.get(name)
        if not group_name:
            return None
        return m2.group(group_name)

    parsed = {
        "family_id": str(_g("family_id") or "").strip(),
        "anchor": str(_g("anchor") or "").strip(),
        "xi": str(_g("xi") or "").strip(),
        "z": str(_g("z") or "").strip(),
        "rerun": int(str(_g("rerun") or "0").strip()),
        "parser_used": "explicit_config",
    }
    if "family_label" in gm:
        parsed["family_label"] = str(_g("family_label") or "").strip()
    if "homeostat_mode" in gm:
        parsed["homeostat_mode"] = str(_g("homeostat_mode") or "").strip().lower()

    reserved = {"family_id", "anchor", "xi", "z", "rerun", "family_label", "homeostat_mode"}
    for logical_name, group_name in gm.items():
        if logical_name in reserved:
            continue
        if not group_name:
            continue
        value = m2.group(group_name)
        if value is None:
            continue
        parsed[str(logical_name)] = str(value).strip()
    return parsed


def _normalize_lane_fields(
    parsed: dict[str, Any],
    lane_norm_policy: dict[str, Any],
    *,
    enforce_policy_enums: bool,
) -> dict[str, Any]:
    fam_raw = str(parsed.get("family_label") or _derive_family_label(str(parsed["family_id"]))).strip().lower()
    anc_raw = str(parsed["anchor"]).strip().lower()
    xi_norm = _normalize_xz(parsed["xi"], width=int(((lane_norm_policy.get("xi") or {}).get("width") or 3)))
    z_norm = _normalize_xz(parsed["z"], width=int(((lane_norm_policy.get("z") or {}).get("width") or 3)))
    rerun = int(parsed["rerun"])

    known_families = set((lane_norm_policy.get("family") or {}).get("allowed_values") or [])
    known_anchors = set((lane_norm_policy.get("anchor") or {}).get("allowed_values") or [])

    if rerun < int(((lane_norm_policy.get("rerun") or {}).get("min_value") or 1)):
        raise ValueError(f"Invalid rerun < min_value: rerun={rerun}")

    if enforce_policy_enums and known_families and fam_raw not in known_families:
        raise ValueError(f"family '{fam_raw}' outside policy enum")
    if enforce_policy_enums and known_anchors and anc_raw not in known_anchors:
        raise ValueError(f"anchor '{anc_raw}' outside policy enum")

    return {
        "family": fam_raw,
        "anchor": anc_raw,
        "xi": xi_norm,
        "z": z_norm,
        "rerun": rerun,
        "policy_known_family": fam_raw in known_families if known_families else True,
        "policy_known_anchor": anc_raw in known_anchors if known_anchors else True,
    }


def _extract_prepare_features(telemetry_path: Path) -> dict[str, Any]:
    support_series: dict[str, list[float]] = {k: [] for k in SUPPORT_KEYS}
    coupling_series: dict[str, list[float]] = {k: [] for k in COUPLING_KEYS}
    reg_series: dict[str, list[float]] = {k: [] for k in REG_KEYS}

    c_mass_steps: list[int] = []
    c_mass_vals: list[float] = []
    packet_vals: list[float] = []

    sample_count_core = 0
    exec_eligible_count = 0
    first_exec_step: int | None = None
    non_empty_prepare_hash = False

    with telemetry_path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError:
                continue

            stage = str(row.get("stage") or "")
            step_raw = row.get("step")
            if step_raw is None:
                step_raw = row.get("normal_form_step")
            step = int(step_raw) if step_raw is not None else None

            if stage == "post_core_pre_closure":
                for key in SUPPORT_KEYS:
                    val = row.get(key)
                    if val is None:
                        continue
                    fv = float(val)
                    support_series[key].append(fv)
                    if key == "C_mass" and step is not None:
                        c_mass_steps.append(step)
                        c_mass_vals.append(fv)

                split_status = row.get("appendix_c_split_status")
                if split_status is not None:
                    sample_count_core += 1
                    if str(split_status) == "execution_eligible":
                        exec_eligible_count += 1
                        if first_exec_step is None and step is not None:
                            first_exec_step = step
                    split_hash = str(row.get("appendix_c_split_prepare_hash") or "").strip()
                    if split_hash:
                        non_empty_prepare_hash = True

                packet = row.get("appendix_c_action_packet_admissible")
                if packet is not None:
                    packet_vals.append(1.0 if bool(packet) else 0.0)

            elif stage == "post_gradC":
                v = row.get("gradC_rms")
                if v is not None:
                    coupling_series["gradC_rms"].append(float(v))

            elif stage == "post_K_raw":
                for key in ("T_rb_rms", "rb_vs_grad"):
                    v = row.get(key)
                    if v is not None:
                        coupling_series[key].append(float(v))

            elif stage == "post_K_regularized":
                for key in REG_KEYS:
                    v = row.get(key)
                    if v is not None:
                        reg_series[key].append(float(v))

    out: dict[str, Any] = {
        "prepare_sample_count_core": sample_count_core,
        "prepare_exec_eligible_count": exec_eligible_count,
        "prepare_exec_eligible_fraction": float(exec_eligible_count / sample_count_core) if sample_count_core > 0 else 0.0,
        "prepare_first_exec_eligible_step": float(first_exec_step) if first_exec_step is not None else None,
        "prepare_packet_admissible_fraction": _safe_mean(packet_vals),
        "prepare_non_empty_prepare_hash": bool(non_empty_prepare_hash),
    }

    for key in SUPPORT_KEYS:
        vals = support_series[key]
        out[key] = _safe_mean(vals)
        out[f"{key}_std"] = _safe_std(vals)
        out[f"{key}_final"] = float(vals[-1]) if vals else None

    for key in COUPLING_KEYS:
        vals = coupling_series[key]
        out[key] = _safe_mean(vals)
        out[f"{key}_final"] = float(vals[-1]) if vals else None

    for key in REG_KEYS:
        vals = reg_series[key]
        out[key] = _safe_mean(vals)
        out[f"{key}_final"] = float(vals[-1]) if vals else None

    if c_mass_vals and c_mass_steps:
        peak_idx = max(range(len(c_mass_vals)), key=lambda i: c_mass_vals[i])
        peak_step = int(c_mass_steps[peak_idx])
        last_step = int(c_mass_steps[-1])
        peak_mass = float(c_mass_vals[peak_idx])
        final_mass = float(c_mass_vals[-1])
        out["prepare_time_to_peak_step"] = float(peak_step)
        out["prepare_time_to_peak_fraction"] = float(peak_step / max(last_step, 1))
        out["prepare_late_decay_ratio"] = float(final_mass / max(peak_mass, 1e-12))

        diff = [c_mass_vals[i + 1] - c_mass_vals[i] for i in range(len(c_mass_vals) - 1)]
        sign_changes = 0
        last_sign = 0
        for d in diff:
            sign = 1 if d > 1e-12 else (-1 if d < -1e-12 else 0)
            if sign != 0 and last_sign != 0 and sign != last_sign:
                sign_changes += 1
            if sign != 0:
                last_sign = sign
        out["prepare_oscillation_sign_changes"] = float(sign_changes)
        out["prepare_oscillation_sign_changes_norm"] = float(sign_changes / max(len(diff), 1))
    else:
        out["prepare_time_to_peak_step"] = None
        out["prepare_time_to_peak_fraction"] = None
        out["prepare_late_decay_ratio"] = None
        out["prepare_oscillation_sign_changes"] = None
        out["prepare_oscillation_sign_changes_norm"] = None

    # Optional aliases for readability with existing naming.
    out["prepare_first_exec_eligible_step_raw"] = out["prepare_first_exec_eligible_step"]
    return out


def _add_context_encoding_features(rows: list[dict[str, Any]]) -> None:
    known_families = sorted({str(r.get("family") or "") for r in rows})
    known_anchors = sorted({str(r.get("anchor") or "") for r in rows})
    for r in rows:
        fam = str(r.get("family") or "")
        anc = str(r.get("anchor") or "")
        mode = str(r.get("homeostat_mode") or "")
        r["ctx_homeostat_mode_is_off"] = 1.0 if mode == "off" else 0.0
        for f in known_families:
            r[f"ctx_family_is_{f}"] = 1.0 if fam == f else 0.0
        for a in known_anchors:
            r[f"ctx_anchor_is_{a}"] = 1.0 if anc == a else 0.0


def _add_family_relative_z_features(rows: list[dict[str, Any]], feature_keys: list[str]) -> None:
    by_family: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        fam = str(row.get("family") or "")
        for key in feature_keys:
            v = row.get(key)
            if v is None:
                continue
            by_family[fam][key].append(float(v))

    family_stats: dict[str, dict[str, tuple[float, float]]] = defaultdict(dict)
    for fam, feats in by_family.items():
        for key, vals in feats.items():
            mu = _safe_mean(vals)
            sd = _safe_std(vals)
            if mu is None or sd is None:
                continue
            family_stats[fam][key] = (float(mu), float(sd))

    for row in rows:
        fam = str(row.get("family") or "")
        for key in feature_keys:
            v = row.get(key)
            out_key = f"{key}_family_z"
            if v is None:
                row[out_key] = None
                continue
            stat = family_stats.get(fam, {}).get(key)
            if stat is None:
                row[out_key] = None
                continue
            mu, sd = stat
            if sd <= 1e-12:
                row[out_key] = 0.0
            else:
                row[out_key] = float((float(v) - mu) / sd)


def _build_prepare_rows(
    summary_paths: list[Path],
    *,
    parser_cfg: ParserConfig | None,
    lane_norm_policy: dict[str, Any],
    default_homeostat_mode: str,
    enforce_policy_enums: bool,
    allow_partial_inputs: bool,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen_lane_runs: dict[tuple[str, str, str, str, int], dict[str, Any]] = {}
    parse_failures: list[dict[str, Any]] = []
    missing_telemetry: list[dict[str, Any]] = []

    for summary_path in summary_paths:
        payload = _read_json(summary_path)
        cases = payload.get("cases")
        if not isinstance(cases, list):
            raise ValueError(f"Missing cases list in summary: {summary_path}")

        for case in cases:
            if not isinstance(case, dict):
                continue
            name = str(case.get("name") or "").strip()
            if not name:
                continue
            parsed = _parse_case_name(name, parser_cfg)
            if parsed is None:
                parse_failures.append({"summary_path": _rel(summary_path), "case_name": name})
                continue

            try:
                lane_norm = _normalize_lane_fields(parsed, lane_norm_policy, enforce_policy_enums=enforce_policy_enums)
            except Exception as exc:
                parse_failures.append(
                    {
                        "summary_path": _rel(summary_path),
                        "case_name": name,
                        "reason": f"lane_normalization_error:{exc}",
                    }
                )
                continue

            telemetry_raw = str(case.get("telemetry_path") or "").strip()
            telemetry_path = Path(telemetry_raw)
            if not telemetry_path.is_absolute():
                telemetry_path = (ROOT / telemetry_path).resolve()

            if not telemetry_path.exists():
                missing_telemetry.append(
                    {
                        "summary_path": _rel(summary_path),
                        "case_name": name,
                        "telemetry_path": str(telemetry_path),
                    }
                )
                continue

            homeostat_mode, homeostat_source = _infer_homeostat_mode(name, summary_path, default_homeostat_mode)
            if parsed.get("homeostat_mode"):
                homeostat_mode = str(parsed["homeostat_mode"]).lower()
                homeostat_source = "parser_config"

            policy_cell = str(parsed.get("policy_cell") or "").strip().lower() or None

            features = _extract_prepare_features(telemetry_path)

            lane_key = f"{lane_norm['family']}|{lane_norm['anchor']}|{lane_norm['xi']}|{lane_norm['z']}"
            lane_context_key = (
                f"{lane_key}|mode:{homeostat_mode}|pc:{policy_cell if policy_cell else 'na'}"
            )
            row = {
                "family_id": str(parsed.get("family_id") or "").strip(),
                "family": lane_norm["family"],
                "anchor": lane_norm["anchor"],
                "xi": lane_norm["xi"],
                "z": lane_norm["z"],
                "rerun": lane_norm["rerun"],
                "policy_cell": policy_cell,
                "lane_key": lane_key,
                "lane_context_key": lane_context_key,
                "lane_run_key": f"{lane_key}|r{lane_norm['rerun']}",
                "lane_run_context_key": f"{lane_context_key}|r{lane_norm['rerun']}",
                "homeostat_mode": homeostat_mode,
                "homeostat_mode_source": homeostat_source,
                "policy_known_family": bool(lane_norm["policy_known_family"]),
                "policy_known_anchor": bool(lane_norm["policy_known_anchor"]),
                "parser_used": str(parsed.get("parser_used") or "unknown"),
                "source_prepare_summary_path": _rel(summary_path),
                "source_prepare_run_id": summary_path.parents[1].name,
                "source_case_name": name,
                "source_telemetry_path": _rel(telemetry_path),
                "case_pass_basic": bool(case.get("pass_basic") is True),
                "case_returncode": int(case.get("returncode") or 0),
            }
            row.update(features)

            dedupe_key = (
                row["family"],
                row["anchor"],
                row["xi"],
                row["z"],
                str(row.get("homeostat_mode") or ""),
                str(row.get("policy_cell") or ""),
                int(row["rerun"]),
            )
            existing = seen_lane_runs.get(dedupe_key)
            if existing is not None:
                if str(existing.get("source_telemetry_path")) != str(row.get("source_telemetry_path")):
                    raise ValueError(
                        "Conflicting duplicate lane-run key with different telemetry paths: "
                        f"{dedupe_key} -> {existing.get('source_telemetry_path')} vs {row.get('source_telemetry_path')}"
                    )
                continue

            seen_lane_runs[dedupe_key] = row
            rows.append(row)

    if (parse_failures or missing_telemetry) and (not allow_partial_inputs):
        parts: list[str] = []
        if parse_failures:
            sample = parse_failures[:3]
            parts.append(f"parse_failures={len(parse_failures)} sample={sample}")
        if missing_telemetry:
            sample = missing_telemetry[:3]
            parts.append(f"missing_telemetry={len(missing_telemetry)} sample={sample}")
        raise ValueError("Fail-closed input error: " + " | ".join(parts))

    rows = sorted(rows, key=lambda r: (r["family"], r["anchor"], r["xi"], r["z"], int(r["rerun"])))

    audit = {
        "source_summary_count": len(summary_paths),
        "run_rows_total": len(rows),
        "parse_failures": len(parse_failures),
        "missing_telemetry": len(missing_telemetry),
        "parse_failure_rows": parse_failures,
        "missing_telemetry_rows": missing_telemetry,
    }
    return rows, audit


def _aggregate_lane_rows(run_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, str, str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in run_rows:
        key = (
            str(row["family"]),
            str(row["anchor"]),
            str(row["xi"]),
            str(row["z"]),
            str(row.get("homeostat_mode") or ""),
            str(row.get("policy_cell") or ""),
        )
        groups[key].append(row)

    lane_rows: list[dict[str, Any]] = []
    for key, rows in sorted(groups.items(), key=lambda kv: kv[0]):
        family, anchor, xi, z, homeostat_mode, policy_cell = key
        lane_key = f"{family}|{anchor}|{xi}|{z}"
        lane_context_key = f"{lane_key}|mode:{homeostat_mode}|pc:{policy_cell if policy_cell else 'na'}"
        out: dict[str, Any] = {
            "family": family,
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "policy_cell": (policy_cell or None),
            "homeostat_mode": homeostat_mode,
            "lane_key": lane_key,
            "lane_context_key": lane_context_key,
            "rerun_count": len(rows),
            "rerun_ids": sorted(int(r["rerun"]) for r in rows),
            "homeostat_modes": sorted(set(str(r.get("homeostat_mode") or "") for r in rows)),
        }

        # Aggregate dynamic keys present across rows.
        all_keys = sorted({k for r in rows for k in r.keys()})
        for k in all_keys:
            if k in {
                "family",
                "anchor",
                "xi",
                "z",
                "lane_key",
                "lane_context_key",
                "lane_run_key",
                "lane_run_context_key",
                "rerun",
                "rerun_count",
                "rerun_ids",
                "homeostat_modes",
                "source_case_name",
                "source_prepare_summary_path",
                "source_prepare_run_id",
                "source_telemetry_path",
                "parser_used",
                "homeostat_mode_source",
                "family_id",
                "policy_cell",
                "label_source",
                "label_source_path",
                "reference_a2_primary_class",
                "d0_bucket",
                "d0_decision",
            }:
                continue

            vals = [r.get(k) for r in rows]
            non_null = [v for v in vals if v is not None]
            if not non_null:
                out[k] = None
                continue

            if all(isinstance(v, bool) for v in non_null):
                # Conservative aggregation for warning-like booleans.
                if k in {"distribution_shift_warning", "advisory_only"}:
                    out[k] = any(bool(v) for v in non_null)
                else:
                    out[k] = all(bool(v) for v in non_null)
                continue

            if all(isinstance(v, (int, float)) for v in non_null):
                out[k] = float(sum(float(v) for v in non_null) / len(non_null))
                continue

            if all(isinstance(v, list) for v in non_null):
                merged: list[Any] = []
                for v in non_null:
                    for x in v:
                        if x not in merged:
                            merged.append(x)
                out[k] = merged
                continue

            uniq = sorted({str(v) for v in non_null})
            out[k] = uniq[0] if len(uniq) == 1 else "|".join(uniq)

        lane_rows.append(out)

    return lane_rows


def _build_feature_manifest(rows: list[dict[str, Any]], portable_core: list[str]) -> list[dict[str, Any]]:
    if not rows:
        return []

    context_keys = {
        "family_id",
        "family",
        "anchor",
        "xi",
        "z",
        "policy_cell",
        "rerun",
        "lane_key",
        "lane_context_key",
        "lane_run_key",
        "lane_run_context_key",
        "homeostat_mode",
        "homeostat_mode_source",
        "policy_known_family",
        "policy_known_anchor",
        "parser_used",
        "source_prepare_summary_path",
        "source_prepare_run_id",
        "source_case_name",
        "source_telemetry_path",
        "case_pass_basic",
        "case_returncode",
        "label_source",
        "label_source_path",
        "reference_a2_primary_class",
        "d0_bucket",
        "d0_decision",
    }

    feature_keys = sorted({k for r in rows for k in r.keys()} - context_keys)

    manifest: list[dict[str, Any]] = []
    for key in feature_keys:
        source_phase = "prepare"
        requires_baseline_match = False
        portable = True
        layer = "portable_core"
        allowed_modes = ["pre_execute_forecast", "post_execute_assessment", "evaluate"]

        if key in {
            "atlas_primary_class",
            "atlas_tags",
            "atlas_row_origin",
            "strict_status",
            "lane_regime_class",
            "label_context_status",
            "p1_training_eligible_v1",
            "p1_training_exclusion_reason",
            "p2_source_score_band",
            "p2_source_score_value",
            "p2_source_score_rank",
        }:
            source_phase = "atlas"
            portable = False
            layer = "assessment_only"
            allowed_modes = ["post_execute_assessment", "evaluate"]
        elif key.startswith("delta_"):
            source_phase = "delta"
            requires_baseline_match = True
            portable = False
            layer = "current_calibration_enrichments"
            allowed_modes = ["pre_execute_forecast", "evaluate"]
        elif key.endswith("_family_z"):
            source_phase = "prepare"
            portable = False
            layer = "current_calibration_enrichments"
        elif key.startswith("ctx_"):
            source_phase = "prepare"
            portable = False
            layer = "current_calibration_enrichments"
        elif key not in portable_core:
            source_phase = "prepare"
            portable = True
            layer = "portable_core"

        manifest.append(
            {
                "feature_name": key,
                "source_phase": source_phase,
                "requires_baseline_match": requires_baseline_match,
                "portable": portable,
                "layer": layer,
                "allowed_modes": allowed_modes,
            }
        )

    return manifest


def _compute_missingness(rows: list[dict[str, Any]], feature_keys: list[str]) -> dict[str, dict[str, float]]:
    if not rows:
        return {}
    total = len(rows)
    out: dict[str, dict[str, float]] = {}
    for k in feature_keys:
        miss = sum(1 for r in rows if r.get(k) is None)
        out[k] = {
            "missing_count": float(miss),
            "missing_fraction": float(miss / total),
        }
    return out


def _join_integrity_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    lane_run_keys = [str(r.get("lane_run_key") or "") for r in rows]
    lane_run_context_keys = [str(r.get("lane_run_context_key") or "") for r in rows]
    lane_keys = [str(r.get("lane_key") or "") for r in rows]
    lane_context_keys = [str(r.get("lane_context_key") or "") for r in rows]

    lane_run_counter = Counter(lane_run_keys)
    duplicate_lane_run_keys = sorted([k for k, v in lane_run_counter.items() if k and v > 1])
    lane_run_context_counter = Counter(lane_run_context_keys)
    duplicate_lane_run_context_keys = sorted([k for k, v in lane_run_context_counter.items() if k and v > 1])

    xi_violations = []
    z_violations = []
    for r in rows:
        xi = str(r.get("xi") or "")
        z = str(r.get("z") or "")
        if len(xi) != 3 or (not xi.isdigit()):
            xi_violations.append(str(r.get("lane_run_key") or ""))
        if len(z) != 3 or (not z.isdigit()):
            z_violations.append(str(r.get("lane_run_key") or ""))

    by_source_summary = Counter(str(r.get("source_prepare_summary_path") or "") for r in rows)
    by_family_anchor = Counter(f"{str(r.get('family') or '')}|{str(r.get('anchor') or '')}" for r in rows)

    return {
        "run_rows_total": len(rows),
        "unique_lane_run_keys": len(set(k for k in lane_run_keys if k)),
        "duplicate_lane_run_key_count": len(duplicate_lane_run_keys),
        "duplicate_lane_run_keys": duplicate_lane_run_keys[:50],
        "unique_lane_run_context_keys": len(set(k for k in lane_run_context_keys if k)),
        "duplicate_lane_run_context_key_count": len(duplicate_lane_run_context_keys),
        "duplicate_lane_run_context_keys": duplicate_lane_run_context_keys[:50],
        "unique_lane_keys": len(set(k for k in lane_keys if k)),
        "unique_lane_context_keys": len(set(k for k in lane_context_keys if k)),
        "xi_width3_numeric_violation_count": len(xi_violations),
        "z_width3_numeric_violation_count": len(z_violations),
        "xi_width3_numeric_violation_rows": xi_violations[:50],
        "z_width3_numeric_violation_rows": z_violations[:50],
        "rows_by_source_summary": dict(by_source_summary),
        "rows_by_family_anchor": dict(by_family_anchor),
    }


def _leakage_compliance_summary(rows: list[dict[str, Any]], mode: str) -> dict[str, Any]:
    violating: list[dict[str, Any]] = []
    if mode == "pre_execute_forecast":
        for row in rows:
            for key in PRE_EXEC_FORBIDDEN_FIELDS:
                if key in row and row.get(key) is not None:
                    violating.append(
                        {
                            "lane_run_key": str(row.get("lane_run_key") or ""),
                            "field": key,
                        }
                    )
                    if len(violating) >= 50:
                        break
            if len(violating) >= 50:
                break
    return {
        "mode": mode,
        "forbidden_fields_checked": sorted(PRE_EXEC_FORBIDDEN_FIELDS) if mode == "pre_execute_forecast" else [],
        "forbidden_field_violations": len(violating),
        "forbidden_field_violation_rows": violating,
        "declaration": "pass" if not violating else "fail",
    }


def _build_support_reference(
    reference_rows: list[dict[str, Any]],
    required_features: list[str],
) -> dict[str, Any]:
    # Per-feature bounds/stats.
    feature_ranges: dict[str, dict[str, float | None]] = {}
    z_mu: dict[str, float] = {}
    z_sd: dict[str, float] = {}
    for key in required_features:
        vals = [float(r[key]) for r in reference_rows if r.get(key) is not None]
        q01 = _quantile(vals, 0.01)
        q99 = _quantile(vals, 0.99)
        mu = _safe_mean(vals)
        sd = _safe_std(vals)
        feature_ranges[key] = {
            "q01": q01,
            "q99": q99,
            "mean": mu,
            "std": sd,
            "n": float(len(vals)),
        }
        if mu is not None:
            z_mu[key] = float(mu)
        if sd is not None:
            z_sd[key] = float(sd if sd > 1e-12 else 1.0)

    # Build vectors on lane-deduplicated support (mean across reruns) to avoid
    # trivial zero-NN distances from duplicated run rows.
    lane_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in reference_rows:
        lane_groups[str(row.get("lane_context_key") or row.get("lane_key") or "")].append(row)

    vectors: list[tuple[str, list[float], dict[str, Any]]] = []
    for lane_key, lane_rows in sorted(lane_groups.items(), key=lambda kv: kv[0]):
        lane_vec: list[float] = []
        complete = True
        for key in required_features:
            vals = [float(r[key]) for r in lane_rows if r.get(key) is not None]
            if not vals:
                complete = False
                break
            lane_val = float(sum(vals) / len(vals))
            lane_vec.append(float((lane_val - z_mu[key]) / z_sd[key]))
        if not complete:
            continue
        vectors.append((lane_key, lane_vec, lane_rows[0]))

    def _dist(a: list[float], b: list[float]) -> float:
        return float(math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b))))

    nn_distances_ref: list[float] = []
    if len(vectors) >= 2:
        for i, (_, vi, _) in enumerate(vectors):
            best: float | None = None
            for j, (_, vj, _) in enumerate(vectors):
                if i == j:
                    continue
                d = _dist(vi, vj)
                if best is None or d < best:
                    best = d
            if best is not None:
                nn_distances_ref.append(float(best))

    support_counts_family = Counter(str(r.get("family") or "") for r in reference_rows)
    support_counts_anchor = Counter(str(r.get("anchor") or "") for r in reference_rows)
    support_counts_family_anchor = Counter(
        f"{str(r.get('family') or '')}|{str(r.get('anchor') or '')}" for r in reference_rows
    )

    return {
        "required_features": required_features,
        "feature_ranges": feature_ranges,
        "zscore_mean": z_mu,
        "zscore_std": z_sd,
        "reference_vectors": vectors,
        "reference_nn_distances": nn_distances_ref,
        "training_p95_nn_distance": _quantile(nn_distances_ref, 0.95) if nn_distances_ref else None,
        "n_reference_rows": len(reference_rows),
        "n_reference_complete_rows": len(vectors),
        "support_counts_family": dict(support_counts_family),
        "support_counts_anchor": dict(support_counts_anchor),
        "support_counts_family_anchor": dict(support_counts_family_anchor),
    }


def _apply_shift_diagnostics(
    rows: list[dict[str, Any]],
    *,
    shift_policy: dict[str, Any],
    profile: str,
    support_ref: dict[str, Any],
) -> dict[str, Any]:
    policy = (shift_policy.get("normative_rules") or {})
    profiles = policy.get("profiles") or {}
    if profile not in profiles:
        raise ValueError(f"Unsupported shift profile '{profile}'. supported={sorted(profiles)}")
    prof = profiles[profile]

    required_features = list(policy.get("required_portable_core_features") or [])
    feature_ranges = support_ref.get("feature_ranges") or {}
    z_mu = support_ref.get("zscore_mean") or {}
    z_sd = support_ref.get("zscore_std") or {}
    ref_vectors = support_ref.get("reference_vectors") or []
    training_p95 = support_ref.get("training_p95_nn_distance")

    def _dist(a: list[float], b: list[float]) -> float:
        return float(math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b))))

    by_family_anchor: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "rows": 0,
            "warnings": 0,
            "advisory_only": 0,
            "mean_nn_distance": None,
            "max_nn_distance": None,
            "warning_reason_counts": Counter(),
        }
    )

    top_distance_rows: list[dict[str, Any]] = []

    for row in rows:
        missing_required = 0
        out_of_range_count = 0
        total_required = len(required_features)

        for key in required_features:
            v = row.get(key)
            if v is None:
                missing_required += 1
                continue
            r = feature_ranges.get(key) or {}
            lo = r.get("q01")
            hi = r.get("q99")
            if lo is None or hi is None:
                continue
            fv = float(v)
            if fv < float(lo) or fv > float(hi):
                out_of_range_count += 1

        out_of_range_frac = float(out_of_range_count / max(total_required, 1))

        nn_distance = None
        if missing_required == 0 and ref_vectors:
            vec = [float((float(row[k]) - float(z_mu[k])) / float(z_sd[k])) for k in required_features]
            best: float | None = None
            for _, rv, _ in ref_vectors:
                d = _dist(vec, rv)
                if best is None or d < best:
                    best = d
            nn_distance = float(best) if best is not None else None

        family = str(row.get("family") or "")
        anchor = str(row.get("anchor") or "")
        fa_key = f"{family}|{anchor}"
        n_support_family = int((support_ref.get("support_counts_family") or {}).get(family, 0))
        n_support_anchor = int((support_ref.get("support_counts_anchor") or {}).get(anchor, 0))
        n_support_fa = int((support_ref.get("support_counts_family_anchor") or {}).get(fa_key, 0))

        reason_codes: list[str] = []

        # Rule 1: missing required features
        if missing_required > int(prof.get("missing_required_feature_count_gt") or 0):
            reason_codes.append("missing_required_feature")

        # Rule 2: out-of-support fraction.
        if out_of_range_frac > float(prof.get("max_out_of_range_feature_fraction") or 0.0):
            reason_codes.append("feature_out_of_support")

        # Rule 3: nearest-neighbor distance.
        mult = float(prof.get("nn_distance_threshold_multiplier_over_training_p95") or 1.0)
        nn_threshold = None
        if training_p95 is not None:
            nn_threshold = float(training_p95) * mult
        if nn_threshold is not None and nn_distance is not None and nn_distance > nn_threshold:
            reason_codes.append("distance_out_of_support")

        # Rule 4-6: support underflow.
        if n_support_family < int(prof.get("min_support_by_family") or 0):
            reason_codes.append("under_supported_family")
        if n_support_anchor < int(prof.get("min_support_by_anchor") or 0):
            reason_codes.append("under_supported_anchor")
        if n_support_fa < int(prof.get("min_support_by_family_anchor") or 0):
            reason_codes.append("under_supported_family_anchor")

        warning = bool(reason_codes)
        support_status = "supported"
        if any(code.startswith("under_supported") for code in reason_codes):
            support_status = "bounded_small_sample"
        elif warning:
            support_status = "out_of_support"

        row["distribution_shift_warning"] = warning
        row["warning_reason_codes"] = sorted(set(reason_codes))
        row["active_profile"] = profile
        row["n_support_family"] = n_support_family
        row["n_support_anchor"] = n_support_anchor
        row["n_support_family_anchor"] = n_support_fa
        row["out_of_range_feature_fraction"] = out_of_range_frac
        row["nn_distance"] = nn_distance
        row["nn_distance_threshold"] = nn_threshold
        row["training_p95_nn_distance"] = training_p95
        row["support_status"] = support_status
        row["advisory_only"] = warning

        key = f"{family}|{anchor}"
        bucket = by_family_anchor[key]
        bucket["rows"] += 1
        if warning:
            bucket["warnings"] += 1
        if row["advisory_only"]:
            bucket["advisory_only"] += 1
        if nn_distance is not None:
            prev_mean = bucket["mean_nn_distance"]
            if prev_mean is None:
                bucket["mean_nn_distance"] = float(nn_distance)
            else:
                n = bucket["rows"]
                bucket["mean_nn_distance"] = float(((prev_mean * (n - 1)) + nn_distance) / n)
            prev_max = bucket["max_nn_distance"]
            bucket["max_nn_distance"] = float(nn_distance if prev_max is None else max(prev_max, nn_distance))
        for code in row["warning_reason_codes"]:
            bucket["warning_reason_counts"][code] += 1

        top_distance_rows.append(
            {
                "lane_run_key": row.get("lane_run_key"),
                "family": family,
                "anchor": anchor,
                "xi": row.get("xi"),
                "z": row.get("z"),
                "rerun": row.get("rerun"),
                "nn_distance": nn_distance,
                "distribution_shift_warning": warning,
                "warning_reason_codes": row.get("warning_reason_codes"),
                "support_status": support_status,
            }
        )

    summary_rows: list[dict[str, Any]] = []
    for fam_anchor, info in sorted(by_family_anchor.items(), key=lambda kv: kv[0]):
        fam, anc = fam_anchor.split("|", 1)
        summary_rows.append(
            {
                "family": fam,
                "anchor": anc,
                "rows": info["rows"],
                "warnings": info["warnings"],
                "advisory_only": info["advisory_only"],
                "warning_fraction": float(info["warnings"] / max(info["rows"], 1)),
                "mean_nn_distance": info["mean_nn_distance"],
                "max_nn_distance": info["max_nn_distance"],
                "warning_reason_counts": dict(info["warning_reason_counts"]),
            }
        )

    top_distance_rows = sorted(
        top_distance_rows,
        key=lambda r: (float(r["nn_distance"]) if r.get("nn_distance") is not None else -1.0),
        reverse=True,
    )[:25]

    return {
        "active_profile": profile,
        "required_features": required_features,
        "training_p95_nn_distance": support_ref.get("training_p95_nn_distance"),
        "n_reference_rows": support_ref.get("n_reference_rows"),
        "n_reference_complete_rows": support_ref.get("n_reference_complete_rows"),
        "feature_support_ranges_q01_q99": {
            str(k): {
                "q01": (support_ref.get("feature_ranges") or {}).get(k, {}).get("q01"),
                "q99": (support_ref.get("feature_ranges") or {}).get(k, {}).get("q99"),
                "n": (support_ref.get("feature_ranges") or {}).get(k, {}).get("n"),
            }
            for k in required_features
        },
        "support_counts_family": dict(support_ref.get("support_counts_family") or {}),
        "support_counts_anchor": dict(support_ref.get("support_counts_anchor") or {}),
        "support_counts_family_anchor": dict(support_ref.get("support_counts_family_anchor") or {}),
        "by_family_anchor": summary_rows,
        "top_nn_distance_rows": top_distance_rows,
    }


def _load_atlas_map(path: Path, *, default_homeostat_mode: str) -> dict[tuple[str, str, str, str, str], dict[str, Any]]:
    payload = _read_json(path)
    rows = payload.get("atlas_rows")
    if not isinstance(rows, list):
        raise ValueError(f"atlas json missing atlas_rows list: {path}")

    # Priority: execute_lane > prepare_lane > edge_context (for merged key selection).
    priority = {"execute_lane": 0, "prepare_lane": 1, "edge_context": 2}
    grouped: dict[tuple[str, str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if not isinstance(row, dict):
            continue
        fam = str(row.get("family_label") or "").strip().lower()
        anchor = str(row.get("anchor") or "").strip().lower()
        xi = _normalize_xz(row.get("xi") or "0")
        z = _normalize_xz(row.get("z") or "0")
        mode = str(row.get("homeostat_mode") or default_homeostat_mode).strip().lower()
        grouped[(fam, anchor, xi, z, mode)].append(row)

    out: dict[tuple[str, str, str, str, str], dict[str, Any]] = {}
    for key, cands in grouped.items():
        chosen = sorted(cands, key=lambda r: priority.get(str(r.get("row_origin") or ""), 99))[0]
        out[key] = chosen
    return out


def _infer_family_from_compare_payload(payload: dict[str, Any], path: Path) -> str:
    known = set(CANONICAL_FAMILY_LABELS.values())
    scope_run = str(((payload.get("scope") or {}).get("run") or "")).strip().lower()
    tokens = [t for t in re.split(r"[^a-z0-9]+", scope_run) if t]
    for t in tokens:
        if t in known:
            return t
    p = str(path).lower()
    m = re.search(r"(cell1|iii1|z2c|s6)", p)
    if m:
        return str(m.group(1))
    raise ValueError(f"Could not infer family from compare payload: {path}")


def _build_execute_compare_overlays(paths: list[Path], *, homeostat_mode: str) -> list[dict[str, Any]]:
    overlays: list[dict[str, Any]] = []
    for path in paths:
        payload = _read_json(path)
        lane_rows = payload.get("lane_rows")
        if not isinstance(lane_rows, list):
            raise ValueError(f"Execute-compare payload missing lane_rows: {path}")
        family = _infer_family_from_compare_payload(payload, path)
        for lane in lane_rows:
            if not isinstance(lane, dict):
                continue
            strict = str(lane.get("strict_status") or "").strip()
            transition = str(lane.get("transition") or "").strip().lower()
            if transition == "2/2->2/2":
                source_class = "b1_stable_positive"
            elif transition == "0/2->2/2":
                source_class = "b1_dark_to_positive"
            elif transition == "0/2->1/2":
                source_class = "b1_dark_to_partial"
            elif transition == "0/2->0/2":
                source_class = "b1_persistent_dark"
            elif transition == "2/2->0/2":
                source_class = "b1_positive_to_dark"
            elif transition == "2/2->1/2":
                source_class = "b1_positive_to_partial"
            else:
                source_class = "b1_transition_other"
            overlay = {
                "source_type": "execute_compare",
                "source_path": _rel(path),
                "priority": 10,
                "family": family,
                "anchor": str(lane.get("anchor") or "").strip().lower(),
                "xi": _normalize_xz(lane.get("xi") or "0"),
                "z": _normalize_xz(lane.get("z") or "0"),
                "homeostat_mode": str(homeostat_mode).strip().lower(),
                "policy_cell": None,
                "row_origin": "execute_compare_overlay",
                "atlas_primary_class": source_class,
                "atlas_tags": ["execute_compare_overlay", source_class],
                "strict_status": strict,
                "lane_regime_class": _strict_status_to_regime(strict),
                "reference_a2_primary_class": str(lane.get("a2_primary_class") or "").strip().lower() or None,
            }
            overlays.append(overlay)
    return overlays


def _build_c_policy_overlays(paths: list[Path], *, homeostat_mode: str) -> list[dict[str, Any]]:
    overlays: list[dict[str, Any]] = []
    for path in paths:
        payload = _read_json(path)
        strict_map = (((payload.get("maps") or {}).get("strict_split_map")) or {})
        if not isinstance(strict_map, dict):
            raise ValueError(f"C policy payload missing maps.strict_split_map: {path}")
        for family, by_anchor in strict_map.items():
            if not isinstance(by_anchor, dict):
                continue
            for anchor, by_cell in by_anchor.items():
                if not isinstance(by_cell, dict):
                    continue
                baseline = str(by_cell.get("pc2_adapt030") or "").strip()
                for policy_cell, strict_status in by_cell.items():
                    strict = str(strict_status or "").strip()
                    if policy_cell == "pc2_adapt030":
                        source_class = "c_policy_null_baseline"
                    elif baseline in {"2/2", "0/2"} and strict in {"2/2", "0/2"}:
                        if baseline == "0/2" and strict == "2/2":
                            source_class = "c_policy_promote_positive"
                        elif baseline == "2/2" and strict == "0/2":
                            source_class = "c_policy_suppress_dark"
                        elif baseline == "2/2" and strict == "2/2":
                            source_class = "c_policy_null_positive"
                        else:
                            source_class = "c_policy_null_dark"
                    elif strict == "1/2":
                        source_class = "c_policy_partial"
                    else:
                        source_class = "c_policy_unknown_baseline"
                    overlays.append(
                        {
                            "source_type": "c_policy",
                            "source_path": _rel(path),
                            "priority": 30,
                            "family": str(family or "").strip().lower(),
                            "anchor": str(anchor or "").strip().lower(),
                            "xi": None,
                            "z": None,
                            "homeostat_mode": str(homeostat_mode).strip().lower(),
                            "policy_cell": str(policy_cell or "").strip().lower(),
                            "row_origin": "execute_c_policy_overlay",
                            "atlas_primary_class": source_class,
                            "atlas_tags": ["execute_c_policy_overlay", source_class],
                            "strict_status": strict,
                            "lane_regime_class": _strict_status_to_regime(strict),
                        }
                    )
    return overlays


def _build_d0_tuple_overlays(paths: list[Path], *, homeostat_mode: str) -> list[dict[str, Any]]:
    overlays: list[dict[str, Any]] = []
    for path in paths:
        payload = _read_json(path)
        entries = payload.get("entries")
        if not isinstance(entries, list):
            raise ValueError(f"D0 ledger payload missing entries: {path}")
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            execute = entry.get("execute")
            if not isinstance(execute, dict):
                continue
            strict = str(execute.get("strict_split_class") or "").strip()
            decision = str(entry.get("d0_decision") or "").strip().lower()
            if decision == "requires_intervention":
                if strict == "2/2":
                    source_class = "d0_requires_intervention_positive"
                elif strict == "0/2":
                    source_class = "d0_requires_intervention_dark"
                else:
                    source_class = "d0_requires_intervention_partial"
            elif decision == "resolved_without_intervention":
                if strict == "2/2":
                    source_class = "d0_resolved_positive"
                elif strict == "0/2":
                    source_class = "d0_resolved_dark"
                else:
                    source_class = "d0_resolved_partial"
            else:
                source_class = "d0_decision_unknown"
            overlays.append(
                {
                    "source_type": "d0_tuple_ledger",
                    "source_path": _rel(path),
                    "priority": 20,
                    "family": str(entry.get("family") or "").strip().lower(),
                    "anchor": str(entry.get("anchor") or "").strip().lower(),
                    "xi": None,
                    "z": None,
                    "homeostat_mode": str(homeostat_mode).strip().lower(),
                    "policy_cell": str(entry.get("policy_cell") or "").strip().lower() or None,
                    "row_origin": "execute_d0_tuple_overlay",
                    "atlas_primary_class": source_class,
                    "atlas_tags": ["execute_d0_tuple_overlay", source_class],
                    "strict_status": strict,
                    "lane_regime_class": _strict_status_to_regime(strict),
                    "d0_bucket": str(entry.get("bucket") or "").strip().lower() or None,
                    "d0_decision": decision or None,
                }
            )
    return overlays


def _overlay_matches_row(overlay: dict[str, Any], row: dict[str, Any]) -> bool:
    checks = [
        ("family", str(row.get("family") or "").strip().lower()),
        ("anchor", str(row.get("anchor") or "").strip().lower()),
        ("homeostat_mode", str(row.get("homeostat_mode") or "").strip().lower()),
        ("policy_cell", str(row.get("policy_cell") or "").strip().lower() or None),
        ("xi", str(row.get("xi") or "").strip()),
        ("z", str(row.get("z") or "").strip()),
    ]
    for field, row_value in checks:
        ov = overlay.get(field)
        if ov is None:
            continue
        ov_norm = str(ov).strip().lower() if field in {"family", "anchor", "homeostat_mode", "policy_cell"} else str(ov).strip()
        rv_norm = str(row_value).strip().lower() if field in {"family", "anchor", "homeostat_mode", "policy_cell"} else str(row_value).strip()
        if ov_norm != rv_norm:
            return False
    return True


def _select_overlay_for_row(row: dict[str, Any], overlays: list[dict[str, Any]]) -> dict[str, Any] | None:
    matches = [ov for ov in overlays if _overlay_matches_row(ov, row)]
    if not matches:
        return None
    matches = sorted(
        matches,
        key=lambda ov: (
            int(ov.get("priority") or 999),
            -sum(1 for k in ("family", "anchor", "homeostat_mode", "policy_cell", "xi", "z") if ov.get(k) is not None),
            str(ov.get("source_type") or ""),
            str(ov.get("source_path") or ""),
        ),
    )
    best = matches[0]
    conflicting = [
        ov
        for ov in matches[1:]
        if (
            str(ov.get("strict_status") or "") != str(best.get("strict_status") or "")
            or str(ov.get("lane_regime_class") or "") != str(best.get("lane_regime_class") or "")
        )
        and int(ov.get("priority") or 999) == int(best.get("priority") or 999)
    ]
    if conflicting:
        raise ValueError(
            "Conflicting overlay labels at same priority for row="
            f"{row.get('lane_run_context_key') or row.get('lane_run_key')}: "
            f"best={best} conflicting={conflicting[:3]}"
        )
    return best


def _atlas_lookup(
    row: dict[str, Any],
    atlas_map: dict[tuple[str, str, str, str, str], dict[str, Any]],
    *,
    allow_cross_mode_fallback: bool,
) -> dict[str, Any] | None:
    fam = str(row.get("family") or "").strip().lower()
    anc = str(row.get("anchor") or "").strip().lower()
    xi = str(row.get("xi") or "").strip()
    z = str(row.get("z") or "").strip()
    mode = str(row.get("homeostat_mode") or "").strip().lower()
    exact = atlas_map.get((fam, anc, xi, z, mode))
    if exact is not None:
        return exact
    if not allow_cross_mode_fallback:
        return None
    for k_mode in ("domain", "off"):
        found = atlas_map.get((fam, anc, xi, z, k_mode))
        if found is not None:
            return found
    return None


def _label_context_status(atlas_row: dict[str, Any] | None) -> str:
    if atlas_row is None:
        return "missing_label"

    row_origin = str(atlas_row.get("row_origin") or "")
    strict = str(atlas_row.get("strict_status") or "")
    regime = str(atlas_row.get("lane_regime_class") or "")

    if row_origin == "edge_context" or strict.startswith("NA") or regime == "NA":
        return "na_context"

    if regime in {"sustained_single_episode", "no_feedback_regime"} and strict in {"2/2", "0/2"}:
        return "deterministic"

    if strict == "1/2" or regime in {"brief_single_episode", "multi_episode_intermittent"}:
        return "ambiguous"

    return "unresolved"


def _apply_training_inclusion_policy(row: dict[str, Any], policy: dict[str, Any]) -> tuple[bool, str]:
    norm = (policy.get("normative_rules") or {})
    contract = norm.get("canonical_training_row_contract") or {}
    required = list(contract.get("required_fields") or [])

    if str(row.get("label_context_status") or "") == "missing_label":
        return (False, "missing_label")

    missing = [k for k in required if row.get(k) is None]
    if missing:
        return (False, f"missing_required_fields:{','.join(missing)}")

    lane_regime_class = str(row.get("lane_regime_class") or "")
    include = set(str(x) for x in (norm.get("include_lane_regime_class") or []))
    if lane_regime_class not in include:
        return (False, "non_primary_label")

    ctx = str(row.get("label_context_status") or "")
    allowed_ctx = set(str(x) for x in (norm.get("allow_label_context_status") or []))
    if ctx not in allowed_ctx:
        return (False, f"label_context_not_allowed:{ctx}")

    excluded_tags = set(str(x) for x in (norm.get("exclude_if_any_tag_present") or []))
    row_tags = set(str(x) for x in (row.get("atlas_tags") or []))
    hit = sorted(excluded_tags & row_tags)
    if hit:
        return (False, f"excluded_tag:{','.join(hit)}")

    return (True, "included")


def _apply_assessment_enrichment(
    prepare_run_rows: list[dict[str, Any]],
    *,
    atlas_map: dict[tuple[str, str, str, str, str], dict[str, Any]],
    overlay_rows: list[dict[str, Any]],
    allow_cross_mode_atlas_fallback: bool,
    inclusion_policy: dict[str, Any],
    taxonomy_policy: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    tax_map_rows = ((taxonomy_policy.get("normative_rules") or {}).get("taxonomy_to_band_map") or [])
    score_values = ((taxonomy_policy.get("normative_rules") or {}).get("score_band_numeric_values") or {})
    tax_map: dict[str, dict[str, Any]] = {}
    for m in tax_map_rows:
        if not isinstance(m, dict):
            continue
        src = str(m.get("source_taxonomy_class") or "")
        if src:
            tax_map[src] = m

    out_rows: list[dict[str, Any]] = []
    exclusion_counts: Counter[str] = Counter()
    missing_label_rows: list[str] = []
    label_source_counts: Counter[str] = Counter()

    for base in prepare_run_rows:
        row = dict(base)
        overlay = _select_overlay_for_row(row, overlay_rows)
        if overlay is not None:
            row["atlas_row_origin"] = str(overlay.get("row_origin") or "")
            row["atlas_primary_class"] = overlay.get("atlas_primary_class")
            row["atlas_tags"] = list(overlay.get("atlas_tags") or [])
            row["strict_status"] = str(overlay.get("strict_status") or "")
            row["lane_regime_class"] = str(overlay.get("lane_regime_class") or "")
            row["label_source"] = str(overlay.get("source_type") or "")
            row["label_source_path"] = str(overlay.get("source_path") or "")
            if overlay.get("reference_a2_primary_class") is not None:
                row["reference_a2_primary_class"] = overlay.get("reference_a2_primary_class")
            if overlay.get("d0_bucket") is not None:
                row["d0_bucket"] = overlay.get("d0_bucket")
            if overlay.get("d0_decision") is not None:
                row["d0_decision"] = overlay.get("d0_decision")
            label_source_counts[str(overlay.get("source_type") or "overlay")] += 1
            lctx = _label_context_status(row)
        else:
            arow = _atlas_lookup(
                row,
                atlas_map,
                allow_cross_mode_fallback=allow_cross_mode_atlas_fallback,
            )
            row["atlas_row_origin"] = str(arow.get("row_origin")) if arow else None
            row["atlas_primary_class"] = str(arow.get("atlas_primary_class")) if arow else None
            row["atlas_tags"] = list(arow.get("atlas_tags") or []) if arow else []
            row["strict_status"] = str(arow.get("strict_status")) if arow else None
            row["lane_regime_class"] = str(arow.get("lane_regime_class")) if arow else None
            row["label_source"] = "atlas"
            row["label_source_path"] = None
            label_source_counts["atlas"] += 1 if arow is not None else 0
            lctx = _label_context_status(arow)
            if arow is None:
                missing_label_rows.append(str(row.get("lane_run_context_key") or row.get("lane_run_key") or ""))

        row["label_context_status"] = lctx

        eligible, reason = _apply_training_inclusion_policy(row, inclusion_policy)
        row["p1_training_eligible_v1"] = bool(eligible)
        row["p1_training_exclusion_reason"] = reason
        if not eligible:
            exclusion_counts[reason] += 1

        src_class = str(row.get("atlas_primary_class") or "")
        mapped = tax_map.get(src_class)
        if mapped is not None:
            band = str(mapped.get("target_score_band") or "")
            row["p2_source_score_band"] = band
            row["p2_source_score_value"] = score_values.get(band)
            row["p2_source_score_rank"] = mapped.get("deterministic_rank")
        else:
            row["p2_source_score_band"] = None
            row["p2_source_score_value"] = None
            row["p2_source_score_rank"] = None

        out_rows.append(row)

    audit = {
        "rows_total": len(out_rows),
        "rows_p1_eligible": sum(1 for r in out_rows if bool(r.get("p1_training_eligible_v1"))),
        "rows_p1_excluded": sum(1 for r in out_rows if not bool(r.get("p1_training_eligible_v1"))),
        "p1_exclusion_counts": dict(exclusion_counts),
        "missing_label_rows": missing_label_rows,
        "label_source_counts": dict(label_source_counts),
    }
    return out_rows, audit


def _assessment_label_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    lane_rows: dict[str, dict[str, Any]] = {}
    for row in rows:
        lane_key = str(row.get("lane_context_key") or row.get("lane_key") or "")
        if lane_key and lane_key not in lane_rows:
            lane_rows[lane_key] = row

    execute_lane = [
        r
        for r in lane_rows.values()
        if str(r.get("atlas_row_origin") or "").startswith("execute")
        or str(r.get("strict_status") or "") in {"2/2", "1/2", "0/2"}
    ]
    strict_counts = Counter(str(r.get("strict_status") or "NA") for r in execute_lane)
    regime_counts = Counter(str(r.get("lane_regime_class") or "NA") for r in execute_lane)
    class_counts = Counter(str(r.get("atlas_primary_class") or "NA") for r in lane_rows.values())
    row_origin_counts = Counter(str(r.get("atlas_row_origin") or "NA") for r in lane_rows.values())
    label_source_counts = Counter(str(r.get("label_source") or "NA") for r in lane_rows.values())

    return {
        "lane_rows_total": len(lane_rows),
        "execute_lane_rows_total": len(execute_lane),
        "strict_status_counts_execute_lane": dict(strict_counts),
        "lane_regime_class_counts_execute_lane": dict(regime_counts),
        "atlas_primary_class_counts_lane_level": dict(class_counts),
        "atlas_row_origin_counts_lane_level": dict(row_origin_counts),
        "label_source_counts_lane_level": dict(label_source_counts),
    }


def _load_delta_map(path: Path, *, default_family: str) -> dict[tuple[str, str, str, str], dict[str, Any]]:
    payload = _read_json(path)
    rows = None
    if isinstance(payload.get("outputs"), dict):
        rows = (payload.get("outputs") or {}).get("per_cell_rows")
    if rows is None:
        rows = payload.get("per_cell_rows")
    if not isinstance(rows, list):
        raise ValueError(f"Delta payload missing per_cell_rows list: {path}")

    out: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for raw in rows:
        if not isinstance(raw, dict):
            continue
        family = str(raw.get("family") or raw.get("family_label") or default_family).strip().lower()
        anchor = str(raw.get("anchor") or "").strip().lower()
        xi = _normalize_xz(raw.get("xi") or "0")
        z = _normalize_xz(raw.get("z") or "0")
        key = (family, anchor, xi, z)

        flat: dict[str, Any] = {
            "delta_non_empty_count": raw.get("delta_non_empty_count"),
            "delta_exec_eligible_fraction_mean": raw.get("delta_exec_eligible_fraction_mean"),
            "delta_packet_admissible_fraction_mean": raw.get("delta_packet_admissible_fraction_mean"),
            "delta_first_exec_eligible_step_mean": raw.get("delta_first_exec_eligible_step_mean"),
            "delta_support_shape_score": raw.get("support_shape_score"),
            "delta_coupling_support_reorg_score": raw.get("coupling_support_reorg_score"),
            "delta_prepare_dynamics_shift_score": raw.get("prepare_dynamics_shift_score"),
            "delta_regularization_shift_score": raw.get("regularization_shift_score"),
            "delta_support_shape_label": raw.get("support_shape_label"),
            "delta_coupling_support_label": raw.get("coupling_support_label"),
            "delta_prepare_dynamics_label": raw.get("prepare_dynamics_label"),
            "delta_regularization_label": raw.get("regularization_label"),
            "delta_decision_note": raw.get("decision_note"),
        }

        for k, v in (raw.get("delta_feature_values_mean") or {}).items():
            flat[f"delta_mean_{k}"] = v
        for k, v in (raw.get("delta_feature_values_rel_mean") or {}).items():
            flat[f"delta_rel_{k}"] = v
        for k, v in (raw.get("delta_reg_abs_mean") or {}).items():
            flat[f"delta_reg_abs_{k}"] = v

        if key in out:
            raise ValueError(f"Duplicate delta key in payload: {key}")
        out[key] = flat

    return out


def _apply_delta_enrichment(
    run_rows: list[dict[str, Any]],
    *,
    delta_map: dict[tuple[str, str, str, str], dict[str, Any]],
    allow_partial_inputs: bool,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_rows: list[dict[str, Any]] = []
    unmatched: list[str] = []

    for base in run_rows:
        row = dict(base)
        key = (str(base["family"]), str(base["anchor"]), str(base["xi"]), str(base["z"]))
        d = delta_map.get(key)
        if d is None:
            unmatched.append(str(row.get("lane_run_context_key") or row.get("lane_run_key") or ""))
            row["has_delta_match"] = False
            out_rows.append(row)
            continue
        row.update(d)
        row["has_delta_match"] = True
        out_rows.append(row)

    if unmatched and (not allow_partial_inputs):
        raise ValueError(
            "Fail-closed: delta enrichment missing matched per_cell rows for "
            f"{len(unmatched)} run rows; sample={unmatched[:5]}"
        )

    audit = {
        "rows_total": len(out_rows),
        "rows_with_delta_match": sum(1 for r in out_rows if bool(r.get("has_delta_match"))),
        "rows_without_delta_match": sum(1 for r in out_rows if not bool(r.get("has_delta_match"))),
        "unmatched_lane_run_keys": unmatched,
    }
    return out_rows, audit


def _assert_pre_execute_surface(rows: list[dict[str, Any]], dataset_name: str) -> None:
    bad: list[tuple[str, str]] = []
    for row in rows:
        for key in PRE_EXEC_FORBIDDEN_FIELDS:
            if key in row and row.get(key) is not None:
                bad.append((str(row.get("lane_run_context_key") or row.get("lane_run_key") or ""), key))
                if len(bad) >= 10:
                    break
        if len(bad) >= 10:
            break
    if bad:
        raise ValueError(f"Pre-execute misuse guard violated in {dataset_name}: sample={bad}")


def _make_dataset_payload(
    *,
    schema_id: str,
    dataset_name: str,
    mode: str,
    run_rows: list[dict[str, Any]],
    lane_rows: list[dict[str, Any]],
    feature_manifest: list[dict[str, Any]],
    portable_core_features: list[str],
    policy_refs: dict[str, dict[str, Any]],
    input_refs: dict[str, Any],
    audits: dict[str, Any],
    support_summary: dict[str, Any],
    join_integrity: dict[str, Any],
    leakage_compliance: dict[str, Any],
) -> dict[str, Any]:
    feature_keys = sorted({m["feature_name"] for m in feature_manifest})

    payload: dict[str, Any] = {
        "schema_id": schema_id,
        "dataset_name": dataset_name,
        "mode": mode,
        "generated_at_utc": _now_utc(),
        "policies": {
            k: {
                "policy_id": str((v.get("policy_id") or "")),
                "schema_id": str((v.get("schema_id") or "")),
                "version": v.get("version"),
                "content_hash_sha256": v.get("content_hash_sha256"),
            }
            for k, v in policy_refs.items()
        },
        "inputs": input_refs,
        "portable_core": {
            "feature_names": portable_core_features,
            "support_diagnostics_profile": support_summary.get("active_profile"),
        },
        "current_calibration_enrichments": {
            "feature_names": sorted(
                [
                    m["feature_name"]
                    for m in feature_manifest
                    if str(m.get("layer")) == "current_calibration_enrichments"
                ]
            )
        },
        "rerun_aggregation_policy": {
            "primary_unit": "run_rows",
            "lane_level_materialization": "mean_numeric_any_warning_union_reason_codes",
            "lane_key": ["family", "anchor", "xi", "z"],
            "lane_context_key": ["family", "anchor", "xi", "z", "homeostat_mode", "policy_cell"],
            "lane_run_key": ["family", "anchor", "xi", "z", "rerun"],
            "lane_run_context_key": ["family", "anchor", "xi", "z", "homeostat_mode", "policy_cell", "rerun"],
        },
        "counts": {
            "run_rows": len(run_rows),
            "lane_rows": len(lane_rows),
            "features": len(feature_keys),
        },
        "feature_manifest": feature_manifest,
        "missingness": {
            "run_rows": _compute_missingness(run_rows, feature_keys),
            "lane_rows": _compute_missingness(lane_rows, feature_keys),
        },
        "support_distance_diagnostics": support_summary,
        "join_integrity": join_integrity,
        "leakage_compliance": leakage_compliance,
        "audits": audits,
        "run_rows": run_rows,
        "lane_rows": lane_rows,
    }
    return payload


def _build_summary_md(
    *,
    out_root: Path,
    datasets: dict[str, dict[str, Any]],
    policy_refs: dict[str, dict[str, Any]],
) -> str:
    lines: list[str] = []
    lines.append("# p24g_predictive_feature_dataset_build_v1")
    lines.append("")
    lines.append(f"- generated_at_utc: {_now_utc()}")
    lines.append(f"- out_root: `{_rel(out_root)}`")
    lines.append("")
    lines.append("## Active policies")
    for k, v in policy_refs.items():
        lines.append(
            f"- {k}: `{v.get('policy_id')}` (schema=`{v.get('schema_id')}`, version={v.get('version')}, hash=`{v.get('content_hash_sha256')}`)"
        )
    lines.append("")

    for name, payload in datasets.items():
        counts = payload.get("counts") or {}
        support = payload.get("support_distance_diagnostics") or {}
        join = payload.get("join_integrity") or {}
        leak = payload.get("leakage_compliance") or {}
        lines.append(f"## Dataset: {name}")
        lines.append(f"- schema_id: `{payload.get('schema_id')}`")
        lines.append(f"- run_rows: {counts.get('run_rows')} | lane_rows: {counts.get('lane_rows')} | features: {counts.get('features')}")
        lines.append(
            f"- join_integrity: unique_lane_run_keys={join.get('unique_lane_run_keys')} duplicate_lane_run_key_count={join.get('duplicate_lane_run_key_count')} "
            f"| unique_lane_run_context_keys={join.get('unique_lane_run_context_keys')} duplicate_lane_run_context_key_count={join.get('duplicate_lane_run_context_key_count')}"
        )
        lines.append(
            f"- leakage_compliance: declaration={leak.get('declaration')} forbidden_field_violations={leak.get('forbidden_field_violations')}"
        )
        lines.append(
            f"- support_profile: `{support.get('active_profile')}` | training_p95_nn_distance: {support.get('training_p95_nn_distance')}"
        )
        lines.append("- support diagnostics by family+anchor:")
        lines.append("")
        lines.append("| family | anchor | rows | warnings | advisory_only | warning_fraction | mean_nn_distance | max_nn_distance |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        for r in support.get("by_family_anchor") or []:
            lines.append(
                "| "
                + f"{r.get('family')} | {r.get('anchor')} | {r.get('rows')} | {r.get('warnings')} | {r.get('advisory_only')} | "
                + f"{r.get('warning_fraction')} | {r.get('mean_nn_distance')} | {r.get('max_nn_distance')} |"
            )
        lines.append("")

    lines.append("## Note")
    lines.append("- Pre-execute datasets explicitly preserve `distribution_shift_warning` and `advisory_only` so high-score-supported and high-score-advisory cases remain separable downstream.")
    lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode", choices=["all", "prepare", "delta", "assessment"], default="all")

    ap.add_argument(
        "--prepare-summary-glob",
        action="append",
        default=[],
        help="Glob(s) for prepare summary JSONs used for prepare dataset and support reference (repeatable).",
    )
    ap.add_argument(
        "--delta-prepare-summary-glob",
        action="append",
        default=[],
        help="Glob(s) for prepare summary JSONs used to build delta dataset target rows (repeatable).",
    )

    ap.add_argument("--atlas-json", default=None, help="Atlas JSON for assessment enrichment.")
    ap.add_argument(
        "--atlas-default-homeostat-mode",
        default="domain",
        choices=["domain", "off"],
        help="Default homeostat mode to assign atlas rows when mode is absent in atlas payload.",
    )
    ap.add_argument(
        "--allow-cross-mode-atlas-fallback",
        action="store_true",
        help="Allow atlas lookup across homeostat modes when exact mode-key label is missing.",
    )
    ap.add_argument(
        "--execute-compare-json",
        action="append",
        default=[],
        help="Optional execute-compare JSON(s) used as assessment label overlays (repeatable).",
    )
    ap.add_argument(
        "--execute-compare-homeostat-mode",
        default="off",
        choices=["domain", "off"],
        help="Homeostat mode assigned to execute-compare overlay rows.",
    )
    ap.add_argument(
        "--c-policy-synthesis-json",
        action="append",
        default=[],
        help="Optional 24F-C policy-synthesis JSON(s) used as assessment label overlays (repeatable).",
    )
    ap.add_argument(
        "--c-policy-homeostat-mode",
        default="domain",
        choices=["domain", "off"],
        help="Homeostat mode assigned to C-policy overlay rows.",
    )
    ap.add_argument(
        "--d0-tuple-ledger-json",
        action="append",
        default=[],
        help="Optional 24F-D0 tuple-ledger JSON(s) used as assessment label overlays (repeatable).",
    )
    ap.add_argument(
        "--d0-homeostat-mode",
        default="domain",
        choices=["domain", "off"],
        help="Homeostat mode assigned to D0 tuple overlay rows.",
    )
    ap.add_argument("--delta-json", default=None, help="Delta compare JSON for prepare+delta enrichment.")
    ap.add_argument("--delta-default-family", default="cell1", help="Fallback family label for delta rows lacking explicit family.")

    ap.add_argument("--case-name-parser-config", default=None, help="Explicit parser config JSON for non-canonical case names.")
    ap.add_argument("--default-homeostat-mode", default="domain", choices=["domain", "off"])
    ap.add_argument("--enforce-policy-enums", action="store_true", help="Fail if family/anchor outside policy enums.")

    ap.add_argument("--shift-profile", default="strict", help="Shift profile name (default strict).")
    ap.add_argument("--allow-partial-inputs", action="store_true", help="Override fail-closed behavior (logged in artifacts).")

    ap.add_argument("--training-inclusion-policy", default=DEFAULT_POLICIES["training_inclusion"])
    ap.add_argument("--taxonomy-score-policy", default=DEFAULT_POLICIES["taxonomy_score"])
    ap.add_argument("--shift-threshold-policy", default=DEFAULT_POLICIES["shift_threshold"])
    ap.add_argument("--categorical-encoding-policy", default=DEFAULT_POLICIES["categorical_encoding"])
    ap.add_argument("--probability-band-policy", default=DEFAULT_POLICIES["probability_band"])

    ap.add_argument("--out-root", default=DEFAULT_OUT)
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(f"Output root exists and is non-empty: {out_root}. Use --allow-overwrite.")
    reports.mkdir(parents=True, exist_ok=True)

    policy_refs: dict[str, dict[str, Any]] = {
        "training_inclusion": _read_json((ROOT / args.training_inclusion_policy).resolve()),
        "taxonomy_score": _read_json((ROOT / args.taxonomy_score_policy).resolve()),
        "shift_threshold": _read_json((ROOT / args.shift_threshold_policy).resolve()),
        "categorical_encoding": _read_json((ROOT / args.categorical_encoding_policy).resolve()),
        "probability_band": _read_json((ROOT / args.probability_band_policy).resolve()),
    }

    lane_norm_policy = (
        ((policy_refs["training_inclusion"].get("normative_rules") or {}).get("lane_key_normalization")) or {}
    )

    shift_norm = policy_refs["shift_threshold"].get("normative_rules") or {}
    supported_profiles = set(str(x) for x in (shift_norm.get("supported_profiles") or []))
    if args.shift_profile not in supported_profiles:
        raise ValueError(f"Unsupported --shift-profile={args.shift_profile}; supported={sorted(supported_profiles)}")

    parser_cfg = None
    if args.case_name_parser_config:
        parser_cfg = _load_parser_config((ROOT / args.case_name_parser_config).resolve())

    prepare_summary_paths = _expand_globs(args.prepare_summary_glob)
    delta_prepare_summary_paths = _expand_globs(args.delta_prepare_summary_glob)

    if args.mode in {"all", "prepare", "assessment"} and not prepare_summary_paths:
        raise ValueError("No prepare summaries resolved. Provide --prepare-summary-glob for mode prepare/assessment/all.")
    if args.mode in {"all", "delta"} and not delta_prepare_summary_paths:
        raise ValueError("No delta prepare summaries resolved. Provide --delta-prepare-summary-glob for mode delta/all.")
    if args.mode in {"all", "assessment"}:
        has_assessment_label_source = bool(args.atlas_json) or bool(args.execute_compare_json) or bool(args.c_policy_synthesis_json) or bool(args.d0_tuple_ledger_json)
        if not has_assessment_label_source:
            raise ValueError(
                "assessment dataset requested but no label source provided. Supply --atlas-json and/or "
                "--execute-compare-json/--c-policy-synthesis-json/--d0-tuple-ledger-json."
            )

    portable_core_features = list(shift_norm.get("required_portable_core_features") or [])

    datasets_out: dict[str, dict[str, Any]] = {}

    # Reference prepare rows (A2 in current 24G flow) used for support-distance diagnostics.
    reference_prepare_rows: list[dict[str, Any]] = []
    reference_prepare_audit: dict[str, Any] = {}

    if prepare_summary_paths:
        reference_prepare_rows, reference_prepare_audit = _build_prepare_rows(
            prepare_summary_paths,
            parser_cfg=parser_cfg,
            lane_norm_policy=lane_norm_policy,
            default_homeostat_mode=args.default_homeostat_mode,
            enforce_policy_enums=args.enforce_policy_enums,
            allow_partial_inputs=args.allow_partial_inputs,
        )
        _add_context_encoding_features(reference_prepare_rows)
        _add_family_relative_z_features(
            reference_prepare_rows,
            feature_keys=[
                "C_mass",
                "C_max",
                "Rg_C",
                "p2r_C",
                "Hn_C",
                "gradC_rms",
                "T_rb_rms",
                "rb_vs_grad",
                "prepare_late_decay_ratio",
                "prepare_oscillation_sign_changes_norm",
            ],
        )

    support_ref = _build_support_reference(
        reference_prepare_rows if reference_prepare_rows else [],
        required_features=portable_core_features,
    )

    # Dataset 1: prepare-only.
    if args.mode in {"all", "prepare"}:
        if not reference_prepare_rows:
            raise ValueError("prepare dataset requested but no prepare rows were built.")

        prepare_rows = [dict(r) for r in reference_prepare_rows]
        support_summary_prepare = _apply_shift_diagnostics(
            prepare_rows,
            shift_policy=policy_refs["shift_threshold"],
            profile=args.shift_profile,
            support_ref=support_ref,
        )
        _assert_pre_execute_surface(prepare_rows, "prepare")
        prepare_lane_rows = _aggregate_lane_rows(prepare_rows)

        feature_manifest = _build_feature_manifest(prepare_rows, portable_core=portable_core_features)
        payload = _make_dataset_payload(
            schema_id="p24g_prepare_feature_dataset_v1",
            dataset_name="prepare",
            mode="pre_execute_forecast",
            run_rows=prepare_rows,
            lane_rows=prepare_lane_rows,
            feature_manifest=feature_manifest,
            portable_core_features=portable_core_features,
            policy_refs=policy_refs,
            input_refs={
                "prepare_summary_globs": args.prepare_summary_glob,
                "resolved_prepare_summaries": [_rel(p) for p in prepare_summary_paths],
                "allow_partial_inputs": bool(args.allow_partial_inputs),
                "shift_profile": args.shift_profile,
            },
            audits={
                "prepare_build_audit": reference_prepare_audit,
            },
            support_summary=support_summary_prepare,
            join_integrity=_join_integrity_summary(prepare_rows),
            leakage_compliance=_leakage_compliance_summary(prepare_rows, mode="pre_execute_forecast"),
        )
        datasets_out["prepare"] = payload

        _write_json(reports / "p24g_prepare_feature_dataset_v1.json", payload)
        _write_jsonl(reports / "p24g_prepare_feature_run_rows_v1.jsonl", prepare_rows)
        _write_jsonl(reports / "p24g_prepare_feature_lane_rows_v1.jsonl", prepare_lane_rows)

    # Dataset 2: prepare+delta.
    if args.mode in {"all", "delta"}:
        if not args.delta_json:
            raise ValueError("delta dataset requested but --delta-json is missing.")

        delta_rows_raw, delta_prepare_audit = _build_prepare_rows(
            delta_prepare_summary_paths,
            parser_cfg=parser_cfg,
            lane_norm_policy=lane_norm_policy,
            default_homeostat_mode=args.default_homeostat_mode,
            enforce_policy_enums=args.enforce_policy_enums,
            allow_partial_inputs=args.allow_partial_inputs,
        )
        _add_context_encoding_features(delta_rows_raw)
        _add_family_relative_z_features(
            delta_rows_raw,
            feature_keys=[
                "C_mass",
                "C_max",
                "Rg_C",
                "p2r_C",
                "Hn_C",
                "gradC_rms",
                "T_rb_rms",
                "rb_vs_grad",
                "prepare_late_decay_ratio",
                "prepare_oscillation_sign_changes_norm",
            ],
        )

        delta_map = _load_delta_map((ROOT / args.delta_json).resolve(), default_family=args.delta_default_family)
        delta_rows, delta_enrich_audit = _apply_delta_enrichment(
            delta_rows_raw,
            delta_map=delta_map,
            allow_partial_inputs=args.allow_partial_inputs,
        )

        # Use prepare reference if available; fallback to self-reference for portability.
        effective_ref = support_ref if support_ref.get("n_reference_rows") else _build_support_reference(
            delta_rows,
            required_features=portable_core_features,
        )
        support_summary_delta = _apply_shift_diagnostics(
            delta_rows,
            shift_policy=policy_refs["shift_threshold"],
            profile=args.shift_profile,
            support_ref=effective_ref,
        )
        _assert_pre_execute_surface(delta_rows, "prepare+delta")
        delta_lane_rows = _aggregate_lane_rows(delta_rows)

        feature_manifest_delta = _build_feature_manifest(delta_rows, portable_core=portable_core_features)
        payload_delta = _make_dataset_payload(
            schema_id="p24g_prepare_delta_feature_dataset_v1",
            dataset_name="prepare_delta",
            mode="pre_execute_forecast",
            run_rows=delta_rows,
            lane_rows=delta_lane_rows,
            feature_manifest=feature_manifest_delta,
            portable_core_features=portable_core_features,
            policy_refs=policy_refs,
            input_refs={
                "delta_prepare_summary_globs": args.delta_prepare_summary_glob,
                "resolved_delta_prepare_summaries": [_rel(p) for p in delta_prepare_summary_paths],
                "delta_json": _rel((ROOT / args.delta_json).resolve()),
                "delta_default_family": args.delta_default_family,
                "allow_partial_inputs": bool(args.allow_partial_inputs),
                "shift_profile": args.shift_profile,
                "support_reference": "prepare_dataset" if support_ref.get("n_reference_rows") else "self",
            },
            audits={
                "delta_prepare_build_audit": delta_prepare_audit,
                "delta_enrichment_audit": delta_enrich_audit,
                "delta_contract": {
                    "sign_convention": "target_minus_baseline",
                    "target_dataset": "delta_prepare_summary_globs",
                    "baseline_dataset": "delta_json comparator baseline",
                    "requires_baseline_match": True,
                },
            },
            support_summary=support_summary_delta,
            join_integrity=_join_integrity_summary(delta_rows),
            leakage_compliance=_leakage_compliance_summary(delta_rows, mode="pre_execute_forecast"),
        )
        datasets_out["prepare_delta"] = payload_delta

        _write_json(reports / "p24g_prepare_delta_feature_dataset_v1.json", payload_delta)
        _write_jsonl(reports / "p24g_prepare_delta_feature_run_rows_v1.jsonl", delta_rows)
        _write_jsonl(reports / "p24g_prepare_delta_feature_lane_rows_v1.jsonl", delta_lane_rows)

    # Dataset 3: prepare+execute assessment.
    if args.mode in {"all", "assessment"}:
        if not reference_prepare_rows:
            raise ValueError("assessment dataset requested but no prepare rows were built.")

        atlas_map: dict[tuple[str, str, str, str, str], dict[str, Any]] = {}
        if args.atlas_json:
            atlas_map = _load_atlas_map(
                (ROOT / args.atlas_json).resolve(),
                default_homeostat_mode=args.atlas_default_homeostat_mode,
            )

        execute_compare_paths = _expand_globs(args.execute_compare_json)
        c_policy_paths = _expand_globs(args.c_policy_synthesis_json)
        d0_tuple_paths = _expand_globs(args.d0_tuple_ledger_json)
        overlay_rows: list[dict[str, Any]] = []
        if execute_compare_paths:
            overlay_rows.extend(
                _build_execute_compare_overlays(
                    execute_compare_paths,
                    homeostat_mode=args.execute_compare_homeostat_mode,
                )
            )
        if c_policy_paths:
            overlay_rows.extend(
                _build_c_policy_overlays(
                    c_policy_paths,
                    homeostat_mode=args.c_policy_homeostat_mode,
                )
            )
        if d0_tuple_paths:
            overlay_rows.extend(
                _build_d0_tuple_overlays(
                    d0_tuple_paths,
                    homeostat_mode=args.d0_homeostat_mode,
                )
            )

        assessment_rows, assessment_audit = _apply_assessment_enrichment(
            reference_prepare_rows,
            atlas_map=atlas_map,
            overlay_rows=overlay_rows,
            allow_cross_mode_atlas_fallback=bool(args.allow_cross_mode_atlas_fallback),
            inclusion_policy=policy_refs["training_inclusion"],
            taxonomy_policy=policy_refs["taxonomy_score"],
        )

        support_summary_assessment = _apply_shift_diagnostics(
            assessment_rows,
            shift_policy=policy_refs["shift_threshold"],
            profile=args.shift_profile,
            support_ref=support_ref,
        )
        assessment_lane_rows = _aggregate_lane_rows(assessment_rows)

        feature_manifest_assessment = _build_feature_manifest(assessment_rows, portable_core=portable_core_features)
        payload_assessment = _make_dataset_payload(
            schema_id="p24g_prepare_execute_assessment_dataset_v1",
            dataset_name="prepare_execute_assessment",
            mode="post_execute_assessment",
            run_rows=assessment_rows,
            lane_rows=assessment_lane_rows,
            feature_manifest=feature_manifest_assessment,
            portable_core_features=portable_core_features,
            policy_refs=policy_refs,
            input_refs={
                "prepare_summary_globs": args.prepare_summary_glob,
                "resolved_prepare_summaries": [_rel(p) for p in prepare_summary_paths],
                "atlas_json": _rel((ROOT / args.atlas_json).resolve()) if args.atlas_json else None,
                "atlas_default_homeostat_mode": args.atlas_default_homeostat_mode,
                "allow_cross_mode_atlas_fallback": bool(args.allow_cross_mode_atlas_fallback),
                "execute_compare_jsons": [_rel(p) for p in execute_compare_paths],
                "execute_compare_homeostat_mode": args.execute_compare_homeostat_mode,
                "c_policy_synthesis_jsons": [_rel(p) for p in c_policy_paths],
                "c_policy_homeostat_mode": args.c_policy_homeostat_mode,
                "d0_tuple_ledger_jsons": [_rel(p) for p in d0_tuple_paths],
                "d0_homeostat_mode": args.d0_homeostat_mode,
                "allow_partial_inputs": bool(args.allow_partial_inputs),
                "shift_profile": args.shift_profile,
            },
            audits={
                "prepare_build_audit": reference_prepare_audit,
                "assessment_enrichment_audit": assessment_audit,
                "assessment_overlay_sources": {
                    "execute_compare_count": len(execute_compare_paths),
                    "c_policy_count": len(c_policy_paths),
                    "d0_tuple_count": len(d0_tuple_paths),
                    "overlay_rows_total": len(overlay_rows),
                },
                "assessment_label_summary": _assessment_label_summary(assessment_rows),
            },
            support_summary=support_summary_assessment,
            join_integrity=_join_integrity_summary(assessment_rows),
            leakage_compliance=_leakage_compliance_summary(assessment_rows, mode="post_execute_assessment"),
        )
        datasets_out["prepare_execute_assessment"] = payload_assessment

        _write_json(reports / "p24g_prepare_execute_assessment_dataset_v1.json", payload_assessment)
        _write_jsonl(reports / "p24g_prepare_execute_assessment_run_rows_v1.jsonl", assessment_rows)
        _write_jsonl(reports / "p24g_prepare_execute_assessment_lane_rows_v1.jsonl", assessment_lane_rows)

    summary_md = _build_summary_md(out_root=out_root, datasets=datasets_out, policy_refs=policy_refs)
    _write_text(reports / "p24g_predictive_feature_dataset_build_v1.md", summary_md)

    manifest = {
        "schema_id": "p24g_predictive_feature_dataset_build_manifest_v1",
        "generated_at_utc": _now_utc(),
        "out_root": _rel(out_root),
        "datasets_emitted": sorted(datasets_out.keys()),
        "artifacts": sorted(_rel(p) for p in reports.iterdir() if p.is_file()),
    }
    _write_json(reports / "p24g_predictive_feature_dataset_build_manifest_v1.json", manifest)

    print(f"out_root={out_root}")
    for name, payload in sorted(datasets_out.items()):
        counts = payload.get("counts") or {}
        print(f"dataset={name} run_rows={counts.get('run_rows')} lane_rows={counts.get('lane_rows')} features={counts.get('features')}")


if __name__ == "__main__":
    main()
