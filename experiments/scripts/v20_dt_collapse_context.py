#!/usr/bin/env python3
"""Shared Paper-20 dt-collapse context ingestion for consumer-side context fields."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any, Mapping

META_SYNTHESIS_SCHEMA_ID = "v20_dt_collapse_meta_synthesis_v1"
CONFIDENCE_LAYER_SCHEMA_ID = "v20_dt_collapse_confidence_layer_v1"
HYPOTHESIS_SCHEMA_ID = "v20_dt_collapse_hypothesis_assessment_v1"
CELL_KEY_PATTERN = re.compile(r"^cell\d+$")


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize_cell_key(value: str) -> str:
    text = str(value).strip().lower()
    if not text:
        return ""
    match = re.search(r"cell[-_ ]*(\d+)", text)
    if match:
        return f"cell{match.group(1)}"
    compact = re.sub(r"[^a-z0-9]+", "", text)
    return compact


def is_cell_key(value: str) -> bool:
    return bool(CELL_KEY_PATTERN.match(str(value or "").strip().lower()))


def _infer_cell_from_hypothesis_row(row: Mapping[str, Any]) -> str:
    packet_a = str(row.get("packet_a") or "")
    key_a = normalize_cell_key(packet_a)
    if is_cell_key(key_a):
        return key_a
    packet_b = str(row.get("packet_b") or "")
    key_b = normalize_cell_key(packet_b)
    if is_cell_key(key_b):
        return key_b
    label = str(row.get("label") or "")
    key_label = normalize_cell_key(label)
    if is_cell_key(key_label):
        return key_label
    return ""


def _assert_schema(payload: Mapping[str, Any], *, expected: str, label: str) -> None:
    observed = str(payload.get("schema_id") or "")
    if observed != expected:
        raise ValueError(f"{label}: schema_id mismatch: expected={expected!r} observed={observed!r}")


def build_context_index(
    *,
    meta_synthesis_payload: Mapping[str, Any] | None = None,
    meta_synthesis_path: Path | None = None,
    confidence_layer_payload: Mapping[str, Any] | None = None,
    confidence_layer_path: Path | None = None,
    hypothesis_payload: Mapping[str, Any] | None = None,
    hypothesis_path: Path | None = None,
) -> tuple[dict[str, dict[str, Any]], dict[str, Any], dict[str, str]]:
    """Build per-cell dt-collapse context rows + branch summary + input provenance."""

    inputs: dict[str, str] = {}
    missing_assets: list[str] = []
    by_cell: dict[str, dict[str, Any]] = {}

    def _empty_row(*, cell_key: str) -> dict[str, Any]:
        return {
            "cell_key": cell_key,
            "status": "insufficient",
            "routeb_informative": None,
            "dip_positive_stable": None,
            "control_negative_stable": None,
            "shift_negative_stable": None,
            "confidence_labels": [],
            "confidence_pair_labels": [],
            "indeterminate_confidence_present": False,
            "hypothesis_tags": [],
            "hypothesis_pair_labels": [],
            "window_policy_dependency_confirmed": None,
            "regime_dependency_confirmed": None,
            "no_switch_events_regime": "insufficient",
            "non_promoting": True,
            "context_scope_level": "cell_level_shared_across_gics",
            "context_scope_note": (
                "dt-collapse context is shared at landscape/cell level and reused across GIC rows; "
                "it is non-gating interpretive context, not GIC-specific evidence."
            ),
            "missing_assets": [],
        }

    window_policy_dependency_confirmed: bool | None = None
    regime_dependency_confirmed: bool | None = None
    no_switch_events_regime = "insufficient"

    if isinstance(meta_synthesis_payload, Mapping):
        _assert_schema(meta_synthesis_payload, expected=META_SYNTHESIS_SCHEMA_ID, label="dt_collapse_meta_synthesis")
        if meta_synthesis_path is not None:
            inputs["dt_collapse_meta_synthesis_path"] = str(meta_synthesis_path)
            inputs["dt_collapse_meta_synthesis_hash_sha256"] = f"sha256:{_sha256_path(meta_synthesis_path)}"
        meta_findings = meta_synthesis_payload.get("meta_findings")
        meta_findings = meta_findings if isinstance(meta_findings, Mapping) else {}
        window_policy_dependency_confirmed = bool(meta_findings.get("window_policy_dependency_confirmed"))
        regime_dependency_confirmed = bool(meta_findings.get("regime_dependency_confirmed"))

        non_promotion = meta_synthesis_payload.get("non_promotion_and_scope")
        non_promotion = non_promotion if isinstance(non_promotion, Mapping) else {}
        no_switch_events_regime = str(non_promotion.get("no_switch_events_regime") or "insufficient")

        routeb = meta_synthesis_payload.get("routeb_branch")
        routeb = routeb if isinstance(routeb, Mapping) else {}
        evaluability = routeb.get("evaluability")
        evaluability = evaluability if isinstance(evaluability, Mapping) else {}
        window_stability = routeb.get("window_stability")
        window_stability = window_stability if isinstance(window_stability, Mapping) else {}

        for cell_key in sorted(
            {
                "cell1",
                "cell4",
                *{normalize_cell_key(k) for k in evaluability.keys()},
                *{normalize_cell_key(k) for k in (window_stability.get("dip_positive_stable") or {}).keys()},
                *{normalize_cell_key(k) for k in (window_stability.get("control_negative_stable") or {}).keys()},
                *{normalize_cell_key(k) for k in (window_stability.get("shift_negative_stable") or {}).keys()},
            }
        ):
            if not is_cell_key(cell_key):
                continue
            row = by_cell.setdefault(cell_key, _empty_row(cell_key=cell_key))
            informative_key = f"{cell_key}_routeb_informative"
            if informative_key in evaluability:
                row["routeb_informative"] = bool(evaluability.get(informative_key))
            dip_map = window_stability.get("dip_positive_stable")
            if isinstance(dip_map, Mapping) and cell_key in dip_map:
                row["dip_positive_stable"] = bool(dip_map.get(cell_key))
            control_map = window_stability.get("control_negative_stable")
            if isinstance(control_map, Mapping) and cell_key in control_map:
                row["control_negative_stable"] = bool(control_map.get(cell_key))
            shift_map = window_stability.get("shift_negative_stable")
            if isinstance(shift_map, Mapping) and cell_key in shift_map:
                row["shift_negative_stable"] = bool(shift_map.get(cell_key))
            row["window_policy_dependency_confirmed"] = window_policy_dependency_confirmed
            row["regime_dependency_confirmed"] = regime_dependency_confirmed
            row["no_switch_events_regime"] = no_switch_events_regime
    else:
        missing_assets.append("missing_artifact:dt_collapse_meta_synthesis_v1")

    if isinstance(confidence_layer_payload, Mapping):
        _assert_schema(confidence_layer_payload, expected=CONFIDENCE_LAYER_SCHEMA_ID, label="dt_collapse_confidence_layer")
        if confidence_layer_path is not None:
            inputs["dt_collapse_confidence_layer_path"] = str(confidence_layer_path)
            inputs["dt_collapse_confidence_layer_hash_sha256"] = f"sha256:{_sha256_path(confidence_layer_path)}"
        for row_any in confidence_layer_payload.get("pair_confidence_rows") or []:
            if not isinstance(row_any, Mapping):
                continue
            cell_key = normalize_cell_key(str(row_any.get("cell") or ""))
            if not is_cell_key(cell_key):
                continue
            row = by_cell.setdefault(cell_key, _empty_row(cell_key=cell_key))
            label = str(row_any.get("confidence_label") or "").strip()
            pair_label = str(row_any.get("pair_label") or "").strip()
            if label and label not in row["confidence_labels"]:
                row["confidence_labels"].append(label)
            if pair_label and pair_label not in row["confidence_pair_labels"]:
                row["confidence_pair_labels"].append(pair_label)
            if label == "indeterminate":
                row["indeterminate_confidence_present"] = True
    else:
        missing_assets.append("missing_artifact:dt_collapse_confidence_layer_v1")

    if isinstance(hypothesis_payload, Mapping):
        _assert_schema(hypothesis_payload, expected=HYPOTHESIS_SCHEMA_ID, label="dt_collapse_hypothesis_assessment")
        if hypothesis_path is not None:
            inputs["dt_collapse_hypothesis_assessment_path"] = str(hypothesis_path)
            inputs["dt_collapse_hypothesis_assessment_hash_sha256"] = f"sha256:{_sha256_path(hypothesis_path)}"
        for row_any in hypothesis_payload.get("pair_rows") or []:
            if not isinstance(row_any, Mapping):
                continue
            cell_key = _infer_cell_from_hypothesis_row(row_any)
            if not is_cell_key(cell_key):
                continue
            row = by_cell.setdefault(cell_key, _empty_row(cell_key=cell_key))
            hypothesis_tag = str(row_any.get("hypothesis_tag") or "").strip()
            pair_label = str(row_any.get("label") or "").strip()
            if hypothesis_tag and hypothesis_tag not in row["hypothesis_tags"]:
                row["hypothesis_tags"].append(hypothesis_tag)
            if pair_label and pair_label not in row["hypothesis_pair_labels"]:
                row["hypothesis_pair_labels"].append(pair_label)
    else:
        missing_assets.append("missing_artifact:dt_collapse_hypothesis_assessment_v1")

    computed_cells = 0
    for cell_key in sorted(by_cell.keys()):
        row = by_cell[cell_key]
        has_signal = any(
            (
                row.get("routeb_informative") is not None,
                row.get("dip_positive_stable") is not None,
                row.get("control_negative_stable") is not None,
                row.get("shift_negative_stable") is not None,
                bool(row.get("confidence_labels")),
                bool(row.get("hypothesis_tags")),
            )
        )
        if has_signal:
            row["status"] = "computed"
            row["missing_assets"] = []
            computed_cells += 1
        else:
            row["status"] = "insufficient"
            row["missing_assets"] = sorted(set(missing_assets))
        row["confidence_labels"] = sorted(set(row["confidence_labels"]))
        row["confidence_pair_labels"] = sorted(set(row["confidence_pair_labels"]))
        row["hypothesis_tags"] = sorted(set(row["hypothesis_tags"]))
        row["hypothesis_pair_labels"] = sorted(set(row["hypothesis_pair_labels"]))

    summary: dict[str, Any] = {
        "status": "computed" if computed_cells > 0 else "insufficient",
        "computed_cell_count": computed_cells,
        "total_cell_count": len(by_cell),
        "window_policy_dependency_confirmed": window_policy_dependency_confirmed,
        "regime_dependency_confirmed": regime_dependency_confirmed,
        "no_switch_events_regime": no_switch_events_regime,
        "routeb_informative_cells": sorted(
            [cell for cell, row in by_cell.items() if row.get("routeb_informative") is True]
        ),
        "cells_with_indeterminate_confidence": sorted(
            [cell for cell, row in by_cell.items() if bool(row.get("indeterminate_confidence_present"))]
        ),
        "non_promoting": True,
        "missing_assets": sorted(set(missing_assets)),
    }
    return by_cell, summary, inputs
