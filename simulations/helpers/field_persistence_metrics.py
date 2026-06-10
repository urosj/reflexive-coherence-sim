from __future__ import annotations

import math
from typing import Any

import torch


EPS = 1e-12


def compute_field_persistence_scalars(
    *,
    C: torch.Tensor,
    mask_current: torch.Tensor | None,
    mask_prev: torch.Tensor | None,
    support_q: float = 0.05,
) -> dict[str, Any]:
    """Compute lightweight per-step field-persistence scalars on-device."""
    c = torch.nan_to_num(C, nan=0.0, posinf=0.0, neginf=0.0)
    c_pos = torch.clamp(c, min=0.0)

    q = max(1e-4, min(0.99, float(support_q)))
    flat = c_pos.reshape(-1)
    thresh = torch.quantile(flat, 1.0 - q) if flat.numel() > 0 else torch.tensor(0.0, device=c.device)

    support = c_pos >= thresh
    w = torch.where(support, c_pos, torch.zeros_like(c_pos))
    w_sum = torch.sum(w)
    if float(w_sum.item()) <= EPS:
        support = c_pos > 0.0
        w = torch.where(support, c_pos, torch.zeros_like(c_pos))
        w_sum = torch.sum(w)
    if float(w_sum.item()) <= EPS:
        support = torch.ones_like(c_pos, dtype=torch.bool)
        w = torch.ones_like(c_pos)
        w_sum = torch.sum(w)

    nx, ny = c_pos.shape[-2], c_pos.shape[-1]
    yy = torch.arange(nx, device=c.device, dtype=torch.float32).unsqueeze(1).expand(nx, ny)
    xx = torch.arange(ny, device=c.device, dtype=torch.float32).unsqueeze(0).expand(nx, ny)
    mux = torch.sum(w * xx) / (w_sum + EPS)
    muy = torch.sum(w * yy) / (w_sum + EPS)
    rg2 = torch.sum(w * ((xx - mux) ** 2 + (yy - muy) ** 2)) / (w_sum + EPS)
    rg = torch.sqrt(torch.clamp(rg2, min=0.0))

    c_max = torch.max(c_pos) if flat.numel() > 0 else torch.tensor(0.0, device=c.device)
    rms = torch.sqrt(torch.mean(c_pos * c_pos) + EPS)
    p2r = c_max / (rms + EPS)
    c_q999 = torch.quantile(flat, 0.999) if flat.numel() > 0 else torch.tensor(0.0, device=c.device)

    c_sum = torch.sum(flat)
    if float(c_sum.item()) <= EPS:
        hn = torch.tensor(0.0, device=c.device)
    else:
        p = flat / (c_sum + EPS)
        p = torch.clamp(p, min=EPS)
        h = -torch.sum(p * torch.log(p))
        hn = h / (math.log(float(flat.numel()) + EPS) + EPS)

    if mask_current is None:
        mask_cur_b = torch.ones_like(c_pos, dtype=torch.bool)
    else:
        mask_cur_b = torch.nan_to_num(mask_current, nan=0.0, posinf=0.0, neginf=0.0) > 0.5

    a_m = torch.mean(mask_cur_b.to(torch.float32))
    r_m = torch.sqrt(torch.clamp(a_m / math.pi, min=0.0))

    if mask_prev is None:
        mask_churn = torch.tensor(0.0, device=c.device)
    else:
        mask_prev_b = torch.nan_to_num(mask_prev, nan=0.0, posinf=0.0, neginf=0.0) > 0.5
        union = torch.logical_or(mask_cur_b, mask_prev_b)
        if bool(torch.any(union).item()):
            mask_churn = torch.mean(torch.logical_xor(mask_cur_b, mask_prev_b)[union].to(torch.float32))
        else:
            mask_churn = torch.tensor(0.0, device=c.device)

    return {
        "C_mass": torch.sum(c_pos),
        "C_max": c_max,
        "C_rms": rms,
        "C_q999": c_q999,
        "Rg_C": rg,
        "Aq_C": torch.mean(support.to(torch.float32)),
        "p2r_C": p2r,
        "Hn_C": hn,
        "A_M": a_m,
        "R_M": r_m,
        "mask_churn": mask_churn,
        "support_q_C": torch.tensor(q, device=c.device),
    }
