from __future__ import annotations

import math

import torch


def nearest_rank_quantile(
    values: torch.Tensor,
    q: float,
    *,
    nonfinite_fill: float = 0.0,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Deterministic nearest-rank quantile with explicit non-finite handling.

    Returns `(quantile_value, nonfinite_fraction)` where non-finite inputs are
    replaced with `nonfinite_fill` before quantile selection.
    """

    flat = values.reshape(-1).to(torch.float32)
    if flat.numel() == 0:
        return (
            torch.tensor(nonfinite_fill, device=values.device, dtype=torch.float32),
            torch.tensor(0.0, device=values.device, dtype=torch.float32),
        )

    finite_mask = torch.isfinite(flat)
    nonfinite_fraction = torch.mean((~finite_mask).to(torch.float32))
    if bool(torch.all(finite_mask).item()):
        clean = flat
    else:
        fill_t = torch.full_like(flat, float(nonfinite_fill))
        clean = torch.where(finite_mask, flat, fill_t)

    q_clamped = min(1.0, max(0.0, float(q)))
    k = int(math.ceil(q_clamped * clean.numel()))
    if k < 1:
        k = 1
    if k > clean.numel():
        k = clean.numel()
    value = torch.kthvalue(clean, k).values
    return value, nonfinite_fraction


def relative_intervention_severity(
    eig_shift_rel: torch.Tensor,
    floor_hit_mask: torch.Tensor,
    *,
    cap_hit_mask: torch.Tensor | None = None,
) -> torch.Tensor:
    """Combine relative eigenshift and hard floor/cap hits into bounded severity.

    Severity is monotone in intervention strength and always clipped to [0, 1].
    """

    severity = torch.clamp(eig_shift_rel.to(torch.float32), min=0.0, max=1.0)
    severity = torch.maximum(severity, floor_hit_mask.to(torch.float32))
    if cap_hit_mask is not None:
        severity = torch.maximum(severity, cap_hit_mask.to(torch.float32))
    return torch.clamp(severity, min=0.0, max=1.0)
