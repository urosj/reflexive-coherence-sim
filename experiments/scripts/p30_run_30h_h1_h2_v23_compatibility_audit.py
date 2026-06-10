#!/usr/bin/env python3
"""P30 30H H1-H2: v23 scalar-pair feedback compatibility audit."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402


SIM_V22 = ROOT / "simulations/active/simulation-v22-cuda.py"
SIM_V23 = ROOT / "simulations/active/simulation-v23-cuda.py"
OLD_FEEDBACK_POLICY = (
    ROOT / "experiments/policies/v22/appendix_c_split/"
    "p22_appendix_c_split_feedback_execution_policy_v1.json"
)
NEW_SCALAR_PAIR_POLICY = (
    ROOT / "experiments/policies/v23/appendix_c_split/"
    "p23_appendix_c_split_feedback_scalar_pair_policy_v1.json"
)
OUT_ROOT = ROOT / "outputs/p30/30h-h1-h2-v23-compatibility-audit-v1"
SUMMARY_CONFIG = (
    ROOT / "experiments/configs/p30_30h_h1_h2_v23_compatibility_audit_summary_v1.json"
)


INTRO = """\
30H H1-H2 is an implementation-boundary and compatibility audit, not a CUDA
experiment.

H1 freezes the current boundary: v22 remains the reference implementation for
Step 49ZD's mechanism audit, while v23 becomes the explicit extension surface.
No P30 result claim is changed by this step.

H2 adds the v23 policy surface for scalar-pair feedback. The compatibility
contract is:

  masked_flux_coefficients_v1 remains the default and old policies remain valid.
  scalar_pair_feedback_v1 is explicit opt-in only.
  scalar_pair_feedback_v1 must use its own branch, not fall back to the old
  hashed coefficient-map feedback.

This audit checks those source and policy properties statically and writes a
small provenance artifact for the 30H handoff.
"""


CLASSES = [
    {
        "class_id": "p30_30h_h1_boundary_freeze_recorded",
        "definition": "v22 is treated as frozen reference; v23 is the only scalar-pair extension surface.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H1",
    },
    {
        "class_id": "p30_30h_h2_old_mode_schema_compatible",
        "definition": "Existing v22 feedback policy remains a no-scalar-pair masked_flux_coefficients_v1 policy.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H2",
    },
    {
        "class_id": "p30_30h_h2_scalar_pair_policy_surface_present",
        "definition": "v23 declares an explicit scalar_pair_feedback_v1 policy surface without changing the old default.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H2",
    },
    {
        "class_id": "p30_30h_h2_scalar_pair_runtime_branch_isolated",
        "definition": "The new scalar-pair mode cannot silently use the old hashed coefficient-map path.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H2",
    },
]


SOURCE_PATTERNS = {
    "v23_legacy_mode_constant": "APPENDIX_C_SPLIT_FEEDBACK_MODE_LEGACY = \"masked_flux_coefficients_v1\"",
    "v23_scalar_pair_mode_constant": "APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR = \"scalar_pair_feedback_v1\"",
    "v23_legacy_default": "APPENDIX_C_SPLIT_FEEDBACK_MODE = APPENDIX_C_SPLIT_FEEDBACK_MODE_LEGACY",
    "v23_scalar_pair_contract_parse": "scalar_pair_feedback_contract = contract.get(\"scalar_pair_feedback_contract\")",
    "v23_unknown_scalar_pair_keys_guard": "Unknown scalar_pair_feedback_contract keys",
    "v23_scalar_map_builder_present": "def _build_scalar_pair_feedback_maps(",
    "v23_legacy_latch_branch": "APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_LEGACY",
    "v23_scalar_latch_branch": "APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR",
    "v23_old_map_builder_retained": "def _build_split_feedback_maps(",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 30H H1-H2 v23 compatibility audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--sim-v22", type=Path, default=SIM_V22)
    parser.add_argument("--sim-v23", type=Path, default=SIM_V23)
    parser.add_argument("--old-feedback-policy", type=Path, default=OLD_FEEDBACK_POLICY)
    parser.add_argument("--new-scalar-pair-policy", type=Path, default=NEW_SCALAR_PAIR_POLICY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_30h_h1_h2_v23_compatibility_audit")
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


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _sha256(path: Path | str) -> str:
    return hashlib.sha256(_repo(path).read_bytes()).hexdigest()


def _write_json(path: Path | str, payload: Any) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path | str, text: str) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _pattern_hits(path: Path, patterns: dict[str, str]) -> dict[str, Any]:
    lines = path.read_text(encoding="utf-8").splitlines()
    out: dict[str, Any] = {}
    for key, pattern in patterns.items():
        hits = [
            {"line": idx, "text": line.strip()[:220]}
            for idx, line in enumerate(lines, start=1)
            if pattern in line
        ]
        out[key] = {
            "pattern": pattern,
            "present": bool(hits),
            "hits": hits[:6],
            "hit_count": len(hits),
        }
    return out


def _policy_mode(policy: dict[str, Any]) -> str:
    return str(
        (((policy.get("policy_contract") or {}).get("feedback_mode_contract") or {}).get("selected_mode"))
        or ""
    )


def _policy_allowed_modes(policy: dict[str, Any]) -> list[str]:
    return [
        str(x)
        for x in (
            ((policy.get("policy_contract") or {}).get("feedback_mode_contract") or {}).get(
                "allowed_modes"
            )
            or []
        )
    ]


def _scalar_pair_contract(policy: dict[str, Any]) -> dict[str, Any]:
    contract = (policy.get("policy_contract") or {}).get("scalar_pair_feedback_contract") or {}
    return dict(contract) if isinstance(contract, dict) else {}


def _compatibility_fixture() -> dict[str, Any]:
    return {
        "fixture_id": "p30_30h_h1_h2_old_mode_49y_style_compatibility_fixture_v1",
        "runtime": "simulations/active/simulation-v23-cuda.py",
        "same_as_existing_49y_except_runtime": True,
        "feedback_policy_id": "p22_appendix_c_split_feedback_execution_policy_v1",
        "feedback_policy_path": (
            "experiments/policies/v22/appendix_c_split/"
            "p22_appendix_c_split_feedback_execution_policy_v1.json"
        ),
        "expected_feedback_mode": "masked_flux_coefficients_v1",
        "expected_result_contract": (
            "schema-compatible old-mode path; no scalar_pair_feedback_contract required"
        ),
        "not_run_in_h1_h2": (
            "H1-H2 is static compatibility/policy-surface validation. CUDA old-mode "
            "dry run belongs to H5."
        ),
    }


def main() -> None:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    sim_v22 = _repo(args.sim_v22)
    sim_v23 = _repo(args.sim_v23)
    old_policy_path = _repo(args.old_feedback_policy)
    new_policy_path = _repo(args.new_scalar_pair_policy)

    v22_text = sim_v22.read_text(encoding="utf-8")
    v23_text = sim_v23.read_text(encoding="utf-8")
    old_policy = _load_json(old_policy_path)
    new_policy = _load_json(new_policy_path)

    source_evidence = _pattern_hits(sim_v23, SOURCE_PATTERNS)
    old_contract = _scalar_pair_contract(old_policy)
    new_contract = _scalar_pair_contract(new_policy)

    checks = {
        "v22_has_no_scalar_pair_feedback_mode": "scalar_pair_feedback_v1" not in v22_text,
        "v23_has_scalar_pair_feedback_mode": "scalar_pair_feedback_v1" in v23_text,
        "v23_retains_legacy_map_builder": bool(source_evidence["v23_old_map_builder_retained"]["present"]),
        "v23_legacy_default_retained": bool(source_evidence["v23_legacy_default"]["present"]),
        "v23_scalar_contract_parse_present": bool(
            source_evidence["v23_scalar_pair_contract_parse"]["present"]
        ),
        "v23_unknown_scalar_keys_guard_present": bool(
            source_evidence["v23_unknown_scalar_pair_keys_guard"]["present"]
        ),
        "v23_scalar_map_builder_present": bool(
            source_evidence["v23_scalar_map_builder_present"]["present"]
        ),
        "v23_latch_has_legacy_branch": bool(source_evidence["v23_legacy_latch_branch"]["present"]),
        "v23_latch_has_scalar_pair_branch": bool(source_evidence["v23_scalar_latch_branch"]["present"]),
        "old_policy_mode_is_legacy": _policy_mode(old_policy) == "masked_flux_coefficients_v1",
        "old_policy_has_no_scalar_pair_contract": old_contract == {},
        "new_policy_mode_is_scalar_pair": _policy_mode(new_policy) == "scalar_pair_feedback_v1",
        "new_policy_allows_scalar_pair_only": _policy_allowed_modes(new_policy)
        == ["scalar_pair_feedback_v1"],
        "new_policy_scalar_pair_enabled": bool(new_contract.get("enabled")) is True,
        "new_policy_target_action_is_pair_local_flux": new_contract.get("target_action")
        == "pair_local_flux_coefficient_map",
    }
    all_checks_pass = all(checks.values())

    summary = {
        "step_id": "30H-H1-H2",
        "phase_status": "h1_h2_complete" if all_checks_pass else "h1_h2_incomplete",
        "promotion_status": "non_promoting_implementation_surface_audit",
        "intro": INTRO,
        "classification_ladder": CLASSES,
        "files": {
            "sim_v22": _rel(sim_v22),
            "sim_v23": _rel(sim_v23),
            "old_feedback_policy": _rel(old_policy_path),
            "new_scalar_pair_policy": _rel(new_policy_path),
        },
        "sha256": {
            "sim_v22": _sha256(sim_v22),
            "sim_v23": _sha256(sim_v23),
            "old_feedback_policy": _sha256(old_policy_path),
            "new_scalar_pair_policy": _sha256(new_policy_path),
        },
        "policy_modes": {
            "old_feedback_policy": {
                "selected_mode": _policy_mode(old_policy),
                "allowed_modes": _policy_allowed_modes(old_policy),
                "scalar_pair_contract_present": bool(old_contract),
            },
            "new_scalar_pair_policy": {
                "selected_mode": _policy_mode(new_policy),
                "allowed_modes": _policy_allowed_modes(new_policy),
                "scalar_pair_contract": new_contract,
            },
        },
        "compatibility_fixture": _compatibility_fixture(),
        "checks": checks,
        "source_evidence": source_evidence,
        "interpretation": {
            "h1": (
                "v22 remains the reference implementation for the Step 49ZD boundary. "
                "The scalar-pair extension is isolated to v23."
            ),
            "h2": (
                "v23 now has an explicit scalar_pair_feedback_v1 policy surface while "
                "preserving masked_flux_coefficients_v1 as the default. The new mode "
                "is isolated from the legacy hashed coefficient-map path."
            ),
            "claim_ceiling": (
                "This validates compatibility scaffolding only. It does not claim a "
                "new geometry-changing scalar-pair feedback result."
            ),
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    fixture_path = out_root / f"{args.artifact_stem}_compatibility_fixture.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_json(ladder_path, CLASSES)
    _write_json(fixture_path, _compatibility_fixture())
    _write_json(args.summary_config, summary)

    report_lines = [
        "# P30 30H H1-H2 v23 Compatibility Audit",
        "",
        f"Status: {summary['phase_status']}",
        "",
        INTRO.strip(),
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        mark = "PASS" if value else "FAIL"
        report_lines.append(f"- {mark}: `{key}`")
    report_lines.extend(
        [
            "",
            "## Interpretation",
            "",
            summary["interpretation"]["h1"],
            "",
            summary["interpretation"]["h2"],
            "",
            summary["interpretation"]["claim_ceiling"],
            "",
        ]
    )
    _write_text(report_path, "\n".join(report_lines))

    print(json.dumps({"phase_status": summary["phase_status"], "summary": _rel(summary_path)}, indent=2))


if __name__ == "__main__":
    main()
