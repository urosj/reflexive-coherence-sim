from __future__ import annotations

import math

import torch

from simulations.helpers.field_persistence_metrics import compute_field_persistence_scalars


def _to_float(value: torch.Tensor | float) -> float:
    if isinstance(value, torch.Tensor):
        return float(value.detach().cpu().item())
    return float(value)


def test_uniform_field_metrics_are_well_behaved() -> None:
    c = torch.ones((4, 4), dtype=torch.float32)
    out = compute_field_persistence_scalars(C=c, mask_current=None, mask_prev=None, support_q=0.05)

    rg = _to_float(out["Rg_C"])
    aq = _to_float(out["Aq_C"])
    p2r = _to_float(out["p2r_C"])
    hn = _to_float(out["Hn_C"])
    a_m = _to_float(out["A_M"])
    r_m = _to_float(out["R_M"])
    churn = _to_float(out["mask_churn"])

    assert abs(rg - math.sqrt(2.5)) < 1e-4
    assert abs(aq - 1.0) < 1e-6
    assert abs(p2r - 1.0) < 1e-6
    assert 0.999 < hn <= 1.0
    assert abs(a_m - 1.0) < 1e-6
    assert abs(r_m - math.sqrt(1.0 / math.pi)) < 1e-6
    assert abs(churn) < 1e-6


def test_concentrated_field_has_higher_peakiness_and_lower_entropy() -> None:
    diffuse = torch.ones((8, 8), dtype=torch.float32)
    knot = torch.zeros((8, 8), dtype=torch.float32)
    knot[4, 4] = 1.0

    out_diffuse = compute_field_persistence_scalars(C=diffuse, mask_current=None, mask_prev=None, support_q=0.05)
    out_knot = compute_field_persistence_scalars(C=knot, mask_current=None, mask_prev=None, support_q=0.05)

    assert _to_float(out_knot["p2r_C"]) > _to_float(out_diffuse["p2r_C"])
    assert _to_float(out_knot["Hn_C"]) < _to_float(out_diffuse["Hn_C"])
    assert _to_float(out_knot["Rg_C"]) < _to_float(out_diffuse["Rg_C"])


def test_mask_churn_matches_union_xor_definition() -> None:
    c = torch.ones((4, 4), dtype=torch.float32)
    prev = torch.zeros((4, 4), dtype=torch.float32)
    cur = torch.zeros((4, 4), dtype=torch.float32)
    prev[:, :2] = 1.0
    cur[:, 1:3] = 1.0

    out = compute_field_persistence_scalars(C=c, mask_current=cur, mask_prev=prev, support_q=0.05)
    churn = _to_float(out["mask_churn"])

    prev_b = prev > 0.5
    cur_b = cur > 0.5
    union = torch.logical_or(prev_b, cur_b)
    expected = float(torch.logical_xor(prev_b, cur_b)[union].to(torch.float32).mean().item())
    assert abs(churn - expected) < 1e-7
