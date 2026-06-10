#!/usr/bin/env python3
"""Static audit for the P30 30H/H7 v23 split-local two-center extension."""

from __future__ import annotations

import hashlib
import json
import py_compile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
V22 = ROOT / "simulations/active/simulation-v22-cuda.py"
V23 = ROOT / "simulations/active/simulation-v23-cuda.py"
POLICY = (
    ROOT
    / "experiments/policies/v23/appendix_c_split/"
    / "p23_appendix_c_split_feedback_scalar_pair_policy_v1.json"
)
OUT_ROOT = ROOT / "outputs/p30/30h-h7-v23-two-center-extension-audit-v1"
CONFIG_MIRROR = ROOT / "experiments/configs/p30_30h_h7_v23_two_center_extension_audit_summary_v1.json"


PAIR_LOCAL = "pair_local_flux_coefficient_map"
TWO_CENTER = "split_local_two_center_flux_coefficient_map"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _check(name: str, passed: bool, detail: Any) -> dict[str, Any]:
    return {"name": name, "passed": bool(passed), "detail": detail}


def main() -> int:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    CONFIG_MIRROR.parent.mkdir(parents=True, exist_ok=True)

    v22_text = _read_text(V22)
    v23_text = _read_text(V23)
    policy_payload = json.loads(POLICY.read_text(encoding="utf-8"))
    scalar_contract = (
        (policy_payload.get("policy_contract") or {}).get("scalar_pair_feedback_contract") or {}
    )

    py_compile_ok = True
    py_compile_detail: str | None = None
    try:
        py_compile.compile(str(V23), doraise=True)
    except py_compile.PyCompileError as exc:
        py_compile_ok = False
        py_compile_detail = str(exc)

    checks = [
        _check(
            "v23_py_compile_passes",
            py_compile_ok,
            py_compile_detail or "simulation-v23-cuda.py compiled successfully",
        ),
        _check(
            "v22_does_not_define_two_center_target",
            TWO_CENTER not in v22_text,
            "v22 remains free of the H7 target action string",
        ),
        _check(
            "v23_defines_pair_local_target",
            PAIR_LOCAL in v23_text,
            "existing pair-local target remains present",
        ),
        _check(
            "v23_defines_two_center_target",
            TWO_CENTER in v23_text,
            "new split-local two-center target is present in v23",
        ),
        _check(
            "v23_default_target_remains_pair_local",
            (
                "APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION = (\n"
                "    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_PAIR_LOCAL_FLUX\n"
                ")"
            )
            in v23_text,
            "default scalar-pair target action still resolves to pair-local flux",
        ),
        _check(
            "v23_allowed_actions_include_both_targets",
            (
                "APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ALLOWED_TARGET_ACTIONS" in v23_text
                and "APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_PAIR_LOCAL_FLUX"
                in v23_text
                and "APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER"
                in v23_text
            ),
            "target_action validation accepts the existing and opt-in targets",
        ),
        _check(
            "v23_parser_accepts_two_center_policy_keys",
            all(
                key in v23_text
                for key in [
                    '"two_center_sigma_px"',
                    '"two_center_half_separation_px"',
                    '"two_center_axis_source"',
                ]
            ),
            "new two-center map keys are allowed in scalar_pair_feedback_contract",
        ),
        _check(
            "v23_split_local_requires_primary_targets_fail_closed",
            "split_local_two_center_primary_targets_missing_or_invalid" in v23_text,
            "split-local target fails closed when action primary targets are absent or invalid",
        ),
        _check(
            "v23_split_local_digest_includes_map_parameters",
            all(
                token in v23_text
                for token in [
                    '"target_action": APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION',
                    '"primary_targets": primary_targets',
                    '"two_center_sigma_px": float(',
                    '"two_center_half_separation_px": float(',
                    '"two_center_axis_source":',
                ]
            ),
            "split-local coefficient-map digest includes the new geometry-defining inputs",
        ),
        _check(
            "v23_split_local_telemetry_is_target_specific",
            (
                "appendix_c_split_feedback_scalar_pair_map_class" in v23_text
                and "appendix_c_split_feedback_scalar_pair_two_center_sigma_px" in v23_text
                and "appendix_c_split_feedback_scalar_pair_two_center_half_separation_px"
                in v23_text
            ),
            "split-local scheduled rows emit target/map telemetry",
        ),
        _check(
            "base_v23_scalar_pair_policy_remains_pair_local",
            scalar_contract.get("target_action") == PAIR_LOCAL,
            {"policy_target_action": scalar_contract.get("target_action")},
        ),
        _check(
            "base_v23_scalar_pair_policy_has_no_two_center_override",
            not any(
                key in scalar_contract
                for key in [
                    "two_center_sigma_px",
                    "two_center_half_separation_px",
                    "two_center_axis_source",
                ]
            ),
            "base policy remains the old pair-local policy surface",
        ),
    ]

    passed = sum(1 for item in checks if item["passed"])
    total = len(checks)
    verdict = (
        "h7_v23_split_local_two_center_extension_static_checks_passed"
        if passed == total
        else "h7_v23_split_local_two_center_extension_static_checks_failed"
    )
    summary = {
        "step": "30H/H7",
        "status": "complete" if passed == total else "failed",
        "verdict": verdict,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "simulation_v22_path": str(V22.relative_to(ROOT)),
        "simulation_v22_sha256": _sha256(V22),
        "simulation_v23_path": str(V23.relative_to(ROOT)),
        "simulation_v23_sha256": _sha256(V23),
        "policy_path": str(POLICY.relative_to(ROOT)),
        "checks_passed": passed,
        "checks_total": total,
        "checks": checks,
        "claim_boundary": (
            "Static implementation audit only. CUDA validation of the new opt-in "
            "target_action remains the next P30 step."
        ),
    }

    summary_path = OUT_ROOT / "p30_30h_h7_v23_two_center_extension_audit_summary.json"
    manifest_path = OUT_ROOT / "p30_30h_h7_v23_two_center_extension_audit_manifest.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    CONFIG_MIRROR.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest = {
        "step": "30H/H7",
        "summary": str(summary_path.relative_to(ROOT)),
        "config_mirror": str(CONFIG_MIRROR.relative_to(ROOT)),
        "status": summary["status"],
        "verdict": verdict,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(json.dumps({"verdict": verdict, "checks_passed": passed, "checks_total": total}, indent=2))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
