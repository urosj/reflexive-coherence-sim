from __future__ import annotations

import torch

from simulations.helpers.v19_guard_math import nearest_rank_quantile, relative_intervention_severity


def test_nearest_rank_quantile_contract_and_nonfinite_handling() -> None:
    values = torch.tensor([1.0, 3.0, 2.0, 4.0], dtype=torch.float32)
    q95, nonfinite_frac = nearest_rank_quantile(values, 0.95)
    assert float(q95.item()) == 4.0
    assert float(nonfinite_frac.item()) == 0.0

    q25, _ = nearest_rank_quantile(values, 0.25)
    assert float(q25.item()) == 1.0

    with_nonfinite = torch.tensor([1.0, float("nan"), float("inf"), 5.0], dtype=torch.float32)
    q50_nf, nonfinite_frac_nf = nearest_rank_quantile(with_nonfinite, 0.50, nonfinite_fill=0.0)
    assert float(nonfinite_frac_nf.item()) == 0.5
    # After non-finite fill, sorted values are [0, 0, 1, 5]; nearest-rank q50 picks index k=2 -> 0.
    assert float(q50_nf.item()) == 0.0


def test_v19_scale_to_severity_aggregate_pair_contract() -> None:
    scale_samples = torch.tensor([1.0, 0.8, 0.5, 0.2], dtype=torch.float32)
    scale_p95, _ = nearest_rank_quantile(scale_samples, 0.95)
    scale_mean = torch.mean(scale_samples)
    severity_mean = 1.0 - scale_mean
    severity_p95 = 1.0 - scale_p95

    assert float(severity_mean.item()) == 1.0 - float(scale_mean.item())
    assert float(severity_p95.item()) == 1.0 - float(scale_p95.item())


def test_relative_intervention_severity_is_monotone_and_zero_for_clean_case() -> None:
    clean = relative_intervention_severity(
        torch.tensor([0.0, 0.0], dtype=torch.float32),
        torch.tensor([0.0, 0.0], dtype=torch.float32),
    )
    assert torch.all(clean == 0.0)

    low = relative_intervention_severity(
        torch.tensor([0.1], dtype=torch.float32),
        torch.tensor([0.0], dtype=torch.float32),
    )
    high = relative_intervention_severity(
        torch.tensor([0.4], dtype=torch.float32),
        torch.tensor([0.0], dtype=torch.float32),
    )
    assert float(high.item()) > float(low.item())

    floor_hit = relative_intervention_severity(
        torch.tensor([0.1], dtype=torch.float32),
        torch.tensor([1.0], dtype=torch.float32),
    )
    assert float(floor_hit.item()) == 1.0
