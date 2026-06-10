"""Canonical LandscapeSpec v1/v2 contract for Paper-15 coherence landscapes.

This module defines a strict validation contract for external landscape
specifications used by the v1 compiler pipeline.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Mapping, MutableMapping, Optional, Sequence, Set


SCHEMA_NAME = "LandscapeSpec"
SCHEMA_VERSION = "1.0.0"
SUPPORTED_SCHEMA_VERSIONS = {"1.0.0", "2.0.0"}
SUPPORTED_PRIMITIVES = {"basin", "ridge", "valley"}
SUPPORTED_POTENTIAL_TYPES = {"double_well", "triple_well", "soft_plateau", "steep_single"}
SUPPORTED_DOMAIN_TYPES = {"2d"}
SUPPORTED_VALUE_RANGE_MODES = {"none", "clamp"}
SUPPORTED_MASS_NORMALIZATION_MODES = {"none", "target_mass", "target_mean"}
SUPPORTED_COMPOSITION_MODES = {"overwrite", "blend", "max", "min"}
SUPPORTED_PROFILE_TRANSFORMS = {"none", "band_remap"}
SUPPORTED_FLUX_DIRECTIONS = {"none", "source_to_sink", "custom"}
SUPPORTED_FLUX_CHANNEL_TYPES = {"valley", "basin_pair"}
SUPPORTED_DISTANCE_MODES = {"euclidean", "periodic_torus"}
SUPPORTED_DISTANCE_MODE_OVERRIDES = {"inherit", "euclidean", "periodic_torus"}
SUPPORTED_RIDGE_SHAPE_MODES = {"circular", "elliptic"}
RIDGE_V2_FIELDS = {
    "shape_mode",
    "anisotropy_ratio",
    "orientation_deg",
    "angular_modulation_amplitude",
    "angular_modulation_phase_deg",
}


def _expect_type(errors: List[str], path: str, value: object, expected: type | tuple[type, ...]) -> bool:
    if not isinstance(value, expected):
        if isinstance(expected, tuple):
            names = ", ".join(t.__name__ for t in expected)
        else:
            names = expected.__name__
        errors.append(f"{path}: expected {names}, got {type(value).__name__}")
        return False
    return True


def _expect_non_empty_str(errors: List[str], path: str, value: object) -> Optional[str]:
    if not _expect_type(errors, path, value, str):
        return None
    text = value.strip()
    if not text:
        errors.append(f"{path}: must be non-empty string")
        return None
    return text


def _expect_float(errors: List[str], path: str, value: object, *, min_value: float | None = None) -> Optional[float]:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        errors.append(f"{path}: expected float, got {type(value).__name__}")
        return None
    out = float(value)
    if min_value is not None and out < min_value:
        errors.append(f"{path}: must be >= {min_value}")
        return None
    return out


def _expect_float_range(
    errors: List[str],
    path: str,
    value: object,
    *,
    min_value: float | None = None,
    max_value: float | None = None,
) -> Optional[float]:
    out = _expect_float(errors, path, value, min_value=min_value)
    if out is None:
        return None
    if max_value is not None and out > max_value:
        errors.append(f"{path}: must be <= {max_value}")
        return None
    return out


def _expect_point_2d(errors: List[str], path: str, value: object) -> Optional[List[float]]:
    if not _expect_type(errors, path, value, list):
        return None
    if len(value) != 2:
        errors.append(f"{path}: expected 2D point [x, y]")
        return None
    point: List[float] = []
    for idx, comp in enumerate(value):
        fv = _expect_float(errors, f"{path}[{idx}]", comp)
        if fv is None:
            return None
        point.append(fv)
    return point


def _expect_date_iso(errors: List[str], path: str, value: object) -> Optional[str]:
    text = _expect_non_empty_str(errors, path, value)
    if text is None:
        return None
    try:
        date.fromisoformat(text)
    except ValueError:
        errors.append(f"{path}: expected ISO date YYYY-MM-DD")
        return None
    return text


def _validate_meta(meta: Mapping[str, object], errors: List[str]) -> None:
    required = ["name", "author", "date", "description", "domain"]
    for key in required:
        if key not in meta:
            errors.append(f"meta.{key}: missing required key")

    if "name" in meta:
        _expect_non_empty_str(errors, "meta.name", meta["name"])
    if "author" in meta:
        _expect_non_empty_str(errors, "meta.author", meta["author"])
    if "date" in meta:
        _expect_date_iso(errors, "meta.date", meta["date"])
    if "description" in meta:
        _expect_non_empty_str(errors, "meta.description", meta["description"])
    if "domain" in meta:
        domain = _expect_non_empty_str(errors, "meta.domain", meta["domain"])
        if domain is not None and domain not in SUPPORTED_DOMAIN_TYPES:
            errors.append(f"meta.domain: unsupported value {domain!r}; allowed={sorted(SUPPORTED_DOMAIN_TYPES)}")


def _validate_params(params: Mapping[str, object], errors: List[str]) -> None:
    required = ["lambda_C", "xi_C", "zeta_C", "kappa_C", "dt"]
    for key in required:
        if key not in params:
            errors.append(f"params.{key}: missing required key")
        else:
            _expect_float(errors, f"params.{key}", params[key], min_value=0.0)


def _validate_band_remap(remap: Mapping[str, object], errors: List[str], path: str) -> None:
    for required in ("source", "target"):
        if required not in remap:
            errors.append(f"{path}.{required}: missing required key")
            continue
        bands = remap[required]
        if not _expect_type(errors, f"{path}.{required}", bands, list):
            continue
        if len(bands) != 2:
            errors.append(f"{path}.{required}: expected [low, high]")
            continue
        low = _expect_float(errors, f"{path}.{required}[0]", bands[0])
        high = _expect_float(errors, f"{path}.{required}[1]", bands[1])
        if low is not None and high is not None and low >= high:
            errors.append(f"{path}.{required}: must satisfy low < high")


def _validate_potential(potential: Mapping[str, object], errors: List[str]) -> None:
    if "type" not in potential:
        errors.append("potential.type: missing required key")
        return

    p_type = _expect_non_empty_str(errors, "potential.type", potential["type"])
    if p_type is None:
        return
    if p_type not in SUPPORTED_POTENTIAL_TYPES:
        errors.append(
            "potential.type: unsupported value "
            f"{p_type!r}; allowed={sorted(SUPPORTED_POTENTIAL_TYPES)}"
        )
        return

    params = potential.get("params")
    if params is None or not isinstance(params, dict):
        errors.append("potential.params: required object with type-specific numeric keys")
        return

    type_keys: Dict[str, Sequence[str]] = {
        "double_well": ("a", "b"),
        "triple_well": ("alpha", "beta", "gamma"),
        "soft_plateau": ("alpha", "beta", "gamma"),
        "steep_single": ("k", "C0"),
    }
    for key in type_keys[p_type]:
        if key not in params:
            errors.append(f"potential.params.{key}: required for type={p_type}")
        else:
            _expect_float(errors, f"potential.params.{key}", params[key])

    # v1 contract: potential acts as compile guidance only.
    if "compile_policy" in potential:
        cp = potential["compile_policy"]
        if not _expect_type(errors, "potential.compile_policy", cp, dict):
            return
        transform = cp.get("profile_transform", "none")
        transform_text = _expect_non_empty_str(errors, "potential.compile_policy.profile_transform", transform)
        if transform_text is not None and transform_text not in SUPPORTED_PROFILE_TRANSFORMS:
            errors.append(
                "potential.compile_policy.profile_transform: unsupported value "
                f"{transform_text!r}; allowed={sorted(SUPPORTED_PROFILE_TRANSFORMS)}"
            )
        if transform_text == "band_remap":
            remap = cp.get("band_remap")
            if not _expect_type(errors, "potential.compile_policy.band_remap", remap, dict):
                return
            _validate_band_remap(remap, errors, "potential.compile_policy.band_remap")


def _validate_initial_flux(initial_flux: Mapping[str, object], errors: List[str]) -> None:
    if "enabled" not in initial_flux:
        errors.append("initial_flux.enabled: missing required key")
        return

    enabled = initial_flux["enabled"]
    if not isinstance(enabled, bool):
        errors.append(f"initial_flux.enabled: expected bool, got {type(enabled).__name__}")
        return

    direction = initial_flux.get("direction", "none")
    direction_text = _expect_non_empty_str(errors, "initial_flux.direction", direction)
    if direction_text is None:
        return
    if direction_text not in SUPPORTED_FLUX_DIRECTIONS:
        errors.append(
            "initial_flux.direction: unsupported value "
            f"{direction_text!r}; allowed={sorted(SUPPORTED_FLUX_DIRECTIONS)}"
        )

    magnitude = initial_flux.get("magnitude", 0.0)
    _expect_float(errors, "initial_flux.magnitude", magnitude, min_value=0.0)

    channels = initial_flux.get("channels", [])
    if not _expect_type(errors, "initial_flux.channels", channels, list):
        return

    if enabled and direction_text == "none":
        errors.append("initial_flux.direction: must not be 'none' when initial_flux.enabled=true")

    for idx, channel in enumerate(channels):
        path = f"initial_flux.channels[{idx}]"
        if not _expect_type(errors, path, channel, dict):
            continue
        for key in ("name", "type", "from", "to", "weight"):
            if key not in channel:
                errors.append(f"{path}.{key}: missing required key")
        if "name" in channel:
            _expect_non_empty_str(errors, f"{path}.name", channel["name"])
        if "type" in channel:
            ctype = _expect_non_empty_str(errors, f"{path}.type", channel["type"])
            if ctype is not None and ctype not in SUPPORTED_FLUX_CHANNEL_TYPES:
                errors.append(
                    f"{path}.type: unsupported value {ctype!r}; "
                    f"allowed={sorted(SUPPORTED_FLUX_CHANNEL_TYPES)}"
                )
        if "from" in channel:
            _expect_non_empty_str(errors, f"{path}.from", channel["from"])
        if "to" in channel:
            _expect_non_empty_str(errors, f"{path}.to", channel["to"])
        if "weight" in channel:
            _expect_float(errors, f"{path}.weight", channel["weight"], min_value=0.0)


def _validate_geometry(geometry_cfg: Mapping[str, object], errors: List[str]) -> Dict[str, object]:
    normalized: Dict[str, object] = {}
    mode = geometry_cfg.get("distance_mode", "euclidean")
    mode_text = _expect_non_empty_str(errors, "geometry.distance_mode", mode)
    if mode_text is not None:
        if mode_text not in SUPPORTED_DISTANCE_MODES:
            errors.append(
                "geometry.distance_mode: unsupported value "
                f"{mode_text!r}; allowed={sorted(SUPPORTED_DISTANCE_MODES)}"
            )
        else:
            normalized["distance_mode"] = mode_text

    period_x = _expect_float(errors, "geometry.period_x", geometry_cfg.get("period_x", 1.0), min_value=1e-12)
    period_y = _expect_float(errors, "geometry.period_y", geometry_cfg.get("period_y", 1.0), min_value=1e-12)
    if period_x is not None:
        normalized["period_x"] = period_x
    if period_y is not None:
        normalized["period_y"] = period_y
    return normalized


def _validate_compile(compile_cfg: Mapping[str, object], errors: List[str]) -> None:
    if "composition_mode" in compile_cfg:
        mode = _expect_non_empty_str(errors, "compile.composition_mode", compile_cfg["composition_mode"])
        if mode is not None and mode not in SUPPORTED_COMPOSITION_MODES:
            errors.append(
                "compile.composition_mode: unsupported value "
                f"{mode!r}; allowed={sorted(SUPPORTED_COMPOSITION_MODES)}"
            )

    if "value_range" in compile_cfg:
        vr = compile_cfg["value_range"]
        if not _expect_type(errors, "compile.value_range", vr, dict):
            return
        mode = _expect_non_empty_str(errors, "compile.value_range.mode", vr.get("mode"))
        if mode is not None and mode not in SUPPORTED_VALUE_RANGE_MODES:
            errors.append(
                "compile.value_range.mode: unsupported value "
                f"{mode!r}; allowed={sorted(SUPPORTED_VALUE_RANGE_MODES)}"
            )
        if mode == "clamp":
            min_v = _expect_float(errors, "compile.value_range.min", vr.get("min"))
            max_v = _expect_float(errors, "compile.value_range.max", vr.get("max"))
            if min_v is not None and max_v is not None and min_v >= max_v:
                errors.append("compile.value_range: requires min < max")

    if "mass_normalization" in compile_cfg:
        mn = compile_cfg["mass_normalization"]
        if not _expect_type(errors, "compile.mass_normalization", mn, dict):
            return
        mode = _expect_non_empty_str(errors, "compile.mass_normalization.mode", mn.get("mode"))
        if mode is not None and mode not in SUPPORTED_MASS_NORMALIZATION_MODES:
            errors.append(
                "compile.mass_normalization.mode: unsupported value "
                f"{mode!r}; allowed={sorted(SUPPORTED_MASS_NORMALIZATION_MODES)}"
            )
        if mode in {"target_mass", "target_mean"}:
            _expect_float(errors, "compile.mass_normalization.target", mn.get("target"), min_value=0.0)


def _validate_primitive_entry(entry: Mapping[str, object], idx: int, errors: List[str]) -> Dict[str, object] | None:
    path = f"primitives[{idx}]"
    required = ["type", "name"]
    for key in required:
        if key not in entry:
            errors.append(f"{path}.{key}: missing required key")
    if errors and any(msg.startswith(f"{path}.") for msg in errors):
        return None

    ptype = _expect_non_empty_str(errors, f"{path}.type", entry.get("type"))
    name = _expect_non_empty_str(errors, f"{path}.name", entry.get("name"))
    if ptype is None or name is None:
        return None

    if ptype not in SUPPORTED_PRIMITIVES:
        errors.append(
            f"{path}.type: unsupported value {ptype!r}; allowed={sorted(SUPPORTED_PRIMITIVES)}"
        )
        return None

    normalized: Dict[str, object] = {"type": ptype, "name": name}
    if "distance_mode_override" in entry:
        mode_override = _expect_non_empty_str(
            errors,
            f"{path}.distance_mode_override",
            entry.get("distance_mode_override"),
        )
        if mode_override is not None:
            if mode_override not in SUPPORTED_DISTANCE_MODE_OVERRIDES:
                errors.append(
                    f"{path}.distance_mode_override: unsupported value {mode_override!r}; "
                    f"allowed={sorted(SUPPORTED_DISTANCE_MODE_OVERRIDES)}"
                )
            else:
                normalized["distance_mode_override"] = mode_override

    if ptype != "ridge":
        for field in sorted(RIDGE_V2_FIELDS):
            if field in entry:
                errors.append(f"{path}.{field}: only supported for ridge primitives")

    if ptype == "basin":
        for key in ("center", "radius", "coherence"):
            if key not in entry:
                errors.append(f"{path}.{key}: missing required key")
        if "center" in entry:
            normalized["center"] = _expect_point_2d(errors, f"{path}.center", entry["center"])
        if "radius" in entry:
            normalized["radius"] = _expect_float(errors, f"{path}.radius", entry["radius"], min_value=0.0)
        if "coherence" in entry:
            normalized["coherence"] = _expect_float(errors, f"{path}.coherence", entry["coherence"])
        parent = entry.get("parent")
        if parent is not None:
            parent_name = _expect_non_empty_str(errors, f"{path}.parent", parent)
            if parent_name is not None:
                normalized["parent"] = parent_name

    elif ptype == "ridge":
        for key in (
            "parent",
            "ridge_type",
            "inner_radius",
            "outer_radius",
            "interior_coherence",
            "exterior_coherence",
        ):
            if key not in entry:
                errors.append(f"{path}.{key}: missing required key")

        parent_name = _expect_non_empty_str(errors, f"{path}.parent", entry.get("parent"))
        if parent_name is not None:
            normalized["parent"] = parent_name

        ridge_type = _expect_non_empty_str(errors, f"{path}.ridge_type", entry.get("ridge_type"))
        if ridge_type is not None and ridge_type not in {"boundary", "internal"}:
            errors.append(f"{path}.ridge_type: unsupported value {ridge_type!r}; allowed=['boundary', 'internal']")
        if ridge_type is not None:
            normalized["ridge_type"] = ridge_type

        inner = _expect_float(errors, f"{path}.inner_radius", entry.get("inner_radius"), min_value=0.0)
        outer = _expect_float(errors, f"{path}.outer_radius", entry.get("outer_radius"), min_value=0.0)
        if inner is not None:
            normalized["inner_radius"] = inner
        if outer is not None:
            normalized["outer_radius"] = outer
        if inner is not None and outer is not None and outer <= inner:
            errors.append(f"{path}: requires outer_radius > inner_radius")

        interior = _expect_float(errors, f"{path}.interior_coherence", entry.get("interior_coherence"))
        exterior = _expect_float(errors, f"{path}.exterior_coherence", entry.get("exterior_coherence"))
        if interior is not None:
            normalized["interior_coherence"] = interior
        if exterior is not None:
            normalized["exterior_coherence"] = exterior

        if "shape_mode" in entry:
            shape_mode = _expect_non_empty_str(errors, f"{path}.shape_mode", entry.get("shape_mode"))
            if shape_mode is not None:
                if shape_mode not in SUPPORTED_RIDGE_SHAPE_MODES:
                    errors.append(
                        f"{path}.shape_mode: unsupported value {shape_mode!r}; "
                        f"allowed={sorted(SUPPORTED_RIDGE_SHAPE_MODES)}"
                    )
                else:
                    normalized["shape_mode"] = shape_mode

        if "anisotropy_ratio" in entry:
            anisotropy_ratio = _expect_float(
                errors,
                f"{path}.anisotropy_ratio",
                entry.get("anisotropy_ratio"),
                min_value=1.0,
            )
            if anisotropy_ratio is not None:
                normalized["anisotropy_ratio"] = anisotropy_ratio

        if "orientation_deg" in entry:
            orientation_deg = _expect_float(errors, f"{path}.orientation_deg", entry.get("orientation_deg"))
            if orientation_deg is not None:
                normalized["orientation_deg"] = orientation_deg

        if "angular_modulation_amplitude" in entry:
            angular_mod_amp = _expect_float_range(
                errors,
                f"{path}.angular_modulation_amplitude",
                entry.get("angular_modulation_amplitude"),
                min_value=0.0,
                max_value=0.7,
            )
            if angular_mod_amp is not None:
                normalized["angular_modulation_amplitude"] = angular_mod_amp

        if "angular_modulation_phase_deg" in entry:
            angular_mod_phase = _expect_float(
                errors,
                f"{path}.angular_modulation_phase_deg",
                entry.get("angular_modulation_phase_deg"),
            )
            if angular_mod_phase is not None:
                normalized["angular_modulation_phase_deg"] = angular_mod_phase

        effective_shape_mode = str(normalized.get("shape_mode", "circular"))
        effective_anisotropy = float(normalized.get("anisotropy_ratio", 1.0))
        if effective_shape_mode != "elliptic" and "anisotropy_ratio" in normalized and abs(effective_anisotropy - 1.0) > 1e-12:
            errors.append(f"{path}.anisotropy_ratio: must be 1.0 when shape_mode is not 'elliptic'")

    elif ptype == "valley":
        for key in ("from", "to", "path_type", "width", "coherence"):
            if key not in entry:
                errors.append(f"{path}.{key}: missing required key")

        src = _expect_non_empty_str(errors, f"{path}.from", entry.get("from"))
        dst = _expect_non_empty_str(errors, f"{path}.to", entry.get("to"))
        if src is not None:
            normalized["from"] = src
        if dst is not None:
            normalized["to"] = dst
        if src is not None and dst is not None and src == dst:
            errors.append(f"{path}: from and to must differ")

        path_type = _expect_non_empty_str(errors, f"{path}.path_type", entry.get("path_type"))
        if path_type is not None and path_type not in {"straight", "bezier", "polyline"}:
            errors.append(
                f"{path}.path_type: unsupported value {path_type!r}; allowed=['straight', 'bezier', 'polyline']"
            )
        if path_type is not None:
            normalized["path_type"] = path_type

        width = _expect_float(errors, f"{path}.width", entry.get("width"), min_value=0.0)
        coherence = _expect_float(errors, f"{path}.coherence", entry.get("coherence"))
        if width is not None:
            normalized["width"] = width
        if coherence is not None:
            normalized["coherence"] = coherence

        if "control_points" in entry:
            cps = entry["control_points"]
            if _expect_type(errors, f"{path}.control_points", cps, list):
                normalized_cps = []
                for cp_idx, cp in enumerate(cps):
                    maybe_point = _expect_point_2d(errors, f"{path}.control_points[{cp_idx}]", cp)
                    if maybe_point is not None:
                        normalized_cps.append(maybe_point)
                normalized["control_points"] = normalized_cps

    return normalized


def _validate_primitive_graph(
    normalized: Sequence[Mapping[str, object]],
    initial_flux: Optional[Mapping[str, object]],
    errors: List[str],
) -> None:
    by_name: Dict[str, Mapping[str, object]] = {}
    basin_names: Set[str] = set()

    for idx, prim in enumerate(normalized):
        name = str(prim["name"])
        if name in by_name:
            errors.append(f"primitives[{idx}].name: duplicate primitive name {name!r}")
            continue
        by_name[name] = prim
        if prim["type"] == "basin":
            basin_names.add(name)

    # Ensure references point to existing basin nodes where required.
    for idx, prim in enumerate(normalized):
        ptype = prim["type"]
        path = f"primitives[{idx}]"

        if ptype == "basin":
            parent = prim.get("parent")
            if parent is not None:
                if parent not in by_name:
                    errors.append(f"{path}.parent: unknown primitive {parent!r}")
                elif by_name[parent]["type"] != "basin":
                    errors.append(f"{path}.parent: must reference a basin, got {by_name[parent]['type']!r}")

        if ptype == "ridge":
            parent = prim.get("parent")
            if parent not in by_name:
                errors.append(f"{path}.parent: unknown primitive {parent!r}")
            elif by_name[parent]["type"] != "basin":
                errors.append(f"{path}.parent: must reference a basin, got {by_name[parent]['type']!r}")

        if ptype == "valley":
            src = prim.get("from")
            dst = prim.get("to")
            if src not in by_name:
                errors.append(f"{path}.from: unknown primitive {src!r}")
            elif by_name[src]["type"] != "basin":
                errors.append(f"{path}.from: must reference a basin, got {by_name[src]['type']!r}")
            if dst not in by_name:
                errors.append(f"{path}.to: unknown primitive {dst!r}")
            elif by_name[dst]["type"] != "basin":
                errors.append(f"{path}.to: must reference a basin, got {by_name[dst]['type']!r}")

    # Basin parent cycle detection.
    parents: Dict[str, Optional[str]] = {}
    for prim in normalized:
        if prim["type"] == "basin":
            parents[str(prim["name"])] = str(prim["parent"]) if "parent" in prim else None

    visited: Set[str] = set()
    stack: Set[str] = set()

    def dfs(node: str) -> None:
        if node in stack:
            errors.append(f"basin parent graph contains cycle at {node!r}")
            return
        if node in visited:
            return
        visited.add(node)
        stack.add(node)
        parent = parents.get(node)
        if parent is not None and parent in parents:
            dfs(parent)
        stack.remove(node)

    for basin in parents:
        dfs(basin)

    if initial_flux and isinstance(initial_flux, Mapping):
        channels = initial_flux.get("channels", [])
        if isinstance(channels, list):
            for idx, channel in enumerate(channels):
                if not isinstance(channel, Mapping):
                    continue
                src = channel.get("from")
                dst = channel.get("to")
                if isinstance(src, str) and src not in by_name:
                    errors.append(f"initial_flux.channels[{idx}].from: unknown primitive {src!r}")
                if isinstance(dst, str) and dst not in by_name:
                    errors.append(f"initial_flux.channels[{idx}].to: unknown primitive {dst!r}")


def normalize_and_validate_spec(
    spec: Mapping[str, object],
    *,
    strict_schema_version: bool = True,
) -> tuple[MutableMapping[str, object], List[str]]:
    """Normalize and validate one landscape spec.

    Returns `(normalized_spec, errors)` where `errors` is empty for valid specs.
    """
    errors: List[str] = []
    normalized: MutableMapping[str, object] = dict(spec)

    version = spec.get("schema_version")
    if strict_schema_version and version not in SUPPORTED_SCHEMA_VERSIONS:
        errors.append(
            "schema_version mismatch: expected one of "
            f"{sorted(SUPPORTED_SCHEMA_VERSIONS)!r}, got {version!r}"
        )

    meta = spec.get("meta")
    if not _expect_type(errors, "meta", meta, dict):
        meta = {}
    _validate_meta(meta, errors)

    params = spec.get("params")
    if not _expect_type(errors, "params", params, dict):
        params = {}
    _validate_params(params, errors)

    potential = spec.get("potential")
    if not _expect_type(errors, "potential", potential, dict):
        potential = {}
    _validate_potential(potential, errors)

    compile_cfg = spec.get("compile", {})
    if not _expect_type(errors, "compile", compile_cfg, dict):
        compile_cfg = {}
    _validate_compile(compile_cfg, errors)

    geometry_cfg = spec.get("geometry")
    normalized_geometry: Optional[Dict[str, object]] = None
    if geometry_cfg is not None:
        if _expect_type(errors, "geometry", geometry_cfg, dict):
            normalized_geometry = _validate_geometry(geometry_cfg, errors)

    initial_flux = spec.get("initial_flux")
    if initial_flux is not None:
        if _expect_type(errors, "initial_flux", initial_flux, dict):
            _validate_initial_flux(initial_flux, errors)

    primitives = spec.get("primitives")
    if not _expect_type(errors, "primitives", primitives, list):
        primitives = []

    normalized_primitives: List[Mapping[str, object]] = []
    for idx, prim in enumerate(primitives):
        if not _expect_type(errors, f"primitives[{idx}]", prim, dict):
            continue
        maybe = _validate_primitive_entry(prim, idx, errors)
        if maybe is not None:
            normalized_primitives.append(maybe)

    _validate_primitive_graph(normalized_primitives, initial_flux, errors)

    normalized["primitives"] = normalized_primitives
    if normalized_geometry is not None:
        normalized["geometry"] = normalized_geometry
    return normalized, errors


def validate_spec(spec: Mapping[str, object], *, strict_schema_version: bool = True) -> List[str]:
    """Validate one spec and return errors."""
    _, errors = normalize_and_validate_spec(spec, strict_schema_version=strict_schema_version)
    return errors


def validate_specs(specs: Sequence[Mapping[str, object]], *, strict_schema_version: bool = True) -> List[str]:
    """Validate multiple specs and return flattened errors with indices."""
    out: List[str] = []
    for idx, spec in enumerate(specs):
        for err in validate_spec(spec, strict_schema_version=strict_schema_version):
            out.append(f"spec[{idx}]: {err}")
    return out
