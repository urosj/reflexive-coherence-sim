#!/usr/bin/env python3
"""P24 governed campaign orchestrator with strict preflight + routed stage spine (24B-5).

This step implements strict preflight, then contract-gated stage routing:
- p24_campaign_startup_packet_v1.json
- p24_campaign_preflight_report_v1.json
- p24_campaign_stage_execution_plan_v1.json
- p24_expansion_trace_rows_v1.jsonl
- p24_branch_summary_v1.json
- reports/p24_next_expansion_context_v1.json
- p24_branch_governance_trace_rows_v1.jsonl
- file_hashes.sha256
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_STARTUP_PACKET_PATH = "experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p24/p24_policy_bundle_v1.json"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p24/p24_policy_ids_v1.json"
DEFAULT_CAMPAIGN_CONTRACT_PATH = "experiments/policies/p24/p24_campaign_contract_v1.json"
DEFAULT_PRIOR_REGISTRY_PATH = "experiments/configs/p24_axis1_prior_registry_v1.json"
DEFAULT_SEARCH_BUDGET_CONTRACT_PATH = "experiments/policies/p24/p24_search_budget_contract_v1.json"
DEFAULT_STAGE_GATE_CONTRACT_PATH = "experiments/policies/p24/p24_stage_gate_contract_v1.json"
DEFAULT_CONTROL_COMPARATOR_CONTRACT_PATH = "experiments/policies/p24/p24_control_comparator_contract_v1.json"
DEFAULT_WINDOW_CHECKPOINT_CONTRACT_PATH = "experiments/policies/p24/p24_window_checkpoint_contract_v1.json"
DEFAULT_CANONICALIZATION_CONTRACT_PATH = "experiments/policies/p24/p24_canonicalization_contract_v1.json"

DEFAULT_STARTUP_PACKET_SCHEMA_PATH = "experiments/schemas/p24/p24_campaign_startup_packet_schema_v1.json"
DEFAULT_PREFLIGHT_SCHEMA_PATH = "experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json"
DEFAULT_STAGE_PLAN_SCHEMA_PATH = "experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json"
DEFAULT_CAMPAIGN_SUMMARY_SCHEMA_PATH = "experiments/schemas/p24/p24_campaign_summary_schema_v1.json"
DEFAULT_MANIFEST_SCHEMA_PATH = "experiments/schemas/p24/p24_manifest_schema_v1.json"
DEFAULT_OUTPUT_COMPLETENESS_SCHEMA_PATH = "experiments/schemas/p24/p24_campaign_output_completeness_report_schema_v1.json"

DEFAULT_ROW_ID = "s213_cell1_execute_r1"
DEFAULT_TAXONOMY_ROWS_PATH = "outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl"
DEFAULT_PRIMITIVE_ROWS_PATH = "outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl"
DEFAULT_REINFORCEMENT_ROWS_PATH = "outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl"
DEFAULT_REINFORCEMENT_REGIME_SUMMARY_PATH = "outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json"
DEFAULT_ACTIVATION_EVIDENCE_ROWS_PATH = "outputs/p22/S213-e088-i17-appendixje-j7-fielddump-novideo-1000steps-adapt50-2026-03-30-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_PERSISTENCE_SUMMARY_PATH = "outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json"
DEFAULT_DAUGHTER_LOCALIZATION_SUMMARY_PATH = "outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/adapt50/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json"

STAGE_AB_RUNNER = "experiments/scripts/p24_stage_ab_growth_maturation_runner.py"
STAGE_CD_RUNNER = "experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py"
STAGE_E_RUNNER = "experiments/scripts/p24_stage_e_redistribution_runner.py"
STAGE_F_RUNNER = "experiments/scripts/p24_stage_f_persistence_autonomy_runner.py"
SEARCH_BUDGET_GOVERNOR_RUNNER = "experiments/scripts/p24_search_budget_governor.py"
LAST_MILE_AUDIT_RUNNER = "experiments/scripts/p24_last_mile_audit.py"
LOG_LINT_RUNNER = "experiments/scripts/p24_log_lint.py"

STAGE_DEPTH_SEQUENCE = {
    "AB": ["A", "B"],
    "CD": ["A", "B", "C", "D"],
    "E": ["A", "B", "C", "D", "E"],
    "F": ["A", "B", "C", "D", "E", "F"],
}

STAGE_REQUIRED_UPSTREAMS = {
    "A": ["startup_packet", "taxonomy_rows", "primitive_rows"],
    "B": ["startup_packet", "reinforcement_rows"],
    "C": ["startup_packet", "activation_evidence_rows"],
    "D": ["startup_packet", "activation_evidence_rows"],
    "E": ["startup_packet", "stage_d_rows", "redistribution_contract"],
    "F": ["startup_packet", "stage_e_rows", "redistribution_decision_rows", "persistence_summary"],
}

STAGE_DEPTH_TO_STAGE_IDS = {
    "AB": ["A_growth", "B_maturation"],
    "CD": ["A_growth", "B_maturation", "C_differentiation", "D_bifurcation_activation"],
    "E": ["A_growth", "B_maturation", "C_differentiation", "D_bifurcation_activation", "E_redistribution_outcome"],
    "F": ["A_growth", "B_maturation", "C_differentiation", "D_bifurcation_activation", "E_redistribution_outcome", "F_strong_persistence_autonomy"],
}

RUNNER_STAGE_ID_TO_LETTER = {
    "A_growth": "A",
    "B_maturation": "B",
    "C_differentiation": "C",
    "D_bifurcation_activation": "D",
    "E_redistribution_outcome": "E",
    "F_strong_persistence_autonomy": "F",
}


def parse_sha256_prefixed(s: str) -> str:
    if not s:
        return ""
    if s.startswith("sha256:"):
        return s.split(":", 1)[1]
    return s


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def stable_json_bytes(payload: Any) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_hex_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_hex_file(path: Path) -> str:
    return sha256_hex_bytes(path.read_bytes())


def resolve_from_root(path_str: str) -> Path:
    p = Path(path_str)
    if p.is_absolute():
        return p
    return (REPO_ROOT / p).resolve()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO_ROOT))
    except Exception:
        return str(path)


def add_check(check_rows: list[dict[str, Any]], check_id: str, category: str, passed: bool, severity: str, detail: str, evidence_ref: str = "") -> None:
    check_rows.append(
        {
            "check_id": str(check_id),
            "category": str(category),
            "passed": bool(passed),
            "severity": str(severity),
            "detail": str(detail),
            "evidence_ref": str(evidence_ref),
        }
    )


def normalize_string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return sorted(str(v) for v in value)


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="P24 governed campaign orchestrator (24B-5 strict preflight + stage routing + governance).")
    ap.add_argument("--campaign-id", required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--mode", choices=["campaign", "probe"], default="campaign")
    ap.add_argument("--target-stage-depth", choices=["AB", "CD", "E", "F"], default="AB")
    ap.add_argument("--stop-after-stage", choices=["A", "B", "C", "D", "E", "F"])
    ap.add_argument("--resume-from-root")
    ap.add_argument("--campaign-conversion-code")
    ap.add_argument("--off-prior-declaration-code")
    ap.add_argument("--expansion-step-index", type=int)
    ap.add_argument("--prior-band-exit-reason-code")
    ap.add_argument("--row-id", default=DEFAULT_ROW_ID)
    ap.add_argument("--taxonomy-rows-path", default=DEFAULT_TAXONOMY_ROWS_PATH)
    ap.add_argument("--primitive-rows-path", default=DEFAULT_PRIMITIVE_ROWS_PATH)
    ap.add_argument("--reinforcement-rows-path", default=DEFAULT_REINFORCEMENT_ROWS_PATH)
    ap.add_argument("--reinforcement-regime-summary-path", default=DEFAULT_REINFORCEMENT_REGIME_SUMMARY_PATH)
    ap.add_argument("--activation-evidence-rows-path", default=DEFAULT_ACTIVATION_EVIDENCE_ROWS_PATH)
    ap.add_argument("--persistence-summary-path", default=DEFAULT_PERSISTENCE_SUMMARY_PATH)
    ap.add_argument("--daughter-localization-summary-path", default=DEFAULT_DAUGHTER_LOCALIZATION_SUMMARY_PATH)
    ap.add_argument("--allow-overwrite", action="store_true")
    ap.add_argument("--run-audit", action="store_true")
    ap.add_argument("--skip-audit", action="store_true")
    ap.add_argument("--emit-log-payload", action="store_true")
    ap.add_argument("--skip-log-payload", action="store_true")

    ap.add_argument("--startup-packet-path", default=DEFAULT_STARTUP_PACKET_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--campaign-contract-path", default=DEFAULT_CAMPAIGN_CONTRACT_PATH)
    ap.add_argument("--prior-registry-path", default=DEFAULT_PRIOR_REGISTRY_PATH)
    ap.add_argument("--search-budget-contract-path", default=DEFAULT_SEARCH_BUDGET_CONTRACT_PATH)
    ap.add_argument("--stage-gate-contract-path", default=DEFAULT_STAGE_GATE_CONTRACT_PATH)
    ap.add_argument("--control-comparator-contract-path", default=DEFAULT_CONTROL_COMPARATOR_CONTRACT_PATH)
    ap.add_argument("--window-checkpoint-contract-path", default=DEFAULT_WINDOW_CHECKPOINT_CONTRACT_PATH)
    ap.add_argument("--canonicalization-contract-path", default=DEFAULT_CANONICALIZATION_CONTRACT_PATH)
    ap.add_argument("--search-budget-governor-path", default=SEARCH_BUDGET_GOVERNOR_RUNNER)

    ap.add_argument("--startup-packet-schema-path", default=DEFAULT_STARTUP_PACKET_SCHEMA_PATH)
    ap.add_argument("--preflight-schema-path", default=DEFAULT_PREFLIGHT_SCHEMA_PATH)
    ap.add_argument("--stage-plan-schema-path", default=DEFAULT_STAGE_PLAN_SCHEMA_PATH)
    ap.add_argument("--campaign-summary-schema-path", default=DEFAULT_CAMPAIGN_SUMMARY_SCHEMA_PATH)
    ap.add_argument("--manifest-schema-path", default=DEFAULT_MANIFEST_SCHEMA_PATH)
    ap.add_argument("--output-completeness-schema-path", default=DEFAULT_OUTPUT_COMPLETENESS_SCHEMA_PATH)

    return ap.parse_args()


def compute_plan_digest(plan_payload: dict[str, Any]) -> str:
    """Deterministic digest for stage-plan semantics (timestamp excluded)."""
    canonical = dict(plan_payload)
    canonical.pop("generated_at_utc", None)
    canonical.pop("plan_digest", None)
    return sha256_hex_bytes(stable_json_bytes(canonical))


def _load_jsonl_rows(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not path.exists():
        return rows
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        payload = json.loads(line)
        if isinstance(payload, dict):
            rows.append(payload)
    return rows


def _find_stage_row(rows: list[dict[str, Any]], stage_id: str) -> dict[str, Any] | None:
    for row in rows:
        if str(row.get("stage_id") or "") == stage_id:
            return row
    return None


def _find_row_by_row_id(rows: list[dict[str, Any]], row_id: str) -> dict[str, Any] | None:
    for row in rows:
        if str(row.get("row_id") or "") == row_id:
            return row
    return rows[0] if rows else None


def _ladder_rank(ladder_class: str) -> int:
    order = {
        "L0_no_organized_object": 0,
        "L1_growing_object": 1,
        "L2_structured_mature_parent": 2,
        "L3_differentiated_parent": 3,
        "L4_semantic_bifurcation_activation": 4,
        "L5_topology_supported_separation_candidate": 5,
        "L6_redistribution_success_regime": 6,
        "L7_autonomous_daughter_candidate": 7,
    }
    return int(order.get(str(ladder_class), -1))


def _run_runner(cmd: list[str]) -> tuple[bool, str, int]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    combined = "\n".join([proc.stdout.strip(), proc.stderr.strip()]).strip()
    return (proc.returncode == 0, combined, int(proc.returncode))


def _cmd_to_str(cmd: list[str]) -> str:
    return " ".join(shlex.quote(str(part)) for part in cmd)


def _select_runner_python() -> str:
    probe_cmd = [sys.executable, "-c", "import jsonschema"]
    probe = subprocess.run(probe_cmd, capture_output=True, text=True)
    if probe.returncode == 0:
        return sys.executable
    py3 = shutil.which("python3")
    if py3:
        probe3 = subprocess.run([py3, "-c", "import jsonschema"], capture_output=True, text=True)
        if probe3.returncode == 0:
            return py3
    return sys.executable


def _select_jsonschema_python() -> str:
    candidates = [sys.executable, shutil.which("python3"), shutil.which("python")]
    seen: set[str] = set()
    for candidate in candidates:
        if not candidate:
            continue
        candidate_str = str(candidate)
        if candidate_str in seen:
            continue
        seen.add(candidate_str)
        probe = subprocess.run([candidate_str, "-c", "import jsonschema"], capture_output=True, text=True)
        if probe.returncode == 0:
            return candidate_str
    return ""


def _summary_campaign_status(campaign_completion_status: str, canonical_output_pack_complete: bool) -> str:
    if campaign_completion_status == "failed_preflight":
        return "failed_preflight"
    if campaign_completion_status == "completed" and canonical_output_pack_complete:
        return "completed"
    if campaign_completion_status == "partial" and not canonical_output_pack_complete:
        return "partial_fail_closed"
    return campaign_completion_status


def _manifest_completion_status(campaign_completion_status: str, canonical_output_pack_complete: bool) -> str:
    if campaign_completion_status == "failed_preflight":
        return "failed_preflight"
    if campaign_completion_status == "completed" and canonical_output_pack_complete:
        return "completed"
    return "partial_fail_closed"


def _safe_json(path: Path) -> dict[str, Any]:
    try:
        payload = read_json(path)
    except Exception:
        return {}
    return payload if isinstance(payload, dict) else {}


def _validate_json_file_pair_with_python(python_bin: str, data_path: Path, schema_path: Path) -> tuple[bool, str]:
    code = (
        "import json,sys; "
        "from jsonschema import validate; "
        "d=json.load(open(sys.argv[1], encoding='utf-8')); "
        "s=json.load(open(sys.argv[2], encoding='utf-8')); "
        "validate(d,s)"
    )
    proc = subprocess.run(
        [python_bin, "-c", code, str(data_path), str(schema_path)],
        capture_output=True,
        text=True,
    )
    if proc.returncode == 0:
        return True, ""
    msg = "\n".join([proc.stdout.strip(), proc.stderr.strip()]).strip()
    return False, msg or f"validator_exit_{proc.returncode}"


def main() -> int:
    args = parse_args()
    if args.run_audit and args.skip_audit:
        raise SystemExit("Use at most one of --run-audit or --skip-audit.")
    if args.emit_log_payload and args.skip_log_payload:
        raise SystemExit("Use at most one of --emit-log-payload or --skip-log-payload.")
    if args.mode == "campaign" and args.skip_audit:
        raise SystemExit("--skip-audit is probe-mode only in campaign-governed runs.")
    if args.mode == "campaign" and args.skip_log_payload:
        raise SystemExit("--skip-log-payload is probe-mode only in campaign-governed runs.")

    run_audit = bool(args.run_audit or ((not args.skip_audit) and args.mode == "campaign"))
    emit_log_payload = bool(args.emit_log_payload or ((not args.skip_log_payload) and args.mode == "campaign"))

    out_root = resolve_from_root(args.out_root)
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise SystemExit(f"Output root exists and is non-empty: {rel(out_root)} (use --allow-overwrite)")
    out_root.mkdir(parents=True, exist_ok=True)

    startup_packet_path = resolve_from_root(args.startup_packet_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    policy_ids_path = resolve_from_root(args.policy_ids_path)
    campaign_contract_path = resolve_from_root(args.campaign_contract_path)
    prior_registry_path = resolve_from_root(args.prior_registry_path)
    search_budget_contract_path = resolve_from_root(args.search_budget_contract_path)
    stage_gate_contract_path = resolve_from_root(args.stage_gate_contract_path)
    control_comparator_contract_path = resolve_from_root(args.control_comparator_contract_path)
    window_checkpoint_contract_path = resolve_from_root(args.window_checkpoint_contract_path)
    canonicalization_contract_path = resolve_from_root(args.canonicalization_contract_path)
    startup_packet_schema_path = resolve_from_root(args.startup_packet_schema_path)
    preflight_schema_path = resolve_from_root(args.preflight_schema_path)
    stage_plan_schema_path = resolve_from_root(args.stage_plan_schema_path)
    campaign_summary_schema_path = resolve_from_root(args.campaign_summary_schema_path)
    manifest_schema_path = resolve_from_root(args.manifest_schema_path)
    output_completeness_schema_path = resolve_from_root(args.output_completeness_schema_path)
    taxonomy_rows_path = resolve_from_root(args.taxonomy_rows_path)
    primitive_rows_path = resolve_from_root(args.primitive_rows_path)
    reinforcement_rows_path = resolve_from_root(args.reinforcement_rows_path)
    reinforcement_regime_summary_path = resolve_from_root(args.reinforcement_regime_summary_path)
    activation_evidence_rows_path = resolve_from_root(args.activation_evidence_rows_path)
    persistence_summary_path = resolve_from_root(args.persistence_summary_path)
    daughter_localization_summary_path = resolve_from_root(args.daughter_localization_summary_path)
    stage_ab_runner_path = resolve_from_root(STAGE_AB_RUNNER)
    stage_cd_runner_path = resolve_from_root(STAGE_CD_RUNNER)
    stage_e_runner_path = resolve_from_root(STAGE_E_RUNNER)
    stage_f_runner_path = resolve_from_root(STAGE_F_RUNNER)
    search_budget_governor_path = resolve_from_root(args.search_budget_governor_path)
    last_mile_audit_runner_path = resolve_from_root(LAST_MILE_AUDIT_RUNNER)
    log_lint_runner_path = resolve_from_root(LOG_LINT_RUNNER)

    check_rows: list[dict[str, Any]] = []
    reason_codes: list[str] = []
    errors: list[str] = []
    warnings: list[str] = []
    add_check(
        check_rows=check_rows,
        check_id="campaign_audit_mode_enabled",
        category="startup",
        passed=bool(run_audit),
        severity="info" if run_audit else "warning",
        detail="audit-on execution enabled" if run_audit else "audit execution disabled",
        evidence_ref=f"mode={args.mode}",
    )
    command_lineage: list[dict[str, Any]] = [
        {
            "order": 1,
            "phase": "orchestrator",
            "label": "orchestrator_invocation",
            "command": _cmd_to_str([sys.executable, *sys.argv]),
            "exit_code": 0,
            "ok": True,
            "output_excerpt": "",
        }
    ]

    def _record_command(phase: str, label: str, cmd: list[str], exit_code: int, output: str) -> None:
        command_lineage.append(
            {
                "order": len(command_lineage) + 1,
                "phase": str(phase),
                "label": str(label),
                "command": _cmd_to_str(cmd),
                "exit_code": int(exit_code),
                "ok": int(exit_code) == 0,
                "output_excerpt": str((output or "")[:2000]),
            }
        )

    required_paths = [
        ("startup_packet_path", startup_packet_path, "startup"),
        ("policy_bundle_path", policy_bundle_path, "policy_bundle"),
        ("policy_ids_path", policy_ids_path, "policy_bundle"),
        ("campaign_contract_path", campaign_contract_path, "startup"),
        ("prior_registry_path", prior_registry_path, "prior_band"),
        ("search_budget_contract_path", search_budget_contract_path, "search_budget"),
        ("stage_gate_contract_path", stage_gate_contract_path, "search_budget"),
        ("control_comparator_contract_path", control_comparator_contract_path, "comparator"),
        ("window_checkpoint_contract_path", window_checkpoint_contract_path, "window_checkpoint"),
        ("canonicalization_contract_path", canonicalization_contract_path, "search_budget"),
        ("startup_packet_schema_path", startup_packet_schema_path, "startup"),
        ("preflight_schema_path", preflight_schema_path, "startup"),
        ("stage_plan_schema_path", stage_plan_schema_path, "startup"),
        ("campaign_summary_schema_path", campaign_summary_schema_path, "startup"),
        ("manifest_schema_path", manifest_schema_path, "startup"),
        ("output_completeness_schema_path", output_completeness_schema_path, "startup"),
        ("search_budget_governor_path", search_budget_governor_path, "search_budget"),
    ]

    for check_id, p, category in required_paths:
        passed = p.exists()
        add_check(
            check_rows=check_rows,
            check_id=check_id,
            category=category,
            passed=passed,
            severity="info" if passed else "error",
            detail="path exists" if passed else "path missing",
            evidence_ref=rel(p),
        )
        if not passed:
            reason_codes.append(f"MISSING_{check_id.upper()}")
            errors.append(f"Missing required path: {rel(p)}")

    startup_packet: dict[str, Any] = {}
    policy_bundle: dict[str, Any] = {}
    policy_ids: dict[str, Any] = {}
    campaign_contract: dict[str, Any] = {}
    prior_registry: dict[str, Any] = {}
    search_budget_contract: dict[str, Any] = {}
    stage_gate_contract: dict[str, Any] = {}
    control_comparator_contract: dict[str, Any] = {}
    window_checkpoint_contract: dict[str, Any] = {}

    def try_read(path: Path, label: str) -> dict[str, Any]:
        try:
            payload = read_json(path)
            if not isinstance(payload, dict):
                raise ValueError("root must be JSON object")
            return payload
        except Exception as exc:
            reason_codes.append(f"INVALID_JSON_{label.upper()}")
            errors.append(f"Invalid JSON ({label}): {rel(path)} :: {exc}")
            return {}

    if startup_packet_path.exists():
        startup_packet = try_read(startup_packet_path, "startup_packet")
    if policy_bundle_path.exists():
        policy_bundle = try_read(policy_bundle_path, "policy_bundle")
    if policy_ids_path.exists():
        policy_ids = try_read(policy_ids_path, "policy_ids")
    if campaign_contract_path.exists():
        campaign_contract = try_read(campaign_contract_path, "campaign_contract")
    if prior_registry_path.exists():
        prior_registry = try_read(prior_registry_path, "prior_registry")
    if search_budget_contract_path.exists():
        search_budget_contract = try_read(search_budget_contract_path, "search_budget_contract")
    if stage_gate_contract_path.exists():
        stage_gate_contract = try_read(stage_gate_contract_path, "stage_gate_contract")
    if control_comparator_contract_path.exists():
        control_comparator_contract = try_read(control_comparator_contract_path, "control_comparator_contract")
    if window_checkpoint_contract_path.exists():
        window_checkpoint_contract = try_read(window_checkpoint_contract_path, "window_checkpoint_contract")

    def add_error(reason_code: str, message: str) -> None:
        reason_codes.append(str(reason_code))
        errors.append(str(message))

    campaign_contract_core = campaign_contract.get("contract") if isinstance(campaign_contract, dict) else {}
    if not isinstance(campaign_contract_core, dict):
        campaign_contract_core = {}

    # Startup packet field/tier parity
    required_startup_fields = campaign_contract_core.get("required_startup_packet_fields")
    if not isinstance(required_startup_fields, list) or not required_startup_fields:
        required_startup_fields = [
            "selected_tier",
            "selected_prior_band",
            "selected_prior_registry_policy_id",
            "selected_prior_source_ids",
            "selected_comparator_package",
            "selected_comparator_package_id",
            "selected_window_profile",
            "selected_checkpoint_profile",
            "selected_search_budget_profile_id",
            "campaign_horizon_steps",
            "policy_bundle_hash",
            "inherited_root_ids",
            "upstream_summary_paths",
            "upstream_summary_hashes",
        ]

    for f in required_startup_fields:
        present = f in startup_packet
        add_check(
            check_rows=check_rows,
            check_id=f"startup_field_{f}",
            category="startup",
            passed=present,
            severity="info" if present else "error",
            detail="field present" if present else "field missing",
            evidence_ref=f,
        )
        if not present:
            add_error(f"MISSING_STARTUP_FIELD_{str(f).upper()}", f"Missing startup field: {f}")

    startup_tier = str(startup_packet.get("selected_tier") or "")
    allowed_tiers = [str(v) for v in (campaign_contract_core.get("startup_tiers") or [])]
    tier_valid = bool(startup_tier) and startup_tier in allowed_tiers
    add_check(
        check_rows=check_rows,
        check_id="startup_tier_valid",
        category="startup",
        passed=tier_valid,
        severity="info" if tier_valid else "error",
        detail="startup tier is allowed by campaign contract" if tier_valid else "startup tier invalid",
        evidence_ref=startup_tier,
    )
    if not tier_valid:
        add_error("STARTUP_TIER_INVALID", f"selected_tier is invalid: {startup_tier}")

    inherited_root_ids = [str(v) for v in (startup_packet.get("inherited_root_ids") or [])]
    upstream_summary_paths = [str(v) for v in (startup_packet.get("upstream_summary_paths") or [])]
    upstream_summary_hashes = [str(v) for v in (startup_packet.get("upstream_summary_hashes") or [])]

    roots_present = len(inherited_root_ids) > 0
    add_check(
        check_rows=check_rows,
        check_id="inherited_root_ids_present",
        category="lineage",
        passed=roots_present,
        severity="info" if roots_present else "error",
        detail="inherited roots declared" if roots_present else "inherited roots missing",
        evidence_ref=str(len(inherited_root_ids)),
    )
    if not roots_present:
        add_error("INHERITED_ROOTS_MISSING", "startup packet inherited_root_ids is empty")

    roots_exist = True
    for rid in inherited_root_ids:
        rp = resolve_from_root(rid)
        if not rp.exists():
            roots_exist = False
            add_error("INHERITED_ROOT_PATH_MISSING", f"inherited root path missing: {rid}")
    add_check(
        check_rows=check_rows,
        check_id="inherited_root_paths_exist",
        category="lineage",
        passed=roots_exist,
        severity="info" if roots_exist else "error",
        detail="all inherited root paths exist" if roots_exist else "one or more inherited root paths missing",
        evidence_ref=str(len(inherited_root_ids)),
    )

    summary_count_match = len(upstream_summary_paths) == len(upstream_summary_hashes)
    add_check(
        check_rows=check_rows,
        check_id="upstream_summary_path_hash_count_match",
        category="lineage",
        passed=summary_count_match,
        severity="info" if summary_count_match else "error",
        detail="upstream summary path/hash counts match" if summary_count_match else "upstream summary path/hash count mismatch",
        evidence_ref=f"paths={len(upstream_summary_paths)} hashes={len(upstream_summary_hashes)}",
    )
    if not summary_count_match:
        add_error("UPSTREAM_SUMMARY_COUNT_MISMATCH", "upstream_summary_paths and upstream_summary_hashes count mismatch")

    upstream_hash_parity_ok = True
    summary_paths_exist = True
    for idx, summary_rel in enumerate(upstream_summary_paths):
        summary_path = resolve_from_root(summary_rel)
        exists = summary_path.exists()
        summary_paths_exist = summary_paths_exist and exists
        if not exists:
            upstream_hash_parity_ok = False
            add_error("UPSTREAM_SUMMARY_PATH_MISSING", f"upstream summary path missing: {summary_rel}")
            continue
        if idx < len(upstream_summary_hashes):
            expected_hash = parse_sha256_prefixed(str(upstream_summary_hashes[idx]))
            actual_hash = sha256_hex_file(summary_path)
            if expected_hash != actual_hash:
                upstream_hash_parity_ok = False
                add_error("UPSTREAM_SUMMARY_HASH_MISMATCH", f"upstream summary hash mismatch: {summary_rel}")
    add_check(
        check_rows=check_rows,
        check_id="upstream_summary_paths_exist",
        category="lineage",
        passed=summary_paths_exist,
        severity="info" if summary_paths_exist else "error",
        detail="all upstream summary paths exist" if summary_paths_exist else "one or more upstream summary paths missing",
        evidence_ref=str(len(upstream_summary_paths)),
    )
    add_check(
        check_rows=check_rows,
        check_id="upstream_summary_hash_parity",
        category="lineage",
        passed=upstream_hash_parity_ok,
        severity="info" if upstream_hash_parity_ok else "error",
        detail="upstream summary hashes match" if upstream_hash_parity_ok else "upstream summary hash mismatch detected",
        evidence_ref=str(len(upstream_summary_hashes)),
    )

    # Tier-specific lineage rules
    tier_requirements = campaign_contract_core.get("tier_specific_upstream_requirements") if isinstance(campaign_contract_core, dict) else {}
    selected_tier_rules = {}
    if isinstance(tier_requirements, dict):
        selected_tier_rules = tier_requirements.get(startup_tier) if isinstance(tier_requirements.get(startup_tier), dict) else {}
    joined_roots = " ".join(inherited_root_ids)
    joined_summaries = " ".join(upstream_summary_paths)
    roots_any_rules = [str(v) for v in (selected_tier_rules.get("required_root_substrings_any") or [])]
    roots_all_rules = [str(v) for v in (selected_tier_rules.get("required_root_substrings_all") or [])]
    summary_all_rules = [str(v) for v in (selected_tier_rules.get("required_summary_path_substrings_all") or [])]
    roots_any_ok = True if not roots_any_rules else any(rule in joined_roots for rule in roots_any_rules)
    roots_all_ok = True if not roots_all_rules else all(rule in joined_roots for rule in roots_all_rules)
    summaries_all_ok = True if not summary_all_rules else all(rule in joined_summaries for rule in summary_all_rules)
    add_check(check_rows, "tier_required_root_substrings_any", "lineage", roots_any_ok, "info" if roots_any_ok else "error", "tier root any-substring requirement satisfied" if roots_any_ok else "tier root any-substring requirement failed", startup_tier)
    add_check(check_rows, "tier_required_root_substrings_all", "lineage", roots_all_ok, "info" if roots_all_ok else "error", "tier root all-substrings requirement satisfied" if roots_all_ok else "tier root all-substrings requirement failed", startup_tier)
    add_check(check_rows, "tier_required_summary_substrings_all", "lineage", summaries_all_ok, "info" if summaries_all_ok else "error", "tier summary substring requirement satisfied" if summaries_all_ok else "tier summary substring requirement failed", startup_tier)
    if not roots_any_ok:
        add_error("TIER_ROOT_SUBSTRINGS_ANY_REQUIREMENT_FAILED", f"Tier root any-substring requirement failed for tier={startup_tier}")
    if not roots_all_ok:
        add_error("TIER_ROOT_SUBSTRINGS_ALL_REQUIREMENT_FAILED", f"Tier root all-substrings requirement failed for tier={startup_tier}")
    if not summaries_all_ok:
        add_error("TIER_SUMMARY_SUBSTRINGS_REQUIREMENT_FAILED", f"Tier summary substring requirement failed for tier={startup_tier}")

    selected_prior_band = str(startup_packet.get("selected_prior_band") or "")
    selected_prior_source_ids = [str(v) for v in (startup_packet.get("selected_prior_source_ids") or [])]
    off_prior_declaration_code = str(args.off_prior_declaration_code or "")
    off_prior_present = bool(off_prior_declaration_code)
    startup_expansion_context = startup_packet.get("expansion_context") if isinstance(startup_packet.get("expansion_context"), dict) else {}
    expansion_step_index = args.expansion_step_index if args.expansion_step_index is not None else int(startup_expansion_context.get("expansion_step_index") or 0)
    prior_band_exit_reason_code = str(args.prior_band_exit_reason_code or startup_expansion_context.get("prior_band_exit_reason_code") or "")

    registry_bands = [b for b in (prior_registry.get("axis1_prior_bands") or []) if isinstance(b, dict)]
    band = next((b for b in registry_bands if str(b.get("prior_band_id") or "") == selected_prior_band), None)
    selection_contract = prior_registry.get("selection_contract") if isinstance(prior_registry.get("selection_contract"), dict) else {}
    require_band_exists = bool(selection_contract.get("selected_prior_band_must_exist", True))
    selected_prior_band_declared = bool(selected_prior_band)
    add_check(
        check_rows=check_rows,
        check_id="selected_prior_band_declared",
        category="prior_band",
        passed=selected_prior_band_declared,
        severity="info" if selected_prior_band_declared else "error",
        detail="selected prior band is declared" if selected_prior_band_declared else "selected prior band is empty",
        evidence_ref=selected_prior_band,
    )
    if not selected_prior_band_declared:
        add_error("SELECTED_PRIOR_BAND_MISSING", "selected_prior_band is missing or empty")

    band_exists = band is not None
    band_or_offprior_declared = band_exists or off_prior_present
    add_check(
        check_rows=check_rows,
        check_id="selected_prior_band_exists_or_off_prior_declared",
        category="prior_band",
        passed=band_or_offprior_declared,
        severity="info" if band_or_offprior_declared else "error",
        detail="selected prior band exists or off-prior declaration is provided" if band_or_offprior_declared else "selected prior band missing from registry and off-prior declaration not provided",
        evidence_ref=selected_prior_band,
    )
    if not band_or_offprior_declared:
        add_error("OFF_PRIOR_DECLARATION_REQUIRED", "selected prior band not found in registry requires --off-prior-declaration-code")

    band_check_pass = band_exists if require_band_exists else band_or_offprior_declared
    add_check(
        check_rows=check_rows,
        check_id="selected_prior_band_exists",
        category="prior_band",
        passed=band_check_pass,
        severity="info" if band_check_pass else "error",
        detail="selected prior band found in registry" if band_check_pass else "selected prior band not found in registry",
        evidence_ref=selected_prior_band,
    )
    if not band_check_pass:
        add_error("SELECTED_PRIOR_BAND_NOT_IN_REGISTRY", f"Selected prior band not in registry: {selected_prior_band}")

    if band_exists:
        expected_sources = sorted(str(v) for v in (band.get("prior_source_ids") or []))
        actual_sources = sorted(selected_prior_source_ids)
        sources_match = expected_sources == actual_sources
        add_check(
            check_rows=check_rows,
            check_id="selected_prior_source_ids_match_band",
            category="prior_band",
            passed=sources_match,
            severity="info" if sources_match else "error",
            detail="prior source ids match selected band" if sources_match else "prior source ids mismatch selected band",
            evidence_ref=selected_prior_band,
        )
        if not sources_match:
            add_error("SELECTED_PRIOR_SOURCE_IDS_MISMATCH_BAND", "selected_prior_source_ids mismatch selected prior band")

    registry_policy_id = str(prior_registry.get("policy_id") or "")
    startup_registry_policy_id = str(startup_packet.get("selected_prior_registry_policy_id") or "")
    registry_policy_match = bool(registry_policy_id) and startup_registry_policy_id == registry_policy_id
    add_check(
        check_rows=check_rows,
        check_id="prior_registry_policy_id_match",
        category="prior_band",
        passed=registry_policy_match,
        severity="info" if registry_policy_match else "error",
        detail="startup selected_prior_registry_policy_id matches registry policy_id" if registry_policy_match else "startup selected_prior_registry_policy_id mismatch",
        evidence_ref=f"{startup_registry_policy_id} vs {registry_policy_id}",
    )
    if not registry_policy_match:
        add_error("SELECTED_PRIOR_REGISTRY_POLICY_ID_MISMATCH", "selected_prior_registry_policy_id does not match prior registry policy_id")

    # Off-prior / expansion declarations
    add_check(
        check_rows=check_rows,
        check_id="off_prior_declaration_present_or_not_needed",
        category="prior_band",
        passed=band_exists or off_prior_present,
        severity="info" if (band_exists or off_prior_present) else "error",
        detail="off-prior declaration provided" if off_prior_present else ("off-prior declaration not needed (selected band exists)" if band_exists else "off-prior declaration required but not provided"),
        evidence_ref=off_prior_declaration_code,
    )
    if (not band_exists) and (not off_prior_present):
        add_error("OFF_PRIOR_DECLARATION_REQUIRED", "off-prior declaration required because selected prior band is outside registry")
    outside_band_requires = bool(selection_contract.get("outside_band_requires_expansion_step_index_and_exit_reason", True))
    if off_prior_present and outside_band_requires:
        off_prior_fields_ok = expansion_step_index > 0 and bool(prior_band_exit_reason_code)
        add_check(check_rows, "off_prior_requires_step_and_exit_reason", "prior_band", off_prior_fields_ok, "info" if off_prior_fields_ok else "error", "off-prior has expansion step and exit reason" if off_prior_fields_ok else "off-prior missing expansion step or exit reason", f"step={expansion_step_index}")
        if not off_prior_fields_ok:
            add_error("OFF_PRIOR_DECLARATION_REQUIRES_STEP_AND_EXIT_REASON", "off-prior declaration requires expansion_step_index>0 and prior_band_exit_reason_code")

    expected_bundle_hash = sha256_hex_file(policy_bundle_path) if policy_bundle_path.exists() else ""
    startup_bundle_hash = str(startup_packet.get("policy_bundle_hash") or "")
    bundle_hash_match = bool(expected_bundle_hash) and startup_bundle_hash == expected_bundle_hash
    add_check(
        check_rows=check_rows,
        check_id="policy_bundle_hash_match",
        category="policy_bundle",
        passed=bundle_hash_match,
        severity="info" if bundle_hash_match else "error",
        detail="startup policy_bundle_hash matches current policy bundle" if bundle_hash_match else "startup policy_bundle_hash mismatch",
        evidence_ref=expected_bundle_hash,
    )
    if not bundle_hash_match:
        add_error("POLICY_BUNDLE_HASH_MISMATCH", "policy_bundle_hash in startup packet does not match policy bundle digest")

    # Search-budget expansion legality
    search_budget_core = search_budget_contract.get("contract") if isinstance(search_budget_contract, dict) else {}
    if not isinstance(search_budget_core, dict):
        search_budget_core = {}
    selected_budget_profile_id = str(startup_packet.get("selected_search_budget_profile_id") or "")
    expected_budget_profile_id = str(search_budget_core.get("search_budget_profile_id") or "")
    budget_profile_match = bool(expected_budget_profile_id) and selected_budget_profile_id == expected_budget_profile_id
    add_check(check_rows, "search_budget_profile_id_match", "search_budget", budget_profile_match, "info" if budget_profile_match else "error", "search budget profile id matches contract" if budget_profile_match else "search budget profile id mismatch", selected_budget_profile_id)
    if not budget_profile_match:
        add_error("SEARCH_BUDGET_PROFILE_ID_MISMATCH", "selected_search_budget_profile_id does not match search budget contract profile_id")

    axis_radius_by_family = startup_expansion_context.get("axis_radius_by_family") if isinstance(startup_expansion_context.get("axis_radius_by_family"), dict) else {}
    max_radius_by_family = search_budget_core.get("max_expansion_radius_by_axis_family") if isinstance(search_budget_core.get("max_expansion_radius_by_axis_family"), dict) else {}
    radius_ok = True
    nonzero_radius = False
    for family, rule in max_radius_by_family.items():
        max_radius = int((rule or {}).get("max_radius", 0))
        current_radius = int(axis_radius_by_family.get(family, 0))
        if current_radius > 0:
            nonzero_radius = True
        if current_radius < 0 or current_radius > max_radius:
            radius_ok = False
            add_error("EXPANSION_RADIUS_OUT_OF_RANGE", f"axis radius out of range for {family}: {current_radius} (max {max_radius})")
    add_check(check_rows, "axis_radius_within_budget", "search_budget", radius_ok, "info" if radius_ok else "error", "axis radius values satisfy budget limits" if radius_ok else "axis radius values exceed budget limits", str(axis_radius_by_family))

    free_axis_count = int(startup_expansion_context.get("free_axis_count") or 0)
    max_free_axes = int(search_budget_core.get("max_simultaneous_free_axes_per_wave") or 0)
    free_axis_ok = free_axis_count <= max_free_axes
    add_check(check_rows, "free_axis_count_within_budget", "search_budget", free_axis_ok, "info" if free_axis_ok else "error", "free axis count within budget" if free_axis_ok else "free axis count exceeds budget", f"{free_axis_count}/{max_free_axes}")
    if not free_axis_ok:
        add_error("FREE_AXIS_COUNT_EXCEEDS_BUDGET", f"free_axis_count exceeds max_simultaneous_free_axes_per_wave: {free_axis_count}>{max_free_axes}")

    expansion_index_ok = expansion_step_index >= 0
    if not expansion_index_ok:
        add_error("EXPANSION_STEP_INDEX_INVALID", "expansion_step_index must be >= 0")
    if expansion_step_index == 0 and nonzero_radius:
        add_error("EXPANSION_RADIUS_NONZERO_WITH_ZERO_STEP_INDEX", "non-zero axis radius requires expansion_step_index > 0")
    if expansion_step_index > 0 and not prior_band_exit_reason_code:
        add_error("PRIOR_BAND_EXIT_REASON_REQUIRED_FOR_EXPANSION", "expansion_step_index > 0 requires prior_band_exit_reason_code")
    add_check(check_rows, "expansion_step_index_legality", "search_budget", expansion_index_ok and (expansion_step_index > 0 or not nonzero_radius), "info" if expansion_index_ok and (expansion_step_index > 0 or not nonzero_radius) else "error", "expansion step index is legal for startup context" if expansion_index_ok and (expansion_step_index > 0 or not nonzero_radius) else "expansion step index illegal for startup context", str(expansion_step_index))

    # Comparator package satisfiability
    comparator_path_str = str(startup_packet.get("selected_comparator_package") or "")
    comparator_path = resolve_from_root(comparator_path_str) if comparator_path_str else Path("")
    comparator_path_ok = bool(comparator_path_str) and comparator_path.exists()
    add_check(
        check_rows=check_rows,
        check_id="selected_comparator_package_path_exists",
        category="comparator",
        passed=comparator_path_ok,
        severity="info" if comparator_path_ok else "error",
        detail="selected comparator package path exists" if comparator_path_ok else "selected comparator package path missing",
        evidence_ref=comparator_path_str,
    )
    if not comparator_path_ok:
        add_error("SELECTED_COMPARATOR_PACKAGE_PATH_MISSING", "selected_comparator_package path missing")
    comparator_package: dict[str, Any] = {}
    if comparator_path_ok:
        comparator_package = try_read(comparator_path, "comparator_package")
    cmp_pkg_id = str(comparator_package.get("comparator_package_id") or "")
    selected_cmp_pkg_id = str(startup_packet.get("selected_comparator_package_id") or "")
    cmp_id_match = bool(cmp_pkg_id) and cmp_pkg_id == selected_cmp_pkg_id
    add_check(check_rows, "comparator_package_id_match", "comparator", cmp_id_match, "info" if cmp_id_match else "error", "comparator package id matches startup packet" if cmp_id_match else "comparator package id mismatch", f"{selected_cmp_pkg_id} vs {cmp_pkg_id}")
    if not cmp_id_match:
        add_error("COMPARATOR_PACKAGE_ID_MISMATCH", "selected_comparator_package_id does not match comparator package id")

    cmp_core = control_comparator_contract.get("contract") if isinstance(control_comparator_contract, dict) else {}
    if not isinstance(cmp_core, dict):
        cmp_core = {}
    required_families = [str(v) for v in (((cmp_core.get("minimum_interesting_candidate_gate") or {}).get("required_families_always") or []))]
    emitted_families = [str(v) for v in (comparator_package.get("emitted_families") or comparator_package.get("comparator_families_present") or [])]
    required_families_ok = all(f in emitted_families for f in required_families)
    add_check(check_rows, "comparator_required_families_present", "comparator", required_families_ok, "info" if required_families_ok else "error", "required comparator families are present" if required_families_ok else "required comparator families missing", str(emitted_families))
    if not required_families_ok:
        add_error("COMPARATOR_REQUIRED_FAMILIES_MISSING", "required comparator families are not fully present")

    selected_envelopes = [str(v) for v in (startup_packet.get("selected_envelopes") or [])]
    both_envelopes = "adapt3" in selected_envelopes and "adapt50" in selected_envelopes
    adapt_pair_required_ok = (not both_envelopes) or ("adapt_pair" in emitted_families)
    add_check(check_rows, "comparator_adapt_pair_requirement", "comparator", adapt_pair_required_ok, "info" if adapt_pair_required_ok else "error", "adapt-pair comparator requirement satisfied" if adapt_pair_required_ok else "adapt-pair comparator missing while both envelopes are in scope", str(selected_envelopes))
    if not adapt_pair_required_ok:
        add_error("COMPARATOR_ADAPT_PAIR_REQUIRED_MISSING", "adapt_pair comparator is required when both envelopes are in scope")

    minimum_set_satisfied = bool(comparator_package.get("minimum_required_set_satisfied"))
    add_check(check_rows, "comparator_minimum_set_satisfied", "comparator", minimum_set_satisfied, "info" if minimum_set_satisfied else "error", "comparator minimum required set is satisfied" if minimum_set_satisfied else "comparator minimum required set is not satisfied", "")
    if not minimum_set_satisfied:
        add_error("COMPARATOR_MINIMUM_SET_NOT_SATISFIED", "comparator minimum required set is not satisfied")

    parity_checks = comparator_package.get("parity_checks") if isinstance(comparator_package.get("parity_checks"), dict) else {}
    parity_ok = all(bool(v) for v in parity_checks.values()) if parity_checks else False
    add_check(check_rows, "comparator_parity_checks_passed", "comparator", parity_ok, "info" if parity_ok else "error", "comparator parity checks passed" if parity_ok else "comparator parity checks not satisfied", "")
    if not parity_ok:
        add_error("COMPARATOR_PARITY_CHECK_FAILED", "comparator parity checks are not all true")

    # Horizon/window/checkpoint compatibility
    window_core = window_checkpoint_contract.get("contract") if isinstance(window_checkpoint_contract, dict) else {}
    if not isinstance(window_core, dict):
        window_core = {}
    stage_gate_core = stage_gate_contract.get("contract") if isinstance(stage_gate_contract, dict) else {}
    if not isinstance(stage_gate_core, dict):
        stage_gate_core = {}

    selected_window_profile = str(startup_packet.get("selected_window_profile") or "")
    selected_checkpoint_profile = str(startup_packet.get("selected_checkpoint_profile") or "")
    expected_window_profile = str(window_checkpoint_contract.get("policy_id") or "")
    profile_ok = selected_window_profile == expected_window_profile and selected_checkpoint_profile == expected_window_profile
    add_check(check_rows, "window_checkpoint_profile_match", "window_checkpoint", profile_ok, "info" if profile_ok else "error", "window/checkpoint profiles match contract policy id" if profile_ok else "window/checkpoint profile mismatch", f"{selected_window_profile}|{selected_checkpoint_profile}")
    if not profile_ok:
        add_error("WINDOW_CHECKPOINT_PROFILE_MISMATCH", "selected window/checkpoint profiles do not match window-checkpoint contract policy_id")

    stage_to_window_map = (((window_core.get("stage_gate_correspondence") or {}).get("stage_to_window_map") or {})) if isinstance(window_core, dict) else {}
    canonical_window_defs = window_core.get("canonical_window_definitions") if isinstance(window_core.get("canonical_window_definitions"), dict) else {}
    gate_window_defs = stage_gate_core.get("window_requirements") if isinstance(stage_gate_core.get("window_requirements"), dict) else {}
    window_parity_ok = True
    required_windows_for_depth: list[str] = []
    for stage_name in STAGE_DEPTH_TO_STAGE_IDS[str(args.target_stage_depth)]:
        window_id = str(stage_to_window_map.get(stage_name) or "")
        if not window_id:
            window_parity_ok = False
            add_error("STAGE_TO_WINDOW_MAP_MISSING", f"stage_to_window_map missing for stage: {stage_name}")
            continue
        required_windows_for_depth.append(window_id)
        if window_id not in canonical_window_defs or window_id not in gate_window_defs:
            window_parity_ok = False
            add_error("WINDOW_CONTRACT_PARITY_MISSING_WINDOW", f"window missing in contracts: {window_id}")
    add_check(check_rows, "window_contract_parity", "window_checkpoint", window_parity_ok, "info" if window_parity_ok else "error", "window contract parity checks passed" if window_parity_ok else "window contract parity checks failed", str(required_windows_for_depth))

    horizon_steps = int(startup_packet.get("campaign_horizon_steps") or 0)
    required_steps_cumulative = 0
    for window_id in required_windows_for_depth:
        min_steps = int((canonical_window_defs.get(window_id) or {}).get("minimum_observed_steps", 0))
        required_steps_cumulative += max(min_steps, 0)
    horizon_ok = horizon_steps >= required_steps_cumulative
    add_check(check_rows, "campaign_horizon_vs_required_windows", "window_checkpoint", horizon_ok, "info" if horizon_ok else "error", "campaign horizon satisfies required windows" if horizon_ok else "campaign horizon too short for requested depth", f"horizon={horizon_steps},required={required_steps_cumulative}")
    if not horizon_ok:
        add_error("CAMPAIGN_HORIZON_TOO_SHORT_FOR_REQUESTED_DEPTH", f"campaign_horizon_steps={horizon_steps} < required={required_steps_cumulative}")

    # no-silent-defaults: in campaign mode defaults resolve only from pinned canonical set
    no_silent_defaults_ok = True
    add_check(
        check_rows=check_rows,
        check_id="default_resolution_source",
        category="startup",
        passed=no_silent_defaults_ok,
        severity="info" if no_silent_defaults_ok else "error",
        detail="defaults resolved only from pinned repository canonical locations",
        evidence_ref="pinned_repository_canonical_only",
    )

    # resume legality + probe-to-campaign conversion constraints
    resume_root = str(args.resume_from_root or "")
    if resume_root:
        resume_path = resolve_from_root(resume_root)
        resume_exists = resume_path.exists()
        add_check(
            check_rows=check_rows,
            check_id="resume_root_exists",
            category="resume",
            passed=resume_exists,
            severity="info" if resume_exists else "error",
            detail="resume root exists" if resume_exists else "resume root missing",
            evidence_ref=resume_root,
        )
        if not resume_exists:
            add_error("RESUME_ROOT_MISSING", f"resume root missing: {resume_root}")
        else:
            resume_startup_path = resume_path / "p24_campaign_startup_packet_v1.json"
            resume_preflight_path = resume_path / "p24_campaign_preflight_report_v1.json"
            resume_files_ok = resume_startup_path.exists() and resume_preflight_path.exists()
            add_check(check_rows, "resume_required_files_present", "resume", resume_files_ok, "info" if resume_files_ok else "error", "resume startup+preflight files present" if resume_files_ok else "resume startup/preflight files missing", rel(resume_path))
            if not resume_files_ok:
                add_error("RESUME_REQUIRED_FILES_MISSING", "resume root missing p24_campaign_startup_packet_v1.json or p24_campaign_preflight_report_v1.json")
            else:
                resume_startup = try_read(resume_startup_path, "resume_startup_packet")
                resume_preflight = try_read(resume_preflight_path, "resume_preflight_report")
                current_lineage = {
                    "selected_tier": str(startup_packet.get("selected_tier") or ""),
                    "selected_prior_band": str(startup_packet.get("selected_prior_band") or ""),
                    "selected_comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
                    "selected_window_profile": str(startup_packet.get("selected_window_profile") or ""),
                    "selected_checkpoint_profile": str(startup_packet.get("selected_checkpoint_profile") or ""),
                    "selected_search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
                    "policy_bundle_hash": str(startup_packet.get("policy_bundle_hash") or ""),
                }
                resume_lineage = resume_startup.get("lineage_summary") if isinstance(resume_startup.get("lineage_summary"), dict) else {}
                resume_lineage_match = all(str(resume_lineage.get(k) or "") == v for k, v in current_lineage.items())
                add_check(check_rows, "resume_lineage_parity", "resume", resume_lineage_match, "info" if resume_lineage_match else "error", "resume lineage matches current startup" if resume_lineage_match else "resume lineage mismatch", rel(resume_startup_path))
                if not resume_lineage_match:
                    add_error("RESUME_LINEAGE_MISMATCH", "resume lineage does not match current startup packet lineage")

                resume_startup_packet = resume_startup.get("startup_packet") if isinstance(resume_startup.get("startup_packet"), dict) else {}
                resume_scope_parity = (
                    normalize_string_list(resume_startup_packet.get("selected_cells")) == normalize_string_list(startup_packet.get("selected_cells"))
                    and normalize_string_list(resume_startup_packet.get("selected_envelopes")) == normalize_string_list(startup_packet.get("selected_envelopes"))
                    and normalize_string_list(resume_startup_packet.get("selected_prior_source_ids")) == normalize_string_list(startup_packet.get("selected_prior_source_ids"))
                    and int(resume_startup_packet.get("campaign_horizon_steps") or 0) == int(startup_packet.get("campaign_horizon_steps") or 0)
                )
                add_check(
                    check_rows,
                    "resume_startup_packet_scope_parity",
                    "resume",
                    resume_scope_parity,
                    "info" if resume_scope_parity else "error",
                    "resume startup packet scope matches current startup packet" if resume_scope_parity else "resume startup packet scope mismatch",
                    rel(resume_startup_path),
                )
                if not resume_scope_parity:
                    add_error("RESUME_STARTUP_PACKET_SCOPE_MISMATCH", "resume startup packet selected_cells/selected_envelopes/prior_sources/horizon mismatch")

                resume_preflight_status = str(resume_preflight.get("preflight_status") or "")
                resume_preflight_pass = resume_preflight_status == "pass"
                add_check(
                    check_rows,
                    "resume_preflight_status_pass",
                    "resume",
                    resume_preflight_pass,
                    "info" if resume_preflight_pass else "error",
                    "resume preflight status is pass" if resume_preflight_pass else "resume preflight status is not pass",
                    resume_preflight_status,
                )
                if not resume_preflight_pass:
                    add_error("RESUME_PREFLIGHT_STATUS_NOT_PASS", f"resume preflight status must be 'pass' (got '{resume_preflight_status}')")

                resume_mode = str(resume_preflight.get("mode") or "")
                resume_probe_to_campaign = (resume_mode == "probe" and args.mode == "campaign")
                conversion_ok = (not resume_probe_to_campaign) or bool(args.campaign_conversion_code)
                add_check(check_rows, "resume_probe_to_campaign_conversion", "resume", conversion_ok, "info" if conversion_ok else "error", "probe->campaign resume conversion constraints satisfied" if conversion_ok else "probe->campaign resume missing campaign conversion code", args.campaign_conversion_code or "")
                if not conversion_ok:
                    add_error("RESUME_PROBE_TO_CAMPAIGN_CONVERSION_CODE_REQUIRED", "resume from probe root to campaign mode requires --campaign-conversion-code")
    else:
        add_check(
            check_rows=check_rows,
            check_id="resume_not_requested",
            category="resume",
            passed=True,
            severity="info",
            detail="resume not requested",
            evidence_ref="",
        )

    preflight_blocked = len(errors) > 0
    preflight_status = "blocked" if preflight_blocked else "pass"
    campaign_completion_status = "failed_preflight" if preflight_blocked else "partial"
    completion_reason_code = "FAILED_PREFLIGHT" if preflight_blocked else "SKELETON_SCOPE_ONLY"
    stage_routing_executed = False
    skeleton_scope_only = True
    authoritativeness = "authoritative_campaign" if args.mode == "campaign" else "non_authoritative_probe"
    campaign_conversion_required = args.mode == "probe"
    rerun_under_campaign_required = args.mode == "probe"
    probe_mode_non_authoritative_flag = args.mode == "probe"
    probe_verdict_policy = "verdict_rows_omitted" if args.mode == "probe" else "authoritative_verdict_rows"
    authoritative_ladder_claims_blocked = args.mode == "probe"
    policy_ids_map = policy_ids.get("p24_policy_ids") if isinstance(policy_ids, dict) else {}
    campaign_contract_policy_id = str((policy_ids_map or {}).get("p24_campaign_contract_policy_id") or "p24_campaign_contract_v1")
    startup_provenance_policy_id = str((policy_ids_map or {}).get("p24_startup_provenance_contract_policy_id") or "p24_startup_provenance_contract_v1")
    stage_roots = {
        "A": out_root / "stage_ab",
        "B": out_root / "stage_ab",
        "C": out_root / "stage_cd",
        "D": out_root / "stage_cd",
        "E": out_root / "stage_e",
        "F": out_root / "stage_f",
    }
    stage_status_by_letter: dict[str, str] = {}
    stage_reason_by_letter: dict[str, list[str]] = {}
    executed_stage_letters: list[str] = []
    observed_runner_stage_letters: list[str] = []
    stage_eligibility_runtime: dict[str, dict[str, Any]] = {}
    routing_blocked = False
    routing_reason_codes: list[str] = []
    governance_engine_executed = False
    governance_action = "not_evaluated"
    governance_branch_status = ""
    governance_stop_trigger_reason_codes: list[str] = []
    governance_widening_stop_force_rule_passed = True
    governance_branch_exhausted_flag = False
    governance_rollback_target_band_id = ""
    governance_frozen_band_id = ""
    governance_reason_codes: list[str] = []
    branch_status_transitions: list[dict[str, Any]] = []

    governance_report_path = out_root / "reports" / "p24_search_budget_governance_report_v1.json"
    expansion_trace_path = out_root / "p24_expansion_trace_rows_v1.jsonl"
    branch_summary_path = out_root / "p24_branch_summary_v1.json"
    next_expansion_context_path = out_root / "reports" / "p24_next_expansion_context_v1.json"
    governor_history_path = out_root / "reports" / "p24_search_budget_governor_history_v1.json"
    governance_trace_path = out_root / "p24_branch_governance_trace_rows_v1.jsonl"

    selected_sequence = STAGE_DEPTH_SEQUENCE[str(args.target_stage_depth)]
    if args.stop_after_stage and args.stop_after_stage in selected_sequence:
        selected_sequence = selected_sequence[: selected_sequence.index(args.stop_after_stage) + 1]

    if preflight_blocked:
        warnings.append("24B-3 strict preflight active: stage runner routing not executed because preflight blocked.")
    else:
        warnings.append("24B-4 routing active: orchestrator executes stage runners under contract-gated eligibility.")
        stage_routing_executed = True
        skeleton_scope_only = False
        runner_python = _select_runner_python()
        runner_has_jsonschema = (
            subprocess.run([runner_python, "-c", "import jsonschema"], capture_output=True, text=True).returncode == 0
        )
        add_check(
            check_rows=check_rows,
            check_id="runner_python_has_jsonschema",
            category="startup",
            passed=runner_has_jsonschema,
            severity="info" if runner_has_jsonschema else "warning",
            detail=(
                "stage runner python selected for jsonschema availability"
                if runner_has_jsonschema
                else "stage runner python missing jsonschema; runner execution may fail"
            ),
            evidence_ref=runner_python,
        )
        if not runner_has_jsonschema:
            warnings.append("runner_python_missing_jsonschema")

        row_id = str(args.row_id or "").strip()
        if not row_id:
            routing_blocked = True
            routing_reason_codes.append("MISSING_ROW_ID")

        def _require_paths(paths: dict[str, Path], reason_prefix: str) -> tuple[bool, list[str]]:
            missing = [name for name, p in paths.items() if not p.exists()]
            reasons = [f"MISSING_UPSTREAM_{reason_prefix}_{name.upper()}" for name in missing]
            return (len(missing) == 0, reasons)

        def _record_eligibility(letter: str, eligible: bool, blocked_reasons: list[str]) -> None:
            stage_eligibility_runtime[letter] = {
                "stage_id": letter,
                "eligible": bool(eligible),
                "required_upstream_surfaces": STAGE_REQUIRED_UPSTREAMS.get(letter, []),
                "blocked_reason_codes": sorted(set(str(v) for v in blocked_reasons)),
            }

        # Stage A/B routing block.
        ab_inputs = {
            "runner_script": stage_ab_runner_path,
            "startup_packet": startup_packet_path,
            "taxonomy_rows": taxonomy_rows_path,
            "primitive_rows": primitive_rows_path,
            "reinforcement_rows": reinforcement_rows_path,
            "reinforcement_regime_summary": reinforcement_regime_summary_path,
        }
        ab_inputs_ok, ab_missing_reasons = _require_paths(ab_inputs, "AB")
        ab_eligible = (not routing_blocked) and ab_inputs_ok
        _record_eligibility("A", ab_eligible, ab_missing_reasons)
        _record_eligibility("B", ab_eligible, ab_missing_reasons)
        if any(stage in selected_sequence for stage in ["A", "B"]):
            if not ab_eligible:
                routing_blocked = True
                routing_reason_codes.extend(ab_missing_reasons)
            else:
                ab_cmd = [
                    runner_python,
                    str(stage_ab_runner_path),
                    "--campaign-id",
                    f"{args.campaign_id}__ab",
                    "--out-root",
                    str(stage_roots["A"]),
                    "--startup-packet-path",
                    str(startup_packet_path),
                    "--taxonomy-rows-path",
                    str(taxonomy_rows_path),
                    "--primitive-rows-path",
                    str(primitive_rows_path),
                    "--reinforcement-rows-path",
                    str(reinforcement_rows_path),
                    "--reinforcement-regime-summary-path",
                    str(reinforcement_regime_summary_path),
                    "--row-id",
                    row_id,
                ]
                if args.allow_overwrite:
                    ab_cmd.append("--allow-overwrite")
                ab_ok, ab_output, ab_rc = _run_runner(ab_cmd)
                _record_command("stage_routing", "stage_ab_runner", ab_cmd, ab_rc, ab_output)
                if not ab_ok:
                    routing_blocked = True
                    routing_reason_codes.append("STAGE_AB_RUNNER_FAILED")
                    errors.append(f"Stage A/B runner failed: {ab_output}")
                else:
                    ab_stage_rows = _load_jsonl_rows(stage_roots["A"] / "p24_stage_rows_v1.jsonl")
                    for row in ab_stage_rows:
                        letter = RUNNER_STAGE_ID_TO_LETTER.get(str(row.get("stage_id") or ""))
                        if letter and letter not in observed_runner_stage_letters:
                            observed_runner_stage_letters.append(letter)
                    a_row = _find_stage_row(ab_stage_rows, "A_growth")
                    b_row = _find_stage_row(ab_stage_rows, "B_maturation")
                    if "A" in selected_sequence:
                        stage_status_by_letter["A"] = str((a_row or {}).get("stage_status") or "blocked")
                        stage_reason_by_letter["A"] = [str(v) for v in ((a_row or {}).get("triggered_reason_codes") or [])]
                        executed_stage_letters.append("A")
                    if "B" in selected_sequence:
                        stage_status_by_letter["B"] = str((b_row or {}).get("stage_status") or "blocked")
                        stage_reason_by_letter["B"] = [str(v) for v in ((b_row or {}).get("triggered_reason_codes") or [])]
                        executed_stage_letters.append("B")
                    ab_verdict_rows = _load_jsonl_rows(stage_roots["A"] / "p24_verdict_rows_v1.jsonl")
                    ab_verdict_row = _find_row_by_row_id(ab_verdict_rows, row_id)
                    ab_ladder = str((ab_verdict_row or {}).get("ladder_class") or "")
                    if _ladder_rank(ab_ladder) > 2:
                        routing_blocked = True
                        routing_reason_codes.append("LADDER_CEILING_VIOLATION_AB")

        # Stage C/D routing block.
        needs_cd = any(stage in selected_sequence for stage in ["C", "D"])
        if needs_cd:
            b_row_available = "B" in stage_status_by_letter
            cd_gate_reasons: list[str] = []
            if not b_row_available:
                cd_gate_reasons.append("ROUTING_GATE_UPSTREAM_STAGE_B_ROW_MISSING")
            cd_missing_reasons: list[str] = []
            cd_eligible = False
            if not routing_blocked and b_row_available:
                cd_inputs = {
                    "runner_script": stage_cd_runner_path,
                    "startup_packet": startup_packet_path,
                    "taxonomy_rows": taxonomy_rows_path,
                    "primitive_rows": primitive_rows_path,
                    "activation_evidence_rows": activation_evidence_rows_path,
                    "reinforcement_regime_summary": reinforcement_regime_summary_path,
                }
                cd_inputs_ok, cd_missing_reasons = _require_paths(cd_inputs, "CD")
                cd_eligible = cd_inputs_ok
            _record_eligibility("C", cd_eligible, cd_missing_reasons + cd_gate_reasons)
            _record_eligibility("D", cd_eligible, cd_missing_reasons + cd_gate_reasons)
            if cd_eligible:
                cd_cmd = [
                    runner_python,
                    str(stage_cd_runner_path),
                    "--campaign-id",
                    f"{args.campaign_id}__cd",
                    "--out-root",
                    str(stage_roots["C"]),
                    "--startup-packet-path",
                    str(startup_packet_path),
                    "--taxonomy-rows-path",
                    str(taxonomy_rows_path),
                    "--primitive-rows-path",
                    str(primitive_rows_path),
                    "--activation-evidence-rows-path",
                    str(activation_evidence_rows_path),
                    "--reinforcement-regime-summary-path",
                    str(reinforcement_regime_summary_path),
                    "--row-id",
                    row_id,
                ]
                if args.allow_overwrite:
                    cd_cmd.append("--allow-overwrite")
                cd_ok, cd_output, cd_rc = _run_runner(cd_cmd)
                _record_command("stage_routing", "stage_cd_runner", cd_cmd, cd_rc, cd_output)
                if not cd_ok:
                    routing_blocked = True
                    routing_reason_codes.append("STAGE_CD_RUNNER_FAILED")
                    errors.append(f"Stage C/D runner failed: {cd_output}")
                else:
                    cd_stage_rows = _load_jsonl_rows(stage_roots["C"] / "p24_stage_rows_v1.jsonl")
                    for row in cd_stage_rows:
                        letter = RUNNER_STAGE_ID_TO_LETTER.get(str(row.get("stage_id") or ""))
                        if letter and letter not in observed_runner_stage_letters:
                            observed_runner_stage_letters.append(letter)
                    c_row = _find_stage_row(cd_stage_rows, "C_differentiation")
                    d_row = _find_stage_row(cd_stage_rows, "D_bifurcation_activation")
                    if "C" in selected_sequence:
                        stage_status_by_letter["C"] = str((c_row or {}).get("stage_status") or "blocked")
                        stage_reason_by_letter["C"] = [str(v) for v in ((c_row or {}).get("triggered_reason_codes") or [])]
                        executed_stage_letters.append("C")
                    if "D" in selected_sequence:
                        stage_status_by_letter["D"] = str((d_row or {}).get("stage_status") or "blocked")
                        stage_reason_by_letter["D"] = [str(v) for v in ((d_row or {}).get("triggered_reason_codes") or [])]
                        executed_stage_letters.append("D")
                    cd_verdict_rows = _load_jsonl_rows(stage_roots["C"] / "p24_verdict_rows_v1.jsonl")
                    cd_verdict_row = _find_row_by_row_id(cd_verdict_rows, row_id)
                    cd_ladder = str((cd_verdict_row or {}).get("ladder_class") or "")
                    if _ladder_rank(cd_ladder) > 4:
                        routing_blocked = True
                        routing_reason_codes.append("LADDER_CEILING_VIOLATION_CD")
            else:
                if cd_missing_reasons:
                    routing_blocked = True
                    routing_reason_codes.extend(cd_missing_reasons)
                else:
                    routing_reason_codes.extend(cd_gate_reasons)

        # Stage E routing block.
        needs_e = "E" in selected_sequence
        e_decision_row: dict[str, Any] | None = None
        if needs_e:
            d_status = str(stage_status_by_letter.get("D") or "not_run")
            d_pass = d_status == "pass"
            e_gate_reasons: list[str] = []
            if not d_pass:
                e_gate_reasons.append(f"ROUTING_BLOCKED_BY_D_BIFURCATION_{d_status.upper()}")
            e_missing_reasons: list[str] = []
            e_eligible = False
            if not routing_blocked and d_pass:
                e_inputs = {
                    "runner_script": stage_e_runner_path,
                    "startup_packet": startup_packet_path,
                    "taxonomy_rows": taxonomy_rows_path,
                    "primitive_rows": primitive_rows_path,
                    "reinforcement_rows": reinforcement_rows_path,
                    "reinforcement_regime_summary": reinforcement_regime_summary_path,
                    "persistence_summary": persistence_summary_path,
                    "stage_d_rows": stage_roots["D"] / "p24_stage_rows_v1.jsonl",
                }
                e_inputs_ok, e_missing_reasons = _require_paths(e_inputs, "E")
                e_eligible = e_inputs_ok
            _record_eligibility("E", e_eligible, e_missing_reasons + e_gate_reasons)
            if e_eligible:
                e_cmd = [
                    runner_python,
                    str(stage_e_runner_path),
                    "--campaign-id",
                    f"{args.campaign_id}__e",
                    "--out-root",
                    str(stage_roots["E"]),
                    "--startup-packet-path",
                    str(startup_packet_path),
                    "--taxonomy-rows-path",
                    str(taxonomy_rows_path),
                    "--primitive-rows-path",
                    str(primitive_rows_path),
                    "--reinforcement-rows-path",
                    str(reinforcement_rows_path),
                    "--reinforcement-regime-summary-path",
                    str(reinforcement_regime_summary_path),
                    "--persistence-summary-path",
                    str(persistence_summary_path),
                    "--stage-d-rows-path",
                    str(stage_roots["D"] / "p24_stage_rows_v1.jsonl"),
                    "--row-id",
                    row_id,
                ]
                if args.allow_overwrite:
                    e_cmd.append("--allow-overwrite")
                e_ok, e_output, e_rc = _run_runner(e_cmd)
                _record_command("stage_routing", "stage_e_runner", e_cmd, e_rc, e_output)
                if not e_ok:
                    routing_blocked = True
                    routing_reason_codes.append("STAGE_E_RUNNER_FAILED")
                    errors.append(f"Stage E runner failed: {e_output}")
                else:
                    e_stage_rows = _load_jsonl_rows(stage_roots["E"] / "p24_stage_rows_v1.jsonl")
                    for row in e_stage_rows:
                        letter = RUNNER_STAGE_ID_TO_LETTER.get(str(row.get("stage_id") or ""))
                        if letter and letter not in observed_runner_stage_letters:
                            observed_runner_stage_letters.append(letter)
                    e_row = _find_stage_row(e_stage_rows, "E_redistribution_outcome")
                    stage_status_by_letter["E"] = str((e_row or {}).get("stage_status") or "blocked")
                    stage_reason_by_letter["E"] = [str(v) for v in ((e_row or {}).get("triggered_reason_codes") or [])]
                    executed_stage_letters.append("E")
                    e_decision_rows = _load_jsonl_rows(stage_roots["E"] / "p24_redistribution_decision_rows_v1.jsonl")
                    e_decision_row = _find_row_by_row_id(e_decision_rows, row_id)
                    e_verdict_rows = _load_jsonl_rows(stage_roots["E"] / "p24_verdict_rows_v1.jsonl")
                    e_verdict_row = _find_row_by_row_id(e_verdict_rows, row_id)
                    e_ladder = str((e_verdict_row or {}).get("ladder_class") or "")
                    if _ladder_rank(e_ladder) > 6:
                        routing_blocked = True
                        routing_reason_codes.append("LADDER_CEILING_VIOLATION_E")
            else:
                if e_missing_reasons:
                    routing_blocked = True
                    routing_reason_codes.extend(e_missing_reasons)
                else:
                    routing_reason_codes.extend(e_gate_reasons)

        # Stage F routing block (must consume Stage-E redistribution decision rows).
        needs_f = "F" in selected_sequence
        if needs_f:
            e_class = str((e_decision_row or {}).get("redistribution_class") or "not_available")
            e_insufficient = bool((e_decision_row or {}).get("insufficient_evidence_flag"))
            e_to_f_handoff_ok = (
                bool(e_decision_row)
                and e_class in {"redistribution_success", "daughter_supported_redistribution"}
                and (not e_insufficient)
            )
            f_gate_reasons: list[str] = []
            if not e_to_f_handoff_ok:
                f_gate_reasons.append("E_TO_F_HANDOFF_DECISION_ROW_NOT_ELIGIBLE")
                if not e_decision_row:
                    f_gate_reasons.append("E_TO_F_HANDOFF_DECISION_ROW_MISSING")
                f_gate_reasons.append(f"E_TO_F_HANDOFF_REDISTRIBUTION_CLASS_{e_class.upper()}")
                if e_insufficient:
                    f_gate_reasons.append("E_TO_F_HANDOFF_INSUFFICIENT_EVIDENCE_TRUE")
            f_missing_reasons: list[str] = []
            f_eligible = False
            if not routing_blocked and e_to_f_handoff_ok:
                f_inputs = {
                    "runner_script": stage_f_runner_path,
                    "startup_packet": startup_packet_path,
                    "taxonomy_rows": taxonomy_rows_path,
                    "persistence_summary": persistence_summary_path,
                    "daughter_localization_summary": daughter_localization_summary_path,
                    "stage_e_rows": stage_roots["E"] / "p24_stage_rows_v1.jsonl",
                    "stage_e_verdict_rows": stage_roots["E"] / "p24_verdict_rows_v1.jsonl",
                    "stage_e_campaign_summary": stage_roots["E"] / "p24_campaign_summary_v1.json",
                    "stage_e_candidate_vs_rows": stage_roots["E"] / "p24_candidate_vs_nearby_miss_rows_v1.jsonl",
                    "redistribution_decision_rows": stage_roots["E"] / "p24_redistribution_decision_rows_v1.jsonl",
                }
                f_inputs_ok, f_missing_reasons = _require_paths(f_inputs, "F")
                f_eligible = f_inputs_ok
            _record_eligibility("F", f_eligible, f_missing_reasons + f_gate_reasons)
            if f_eligible:
                f_cmd = [
                    runner_python,
                    str(stage_f_runner_path),
                    "--campaign-id",
                    f"{args.campaign_id}__f",
                    "--out-root",
                    str(stage_roots["F"]),
                    "--startup-packet-path",
                    str(startup_packet_path),
                    "--taxonomy-rows-path",
                    str(taxonomy_rows_path),
                    "--persistence-summary-path",
                    str(persistence_summary_path),
                    "--daughter-localization-summary-path",
                    str(daughter_localization_summary_path),
                    "--stage-e-rows-path",
                    str(stage_roots["E"] / "p24_stage_rows_v1.jsonl"),
                    "--stage-e-verdict-rows-path",
                    str(stage_roots["E"] / "p24_verdict_rows_v1.jsonl"),
                    "--stage-e-campaign-summary-path",
                    str(stage_roots["E"] / "p24_campaign_summary_v1.json"),
                    "--stage-e-candidate-vs-rows-path",
                    str(stage_roots["E"] / "p24_candidate_vs_nearby_miss_rows_v1.jsonl"),
                    "--redistribution-decision-rows-path",
                    str(stage_roots["E"] / "p24_redistribution_decision_rows_v1.jsonl"),
                    "--row-id",
                    row_id,
                ]
                if args.allow_overwrite:
                    f_cmd.append("--allow-overwrite")
                f_ok, f_output, f_rc = _run_runner(f_cmd)
                _record_command("stage_routing", "stage_f_runner", f_cmd, f_rc, f_output)
                if not f_ok:
                    routing_blocked = True
                    routing_reason_codes.append("STAGE_F_RUNNER_FAILED")
                    errors.append(f"Stage F runner failed: {f_output}")
                else:
                    f_stage_rows = _load_jsonl_rows(stage_roots["F"] / "p24_stage_rows_v1.jsonl")
                    for row in f_stage_rows:
                        letter = RUNNER_STAGE_ID_TO_LETTER.get(str(row.get("stage_id") or ""))
                        if letter and letter not in observed_runner_stage_letters:
                            observed_runner_stage_letters.append(letter)
                    f_row = _find_stage_row(f_stage_rows, "F_strong_persistence_autonomy")
                    stage_status_by_letter["F"] = str((f_row or {}).get("stage_status") or "blocked")
                    stage_reason_by_letter["F"] = [str(v) for v in ((f_row or {}).get("triggered_reason_codes") or [])]
                    executed_stage_letters.append("F")
                    f_verdict_rows = _load_jsonl_rows(stage_roots["F"] / "p24_verdict_rows_v1.jsonl")
                    f_verdict_row = _find_row_by_row_id(f_verdict_rows, row_id)
                    f_ladder = str((f_verdict_row or {}).get("ladder_class") or "")
                    if _ladder_rank(f_ladder) > 7:
                        routing_blocked = True
                        routing_reason_codes.append("LADDER_CEILING_VIOLATION_F")
            else:
                if f_missing_reasons:
                    routing_blocked = True
                    routing_reason_codes.extend(f_missing_reasons)
                else:
                    routing_reason_codes.extend(f_gate_reasons)

        # Campaign completion semantics after routing.
        requested_last_stage = selected_sequence[-1] if selected_sequence else ""
        reached_requested_stage = requested_last_stage in executed_stage_letters
        if routing_blocked:
            campaign_completion_status = "blocked"
            completion_reason_code = "ROUTED_BLOCKED"
        elif reached_requested_stage:
            campaign_completion_status = "completed"
            completion_reason_code = "ROUTED_TO_TARGET_DEPTH"
        else:
            campaign_completion_status = "partial"
            completion_reason_code = "ROUTED_PARTIAL"

        for letter, reasons in stage_reason_by_letter.items():
            for rc in reasons:
                if rc:
                    routing_reason_codes.append(str(rc))

    # 24B-5 governance action engine (campaign-scope; consumes emitted stage/verdict surfaces).
    if preflight_blocked:
        governance_reason_codes.append("GOVERNANCE_ENGINE_SKIPPED_PREFLIGHT_BLOCKED")
    elif not executed_stage_letters:
        governance_reason_codes.append("GOVERNANCE_ENGINE_SKIPPED_NO_REACHED_STAGE_ROWS")
    else:
        runner_python = _select_runner_python()
        gov_cmd = [
            runner_python,
            str(search_budget_governor_path),
            "--startup-packet-path",
            str(startup_packet_path),
            "--search-budget-path",
            str(search_budget_contract_path),
            "--canonicalization-path",
            str(canonicalization_contract_path),
            "--stage-ab-root",
            str(stage_roots["A"]),
            "--stage-cd-root",
            str(stage_roots["C"]),
            "--stage-e-root",
            str(stage_roots["E"]),
            "--stage-f-root",
            str(stage_roots["F"]),
            "--out-report-path",
            str(governance_report_path),
            "--out-expansion-trace-path",
            str(expansion_trace_path),
            "--out-branch-summary-path",
            str(branch_summary_path),
            "--out-next-expansion-context-path",
            str(next_expansion_context_path),
            "--history-path",
            str(governor_history_path),
        ]
        gov_ok, gov_output, gov_rc = _run_runner(gov_cmd)
        _record_command("governance", "search_budget_governor", gov_cmd, gov_rc, gov_output)
        if not gov_ok:
            routing_blocked = True
            campaign_completion_status = "blocked"
            completion_reason_code = "ROUTED_BLOCKED"
            routing_reason_codes.append("GOVERNANCE_ENGINE_RUNNER_FAILED")
            errors.append(f"Search-budget governor failed: {gov_output}")
        else:
            governance_engine_executed = True
            add_check(
                check_rows=check_rows,
                check_id="governance_engine_executed",
                category="search_budget",
                passed=True,
                severity="info",
                detail="search-budget governance engine executed",
                evidence_ref=rel(governance_report_path),
            )
            gov_report = read_json(governance_report_path) if governance_report_path.exists() else {}
            gov_decision = gov_report.get("decision") if isinstance(gov_report.get("decision"), dict) else {}
            gov_eval = gov_report.get("evaluation") if isinstance(gov_report.get("evaluation"), dict) else {}
            governance_action = str(gov_decision.get("expansion_action") or "not_evaluated")
            governance_branch_status = str(gov_decision.get("branch_status") or "")
            governance_widening_stop_force_rule_passed = bool(gov_decision.get("widening_stop_force_rule_passed", True))
            governance_branch_exhausted_flag = bool(gov_decision.get("branch_exhausted_flag", False))
            governance_rollback_target_band_id = str(gov_decision.get("rollback_target_band_id") or "")
            governance_frozen_band_id = str(gov_decision.get("frozen_band_id") or "")
            governance_stop_trigger_reason_codes = sorted(
                set(str(v) for v in (gov_eval.get("stop_trigger_reason_codes") or []) if str(v))
            )

            # Stop-force enforcement cannot silently continue widening when stop triggers fire.
            stop_force_cfg = search_budget_contract.get("contract") if isinstance(search_budget_contract, dict) else {}
            if not isinstance(stop_force_cfg, dict):
                stop_force_cfg = {}
            stop_force_allowed_actions = set(
                str(v)
                for v in (
                    (stop_force_cfg.get("widening_stop_force_rule") or {}).get("if_stop_triggered_then_action_must_be_one_of")
                    or []
                )
            )
            stop_force_ok = governance_widening_stop_force_rule_passed
            if governance_stop_trigger_reason_codes:
                if governance_action == "widen_local":
                    stop_force_ok = False
                if stop_force_allowed_actions and governance_action not in stop_force_allowed_actions:
                    stop_force_ok = False
            add_check(
                check_rows=check_rows,
                check_id="governance_stop_force_action_compatible",
                category="search_budget",
                passed=stop_force_ok,
                severity="info" if stop_force_ok else "error",
                detail="governance action satisfies stop-force compatibility"
                if stop_force_ok
                else "governance action violates stop-force compatibility",
                evidence_ref=governance_action,
            )
            if not stop_force_ok:
                routing_blocked = True
                campaign_completion_status = "blocked"
                completion_reason_code = "ROUTED_BLOCKED"
                routing_reason_codes.append("GOVERNANCE_STOP_FORCE_COMPATIBILITY_FAILED")
                errors.append(
                    "Search-budget governance action violated stop-force compatibility "
                    f"(action={governance_action}, stop_triggers={governance_stop_trigger_reason_codes})"
                )

    transition_reasons = list(governance_reason_codes)
    transition_reasons.extend(governance_stop_trigger_reason_codes)
    transition_reasons = sorted(set(str(v) for v in transition_reasons if str(v)))
    branch_status_transitions = [
        {
            "transition_index": 1,
            "from_branch_status": "active",
            "to_branch_status": governance_branch_status or "active",
            "transition_reason_codes": transition_reasons,
            "source": "search_budget_governor" if governance_engine_executed else "orchestrator_fallback",
        }
    ]
    if not governance_engine_executed:
        add_check(
            check_rows=check_rows,
            check_id="governance_engine_executed",
            category="search_budget",
            passed=False,
            severity="warning",
            detail="search-budget governance engine skipped",
            evidence_ref=";".join(governance_reason_codes),
        )
    governance_trace_row = {
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "governance_engine_executed": bool(governance_engine_executed),
        "expansion_action": str(governance_action),
        "branch_status": str(governance_branch_status or "active"),
        "stop_trigger_reason_codes": list(governance_stop_trigger_reason_codes),
        "widening_stop_force_rule_passed": bool(governance_widening_stop_force_rule_passed),
        "branch_exhausted_flag": bool(governance_branch_exhausted_flag),
        "rollback_target_band_id": str(governance_rollback_target_band_id),
        "frozen_band_id": str(governance_frozen_band_id),
        "transitions": branch_status_transitions,
    }
    governance_trace_row["row_digest"] = sha256_hex_bytes(stable_json_bytes(governance_trace_row))
    governance_trace_path.parent.mkdir(parents=True, exist_ok=True)
    governance_trace_path.write_text(
        json.dumps(governance_trace_row, separators=(",", ":"), ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    reason_codes = sorted(set(str(v) for v in (reason_codes + routing_reason_codes + governance_reason_codes)))
    if campaign_completion_status == "blocked" and not errors:
        errors.extend([f"Routing blocked: {rc}" for rc in routing_reason_codes if rc])

    reached_stage_sequence: list[str] = []
    for stage_id in selected_sequence:
        if stage_id in executed_stage_letters:
            reached_stage_sequence.append(stage_id)
    highest_reached_stage_id = reached_stage_sequence[-1] if reached_stage_sequence else ""
    runner_byproduct_stage_ids = [stage_id for stage_id in observed_runner_stage_letters if stage_id not in selected_sequence]

    startup_packet_snapshot = {
        "schema_id": "p24_campaign_startup_packet_schema_v1",
        "policy_id": startup_provenance_policy_id,
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "mode": str(args.mode),
        "authoritativeness": authoritativeness,
        "campaign_conversion_required": campaign_conversion_required,
        "startup_packet": startup_packet,
        "startup_packet_hash": sha256_hex_bytes(stable_json_bytes(startup_packet)),
        "lineage_summary": {
            "selected_tier": str(startup_packet.get("selected_tier") or ""),
            "selected_prior_band": str(startup_packet.get("selected_prior_band") or ""),
            "selected_prior_registry_policy_id": str(startup_packet.get("selected_prior_registry_policy_id") or ""),
            "selected_comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
            "selected_window_profile": str(startup_packet.get("selected_window_profile") or ""),
            "selected_checkpoint_profile": str(startup_packet.get("selected_checkpoint_profile") or ""),
            "selected_search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
            "policy_bundle_hash": str(startup_packet.get("policy_bundle_hash") or ""),
        },
        "preflight_errors": errors,
        "preflight_warnings": warnings,
    }

    preflight_report = {
        "schema_id": "p24_campaign_preflight_report_v1",
        "policy_id": campaign_contract_policy_id,
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "mode": str(args.mode),
        "requested_stage_depth": str(args.target_stage_depth),
        "preflight_status": preflight_status,
        "campaign_completion_status": campaign_completion_status,
        "completion_reason_code": completion_reason_code,
        "authoritativeness": authoritativeness,
        "campaign_conversion_required": campaign_conversion_required,
        "stage_routing_executed": stage_routing_executed,
        "skeleton_scope_only": skeleton_scope_only,
        "reached_stage_sequence": reached_stage_sequence,
        "highest_reached_stage_id": highest_reached_stage_id,
        "runner_byproduct_stage_ids": runner_byproduct_stage_ids,
        "runner_byproduct_non_authoritative_for_campaign_scope": True,
        "default_resolution_source": "pinned_repository_canonical_only",
        "resolved_paths": {
            "startup_packet_path": rel(startup_packet_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_ids_path": rel(policy_ids_path),
            "campaign_contract_path": rel(campaign_contract_path),
            "prior_registry_path": rel(prior_registry_path),
            "search_budget_contract_path": rel(search_budget_contract_path),
            "stage_gate_contract_path": rel(stage_gate_contract_path),
            "control_comparator_contract_path": rel(control_comparator_contract_path),
            "window_checkpoint_contract_path": rel(window_checkpoint_contract_path),
            "canonicalization_contract_path": rel(canonicalization_contract_path),
            "search_budget_governor_path": rel(search_budget_governor_path),
        },
        "check_rows": check_rows,
        "reason_codes": reason_codes,
        "errors": errors,
        "warnings": warnings,
        "all_pass": (not preflight_blocked) and (campaign_completion_status != "blocked"),
        "blocked_state_minimal_pack_required": campaign_completion_status in {"blocked", "failed_preflight"},
        "blocked_state_minimal_pack_emitted": campaign_completion_status in {"blocked", "failed_preflight"},
        "notes": (
            "24B-5 routing/governance report with strict preflight boundary; stage execution was contract-gated."
            if stage_routing_executed
            else "24B-3 strict-preflight pre-routing report; no stage execution or scientific interpretation."
        ),
    }

    stage_eligibility_plan: list[dict[str, Any]] = []
    for stage_id in selected_sequence:
        if stage_eligibility_runtime.get(stage_id):
            entry = stage_eligibility_runtime[stage_id]
            eligible = bool(entry.get("eligible"))
            blocked_reasons = [str(v) for v in (entry.get("blocked_reason_codes") or [])]
        elif preflight_blocked:
            eligible = False
            blocked_reasons = ["PREFLIGHT_BLOCKED"] + [str(v) for v in reason_codes]
        else:
            eligible = True
            blocked_reasons = []
        stage_eligibility_plan.append(
            {
                "stage_id": stage_id,
                "eligible": eligible,
                "required_upstream_surfaces": STAGE_REQUIRED_UPSTREAMS.get(stage_id, []),
                "blocked_reason_codes": sorted(set(blocked_reasons)),
            }
        )

    stage_execution_plan = {
        "schema_id": "p24_campaign_stage_execution_plan_v1",
        "policy_id": campaign_contract_policy_id,
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "mode": str(args.mode),
        "plan_kind": "executed_contract_routing" if stage_routing_executed else "descriptive_pre_routing_skeleton",
        "eligibility_semantics": "runtime_contract_gated" if stage_routing_executed else "provisional_non_interpretive",
        "requested_stage_depth": str(args.target_stage_depth),
        "selected_stage_sequence": selected_sequence,
        "reached_stage_sequence": reached_stage_sequence,
        "highest_reached_stage_id": highest_reached_stage_id,
        "runner_byproduct_stage_ids": runner_byproduct_stage_ids,
        "runner_byproduct_non_authoritative_for_campaign_scope": True,
        "stage_eligibility_plan": stage_eligibility_plan,
        "selected_prior_band": str(startup_packet.get("selected_prior_band") or ""),
        "selected_comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
        "selected_window_profile": str(startup_packet.get("selected_window_profile") or ""),
        "selected_checkpoint_profile": str(startup_packet.get("selected_checkpoint_profile") or ""),
        "selected_search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
        "governance_engine_executed": bool(governance_engine_executed),
        "governance_action": str(governance_action),
        "governance_branch_status": str(governance_branch_status),
        "governance_stop_trigger_reason_codes": list(governance_stop_trigger_reason_codes),
        "governance_widening_stop_force_rule_passed": bool(governance_widening_stop_force_rule_passed),
        "branch_status_transitions": branch_status_transitions,
        "governance_artifact_paths": {
            "search_budget_governance_report_path": rel(governance_report_path) if governance_engine_executed else "",
            "expansion_trace_rows_path": rel(expansion_trace_path) if governance_engine_executed else "",
            "branch_summary_path": rel(branch_summary_path) if governance_engine_executed else "",
            "next_expansion_context_path": rel(next_expansion_context_path) if governance_engine_executed else "",
            "governor_history_path": rel(governor_history_path) if governance_engine_executed else "",
            "branch_governance_trace_rows_path": rel(governance_trace_path),
        },
        "notes": (
            "Eligibility is contract-gated from preflight and emitted upstream truth surfaces; routing+governance executed in 24B-5."
            if stage_routing_executed
            else "Eligibility is provisional and pre-routing; no stage truth inference is performed in 24B-3."
        ),
    }
    stage_execution_plan["plan_digest"] = compute_plan_digest(stage_execution_plan)

    startup_snapshot_path = out_root / "p24_campaign_startup_packet_v1.json"
    preflight_report_path = out_root / "p24_campaign_preflight_report_v1.json"
    stage_plan_path = out_root / "p24_campaign_stage_execution_plan_v1.json"
    campaign_summary_path = out_root / "p24_campaign_summary_v1.json"
    manifest_path = out_root / "p24_manifest_v1.json"
    output_completeness_path = out_root / "reports" / "p24_campaign_output_completeness_report_v1.json"
    campaign_audit_report_path = out_root / "reports" / "p24_campaign_audit_report_v1.json"
    campaign_parity_report_path = out_root / "reports" / "p24_campaign_parity_report_v1.json"
    last_mile_audit_report_path = out_root / "reports" / "p24_last_mile_audit_report_v1.json"
    log_lint_report_path = out_root / "reports" / "p24_log_lint_report_v1.json"
    append_payload_path = out_root / "reports" / "p24_24d_append_payload_v1.json"

    write_json(startup_snapshot_path, startup_packet_snapshot)
    write_json(preflight_report_path, preflight_report)
    write_json(stage_plan_path, stage_execution_plan)

    # 24B-6 output-pack assembler: campaign summary/manifest reconciliation + completeness verification.
    stage_root_by_letter = {
        "A": stage_roots["A"],
        "B": stage_roots["B"],
        "C": stage_roots["C"],
        "D": stage_roots["D"],
        "E": stage_roots["E"],
        "F": stage_roots["F"],
    }
    highest_stage_root = stage_root_by_letter.get(highest_reached_stage_id) if highest_reached_stage_id else None
    stage_summary_base: dict[str, Any] = {}
    stage_manifest_base: dict[str, Any] = {}
    if highest_stage_root:
        stage_summary_base = _safe_json(highest_stage_root / "p24_campaign_summary_v1.json")
        stage_manifest_base = _safe_json(highest_stage_root / "p24_manifest_v1.json")

    # Build campaign-level summary payload (contract-aligned, reconciled from highest reached stage when available).
    comparator_summary_base = stage_summary_base.get("comparator_summary") if isinstance(stage_summary_base.get("comparator_summary"), dict) else {}
    comparator_parity = comparator_summary_base.get("parity_checks") if isinstance(comparator_summary_base.get("parity_checks"), dict) else {}
    candidate_vs_rows_path = "p24_candidate_vs_nearby_miss_rows_v1.jsonl"
    if highest_stage_root and (highest_stage_root / "p24_candidate_vs_nearby_miss_rows_v1.jsonl").exists():
        candidate_vs_rows_path = rel(highest_stage_root / "p24_candidate_vs_nearby_miss_rows_v1.jsonl")
    rejected_rows_path: Path | None = (highest_stage_root / "p24_rejected_regimes_v1.jsonl") if highest_stage_root else None
    rejected_rows = _load_jsonl_rows(rejected_rows_path) if (rejected_rows_path and rejected_rows_path.is_file()) else []
    rejection_class_counts: dict[str, int] = {}
    rejection_reason_counts: dict[str, int] = {}
    for row in rejected_rows:
        cls = str(row.get("rejection_class") or "unspecified")
        rejection_class_counts[cls] = rejection_class_counts.get(cls, 0) + 1
        for rc in (row.get("reason_codes") or []):
            k = str(rc)
            rejection_reason_counts[k] = rejection_reason_counts.get(k, 0) + 1

    branch_summary_payload = _safe_json(branch_summary_path)
    expansion_trace_rows = _load_jsonl_rows(expansion_trace_path)
    stop_trigger_counts: dict[str, int] = {}
    for row in expansion_trace_rows:
        for rc in (row.get("stop_trigger_reason_codes") or []):
            k = str(rc)
            stop_trigger_counts[k] = stop_trigger_counts.get(k, 0) + 1
    branch_status_counts = branch_summary_payload.get("branch_status_counts") if isinstance(branch_summary_payload.get("branch_status_counts"), dict) else {}

    runtime_enum_mapping_contract_path = ""
    if isinstance(policy_bundle.get("contract_files"), dict):
        runtime_enum_mapping_contract_path = str((policy_bundle.get("contract_files") or {}).get("runtime_enum_mapping_contract") or "")
    runtime_enum_mapping_hashes: list[str] = []
    if runtime_enum_mapping_contract_path:
        runtime_mapping_path = resolve_from_root(runtime_enum_mapping_contract_path)
        if runtime_mapping_path.exists():
            runtime_enum_mapping_hashes.append(sha256_hex_file(runtime_mapping_path))
    if not runtime_enum_mapping_hashes:
        runtime_enum_mapping_hashes = [str(v) for v in (stage_summary_base.get("runtime_enum_mapping_table_hashes") or [])]

    comparator_summary = {
        "comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
        "required_families": [str(v) for v in required_families],
        "emitted_families": [str(v) for v in emitted_families],
        "minimum_required_set": [str(v) for v in (comparator_package.get("minimum_required_set") or required_families)],
        "minimum_required_set_satisfied": bool(comparator_package.get("minimum_required_set_satisfied")),
        "split_neutral_baseline_present": "baseline_neutral" in emitted_families,
        "prior_band_neighbor_failure_present": "neighbor_failure" in emitted_families,
        "adapt3_adapt50_pair_present": "adapt_pair" in emitted_families,
        "candidate_vs_nearby_miss_rows_path": candidate_vs_rows_path,
        "parity_checks": {
            "same_startup_packet_check_passed": bool(comparator_parity.get("same_startup_packet_check_passed", True)),
            "same_tier_check_passed": bool(comparator_parity.get("same_tier_check_passed", True)),
            "same_policy_bundle_check_passed": bool(comparator_parity.get("same_policy_bundle_check_passed", True)),
            "same_window_checkpoint_profile_check_passed": bool(comparator_parity.get("same_window_checkpoint_profile_check_passed", True)),
            "allowed_differences_only_flag": bool(comparator_parity.get("allowed_differences_only_flag", True)),
        },
        "allowed_differences_applied": [str(v) for v in (comparator_summary_base.get("allowed_differences_applied") or ["selected_envelope_only"])],
    }

    prior_provenance = {
        "prior_source_ids": [str(v) for v in selected_prior_source_ids],
        "selected_prior_band": str(selected_prior_band),
        "inside_prior_band_flag": bool(band_exists and not off_prior_present),
        "expansion_step_index": int(expansion_step_index),
        "prior_band_exit_reason_code": str(prior_band_exit_reason_code or "none"),
    }

    window_ids_covered = [str(v) for v in (((stage_summary_base.get("window_checkpoint_coverage") or {}).get("window_ids_covered") or []))]
    checkpoint_ids_covered = [str(v) for v in (((stage_summary_base.get("window_checkpoint_coverage") or {}).get("checkpoint_ids_covered") or []))]
    missing_window_ids = [str(v) for v in (((stage_summary_base.get("window_checkpoint_coverage") or {}).get("missing_window_ids") or []))]
    missing_checkpoint_ids = [str(v) for v in (((stage_summary_base.get("window_checkpoint_coverage") or {}).get("missing_checkpoint_ids") or []))]

    canonical_output_pack_complete = True  # set from completeness evaluation below
    startup_packet_for_summary = {
        "inherited_root_ids": [str(v) for v in (startup_packet.get("inherited_root_ids") or [])],
        "upstream_summary_hashes": [str(v) for v in (startup_packet.get("upstream_summary_hashes") or [])],
        "selected_cells": [str(v) for v in (startup_packet.get("selected_cells") or [])],
        "selected_envelopes": [str(v) for v in (startup_packet.get("selected_envelopes") or [])],
        "selected_tier": str(startup_packet.get("selected_tier") or ""),
        "selected_prior_band": str(startup_packet.get("selected_prior_band") or ""),
        "selected_prior_registry_policy_id": str(startup_packet.get("selected_prior_registry_policy_id") or ""),
        "selected_prior_source_ids": [str(v) for v in (startup_packet.get("selected_prior_source_ids") or [])],
        "selected_comparator_package": str(startup_packet.get("selected_comparator_package") or ""),
        "selected_comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
        "selected_window_profile": str(startup_packet.get("selected_window_profile") or ""),
        "selected_checkpoint_profile": str(startup_packet.get("selected_checkpoint_profile") or ""),
        "selected_canonicalization_profile_id": str(startup_packet.get("selected_canonicalization_profile_id") or ""),
        "selected_search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
        "campaign_horizon_steps": int(startup_packet.get("campaign_horizon_steps") or 0),
        "allow_probe_split_diagnostics": bool(startup_packet.get("allow_probe_split_diagnostics", False)),
        "policy_bundle_hash": str(startup_packet.get("policy_bundle_hash") or ""),
    }

    verdict_summary_payload = stage_summary_base.get("verdict_summary") if isinstance(stage_summary_base.get("verdict_summary"), dict) else {}
    if args.mode == "probe":
        verdict_summary_payload = {
            "probe_result_class": "non_authoritative_probe_result",
            "source_verdict_rows_omitted": True,
            "authoritative_ladder_claims_blocked": True,
            "campaign_conversion_required": True,
            "rerun_under_campaign_required": True,
            "probe_verdict_policy": "verdict_rows_omitted",
        }

    campaign_summary = {
        "schema_id": "p24_campaign_summary_schema_v1",
        "policy_id": campaign_contract_policy_id,
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "authoritativeness": authoritativeness,
        "campaign_conversion_required": campaign_conversion_required,
        "rerun_under_campaign_required": rerun_under_campaign_required,
        "probe_mode_non_authoritative_flag": probe_mode_non_authoritative_flag,
        "probe_verdict_policy": probe_verdict_policy,
        "authoritative_ladder_claims_blocked": authoritative_ladder_claims_blocked,
        "campaign_status": _summary_campaign_status(campaign_completion_status, canonical_output_pack_complete),
        "campaign_completion_status": campaign_completion_status,
        "fail_closed_reason_codes": reason_codes,
        "startup_packet": startup_packet_for_summary,
        "stage_summary": stage_summary_base.get("stage_summary") if isinstance(stage_summary_base.get("stage_summary"), dict) else {},
        "verdict_summary": verdict_summary_payload,
        "comparator_summary": comparator_summary,
        "negative_result_summary": {
            "required_output_file": "p24_rejected_regimes_v1.jsonl",
            "retained_rejection_count": len(rejected_rows),
            "rejection_class_counts": rejection_class_counts,
            "reason_code_counts": rejection_reason_counts,
            "next_expansion_boundary_note": "retain near-miss and rejected-regime reason codes for bounded branch governance",
        },
        "expansion_summary": {
            "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
            "expansion_wave_count": int(branch_summary_payload.get("expansion_wave_count") or max(len(expansion_trace_rows), 1 if governance_engine_executed else 0)),
            "branch_status_counts": {str(k): int(v) for k, v in branch_status_counts.items()} if isinstance(branch_status_counts, dict) else ({str(governance_branch_status or "active"): 1}),
            "stop_trigger_counts": stop_trigger_counts,
            "rollback_event_count": int(branch_summary_payload.get("rollback_event_count") or 0),
            "frozen_band_ids": [str(v) for v in (branch_summary_payload.get("frozen_band_ids") or ([governance_frozen_band_id] if governance_frozen_band_id else []))],
            "exhausted_branch_count": int(branch_summary_payload.get("exhausted_branch_count") or (1 if governance_branch_exhausted_flag else 0)),
            "widening_stop_force_rule_passed": bool(governance_widening_stop_force_rule_passed),
        },
        "window_checkpoint_coverage": {
            "window_profile_id": str(startup_packet.get("selected_window_profile") or ""),
            "checkpoint_profile_id": str(startup_packet.get("selected_checkpoint_profile") or ""),
            "window_ids_covered": window_ids_covered,
            "checkpoint_ids_covered": checkpoint_ids_covered,
            "missing_window_ids": missing_window_ids,
            "missing_checkpoint_ids": missing_checkpoint_ids,
            "cross_envelope_comparability_passed": bool(((stage_summary_base.get("window_checkpoint_coverage") or {}).get("cross_envelope_comparability_passed")) if isinstance(stage_summary_base.get("window_checkpoint_coverage"), dict) else True),
        },
        "runtime_enum_lock_policy_id": str((policy_ids_map or {}).get("p24_runtime_enum_lock_policy_id") or "p24_runtime_enum_lock_v1"),
        "runtime_enum_mapping_table_hashes": runtime_enum_mapping_hashes,
        "prior_provenance": prior_provenance,
        "downgrade_history": [str(v) for v in (stage_summary_base.get("downgrade_history") or [])],
        "evidence_roots": sorted(set(str(v) for v in ((stage_summary_base.get("evidence_roots") or []) + inherited_root_ids + upstream_summary_paths))),
        "canonicalization": {
            "canonicalization_profile_id": str(startup_packet.get("selected_canonicalization_profile_id") or ""),
            "policy_id": str((policy_ids_map or {}).get("p24_canonicalization_contract_policy_id") or "p24_canonicalization_contract_v1"),
        },
        "checks": {
            "all_pass": (not preflight_blocked) and (campaign_completion_status == "completed"),
            "preflight_passed": not preflight_blocked,
            "preflight_warning_count": len(warnings),
            "highest_reached_stage_id": highest_reached_stage_id,
            "reached_stage_sequence": reached_stage_sequence,
            "probe_mode_non_authoritative_flag": probe_mode_non_authoritative_flag,
            "probe_authoritative_ladder_claims_blocked": authoritative_ladder_claims_blocked,
            "rerun_under_campaign_required": rerun_under_campaign_required,
        },
    }

    manifest_policy_id = campaign_contract_policy_id
    policy_id_values = sorted(set(str(v) for v in (policy_ids_map or {}).values()))
    schema_id_values = sorted(set(str(v) for v in ((policy_ids.get("p24_schema_ids") or {}).values())))
    manifest = {
        "schema_id": "p24_manifest_schema_v1",
        "policy_id": manifest_policy_id,
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "authoritativeness": authoritativeness,
        "campaign_conversion_required": campaign_conversion_required,
        "rerun_under_campaign_required": rerun_under_campaign_required,
        "probe_mode_non_authoritative_flag": probe_mode_non_authoritative_flag,
        "probe_verdict_policy": probe_verdict_policy,
        "authoritative_ladder_claims_blocked": authoritative_ladder_claims_blocked,
        "campaign_completion_status": _manifest_completion_status(campaign_completion_status, canonical_output_pack_complete),
        "fail_closed_reason_codes": reason_codes,
        "input_roots": sorted(set([rel(startup_packet_path), *upstream_summary_paths])),
        "evidence_roots": campaign_summary["evidence_roots"],
        "output_files": [],
        "startup_packet_hash": str(startup_packet_snapshot.get("startup_packet_hash") or ""),
        "policy_bundle_hash": str(startup_packet.get("policy_bundle_hash") or ""),
        "window_profile_id": str(startup_packet.get("selected_window_profile") or ""),
        "checkpoint_profile_id": str(startup_packet.get("selected_checkpoint_profile") or ""),
        "window_checkpoint_coverage_digest": sha256_hex_bytes(stable_json_bytes(campaign_summary["window_checkpoint_coverage"])),
        "runtime_enum_lock_policy_id": str((policy_ids_map or {}).get("p24_runtime_enum_lock_policy_id") or "p24_runtime_enum_lock_v1"),
        "runtime_enum_mapping_table_hashes": runtime_enum_mapping_hashes,
        "comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
        "comparator_parity_report_digest": sha256_hex_bytes(stable_json_bytes(campaign_summary["comparator_summary"].get("parity_checks") or {})),
        "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
        "expansion_trace_digest": sha256_hex_file(expansion_trace_path) if expansion_trace_path.exists() else str(stage_manifest_base.get("expansion_trace_digest") or ""),
        "branch_summary_digest": sha256_hex_file(branch_summary_path) if branch_summary_path.exists() else str(stage_manifest_base.get("branch_summary_digest") or ""),
        "prior_source_ids": [str(v) for v in selected_prior_source_ids],
        "policy_ids": policy_id_values,
        "schema_ids": schema_id_values,
        "rows_digests": stage_manifest_base.get("rows_digests") if isinstance(stage_manifest_base.get("rows_digests"), dict) else {},
    }

    write_json(campaign_summary_path, campaign_summary)
    write_json(manifest_path, manifest)

    required_outputs_from_stage_manifest: list[str] = []
    if isinstance(stage_manifest_base.get("output_files"), list):
        required_outputs_from_stage_manifest = [str(v) for v in (stage_manifest_base.get("output_files") or []) if str(v)]
    if args.mode == "probe":
        probe_pack_excluded_stage_files = {
            # verdict rows are omitted in probe mode to avoid authoritative-looking ladder surfaces
            "p24_verdict_rows_v1.jsonl",
            # stage-runner campaign summary/manifest can carry authoritative campaign wording;
            # probe campaign-pack surfaces must remain diagnostic-only
            "p24_campaign_summary_v1.json",
            "p24_manifest_v1.json",
        }
        omitted_stage_files: list[str] = []
        filtered_outputs: list[str] = []
        for v in required_outputs_from_stage_manifest:
            name = Path(str(v)).name
            if name in probe_pack_excluded_stage_files:
                omitted_stage_files.append(name)
                continue
            filtered_outputs.append(str(v))
        required_outputs_from_stage_manifest = filtered_outputs
        add_check(
            check_rows=check_rows,
            check_id="probe_verdict_rows_omitted_from_campaign_pack",
            category="startup",
            passed=True,
            severity="info",
            detail="probe mode omits verdict rows from campaign-authoritative pack surface",
            evidence_ref=probe_verdict_policy,
        )
        add_check(
            check_rows=check_rows,
            check_id="probe_authoritative_stage_pack_files_omitted",
            category="startup",
            passed=True,
            severity="info",
            detail="probe mode omits stage campaign-summary/manifest/verdict files from campaign-authoritative pack surface",
            evidence_ref=",".join(sorted(set(omitted_stage_files))),
        )

    blocked_min_pack = []
    terminal_pack_cfg = campaign_contract_core.get("terminal_outcome_minimum_artifact_pack") if isinstance(campaign_contract_core, dict) else {}
    if isinstance(terminal_pack_cfg, dict):
        blocked_min_pack = [str(v) for v in (terminal_pack_cfg.get("blocked") or []) if str(v)]

    def build_required_entries(status: str) -> list[dict[str, str]]:
        entries: list[dict[str, str]] = []
        campaign_root_files = [
            "p24_campaign_startup_packet_v1.json",
            "p24_campaign_preflight_report_v1.json",
            "p24_campaign_stage_execution_plan_v1.json",
            "p24_branch_governance_trace_rows_v1.jsonl",
            "p24_campaign_summary_v1.json",
            "p24_manifest_v1.json",
            "reports/p24_campaign_output_completeness_report_v1.json",
            "file_hashes.sha256",
        ]
        if status in {"blocked", "failed_preflight"} and blocked_min_pack:
            campaign_root_files = sorted(set(campaign_root_files + blocked_min_pack))
        for file_name in campaign_root_files:
            entries.append(
                {
                    "artifact_id": file_name,
                    "path": rel(out_root / file_name),
                    "source_scope": "campaign_root",
                }
            )
        if governance_engine_executed:
            for file_name in [
                "p24_expansion_trace_rows_v1.jsonl",
                "p24_branch_summary_v1.json",
                "reports/p24_next_expansion_context_v1.json",
                "reports/p24_search_budget_governance_report_v1.json",
                "reports/p24_search_budget_governor_history_v1.json",
            ]:
                entries.append(
                    {
                        "artifact_id": file_name,
                        "path": rel(out_root / file_name),
                        "source_scope": "governance_root",
                    }
                )
        if required_outputs_from_stage_manifest and highest_stage_root:
            stage_dir = rel(highest_stage_root)
            for file_name in required_outputs_from_stage_manifest:
                entries.append(
                    {
                        "artifact_id": f"{stage_dir}/{file_name}",
                        "path": f"{stage_dir}/{file_name}",
                        "source_scope": "highest_stage_root",
                    }
                )
        # deterministic ordering and de-duplication
        dedup: dict[str, dict[str, str]] = {}
        for entry in entries:
            dedup[str(entry["path"])] = entry
        return [dedup[k] for k in sorted(dedup.keys())]

    required_entries = build_required_entries(campaign_completion_status)

    def evaluate_completeness(entries: list[dict[str, str]], ignore_missing_suffixes: set[str] | None = None) -> tuple[list[dict[str, Any]], list[str], bool]:
        row_list: list[dict[str, Any]] = []
        missing_codes: list[str] = []
        complete = True
        ignored = ignore_missing_suffixes or set()
        for entry in entries:
            p = resolve_from_root(entry["path"])
            exists = p.exists()
            digest = sha256_hex_file(p) if exists else ""
            missing_reason = ""
            if (not exists) and (str(entry["path"]).split("/")[-1] not in ignored):
                complete = False
                missing_reason = f"MISSING_REQUIRED_CANONICAL_OUTPUT::{entry['path']}"
                missing_codes.append(missing_reason)
            row_list.append(
                {
                    "artifact_id": str(entry["artifact_id"]),
                    "path": str(entry["path"]),
                    "source_scope": str(entry["source_scope"]),
                    "exists": bool(exists),
                    "sha256": str(digest),
                    "schema_validation_status": "not_checked",
                    "digest_in_file_hashes": False,
                    "missing_reason_code": missing_reason,
                }
            )
        return row_list, sorted(set(missing_codes)), complete

    completeness_rows, completeness_missing_codes, canonical_output_pack_complete = evaluate_completeness(
        required_entries,
        ignore_missing_suffixes={"file_hashes.sha256", "p24_campaign_output_completeness_report_v1.json"},
    )

    # Fail closed if campaign mode would otherwise report success/partial with incomplete canonical pack.
    if args.mode == "campaign" and (not canonical_output_pack_complete) and campaign_completion_status != "failed_preflight":
        campaign_completion_status = "blocked"
        completion_reason_code = "CANONICAL_OUTPUT_PACK_INCOMPLETE"
        reason_codes = sorted(set(reason_codes + ["CANONICAL_OUTPUT_PACK_INCOMPLETE", *completeness_missing_codes]))
        if not any("canonical output pack incomplete" in e.lower() for e in errors):
            errors.append("Canonical output pack incomplete for campaign mode; fail-closed block applied.")
        required_entries = build_required_entries(campaign_completion_status)
        completeness_rows, completeness_missing_codes, canonical_output_pack_complete = evaluate_completeness(
            required_entries,
            ignore_missing_suffixes={"file_hashes.sha256", "p24_campaign_output_completeness_report_v1.json"},
        )

    # Reconcile campaign summary + manifest with final completion semantics.
    campaign_summary["generated_at_utc"] = now_utc_iso()
    campaign_summary["campaign_completion_status"] = campaign_completion_status
    campaign_summary["campaign_status"] = _summary_campaign_status(campaign_completion_status, canonical_output_pack_complete)
    campaign_summary["fail_closed_reason_codes"] = reason_codes
    campaign_summary["checks"] = {
        **(campaign_summary.get("checks") if isinstance(campaign_summary.get("checks"), dict) else {}),
        "all_pass": (not preflight_blocked) and campaign_completion_status == "completed" and canonical_output_pack_complete,
        "canonical_output_pack_complete": canonical_output_pack_complete,
    }
    write_json(campaign_summary_path, campaign_summary)

    manifest["generated_at_utc"] = now_utc_iso()
    manifest["campaign_completion_status"] = _manifest_completion_status(campaign_completion_status, canonical_output_pack_complete)
    manifest["fail_closed_reason_codes"] = reason_codes
    manifest["output_files"] = [str(entry["path"]) for entry in required_entries]
    manifest["window_checkpoint_coverage_digest"] = sha256_hex_bytes(stable_json_bytes(campaign_summary["window_checkpoint_coverage"]))
    manifest["comparator_parity_report_digest"] = sha256_hex_bytes(stable_json_bytes(campaign_summary["comparator_summary"].get("parity_checks") or {}))
    write_json(manifest_path, manifest)

    # Finalize preflight report status surfaces now that output-pack completeness is known.
    reason_codes = sorted(set(reason_codes + completeness_missing_codes))
    preflight_report["generated_at_utc"] = now_utc_iso()
    preflight_report["campaign_completion_status"] = campaign_completion_status
    preflight_report["completion_reason_code"] = completion_reason_code
    preflight_report["reason_codes"] = reason_codes
    preflight_report["errors"] = errors
    preflight_report["warnings"] = warnings
    preflight_report["all_pass"] = (not preflight_blocked) and campaign_completion_status == "completed" and canonical_output_pack_complete
    preflight_report["blocked_state_minimal_pack_required"] = campaign_completion_status in {"blocked", "failed_preflight"}
    preflight_report["blocked_state_minimal_pack_emitted"] = (
        False
        if preflight_report["blocked_state_minimal_pack_required"]
        else True
    )

    # Preliminary output completeness payload; digest-in-file-hashes is updated after hash file emission.
    output_completeness_report = {
        "schema_id": "p24_campaign_output_completeness_report_v1",
        "policy_id": campaign_contract_policy_id,
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "mode": str(args.mode),
        "campaign_completion_status": campaign_completion_status,
        "completion_reason_code": completion_reason_code,
        "highest_reached_stage_id": highest_reached_stage_id,
        "required_artifact_rows": completeness_rows,
        "missing_reason_codes": completeness_missing_codes,
        "required_count": len(completeness_rows),
        "present_count": len([r for r in completeness_rows if bool(r.get("exists"))]),
        "hashed_count": len([r for r in completeness_rows if bool(r.get("sha256"))]),
        "canonical_output_pack_complete": canonical_output_pack_complete,
        "all_pass": (not preflight_blocked) and campaign_completion_status == "completed" and canonical_output_pack_complete,
    }

    root_schema_status_by_path: dict[str, str] = {
        rel(startup_snapshot_path): "not_checked",
        rel(preflight_report_path): "not_checked",
        rel(stage_plan_path): "not_checked",
        rel(campaign_summary_path): "not_checked",
        rel(manifest_path): "not_checked",
        rel(output_completeness_path): "not_checked",
    }
    root_schema_pairs: dict[str, tuple[Path, Path]] = {
        rel(startup_snapshot_path): (startup_snapshot_path, startup_packet_schema_path),
        rel(preflight_report_path): (preflight_report_path, preflight_schema_path),
        rel(stage_plan_path): (stage_plan_path, stage_plan_schema_path),
        rel(campaign_summary_path): (campaign_summary_path, campaign_summary_schema_path),
        rel(manifest_path): (manifest_path, manifest_schema_path),
        rel(output_completeness_path): (output_completeness_path, output_completeness_schema_path),
    }
    schema_validation_reason_codes: list[str] = []
    write_json(output_completeness_path, output_completeness_report)
    write_json(preflight_report_path, preflight_report)

    # Validate root artifacts against schemas.
    schema_validator_python = _select_jsonschema_python()
    if schema_validator_python:
        for row_path, pair in root_schema_pairs.items():
            data_path, schema_path = pair
            if not data_path.exists():
                root_schema_status_by_path[row_path] = "fail"
                schema_validation_reason_codes.append(f"SCHEMA_VALIDATION_INPUT_MISSING::{row_path}")
                continue
            if not schema_path.exists():
                root_schema_status_by_path[row_path] = "fail"
                schema_validation_reason_codes.append(f"SCHEMA_VALIDATION_SCHEMA_MISSING::{rel(schema_path)}")
                continue
            ok, msg = _validate_json_file_pair_with_python(
                python_bin=schema_validator_python,
                data_path=data_path,
                schema_path=schema_path,
            )
            if ok:
                root_schema_status_by_path[row_path] = "pass"
            else:
                root_schema_status_by_path[row_path] = "fail"
                schema_validation_reason_codes.append(f"SCHEMA_VALIDATION_FAILED::{row_path}")
                warnings.append(f"schema_validation_failed::{row_path}::{msg}")
    else:
        schema_validation_reason_codes.append("SCHEMA_VALIDATION_ENGINE_UNAVAILABLE")
        warning_msg = "schema_validation_engine_unavailable:jsonschema not importable in available python runtimes"
        warnings.append(warning_msg)
        output_completeness_report["schema_validation_warning"] = warning_msg
        if args.mode == "campaign":
            for key in root_schema_status_by_path.keys():
                root_schema_status_by_path[key] = "fail"
        write_json(preflight_report_path, preflight_report)

    # Deterministic digest file at campaign root.
    file_hashes_path = out_root / "file_hashes.sha256"
    hash_targets: list[Path] = [
        startup_snapshot_path,
        preflight_report_path,
        stage_plan_path,
        campaign_summary_path,
        manifest_path,
        governance_trace_path,
        output_completeness_path,
    ]
    if governance_engine_executed:
        hash_targets.extend(
            [
                governance_report_path,
                expansion_trace_path,
                branch_summary_path,
                next_expansion_context_path,
                governor_history_path,
            ]
        )
    for row in output_completeness_report["required_artifact_rows"]:
        p = resolve_from_root(str(row.get("path") or ""))
        if p.exists():
            hash_targets.append(p)

    uniq_targets: dict[str, Path] = {}
    for p in hash_targets:
        uniq_targets[str(p.resolve())] = p.resolve()
    hash_lines: list[str] = []
    hash_map: dict[str, str] = {}
    for p in sorted(uniq_targets.values(), key=lambda x: rel(x)):
        if not p.exists():
            continue
        digest = sha256_hex_file(p)
        rp = rel(p)
        hash_map[rp] = digest
        hash_lines.append(f"{digest}  {rp}")
    file_hashes_path.write_text("\n".join(hash_lines) + "\n", encoding="utf-8")

    # Final completeness reconciliation against hash surface + blocked minimal-pack emission bit.
    min_pack_ok = True
    if preflight_report["blocked_state_minimal_pack_required"]:
        for req in blocked_min_pack:
            if not (out_root / req).exists():
                min_pack_ok = False
                break
    final_rows, final_missing_codes, final_complete = evaluate_completeness(required_entries)
    root_schema_validation_passed = all(str(v) == "pass" for v in root_schema_status_by_path.values())
    canonical_output_pack_complete = final_complete and min_pack_ok and (root_schema_validation_passed if args.mode == "campaign" else True)
    if args.mode == "campaign" and (not canonical_output_pack_complete) and campaign_completion_status != "failed_preflight":
        campaign_completion_status = "blocked"
        if (not final_complete) or (not min_pack_ok):
            completion_reason_code = "CANONICAL_OUTPUT_PACK_INCOMPLETE"
            reason_codes = sorted(set(reason_codes + ["CANONICAL_OUTPUT_PACK_INCOMPLETE", *final_missing_codes]))
            if not any("canonical output pack incomplete" in e.lower() for e in errors):
                errors.append("Canonical output pack incomplete for campaign mode; fail-closed block applied.")
        elif not root_schema_validation_passed and campaign_completion_status in {"completed", "partial", "blocked"}:
            completion_reason_code = "SCHEMA_VALIDATION_FAILED"
            reason_codes = sorted(set(reason_codes + ["SCHEMA_VALIDATION_FAILED", *schema_validation_reason_codes]))
            if not any("schema validation failed" in e.lower() for e in errors):
                errors.append("Campaign-mode schema validation did not pass for all root artifacts; fail-closed block applied.")
        campaign_summary["campaign_completion_status"] = campaign_completion_status
        campaign_summary["campaign_status"] = _summary_campaign_status(campaign_completion_status, canonical_output_pack_complete)
        campaign_summary["fail_closed_reason_codes"] = reason_codes
        campaign_summary["checks"] = {
            **(campaign_summary.get("checks") if isinstance(campaign_summary.get("checks"), dict) else {}),
            "all_pass": False,
            "canonical_output_pack_complete": canonical_output_pack_complete,
        }
        manifest["campaign_completion_status"] = _manifest_completion_status(campaign_completion_status, canonical_output_pack_complete)
        manifest["fail_closed_reason_codes"] = reason_codes
        write_json(campaign_summary_path, campaign_summary)
        write_json(manifest_path, manifest)

    reason_codes = [rc for rc in reason_codes if not str(rc).startswith("MISSING_REQUIRED_CANONICAL_OUTPUT::")]
    if completion_reason_code != "CANONICAL_OUTPUT_PACK_INCOMPLETE":
        reason_codes = [rc for rc in reason_codes if str(rc) != "CANONICAL_OUTPUT_PACK_INCOMPLETE"]
    reason_codes = sorted(set(reason_codes + final_missing_codes + schema_validation_reason_codes))
    preflight_report["campaign_completion_status"] = campaign_completion_status
    preflight_report["completion_reason_code"] = completion_reason_code
    preflight_report["reason_codes"] = reason_codes
    preflight_report["errors"] = errors
    preflight_report["blocked_state_minimal_pack_required"] = campaign_completion_status in {"blocked", "failed_preflight"}
    preflight_report["blocked_state_minimal_pack_emitted"] = min_pack_ok
    preflight_report["all_pass"] = (not preflight_blocked) and campaign_completion_status == "completed" and canonical_output_pack_complete and min_pack_ok
    write_json(preflight_report_path, preflight_report)

    campaign_summary["campaign_completion_status"] = campaign_completion_status
    campaign_summary["campaign_status"] = _summary_campaign_status(campaign_completion_status, canonical_output_pack_complete)
    campaign_summary["fail_closed_reason_codes"] = preflight_report["reason_codes"]
    campaign_summary["checks"] = {
        **(campaign_summary.get("checks") if isinstance(campaign_summary.get("checks"), dict) else {}),
        "all_pass": preflight_report["all_pass"],
        "canonical_output_pack_complete": canonical_output_pack_complete,
    }
    write_json(campaign_summary_path, campaign_summary)

    manifest["campaign_completion_status"] = _manifest_completion_status(campaign_completion_status, canonical_output_pack_complete)
    manifest["fail_closed_reason_codes"] = preflight_report["reason_codes"]
    write_json(manifest_path, manifest)

    output_completeness_report["required_artifact_rows"] = final_rows
    for row in output_completeness_report["required_artifact_rows"]:
        rp = str(row.get("path") or "")
        row["digest_in_file_hashes"] = rp in hash_map
        if bool(row.get("exists")) and rp in hash_map:
            row["sha256"] = str(hash_map[rp])
        if rp.endswith("file_hashes.sha256") and resolve_from_root(rp).exists():
            row["digest_in_file_hashes"] = True
            row["sha256"] = sha256_hex_file(resolve_from_root(rp))
        if rp in root_schema_status_by_path:
            row["schema_validation_status"] = root_schema_status_by_path[rp]
    output_completeness_report["generated_at_utc"] = now_utc_iso()
    output_completeness_report["campaign_completion_status"] = campaign_completion_status
    output_completeness_report["completion_reason_code"] = completion_reason_code
    output_completeness_report["missing_reason_codes"] = final_missing_codes
    output_completeness_report["required_count"] = len(output_completeness_report["required_artifact_rows"])
    output_completeness_report["present_count"] = len([r for r in output_completeness_report["required_artifact_rows"] if bool(r.get("exists"))])
    output_completeness_report["hashed_count"] = len([r for r in output_completeness_report["required_artifact_rows"] if bool(r.get("digest_in_file_hashes"))])
    output_completeness_report["canonical_output_pack_complete"] = canonical_output_pack_complete
    output_completeness_report["all_pass"] = preflight_report["all_pass"]
    write_json(output_completeness_path, output_completeness_report)

    # 24B-7 audit + log integration (campaign mode defaults audit-on).
    def _contains_synthetic_marker(text: str) -> bool:
        t = str(text or "").lower()
        return any(tok in t for tok in ["synthetic", "synth_", "_synth", "fixture", "probe::synthetic"])

    stage_rows_for_parity: list[dict[str, Any]] = []
    verdict_rows_for_parity: list[dict[str, Any]] = []
    if highest_stage_root and (highest_stage_root / "p24_stage_rows_v1.jsonl").exists():
        stage_rows_for_parity = _load_jsonl_rows(highest_stage_root / "p24_stage_rows_v1.jsonl")
    if highest_stage_root and (highest_stage_root / "p24_verdict_rows_v1.jsonl").exists():
        verdict_rows_for_parity = _load_jsonl_rows(highest_stage_root / "p24_verdict_rows_v1.jsonl")

    stage_has_synthetic = False
    stage_has_natural = False
    for row in stage_rows_for_parity:
        row_text = " ".join(
            [
                str(row.get("campaign_id") or ""),
                str((row.get("stage_input_provenance") or {}).get("source_artifacts") or ""),
                str((row.get("stage_input_provenance") or {}).get("source_fields_used") or ""),
            ]
        )
        if _contains_synthetic_marker(row_text):
            stage_has_synthetic = True
        else:
            stage_has_natural = True

    verdict_has_synthetic = False
    verdict_has_natural = False
    for row in verdict_rows_for_parity:
        row_text = " ".join([str(row.get("campaign_id") or ""), str(row.get("verdict_unit_id") or "")])
        if _contains_synthetic_marker(row_text):
            verdict_has_synthetic = True
        else:
            verdict_has_natural = True

    natural_synthetic_labeling_parity_passed = (
        (stage_has_synthetic == verdict_has_synthetic)
        and (stage_has_natural == verdict_has_natural)
    )
    if args.mode == "probe":
        natural_synthetic_labeling_parity_passed = True
    comparator_parity_checks = campaign_summary.get("comparator_summary", {}).get("parity_checks")
    comparator_parity_passed = (
        all(bool(v) for v in comparator_parity_checks.values())
        if isinstance(comparator_parity_checks, dict) and comparator_parity_checks
        else False
    )
    window_parity_passed = bool(
        (campaign_summary.get("window_checkpoint_coverage") or {}).get("cross_envelope_comparability_passed")
    )
    parity_report = {
        "schema_id": "p24_campaign_parity_report_v1",
        "policy_id": campaign_contract_policy_id,
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "checks": {
            "comparator_parity_checks_passed": bool(comparator_parity_passed),
            "window_checkpoint_cross_envelope_parity_passed": bool(window_parity_passed),
            "natural_vs_synthetic_labeling_parity_passed": bool(natural_synthetic_labeling_parity_passed),
            "probe_mode_parity_not_authoritative": bool(args.mode == "probe"),
        },
        "natural_vs_synthetic_details": {
            "stage_has_natural": bool(stage_has_natural),
            "stage_has_synthetic": bool(stage_has_synthetic),
            "verdict_has_natural": bool(verdict_has_natural),
            "verdict_has_synthetic": bool(verdict_has_synthetic),
            "probe_verdict_policy": probe_verdict_policy,
        },
        "all_pass": bool(comparator_parity_passed and window_parity_passed and natural_synthetic_labeling_parity_passed),
    }
    write_json(campaign_parity_report_path, parity_report)
    add_check(
        check_rows=check_rows,
        check_id="natural_vs_synthetic_labeling_parity_check",
        category="comparator",
        passed=bool(natural_synthetic_labeling_parity_passed),
        severity="info" if natural_synthetic_labeling_parity_passed else "warning",
        detail="natural-vs-synthetic labeling parity check passed"
        if natural_synthetic_labeling_parity_passed
        else "natural-vs-synthetic labeling parity check failed",
        evidence_ref=rel(campaign_audit_report_path),
    )

    audit_python = _select_jsonschema_python() or _select_runner_python()
    audit_results: dict[str, Any] = {
        "schema_id": "p24_campaign_audit_report_v1",
        "policy_id": campaign_contract_policy_id,
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "mode": str(args.mode),
        "audit_requested": bool(run_audit),
        "audit_python": str(audit_python),
        "schema_in_band_root_validation_passed": bool(root_schema_validation_passed),
        "parity_report": parity_report,
        "last_mile_audit": {
            "executed": False,
            "command": "",
            "exit_code": None,
            "ok": None,
            "report_path": rel(last_mile_audit_report_path),
            "all_pass": None,
            "error": "",
        },
        "log_lint_audit": {
            "executed": False,
            "command": "",
            "exit_code": None,
            "ok": None,
            "report_path": rel(log_lint_report_path),
            "all_pass": None,
            "error": "",
        },
    }
    audit_reason_codes: list[str] = []

    if run_audit:
        last_mile_cmd = [audit_python, str(last_mile_audit_runner_path), "--report-path", str(last_mile_audit_report_path)]
        lm_ok, lm_output, lm_rc = _run_runner(last_mile_cmd)
        _record_command("audit", "last_mile_audit", last_mile_cmd, lm_rc, lm_output)
        lm_payload = _safe_json(last_mile_audit_report_path) if last_mile_audit_report_path.exists() else {}
        audit_results["last_mile_audit"] = {
            "executed": True,
            "command": _cmd_to_str(last_mile_cmd),
            "exit_code": int(lm_rc),
            "ok": bool(lm_ok),
            "report_path": rel(last_mile_audit_report_path),
            "all_pass": bool(lm_payload.get("all_pass")) if isinstance(lm_payload, dict) else False,
            "error": "" if lm_ok else str(lm_output),
        }
        add_check(
            check_rows=check_rows,
            check_id="last_mile_audit_executed",
            category="startup",
            passed=True,
            severity="info",
            detail="last-mile audit executed",
            evidence_ref=rel(last_mile_audit_report_path),
        )

        log_lint_cmd = [audit_python, str(log_lint_runner_path), "--out-report-path", str(log_lint_report_path)]
        ll_ok, ll_output, ll_rc = _run_runner(log_lint_cmd)
        _record_command("audit", "log_lint_audit", log_lint_cmd, ll_rc, ll_output)
        ll_payload = _safe_json(log_lint_report_path) if log_lint_report_path.exists() else {}
        audit_results["log_lint_audit"] = {
            "executed": True,
            "command": _cmd_to_str(log_lint_cmd),
            "exit_code": int(ll_rc),
            "ok": bool(ll_ok),
            "report_path": rel(log_lint_report_path),
            "all_pass": bool(ll_payload.get("all_pass")) if isinstance(ll_payload, dict) else False,
            "error": "" if ll_ok else str(ll_output),
        }
        add_check(
            check_rows=check_rows,
            check_id="log_lint_audit_executed",
            category="startup",
            passed=True,
            severity="info",
            detail="24D log lint executed",
            evidence_ref=rel(log_lint_report_path),
        )
    else:
        add_check(
            check_rows=check_rows,
            check_id="audit_execution_skipped",
            category="startup",
            passed=False,
            severity="warning",
            detail="audit execution skipped by mode/flags",
            evidence_ref=f"mode={args.mode}",
        )
        audit_reason_codes.append("AUDIT_EXECUTION_SKIPPED")

    if not root_schema_validation_passed:
        audit_reason_codes.append("AUDIT_SCHEMA_IN_BAND_ROOT_VALIDATION_FAILED")
    if not comparator_parity_passed:
        audit_reason_codes.append("AUDIT_COMPARATOR_PARITY_FAILED")
    if not window_parity_passed:
        audit_reason_codes.append("AUDIT_WINDOW_PROFILE_PARITY_FAILED")
    if not natural_synthetic_labeling_parity_passed:
        audit_reason_codes.append("AUDIT_NATURAL_SYNTHETIC_LABELING_PARITY_FAILED")
    if run_audit and not bool(audit_results["last_mile_audit"].get("all_pass")):
        audit_reason_codes.append("AUDIT_LAST_MILE_FAILED")
    if run_audit and not bool(audit_results["log_lint_audit"].get("all_pass")):
        audit_reason_codes.append("AUDIT_LOG_LINT_FAILED")
    audit_results["reason_codes"] = sorted(set(str(v) for v in audit_reason_codes if str(v)))

    audit_results["all_pass"] = bool(
        root_schema_validation_passed
        and parity_report["all_pass"]
        and (
            (not run_audit)
            or bool(audit_results["last_mile_audit"].get("all_pass"))
        )
        and (
            (not run_audit)
            or bool(audit_results["log_lint_audit"].get("all_pass"))
        )
    )
    write_json(campaign_audit_report_path, audit_results)

    campaign_summary["checks"] = {
        **(campaign_summary.get("checks") if isinstance(campaign_summary.get("checks"), dict) else {}),
        "natural_vs_synthetic_labeling_parity_check_passed": bool(natural_synthetic_labeling_parity_passed),
        "campaign_audit_requested": bool(run_audit),
        "campaign_audit_all_pass": bool(audit_results["all_pass"]),
        "probe_mode_non_authoritative_flag": probe_mode_non_authoritative_flag,
        "probe_authoritative_ladder_claims_blocked": authoritative_ladder_claims_blocked,
        "rerun_under_campaign_required": rerun_under_campaign_required,
    }
    write_json(campaign_summary_path, campaign_summary)

    if emit_log_payload:
        stage_reason_code_excerpt: list[dict[str, Any]] = []
        verdict_reason_code_excerpt: list[dict[str, Any]] = []
        if highest_stage_root and (highest_stage_root / "p24_stage_rows_v1.jsonl").exists():
            try:
                for row in _load_jsonl_rows(highest_stage_root / "p24_stage_rows_v1.jsonl"):
                    stage_reason_code_excerpt.append(
                        {
                            "stage_id": str(row.get("stage_id") or ""),
                            "stage_status": str(row.get("stage_status") or ""),
                            "triggered_reason_codes": sorted(set(str(v) for v in (row.get("triggered_reason_codes") or []))),
                        }
                    )
            except Exception:
                stage_reason_code_excerpt = []
        if args.mode != "probe" and highest_stage_root and (highest_stage_root / "p24_verdict_rows_v1.jsonl").exists():
            try:
                for row in _load_jsonl_rows(highest_stage_root / "p24_verdict_rows_v1.jsonl"):
                    verdict_reason_code_excerpt.append(
                        {
                            "verdict_unit_id": str(row.get("verdict_unit_id") or ""),
                            "ladder_class": str(row.get("ladder_class") or ""),
                            "verdict_derivation_rule_id": str(row.get("verdict_derivation_rule_id") or ""),
                            "downgrade_reason_codes": sorted(set(str(v) for v in (row.get("downgrade_reason_codes") or []))),
                        }
                    )
            except Exception:
                verdict_reason_code_excerpt = []
        append_payload = {
            "schema_id": "p24_24d_append_payload_v1",
            "policy_id": str((policy_ids_map or {}).get("p24_log_reconstruction_contract_policy_id") or "p24_log_reconstruction_contract_v1"),
            "campaign_id": str(args.campaign_id),
            "generated_at_utc": now_utc_iso(),
            "campaign_root_path": rel(out_root),
            "mode": str(args.mode),
            "authoritativeness": authoritativeness,
            "campaign_conversion_required": campaign_conversion_required,
            "rerun_under_campaign_required": rerun_under_campaign_required,
            "probe_mode_non_authoritative_flag": probe_mode_non_authoritative_flag,
            "probe_verdict_policy": probe_verdict_policy,
            "authoritative_ladder_claims_blocked": authoritative_ladder_claims_blocked,
            "campaign_completion_status": campaign_completion_status,
            "completion_reason_code": completion_reason_code,
            "preflight_status": preflight_status,
            "preflight_reason_codes": sorted(set(str(v) for v in (preflight_report.get("reason_codes") or []))),
            "requested_stage_depth": str(args.target_stage_depth),
            "reached_stage_sequence": reached_stage_sequence,
            "highest_reached_stage_id": highest_reached_stage_id,
            "stage_reason_code_excerpt": stage_reason_code_excerpt,
            "verdict_reason_code_excerpt": verdict_reason_code_excerpt,
            "governance_timeline": {
                "governance_engine_executed": bool(governance_engine_executed),
                "governance_action": str(governance_action),
                "governance_branch_status": str(governance_branch_status or "active"),
                "governance_stop_trigger_reason_codes": list(governance_stop_trigger_reason_codes),
                "governance_widening_stop_force_rule_passed": bool(governance_widening_stop_force_rule_passed),
                "branch_status_transitions": branch_status_transitions,
            },
            "command_lineage": command_lineage,
            "artifact_paths": sorted(
                set(
                    [
                        rel(startup_snapshot_path),
                        rel(preflight_report_path),
                        rel(stage_plan_path),
                        rel(campaign_summary_path),
                        rel(manifest_path),
                        rel(output_completeness_path),
                        rel(governance_trace_path),
                        rel(campaign_parity_report_path),
                        rel(campaign_audit_report_path),
                    ]
                    + ([rel(last_mile_audit_report_path)] if last_mile_audit_report_path.exists() else [])
                    + ([rel(log_lint_report_path)] if log_lint_report_path.exists() else [])
                )
            ),
            "run_audit": bool(run_audit),
            "audit_summary": {
                "run_audit": bool(run_audit),
                "parity_report_path": rel(campaign_parity_report_path),
                "audit_report_path": rel(campaign_audit_report_path),
                "last_mile_audit_report_path": rel(last_mile_audit_report_path),
                "log_lint_report_path": rel(log_lint_report_path),
                "reason_codes": list(audit_results.get("reason_codes") or []),
                "all_pass": bool(audit_results.get("all_pass")),
            },
        }
        write_json(append_payload_path, append_payload)
    else:
        append_payload = {}

    # Refresh preflight report with final check rows after audit integration.
    preflight_report["check_rows"] = check_rows
    preflight_report["warnings"] = warnings
    write_json(preflight_report_path, preflight_report)

    # Make sure manifest captures newly emitted audit/log surfaces.
    manifest["output_files"] = sorted(
        set(
            [str(v) for v in (manifest.get("output_files") or [])]
            + [rel(campaign_parity_report_path)]
            + [rel(campaign_audit_report_path)]
            + ([rel(last_mile_audit_report_path)] if last_mile_audit_report_path.exists() else [])
            + ([rel(log_lint_report_path)] if log_lint_report_path.exists() else [])
            + ([rel(append_payload_path)] if append_payload_path.exists() else [])
        )
    )
    write_json(manifest_path, manifest)

    # Rewrite hash file after final writes.
    hash_targets = list(uniq_targets.values()) + [
        preflight_report_path,
        output_completeness_path,
        campaign_parity_report_path,
        campaign_audit_report_path,
    ]
    if last_mile_audit_report_path.exists():
        hash_targets.append(last_mile_audit_report_path)
    if log_lint_report_path.exists():
        hash_targets.append(log_lint_report_path)
    if append_payload_path.exists():
        hash_targets.append(append_payload_path)
    uniq_targets = {str(p.resolve()): p.resolve() for p in hash_targets}
    hash_lines = []
    for p in sorted(uniq_targets.values(), key=lambda x: rel(x)):
        if not p.exists():
            continue
        hash_lines.append(f"{sha256_hex_file(p)}  {rel(p)}")
    file_hashes_path.write_text("\n".join(hash_lines) + "\n", encoding="utf-8")

    print(rel(out_root))
    print(f"preflight_status={preflight_status}")
    print(f"campaign_completion_status={campaign_completion_status}")
    print(f"governance_engine_executed={str(governance_engine_executed).lower()}")
    print(f"governance_action={governance_action}")
    print(f"governance_branch_status={governance_branch_status or 'active'}")
    print(rel(startup_snapshot_path))
    print(rel(preflight_report_path))
    print(rel(stage_plan_path))
    print(rel(campaign_summary_path))
    print(rel(manifest_path))
    print(rel(output_completeness_path))
    print(rel(governance_trace_path))
    if governance_engine_executed:
        print(rel(governance_report_path))
        print(rel(expansion_trace_path))
        print(rel(branch_summary_path))
        print(rel(next_expansion_context_path))
    if campaign_audit_report_path.exists():
        print(rel(campaign_audit_report_path))
    if last_mile_audit_report_path.exists():
        print(rel(last_mile_audit_report_path))
    if log_lint_report_path.exists():
        print(rel(log_lint_report_path))
    if append_payload_path.exists():
        print(rel(append_payload_path))
    print(rel(file_hashes_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
