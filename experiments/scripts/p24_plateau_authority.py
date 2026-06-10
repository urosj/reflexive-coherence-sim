#!/usr/bin/env python3
"""Shared P24 plateau-authority preflight checks (Step-18 closure)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]


def _resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return (ROOT / p).resolve()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _bundle_has_plateau(p23_bundle: dict[str, Any]) -> bool:
    comp = p23_bundle.get("primitive_composition_contract") or {}
    elements = [str(v).lower() for v in (comp.get("elements") or [])]
    relations = [str(v).lower() for v in (comp.get("relations") or [])]
    element_has_plateau = any("plateau" in v for v in elements)
    relation_has_plateau = any("plateau" in v for v in relations)
    return bool(element_has_plateau or relation_has_plateau)


def check_plateau_authority_preflight(
    *,
    plateau_authority_contract: dict[str, Any],
) -> tuple[list[str], list[str], dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []

    contract = plateau_authority_contract.get("contract") or {}
    selected_source = str(contract.get("selected_authority_source") or "")
    allowed_sources = [str(v) for v in (contract.get("allowed_authority_sources") or [])]
    coexistence_policy = str(contract.get("coexistence_policy") or "")

    p23_bundle_path_text = str(contract.get("p23_policy_bundle_path") or "")
    if not p23_bundle_path_text:
        errors.append("PLATEAU_AUTHORITY_P23_BUNDLE_PATH_MISSING")
        return errors, warnings, {}
    p23_bundle_path = _resolve(p23_bundle_path_text)
    if not p23_bundle_path.is_file():
        errors.append("PLATEAU_AUTHORITY_P23_BUNDLE_PATH_NOT_FOUND")
        return errors, warnings, {}

    p23_bundle_hash_expected = str(contract.get("p23_policy_bundle_hash_sha256") or "")
    p23_bundle_hash_actual = _sha256_file(p23_bundle_path)
    if not p23_bundle_hash_expected:
        errors.append("PLATEAU_AUTHORITY_P23_BUNDLE_HASH_MISSING")
    elif p23_bundle_hash_expected != p23_bundle_hash_actual:
        errors.append("PLATEAU_AUTHORITY_P23_BUNDLE_HASH_MISMATCH")

    p23_bundle = _read_json(p23_bundle_path)
    bundle_has_plateau = _bundle_has_plateau(p23_bundle)

    if selected_source not in set(allowed_sources):
        errors.append("PLATEAU_AUTHORITY_SOURCE_NOT_ALLOWED")
    if selected_source == "":
        errors.append("PLATEAU_AUTHORITY_SOURCE_MISSING")

    if selected_source == "p23_policy_bundle_primitive_vocabulary":
        if not bundle_has_plateau:
            errors.append("PLATEAU_AUTHORITY_BUNDLE_SELECTED_BUT_PLATEAU_ABSENT")

    if selected_source == "p1ev3_emitted_plateau_fields":
        emitted_fields = [str(v) for v in (contract.get("p1ev3_plateau_fields_authoritative") or []) if str(v)]
        if not emitted_fields:
            errors.append("PLATEAU_AUTHORITY_EMITTED_FIELDS_MISSING")
        migration = contract.get("migration_plan") or {}
        migration_required = [
            "target_state",
            "owner",
            "status",
            "next_action",
        ]
        for k in migration_required:
            if not str(migration.get(k) or ""):
                errors.append(f"PLATEAU_AUTHORITY_MIGRATION_PLAN_MISSING:{k}")

    if bundle_has_plateau and selected_source == "p1ev3_emitted_plateau_fields":
        if coexistence_policy not in {"prefer_bundle_once_synced", "prefer_override_until_bundle_sync"}:
            errors.append("PLATEAU_AUTHORITY_COEXISTENCE_POLICY_MISSING")

    if not bundle_has_plateau and selected_source == "p23_policy_bundle_primitive_vocabulary":
        errors.append("PLATEAU_AUTHORITY_AMBIGUOUS_SOURCE")

    details = {
        "selected_authority_source": selected_source,
        "allowed_authority_sources": allowed_sources,
        "coexistence_policy": coexistence_policy,
        "p23_policy_bundle_path": str(p23_bundle_path.relative_to(ROOT)),
        "p23_policy_bundle_hash_expected": p23_bundle_hash_expected,
        "p23_policy_bundle_hash_actual": p23_bundle_hash_actual,
        "bundle_has_plateau": bool(bundle_has_plateau),
        "source_ambiguous": bool("PLATEAU_AUTHORITY_AMBIGUOUS_SOURCE" in errors),
    }
    return errors, warnings, details

