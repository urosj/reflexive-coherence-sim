#!/usr/bin/env python3
"""Paper-16 v1 canonical rotation presets and matrix-profile builders."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


CANONICAL_PRESETS: dict[str, str] = {
    "seed_only": (
        "--rotation-mode seed_only "
        "--rot-seed-kind ring "
        "--rot-seed-center auto_com "
        "--rot-seed-strength 1.0 "
        "--rot-seed-radius 0.32 "
        "--rot-seed-width 0.03"
    ),
    "warmup_vortex": (
        "--rotation-mode warmup_vortex "
        "--rot-warmup-steps 200 "
        "--rot-warmup-ramp 20 "
        "--rot-warmup-decay 20 "
        "--rot-cap-speed auto "
        "--rot-omega 0.5 "
        "--rot-sigma 0.05"
    ),
    "reflexive_gradC": (
        "--rotation-mode reflexive_gradC "
        "--rot-cap-speed auto "
        "--rot-omega 0.5 "
        "--rot-sigma 0.05"
    ),
    "reflexive_J2_memory": (
        "--rotation-mode reflexive_J2_memory "
        "--rot-cap-speed auto "
        "--rot-omega 0.5 "
        "--rot-sigma 0.05 "
        "--rot-memory-gamma 0.05"
    ),
}


@dataclass(frozen=True)
class RotationMatrixCase:
    case_id: str
    group: str
    preset_name: str
    sim_extra_args: str


def _join_flags(*chunks: str) -> str:
    return " ".join([c.strip() for c in chunks if c.strip()]).strip()


def _fmt_float(value: float) -> str:
    return f"{float(value):.12g}"


def build_rotation_matrix_cases(
    *,
    warmup_steps: Iterable[int],
    omegas: Iterable[float],
    sigmas: Iterable[float],
    memory_gammas: Iterable[float],
    include_r2b: bool,
) -> list[RotationMatrixCase]:
    cases: list[RotationMatrixCase] = []

    # Baseline / reference.
    cases.append(
        RotationMatrixCase(
            case_id="baseline-off",
            group="baseline",
            preset_name="baseline_off",
            sim_extra_args="--rotation-mode off",
        )
    )

    # R1a: seed-only morphology variants.
    cases.append(
        RotationMatrixCase(
            case_id="r1a-seed-canonical",
            group="R1a_seed_only",
            preset_name="seed_only",
            sim_extra_args=CANONICAL_PRESETS["seed_only"],
        )
    )
    cases.append(
        RotationMatrixCase(
            case_id="r1a-seed-stronger",
            group="R1a_seed_only",
            preset_name="seed_only_variant",
            sim_extra_args=_join_flags(
                "--rotation-mode seed_only",
                "--rot-seed-kind ring",
                "--rot-seed-center auto_com",
                "--rot-seed-strength 1.25",
                "--rot-seed-radius 0.28",
                "--rot-seed-width 0.03",
            ),
        )
    )

    # R1b: warmup steps x omega.
    for steps in warmup_steps:
        for omega in omegas:
            cases.append(
                RotationMatrixCase(
                    case_id=f"r1b-warmup{int(steps)}-omega{_fmt_float(omega)}",
                    group="R1b_warmup",
                    preset_name="warmup_vortex",
                    sim_extra_args=_join_flags(
                        "--rotation-mode warmup_vortex",
                        f"--rot-warmup-steps {int(steps)}",
                        "--rot-warmup-ramp 20",
                        "--rot-warmup-decay 20",
                        "--rot-cap-speed auto",
                        f"--rot-omega {_fmt_float(omega)}",
                        "--rot-sigma 0.05",
                    ),
                )
            )

    # R2: stateless omega x sigma.
    stateless_modes = ("reflexive_gradC", "reflexive_J2")
    for mode in stateless_modes:
        for omega in omegas:
            for sigma in sigmas:
                cases.append(
                    RotationMatrixCase(
                        case_id=f"r2-{mode}-omega{_fmt_float(omega)}-sigma{_fmt_float(sigma)}",
                        group="R2_stateless",
                        preset_name=mode,
                        sim_extra_args=_join_flags(
                            f"--rotation-mode {mode}",
                            "--rot-cap-speed auto",
                            f"--rot-omega {_fmt_float(omega)}",
                            f"--rot-sigma {_fmt_float(sigma)}",
                        ),
                    )
                )

    # Optional R2B memory sweep.
    if include_r2b:
        for omega in omegas:
            for sigma in sigmas:
                for gamma in memory_gammas:
                    cases.append(
                        RotationMatrixCase(
                            case_id=(
                                f"r2b-j2mem-omega{_fmt_float(omega)}-"
                                f"sigma{_fmt_float(sigma)}-gamma{_fmt_float(gamma)}"
                            ),
                            group="R2B_memory",
                            preset_name="reflexive_J2_memory",
                            sim_extra_args=_join_flags(
                                "--rotation-mode reflexive_J2_memory",
                                "--rot-cap-speed auto",
                                f"--rot-omega {_fmt_float(omega)}",
                                f"--rot-sigma {_fmt_float(sigma)}",
                                f"--rot-memory-gamma {_fmt_float(gamma)}",
                            ),
                        )
                    )

    return cases
