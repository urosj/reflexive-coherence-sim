# v21 Explore Compatibility Contract (Section 1)

Date: 2026-03-09

Scope:
- `v21` remains explore-only in this wave.
- Paper-20 consumer reuse is contract-based, not simulator-filename-based.
- This contract validates compatibility/readability only; it does not claim phenomenological equivalence to `v19`.

## Contract Surface

Required stage surfaces:
- `post_core_pre_closure`
- `post_g_postblend`
- `post_K_raw`
- `run_summary`

Required `run_summary` keys/types:
- `rb_term_metric_update_norm_tail200_mean: float`
- `rb_term_metric_update_norm_early200_mean: float`
- `rb_injection_norm_tail200_mean: float`
- `sim_device: str`
- `guard_schema_version: str`
- `metric_reg_mode: str`
- `K_reg_mode: str`

Required semantic provenance:
- `spark_semantics = "proxy_instability"`
- `split_semantics in {"none", "level_b_effective"}`

Field naming policy:
- wave-1 consumer-required fields are exact-name pinned,
- no alias exceptions are declared in this revision.

Cross-family compare policy:
- blocked by default,
- opt-in allowed only with:
  - `--allow-cross-family-compare`
  - `--cross-family-compare-policy-id v21_cross_family_compare_opt_in_v1`

Hook/telemetry policy:
- authoritative dt source is hook-stream (`post_core_pre_closure`),
- routeb/stability reports must remain hook-stream compatible.

Range policy:
- no global numeric-range gate in Section 1,
- range checks are only added where explicitly contractual.

Known non-goals:
- no Level-C promotion semantics,
- no claim-lane widening,
- no threshold/calibration bundle widening.

## Artifacts

Canonical contract artifact:
- `outputs/S34/v21-section1-compat-contract-cross-family-2026-03-09-r1/reports/v21_explore_compatibility_contract_v1.json`

Canonical gate artifact:
- `outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r2/reports/v21_explore_compatibility_gate_v1.json`

Proven packet/report surfaces used by this gate:
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/cell1/baseline/telemetry/simulation-v21-cuda-seed-1-1773069922-246701.jsonl`
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/cell4/baseline/telemetry/simulation-v21-cuda-seed-1-1773070142-249408.jsonl`
- `outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json`
- `outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r2/reports/dt_collapse_routeb_window_stability_v1.json`
- `outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r2/reports/dt_collapse_meta_synthesis_v1.json`
- `outputs/v21-gic-dt-collapse-confidence-2026-03-09-r2/reports/dt_collapse_confidence_layer_v1.json`
- `outputs/v21-gic-dt-collapse-context-2026-03-09-r2/reports/dt_collapse_context_index_witness_v1.json`

## Gate Entry Points

Emit contract:

```bash
./venv/bin/python experiments/scripts/v21_section1_compat_contract.py emit-contract \
  --out-dir outputs/S34/v21-section1-compat-contract-cross-family-2026-03-09-r1
```

Run gate:

```bash
./venv/bin/python experiments/scripts/v21_section1_compat_contract.py run-gate \
  --hook-stream outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/cell1/baseline/telemetry/simulation-v21-cuda-seed-1-1773069922-246701.jsonl \
  --hook-stream outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/cell4/baseline/telemetry/simulation-v21-cuda-seed-1-1773070142-249408.jsonl \
  --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json \
  --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r2/reports/dt_collapse_routeb_window_stability_v1.json \
  --meta-synthesis-report outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r2/reports/dt_collapse_meta_synthesis_v1.json \
  --confidence-report outputs/v21-gic-dt-collapse-confidence-2026-03-09-r2/reports/dt_collapse_confidence_layer_v1.json \
  --hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json \
  --allow-cross-family-compare \
  --cross-family-compare-policy-id v21_cross_family_compare_opt_in_v1 \
  --context-witness-report outputs/v21-gic-dt-collapse-context-2026-03-09-r2/reports/dt_collapse_context_index_witness_v1.json \
  --out-dir outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r2
```
