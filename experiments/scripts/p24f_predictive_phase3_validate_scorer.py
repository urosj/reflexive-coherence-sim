#!/usr/bin/env python3
"""Validate 24G Phase-3 P2a scorer against governance/ranking/bridge checks."""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_MODEL_CARD = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r2/reports/"
    "p24g_organism_lead_scorer_v1.json"
)
DEFAULT_GROUPED_EVAL = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r2/reports/"
    "p24g_organism_lead_scorer_grouped_eval_v1.json"
)
DEFAULT_MODEL_BUNDLE = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r2/reports/"
    "p24g_organism_lead_scorer_model_bundle_v1.json"
)
DEFAULT_TRAIN_ROWS = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r2/reports/"
    "p24g_organism_lead_scorer_training_lane_rows_v1.jsonl"
)
DEFAULT_EXCLUDED_ROWS = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r2/reports/"
    "p24g_organism_lead_scorer_excluded_rows_v1.jsonl"
)
DEFAULT_COMBO = (
    "outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r2/reports/"
    "p24g_p1_p2_combination_compare_v1.json"
)
DEFAULT_P2_MAPPING_POLICY = "experiments/policies/p24g/p24g_p2_taxonomy_to_score_mapping_v1.json"
DEFAULT_PROBABILITY_POLICY = "experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json"
DEFAULT_OUT = "outputs/p22/S24g-phase3-validation-smoke-2026-04-08-r1"


def _now_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected object JSON: {path}")
    return data


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        if isinstance(row, dict):
            out.append(row)
    return out


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _check(ok: bool, details: dict[str, Any], *, on_fail: str = "fail") -> dict[str, Any]:
    if ok:
        status = "pass"
    else:
        status = on_fail
    return {"status": status, "details": details}


def _lane_key(row: dict[str, Any]) -> str:
    lk = str(row.get("lane_context_key") or row.get("lane_key") or "")
    if lk:
        return lk
    fam = str(row.get("family") or "").strip().lower()
    anc = str(row.get("anchor") or "").strip().lower()
    xi = str(row.get("xi") or "").strip().zfill(3)
    z = str(row.get("z") or "").strip().zfill(3)
    mode = str(row.get("homeostat_mode") or "").strip().lower()
    pc = str(row.get("policy_cell") or "").strip().lower() or "na"
    return f"{fam}|{anc}|{xi}|{z}|mode:{mode}|pc:{pc}"


def _topk_indices(scores: np.ndarray, k: int) -> list[int]:
    kk = max(1, min(int(k), int(scores.size)))
    return np.argsort(-scores)[:kk].tolist()


def _jaccard(a: set[int], b: set[int]) -> float:
    inter = len(a.intersection(b))
    union = len(a.union(b))
    return float(inter / union) if union > 0 else 1.0


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model-card-json", default=DEFAULT_MODEL_CARD)
    ap.add_argument("--grouped-eval-json", default=DEFAULT_GROUPED_EVAL)
    ap.add_argument("--model-bundle-json", default=DEFAULT_MODEL_BUNDLE)
    ap.add_argument("--training-rows-jsonl", default=DEFAULT_TRAIN_ROWS)
    ap.add_argument("--excluded-rows-jsonl", default=DEFAULT_EXCLUDED_ROWS)
    ap.add_argument("--combo-json", default=DEFAULT_COMBO)
    ap.add_argument("--p2-mapping-policy", default=DEFAULT_P2_MAPPING_POLICY)
    ap.add_argument("--probability-policy", default=DEFAULT_PROBABILITY_POLICY)
    ap.add_argument("--axis", default="family_anchor", choices=["family", "anchor", "family_anchor"])
    ap.add_argument("--k-values", default="4,6,8,12")
    ap.add_argument("--noise-trials", type=int, default=100)
    ap.add_argument("--noise-sigma-fraction", type=float, default=0.02)
    ap.add_argument("--random-seed", type=int, default=23)
    ap.add_argument("--out-root", default=DEFAULT_OUT)
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()

    model_card = _read_json((ROOT / args.model_card_json).resolve())
    grouped_eval = _read_json((ROOT / args.grouped_eval_json).resolve())
    model_bundle = _read_json((ROOT / args.model_bundle_json).resolve())
    train_rows = _read_jsonl((ROOT / args.training_rows_jsonl).resolve())
    excluded_rows = _read_jsonl((ROOT / args.excluded_rows_jsonl).resolve())
    combo = _read_json((ROOT / args.combo_json).resolve())
    mapping_policy = _read_json((ROOT / args.p2_mapping_policy).resolve())
    probability_policy = _read_json((ROOT / args.probability_policy).resolve())

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(f"Output root exists and non-empty: {out_root}. Use --allow-overwrite.")
    reports.mkdir(parents=True, exist_ok=True)

    selected_model = str(model_card.get("selected_model_id") or "")
    eval_models = (
        (((grouped_eval.get("evaluation") or {}).get("axis_results") or {}).get(args.axis, {})).get("models", {})
    )
    selected_eval = eval_models.get(selected_model) or {}
    oof = np.asarray(selected_eval.get("oof_expected_score") or [], dtype=float)
    if oof.size != len(train_rows):
        raise ValueError(f"OOF size mismatch: {oof.size} vs train_rows={len(train_rows)}")

    lane_keys = [_lane_key(r) for r in train_rows]
    k_values = [int(x.strip()) for x in args.k_values.split(",") if x.strip()]
    if not k_values:
        raise ValueError("No k-values parsed")

    checks: dict[str, Any] = {}

    # 1) Contract lock + exclusion behavior
    holdout_excluded = [r for r in excluded_rows if str(r.get("reason") or "") == "prepare_holdout_excluded_by_contract"]
    holdout_included = [r for r in train_rows if str(r.get("p2_target_source_taxonomy_class") or "") == "prepare_holdout"]
    checks["contract_lock_holdout_exclusion"] = _check(
        len(holdout_included) == 0 and len(holdout_excluded) > 0,
        {
            "prepare_holdout_excluded_count": len(holdout_excluded),
            "prepare_holdout_included_count": len(holdout_included),
            "excluded_reason_counts": dict(Counter(str(r.get("reason") or "unspecified") for r in excluded_rows)),
        },
    )

    checks["no_execute_leakage"] = _check(
        bool(((model_card.get("governance_checks") or {}).get("leakage_check_pass"))),
        {"governance_checks": model_card.get("governance_checks")},
    )

    # 2) Taxonomy remap correctness
    objective_mode = str(
        ((model_card.get("scope") or {}).get("objective_mode"))
        or ((mapping_policy.get("normative_rules") or {}).get("default_objective_mode"))
        or ""
    ).strip()
    policy_map = {
        str(x.get("source_taxonomy_class") or ""): str(x.get("target_score_band") or "")
        for x in ((mapping_policy.get("normative_rules") or {}).get("taxonomy_to_band_map") or [])
        if isinstance(x, dict) and str(x.get("objective_mode") or "") == objective_mode
    }
    source_to_bands_observed: dict[str, set[str]] = defaultdict(set)
    for r in train_rows:
        source_to_bands_observed[str(r.get("p2_target_source_taxonomy_class") or "")].add(
            str(r.get("p2_target_score_band") or "")
        )
    deterministic_ok = all(len(v) == 1 for v in source_to_bands_observed.values())
    policy_consistent = True
    mismatches = []
    for src, bands in source_to_bands_observed.items():
        obs = sorted(bands)[0]
        pol = policy_map.get(src)
        if pol is None or pol != obs:
            policy_consistent = False
            mismatches.append({"source_class": src, "observed_band": obs, "policy_band": pol})
    checks["taxonomy_to_band_deterministic"] = _check(
        deterministic_ok and policy_consistent,
        {
            "objective_mode": objective_mode,
            "source_to_band_counts": {
                src: {
                    "bands": sorted(list(bands)),
                    "n_rows": int(sum(1 for r in train_rows if str(r.get("p2_target_source_taxonomy_class") or "") == src)),
                }
                for src, bands in sorted(source_to_bands_observed.items(), key=lambda kv: kv[0])
            },
            "mismatches": mismatches,
        },
    )

    # 3) Baseline fairness / matched population
    gov = model_card.get("governance_checks") or {}
    checks["baseline_matched_population"] = _check(
        bool(gov.get("matched_eval_population_all_models")),
        {
            "matched_eval_population_all_models": gov.get("matched_eval_population_all_models"),
            "eval_population_support_by_model_family_anchor": gov.get(
                "eval_population_support_by_model_family_anchor"
            ),
            "eligible_lane_rows": gov.get("eligible_lane_rows"),
        },
    )

    # 4) Ranking usefulness by axis (selected vs family_only)
    eval_summary = model_card.get("evaluation_summary") or {}
    selected_by_axis = ((eval_summary.get(selected_model) or {}).get("by_axis") or {})
    family_only_by_axis = ((eval_summary.get("family_only") or {}).get("by_axis") or {})
    axis_cmp = {}
    wins = 0
    losses = 0
    for ax in ["family", "anchor", "family_anchor"]:
        s_use = float((selected_by_axis.get(ax) or {}).get("decision_usefulness_score") or -1e18)
        f_use = float((family_only_by_axis.get(ax) or {}).get("decision_usefulness_score") or -1e18)
        delta = s_use - f_use
        axis_cmp[ax] = {
            "selected_decision_usefulness": s_use,
            "family_only_decision_usefulness": f_use,
            "delta_selected_minus_family_only": delta,
        }
        if delta > 1e-12:
            wins += 1
        elif delta < -1e-12:
            losses += 1
    checks["ranking_usefulness_axis_profile"] = _check(
        wins >= 1,
        {"axis_comparison": axis_cmp, "n_axes_win": wins, "n_axes_loss": losses},
        on_fail="warn",
    )

    # 5) Tree logic sanity
    selected_bundle = model_bundle.get("selected_model") or {}
    tree_export = str(((selected_bundle.get("tree_summary") or {}).get("export_text") or ""))
    tree_lines = [ln for ln in tree_export.splitlines() if ln.strip()]
    tree_head = tree_lines[:20]
    split_features = []
    for ln in tree_lines:
        if "<=" in ln:
            f = ln.split("<=")[0].strip()
            f = f.replace("|---", " ")
            f = f.replace("|", " ")
            f = " ".join(f.split())
            if f:
                split_features.append(f)
    split_counts = dict(Counter(split_features))
    non_portable_splits = [
        f for f in split_features if f not in set(model_card.get("feature_surface", {}).get("portable_core", []))
    ]
    checks["tree_decision_path_sanity"] = _check(
        len(tree_lines) > 0 and len(non_portable_splits) == 0,
        {
            "model_type": selected_bundle.get("model_type"),
            "tree_head_lines": tree_head,
            "split_feature_counts": split_counts,
            "non_portable_split_features": sorted(set(non_portable_splits)),
        },
        on_fail="warn",
    )

    # 6) Band/subset stability (ranking perturbation stability)
    rng = random.Random(int(args.random_seed))
    sigma = float(np.std(oof) * float(args.noise_sigma_fraction))
    perturb_rows = []
    for k in k_values:
        base = set(_topk_indices(oof, k))
        jac = []
        for _ in range(int(args.noise_trials)):
            noise = np.asarray([rng.gauss(0.0, sigma) for _ in range(oof.size)], dtype=float)
            pert = oof + noise
            cur = set(_topk_indices(pert, k))
            jac.append(_jaccard(base, cur))
        perturb_rows.append(
            {
                "k": int(k),
                "jaccard_mean": float(np.mean(jac)) if jac else None,
                "jaccard_p10": float(np.quantile(np.asarray(jac), 0.10)) if jac else None,
                "jaccard_p50": float(np.quantile(np.asarray(jac), 0.50)) if jac else None,
            }
        )
    stability_ok = all((r["jaccard_mean"] or 0.0) >= 0.85 for r in perturb_rows)
    checks["subset_stability_under_small_perturbation"] = _check(
        stability_ok,
        {"noise_sigma": sigma, "rows": perturb_rows},
        on_fail="warn",
    )

    # 7) Combined bridge blend plateau
    blends = combo.get("all_blends") or []
    best = combo.get("best_blend") or {}
    best_obj = float(best.get("objective_score") or 0.0)
    near_plateau = [
        b
        for b in blends
        if abs(float(b.get("objective_score") or 0.0) - best_obj) <= 1e-9
    ]
    pure_p2 = next((b for b in blends if abs(float(b.get("weight_p1") or -1) - 0.0) <= 1e-12), None)
    pure_p1 = next((b for b in blends if abs(float(b.get("weight_p1") or -1) - 1.0) <= 1e-12), None)
    checks["combined_bridge_plateau"] = _check(
        len(near_plateau) >= 3,
        {
            "best_weight_p1": best.get("weight_p1"),
            "best_weight_p2": best.get("weight_p2"),
            "best_objective": best_obj,
            "n_weights_on_plateau": len(near_plateau),
            "pure_p2_objective": None if pure_p2 is None else pure_p2.get("objective_score"),
            "pure_p1_objective": None if pure_p1 is None else pure_p1.get("objective_score"),
            "delta_best_minus_pure_p2": (
                None if pure_p2 is None else float(best_obj - float(pure_p2.get("objective_score") or 0.0))
            ),
        },
        on_fail="warn",
    )

    # 8) Shift/support interaction safety (policy + observed top-k flags)
    shift_policy_rule = (
        (((probability_policy.get("normative_rules") or {}).get("shift_warning_interaction") or {})
        .get("pre_execute_forecast", {})
        .get("if_distribution_shift_warning_true", {}))
    )
    policy_rejects_shift = str(shift_policy_rule.get("subset_inclusion_decision") or "") == "reject"
    topk_shift_counts = {}
    lane_by_idx = {i: train_rows[i] for i in range(len(train_rows))}
    for k in k_values:
        idx = _topk_indices(oof, k)
        topk_shift_counts[str(k)] = int(
            sum(1 for i in idx if bool((lane_by_idx.get(i) or {}).get("distribution_shift_warning")))
        )
    checks["shift_warning_override_contract"] = _check(
        policy_rejects_shift,
        {
            "policy_subset_inclusion_decision_when_shift": shift_policy_rule.get("subset_inclusion_decision"),
            "policy_set_advisory_only": shift_policy_rule.get("set_advisory_only"),
            "topk_shift_warning_counts": topk_shift_counts,
            "note": "Top-k may contain shift-flagged rows pre-filter; apply-stage must reject per policy.",
        },
    )

    # 9) Class-level misranking analysis
    class_rows = defaultdict(list)
    for i, r in enumerate(train_rows):
        src = str(r.get("p2_target_source_taxonomy_class") or "")
        class_rows[src].append(i)
    class_summary = {}
    for src, idxs in sorted(class_rows.items(), key=lambda kv: kv[0]):
        idx = np.asarray(idxs, dtype=int)
        class_summary[src] = {
            "n_support": int(idx.size),
            "true_score_mean": float(np.mean([float(train_rows[i].get("p2_target_score_value") or 0.0) for i in idxs])),
            "pred_score_mean": float(np.mean(oof[idx])),
            "pred_score_std": float(np.std(oof[idx])),
        }
    # Simple ordering sanity checks
    order_checks = []
    def _mean(src: str) -> float | None:
        x = class_summary.get(src)
        return None if x is None else float(x["pred_score_mean"])
    pairs = [
        ("anchor_redistributed_positive", "viable_dark"),
        ("viable_dark", "residual_dark_near_threshold"),
    ]
    for hi, lo in pairs:
        m_hi = _mean(hi)
        m_lo = _mean(lo)
        if m_hi is None or m_lo is None:
            ok = False
        else:
            ok = bool(m_hi > m_lo + 1e-12)
        order_checks.append({"higher_class": hi, "lower_class": lo, "ok": ok, "mean_high": m_hi, "mean_low": m_lo})
    order_ok = all(bool(x["ok"]) for x in order_checks)
    checks["class_level_misranking"] = _check(
        order_ok,
        {"class_summary": class_summary, "ordering_checks": order_checks},
        on_fail="warn",
    )

    # 10) Approval wording/limits explicitly encoded
    dep = model_card.get("deployment_status") or {}
    standalone = (dep.get("standalone_decision_authority") or {}).get("approved")
    combined = (dep.get("combined_bridge_component") or {}).get("approved")
    usage_contract = dep.get("usage_contract") or {}
    explicit_words_ok = bool(
        standalone is False
        and combined is True
        and isinstance(usage_contract.get("approved_use"), list)
        and isinstance(usage_contract.get("forbidden_use"), list)
        and len(usage_contract.get("forbidden_use") or []) > 0
    )
    checks["approval_limits_encoded"] = _check(
        explicit_words_ok,
        {"deployment_status": dep},
    )

    # Overall bridge-ready flag for this phase.
    bridge_ready = all(
        checks[k]["status"] == "pass"
        for k in [
            "contract_lock_holdout_exclusion",
            "no_execute_leakage",
            "taxonomy_to_band_deterministic",
            "baseline_matched_population",
            "shift_warning_override_contract",
            "approval_limits_encoded",
        ]
    )

    payload = {
        "schema_id": "p24g_phase3_validation_v1",
        "generated_at_utc": _now_utc(),
        "inputs": {
            "model_card_json": args.model_card_json,
            "grouped_eval_json": args.grouped_eval_json,
            "model_bundle_json": args.model_bundle_json,
            "training_rows_jsonl": args.training_rows_jsonl,
            "excluded_rows_jsonl": args.excluded_rows_jsonl,
            "combo_json": args.combo_json,
            "p2_mapping_policy": args.p2_mapping_policy,
            "probability_policy": args.probability_policy,
            "axis": args.axis,
            "k_values": k_values,
        },
        "selected_model_id": selected_model,
        "checks": checks,
        "summary": {
            "bridge_component_ready": bridge_ready,
            "standalone_authority_approved": ((dep.get("standalone_decision_authority") or {}).get("approved")),
            "combined_bridge_component_approved": ((dep.get("combined_bridge_component") or {}).get("approved")),
        },
    }

    _write_json(reports / "p24g_phase3_validation_v1.json", payload)

    md = []
    md.append("# p24g_phase3_validation_v1")
    md.append("")
    md.append(f"- generated_at_utc: {_now_utc()}")
    md.append(f"- selected_model_id: `{selected_model}`")
    md.append(f"- bridge_component_ready: {bridge_ready}")
    md.append("")
    md.append("## Check Status")
    for key in sorted(checks.keys()):
        md.append(f"- {key}: {checks[key]['status']}")
    md.append("")
    md.append("## Deployment")
    md.append(f"- standalone_authority_approved: {payload['summary']['standalone_authority_approved']}")
    md.append(f"- combined_bridge_component_approved: {payload['summary']['combined_bridge_component_approved']}")
    md.append("")
    _write_text(reports / "p24g_phase3_validation_v1.md", "\n".join(md) + "\n")

    print(f"out_root={out_root}")
    print(f"selected_model_id={selected_model}")
    print(f"bridge_component_ready={bridge_ready}")
    print("artifacts_written=2")


if __name__ == "__main__":
    main()
