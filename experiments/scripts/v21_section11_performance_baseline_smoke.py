#!/usr/bin/env python3
"""Paper-21 Section-11 benchmark-specific performance baseline smoke."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import v21_guardrails as guardrails

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section11_performance_baseline_smoke_v1"
POLICY_ID = "v21_section11_performance_baseline_smoke_v1"
DEFAULT_POLICY_PATH = (
    "experiments/policies/v21/performance/v21_performance_baseline_smoke_policy_v1.json"
)

WALL_SECONDS_RE = re.compile(r"wall_seconds=(?P<wall>[0-9eE+\-.]+)")
DEVICE_RE = re.compile(r"^Using device:\s*(?P<device>\S+)\s*$", re.MULTILINE)
HEADLESS_STEPS_RE = re.compile(r"\[HEADLESS DONE\]\s*steps=(?P<steps>\d+)\b")
INIT_FIELD_RE = re.compile(r"\[INIT\]\s+source=\S+\s+path=(?P<path>\S+)\s+key=\S+")
KNOB_ECHO_RE = re.compile(r"^\[P18_KNOB_ECHO\]\s*(?P<payload>\{.*\})$", re.MULTILINE)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _parse_run_log(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    wall_matches = list(WALL_SECONDS_RE.finditer(text))
    wall_seconds = float(wall_matches[-1].group("wall")) if wall_matches else None

    device_match = DEVICE_RE.search(text)
    device = str(device_match.group("device")) if device_match else None

    steps_match = HEADLESS_STEPS_RE.search(text)
    steps = int(steps_match.group("steps")) if steps_match else None

    init_match = INIT_FIELD_RE.search(text)
    init_field_path = str(init_match.group("path")) if init_match else None

    knobs_payload: dict[str, Any] | None = None
    applied_knobs: dict[str, Any] | None = None
    knob_match = KNOB_ECHO_RE.search(text)
    if knob_match:
        try:
            knobs_payload_raw = json.loads(knob_match.group("payload"))
            if isinstance(knobs_payload_raw, dict):
                knobs_payload = knobs_payload_raw
                applied_raw = knobs_payload_raw.get("applied_knobs")
                if isinstance(applied_raw, dict):
                    applied_knobs = applied_raw
        except json.JSONDecodeError:
            knobs_payload = None
            applied_knobs = None

    return {
        "run_log_path": str(path),
        "wall_seconds": wall_seconds,
        "device": device,
        "steps": steps,
        "init_field_path": init_field_path,
        "knobs_payload_present": knobs_payload is not None,
        "applied_knobs_present": applied_knobs is not None,
        "applied_knobs": applied_knobs or {},
    }


def _load_command_text(path: Path | None) -> str | None:
    if path is None:
        return None
    return path.read_text(encoding="utf-8")


def _coerce_ratio(value: Any) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"max_regression_ratio must be numeric, observed={value!r}")
    ratio = float(value)
    if ratio < 1.0:
        raise ValueError(f"max_regression_ratio must be >= 1.0, observed={ratio}")
    return ratio


def _benchmark_config(policy_payload: Mapping[str, Any], benchmark_id: str) -> dict[str, Any]:
    if str(policy_payload.get("schema_id") or "") != "v21_performance_baseline_smoke_policy_v1":
        raise ValueError("Performance policy schema_id mismatch.")
    benches = policy_payload.get("benchmarks")
    if not isinstance(benches, Mapping):
        raise ValueError("Performance policy benchmarks must be an object.")
    cfg = benches.get(benchmark_id)
    if not isinstance(cfg, Mapping):
        raise ValueError(f"Unknown benchmark_id: {benchmark_id}")
    return dict(cfg)


def _signature_projection(
    *,
    run_sample: Mapping[str, Any],
    command_text: str | None,
    benchmark_cfg: Mapping[str, Any],
) -> dict[str, Any]:
    required_device = str(benchmark_cfg.get("required_device") or "")
    required_steps_raw = benchmark_cfg.get("required_steps")
    required_init_suffix = str(benchmark_cfg.get("required_init_field_suffix") or "")
    required_knobs_raw = benchmark_cfg.get("required_knob_values") or {}
    required_command_tokens_raw = benchmark_cfg.get("required_command_tokens") or []
    if not isinstance(required_knobs_raw, Mapping):
        raise ValueError("required_knob_values must be an object when present.")
    if not isinstance(required_command_tokens_raw, list):
        raise ValueError("required_command_tokens must be a list when present.")
    required_knobs = dict(required_knobs_raw)
    required_command_tokens = [str(token) for token in required_command_tokens_raw]

    observed_device = str(run_sample.get("device") or "")
    observed_steps = run_sample.get("steps")
    observed_init = str(run_sample.get("init_field_path") or "")
    applied_knobs = run_sample.get("applied_knobs") or {}
    if not isinstance(applied_knobs, Mapping):
        applied_knobs = {}

    device_ok = bool(required_device and observed_device.lower() == required_device.lower())
    steps_ok = isinstance(observed_steps, int) and not isinstance(observed_steps, bool) and int(observed_steps) == int(
        required_steps_raw
    )
    init_ok = bool(required_init_suffix and observed_init.endswith(required_init_suffix))

    knob_rows: list[dict[str, Any]] = []
    knob_ok = True
    for key in sorted(required_knobs.keys()):
        expected = required_knobs[key]
        observed = applied_knobs.get(key)
        match = observed == expected
        if not match:
            knob_ok = False
        knob_rows.append(
            {
                "key": str(key),
                "expected": expected,
                "observed": observed,
                "match": bool(match),
            }
        )

    command_rows: list[dict[str, Any]] = []
    command_tokens_ok = True
    if required_command_tokens:
        if not isinstance(command_text, str) or not command_text.strip():
            command_tokens_ok = False
            for token in required_command_tokens:
                command_rows.append({"token": token, "present": False})
        else:
            for token in required_command_tokens:
                present = token in command_text
                if not present:
                    command_tokens_ok = False
                command_rows.append({"token": token, "present": bool(present)})

    checks = {
        "device_match_hard_check_pass": device_ok,
        "steps_match_hard_check_pass": steps_ok,
        "init_field_suffix_match_hard_check_pass": init_ok,
        "required_knob_values_match_hard_check_pass": knob_ok,
        "required_command_tokens_match_hard_check_pass": command_tokens_ok,
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    return {
        "required": {
            "required_device": required_device,
            "required_steps": int(required_steps_raw),
            "required_init_field_suffix": required_init_suffix,
            "required_knob_values": required_knobs,
            "required_command_tokens": required_command_tokens,
        },
        "observed": {
            "device": observed_device,
            "steps": observed_steps,
            "init_field_path": observed_init,
            "applied_knobs": dict(applied_knobs),
        },
        "knob_match_rows": knob_rows,
        "command_token_rows": command_rows,
        "checks": checks,
    }


def build_report(
    *,
    baseline_run_log: Path,
    measured_run_log: Path,
    baseline_command_path: Path | None,
    measured_command_path: Path | None,
    policy_payload: Mapping[str, Any],
    benchmark_id: str,
) -> dict[str, Any]:
    benchmark_cfg = _benchmark_config(policy_payload, benchmark_id)
    max_regression_ratio = _coerce_ratio(benchmark_cfg.get("max_regression_ratio"))

    baseline = _parse_run_log(baseline_run_log)
    measured = _parse_run_log(measured_run_log)
    baseline_command = _load_command_text(baseline_command_path)
    measured_command = _load_command_text(measured_command_path)
    baseline_sig = _signature_projection(
        run_sample=baseline,
        command_text=baseline_command,
        benchmark_cfg=benchmark_cfg,
    )
    measured_sig = _signature_projection(
        run_sample=measured,
        command_text=measured_command,
        benchmark_cfg=benchmark_cfg,
    )

    baseline_parse_ok = baseline.get("wall_seconds") is not None
    measured_parse_ok = measured.get("wall_seconds") is not None
    wall_positive_ok = (
        baseline_parse_ok
        and measured_parse_ok
        and float(baseline["wall_seconds"]) > 0.0
        and float(measured["wall_seconds"]) > 0.0
    )

    regression_ok = False
    regression_error: str | None = None
    regression_ratio: float | None = None
    if wall_positive_ok:
        baseline_seconds = float(baseline["wall_seconds"])
        measured_seconds = float(measured["wall_seconds"])
        regression_ratio = measured_seconds / baseline_seconds
        try:
            guardrails.assert_performance_baseline(
                measured_seconds=measured_seconds,
                baseline_seconds=baseline_seconds,
                max_regression_ratio=max_regression_ratio,
            )
            regression_ok = True
        except ValueError as exc:
            regression_error = str(exc)
            regression_ok = False

    hard_checks = {
        "baseline_run_log_parsed_hard_check_pass": bool(baseline_parse_ok),
        "measured_run_log_parsed_hard_check_pass": bool(measured_parse_ok),
        "baseline_signature_match_policy_hard_check_pass": bool((baseline_sig["checks"] or {}).get("all_pass")),
        "measured_signature_match_policy_hard_check_pass": bool((measured_sig["checks"] or {}).get("all_pass")),
        "wall_seconds_positive_hard_check_pass": bool(wall_positive_ok),
        "regression_within_tolerance_hard_check_pass": bool(regression_ok),
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "non_promotion": True,
            "section": "section11_nicetoadd_performance_baseline_smoke",
        },
        "inputs": {
            "benchmark_id": benchmark_id,
            "baseline_run_log": str(baseline_run_log),
            "measured_run_log": str(measured_run_log),
            "baseline_command_path": str(baseline_command_path) if baseline_command_path is not None else None,
            "measured_command_path": str(measured_command_path) if measured_command_path is not None else None,
            "policy_schema_id": str(policy_payload.get("schema_id") or ""),
            "policy_id": str(policy_payload.get("policy_id") or ""),
        },
        "benchmark_contract": {
            "max_regression_ratio": max_regression_ratio,
            "note": "Benchmark-specific tolerated envelope; no global slowdown threshold.",
        },
        "baseline_sample": baseline,
        "measured_sample": measured,
        "baseline_signature": baseline_sig,
        "measured_signature": measured_sig,
        "comparison": {
            "baseline_wall_seconds": baseline.get("wall_seconds"),
            "measured_wall_seconds": measured.get("wall_seconds"),
            "regression_ratio_measured_over_baseline": regression_ratio,
            "max_regression_ratio": max_regression_ratio,
            "regression_error": regression_error,
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    comp = payload.get("comparison") or {}
    baseline = payload.get("baseline_sample") or {}
    measured = payload.get("measured_sample") or {}
    lines = [
        "# Paper-21 Section-11 Performance Baseline Smoke",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- benchmark_id: `{((payload.get('inputs') or {}).get('benchmark_id'))}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Comparison",
        f"- baseline_wall_seconds: `{comp.get('baseline_wall_seconds')}`",
        f"- measured_wall_seconds: `{comp.get('measured_wall_seconds')}`",
        f"- regression_ratio_measured_over_baseline: `{comp.get('regression_ratio_measured_over_baseline')}`",
        f"- max_regression_ratio: `{comp.get('max_regression_ratio')}`",
        "",
        "## Signature",
        f"- baseline_device: `{baseline.get('device')}`",
        f"- measured_device: `{measured.get('device')}`",
        f"- baseline_steps: `{baseline.get('steps')}`",
        f"- measured_steps: `{measured.get('steps')}`",
        "",
        "## Hard Checks",
    ]
    if isinstance(hard, Mapping):
        for key in sorted(hard.keys()):
            lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Performance smoke is benchmark-specific explore-lane health evidence only; no phenomenology promotion.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--policy", type=Path, default=Path(DEFAULT_POLICY_PATH))
    parser.add_argument("--benchmark-id", type=str, required=True)
    parser.add_argument("--baseline-run-log", type=Path, required=True)
    parser.add_argument("--measured-run-log", type=Path, required=True)
    parser.add_argument("--baseline-command", type=Path, default=None)
    parser.add_argument("--measured-command", type=Path, default=None)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    policy_path = _resolve(args.policy, repo_root=repo_root)
    baseline_log = _resolve(args.baseline_run_log, repo_root=repo_root)
    measured_log = _resolve(args.measured_run_log, repo_root=repo_root)
    baseline_command = (
        _resolve(args.baseline_command, repo_root=repo_root) if args.baseline_command is not None else None
    )
    measured_command = (
        _resolve(args.measured_command, repo_root=repo_root) if args.measured_command is not None else None
    )
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    payload = build_report(
        baseline_run_log=baseline_log,
        measured_run_log=measured_log,
        baseline_command_path=baseline_command,
        measured_command_path=measured_command,
        policy_payload=_load_json(policy_path),
        benchmark_id=str(args.benchmark_id),
    )
    out_json = out_dir / "reports" / f"{SCHEMA_ID}.json"
    out_md = out_dir / "reports" / f"{SCHEMA_ID}.md"
    _write_json(out_json, payload)
    _write_text(out_md, _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
