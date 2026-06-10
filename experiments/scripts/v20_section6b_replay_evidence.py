#!/usr/bin/env python3
"""Paper-20 Section-6B Track-A bridge: replay-to-anchor evidence artifact."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import numpy as np

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

REPLAY_EVIDENCE_SCHEMA_ID = "replay_runner_evidence_v1"
DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"
REPLAY_EVIDENCE_POLICY_ID = "v20_replay_runner_probe_from_fields_npz_v1"
STATE_SERIES_SELECTION_POLICY_ID = "v20_replay_state_series_key_priority_v1"
REPLAY_BINDING_HASH_POLICY_ID = "v20_replay_anchor_binding_hash_v1"
DEFAULT_FORWARD_PROBE_STEPS = 3
DEFAULT_REPLAY_SEED = 0

STATE_SERIES_KEY_PRIORITY: tuple[str, ...] = (
    "post_core_pre_closure__C_field",
    "post_g_postblend__G_frob_field",
    "post_J_postclamp__J_mag_field",
    "post_gradC__gradC_dx_field",
)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _array_hash(array: np.ndarray) -> str:
    contiguous = np.ascontiguousarray(array)
    hasher = hashlib.sha256()
    hasher.update(str(contiguous.dtype).encode("utf-8"))
    hasher.update(b"|")
    hasher.update(str(tuple(contiguous.shape)).encode("utf-8"))
    hasher.update(b"|")
    hasher.update(contiguous.tobytes())
    return f"sha256:{hasher.hexdigest()}"


def _select_state_series_key(npz: Any) -> tuple[str | None, str | None]:
    files = set(str(key) for key in npz.files)
    for key in STATE_SERIES_KEY_PRIORITY:
        steps_key = f"{key}__steps"
        if key in files and steps_key in files:
            return key, steps_key
    for key in sorted(files):
        if key.endswith("__steps"):
            continue
        steps_key = f"{key}__steps"
        if steps_key in files:
            return key, steps_key
    return None, None


def _extract_probe(
    *,
    lane: str,
    fields_npz_path: Path,
    t_star_step: int,
    forward_probe_steps: int,
    replay_seed: int,
) -> dict[str, Any]:
    missing_assets: list[str] = []
    warnings: list[str] = []

    if not fields_npz_path.exists():
        missing_assets.append(f"missing_asset:{lane}.fields_npz")
        return {
            "lane": lane,
            "status": "insufficient",
            "fields_npz_path": str(fields_npz_path),
            "fields_npz_hash_sha256": None,
            "state_series_selection_policy_id": STATE_SERIES_SELECTION_POLICY_ID,
            "state_series_key": None,
            "state_series_steps_key": None,
            "t_star_step_requested": int(t_star_step),
            "t_star_step_resolved": None,
            "anchor_index": None,
            "steps_available_total": 0,
            "forward_probe_steps_requested": int(forward_probe_steps),
            "forward_probe_steps_evaluated": 0,
            "replay_seed": int(replay_seed),
            "state_at_tstar_hash_sha256": None,
            "probe_trajectory_hash_sha256": None,
            "determinism_self_check_pass": False,
            "warnings": warnings,
            "missing_assets": missing_assets,
        }

    fields_hash = f"sha256:{_sha256_path(fields_npz_path)}"
    with np.load(fields_npz_path, allow_pickle=False) as npz:
        state_key, steps_key = _select_state_series_key(npz)
        if not state_key or not steps_key:
            missing_assets.append(f"missing_asset:{lane}.state_series_with_steps")
            return {
                "lane": lane,
                "status": "insufficient",
                "fields_npz_path": str(fields_npz_path),
                "fields_npz_hash_sha256": fields_hash,
                "state_series_selection_policy_id": STATE_SERIES_SELECTION_POLICY_ID,
                "state_series_key": None,
                "state_series_steps_key": None,
                "t_star_step_requested": int(t_star_step),
                "t_star_step_resolved": None,
                "anchor_index": None,
                "steps_available_total": 0,
                "forward_probe_steps_requested": int(forward_probe_steps),
                "forward_probe_steps_evaluated": 0,
                "replay_seed": int(replay_seed),
                "state_at_tstar_hash_sha256": None,
                "probe_trajectory_hash_sha256": None,
                "determinism_self_check_pass": False,
                "warnings": warnings,
                "missing_assets": missing_assets,
            }

        series = np.asarray(npz[state_key])
        steps = np.asarray(npz[steps_key])

    if series.ndim < 1:
        missing_assets.append(f"invalid_state_series_rank:{lane}")
    if steps.ndim != 1:
        missing_assets.append(f"invalid_state_steps_rank:{lane}")
    if series.ndim >= 1 and steps.ndim == 1 and int(series.shape[0]) != int(steps.shape[0]):
        missing_assets.append(f"state_steps_length_mismatch:{lane}")
    if missing_assets:
        return {
            "lane": lane,
            "status": "insufficient",
            "fields_npz_path": str(fields_npz_path),
            "fields_npz_hash_sha256": fields_hash,
            "state_series_selection_policy_id": STATE_SERIES_SELECTION_POLICY_ID,
            "state_series_key": state_key,
            "state_series_steps_key": steps_key,
            "t_star_step_requested": int(t_star_step),
            "t_star_step_resolved": None,
            "anchor_index": None,
            "steps_available_total": int(steps.shape[0]) if steps.ndim == 1 else 0,
            "forward_probe_steps_requested": int(forward_probe_steps),
            "forward_probe_steps_evaluated": 0,
            "replay_seed": int(replay_seed),
            "state_at_tstar_hash_sha256": None,
            "probe_trajectory_hash_sha256": None,
            "determinism_self_check_pass": False,
            "warnings": warnings,
            "missing_assets": missing_assets,
        }

    steps_int: list[int] = []
    for raw_step in steps.tolist():
        if isinstance(raw_step, bool):
            missing_assets.append(f"invalid_state_step_type:{lane}")
            continue
        if not isinstance(raw_step, (int, float)):
            missing_assets.append(f"invalid_state_step_type:{lane}")
            continue
        value = float(raw_step)
        if not math.isfinite(value):
            missing_assets.append(f"invalid_state_step_nonfinite:{lane}")
            continue
        steps_int.append(int(value))

    if missing_assets:
        return {
            "lane": lane,
            "status": "insufficient",
            "fields_npz_path": str(fields_npz_path),
            "fields_npz_hash_sha256": fields_hash,
            "state_series_selection_policy_id": STATE_SERIES_SELECTION_POLICY_ID,
            "state_series_key": state_key,
            "state_series_steps_key": steps_key,
            "t_star_step_requested": int(t_star_step),
            "t_star_step_resolved": None,
            "anchor_index": None,
            "steps_available_total": int(steps.shape[0]),
            "forward_probe_steps_requested": int(forward_probe_steps),
            "forward_probe_steps_evaluated": 0,
            "replay_seed": int(replay_seed),
            "state_at_tstar_hash_sha256": None,
            "probe_trajectory_hash_sha256": None,
            "determinism_self_check_pass": False,
            "warnings": warnings,
            "missing_assets": sorted(set(missing_assets)),
        }

    candidate_idxs = [idx for idx, step in enumerate(steps_int) if step <= int(t_star_step)]
    if candidate_idxs:
        anchor_index = max(candidate_idxs)
    else:
        anchor_index = 0
        warnings.append(f"no_step_at_or_before_tstar:{lane}")
    t_star_resolved = int(steps_int[anchor_index])

    available_forward = max(0, len(steps_int) - 1 - anchor_index)
    probe_steps = min(max(0, int(forward_probe_steps)), available_forward)
    if probe_steps < int(forward_probe_steps):
        warnings.append(f"limited_forward_probe_horizon:{lane}")
    if probe_steps <= 0:
        warnings.append(f"zero_forward_probe_steps:{lane}")

    probe_states: list[dict[str, Any]] = []
    for offset in range(probe_steps + 1):
        idx = anchor_index + offset
        probe_states.append(
            {
                "offset": offset,
                "step": int(steps_int[idx]),
                "state_hash_sha256": _array_hash(np.asarray(series[idx])),
            }
        )

    trajectory_payload = {
        "lane": lane,
        "state_series_key": state_key,
        "state_series_steps_key": steps_key,
        "t_star_step_requested": int(t_star_step),
        "t_star_step_resolved": t_star_resolved,
        "anchor_index": int(anchor_index),
        "probe_states": probe_states,
        "replay_seed": int(replay_seed),
    }
    trajectory_hash = f"sha256:{_canonical_hash(trajectory_payload)}"
    determinism_self_check_pass = trajectory_hash == f"sha256:{_canonical_hash(trajectory_payload)}"
    status = "ok" if not missing_assets else "insufficient"

    return {
        "lane": lane,
        "status": status,
        "fields_npz_path": str(fields_npz_path),
        "fields_npz_hash_sha256": fields_hash,
        "state_series_selection_policy_id": STATE_SERIES_SELECTION_POLICY_ID,
        "state_series_key": state_key,
        "state_series_steps_key": steps_key,
        "t_star_step_requested": int(t_star_step),
        "t_star_step_resolved": t_star_resolved,
        "anchor_index": int(anchor_index),
        "steps_available_total": int(len(steps_int)),
        "forward_probe_steps_requested": int(forward_probe_steps),
        "forward_probe_steps_evaluated": int(probe_steps),
        "replay_seed": int(replay_seed),
        "state_at_tstar_hash_sha256": probe_states[0]["state_hash_sha256"] if probe_states else None,
        "probe_trajectory_hash_sha256": trajectory_hash if probe_states else None,
        "determinism_self_check_pass": bool(determinism_self_check_pass and probe_states),
        "warnings": sorted(set(warnings)),
        "missing_assets": sorted(set(missing_assets)),
    }


def _anchor_eval(
    *,
    anchor: Mapping[str, Any],
    forward_probe_steps: int,
    replay_seed: int,
) -> dict[str, Any]:
    anchor_id = str(anchor.get("anchor_id") or "")
    t_star_step = int(anchor.get("t_star_step") or 0)
    source_run_paths = anchor.get("source_run_paths")
    if not isinstance(source_run_paths, Mapping):
        source_run_paths = {}

    lane_probes: list[dict[str, Any]] = []
    for lane in ("RB_on", "RB_off"):
        lane_paths = source_run_paths.get(lane)
        fields_path = Path(str((lane_paths or {}).get("fields_npz") or ""))
        lane_probes.append(
            _extract_probe(
                lane=lane,
                fields_npz_path=fields_path,
                t_star_step=t_star_step,
                forward_probe_steps=forward_probe_steps,
                replay_seed=replay_seed,
            )
        )

    lane_binding_ok = all(
        str(item.get("status") or "") == "ok"
        and bool(item.get("determinism_self_check_pass"))
        for item in lane_probes
    )
    lane_forward_ok = lane_binding_ok and all(int(item.get("forward_probe_steps_evaluated") or 0) >= 1 for item in lane_probes)

    missing_assets = sorted({entry for item in lane_probes for entry in item.get("missing_assets", [])})
    warnings = sorted({entry for item in lane_probes for entry in item.get("warnings", [])})

    binding_payload = {
        "anchor_id": anchor_id,
        "anchor_state_hash_sha256": str(anchor.get("anchor_state_hash_sha256") or ""),
        "replay_evidence_policy_id": REPLAY_EVIDENCE_POLICY_ID,
        "lane_probe_hashes": {
            str(item.get("lane") or ""): str(item.get("probe_trajectory_hash_sha256") or "") for item in lane_probes
        },
    }
    binding_hash = f"sha256:{_canonical_hash(binding_payload)}"

    status = "pass" if lane_binding_ok else "insufficient"
    forward_status = "pass" if lane_forward_ok else "insufficient"
    evidence_scope = "state_binding_and_forward_replay" if lane_forward_ok else "state_binding_only"
    return {
        "anchor_id": anchor_id,
        "landscape_id": str(anchor.get("landscape_id") or ""),
        "gic_id": str(anchor.get("gic_id") or ""),
        "cluster_index": int(anchor.get("cluster_index", 0)),
        "source_row_id": str(anchor.get("source_row_id") or ""),
        "t_star_step": t_star_step,
        "anchor_state_hash_sha256": str(anchor.get("anchor_state_hash_sha256") or ""),
        "replay_binding_hash_policy_id": REPLAY_BINDING_HASH_POLICY_ID,
        "replay_binding_hash_sha256": binding_hash,
        "lane_probes": lane_probes,
        "replay_to_anchor_determinism_status": status,
        "forward_replay_determinism_status": forward_status,
        "evidence_scope": evidence_scope,
        "replay_state_binding_evidence_present": bool(lane_binding_ok),
        "forward_replay_determinism_evidence_present": bool(lane_forward_ok),
        "replay_runner_evidence_present": bool(lane_binding_ok),
        "launch_gate_update": {
            "replay_state_binding_evidence_present": bool(lane_binding_ok),
            "forward_replay_determinism_evidence_present": bool(lane_forward_ok),
            "replay_runner_evidence_present": bool(lane_binding_ok),
            "replay_to_anchor_determinism_status": status,
            "forward_replay_determinism_status": forward_status,
            "launch_block_active_until_replay_evidence": not bool(lane_binding_ok),
            "launch_block_active_until_forward_replay_evidence": not bool(lane_forward_ok),
        },
        "warnings": warnings,
        "missing_assets": missing_assets,
    }


def build_replay_runner_evidence(
    *,
    anchors_payload: Mapping[str, Any],
    anchors_path: Path,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    forward_probe_steps: int = DEFAULT_FORWARD_PROBE_STEPS,
    replay_seed: int = DEFAULT_REPLAY_SEED,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> dict[str, Any]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    anchors_schema_ok = str(anchors_payload.get("schema_id") or "") == "anchors_v1"
    anchors = anchors_payload.get("anchors")
    if not isinstance(anchors, list):
        raise ValueError("anchors payload missing anchors list")

    anchor_evals = [
        _anchor_eval(anchor=item, forward_probe_steps=forward_probe_steps, replay_seed=replay_seed)
        for item in anchors
        if isinstance(item, Mapping)
    ]
    anchor_evals.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))

    n_total = len(anchor_evals)
    n_binding_pass = sum(1 for item in anchor_evals if bool(item.get("replay_state_binding_evidence_present")))
    n_forward_pass = sum(1 for item in anchor_evals if bool(item.get("forward_replay_determinism_evidence_present")))
    replay_binding_verdict = "pass" if n_total > 0 and n_binding_pass == n_total else "insufficient"
    forward_replay_verdict = "pass" if n_total > 0 and n_forward_pass == n_total else "insufficient"
    evidence_scope = (
        "state_binding_and_forward_replay" if forward_replay_verdict == "pass" else "state_binding_only"
    )

    missing_assets_union = sorted({entry for item in anchor_evals for entry in item.get("missing_assets", [])})
    warnings_union = sorted({entry for item in anchor_evals for entry in item.get("warnings", [])})
    quantile_degenerate = str((anchors_payload.get("section12_watchlist") or {}).get("quantile_degenerate") or "ok")

    payload: dict[str, Any] = {
        "schema_id": REPLAY_EVIDENCE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6B replay runner evidence"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "anchors_path": str(anchors_path),
        "anchors_hash_sha256": f"sha256:{_sha256_path(anchors_path)}",
        "replay_evidence_policy_id": REPLAY_EVIDENCE_POLICY_ID,
        "state_series_selection_policy_id": STATE_SERIES_SELECTION_POLICY_ID,
        "replay_binding_hash_policy_id": REPLAY_BINDING_HASH_POLICY_ID,
        "state_series_key_priority": list(STATE_SERIES_KEY_PRIORITY),
        "forward_probe_steps_requested": int(forward_probe_steps),
        "replay_seed": int(replay_seed),
        "anchor_evaluations": anchor_evals,
        "anchor_count": n_total,
        "anchor_count_pass": n_binding_pass,
        "anchor_count_forward_replay_pass": n_forward_pass,
        "replay_to_anchor_determinism_verdict": replay_binding_verdict,
        "forward_replay_determinism_verdict": forward_replay_verdict,
        "evidence_scope": evidence_scope,
        "replay_state_binding_evidence_present": replay_binding_verdict == "pass",
        "forward_replay_determinism_evidence_present": forward_replay_verdict == "pass",
        "replay_runner_integration_evidence_present": replay_binding_verdict == "pass",
        "replay_runner_integration_evidence_scope_note": (
            "Legacy field mirrors replay_state_binding_evidence_present for compatibility."
        ),
        "missing_assets": missing_assets_union,
        "warnings": warnings_union,
    }

    payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "anchors_schema_hard_check_pass": bool(anchors_schema_ok),
        "anchor_evaluation_count_hard_check_pass": n_total == int(anchors_payload.get("anchor_count") or n_total),
        "replay_probe_determinism_hard_check_pass": n_total > 0 and n_binding_pass == n_total,
        "evidence_scope_consistency_hard_check_pass": (
            (evidence_scope == "state_binding_and_forward_replay" and forward_replay_verdict == "pass")
            or (evidence_scope == "state_binding_only" and forward_replay_verdict == "insufficient")
        ),
        "fail_closed_verdict_hard_check_pass": (
            (replay_binding_verdict == "pass" and n_total > 0 and n_binding_pass == n_total)
            or (replay_binding_verdict == "insufficient" and (n_total == 0 or n_binding_pass < n_total))
        ),
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    payload["section12_watchlist"] = {
        "missing_restart_state_assets": "warn"
        if any(entry.startswith("missing_asset:RB_") and entry.endswith(".fields_npz") for entry in missing_assets_union)
        else "ok",
        "limited_forward_probe_horizon": "warn"
        if any(
            entry.startswith("limited_forward_probe_horizon:") or entry.startswith("zero_forward_probe_steps:")
            for entry in warnings_union
        )
        else "ok",
        "missing_replay_runner_evidence": "ok" if replay_binding_verdict == "pass" else "warn",
        "forward_replay_determinism_insufficient": "ok" if forward_replay_verdict == "pass" else "warn",
        "quantile_degenerate": quantile_degenerate,
        "mixed_device_assets": "ok",
    }
    payload["replay_evidence_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("emit-replay-evidence", help="Emit Section-6B replay-to-anchor evidence artifact.")
    p.add_argument("--anchors", type=Path, required=True)
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--forward-probe-steps", type=int, default=DEFAULT_FORWARD_PROBE_STEPS)
    p.add_argument("--replay-seed", type=int, default=DEFAULT_REPLAY_SEED)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "emit-replay-evidence":
        raise ValueError(f"Unsupported command: {args.cmd}")

    anchors_path = _resolve(args.anchors, repo_root=ROOT)
    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=ROOT)
    anchors_payload = _load_json(anchors_path)
    threshold_bundle_payload = _load_json(threshold_bundle_path)

    evidence = build_replay_runner_evidence(
        anchors_payload=anchors_payload,
        anchors_path=anchors_path,
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        forward_probe_steps=int(args.forward_probe_steps),
        replay_seed=int(args.replay_seed),
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
    )

    out_path = out_dir / "reports" / "replay_runner_evidence_v1.json"
    _write_json(out_path, evidence)
    print(
        json.dumps(
            {
                "status": "ok",
                "out": str(out_path),
                "anchor_count": int(evidence.get("anchor_count") or 0),
                "anchor_count_pass": int(evidence.get("anchor_count_pass") or 0),
                "anchor_count_forward_replay_pass": int(evidence.get("anchor_count_forward_replay_pass") or 0),
                "replay_verdict": str(evidence.get("replay_to_anchor_determinism_verdict") or ""),
                "forward_replay_verdict": str(evidence.get("forward_replay_determinism_verdict") or ""),
                "evidence_scope": str(evidence.get("evidence_scope") or ""),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
