#!/usr/bin/env python3
"""Build a compact Paper-19 acceptance criteria matrix from frozen evidence."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import shlex
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path}: expected JSON object")
    return payload


def _sha256_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_guardrails_module() -> Any:
    path = ROOT / "experiments" / "scripts" / "p19_guardrails.py"
    spec = importlib.util.spec_from_file_location("p19_guardrails_for_ac", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"unable to load module spec: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[attr-defined]
    return mod


def _first_run_summary_under(run_root: Path) -> Path:
    candidates = sorted(run_root.glob("campaign/stage2_long/*/run_summary.json"))
    if not candidates:
        candidates = sorted(run_root.glob("campaign/stage1_fast/*/run_summary.json"))
    if not candidates:
        raise FileNotFoundError(f"no run_summary.json under {run_root}")
    return candidates[0]


@dataclass
class ACRow:
    ac_id: str
    criterion: str
    verification_method: str
    pass_rule: str
    evidence: list[str]
    status: str
    details: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "ac_id": self.ac_id,
            "criterion": self.criterion,
            "verification_method": self.verification_method,
            "pass_rule": self.pass_rule,
            "evidence": self.evidence,
            "status": self.status,
            "details": self.details,
        }


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate Paper-19 acceptance criteria matrix from existing artifacts.")
    ap.add_argument(
        "--out",
        default=str(ROOT / "outputs" / "v19-closeout" / "acceptance_matrix_v1.json"),
        help="output JSON path",
    )
    args = ap.parse_args()

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    guard = _load_guardrails_module()
    required_native_keys = set(getattr(guard, "V19_REQUIRED_NATIVE_GUARD_METRICS"))

    paths = {
        "tests_s34": ROOT / "outputs" / "v19-closeout" / "acceptance_test_run_s34_v2.json",
        "s3_machinery": ROOT / "outputs" / "v19-section3-machinery-smoke" / "summary.json",
        "s3_edges": ROOT / "outputs" / "v19-section3-edge-hardening" / "summary.json",
        "s4a": ROOT / "outputs" / "v19-section4-grid-v1" / "summary.json",
        "s4b": ROOT / "outputs" / "v19-section4b-v1" / "summary.json",
        "s4c": ROOT / "outputs" / "v19-section4c-twoaxis-v1" / "summary.json",
        "s5b": ROOT / "outputs" / "v19-validation-matrix-s5b-full" / "full_matrix_summary_v1.json",
        "s5b_known_fail": ROOT / "outputs" / "v19-validation-matrix-s5b-full" / "known_fail_signature_check_v1.json",
        "parity": ROOT / "outputs" / "v19-parity-checkpoint" / "summary_v2.json",
        "cross_family": ROOT / "outputs" / "v19-cross-family-boundary-smoke" / "summary.json",
        "selector": ROOT / "outputs" / "v19-section4c-promotion-witness" / "v19-nightly-golden-selector-check.json",
        "witness_core_v2": ROOT / "outputs" / "v19-section4c-promotion-witness" / "summary-core-v2.json",
        "bundle_v5": ROOT / "experiments" / "policies" / "calibration" / "v19" / "golden" / "v19_claim_calibration_bundle_v5.json",
        "policy_ids": ROOT / "experiments" / "scripts" / "manifests" / "p18_policy_ids_v1.json",
        "thresholds": ROOT / "experiments" / "scripts" / "manifests" / "p18_thresholds_v1.json",
        "nightly_policy": ROOT / "experiments" / "scripts" / "manifests" / "p18_nightly_policy_v1.json",
        "artifacts_doc": ROOT / "experiments" / "p18" / "docs" / "ARTIFACTS.md",
        "goldens_doc": ROOT / "experiments" / "p18" / "docs" / "GOLDENS.md",
        "simenv_doc": ROOT / "experiments" / "p18" / "docs" / "SIM_ENV.md",
        "readme_doc": ROOT / "experiments" / "p18" / "docs" / "README.md",
        "guide_19b": ROOT / "experiments" / "papers" / "19B-ScaleFreeVariables-UserGuide.md",
        "guide_19c": ROOT / "experiments" / "papers" / "19C-ScaleFreeVariables-AgenticGuide.md",
        "campaign_script": ROOT / "experiments" / "scripts" / "run_p18_campaign.py",
        "sim_v19": ROOT / "simulations" / "active" / "simulation-v19-cuda.py",
    }

    payload = {k: _load_json(v) for k, v in paths.items() if v.suffix == ".json"}
    tests_s34 = payload["tests_s34"]
    s3_machinery = payload["s3_machinery"]
    s3_edges = payload["s3_edges"]
    s4a = payload["s4a"]
    s4b = payload["s4b"]
    s4c = payload["s4c"]
    s5b = payload["s5b"]
    s5b_known_fail = payload["s5b_known_fail"]
    parity = payload["parity"]
    cross_family = payload["cross_family"]
    selector = payload["selector"]
    witness = payload["witness_core_v2"]
    bundle_v5 = payload["bundle_v5"]
    policy_ids = payload["policy_ids"]
    thresholds = payload["thresholds"]
    nightly_policy = payload["nightly_policy"]

    representative_run_root = ROOT / str(s5b["rows"][0]["run_root"])
    representative_run_summary = _load_json(_first_run_summary_under(representative_run_root))
    missing_required_keys = sorted(required_native_keys - set(representative_run_summary.keys()))

    campaign_text = paths["campaign_script"].read_text(encoding="utf-8")
    sim_text = paths["sim_v19"].read_text(encoding="utf-8")
    doc_artifacts = paths["artifacts_doc"].read_text(encoding="utf-8")
    doc_goldens = paths["goldens_doc"].read_text(encoding="utf-8")
    doc_simenv = paths["simenv_doc"].read_text(encoding="utf-8")
    doc_readme = paths["readme_doc"].read_text(encoding="utf-8")
    doc_19b = paths["guide_19b"].read_text(encoding="utf-8")
    doc_19c = paths["guide_19c"].read_text(encoding="utf-8")

    recalc_pattern = re.compile(r"(J_guard|v_guard)_severity_(mean|p95)\s*=\s*1(?:\.0)?\s*-\s*")
    campaign_recalc = bool(recalc_pattern.search(campaign_text))
    sim_has_native_severity = (
        ("J_guard_severity_mean_step_t = 1.0 - J_guard_scale_mean_step_t" in sim_text)
        and ("J_guard_severity_p95_step_t = 1.0 - J_guard_scale_p95_step_t" in sim_text)
        and ("v_guard_severity_mean_step_t = 1.0 - v_guard_scale_mean_step_t" in sim_text)
        and ("v_guard_severity_p95_step_t = 1.0 - v_guard_scale_p95_step_t" in sim_text)
    )
    shared_validity_calls = campaign_text.count("evaluate_v19_row_validity(")

    runtime_ids = (policy_ids.get("runtime_policy_ids") or {})
    ac_rows: list[ACRow] = []

    def add(
        *,
        ac_id: str,
        criterion: str,
        verification_method: str,
        pass_rule: str,
        evidence: list[str],
        ok: bool,
        details: str = "",
    ) -> None:
        ac_rows.append(
            ACRow(
                ac_id=ac_id,
                criterion=criterion,
                verification_method=verification_method,
                pass_rule=pass_rule,
                evidence=evidence,
                status="PASS" if ok else "FAIL",
                details=details,
            )
        )

    add(
        ac_id="AC-01",
        criterion="v19 emits required native run_summary keys; missing keys hard-fail.",
        verification_method="required-key check on representative claim run summary + guardrails schema contract tests",
        pass_rule="All V19_REQUIRED_NATIVE_GUARD_METRICS keys present in representative run_summary and S34 targeted tests pass.",
        evidence=[
            str(paths["tests_s34"].relative_to(ROOT)),
            str(_first_run_summary_under(representative_run_root).relative_to(ROOT)),
            str((ROOT / "tests" / "test_v19_guard_schema_smoke.py").relative_to(ROOT)),
        ],
        ok=(not missing_required_keys and tests_s34.get("result") == "pass"),
        details=f"missing_required_keys={missing_required_keys}",
    )
    add(
        ac_id="AC-02",
        criterion="Severity is simulator-native; campaign does not recompute 1-scale.",
        verification_method="static scan of simulator/campaign code + targeted tests",
        pass_rule="Simulator contains native severity computation and campaign has no J/v severity recompute pattern.",
        evidence=[
            str(paths["sim_v19"].relative_to(ROOT)),
            str(paths["campaign_script"].relative_to(ROOT)),
            str(paths["tests_s34"].relative_to(ROOT)),
        ],
        ok=(sim_has_native_severity and (not campaign_recalc)),
        details=f"sim_has_native_severity={sim_has_native_severity}, campaign_recalc={campaign_recalc}",
    )
    add(
        ac_id="AC-03",
        criterion="Bucket valve mapping is authoritative and shared across 1C/2A/2D.",
        verification_method="campaign call-site scan + targeted bucket/warning tests",
        pass_rule="evaluate_v19_row_validity call-sites >= 3 and S34 targeted tests pass.",
        evidence=[
            str(paths["campaign_script"].relative_to(ROOT)),
            str((ROOT / "tests" / "test_v19_bucket_valve_smoke.py").relative_to(ROOT)),
            str((ROOT / "tests" / "test_v19_warning_propagation_contract.py").relative_to(ROOT)),
            str(paths["tests_s34"].relative_to(ROOT)),
        ],
        ok=(shared_validity_calls >= 3 and tests_s34.get("result") == "pass"),
        details=f"shared_validity_calls={shared_validity_calls}",
    )
    add(
        ac_id="AC-04",
        criterion="Non-silent fallback witness propagates to row and matrix summaries.",
        verification_method="matrix summary and known-fail signature artifact checks",
        pass_rule="All S5B rows contain fallback_triggered and known-fail signature report passes.",
        evidence=[
            str(paths["s5b"].relative_to(ROOT)),
            str(paths["s5b_known_fail"].relative_to(ROOT)),
        ],
        ok=all("fallback_triggered" in row for row in (s5b.get("rows") or []))
        and bool(((s5b_known_fail.get("checks") or {}).get("overall_ok"))),
        details="",
    )
    add(
        ac_id="AC-05",
        criterion="Cross-family compare default-deny enforced; explicit opt-in path works.",
        verification_method="cross-family boundary smoke artifact",
        pass_rule="blocked.failure_code=failed_cross_family_compare_blocked and opt_in exit_code=0.",
        evidence=[str(paths["cross_family"].relative_to(ROOT))],
        ok=((cross_family.get("blocked") or {}).get("status", {}).get("failure_code") == "failed_cross_family_compare_blocked")
        and ((cross_family.get("opt_in") or {}).get("exit_code") == 0),
        details="",
    )
    add(
        ac_id="AC-06",
        criterion="Family activation mismatch invalidates (2-of-3 signal discipline).",
        verification_method="targeted family activation test bundle",
        pass_rule="S34 targeted tests pass including test_v19_family_activation_contract.",
        evidence=[
            str((ROOT / "tests" / "test_v19_family_activation_contract.py").relative_to(ROOT)),
            str(paths["tests_s34"].relative_to(ROOT)),
        ],
        ok=tests_s34.get("result") == "pass",
        details="",
    )
    add(
        ac_id="AC-07",
        criterion="Sweep runner deterministic and guarded against unsafe reuse semantics.",
        verification_method="calibration sweep contract tests + Section-4A summary",
        pass_rule="S34 targeted tests pass including test_v19_calibration_sweep_contract and Section-4A reports 15 runs used.",
        evidence=[
            str((ROOT / "tests" / "test_v19_calibration_sweep_contract.py").relative_to(ROOT)),
            str(paths["tests_s34"].relative_to(ROOT)),
            str(paths["s4a"].relative_to(ROOT)),
        ],
        ok=tests_s34.get("result") == "pass" and int((s4a.get("acceptance_checks") or {}).get("n_runs_total", -1)) == 15,
        details="",
    )
    add(
        ac_id="AC-08",
        criterion="Builder consumes run_summary-only contract and rejects missing required keys.",
        verification_method="builder contract tests + Section-3 machinery smoke",
        pass_rule="S34 targeted tests pass including test_v19_calibration_bundle_builder and section3 all_ok=true.",
        evidence=[
            str((ROOT / "tests" / "test_v19_calibration_bundle_builder.py").relative_to(ROOT)),
            str(paths["tests_s34"].relative_to(ROOT)),
            str(paths["s3_machinery"].relative_to(ROOT)),
        ],
        ok=tests_s34.get("result") == "pass" and bool(s3_machinery.get("all_ok")),
        details="",
    )
    add(
        ac_id="AC-09",
        criterion="Golden overwrite requires explicit allow-overwrite.",
        verification_method="Section-3 edge-hardening checks + copy contract tests",
        pass_rule="builder_overwrite_requires_flag=true and targeted tests pass.",
        evidence=[
            str(paths["s3_edges"].relative_to(ROOT)),
            str((ROOT / "tests" / "test_v19_calibration_copy_contract.py").relative_to(ROOT)),
            str(paths["tests_s34"].relative_to(ROOT)),
        ],
        ok=bool((s3_edges.get("checks") or {}).get("builder_overwrite_requires_flag"))
        and tests_s34.get("result") == "pass",
        details="",
    )
    add(
        ac_id="AC-10",
        criterion="Policy->bundle binding and semantic mismatch enforcement are hard-invalid.",
        verification_method="semantic mismatch tests + edge-hardening summary",
        pass_rule="semantic mismatch test suite passes and payload check is true in section3-edge summary.",
        evidence=[
            str((ROOT / "tests" / "test_v19_calibration_semantic_mismatch_contract.py").relative_to(ROOT)),
            str(paths["tests_s34"].relative_to(ROOT)),
            str(paths["s3_edges"].relative_to(ROOT)),
        ],
        ok=tests_s34.get("result") == "pass"
        and bool((s3_edges.get("checks") or {}).get("semantic_mismatch_payload_includes_expected_observed_and_policy_bundle")),
        details="",
    )
    add(
        ac_id="AC-11",
        criterion="Section-4A dataset frozen with 15/15/0 on CUDA.",
        verification_method="Section-4A execution summary",
        pass_rule="n_runs_total=15, n_runs_used_for_thresholds=15, n_runs_ignored=0, device_class=cuda.",
        evidence=[str(paths["s4a"].relative_to(ROOT))],
        ok=int((s4a.get("acceptance_checks") or {}).get("n_runs_total", -1)) == 15
        and int((s4a.get("acceptance_checks") or {}).get("n_runs_used_for_thresholds", -1)) == 15
        and int((s4a.get("build_record") or {}).get("n_runs_ignored", -1)) == 0
        and str((s4a.get("build_record") or {}).get("device_class")) == "cuda",
        details="",
    )
    add(
        ac_id="AC-12",
        criterion="Section-4B fixed-L dataset frozen with 9/9/0 on CUDA.",
        verification_method="Section-4B execution summary",
        pass_rule="run_count_total=9, used=9, ignored=0, all_rows_cuda=true.",
        evidence=[str(paths["s4b"].relative_to(ROOT))],
        ok=int((s4b.get("acceptance") or {}).get("run_count_total", -1)) == 9
        and int((s4b.get("acceptance") or {}).get("run_count_used_for_thresholds", -1)) == 9
        and int((s4b.get("acceptance") or {}).get("run_count_ignored", -1)) == 0
        and bool((s4b.get("acceptance") or {}).get("all_rows_cuda")),
        details="",
    )
    add(
        ac_id="AC-13",
        criterion="Section-4C two-axis preflight clean and merged 24/24/0 with high confidence.",
        verification_method="Section-4C two-axis summary",
        pass_rule="preflight.errors empty, n_runs_total=24, used=24, ignored=0, calibration_confidence=high, device_class=cuda.",
        evidence=[str(paths["s4c"].relative_to(ROOT))],
        ok=(s4c.get("preflight") or {}).get("errors") == []
        and int((s4c.get("result_bundle") or {}).get("n_runs_total", -1)) == 24
        and int((s4c.get("result_bundle") or {}).get("n_runs_used_for_thresholds", -1)) == 24
        and int((s4c.get("result_bundle") or {}).get("n_runs_ignored", -1)) == 0
        and str((s4c.get("result_bundle") or {}).get("calibration_confidence")) == "high"
        and str((s4c.get("result_bundle") or {}).get("device_class")) == "cuda",
        details="",
    )
    add(
        ac_id="AC-14",
        criterion="v-guard claim gate remains disabled in promoted bundle.",
        verification_method="frozen bundle threshold inspection",
        pass_rule="bundle_v5 thresholds for v_guard_severity_mean/p95 both have enabled=false.",
        evidence=[str(paths["bundle_v5"].relative_to(ROOT))],
        ok=not bool((((bundle_v5.get("thresholds") or {}).get("v_guard_severity_mean") or {}).get("enabled")))
        and not bool((((bundle_v5.get("thresholds") or {}).get("v_guard_severity_p95") or {}).get("enabled"))),
        details="",
    )
    add(
        ac_id="AC-15",
        criterion="v19 nightly golden lane routes by sim_family without relaxing identity strictness.",
        verification_method="nightly selector witness + nightly policy + matrix identity classification",
        pass_rule="selector status=pass with mismatch_count=0 and nightly policy has v19 golden mapping; matrix identity drift remains classified.",
        evidence=[
            str(paths["selector"].relative_to(ROOT)),
            str(paths["nightly_policy"].relative_to(ROOT)),
            str(paths["s5b"].relative_to(ROOT)),
        ],
        ok=str(selector.get("status")) == "pass"
        and int(selector.get("mismatch_count", -1)) == 0
        and "v19" in (nightly_policy.get("golden_digest_by_sim_family") or {})
        and "identity_only_drift" in (s5b.get("counts_by_nightly_status_category") or {}),
        details="",
    )
    add(
        ac_id="AC-16",
        criterion="Canonical claim witness reaches 2D and nightly v19-golden compare witness is green.",
        verification_method="promotion witness summary + selector check",
        pass_rule="summary-core-v2 claim_chain.operator_diagnostics_2D=pass and selector mismatch_count=0.",
        evidence=[
            str(paths["witness_core_v2"].relative_to(ROOT)),
            str(paths["selector"].relative_to(ROOT)),
        ],
        ok=str(((witness.get("claim_chain") or {}).get("operator_diagnostics_2D"))) == "pass"
        and int(selector.get("mismatch_count", -1)) == 0,
        details="",
    )
    add(
        ac_id="AC-17",
        criterion="Section-5B full matrix executed; known fail corner classified and signature-stable.",
        verification_method="full matrix summary + known-fail signature report",
        pass_rule="run_count_observed=6, reached_2d=5, failed_in_2a=1, known-fail signature overall_ok=true.",
        evidence=[
            str(paths["s5b"].relative_to(ROOT)),
            str(paths["s5b_known_fail"].relative_to(ROOT)),
        ],
        ok=int(s5b.get("run_count_observed", -1)) == 6
        and int(((s5b.get("counts_by_claim_chain_status") or {}).get("reached_2d", -1)) == 5)
        and int(((s5b.get("counts_by_claim_chain_status") or {}).get("failed_in_2a", -1)) == 1)
        and bool(((s5b_known_fail.get("checks") or {}).get("overall_ok"))),
        details="",
    )
    add(
        ac_id="AC-18",
        criterion="v18/v19 parity checkpoint passes qualitative criteria.",
        verification_method="parity summary_v2 check",
        pass_rule="qualitative_verdict.status=pass and all qualitative_checks=true.",
        evidence=[str(paths["parity"].relative_to(ROOT))],
        ok=str(((parity.get("qualitative_verdict") or {}).get("status"))) == "pass"
        and all(bool(v) for v in (parity.get("qualitative_checks") or {}).values()),
        details="",
    )
    add(
        ac_id="AC-19",
        criterion="v18/v19 comparability boundary is explicit in p18/docs surfaces.",
        verification_method="documentation marker scan",
        pass_rule="Boundary marker sections exist in ARTIFACTS/GOLDENS/README/SIM_ENV.",
        evidence=[
            str(paths["artifacts_doc"].relative_to(ROOT)),
            str(paths["goldens_doc"].relative_to(ROOT)),
            str(paths["readme_doc"].relative_to(ROOT)),
            str(paths["simenv_doc"].relative_to(ROOT)),
        ],
        ok=("v18/v19 Comparability Boundary" in doc_artifacts)
        and ("Comparability Boundary" in doc_goldens)
        and ("Cross-Family Boundary (v18 vs v19)" in doc_readme)
        and ("Family comparability note" in doc_simenv),
        details="",
    )
    add(
        ac_id="AC-20",
        criterion="v19 user/agent companion guides exist and pin defaults/boundaries.",
        verification_method="documentation marker scan",
        pass_rule="19B and 19C docs exist and contain policy_v3/bundle_v5 + family-boundary language.",
        evidence=[
            str(paths["guide_19b"].relative_to(ROOT)),
            str(paths["guide_19c"].relative_to(ROOT)),
        ],
        ok=paths["guide_19b"].is_file()
        and paths["guide_19c"].is_file()
        and ("p19_claim_calibration_policy_v3" in doc_19b)
        and ("v19_claim_calibration_bundle_v5" in doc_19b)
        and ("separate simulator families" in doc_19b.lower())
        and ("bucket valve semantics" in doc_19c.lower()),
        details="",
    )

    groups = {
        "A_contracts_telemetry": ["AC-01", "AC-02", "AC-03", "AC-04", "AC-05", "AC-06"],
        "B_calibration_machinery": ["AC-07", "AC-08", "AC-09", "AC-10"],
        "C_empirical_calibration": ["AC-11", "AC-12", "AC-13", "AC-14"],
        "D_validation_matrix": ["AC-15", "AC-16", "AC-17", "AC-18"],
        "E_docs_boundary": ["AC-19", "AC-20"],
    }

    row_map = {r.ac_id: r for r in ac_rows}
    group_status: dict[str, str] = {}
    for group, ids in groups.items():
        group_status[group] = "PASS" if all(row_map[i].status == "PASS" for i in ids) else "FAIL"

    overall_status = "PASS" if all(r.status == "PASS" for r in ac_rows) else "FAIL"

    resolved_policy_id_default = runtime_ids.get("v19_claim_calibration_policy_id_default")
    calibration_policies = thresholds.get("v19_calibration_policies") or {}
    resolved_bundle_id_default = None
    if isinstance(resolved_policy_id_default, str) and isinstance(calibration_policies, dict):
        entry = calibration_policies.get(resolved_policy_id_default) or {}
        if isinstance(entry, dict):
            resolved_bundle_id_default = entry.get("bundle_id")
    resolved_bundle_path_default = None
    calibration_bundle_entry = thresholds.get("v19_calibration_bundle") or {}
    if isinstance(calibration_bundle_entry, dict):
        resolved_bundle_path_default = calibration_bundle_entry.get("path")

    v_guard_thresholds = bundle_v5.get("thresholds") or {}
    v_guard_claim_gate_enabled = bool(
        ((v_guard_thresholds.get("v_guard_severity_mean") or {}).get("enabled"))
        or ((v_guard_thresholds.get("v_guard_severity_p95") or {}).get("enabled"))
    )
    generated_by = {
        "script_path": str(Path(__file__).resolve().relative_to(ROOT)),
        "script_hash_sha256": _sha256_bytes(Path(__file__).resolve()),
        "command_argv": list(sys.argv),
        "command": shlex.join(["python", *sys.argv]),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }

    matrix_payload = {
        "schema_id": "v19_acceptance_criteria_matrix_v1",
        "schema_version": "1.1.0",
        "overall_status": overall_status,
        "groups": group_status,
        "rows": [r.as_dict() for r in ac_rows],
        "source_artifacts": {k: str(v.relative_to(ROOT)) for k, v in paths.items()},
        "generated_by": generated_by,
        "runtime_policy_defaults": {
            "baseline_health_policy_id_default_v19": runtime_ids.get("baseline_health_policy_id_default_v19"),
            "v19_claim_calibration_policy_id_default": resolved_policy_id_default,
            "resolved_policy_id_default": resolved_policy_id_default,
            "v19_calibration_bundle_id": runtime_ids.get("v19_calibration_bundle_id"),
            "resolved_bundle_id_default": resolved_bundle_id_default,
            "resolved_bundle_path_default": resolved_bundle_path_default,
            "nightly_v19_golden": (nightly_policy.get("golden_digest_by_sim_family") or {}).get("v19"),
            "v_guard_claim_gate_enabled": v_guard_claim_gate_enabled,
            "device_class": bundle_v5.get("device_class"),
            "calibration_axes": bundle_v5.get("calibration_axes"),
            "calibration_confidence": bundle_v5.get("calibration_confidence"),
        },
    }
    out_path.write_text(json.dumps(matrix_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[AC] overall_status={overall_status} rows={len(ac_rows)} out={out_path}")
    return 0 if overall_status == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
