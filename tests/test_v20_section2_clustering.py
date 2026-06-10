from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section2_clustering as s2  # noqa: E402


def _make_row(landscape_id: str, seed: int, vals: dict[str, float]) -> dict:
    row_id = f"{landscape_id}__seed{seed:08d}__hash"
    return {
        "row_id": row_id,
        "pairing_key": {
            "landscape_id": landscape_id,
            "seed": seed,
            "envelope_hash": f"{landscape_id}-env",
        },
        "features": dict(vals),
        "scaled_features": dict(vals),
        "history_depth": {
            "basin_geom_accum_tail200_rb_on": 1.0e-7,
            "basin_geom_accum_tail200_rb_off": 5.0e-8,
            "basin_geom_accum_tail200_delta_on_minus_off": 5.0e-8,
            "basin_geom_accum_tail200_norm_rb_on": 5.0e-10,
            "basin_geom_accum_tail200_norm_rb_off": 2.5e-10,
            "basin_geom_accum_tail200_norm_delta_on_minus_off": 2.5e-10,
        },
        "sources": {},
    }


def _feature_manifest() -> dict:
    cols = [
        "A_rb_injection_witness",
        "B_rb_alignment_axis",
        "C_geometry_proxy",
        "D_activity_proxy",
        "E_volatility_proxy",
    ]
    rows: list[dict] = []
    # landscape alpha: two obvious groups
    for i in range(1, 7):
        if i <= 3:
            vals = dict(zip(cols, [1.0 + i * 0.1, 0.2, -0.3, 0.5, 0.1], strict=True))
        else:
            vals = dict(zip(cols, [-1.0 - i * 0.1, -0.2, 0.35, -0.4, -0.1], strict=True))
        rows.append(_make_row("alpha", i, vals))
    # landscape beta: include degenerate B (constant -> q20==q80)
    for i in range(1, 7):
        vals = dict(
            zip(
                cols,
                [0.1 * i, 0.0, (-0.2 if i % 2 else 0.2), (0.3 if i <= 3 else -0.3), 0.01 * i],
                strict=True,
            )
        )
        rows.append(_make_row("beta", i, vals))
    return {
        "schema_id": "gic_feature_manifest_v1",
        "feature_vector_columns": cols,
        "window_policy": {"window_policy_id": "v20_window_policy_tail200_early200_v1"},
        "feature_rows": rows,
    }


def test_build_section2_artifacts_deterministic(tmp_path: Path) -> None:
    manifest = _feature_manifest()
    path = tmp_path / "feature_manifest.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    a1, c1, s1, md1 = s2.build_section2_artifacts(
        feature_manifest=manifest,
        feature_manifest_path=path,
        k_min=2,
        k_max=3,
        n_resamples=4,
        resample_frac=0.8,
    )
    a2, c2, s2b, md2 = s2.build_section2_artifacts(
        feature_manifest=manifest,
        feature_manifest_path=path,
        k_min=2,
        k_max=3,
        n_resamples=4,
        resample_frac=0.8,
    )

    assert a1["assignments_hash_sha256"] == a2["assignments_hash_sha256"]
    assert c1["centroids_hash_sha256"] == c2["centroids_hash_sha256"]
    assert s1["stability_hash_sha256"] == s2b["stability_hash_sha256"]
    assert md1 == md2
    assert len(a1["landscapes"]) == 2
    assert len(c1["landscapes"]) == 2
    assert len(s1["landscapes"]) == 2
    assert a1["typology_tag_policy_id"] == "v20_typology_tag_rules_landscape_median_thresholds_v1"
    assert s1["cluster_support_policy_id"] == "v20_cluster_support_watch_min_size_v1"


def test_quantile_degenerate_fallback_and_blocking() -> None:
    manifest = _feature_manifest()
    a, _, s, _ = s2.build_section2_artifacts(
        feature_manifest=manifest,
        feature_manifest_path=Path("/tmp/f.json"),
        k_min=2,
        k_max=3,
        n_resamples=3,
        resample_frac=0.8,
    )
    beta = next(x for x in a["landscapes"] if x["landscape_id"] == "beta")
    qg = beta["quantile_guardrail"]
    assert qg["quantile_degenerate"] is True
    assert qg["sign_threshold_interpretation_blocked"] is True
    assert qg["fallback_policy_id"] == "v20_quantile_degenerate_rank_bucket_v1"
    assert qg["fallback_bucket_by_row"]
    beta_stability = next(x for x in s["landscapes"] if x["landscape_id"] == "beta")
    assert beta_stability["section11_checks"]["quantile_degenerate_hard_check_pass"] is True


def test_feature_columns_and_watchlist_contracts_present() -> None:
    manifest = _feature_manifest()
    a, c, s, _ = s2.build_section2_artifacts(
        feature_manifest=manifest,
        feature_manifest_path=Path("/tmp/f.json"),
        k_min=2,
        k_max=3,
        n_resamples=3,
        resample_frac=0.8,
    )
    cols = manifest["feature_vector_columns"]
    assert a["feature_vector_columns"] == cols
    assert c["feature_vector_columns"] == cols
    assert s["feature_vector_columns"] == cols
    for ls in s["landscapes"]:
        assert "section11_checks" in ls
        assert "section12_watchlist" in ls
        assert "feature_contract_drift" in ls["section12_watchlist"]
        assert ls["typology_tag_policy_id"] == "v20_typology_tag_rules_landscape_median_thresholds_v1"
        assert "typology_thresholds" in ls
        assert ls["cluster_support_policy_id"] == "v20_cluster_support_watch_min_size_v1"
        assert "min_cluster_support" in ls
        assert "low_support_clusters" in ls
        assert "low_support_clusters" in ls["section12_watchlist"]


def test_low_support_cluster_watchlist_warns_when_below_min_support() -> None:
    manifest = _feature_manifest()
    _, _, s, _ = s2.build_section2_artifacts(
        feature_manifest=manifest,
        feature_manifest_path=Path("/tmp/f.json"),
        k_min=2,
        k_max=2,
        n_resamples=3,
        resample_frac=0.8,
        min_cluster_support=4,
    )
    for ls in s["landscapes"]:
        assert ls["section12_watchlist"]["low_support_clusters"] == "warn"
        assert ls["section12_watchlist"]["low_support_cluster_entries"]
