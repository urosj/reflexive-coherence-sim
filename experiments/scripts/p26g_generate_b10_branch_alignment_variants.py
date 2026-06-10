#!/usr/bin/env python3
"""Generate B10-derived hub/branch alignment candidate LandscapeSpecs."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "configs/landscapes/p26g-step33b10-subthreshold-cell4-hub-branches-control-v1.json"
OUT_DIR = ROOT / "configs/landscapes"


def _write(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _prim(spec: dict[str, Any], name: str) -> dict[str, Any]:
    for prim in spec["primitives"]:
        if prim.get("name") == name:
            return prim
    raise KeyError(name)


def _set_meta(spec: dict[str, Any], *, name: str, description: str) -> None:
    spec["meta"]["name"] = name
    spec["meta"]["author"] = "Paper-26G Step-33G B10 hub/branch alignment iteration"
    spec["meta"]["date"] = "2026-05-10"
    spec["meta"]["description"] = description


def _b19_hub_serial_south_bias(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33G B19 Hub Serial South Bias Cell-4 Control v1",
        description=(
            "B10-derived branch-alignment candidate. Mirrors the B17 lesson by "
            "de-emphasizing the west/east competing exits and biasing a nucleus-to-hub "
            "to south-organelle serial chain. No return path, explicit flux, solver "
            "change, or detector change is introduced."
        ),
    )
    _prim(spec, "subthreshold_branch_nucleus_to_hub")["width"] = 0.0046
    _prim(spec, "subthreshold_branch_nucleus_to_hub")["coherence"] = 0.736
    _prim(spec, "subthreshold_branch_hub_to_south_organelle")["width"] = 0.0048
    _prim(spec, "subthreshold_branch_hub_to_south_organelle")["coherence"] = 0.735
    _prim(spec, "subthreshold_branch_hub_to_west_organelle")["width"] = 0.0034
    _prim(spec, "subthreshold_branch_hub_to_west_organelle")["coherence"] = 0.746
    _prim(spec, "subthreshold_branch_hub_to_east_organelle")["width"] = 0.0034
    _prim(spec, "subthreshold_branch_hub_to_east_organelle")["coherence"] = 0.746
    _prim(spec, "cell4_pressure_neutral_routing_hub")["coherence"] = 0.746
    _prim(spec, "south_organelle_pressure_baffle")["coherence"] = 0.738
    return spec


def _b20_hub_east_south_route(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33G B20 Hub East-South Route Cell-4 Control v1",
        description=(
            "B10-derived branch-alignment candidate. Keeps the inherited B17-like "
            "east-to-south channel preference and makes the hub feed the east organelle "
            "rather than all exits equally. Tests whether the hub can reinforce an "
            "existing serial route without acting as a detector-legible junction."
        ),
    )
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["width"] = 0.0050
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["coherence"] = 0.742
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["width"] = 0.0064
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["coherence"] = 0.731
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["width"] = 0.0066
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["coherence"] = 0.729
    _prim(spec, "subthreshold_branch_hub_to_east_organelle")["width"] = 0.0048
    _prim(spec, "subthreshold_branch_hub_to_east_organelle")["coherence"] = 0.735
    _prim(spec, "subthreshold_branch_hub_to_south_organelle")["width"] = 0.0042
    _prim(spec, "subthreshold_branch_hub_to_south_organelle")["coherence"] = 0.738
    _prim(spec, "subthreshold_branch_hub_to_west_organelle")["width"] = 0.0032
    _prim(spec, "subthreshold_branch_hub_to_west_organelle")["coherence"] = 0.747
    return spec


def _b21_hub_pressure_rectifier(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33G B21 Hub Pressure Rectifier Cell-4 Control v1",
        description=(
            "B10-derived branch-alignment candidate. Keeps branch widths near B10 but "
            "makes the hub slightly asymmetric: a stronger entry-side membrane and "
            "weaker south-side release. This tests source-local rectifier geometry "
            "without a closed return path."
        ),
    )
    _prim(spec, "cell4_pressure_neutral_routing_hub")["center"] = [0.518, 0.562]
    _prim(spec, "cell4_pressure_neutral_routing_hub")["coherence"] = 0.746
    hub_ridge = _prim(spec, "cell4_pressure_neutral_hub_ridge")
    hub_ridge["interior_coherence"] = 0.764
    hub_ridge["exterior_coherence"] = 0.742
    hub_ridge["anisotropy_ratio"] = 1.035
    hub_ridge["orientation_deg"] = 34.0
    _prim(spec, "subthreshold_branch_nucleus_to_hub")["width"] = 0.0044
    _prim(spec, "subthreshold_branch_nucleus_to_hub")["coherence"] = 0.737
    _prim(spec, "subthreshold_branch_hub_to_south_organelle")["width"] = 0.0044
    _prim(spec, "subthreshold_branch_hub_to_south_organelle")["coherence"] = 0.737
    return spec


def _b22_hub_west_suppressed_three_branch(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33G B22 Hub West-Suppressed Three-Branch Cell-4 Control v1",
        description=(
            "B10-derived branch-alignment candidate. Keeps all hub exits present but "
            "suppresses the west outlet, which was a strong competing branch in B10. "
            "The east and south branches remain as the preferred route family."
        ),
    )
    _prim(spec, "subthreshold_branch_hub_to_west_organelle")["width"] = 0.0028
    _prim(spec, "subthreshold_branch_hub_to_west_organelle")["coherence"] = 0.750
    _prim(spec, "subthreshold_branch_hub_to_east_organelle")["width"] = 0.0045
    _prim(spec, "subthreshold_branch_hub_to_east_organelle")["coherence"] = 0.736
    _prim(spec, "subthreshold_branch_hub_to_south_organelle")["width"] = 0.0046
    _prim(spec, "subthreshold_branch_hub_to_south_organelle")["coherence"] = 0.735
    _prim(spec, "east_organelle_pressure_baffle")["coherence"] = 0.742
    _prim(spec, "south_organelle_pressure_baffle")["coherence"] = 0.738
    return spec


def main() -> int:
    base = json.loads(BASE.read_text(encoding="utf-8"))
    variants = {
        "p26g-step33b19-hub-serial-south-bias-cell4-control-v1.json": _b19_hub_serial_south_bias(base),
        "p26g-step33b20-hub-east-south-route-cell4-control-v1.json": _b20_hub_east_south_route(base),
        "p26g-step33b21-hub-pressure-rectifier-cell4-control-v1.json": _b21_hub_pressure_rectifier(base),
        "p26g-step33b22-hub-west-suppressed-three-branch-cell4-control-v1.json": _b22_hub_west_suppressed_three_branch(base),
    }
    for name, spec in variants.items():
        path = OUT_DIR / name
        _write(path, spec)
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
