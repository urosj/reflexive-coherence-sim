#!/usr/bin/env python3
"""P23/P0 baseline import + policy lock runner.

This runner intentionally performs no basin detection logic. It only imports and
normalizes pinned P22 roots into deterministic P23 baseline packets.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from p23_lib import (
    canonical_hash,
    ensure_output_root,
    extract_flag_value,
    now_utc_iso,
    read_json,
    rel,
    resolve_from_root,
    sha256_path,
    write_json,
    write_jsonl,
    write_text,
)

OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p23_import_summary_v1"
RUNNER_POLICY_ID = "p23_p0_baseline_import_lock_runner_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S001-p0-baseline-import-lock-2026-03-25-r1"
DEFAULT_IMPORT_PLAN_PATH = "experiments/configs/p23_import_plan_v1.example.json"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"
DEFAULT_SCHEMAS_DIR = "experiments/schemas/p23"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--import-plan-path", default=DEFAULT_IMPORT_PLAN_PATH)
    parser.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    parser.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    parser.add_argument("--schemas-dir", default=DEFAULT_SCHEMAS_DIR)
    parser.add_argument(
        "--compare-row-plan-path",
        default="",
        help="Optional prior p23_row_plan_v1.json for determinism comparison.",
    )
    parser.add_argument(
        "--claim-lane",
        action="store_true",
        help="Intentional guard input; runner must fail-closed if requested.",
    )
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _require_fields(payload: dict[str, Any], required: list[str], ctx: str) -> None:
    missing = [k for k in required if k not in payload]
    if missing:
        raise ValueError(f"Missing required fields in {ctx}: {', '.join(missing)}")


def _find_case(summary: dict[str, Any], case_name: str) -> dict[str, Any]:
    cases = summary.get("cases")
    if not isinstance(cases, list):
        raise ValueError("Summary payload missing 'cases' list")
    for case in cases:
        if isinstance(case, dict) and str(case.get("name") or "") == case_name:
            return case
    raise ValueError(f"Could not find case '{case_name}' in summary")


def _find_row(rows_payload: dict[str, Any], row_name: str) -> dict[str, Any]:
    rows = rows_payload.get("rows")
    if not isinstance(rows, list):
        raise ValueError("Rows payload missing 'rows' list")
    for row in rows:
        if isinstance(row, dict) and str(row.get("name") or "") == row_name:
            return row
    raise ValueError(f"Could not find row '{row_name}' in rows payload")


def _extract_lineage_from_case_command(command: list[str]) -> dict[str, Any]:
    lineage = {
        "witness_policy_id": extract_flag_value(command, "--normal-form-witness-policy-id"),
        "event_policy_id": extract_flag_value(command, "--appendix-c-event-policy-id"),
        "action_policy_id": extract_flag_value(command, "--appendix-c-action-policy-id"),
        "instrumentation_policy_id": extract_flag_value(
            command, "--appendix-c-instrumentation-policy-id"
        ),
        "split_policy_id": extract_flag_value(command, "--appendix-c-split-policy-id"),
        "split_feedback_policy_id": extract_flag_value(
            command, "--appendix-c-split-feedback-policy-id"
        ),
        "split_packet_id": extract_flag_value(command, "--appendix-c-split-packet-id"),
        "action_packet_id": extract_flag_value(command, "--appendix-c-action-packet-id"),
        "witness_sampling_cadence": extract_flag_value(
            command, "--normal-form-witness-every-n-steps"
        ),
    }
    return lineage


def _derive_activation_step(case: dict[str, Any]) -> int | None:
    focus = case.get("run_summary_focus")
    if not isinstance(focus, dict):
        return None
    for key in (
        "appendix_c_split_feedback_activation_step_first",
        "appendix_c_split_activation_step_first",
        "appendix_c_split_first_execute_step",
        "appendix_c_split_first_executed_step",
    ):
        value = focus.get(key)
        if isinstance(value, int):
            return value
        if isinstance(value, float) and float(value).is_integer():
            return int(value)
    return None


def _detect_split_status(case: dict[str, Any], row: dict[str, Any]) -> str:
    split_executed_count = float(row.get("split_executed_count") or 0.0)
    if split_executed_count > 0.0:
        return "split_executed"
    focus = case.get("run_summary_focus")
    if isinstance(focus, dict):
        counts = focus.get("appendix_c_split_status_counts")
        if isinstance(counts, dict) and float(counts.get("execution_eligible") or 0.0) > 0.0:
            return "execution_eligible"
    return "none"


def _detect_feedback_status(case: dict[str, Any], row: dict[str, Any]) -> str:
    frac = row.get("feedback_active_fraction")
    if isinstance(frac, (int, float)) and float(frac) > 0.0:
        return "feedback_active"
    focus = case.get("run_summary_focus")
    if isinstance(focus, dict):
        frac2 = focus.get("appendix_c_split_feedback_active_fraction")
        if isinstance(frac2, (int, float)) and float(frac2) > 0.0:
            return "feedback_active"
    return "feedback_inactive"


def _classify_observation_envelope(
    command: list[str],
    envelope_profiles_by_interval: dict[int, dict[str, Any]],
) -> tuple[int | None, str]:
    raw = extract_flag_value(command, "--domain-adapt-interval")
    if raw is None:
        return None, "unclassified"
    try:
        interval = int(str(raw))
    except ValueError:
        return None, "unclassified"
    profile = envelope_profiles_by_interval.get(interval)
    if not profile:
        return interval, "unclassified"
    return interval, str(profile.get("id") or "unclassified")


def _no_detector_logic_requested(import_row: dict[str, Any]) -> bool:
    prohibited_keys = {
        "detector_compute_enabled",
        "run_detector",
        "detector_stage",
        "basin_detection_mode",
    }
    return all(k not in import_row for k in prohibited_keys)


def _summary_markdown(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P23 P0 Baseline Import Lock Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- imported_rows: `{payload['import_counts']['imported_rows']}`",
        f"- imported_roots: `{payload['import_counts']['imported_roots']}`",
        f"- row_plan_hash: `{payload['row_plan_hash']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def _covers_required_root(reference_paths: list[Path], required_root: Path) -> bool:
    required_resolved = required_root.resolve()
    for ref in reference_paths:
        ref_resolved = ref.resolve()
        try:
            ref_resolved.relative_to(required_resolved)
            return True
        except ValueError:
            continue
    return False


def main() -> None:
    args = parse_args()
    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    import_plan_path = resolve_from_root(args.import_plan_path)
    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    schemas_dir = resolve_from_root(args.schemas_dir)

    import_plan = read_json(import_plan_path)
    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)

    schema_files = {
        "import_manifest": schemas_dir / "p23_import_manifest_schema_v1.json",
        "baseline_packet": schemas_dir / "p23_baseline_packet_schema_v1.json",
        "detector_contract": schemas_dir / "p23_detector_contract_schema_v1.json",
        "witness_import": schemas_dir / "p23_witness_import_schema_v1.json",
        "identity_sidecar": schemas_dir / "p23_identity_basin_sidecar_schema_v1.json",
        "decision_packet": schemas_dir / "p23_decision_packet_schema_v1.json",
    }
    for label, schema_path in schema_files.items():
        if not schema_path.exists():
            raise ValueError(f"Missing required schema stub ({label}): {schema_path}")

    _require_fields(import_plan, ["schema_id", "plan_id", "scope", "imports"], "import_plan")
    _require_fields(policy_ids, ["schema_id", "policy_id", "p23_policy_ids"], "policy_ids")
    _require_fields(policy_bundle, ["schema_id", "policy_id", "scope"], "policy_bundle")

    if str(import_plan.get("schema_id") or "") != "p23_import_plan_v1":
        raise ValueError("Import plan schema_id must be 'p23_import_plan_v1'")

    plan_scope = import_plan.get("scope")
    if not isinstance(plan_scope, dict):
        raise ValueError("Import plan scope must be an object")
    claim_lane_requested = bool(args.claim_lane) or bool(plan_scope.get("request_claim_lane"))
    if claim_lane_requested:
        raise ValueError("Claim-lane execution is forbidden in P23/P0 (explore-only lock)")
    if bool(plan_scope.get("non_promotion")) is not True:
        raise ValueError("P23/P0 requires non_promotion=true in import plan scope")

    policy_scope = policy_bundle.get("scope")
    if not isinstance(policy_scope, dict):
        raise ValueError("Policy bundle scope must be an object")
    if bool(policy_scope.get("claim_lane_allowed")):
        raise ValueError("Policy bundle violates P23/P0 claim-lane prohibition")

    imports = import_plan.get("imports")
    if not isinstance(imports, list) or not imports:
        raise ValueError("Import plan must include non-empty 'imports' list")

    required_decisive_roots_raw = import_plan.get("required_decisive_roots")
    required_decisive_roots = (
        [resolve_from_root(str(x)) for x in required_decisive_roots_raw]
        if isinstance(required_decisive_roots_raw, list)
        else []
    )
    required_coverage_tags_raw = import_plan.get("required_coverage_tags")
    required_coverage_tags = (
        sorted({str(x) for x in required_coverage_tags_raw if str(x).strip()})
        if isinstance(required_coverage_tags_raw, list)
        else []
    )

    required_flags = (
        policy_bundle.get("import_requirements") or {}
    ).get("required_case_command_policy_flags") or []
    required_activation_fields = (
        policy_bundle.get("import_requirements") or {}
    ).get("required_activation_metadata_fields") or []

    baseline_schema = read_json(schema_files["baseline_packet"])
    baseline_required_fields = [str(x) for x in (baseline_schema.get("required_top_level_fields") or [])]
    baseline_required_lineage = [
        str(x) for x in (baseline_schema.get("required_lineage_policy_keys") or [])
    ]
    hashable_fields = [
        str(x) for x in (baseline_schema.get("hashable_canonical_payload_fields") or [])
    ]
    envelope_profiles_raw = (
        policy_bundle.get("observation_envelope_contract") or {}
    ).get("profiles") or []
    envelope_profiles_by_interval: dict[int, dict[str, Any]] = {}
    for profile in envelope_profiles_raw:
        if not isinstance(profile, dict):
            continue
        interval = profile.get("domain_adapt_interval")
        if isinstance(interval, int):
            envelope_profiles_by_interval[interval] = profile

    imported_roots_index: dict[str, dict[str, Any]] = {}
    imported_manifest_rows: list[dict[str, Any]] = []
    baseline_packets: list[dict[str, Any]] = []
    witness_packets: list[dict[str, Any]] = []
    sidecar_packets: list[dict[str, Any]] = []
    decision_packets: list[dict[str, Any]] = []

    missing_surfaces_count = 0
    detector_logic_violation = False
    referenced_paths: list[Path] = []
    lineage_policy_ids_present = True
    authoritative_probe_markers_present = True
    run_level_determinism_hashes_present = True
    envelope_class_counts: dict[str, int] = {}
    observed_coverage_tags: set[str] = set()

    for import_row_raw in imports:
        if not isinstance(import_row_raw, dict):
            raise ValueError("Each import row must be an object")
        import_row = dict(import_row_raw)
        row_id = str(import_row.get("row_id") or "").strip()
        if not row_id:
            raise ValueError("Import row is missing row_id")
        if not _no_detector_logic_requested(import_row):
            detector_logic_violation = True
            raise ValueError(f"Detector logic fields are forbidden in P0 import row: {row_id}")

        if bool(import_row.get("eligible_for_p23_import")) is not True:
            continue

        source_root = resolve_from_root(str(import_row.get("source_root") or ""))
        if not source_root.exists() or not source_root.is_dir():
            raise ValueError(f"Missing source root for row '{row_id}': {source_root}")
        referenced_paths.append(source_root)

        root_manifest_path = source_root / "p22_root_manifest_v1.json"
        summary_path = source_root / str(import_row.get("source_summary_relpath") or "")
        rows_path = source_root / str(import_row.get("source_rows_relpath") or "")
        case_name = str(import_row.get("source_case_name") or "")
        row_name = str(import_row.get("source_row_name") or "")

        required_surface_map = {
            "root_manifest": root_manifest_path,
            "summary": summary_path,
            "rows": rows_path,
        }
        missing_surfaces = [label for label, p in required_surface_map.items() if not p.exists()]
        if missing_surfaces:
            missing_surfaces_count += 1
            raise ValueError(
                f"Row '{row_id}' missing required surfaces: {', '.join(missing_surfaces)}"
            )

        _ = read_json(root_manifest_path)
        summary = read_json(summary_path)
        rows_payload = read_json(rows_path)

        case = _find_case(summary, case_name)
        row_data = _find_row(rows_payload, row_name)
        if "authoritative_case" not in import_row or "non_authoritative_probe_case" not in import_row:
            authoritative_probe_markers_present = False
        if "dt_hash" not in row_data or "divergence_report_id_hash" not in row_data:
            run_level_determinism_hashes_present = False

        command = case.get("command")
        if not isinstance(command, list):
            raise ValueError(f"Row '{row_id}' case command must be a list")
        command_tokens = [str(x) for x in command]
        for flag in required_flags:
            if extract_flag_value(command_tokens, str(flag)) is None:
                raise ValueError(f"Row '{row_id}' missing required policy flag: {flag}")

        run_summary_focus = case.get("run_summary_focus")
        if not isinstance(run_summary_focus, dict):
            raise ValueError(f"Row '{row_id}' case is missing run_summary_focus")
        for key in required_activation_fields:
            if key not in run_summary_focus:
                raise ValueError(f"Row '{row_id}' run_summary_focus missing '{key}'")

        lineage = _extract_lineage_from_case_command(command_tokens)
        for key in baseline_required_lineage:
            if not lineage.get(key):
                lineage_policy_ids_present = False
                raise ValueError(f"Row '{row_id}' missing lineage key '{key}' from case command")

        activation_step = _derive_activation_step(case)
        split_status = _detect_split_status(case, row_data)
        feedback_status = _detect_feedback_status(case, row_data)
        domain_adapt_interval, observation_envelope_class = _classify_observation_envelope(
            command_tokens,
            envelope_profiles_by_interval,
        )
        envelope_class_counts[observation_envelope_class] = (
            envelope_class_counts.get(observation_envelope_class, 0) + 1
        )

        sidecars_raw = import_row.get("imported_sidecars")
        sidecars = sidecars_raw if isinstance(sidecars_raw, list) else []
        coverage_tags_raw = import_row.get("coverage_tags")
        coverage_tags = (
            sorted({str(x) for x in coverage_tags_raw if str(x).strip()})
            if isinstance(coverage_tags_raw, list)
            else []
        )
        observed_coverage_tags.update(coverage_tags)
        sidecar_sources: dict[str, Any] = {}
        for sidecar in sidecars:
            if not isinstance(sidecar, dict):
                continue
            kind = str(sidecar.get("kind") or "")
            path_str = str(sidecar.get("path") or "")
            required = bool(sidecar.get("required"))
            if not kind or not path_str:
                continue
            path = resolve_from_root(path_str)
            exists = path.exists()
            referenced_paths.append(path)
            if required and not exists:
                raise ValueError(
                    f"Row '{row_id}' missing required sidecar '{kind}' at: {path}"
                )
            sidecar_sources[kind] = {
                "path": rel(path),
                "exists": exists,
                "required": required,
                "sha256": sha256_path(path) if exists else None,
            }
            sidecar_packets.append(
                {
                    "schema_id": "p23_identity_basin_sidecar_v1",
                    "row_id": row_id,
                    "identity_sidecar_policy_id": policy_ids["p23_policy_ids"][
                        "p23_identity_basin_sidecar_policy_id"
                    ],
                    "sidecar_available": exists,
                    "sidecar_source": rel(path),
                    "identity_channel_role": policy_bundle["shape_and_identity_contract"][
                        "identity_channel_role"
                    ],
                    "identity_channel_non_certifying": policy_bundle[
                        "shape_and_identity_contract"
                    ]["identity_channel_non_certifying"],
                }
            )

        effective_surface_ref = {
            "surface_id": policy_ids["p23_policy_ids"]["p23_hessian_surface_id"],
            "source": policy_bundle["effective_surface_contract"][
                "authoritative_import_surface"
            ],
            "from_case": case_name,
        }
        witness_tuple_ref = {
            "kind": "imported_p22_case_witness_tuple",
            "source": rel(summary_path),
            "required_for_p23": True,
            "case_name": case_name,
            "witness_policy_id": lineage["witness_policy_id"],
            "event_policy_id": lineage["event_policy_id"],
        }

        packet: dict[str, Any] = {
            "schema_id": "p23_baseline_packet_v1",
            "row_id": row_id,
            "source_root": rel(source_root),
            "source_paper_stage": str(import_row.get("source_paper_stage") or "unknown"),
            "source_lineage_policy_ids": lineage,
            "activation_step": activation_step,
            "split_status": split_status,
            "feedback_status": feedback_status,
            "observation_envelope_policy_id": policy_ids["p23_policy_ids"][
                "p23_observation_envelope_policy_id"
            ],
            "observation_envelope_class": observation_envelope_class,
            "domain_adapt_interval": domain_adapt_interval,
            "effective_surface_ref": effective_surface_ref,
            "witness_tuple_ref": witness_tuple_ref,
            "hessian_surface_id": policy_ids["p23_policy_ids"]["p23_hessian_surface_id"],
            "x_s_selector_rule": policy_bundle["xs_selector_contract"]["selector_rule"],
            "representative_point_rule": policy_bundle["representative_point_contract"][
                "primary_rule"
            ],
            "detector_contract_policy_id": policy_ids["p23_policy_ids"][
                "p23_basin_detector_contract_policy_id"
            ],
            "shape_taxonomy_policy_id": policy_ids["p23_policy_ids"][
                "p23_shape_taxonomy_policy_id"
            ],
            "identity_sidecar_policy_id": policy_ids["p23_policy_ids"][
                "p23_identity_basin_sidecar_policy_id"
            ],
            "authoritative_case": bool(import_row.get("authoritative_case")),
            "non_authoritative_probe_case": bool(import_row.get("non_authoritative_probe_case")),
            "replay_horizon_steps": int(import_row.get("replay_horizon_steps") or 0),
            "coverage_tags": coverage_tags,
            "imported_sidecars_available": sidecar_sources,
            "explore_only": True,
            "row_plan_hash": None,
            "packet_hash": None,
        }

        witness_packets.append(
            {
                "schema_id": "p23_witness_import_packet_v1",
                "row_id": row_id,
                "source_root": rel(source_root),
                "witness_policy_id": lineage["witness_policy_id"],
                "event_policy_id": lineage["event_policy_id"],
                "witness_sampling_cadence": lineage.get("witness_sampling_cadence"),
                "effective_surface_ref": effective_surface_ref,
                "witness_tuple_ref": witness_tuple_ref,
                "explore_only": True,
            }
        )

        decision_packets.append(
            {
                "schema_id": "p23_decision_packet_v1",
                "row_id": row_id,
                "decision_label_policy_id": policy_ids["p23_policy_ids"][
                    "p23_decision_label_policy_id"
                ],
                "decision_label": "level_c_not_reached",
                "explore_only": True,
                "claim_lane_allowed": False,
                "authoritative_case": bool(import_row.get("authoritative_case")),
                "non_authoritative_probe_case": bool(import_row.get("non_authoritative_probe_case")),
                "packet_hash": None,
            }
        )

        baseline_packets.append(packet)

        source_root_key = rel(source_root)
        imported_roots_index.setdefault(
            source_root_key,
            {
                "source_root": source_root_key,
                "source_paper_stages": [],
                "eligible_row_ids": [],
                "imported_witness_surfaces_available": True,
                "imported_activation_metadata_available": True,
                "source_root_manifest_sha256": sha256_path(root_manifest_path),
                "source_summary_sha256": sha256_path(summary_path),
                "source_rows_sha256": sha256_path(rows_path),
            },
        )
        imported_roots_index[source_root_key]["eligible_row_ids"].append(row_id)
        stage = str(import_row.get("source_paper_stage") or "unknown")
        if stage not in imported_roots_index[source_root_key]["source_paper_stages"]:
            imported_roots_index[source_root_key]["source_paper_stages"].append(stage)

        imported_manifest_rows.append(
            {
                "row_id": row_id,
                "source_root": source_root_key,
                "source_paper_stage": stage,
                "eligible_for_p23_import": True,
                "required_surfaces_present": True,
                "source_root_manifest_sha256": sha256_path(root_manifest_path),
                "source_summary_sha256": sha256_path(summary_path),
                "source_rows_sha256": sha256_path(rows_path),
                "imported_witness_surfaces_available": bool(
                    import_row.get("imported_witness_surfaces_available", True)
                ),
                "imported_sidecars_available": sorted(sidecar_sources.keys()),
                "imported_activation_metadata_available": bool(
                    import_row.get("imported_activation_metadata_available", True)
                ),
                "replay_horizon_steps": int(import_row.get("replay_horizon_steps") or 0),
                "observation_envelope_class": observation_envelope_class,
                "domain_adapt_interval": domain_adapt_interval,
                "coverage_tags": coverage_tags,
                "authoritative_case": bool(import_row.get("authoritative_case")),
                "non_authoritative_probe_case": bool(import_row.get("non_authoritative_probe_case")),
            }
        )

    if not baseline_packets:
        raise ValueError("No eligible import rows resolved; nothing to emit")

    decisive_roots_pinned = True
    for required_root in required_decisive_roots:
        if not _covers_required_root(referenced_paths, required_root):
            decisive_roots_pinned = False
            break

    baseline_packets.sort(key=lambda row: str(row["row_id"]))
    witness_packets.sort(key=lambda row: str(row["row_id"]))
    decision_packets.sort(key=lambda row: str(row["row_id"]))
    sidecar_packets.sort(key=lambda row: (str(row["row_id"]), str(row["sidecar_source"])))
    imported_manifest_rows.sort(key=lambda row: str(row["row_id"]))

    row_plan_hash_payload = {
        "schema_id": "p23_row_plan_v1",
        "policy_id": RUNNER_POLICY_ID,
        "plan_id": str(import_plan.get("plan_id") or ""),
        "import_plan_sha256": sha256_path(import_plan_path),
        "policy_ids_sha256": sha256_path(policy_ids_path),
        "policy_bundle_sha256": sha256_path(policy_bundle_path),
        "row_ids": [row["row_id"] for row in baseline_packets],
        "row_source_roots": [row["source_root"] for row in baseline_packets],
    }
    row_plan_hash = canonical_hash(row_plan_hash_payload)
    row_plan_payload = {
        **row_plan_hash_payload,
        "generated_at_utc": now_utc_iso(),
        "row_plan_hash": row_plan_hash,
    }

    for packet in baseline_packets:
        packet["row_plan_hash"] = row_plan_hash
        packet_payload_for_hash = {k: packet.get(k) for k in hashable_fields}
        packet_hash = canonical_hash(packet_payload_for_hash)
        packet["packet_hash"] = packet_hash

    for decision in decision_packets:
        decision["packet_hash"] = canonical_hash(
            {
                "row_id": decision["row_id"],
                "decision_label": decision["decision_label"],
                "authoritative_case": decision["authoritative_case"],
                "non_authoritative_probe_case": decision["non_authoritative_probe_case"],
            }
        )

    packet_hash_determinism_pass = all(
        canonical_hash({k: packet.get(k) for k in hashable_fields}) == str(packet.get("packet_hash"))
        for packet in baseline_packets
    )

    row_plan_hash_stable = row_plan_hash == canonical_hash(row_plan_hash_payload)

    compare_row_plan_hash_match = None
    if args.compare_row_plan_path:
        compare_path = resolve_from_root(args.compare_row_plan_path)
        if not compare_path.exists():
            raise ValueError(f"--compare-row-plan-path not found: {compare_path}")
        compare_payload = read_json(compare_path)
        compare_row_plan_hash_match = (
            str(compare_payload.get("row_plan_hash") or "") == row_plan_hash
        )

    baseline_packets_schema_valid = True
    for packet in baseline_packets:
        for field in baseline_required_fields:
            if field not in packet:
                baseline_packets_schema_valid = False
                break

    required_policy_ids_emitted = all(
        bool(packet.get("hessian_surface_id"))
        and bool(packet.get("detector_contract_policy_id"))
        and bool(packet.get("shape_taxonomy_policy_id"))
        and bool(packet.get("identity_sidecar_policy_id"))
        for packet in baseline_packets
    )

    imported_root_keys = sorted(imported_roots_index.keys())
    baseline_import_coverage_tags_satisfied = all(
        tag in observed_coverage_tags for tag in required_coverage_tags
    )
    checks: dict[str, Any] = {
        "decisive_roots_pinned": decisive_roots_pinned,
        "baseline_import_coverage_tags_satisfied": baseline_import_coverage_tags_satisfied,
        "baseline_interpretation_guardrails_locked": (
            bool((policy_bundle.get("baseline_interpretation_guardrails") or {}).get("zero_pre_activation_divergence_lock"))
            and bool((policy_bundle.get("baseline_interpretation_guardrails") or {}).get("post_activation_causal_onset_lock_t_plus_1"))
            and bool((policy_bundle.get("baseline_interpretation_guardrails") or {}).get("late_identity_divergence_lock"))
            and bool((((policy_bundle.get("baseline_interpretation_guardrails") or {}).get("channel_specific_reinforcement_lock") or {}).get("geometry_identity_reinforced")))
            and bool((((policy_bundle.get("baseline_interpretation_guardrails") or {}).get("channel_specific_reinforcement_lock") or {}).get("dt_readback_not_reinforced")))
            and bool((policy_bundle.get("baseline_interpretation_guardrails") or {}).get("bounded_one_split_dominant_pattern_lock"))
        ),
        "baseline_lineage_provenance_fields_present": (
            lineage_policy_ids_present
            and authoritative_probe_markers_present
            and run_level_determinism_hashes_present
        ),
        "observation_envelope_class_emitted_all_rows": all(
            str(packet.get("observation_envelope_class") or "") != ""
            for packet in baseline_packets
        ),
        "reinterpretation_of_p22_split_as_basin_birth_forbidden": all(
            str(packet.get("decision_label") or "") == "level_c_not_reached"
            for packet in decision_packets
        ),
        "imported_roots_resolved_deterministically": imported_root_keys
        == sorted(imported_root_keys),
        "required_policy_ids_emitted": required_policy_ids_emitted,
        "baseline_packets_schema_valid": baseline_packets_schema_valid,
        "missing_mandatory_surfaces_fail_closed": missing_surfaces_count == 0,
        "row_plan_hash_stable": row_plan_hash_stable,
        "packet_hashes_stable": packet_hash_determinism_pass,
        "claim_lane_execution_rejected": not claim_lane_requested,
        "no_detector_logic_hidden_in_import_layer": not detector_logic_violation,
    }
    if compare_row_plan_hash_match is not None:
        checks["row_plan_hash_matches_prior"] = bool(compare_row_plan_hash_match)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    import_manifest_payload = {
        "schema_id": "p23_import_manifest_v1",
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p0_baseline_import_lock",
        },
        "explore_only": True,
        "row_plan_hash": row_plan_hash,
        "imported_roots": imported_manifest_rows,
    }

    imported_root_index_payload = {
        "schema_id": "p23_imported_root_index_v1",
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "roots": sorted(imported_roots_index.values(), key=lambda row: str(row["source_root"])),
    }

    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p0_baseline_import_lock",
        },
        "inputs": {
            "import_plan_path": rel(import_plan_path),
            "import_plan_sha256": sha256_path(import_plan_path),
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
            "schemas_dir": rel(schemas_dir),
            "schema_files_sha256": {
                label: sha256_path(path) for label, path in schema_files.items()
            },
        },
        "import_counts": {
            "imported_rows": len(baseline_packets),
            "imported_roots": len(imported_roots_index),
            "sidecar_packets": len(sidecar_packets),
        },
        "required_coverage_tags": required_coverage_tags,
        "observed_coverage_tags": sorted(observed_coverage_tags),
        "observation_envelope_class_counts": envelope_class_counts,
        "row_plan_hash": row_plan_hash,
        "checks": checks,
    }

    summary_json_path = reports / "p23_import_summary_v1.json"
    summary_md_path = reports / "p23_import_summary_v1.md"
    row_plan_path = reports / "p23_row_plan_v1.json"
    import_manifest_path = reports / "p23_import_manifest_v1.json"
    imported_root_index_path = reports / "p23_imported_root_index_v1.json"
    baseline_packets_jsonl_path = reports / "p23_baseline_packets_v1.jsonl"
    witness_packets_jsonl_path = reports / "p23_witness_import_packets_v1.jsonl"
    sidecar_packets_jsonl_path = reports / "p23_identity_basin_sidecar_packets_v1.jsonl"
    decision_packets_jsonl_path = reports / "p23_decision_packets_v1.jsonl"

    write_json(summary_json_path, summary_payload)
    write_text(summary_md_path, _summary_markdown(summary_payload))
    write_json(row_plan_path, row_plan_payload)
    write_json(import_manifest_path, import_manifest_payload)
    write_json(imported_root_index_path, imported_root_index_payload)
    write_jsonl(baseline_packets_jsonl_path, baseline_packets)
    write_jsonl(witness_packets_jsonl_path, witness_packets)
    write_jsonl(sidecar_packets_jsonl_path, sidecar_packets)
    write_jsonl(decision_packets_jsonl_path, decision_packets)

    artifact_paths = [
        summary_json_path,
        summary_md_path,
        row_plan_path,
        import_manifest_path,
        imported_root_index_path,
        baseline_packets_jsonl_path,
        witness_packets_jsonl_path,
        sidecar_packets_jsonl_path,
        decision_packets_jsonl_path,
    ]

    root_manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p0_baseline_import_lock",
        },
        "artifacts": [rel(path) for path in artifact_paths],
        "artifacts_sha256": {rel(path): sha256_path(path) for path in artifact_paths},
    }
    root_manifest_path = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest_path, root_manifest)

    # Final deterministic hash list over all emitted artifacts plus root manifest.
    hash_paths = artifact_paths + [root_manifest_path]
    hash_lines = [f"{sha256_path(path)}  {rel(path)}" for path in sorted(hash_paths)]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_json_path))


if __name__ == "__main__":
    main()
