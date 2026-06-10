from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SIMS = [
    ROOT / "simulations" / "active" / "simulation-v12-cuda.py",
    ROOT / "simulations" / "active" / "simulation-v13-cuda.py",
    ROOT / "simulations" / "active" / "simulation-v14-cuda.py",
    ROOT / "simulations" / "active" / "simulation-v15-cuda.py",
    ROOT / "simulations" / "active" / "simulation-v16-cuda.py",
]


def test_all_target_lanes_define_init_field_cli_contract() -> None:
    for sim in SIMS:
        text = sim.read_text(encoding="utf-8")
        assert "--init-mode" in text, f"{sim.name} missing --init-mode"
        assert "--init-field" in text, f"{sim.name} missing --init-field"
        assert "--init-field-key" in text, f"{sim.name} missing --init-field-key"
        assert "--init-flux-hints" in text, f"{sim.name} missing --init-flux-hints"
        assert "load_compiled_init_field" in text, f"{sim.name} missing compiled-field loader"


def test_all_target_lanes_propagate_init_provenance_to_snapshot_meta() -> None:
    required_meta_keys = [
        "'init_source'",
        "'init_field_path'",
        "'init_field_key'",
        "'init_field_manifest_summary'",
        "'init_flux_hints_mode'",
        "'init_flux_hints_loaded'",
    ]
    for sim in SIMS:
        text = sim.read_text(encoding="utf-8")
        for key in required_meta_keys:
            assert key in text, f"{sim.name} missing snapshot meta key: {key}"
