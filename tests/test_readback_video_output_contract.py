from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TIERB_PATH = ROOT / "experiments" / "scripts" / "run_readback_tierB.py"
TIERC_PATH = ROOT / "experiments" / "scripts" / "run_readback_tierC.py"
SIM_V17_PATH = ROOT / "simulations" / "active" / "simulation-v17-cuda.py"
SIM_V18_PATH = ROOT / "simulations" / "active" / "simulation-v18-cuda.py"


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def test_simulators_expose_video_out_flag_and_atomic_replace() -> None:
    for sim_path in (SIM_V17_PATH, SIM_V18_PATH):
        text = sim_path.read_text(encoding="utf-8")
        assert "--video-out" in text
        assert "os.replace(" in text
        assert ".tmp" in text


def test_tierb_branch_video_outputs_are_distinct_and_nontrivial(tmp_path: Path) -> None:
    mod = _load_module(TIERB_PATH, "tierb_video_contract_mod")

    fake_sim = tmp_path / "simulation-v17-cuda.py"
    fake_sim.write_text(
        "\n".join(
            [
                "import argparse, json, os",
                "from pathlib import Path",
                "p = argparse.ArgumentParser()",
                "p.add_argument('--video-out', type=str, default='simulation_output.mp4')",
                "args, _ = p.parse_known_args()",
                "video = Path(args.video_out).resolve()",
                "video.parent.mkdir(parents=True, exist_ok=True)",
                "beta = os.environ.get('RC_READBACK_BETA_RB', 'na')",
                "payload = (f'video-beta={beta}\\n').encode('utf-8') * 32",
                "tmp = Path(str(video) + '.tmp')",
                "tmp.write_bytes(payload)",
                "os.replace(tmp, video)",
                "telemetry = video.parent / 'telemetry-src.jsonl'",
                "telemetry.write_text(",
                "    json.dumps({'record_type': 'hook_stream_metadata', 'rotation_mode': 'off'}) + '\\n' +",
                "    json.dumps({'stage': 'run_summary', 'dt_policy': 'adaptive'}) + '\\n',",
                "    encoding='utf-8',",
                ")",
                "print(f'[TELEMETRY] hook_stream={telemetry}')",
                "print(f'✓ Animation saved: {video}')",
            ]
        ),
        encoding="utf-8",
    )

    sim_args = ["--headless", "--headless-steps", "2", "--nx", "16", "--ny", "16", "--seed", "1"]
    out_a = mod._run_branch(
        root_dir=tmp_path,
        python_bin=sys.executable,
        sim_script=str(fake_sim),
        sim_args=sim_args,
        beta_rb=0.1,
        negctrl_lam_scale=1.0,
        branch_out_dir=tmp_path / "pack" / "branch-a",
        field_interval=1,
        field_downsample=2,
    )
    out_b = mod._run_branch(
        root_dir=tmp_path,
        python_bin=sys.executable,
        sim_script=str(fake_sim),
        sim_args=sim_args,
        beta_rb=0.2,
        negctrl_lam_scale=1.0,
        branch_out_dir=tmp_path / "pack" / "branch-b",
        field_interval=1,
        field_downsample=2,
    )

    video_a = Path(out_a["animation_mp4"])
    video_b = Path(out_b["animation_mp4"])
    assert video_a != video_b
    assert video_a.exists() and video_b.exists()
    assert video_a.stat().st_size > 64
    assert video_b.stat().st_size > 64
    assert _sha256(video_a) != _sha256(video_b)
    assert not (tmp_path / "simulation_output.mp4").exists()


def test_tier_scores_carry_video_paths_by_branch() -> None:
    tierb_src = TIERB_PATH.read_text(encoding="utf-8")
    tierc_src = TIERC_PATH.read_text(encoding="utf-8")
    assert "video_path_by_branch" in tierb_src
    assert "video_path_by_branch" in tierc_src
