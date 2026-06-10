#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys


HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
FIELD_DUMP_RE = re.compile(r"^\[TELEMETRY\]\s+field_dump=(?P<path>.+)$", re.MULTILINE)
ANIMATION_SAVED_RE = re.compile(r"Animation saved:\s*(?P<path>.+)$", re.MULTILINE)


def _canonicalize_sim_script(sim_script: str, root_dir: Path) -> str:
    sim_path = Path(sim_script)
    sim_name = sim_path.name
    canonical_rel = Path("simulations/active") / sim_name
    canonical_abs = root_dir / canonical_rel
    if not canonical_abs.exists():
        return sim_script
    if sim_script == sim_name or sim_script.startswith(f"./{sim_name}"):
        print(f"[DEPRECATED] simulator path '{sim_script}' is a legacy alias; use '{canonical_rel}'.")
        return str(canonical_rel)
    return sim_script


def _extract_paths(run_stdout: str, root_dir: Path) -> tuple[Path, Path | None]:
    hook_match = list(HOOK_STREAM_RE.finditer(run_stdout))
    if not hook_match:
        raise RuntimeError("No hook_stream path found in run output.")
    hook_path = Path(hook_match[-1].group("path").strip())
    if not hook_path.is_absolute():
        hook_path = (root_dir / hook_path).resolve()

    field_match = list(FIELD_DUMP_RE.finditer(run_stdout))
    field_path: Path | None = None
    if field_match:
        field_path = Path(field_match[-1].group("path").strip())
        if not field_path.is_absolute():
            field_path = (root_dir / field_path).resolve()
    return hook_path, field_path


def _extract_animation_path(run_stdout: str, root_dir: Path) -> Path | None:
    matches = list(ANIMATION_SAVED_RE.finditer(run_stdout))
    if not matches:
        return None
    raw = matches[-1].group("path").strip()
    if not raw:
        return None
    path = Path(raw)
    if not path.is_absolute():
        path = (root_dir / path).resolve()
    return path


def _parse_env_pairs(values: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for raw in values:
        if "=" not in raw:
            raise ValueError(f"Invalid --set-env value '{raw}'. Expected KEY=VALUE.")
        key, value = raw.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"Invalid --set-env value '{raw}'. Empty key.")
        out[key] = value
    return out


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Run any active simulation with preserved readback artifacts (telemetry + optional fields).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--python-bin", type=str, default="./venv/bin/python")
    ap.add_argument("--sim-script", type=str, required=True)
    ap.add_argument("--out-dir", type=str, required=True, help="Output directory for run.log/telemetry/fields/manifest")

    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--steps", type=int, default=2000, help="Headless steps")
    ap.add_argument("--nx", type=int, default=512)
    ap.add_argument("--ny", type=int, default=512)
    ap.add_argument("--dx", type=float, default=0.1)
    ap.add_argument("--snapshot-interval", type=int, default=50)
    ap.add_argument("--storage-mode", type=str, default="memory", choices=["memory", "disk"])

    ap.add_argument("--field-interval", type=int, default=10)
    ap.add_argument("--field-downsample", type=int, default=4)
    ap.add_argument("--disable-field-dump", action="store_true", help="Disable field NPZ dump; keep telemetry only")
    ap.add_argument(
        "--collect-animation",
        action="store_true",
        help="Copy simulator-generated animation into --out-dir for inspection",
    )
    ap.add_argument(
        "--animation-name",
        type=str,
        default="simulation_output.mp4",
        help="Filename to use in --out-dir when --collect-animation is enabled",
    )

    ap.add_argument("--beta-rb", type=float, default=None, help="Optional RC_READBACK_BETA_RB override")
    ap.add_argument("--sim-extra-args", type=str, default="", help="Extra simulator args appended verbatim")
    ap.add_argument("--set-env", action="append", default=[], help="Additional env var override in KEY=VALUE form")

    ap.add_argument("--score-persistence", action="store_true", help="Also run score_persistence.py on telemetry")
    ap.add_argument("--ids-min", type=int, default=2)
    ap.add_argument("--ids-max", type=int, default=20)
    args = ap.parse_args()

    root_dir = Path(__file__).resolve().parents[2]
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    sim_script = _canonicalize_sim_script(args.sim_script, root_dir)
    sim_args = [
        "--headless",
        "--headless-steps",
        str(args.steps),
        "--nx",
        str(args.nx),
        "--ny",
        str(args.ny),
        "--dx",
        str(args.dx),
        "--seed",
        str(args.seed),
        "--storage-mode",
        args.storage_mode,
        "--snapshot-interval",
        str(args.snapshot_interval),
    ]
    if args.sim_extra_args:
        sim_args.extend(shlex.split(args.sim_extra_args))

    env = os.environ.copy()
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_FIELD_DUMP"] = "0" if args.disable_field_dump else "1"
    env["RC_READBACK_FIELD_INTERVAL"] = str(max(1, int(args.field_interval)))
    env["RC_READBACK_FIELD_DOWNSAMPLE"] = str(max(1, int(args.field_downsample)))
    if args.beta_rb is not None:
        env["RC_READBACK_BETA_RB"] = f"{float(args.beta_rb):.12g}"
    env.update(_parse_env_pairs(args.set_env))

    cmd = [args.python_bin, sim_script, *sim_args]
    proc = subprocess.run(
        cmd,
        cwd=root_dir,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    run_log = out_dir / "run.log"
    run_log.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        print(f"Run failed. See {run_log}", file=sys.stderr)
        return int(proc.returncode) if proc.returncode != 0 else 1

    telemetry_src, fields_src = _extract_paths(proc.stdout, root_dir)
    animation_src = _extract_animation_path(proc.stdout, root_dir)
    telemetry_dst = out_dir / "telemetry.jsonl"
    shutil.copy2(telemetry_src, telemetry_dst)
    fields_dst: Path | None = None
    if fields_src is not None and fields_src.exists():
        fields_dst = out_dir / "fields.npz"
        shutil.copy2(fields_src, fields_dst)
    animation_dst: Path | None = None
    if args.collect_animation and animation_src is not None and animation_src.exists():
        animation_dst = out_dir / args.animation_name
        shutil.copy2(animation_src, animation_dst)

    manifest = {
        "python_bin": args.python_bin,
        "sim_script": sim_script,
        "sim_args": sim_args,
        "cmd": cmd,
        "out_dir": str(out_dir),
        "run_log": str(run_log),
        "telemetry_src": str(telemetry_src),
        "telemetry_dst": str(telemetry_dst),
        "fields_src": str(fields_src) if fields_src is not None else None,
        "fields_dst": str(fields_dst) if fields_dst is not None else None,
        "animation_src": str(animation_src) if animation_src is not None else None,
        "animation_dst": str(animation_dst) if animation_dst is not None else None,
        "hooks_env": {
            "RC_READBACK_HOOKS": env.get("RC_READBACK_HOOKS"),
            "RC_READBACK_FIELD_DUMP": env.get("RC_READBACK_FIELD_DUMP"),
            "RC_READBACK_FIELD_INTERVAL": env.get("RC_READBACK_FIELD_INTERVAL"),
            "RC_READBACK_FIELD_DOWNSAMPLE": env.get("RC_READBACK_FIELD_DOWNSAMPLE"),
            "RC_READBACK_BETA_RB": env.get("RC_READBACK_BETA_RB"),
        },
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")

    if args.score_persistence:
        score_script = root_dir / "experiments/scripts/score_persistence.py"
        score_cmd = [
            args.python_bin,
            str(score_script),
            "--telemetry-jsonl",
            str(telemetry_dst),
            "--ids-min",
            str(args.ids_min),
            "--ids-max",
            str(args.ids_max),
            "--json",
        ]
        score_proc = subprocess.run(
            score_cmd,
            cwd=root_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        score_log = out_dir / "persistence_score.log"
        score_log.write_text(score_proc.stdout, encoding="utf-8")
        if score_proc.returncode != 0:
            print(f"Persistence scoring failed. See {score_log}", file=sys.stderr)
            return int(score_proc.returncode) if score_proc.returncode != 0 else 1
        score_json_path = out_dir / "persistence_score.json"
        score_json_path.write_text(score_proc.stdout, encoding="utf-8")

    print(f"[run_active] run_log={run_log}")
    print(f"[run_active] telemetry={telemetry_dst}")
    if fields_dst is not None:
        print(f"[run_active] fields={fields_dst}")
    if args.collect_animation:
        if animation_dst is not None:
            print(f"[run_active] animation={animation_dst}")
        else:
            print("[run_active] animation not found in simulator output")
    print(f"[run_active] manifest={manifest_path}")
    if args.score_persistence:
        print(f"[run_active] persistence_score={out_dir / 'persistence_score.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
