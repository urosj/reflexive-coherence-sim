#!/usr/bin/env python3
"""Generate B8-derived directed-transport candidate LandscapeSpecs."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "configs/landscapes/p26g-step33b8-subthreshold-cell3-loop-channels-control-v1.json"
OUT_DIR = ROOT / "configs/landscapes"


def _write(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _prim(spec: dict[str, Any], name: str) -> dict[str, Any]:
    for prim in spec["primitives"]:
        if prim.get("name") == name:
            return prim
    raise KeyError(name)


def _set_meta(spec: dict[str, Any], *, name: str, author: str, description: str) -> None:
    spec["meta"]["name"] = name
    spec["meta"]["author"] = author
    spec["meta"]["date"] = "2026-05-10"
    spec["meta"]["description"] = description


def _b11_endpoint_pressure_gradient(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33F B11 Endpoint Pressure Gradient Cell-3 Control v1",
        author="Paper-26G Step-33F directed-transport iteration",
        description=(
            "B8-derived directed-transport candidate. Keeps B8 topology and widths, "
            "but adds a mild source-to-sink endpoint pressure gradient: central nucleus "
            "slightly strengthened, west/east intermediate, south slightly relieved. "
            "No explicit flux hints or solver changes are introduced."
        ),
    )
    _prim(spec, "central_30ac_nucleus")["coherence"] = 0.830
    _prim(spec, "central_30ac_hard_inner_membrane")["interior_coherence"] = 0.985
    _prim(spec, "west_organelle_pressure_baffle")["coherence"] = 0.742
    _prim(spec, "east_organelle_pressure_baffle")["coherence"] = 0.740
    _prim(spec, "south_organelle_pressure_baffle")["coherence"] = 0.734
    _prim(spec, "south_organelle_internal_damping_pocket")["coherence"] = 0.696
    return spec


def _b12_forward_channel_bias(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33F B12 Forward Channel Bias Cell-3 Control v1",
        author="Paper-26G Step-33F directed-transport iteration",
        description=(
            "B8-derived directed-transport candidate. Keeps B8 basins but makes the "
            "authored from-to channel imprints slightly more conductive in the intended "
            "forward chain, while staying below the B7 leakage regime."
        ),
    )
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["width"] = 0.0065
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["coherence"] = 0.731
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["width"] = 0.0070
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["coherence"] = 0.729
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["width"] = 0.0068
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["coherence"] = 0.727
    _prim(spec, "south_organelle_pressure_baffle")["coherence"] = 0.740
    return spec


def _b13_weak_return_closure(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33F B13 Weak Return Closure Cell-3 Control v1",
        author="Paper-26G Step-33F directed-transport iteration",
        description=(
            "B8-derived loop-closure candidate. Keeps B8's three Cell-3 paths and adds "
            "one very weak south-to-nucleus return imprint to test whether closed "
            "circulation becomes measurable without importing Route-B detector leakage."
        ),
    )
    spec["primitives"].append(
        {
            "type": "valley",
            "name": "subthreshold_return_south_to_nucleus",
            "from": "south_organelle_pressure_baffle",
            "to": "central_30ac_nucleus",
            "path_type": "bezier",
            "control_points": [[0.535, 0.625], [0.498, 0.565]],
            "width": 0.0036,
            "coherence": 0.742,
        }
    )
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["coherence"] = 0.730
    return spec


def _b14_clockwise_geometry_bias(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33F B14 Clockwise Geometry Bias Cell-3 Control v1",
        author="Paper-26G Step-33F directed-transport iteration",
        description=(
            "B8-derived directed-transport candidate. Keeps channel strength close to B8 "
            "but bends the paths into a shared clockwise geometry and adds mild endpoint "
            "asymmetry. This tests whether directionality can be induced by path shape "
            "rather than stronger channels."
        ),
    )
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["control_points"] = [[0.430, 0.520], [0.372, 0.486]]
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["control_points"] = [[0.552, 0.476], [0.606, 0.438]]
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["control_points"] = [[0.655, 0.520], [0.625, 0.625]]
    _prim(spec, "east_organelle_pressure_baffle")["center"] = [0.626, 0.416]
    _prim(spec, "south_organelle_pressure_baffle")["center"] = [0.586, 0.664]
    _prim(spec, "central_30ac_nucleus")["center"] = [0.497, 0.505]
    return spec


def _b15_ultraweak_return_closure(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33F B15 Ultraweak Return Closure Cell-3 Control v1",
        author="Paper-26G Step-33F directed-transport iteration",
        description=(
            "Second-round B13 refinement. Keeps the closed return-path hypothesis but "
            "makes the south-to-nucleus return imprint narrower and closer to cytoplasm "
            "coherence to test whether weak circulation can be measured without "
            "Appendix-C leakage."
        ),
    )
    spec["primitives"].append(
        {
            "type": "valley",
            "name": "ultraweak_return_south_to_nucleus",
            "from": "south_organelle_pressure_baffle",
            "to": "central_30ac_nucleus",
            "path_type": "bezier",
            "control_points": [[0.535, 0.624], [0.500, 0.566]],
            "width": 0.0024,
            "coherence": 0.748,
        }
    )
    return spec


def _b16_half_clockwise_geometry_bias(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33F B16 Half Clockwise Geometry Bias Cell-3 Control v1",
        author="Paper-26G Step-33F directed-transport iteration",
        description=(
            "Second-round B14 refinement. Keeps the path-shape directionality hypothesis "
            "but halves endpoint shifts and channel bending to preserve the B8 leakage "
            "boundary."
        ),
    )
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["control_points"] = [[0.435, 0.506], [0.377, 0.474]]
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["control_points"] = [[0.548, 0.483], [0.596, 0.447]]
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["control_points"] = [[0.646, 0.528], [0.616, 0.618]]
    _prim(spec, "east_organelle_pressure_baffle")["center"] = [0.623, 0.418]
    _prim(spec, "south_organelle_pressure_baffle")["center"] = [0.583, 0.662]
    _prim(spec, "central_30ac_nucleus")["center"] = [0.499, 0.504]
    return spec


def _b17_serial_east_south_bias(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33F B17 Serial East-South Bias Cell-3 Control v1",
        author="Paper-26G Step-33F directed-transport iteration",
        description=(
            "Second-round B12 refinement. Instead of strengthening all channels, it "
            "de-emphasizes the west branch and biases the east-to-south serial path. "
            "This tests whether directed transport needs a preferred chain rather than "
            "symmetric branch competition."
        ),
    )
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["width"] = 0.0050
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["coherence"] = 0.742
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["width"] = 0.0064
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["coherence"] = 0.731
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["width"] = 0.0066
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["coherence"] = 0.729
    _prim(spec, "east_organelle_pressure_baffle")["coherence"] = 0.742
    _prim(spec, "south_organelle_pressure_baffle")["coherence"] = 0.738
    return spec


def _b18_sink_balanced_chain_bias(base: dict[str, Any]) -> dict[str, Any]:
    spec = copy.deepcopy(base)
    _set_meta(
        spec,
        name="P26G Step 33F B18 Sink-Balanced Chain Bias Cell-3 Control v1",
        author="Paper-26G Step-33F directed-transport iteration",
        description=(
            "Second-round B11/B12 hybrid. It combines a very mild endpoint sink gradient "
            "with a preferred east-to-south chain while keeping channel strengths below "
            "the B7 leakage regime."
        ),
    )
    _prim(spec, "central_30ac_nucleus")["coherence"] = 0.827
    _prim(spec, "west_organelle_pressure_baffle")["coherence"] = 0.744
    _prim(spec, "east_organelle_pressure_baffle")["coherence"] = 0.741
    _prim(spec, "south_organelle_pressure_baffle")["coherence"] = 0.736
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["width"] = 0.0054
    _prim(spec, "subthreshold_channel_nucleus_to_west_organelle")["coherence"] = 0.739
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["width"] = 0.0062
    _prim(spec, "subthreshold_channel_nucleus_to_east_organelle")["coherence"] = 0.732
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["width"] = 0.0064
    _prim(spec, "subthreshold_channel_east_to_south_organelle")["coherence"] = 0.730
    return spec


def main() -> int:
    base = json.loads(BASE.read_text(encoding="utf-8"))
    variants = {
        "p26g-step33b11-endpoint-pressure-gradient-cell3-control-v1.json": _b11_endpoint_pressure_gradient(base),
        "p26g-step33b12-forward-channel-bias-cell3-control-v1.json": _b12_forward_channel_bias(base),
        "p26g-step33b13-weak-return-closure-cell3-control-v1.json": _b13_weak_return_closure(base),
        "p26g-step33b14-clockwise-geometry-bias-cell3-control-v1.json": _b14_clockwise_geometry_bias(base),
        "p26g-step33b15-ultraweak-return-closure-cell3-control-v1.json": _b15_ultraweak_return_closure(base),
        "p26g-step33b16-half-clockwise-geometry-bias-cell3-control-v1.json": _b16_half_clockwise_geometry_bias(base),
        "p26g-step33b17-serial-east-south-bias-cell3-control-v1.json": _b17_serial_east_south_bias(base),
        "p26g-step33b18-sink-balanced-chain-bias-cell3-control-v1.json": _b18_sink_balanced_chain_bias(base),
    }
    for name, spec in variants.items():
        path = OUT_DIR / name
        _write(path, spec)
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
