# 17B - Homeostasis Experimentation Log

Date: 2026-02-24

Companion to:
- `experiments/papers/17-Homeostasis-GapAndPlan.md`
- `experiments/papers/17A-Homeostasis-ImplementationChecklist.md`
- `experiments/papers/17C-Homeostasis-ComparisonNote.md`

## Purpose

This is a rolling Paper-17 experimentation log across iterations; append new iteration sections instead of creating iteration-specific `17B` files.

This entry records the pinned Iteration-2 H1 VALUE-setpoint sweep requested on the `cell-4` imploder envelope and identifies claim-candidate rows under the current validity policy (`sat0p10`).

## Locked Setup

Common runtime:
- lane: `simulations/active/simulation-v18-cuda.py`
- envelope: `seed=1`, `nx=512`, `ny=512`, `dx=0.1`, `steps=600`, `snapshot_interval=50`
- conditioning: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `domain_adapt_strength=0.30`, `domain_adapt_interval=50`
- metric/operator knobs: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`, `operator_diagnostics=on`
- homeostat mode: `domain`, target `A_active`, setpoint `VALUE`
- saturation policy: `homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10`
- threshold manifest (resolved bundle): `saturation_eps=1e-12`, `saturation_invalid_threshold=0.10`

Sweep axes:
- `setpoint_frac in {0.70, 0.80, 0.90, 0.95, 1.00} * A_active_init_probe`
- `cap in {0.01, 0.02, 0.03, 0.05, 0.08}`
- `gain in {0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1}`

Execution note:
- full grid executed in parallel on 4 CUDA devices (`0,1,2,3`) using one worker queue per device.

## Reproduction Command

```bash
./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py --cuda-devices 0,1,2,3 --parallel-workers 4
```

## Artifact Map

Root:
- `outputs/v18-iter2-value-sweep/20260224-102241/`

Primary artifacts:
- `outputs/v18-iter2-value-sweep/20260224-102241/sweep_report.json`
- `outputs/v18-iter2-value-sweep/20260224-102241/sweep_rows.csv`
- `outputs/v18-iter2-value-sweep/20260224-102241/policy_manifest.json`
- `outputs/v18-iter2-value-sweep/20260224-102241/runs/<case_id>/result.json`

Referenced baseline/harness:
- `outputs/v18-iter2-imploder-harness/imploder_harness_report.json`

## Aggregate Results

From `sweep_report.json`:

- total cases: `175`
- valid rows (`homeostat_validity=valid`): `50`
- invalid rows: `125` (`invalid_reason=saturation` for all invalid rows)
- `sat_ok_count` (`saturation_fraction <= 0.10`): `50`
- `cap_ok_count`: `175`
- anti-mask sentinel pass (`domain_scale_used_median/max` thresholds): `139`
- morphology-improved vs baseline proxy: `75`
- final claim-candidate survivors (all filters): `15`

Saturation distribution:
- `<=0.10`: `50`
- `(0.10, 0.20]`: `9`
- `(0.20, 0.50]`: `48`
- `>0.50`: `68`

Claim-candidate distribution:
- by setpoint fraction: `{0.70: 2, 0.80: 1, 0.90: 5, 0.95: 2, 1.00: 5}`
- by gain: `{0.001: 2, 0.002: 10, 0.02: 3}`
- by cap: `{0.02: 2, 0.03: 4, 0.05: 4, 0.08: 5}`

## Top Claim-Candidate Rows (Score-ranked)

Baseline reference (`homeostat=off`):
- `R_tail_over_init=0.8240147663`
- `p2r_tail_over_init=5.7015485771`

| rank | case_id | setpoint_frac | gain | cap | sat_frac | validity | R_tail/R_init | p2r_tail/init |
|---|---|---:|---:|---:|---:|---|---:|---:|
| 1 | `f0p90_cap0p080_g0p002` | 0.90 | 0.002 | 0.08 | 0.0000 | valid | 0.8605 | 4.3922 |
| 2 | `f0p90_cap0p030_g0p002` | 0.90 | 0.002 | 0.03 | 0.0833 | valid | 0.8348 | 4.4074 |
| 3 | `f0p90_cap0p050_g0p002` | 0.90 | 0.002 | 0.05 | 0.0000 | valid | 0.8335 | 4.4379 |
| 4 | `f0p90_cap0p020_g0p002` | 0.90 | 0.002 | 0.02 | 0.0833 | valid | 0.8637 | 4.6478 |
| 5 | `f1p00_cap0p050_g0p020` | 1.00 | 0.020 | 0.05 | 0.0000 | valid | 0.8339 | 4.7219 |

## Best Row Per Setpoint Fraction (among claim candidates)

| setpoint_frac | case_id | gain | cap | sat_frac | R_tail/R_init | p2r_tail/init |
|---|---|---:|---:|---:|---:|---:|
| 0.70 | `f0p70_cap0p020_g0p001` | 0.001 | 0.02 | 0.0000 | 0.8689 | 5.3917 |
| 0.80 | `f0p80_cap0p030_g0p002` | 0.002 | 0.03 | 0.0833 | 0.8661 | 5.5742 |
| 0.90 | `f0p90_cap0p080_g0p002` | 0.002 | 0.08 | 0.0000 | 0.8605 | 4.3922 |
| 0.95 | `f0p95_cap0p050_g0p002` | 0.002 | 0.05 | 0.0000 | 0.8339 | 4.9595 |
| 1.00 | `f1p00_cap0p050_g0p020` | 0.020 | 0.05 | 0.0000 | 0.8339 | 4.7219 |

## Iteration-2 Interpretation

- The sweep confirms the same structural pattern seen in focused probes:
  - aggressive H1 settings produce stronger morphology movement but are usually saturation-invalid;
  - low-authority regimes can be valid (`sat<=0.10`) and improve imploder proxies, but gains are moderate relative to the saturation-invalid aggressive regime.
- Domain-cap invalidation was not the bottleneck in this grid (`domain_cap_hit_fraction=0` across rows).
- Saturation invalidation is the dominant claim-grade gate on this envelope (`125/175`).

## Contrast With Aggressive Harness Row

From `outputs/v18-iter2-imploder-harness/imploder_harness_report.json`:
- aggressive H1 row: `R_tail_over_init=1.5015`, `p2r_tail_over_init=0.8790`, `saturation_fraction=1.0`, `validity=invalid_for_rc_claims`, `reason=saturation`.
- sweep survivors improve over baseline while staying valid, but do not reach that aggressive morphology shift.

---

## Addendum - Small-Set Generalization Check (Cell-0 + Cell-1)

Date: 2026-02-24

Goal:
- run a small representative transfer set (top-5 + best-per-setpoint, deduped) on secondary conditions.
- verify saturation/anti-mask behavior and check for harm signatures.

Candidate set:
- source: top claim-candidates from `outputs/v18-iter2-value-sweep/20260224-102241/sweep_report.json`
- deduped configs: `8` (from requested top-5 + best-per-fraction set)

Execution command:

```bash
./venv/bin/python experiments/scripts/run_v18_iter2_candidate_generalization.py --conditions cell-0,cell-1 --headless-steps 600 --snapshot-interval 50 --cuda-devices 0,1,2,3 --parallel-workers 4 --setpoint-anchor source_init --out-dir outputs/v18-iter2-candidate-generalization-smallset
```

Artifacts:
- `outputs/v18-iter2-candidate-generalization-smallset/20260224-105640/generalization_report.json`
- `outputs/v18-iter2-candidate-generalization-smallset/20260224-105640/policy_manifest.json`
- per condition:
  - `outputs/v18-iter2-candidate-generalization-smallset/20260224-105640/cell-0/condition_report.json`
  - `outputs/v18-iter2-candidate-generalization-smallset/20260224-105640/cell-1/condition_report.json`

Note:
- `cell-0` had `A_active_init=0` under per-condition init probe, so this run used `--setpoint-anchor source_init` (cell-4 source anchor) to preserve candidate semantics and avoid degenerate `VALUE=0`.

Frozen policy ids (metadata-level):
- `homeostat_validity_precedence_policy_id=homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10`
- `homeostat_saturation_step_policy_id=clamp_delta_action_eps1e-12_v1`
- `low_bandwidth_policy_id=domain_remap_interval_gate_v1`
- `A_active_policy_id=A0_postRK2_preRemap_thr0p5_nomorph`
- `setpoint_anchor_policy_id=value_anchor_source_init_v1` (for this transfer run)
- `morph_proxy_policy_id=morph_proxy_v1_p2r_down_and_r_toward_1`
- `candidate_set_policy_id=iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1`

### Cell-0 outcome

Baseline (`off`):
- `R_tail_over_init=1.2637`
- `p2r_tail_over_init=1.3214`

Small-set summary:
- valid rows: `8/8`
- sat-ok rows (`<=0.10`): `8/8`
- anti-mask indicators: `domain_scale_used_median ~ 1.0002..1.0013`, `domain_scale_used_max <= 1.0029` (except mild drift on one row still far from masking thresholds)
- morphology-improved vs baseline proxy: `7/8`

Harm signature:
- one row (`f1p00_cap0p050_g0p020`) worsened the proxy (`R_tail_over_init=1.7055`) despite sat-ok.

### Cell-1 outcome

Baseline (`off`):
- `R_tail_over_init=1.0060`
- `p2r_tail_over_init=11.3236`

Small-set summary:
- valid rows: `8/8`
- sat-ok rows (`<=0.10`): `8/8`
- anti-mask indicators: `domain_scale_used_median ~ 1.0055..1.0063`, `domain_scale_used_max <= 1.0132` (no masking-like drift)
- morphology-improved vs baseline proxy: `0/8` with current proxy criterion (all rows moved `R_tail_over_init` further from 1.0 while `p2r` improved)

Interpretation:
- Saturation and anti-mask constraints transferred cleanly to both secondary conditions.
- Proxy efficacy transfer is condition-dependent:
  - positive on `cell-0` (mostly),
  - mixed/negative on `cell-1` under the current strict morphology-improvement criterion.

---

## Addendum - Iteration-3 Sidecars + Strict Verifier (v18)

Date: 2026-02-24

Goal:
- harden homeostasis identity/provenance for TierB/TierC strict comparability:
  - `homeostat_config.json`,
  - canonical `homeostat_config_hash`,
  - strict envelope equality checks (`mode`, resolved bundle, hash, dt-policy/hash),
  - required semantics-manifest keys present (or strict failure).

### Code-path changes exercised

- `simulations/active/simulation-v18-cuda.py`
  - emits `homeostat_config.json` sidecar (telemetry run root),
  - computes/emits `homeostat_config_hash`,
  - emits dt witnesses (`dt_policy`, `dt_hash`, summary stats),
  - emits `homeostat_semantics_manifest` in telemetry/run-summary/sidecar (frozen policy/threshold IDs),
  - emits provenance guard fields (`homeostat_source_scope`, `homeostat_allow_post_intervention_source`, `homeostat_uses_post_intervention_source`, `homeostat_source_guard_policy_id`).
- `experiments/scripts/run_readback_tierB.py`
  - homeostat branch packet extraction/synthesis,
  - strict homeostat envelope guard,
  - semantics-manifest presence + equality checks,
  - `--homeostat-mode-mismatch-allowed` opt-out,
  - score/report/artifact payload threading.
- `experiments/scripts/run_readback_tierC.py`
  - threads `--homeostat-mode-mismatch-allowed` and carries homeostat envelope fields.
- `experiments/scripts/verify_readback_audit_packet.py`
  - strict homeostat envelope verification + false-clean guard.

### TierB strict smoke command

```bash
python experiments/scripts/run_readback_tierB.py --sim-script simulations/active/simulation-v18-cuda.py --python-bin ./venv/bin/python --seed 1 --nx 32 --ny 32 --dx 0.1 --snapshot-interval 100 --storage-mode memory --steps 6 --beta-rb-baseline 0.0 --beta-rb 1.0 --frg-beta2 2.0 --active-q-pct 5 --rli-origin-q-pct 5 --field-interval 1 --field-downsample 2 --out-dir outputs/v18-iter3-tierb-smoke --sim-extra-args '--no-vispy --closure-mode off --nonlocal-mode off --domain-mode fixed --homeostat-mode off'
```

Primary artifacts:
- `outputs/v18-iter3-tierb-smoke/simulation-v18-cuda/seed-1/scores.json`
- `outputs/v18-iter3-tierb-smoke/simulation-v18-cuda/seed-1/baseline/homeostat_config.json`
- `outputs/v18-iter3-tierb-smoke/simulation-v18-cuda/seed-1/rb/homeostat_config.json`
- `outputs/v18-iter3-tierb-smoke/simulation-v18-cuda/seed-1/rb2/homeostat_config.json`

Observed key witnesses (from `scores.json`):
- `frg_envelope_clean=true`
- `homeostat_envelope_clean=true`
- `homeostat_config_hash=0ecf6fe37553a8072f03c976d6202809c60273bca3c704f31e58270dcbedd442`
- branch-equal `homeostat_config_hash_by_branch`
- branch-equal `homeostat_dt_policy_by_branch={baseline:fixed,rb:fixed,rb2:fixed}`
- branch-equal `homeostat_dt_hash_by_branch`
- branch-equal `homeostat_semantics_manifest_by_branch`
- `homeostat_semantics_missing_by_branch={baseline:[],rb:[],rb2:[]}`
- `homeostat_envelope_issues=[]`

### Packet verifier command

```bash
python experiments/scripts/verify_readback_audit_packet.py --packets-root outputs/v18-iter3-tierb-smoke
```

Verifier artifacts:
- `outputs/v18-iter3-tierb-smoke/verification.json`
- `outputs/v18-iter3-tierb-smoke/verification.md`

Observed verifier result:
- `passed=1`, `failed=0`

### Iteration-3 test batch

```bash
PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v18_homeostat_iter1_scaffold_contract.py tests/test_rotation_envelope_verifier_contract.py tests/test_homeostat_envelope_verifier_contract.py tests/test_homeostat_hash_canonicalization.py tests/test_rotation_hash_canonicalization.py
```

Observed result:
- `27 passed in 24.47s`

New/extended test coverage:
- runtime sidecar/hash emission contract (v18),
- homeostat hash canonicalization behavior,
- strict verifier rejection for mode/hash/dt/provenance drift,
- false-clean (`frg_envelope_clean=true`) rejection when homeostat envelope is dirty.

---

## Addendum - Iteration-3 Closeout: Canonical Regression Candidate Set + Nightly Smoke

Date: 2026-02-24

Goal:
- freeze the canonical candidate set in-repo and wire a tiny TierB/TierC nightly drift detector against strict homeostat identity semantics.

Added artifacts:
- Canonical candidate manifest:
  - `experiments/scripts/manifests/homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json`
  - includes:
    - `candidate_set_policy_id=iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1`,
    - pinned policy ids (`sat0p10`, saturation-step, low-bandwidth, `A_active`),
    - threshold manifest,
    - source-init anchor (`A_active_init_source_value`),
    - full 8-config set + `smoke_subset_default_case_ids`.
- Nightly smoke runner:
  - `experiments/scripts/run_v18_homeostat_nightly_smoke.py`
  - `experiments/scripts/run_v18_homeostat_nightly_smoke.sh`
  - reason:
    - executes tiny TierB/TierC packets on a default subset from the canonical set,
    - runs strict packet verifier,
    - hard-fails if semantics/hash witnesses drift (`homeostat_envelope_clean`, `homeostat_config_hash`, `homeostat_semantics_manifest_by_branch`, `homeostat_semantics_missing_by_branch`).

Nightly command:

```bash
bash experiments/scripts/run_v18_homeostat_nightly_smoke.sh
```

Optional smaller smoke (single case, TierB-only):

```bash
CASES=f0p90_cap0p080_g0p002 RUN_TIERC=0 bash experiments/scripts/run_v18_homeostat_nightly_smoke.sh
```

Validation sample executed (single case, TierB+TierC):
- command:
  - `CASES=f0p90_cap0p080_g0p002 OUT_DIR=outputs/v18-homeostat-nightly-smoke-validation bash experiments/scripts/run_v18_homeostat_nightly_smoke.sh`
- artifact:
  - `outputs/v18-homeostat-nightly-smoke-validation/20260224-120036/nightly_smoke_summary.json`
- observed:
  - TierB/TierC both strict-clean with identical `homeostat_config_hash` for the case.

---

## Addendum - Iteration-4 Matrix (v18) + Parallel Sidecar Race Fix

Date: 2026-02-24

Goal:
- execute Iteration-4 `v18` homeostasis-only matrix on imploder + secondary condition with strict TierC verification and machine-readable ledger outputs.

### New scripts and reason

- `experiments/scripts/run_v18_iteration4_matrix.py`
  - reason: canonical Iteration-4 matrix runner (TierC-backed), stable `run_id`, per-condition `envelope_hash`, strict verifier option, row ledger outputs.
- `experiments/scripts/run_v18_iteration4_matrix.sh`
  - reason: shell wrapper for reproducible env-driven execution (`CUDA_DEVICES`, `PARALLEL_WORKERS`, `CASES`, `VERIFY_EACH`, horizon knobs).

### Initial matrix run issue (and fix)

Initial fast-horizon run:

```bash
CUDA_DEVICES=0,1,2,3 PARALLEL_WORKERS=4 VERIFY_EACH=1 STEPS=120 SNAPSHOT_INTERVAL=50 OUT_DIR=outputs/v18-iter4-homeostat-matrix-fast120 bash experiments/scripts/run_v18_iteration4_matrix.sh
```

Observed failure:
- one row failed strict envelope equality with:
  - `homeostat_config_hash_mismatch:rb, homeostat_config_hash_mismatch:rb2`
- root cause:
  - `simulation-v18-cuda.py` wrote readback sidecar to shared path `outputs/readback-telemetry/homeostat_config.json` (same filename across concurrent runs), allowing overwrite races.

Fix applied:
- `simulations/active/simulation-v18-cuda.py`
  - now emits per-telemetry sidecar path as primary (`<telemetry>.homeostat_config.json`), keeps legacy path as compatibility secondary.
- `experiments/scripts/run_readback_tierB.py`
  - now prefers per-telemetry sidecar path and falls back to legacy shared filename.
- test coverage:
  - `tests/test_v18_homeostat_iter1_scaffold_contract.py` asserts per-telemetry sidecar path contract.
  - `tests/test_v18_iteration4_matrix_contract.py` asserts TierB per-telemetry sidecar preference code path exists.

Targeted regression tests after fix:

```bash
PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v18_homeostat_iter1_scaffold_contract.py::test_v18_homeostat_sidecar_and_hash_are_emitted_and_canonical tests/test_v18_iteration4_matrix_contract.py::test_tierb_prefers_per_telemetry_homeostat_sidecar_path tests/test_homeostat_envelope_verifier_contract.py
```

Observed:
- `7 passed in 4.06s`

### Final Iteration-4 matrix run (clean)

Command:

```bash
CUDA_DEVICES=0,1,2,3 PARALLEL_WORKERS=4 VERIFY_EACH=1 STEPS=120 SNAPSHOT_INTERVAL=50 OUT_DIR=outputs/v18-iter4-homeostat-matrix-fast120-r2 bash experiments/scripts/run_v18_iteration4_matrix.sh
```

Matrix root:
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944`

Primary artifacts:
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/matrix_manifest.json`
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/iteration4_matrix_rows.json`
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/iteration4_matrix_rows.tsv`
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/comparison_note.md`

Observed matrix witnesses:
- rows: `18` (baseline + 8 candidates for each of `cell-4`, `cell-1`)
- strict envelope cleanliness:
  - `frg_envelope_clean=true` for all rows
  - `homeostat_envelope_clean=true` for all rows
- validity/safety:
  - `homeostat_validity=valid` for all rows
  - `homeostat_saturation_fraction=0.0` max
  - `domain_cap_hit_fraction=0.0` max
- ledger identity:
  - stable row `run_id`,
  - per-condition `envelope_hash` embedded in manifest/rows,
  - per-case `homeostat_config_hash` values now deterministic and case-distinct under parallel execution.

Quick outcome read:
- `cell-4`: `p2r` improved in `5/8` candidate rows vs baseline.
- `cell-1`: `p2r` improved in `7/8` candidate rows vs baseline.
- all rows remained strict-clean and claim-valid under current saturation/cap-hit gates.

Interpretation boundary (no overclaim):
- These Iteration-4 claims are bounded to currently enforced runtime gates (`saturation`, `domain_cap_hit`) plus strict provenance/envelope cleanliness.
- Dominance/leakage/masked-stabilization runtime invalidation wiring is still listed as incomplete in Section 6 checklist and is not claimed as enforced here.

Baseline comparability guard:
- Iteration-4 matrix baselines come from fast matrix horizon (`steps=120`, TierC/TierB packet path).
- Earlier Iteration-2 baseline values (for example `cell-4 p2r_tail_over_init~5.70`) come from a different locked pack (`steps=600`, sweep harness path).
- Cross-pack numeric deltas should not be interpreted as semantic drift; comparisons are valid within each locked pack/horizon/proxy pipeline.

### Post-change nightly smoke

Command:

```bash
CASES=f0p90_cap0p080_g0p002 RUN_TIERC=0 OUT_DIR=outputs/v18-homeostat-nightly-post-iter4-r2 bash experiments/scripts/run_v18_homeostat_nightly_smoke.sh
```

Artifact:
- `outputs/v18-homeostat-nightly-post-iter4-r2/20260224-125725/nightly_smoke_summary.json`

Observed:
- nightly smoke passed; strict semantics/hash witnesses remained green.

### Iteration-4 test batch

```bash
PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v18_iteration4_matrix_contract.py tests/test_v18_homeostat_nightly_smoke_contract.py tests/test_homeostat_envelope_verifier_contract.py tests/test_homeostat_hash_canonicalization.py tests/test_v18_homeostat_iter1_scaffold_contract.py
```

Observed:
- `26 passed in 24.53s`

---

## Addendum - Iteration-5 Matrix (`v17` v2 Rotation x Homeostasis)

Date: 2026-02-24

Goal:
- integrate H1 into `v17` (`v17` v2) without changing Paper-16 rotation semantics,
- execute strict TierC matrix with rotation-only vs homeostat-only vs combined rows,
- publish machine-readable outputs and contract tests.

### New scripts/manifests and reason

- `experiments/scripts/run_v17_iteration5_matrix.py`
  - reason: canonical Iteration-5 matrix runner for `v17` v2 with strict verifier default, stable row ids, envelope hashes, and machine-readable row ledgers.
- `experiments/scripts/run_v17_iteration5_matrix.sh`
  - reason: reproducible env-wrapper for multi-GPU runs and case filters.
- `experiments/scripts/manifests/homeostat_cli_presets_v1_v2.json`
  - reason: Section-10A pinned preset/policy manifest (`v18` baseline + H1 conservative + H2-disabled exploratory placeholder + `v17` v2 combined preset).
- `tests/test_v17_iteration5_homeostat_contract.py`
  - reason: Iteration-5 matrix/wrapper + preset + tiny-run hash/engagement contract lock.

### Iteration-5 matrix command

```bash
CUDA_DEVICES=0,1,2,3 PARALLEL_WORKERS=4 VERIFY_EACH=1 STEPS=120 SNAPSHOT_INTERVAL=50 OUT_DIR=outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2 bash experiments/scripts/run_v17_iteration5_matrix.sh
```

Artifact root:
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004`

Primary artifacts:
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/matrix_manifest.json`
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/iteration5_matrix_rows.json`
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/iteration5_matrix_rows.tsv`
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/comparison_note.md`

Observed matrix witnesses:
- rows: `14` (`2` conditions x `7` cases),
- strict cleanliness:
  - `frg_envelope_clean=true` on all rows,
  - `homeostat_envelope_clean=true` on all rows,
- validity/safety:
  - `homeostat_validity=valid` on all rows,
  - `homeostat_saturation_fraction=0.0` max,
  - `domain_cap_hit_fraction=0.0` max,
- identity:
  - row ledger includes per-row `rotation_config_hash`, `homeostat_config_hash`, `intervention_config_hash`,
  - per-condition `envelope_hash` present in manifest and rows.

### Case family executed (per condition)

- baseline:
  - `baseline-off`
- rotation-only controls:
  - `rotation-seed-only`
  - `rotation-seed-stronger`
- homeostat-only controls:
  - `homeostat-domain-value-g0p001-cap0p03`
  - `homeostat-domain-value-g0p002-cap0p05`
- combined grid:
  - `combined-seed-g0p001-cap0p03`
  - `combined-seed-g0p002-cap0p05`

### Strict-clean case reduction note (2x7)

- Initial broader `v17` case family (`reflexive_gradC` / `warmup_vortex` with EMA-setpoint homeostat) failed strict default envelope checks (`dt_hash_mismatch`, `homeostat_config_hash_mismatch`) under TierB/TierC.
- Iteration-5 final pack was reduced to the strict-clean subset (seed-only rotation + VALUE setpoint homeostat cases) so every reported row remains strict-clean and claim-auditable.

### Strict-comparability evidence for removed families

Repro probes (same envelope class, strict default):

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_readback_tierC.py --sim-script simulations/active/simulation-v17-cuda.py --python-bin ./venv/bin/python --seed 1 --nx 512 --ny 512 --dx 0.1 --steps 80 --snapshot-interval 40 --storage-mode memory --beta-star 1.0 --beta-delta 0.1 --ocr-mask-q 5 --field-interval 1 --field-downsample 2 --out-dir /tmp/v17_iter5_removed_probe_reflexive --sim-extra-args '--no-vispy --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --rotation-mode reflexive_gradC --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05 --closure-mode soft --nonlocal-mode off --domain-mode fixed --homeostat-mode off --homeostat-target A_active --homeostat-setpoint init --homeostat-gain 0.0 --homeostat-cap 0.0 --homeostat-ema-gamma 0.02 --homeostat-source-shape mask_high --homeostat-source-cap 0.0 --homeostat-source-balance global'

CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_readback_tierC.py --sim-script simulations/active/simulation-v17-cuda.py --python-bin ./venv/bin/python --seed 1 --nx 512 --ny 512 --dx 0.1 --steps 80 --snapshot-interval 40 --storage-mode memory --beta-star 1.0 --beta-delta 0.1 --ocr-mask-q 5 --field-interval 1 --field-downsample 2 --out-dir /tmp/v17_iter5_removed_probe_combined_warmup --sim-extra-args '--no-vispy --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --rotation-mode warmup_vortex --rot-warmup-steps 80 --rot-warmup-ramp 20 --rot-warmup-decay 20 --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05 --closure-mode soft --nonlocal-mode off --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 1 --homeostat-mode domain --homeostat-target A_active --homeostat-setpoint EMA --homeostat-gain 0.002 --homeostat-cap 0.05 --homeostat-ema-gamma 0.02 --homeostat-source-shape mask_high --homeostat-source-cap 0.0 --homeostat-source-balance global'
```

Verifier failure messages:
- reflexive case:
  - `Homeostat envelope mismatch across baseline/rb/rb2 under strict policy: dt_hash_mismatch:rb, dt_hash_mismatch:rb2, homeostat_config_hash_mismatch:rb, homeostat_config_hash_mismatch:rb2`
- combined warmup+EMA case:
  - `Homeostat envelope mismatch across baseline/rb/rb2 under strict policy: dt_hash_mismatch:rb2, homeostat_config_hash_mismatch:rb, homeostat_config_hash_mismatch:rb2`

Per-branch witness snippet (from branch sidecars in probe outputs):
- reflexive case (`/tmp/v17_iter5_removed_probe_reflexive/simulation-v17-cuda/seed-1`):
  - `homeostat_dt_policy_by_branch={baseline:adaptive, rb:adaptive, rb2:adaptive}`
  - `homeostat_dt_hash_by_branch={baseline:88393971..., rb:04a8c73d..., rb2:8de15f54...}`
- combined warmup+EMA case (`/tmp/v17_iter5_removed_probe_combined_warmup/simulation-v17-cuda/seed-1`):
  - `homeostat_dt_policy_by_branch={baseline:adaptive, rb:adaptive, rb2:adaptive}`
  - `homeostat_dt_hash_by_branch={baseline:798e691f..., rb:798e691f..., rb2:a40d2f08...}`

Interpretation boundary:
- The rows were removed for strict comparability reasons (non-claim-grade under strict identity), not as a scientific efficacy verdict.
- Trimming to `2x7` is temporary until step/gating alignment root-cause is fixed for those families.

### Iteration-5 test batch

```bash
PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v17_rotation_scaffold_contract.py tests/test_v17_rotation_r1_semantics.py tests/test_rotation_envelope_verifier_contract.py tests/test_homeostat_envelope_verifier_contract.py tests/test_homeostat_hash_canonicalization.py tests/test_rotation_hash_canonicalization.py tests/test_v17_iteration5_homeostat_contract.py
```

Observed:
- `43 passed in 82.12s`

---

## Addendum - Iteration-5 High-value Closeout Checks

Date: 2026-02-24

Purpose:
- run the remaining low-cost/high-value checks before broadening `v17` Iteration-5 families again.

Primary artifact:
- `outputs/v17-v2-iter5-highvalue-checks/20260224-143618/highvalue_checks_summary.json`

### 1) Rotation off-parity in `v17` lane (`homeostat=off`)

Reference row:
- `outputs/v17-v2-iter5-matrix-smoke-r2/20260224-134804/runs/cell-4/rotation-seed-only/simulation-v17-cuda/seed-1`

Probe command (same envelope/case):

```bash
RC_HOMEOSTAT_SATURATION_INVALID_THRESH=0.1 RC_HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH=0.1 RC_HOMEOSTAT_VALUE_A_ACTIVE=0.15 CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_readback_tierC.py --sim-script simulations/active/simulation-v17-cuda.py --python-bin ./venv/bin/python --seed 1 --nx 512 --ny 512 --dx 0.1 --steps 40 --snapshot-interval 20 --storage-mode memory --beta-star 1.0 --beta-delta 0.1 --ocr-mask-q 5 --field-interval 1 --field-downsample 2 --out-dir /tmp/v17_iter5_check1_rotation_seed_only_cuda --sim-extra-args '--no-vispy --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --rotation-mode seed_only --rot-seed-kind ring --rot-seed-center auto_com --rot-seed-strength 1.0 --rot-seed-radius 0.32 --rot-seed-width 0.03 --closure-mode soft --nonlocal-mode off --domain-mode fixed --homeostat-mode off --homeostat-target A_active --homeostat-setpoint init --homeostat-gain 0.0 --homeostat-cap 0.0 --homeostat-ema-gamma 0.02 --homeostat-source-shape mask_high --homeostat-source-cap 0.0 --homeostat-source-balance global'
```

Observed (CUDA/outside-sandbox):
- `rotation_config_hash` exact match with frozen row,
- `homeostat_dt_hash_by_branch` exact match,
- morphology tail metrics exact match (abs diff `0.0`, tol `1e-12`).

Note:
- a CPU/sandbox rerun showed small auto-COM drift and thus different `rotation_config_hash`; parity was recovered exactly on CUDA probe.

### 2) Combined ordering/additivity guard

Evidence:
- contract test ensures source order and inputs stay additive and pre-domain:
  - `tests/test_v17_iteration5_homeostat_contract.py::test_v17_compute_pipeline_order_contract_is_additive_and_pre_domain`

### 3) Provenance negative guard

Command:

```bash
PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_homeostat_envelope_verifier_contract.py::test_verify_homeostat_envelope_rejects_post_intervention_source_drift tests/test_homeostat_envelope_verifier_contract.py::test_verify_run_dir_rejects_false_clean_attribution_on_homeostat_drift
```

Observed:
- `2 passed in 0.01s`
- strict verifier rejects provenance drift and disallows false-clean attribution.

### 4) Intervention identity hashing

Evidence:
- contract test validates intervention sidecar identity payload + canonical hash:
  - `tests/test_v17_iteration5_homeostat_contract.py::test_v17_combined_intervention_sidecar_has_canonical_identity_payload`
- payload contains:
  - `rotation_config_hash`,
  - `homeostat_config_hash`,
  - `homeostat_semantics_manifest` with pinned policy IDs.

### 5) Step-alignment / dt witness diagnostics

New witness fields added and emitted through TierB/TierC:
- `dt_sample_count_by_branch`
- `dt_step_indices_by_branch`
- `dt_common_sample_count_by_branch`
- `dt_first_divergence_step_by_branch`
- `homeostat_enabled_step_indices_by_branch`
- `homeostat_enabled_step_count_by_branch`

Observed on strict-clean probe:
- `dt_first_divergence_step_by_branch={baseline:null, rb:null, rb2:null}`
- sample counts equal across branches.

### 6) Concurrency regression smoke (`v17`, CUDA, 12 parallel jobs)

Command:

```bash
# scripted fan-out (12 jobs, 4 devices), artifact root:
/tmp/v17_iter5_concurrency_smoke_cuda
```

Observed summary (`/tmp/v17_iter5_concurrency_smoke_cuda/summary.json`):
- `jobs=12`
- `all_clean=true`
- `all_copied_paths=true` (TierB `rb` sidecar path points to copied `rb/homeostat_config.json` consistently)
- `all_src_exists=true` (source per-telemetry `*.homeostat_config.json` exists for all jobs)

### 7) Cross-lane consistency (`v18` vs `v17` with rotation off)

Shared-case probes:
- `simulation-v17-cuda.py` (`rotation-mode off`, same homeostat args)
- `simulation-v18-cuda.py` (same homeostat args)

Observed:
- identical `homeostat_config_hash`,
- identical `homeostat_semantics_manifest` / pinned policy IDs,
- expected lane difference:
  - `v17` run summary includes rotation/intervention sidecar pointers,
  - `v18` does not emit rotation/intervention pointers.

---

## Addendum - Cross-paper Comparison (Paper-13 Field Persistence + Paper-14 Readback)

Date: 2026-02-24

Goal:
- join Paper-13 field-persistence scoring with Paper-14 readback metrics on the frozen Iteration-5 `v17` v2 matrix rows (`2 x 7` strict-clean set).

Runner added:
- `experiments/scripts/run_v17_iteration5_p13_p14_compare.py`
  - runs Paper-13 tools on each row `rb` branch:
    - `extract_field_persistence.py`
    - `classify_field_failure_mode.py`
    - `score_persistence.py`
    - `score_organism_persistence.py`
  - joins outputs with packet `scores.json`/`tierC_scores.json` (Paper-14/TierB/TierC readback metrics).

Command:

```bash
./venv/bin/python experiments/scripts/run_v17_iteration5_p13_p14_compare.py --matrix-root outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004
```

Artifact root:
- `outputs/v17-v2-iter5-p13-p14-compare/20260224-145737`

Primary artifacts:
- `outputs/v17-v2-iter5-p13-p14-compare/20260224-145737/p13_p14_manifest.json`
- `outputs/v17-v2-iter5-p13-p14-compare/20260224-145737/iteration5_p13_p14_rows.json`
- `outputs/v17-v2-iter5-p13-p14-compare/20260224-145737/iteration5_p13_p14_rows.tsv`
- `outputs/v17-v2-iter5-p13-p14-compare/20260224-145737/comparison_note.md`

Observed headline comparison:
- `Paper-14/readback` (`readback_score`) tends to increase for homeostat-only and combined rows versus baseline on both cells.
- `Paper-13 composite` (`score_org`) drops strongly for homeostat-only and combined rows versus baseline on both cells.
- `rotation_only` rows preserve higher `score_org` than homeostat-only/combined while still improving readback on `cell-1`.

Cell-level median summary (from comparison note):
- `cell-1`
  - baseline: `score_org=0.4833`, `readback_score=0.6561`, `FRG_ratio_B=0.5089`
  - rotation_only: `score_org=0.4593`, `readback_score=0.9016`, `FRG_ratio_B=0.5254`
  - homeostat_only: `score_org=0.0532`, `readback_score=0.8020`, `FRG_ratio_B=0.5049`
  - combined: `score_org=0.0539`, `readback_score=0.8066`, `FRG_ratio_B=0.5094`
- `cell-4`
  - baseline: `score_org=0.5280`, `readback_score=0.5583`, `FRG_ratio_B=0.6154`
  - rotation_only: `score_org=0.4404`, `readback_score=0.5116`, `FRG_ratio_B=0.5386`
  - homeostat_only: `score_org=0.1036`, `readback_score=0.7725`, `FRG_ratio_B=0.5037`
  - combined: `score_org=0.0615`, `readback_score=0.8149`, `FRG_ratio_B=0.4960`

Interpretation boundary:
- This is a cross-paper comparison on the fast-horizon Iteration-5 matrix pack (`steps=120`) and should be interpreted within that locked envelope.
- It indicates a clear tradeoff in this pack: readback gains do not automatically imply field-persistence gains.

Immediate claim (confirmed effect):
- On this strict-clean Iteration-5 fast120 pack, VALUE-homeostat (`homeostat_only` and `combined`) improves Paper-14 readback on `cell-1` and `cell-4` versus baseline.
- Rotation-only also improves Paper-14 readback on `cell-1`.

Next learning objective:
- Prioritize mode search that improves or preserves Paper-13 persistence (`score_org`) while maintaining strict-clean attribution and the observed readback gains.
- Treat current readback-vs-persistence behavior as a measured tradeoff for learning, not as joint optimization success.

---

## Addendum - Phase-1 Representative Search (strict-clean by default)

Date: 2026-02-24

Objective (per condition, vs baseline-off in the same pack):
- primary: improve or preserve Paper-13 organism persistence (`Delta(score_org) >= 0`, plus relaxed read `>= -0.05`),
- constraint: keep strict-clean validity and positive readback (`Delta(readback_score) > 0.05`),
- keep matrix small (`2 x 16`), not a large sweep.

### Runner/scaffold updates used

- `experiments/scripts/run_v17_iteration5_matrix.py`
  - now accepts `--case-manifest` for pinned custom case families.
- `experiments/scripts/manifests/v17_iter5_p13p14_phase1_cases_v1.json`
  - frozen 16-case set:
    - baseline-off (`1`)
    - rotation-only seed strengths (`3`: `0.75/1.0/1.25`)
    - homeostat-only low-action VALUE variants (`8`)
    - combined cross (`4`)

### Phase-1 matrix run

Command:

```bash
./venv/bin/python experiments/scripts/run_v17_iteration5_matrix.py \
  --out-dir outputs/v17-v2-iter5-phase1-p13p14-search \
  --conditions cell-4=outputs/landscapes/cell-4-nx512/init_field.npz,cell-1=outputs/landscapes/cell-1-nx512/init_field.npz \
  --steps 120 --snapshot-interval 50 --field-interval 1 --field-downsample 2 \
  --parallel-workers 4 --cuda-devices 0,1,2,3 --verify-each \
  --case-manifest experiments/scripts/manifests/v17_iter5_p13p14_phase1_cases_v1.json
```

Artifact root:
- `outputs/v17-v2-iter5-phase1-p13p14-search/20260224-151319`

Primary artifacts:
- `outputs/v17-v2-iter5-phase1-p13p14-search/20260224-151319/matrix_manifest.json`
- `outputs/v17-v2-iter5-phase1-p13p14-search/20260224-151319/iteration5_matrix_rows.json`
- `outputs/v17-v2-iter5-phase1-p13p14-search/20260224-151319/iteration5_matrix_rows.tsv`
- `outputs/v17-v2-iter5-phase1-p13p14-search/20260224-151319/comparison_note.md`

Observed:
- rows: `32` (`2` cells x `16` cases),
- strict envelope: `32/32` clean (`frg_envelope_clean=true`, `homeostat_envelope_clean=true`),
- validity/safety: `32/32` with `homeostat_validity=valid`, `homeostat_saturation_fraction=0.0`, `domain_cap_hit_fraction=0.0`.

### P13/P14 join run

Command:

```bash
./venv/bin/python experiments/scripts/run_v17_iteration5_p13_p14_compare.py \
  --matrix-root outputs/v17-v2-iter5-phase1-p13p14-search/20260224-151319 \
  --out-dir outputs/v17-v2-iter5-phase1-p13p14-compare
```

Artifact root:
- `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317`

Primary artifacts:
- `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317/p13_p14_manifest.json`
- `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317/iteration5_p13_p14_rows.json`
- `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317/iteration5_p13_p14_rows.tsv`
- `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317/comparison_note.md`

### Threshold shortlist outcome (machine-derived)

Selection gates:
- strict/safety gate: strict-clean + `homeostat_validity=valid` + `saturation<=0.10` + `domain_cap_hit_fraction==0`,
- objective gate:
  - Rule A: `Delta(score_org) >= 0` and `Delta(readback_score) > 0.05`,
  - Rule B (relaxed): `Delta(score_org) >= -0.05` and `Delta(readback_score) > 0.05`.

Result artifact:
- `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317/shortlist_thresholds.json`

Observed:
- `safe_rows=30` (all non-baseline rows),
- `Rule A` survivors: `2`,
- `Rule B` survivors: `2` (same two rows).

Both survivors are the same config family on both cells:
- `homeostat-v-g0p0005-cap0p02-i3`
  - `cell-1`: `Delta(score_org)=+0.0455`, `Delta(readback_score)=+0.1702`
  - `cell-4`: `Delta(score_org)=+0.1372`, `Delta(readback_score)=+0.3840`

Interpretation:
- This phase confirms a non-empty strict-clean region where readback improves and persistence is preserved/improved on both target cells.
- In this small representative pack, that region is currently homeostat-only and low-action; rotation-only rows did not meet the positive-readback threshold simultaneously with persistence-preserving constraints.

---

## Addendum - Phase-2 Step-1 Robustness Check (600-step, per-seed baselines)

Date: 2026-02-24

Goal:
- validate whether the promoted Phase-1 winner (`homeostat-v-g0p0005-cap0p02-i3`) remains Rule-A clean at longer horizon with per-cell/per-seed pack-local baselines.

Pinned manifests/scripts:
- `experiments/scripts/manifests/phase2_manifest_v1.json`
- `experiments/scripts/manifests/v17_iter5_p13p14_phase2_step1_cases_v1.json`
- `experiments/scripts/run_v17_iteration5_phase2_step1.py`

Run command:

```bash
./venv/bin/python experiments/scripts/run_v17_iteration5_phase2_step1.py \
  --manifest experiments/scripts/manifests/phase2_manifest_v1.json \
  --parallel-workers 4 --cuda-devices 0,1,2,3 \
  --out-dir outputs/v17-v2-iter5-phase2-step1
```

Primary artifact:
- `outputs/v17-v2-iter5-phase2-step1/20260224-153627/phase2_step1_report.json`

Run structure:
- cells: `cell-1`, `cell-4`
- seeds: `1,2,3`
- per seed and per cell: `baseline-off` + winner (`2` runs)
- total: `12` simulation rows (matrix) and `6` winner-vs-baseline delta records.

Strict-clean gate outcome (winner rows):
- `strict_pass=6/6`
- all winner rows: `frg_envelope_clean=true`, `homeostat_envelope_clean=true`, `homeostat_validity=valid`,
  `homeostat_saturation_fraction=0.0`, `domain_cap_hit_fraction=0.0`.

Rule-A outcome (`Delta(score_org)>=0` and `Delta(readback_score)>0.05`):
- `ruleA_pass=0/6`
- overall step verdict: `overall_pass=false`.

Per-cell, per-seed deltas:
- `cell-1`
  - seed1: `Delta(score_org)=-0.3902`, `Delta(readback)=+0.3429`
  - seed2: `Delta(score_org)=-0.3623`, `Delta(readback)=+0.1705`
  - seed3: `Delta(score_org)=-0.3607`, `Delta(readback)=+0.0802`
- `cell-4`
  - seed1: `Delta(score_org)=-0.2893`, `Delta(readback)=+0.6268`
  - seed2: `Delta(score_org)=-0.3078`, `Delta(readback)=+0.5940`
  - seed3: `Delta(score_org)=-0.3281`, `Delta(readback)=+0.6158`

Interpretation:
- At 600-step horizon, the winner remains strictly valid and continues to increase readback, but persistence (`score_org`) regresses for all seeds on both cells.
- This fails the pinned Phase-2 promotion rule id `phase2_p13p14_joint_v1_ruleA` under the required per-seed baseline discipline.

---

## Addendum - Phase-2 Neighborhood Sweep + Checkpoint Curve

Date: 2026-02-24

Goal:
- run a small neighborhood around the Phase-1 winner and test whether any strict-clean configuration satisfies joint criteria at 600-step horizon.
- include checkpoint diagnostics (`120/240/360/480/600`) to localize where `score_org` divergence begins.

Pinned manifests/scripts:
- `experiments/scripts/manifests/v17_iter5_p13p14_phase2_neighborhood_cases_v1.json`
- `experiments/scripts/manifests/phase2_neighborhood_manifest_v1.json`
- `experiments/scripts/run_v17_iteration5_phase2_neighborhood.py`

Run command:

```bash
./venv/bin/python experiments/scripts/run_v17_iteration5_phase2_neighborhood.py \
  --manifest experiments/scripts/manifests/phase2_neighborhood_manifest_v1.json \
  --parallel-workers 4 --cuda-devices 0,1,2,3 \
  --out-dir outputs/v17-v2-iter5-phase2-neighborhood
```

Primary artifacts:
- root: `outputs/v17-v2-iter5-phase2-neighborhood/20260224-160607`
- report: `outputs/v17-v2-iter5-phase2-neighborhood/20260224-160607/phase2_neighborhood_report.json`

### Stage-1 (steps=120, seed=1) promotion

Selection policy:
- `phase2_stage1_select_ruleB_v1` (`Delta(score_org) >= -0.05`, `Delta(readback_score) > 0.05`, strict-clean required across both cells).

Promoted cases (`promotion_mode=ruleB_all_cells`):
- `homeostat-v-g0p00025-cap0p02-i3`
- `homeostat-v-g0p001-cap0p02-i3`

Both promoted cases were strict-clean and passed stage-1 selection on both cells.

### Stage-2 (steps=600, seeds 1..3) outcome

Joint rules evaluated:
- Rule A (`phase2_p13p14_joint_v1_ruleA`): `Delta(score_org) >= 0` and `Delta(readback_score) > 0.05`
- Rule B (`phase2_p13p14_joint_v1_ruleB`): `Delta(score_org) >= -0.05` and `Delta(readback_score) > 0.05`

Observed:
- strict-clean: `12/12` row-level passes (both cases, both cells, all 3 seeds),
- Rule A: `0/12` row-level passes,
- Rule B: `0/12` row-level passes.

Per-case ranges at 600-step:
- `homeostat-v-g0p00025-cap0p02-i3`
  - `cell-1`: `Delta(readback)=+0.0670..+0.2903`, `Delta(score_org)=-0.3961..-0.3663`
  - `cell-4`: `Delta(readback)=+0.5710..+0.6355`, `Delta(score_org)=-0.3157..-0.3023`
- `homeostat-v-g0p001-cap0p02-i3`
  - `cell-1`: `Delta(readback)=+0.0884..+0.3594`, `Delta(score_org)=-0.4241..-0.3715`
  - `cell-4`: `Delta(readback)=+0.5796..+0.6467`, `Delta(score_org)=-0.3222..-0.2583`

### Checkpoint diagnostic (promoted case, seed=1)

Case:
- `homeostat-v-g0p00025-cap0p02-i3`

Checkpoint records (`strict_pass=true` for all entries):
- step `120`
  - `cell-1`: `Delta(score_org)=+0.0678`, `Delta(readback)=+0.2783`
  - `cell-4`: `Delta(score_org)=+0.1115`, `Delta(readback)=+0.3840`
- step `240`
  - `cell-1`: `Delta(score_org)=-0.0436`, `Delta(readback)=+0.4294`
  - `cell-4`: `Delta(score_org)=-0.0599`, `Delta(readback)=+0.6155`
- step `360`
  - `cell-1`: `Delta(score_org)=-0.4233`, `Delta(readback)=+0.3847`
  - `cell-4`: `Delta(score_org)=-0.3622`, `Delta(readback)=+0.7051`
- step `480`
  - `cell-1`: `Delta(score_org)=-0.4315`, `Delta(readback)=+0.4089`
  - `cell-4`: `Delta(score_org)=-0.3019`, `Delta(readback)=+0.7548`
- step `600`
  - `cell-1`: `Delta(score_org)=-0.3884`, `Delta(readback)=+0.3298`
  - `cell-4`: `Delta(score_org)=-0.3157`, `Delta(readback)=+0.6054`

Note:
- checkpoint rows are from independent per-step packs (`checkpoint-step{N}`) with their own pack-local baselines; compare signs/trends, not raw equality to stage-2 seed-1 deltas.

Interpretation:
- At fast horizon (`120`), the promoted neighborhood case appears joint-positive.
- By `240` steps, `Delta(score_org)` crosses negative on both cells and stays negative through `600`, while readback gains remain positive.
- This reproduces the same long-horizon pattern as Phase-2 Step-1: strict-clean and readback-positive, but persistence-negative.

---

## Addendum - v18 Bridge Pack (Imploder vs Exploder Boundary, Frozen Harness Envelope)

Date: 2026-02-24

Goal:
- resolve where the early v18 Iter-2 "exploding cell" behavior came from and recover the boundary region on the same frozen envelope.

Frozen envelope:
- lane/script: `simulations/active/simulation-v18-cuda.py`
- same harness physics as `outputs/v18-iter2-imploder-harness`:
  - `nonlocal_mode=on`
  - `domain_mode=adaptive`, `domain_adapt_interval=50`, `domain_adapt_strength=0.30`
  - `closure_mode=soft`
  - `nx=ny=512`, `dx=0.1`, `steps=600`, `seed=1`
  - `init_field=outputs/landscapes/cell-4-nx512/init_field.npz`
- only varied knobs: `setpoint_frac` and `gain` (`cap` pinned to `0.05`).

Run command:

```bash
PYTHONUNBUFFERED=1 ./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --out-dir outputs/v18-iter2-bridge-pack \
  --setpoint-fracs 0.5,0.8,1.0,1.2,2.0,5.0,20.0,100.0,160.0 \
  --gains 0.0005,0.001,0.002,0.01,0.1,1.0,2.0 \
  --caps 0.05 \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4 \
  --headless-steps 600 \
  --snapshot-interval 50
```

Artifacts:
- `outputs/v18-iter2-bridge-pack/20260224-185309/sweep_report.json`
- `outputs/v18-iter2-bridge-pack/20260224-185309/sweep_rows.csv`
- `outputs/v18-iter2-bridge-pack/20260224-185309/policy_manifest.json`

Execution fixes applied before final run:
- fixed case-id collision in `experiments/scripts/run_v18_iter2_value_sweep.py` (`0.0005` and `0.001` no longer alias).
- added per-case `--video-out` path in the sweep runner to prevent concurrent animation collisions.

Key measured anchors:
- baseline (same envelope): `R_tail_over_init=0.8240`, `p2r_tail_over_init=5.7015`
- local setpoint anchor probe: `A_active_init=0.0009231567`
- therefore `setpoint_frac=160` corresponds to absolute `VALUE≈0.15` (the earlier extreme).

Bridge-pack summary:
- total rows: `63`
- sat-ok rows (`sat<=0.10`): `31`
- strict morph/anti-mask survivors under this report policy: `5`

Saturation/validity boundary by setpoint fraction (cap `0.05`):
- `frac=0.5`: max sat-ok gain `0.001` (gain `0.002` already saturation-invalid).
- `frac=0.8..1.2`: max sat-ok gain `0.002`.
- `frac=2.0..160.0`: max sat-ok gain `0.01`.
- for all fractions, `gain>=0.1` is saturation-invalid (`sat≈0.83..1.0`).

Exploder reproduction check (same envelope):
- `frac=160`, `gain=2.0`:
  - `homeostat_saturation_fraction=1.0`
  - `homeostat_validity=invalid_for_rc_claims`
  - `R_tail_over_init=1.2141` (expansion-side phenotype)
- this reproduces the original "high absolute VALUE + high gain" failure mode on the frozen harness envelope.

Interpretation:
- the early "exploder" was not a mysterious lane difference; it is recovered on-demand when `VALUE` is set far above local scale and authority is high.
- the usable middle region exists but is narrow and gain-sensitive; once gain reaches `0.1+`, saturation-invalid behavior dominates across the entire tested setpoint range.

---

## Addendum - Focused Deep Dive (`f100_cap0p05_g0p01` vs `f160_cap0p05_g0p01`)

Date: 2026-02-24

Reason:
- these two bridge-pack rows are both strict-clean and near the same gain frontier, but produce meaningfully different tail morphology outcomes.

Rows analyzed:
- `outputs/v18-iter2-bridge-pack/20260224-185309/runs/f100_cap0p05_g0p01/result.json`
- `outputs/v18-iter2-bridge-pack/20260224-185309/runs/f160_cap0p05_g0p01/result.json`
- baseline reference:
  - `outputs/v18-iter2-bridge-pack/20260224-185309/runs/baseline-off/result.json`
- high-gain contrast row:
  - `outputs/v18-iter2-bridge-pack/20260224-185309/runs/f160_cap0p05_g2/result.json`

### Run-summary comparison (f100 vs f160 at `gain=0.01`, `cap=0.05`)

Shared:
- `homeostat_validity=valid`
- `homeostat_saturation_fraction=0.0`
- `domain_cap_hit_fraction=0.0`
- `homeostat_enabled_steps=12` (`enabled_fraction=0.02`)
- no clamp dependence (`homeostat_cap_used_max ~0.198`, well below cap).

Differences:
- setpoint value:
  - `f100`: `homeostat_setpoint_value=0.0923156738`
  - `f160`: `homeostat_setpoint_value=0.1477050781`
- action magnitude remained very similar despite 60% larger setpoint:
  - `f100`: `homeostat_action_min=-0.00989997`
  - `f160`: `homeostat_action_min=-0.00994498`
- tail morphology:
  - baseline: `R_tail=0.8240`, `p2r_tail=5.7015`
  - `f100`: `R_tail=0.9358`, `p2r_tail=8.5496` (R improves, p2r degrades)
  - `f160`: `R_tail=0.9467`, `p2r_tail=5.1483` (both improve vs baseline)

### Step-level controller trace (12 enabled steps)

Observed directly from telemetry `post_core_pre_closure` rows:
- both rows keep normalized error near `-1` for all enabled steps.
  - `f100`: error range `[-0.9900, -0.8507]`
  - `f160`: error range `[-0.9945, -0.9262]`
- because action is `gain * error` with `gain=0.01`, both rows apply about `-0.01` each intervention.
- both stay non-saturated at every enabled step (`homeostat_saturation_frac_step=0.0` for all 12).
- both apply mild contraction ratio each enabled step:
  - `f100`: `domain_scale_ratio ~0.99010..0.99149`
  - `f160`: `domain_scale_ratio ~0.99006..0.99074`

Engaged-step morphology diagnostics:
- `f100` engaged-step `p2r_C` min/median/max: `5.75 / 14.69 / 44.16`
- `f160` engaged-step `p2r_C` min/median/max: `5.79 / 12.79 / 40.76`
- both show transient high-`p2r` episodes; `f160` settles to a much lower tail median than `f100`.

### Contrast with saturated exploder regime (same setpoint frac, high gain)

`f160_cap0p05_g2`:
- `homeostat_saturation_fraction=1.0`
- `homeostat_action=-0.05` (cap-clamped on every enabled step)
- `homeostat_invalid_reason=saturation`
- `R_tail_over_init=1.2141` (expansion-side phenotype)

This confirms:
- `f160_cap0p05_g0p01` is not in the same regime as the earlier exploder.
- the exploder corresponds to saturated high-authority control, not these low-authority non-saturated rows.

### Interpretation

- both `f100_g0p01` and `f160_g0p01` live in a non-saturated, low-authority intervention regime.
- even in that regime, tail morphology is trajectory-sensitive; similar control action can yield materially different `p2r` outcomes.
- practical implication for promotion:
  - treat these rows as interesting but not yet robust;
  - require multi-seed replay before claiming a stable "middle ground" winner.

---

## Addendum - Tight Robustness Mini-Pack (`f100`/`f160`, seeds 1 and 42)

Date: 2026-02-24

Goal:
- run the smallest robustness gate for the two watched rows on the same frozen harness envelope.

Scope:
- cases: `baseline-off`, `f100_cap0p05_g0p01`, `f160_cap0p05_g0p01`
- horizon: `600`
- seeds: `1`, `42`
- envelope: unchanged from bridge-pack/harness (`v18`, `nonlocal=on`, `domain_adapt_interval=50`, `cap=0.05`, `gain=0.01` for watched rows).

Run commands:

```bash
PYTHONUNBUFFERED=1 ./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --out-dir outputs/v18-iter2-robustness-mini \
  --seed 1 \
  --setpoint-fracs 100,160 \
  --gains 0.01 \
  --caps 0.05 \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4 \
  --headless-steps 600 \
  --snapshot-interval 50

PYTHONUNBUFFERED=1 ./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --out-dir outputs/v18-iter2-robustness-mini \
  --seed 42 \
  --setpoint-fracs 100,160 \
  --gains 0.01 \
  --caps 0.05 \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4 \
  --headless-steps 600 \
  --snapshot-interval 50
```

Artifacts:
- seed-1 report:
  - `outputs/v18-iter2-robustness-mini/20260224-191342/sweep_report.json`
- seed-42 report:
  - `outputs/v18-iter2-robustness-mini/20260224-191522/sweep_report.json`

### Gate checks

Strict/validity:
- all watched rows for both seeds remain strict-clean:
  - `homeostat_validity=valid`
  - `homeostat_saturation_fraction=0.0`
  - `domain_cap_hit_fraction=0.0`

Enabled-step timing diagnostic:
- exact `enabled_step_indices` are identical across seeds and across both watched rows:
  - `[50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600]`
- timing shift is therefore not the explanation for the seed sensitivity.

### Per-seed morphology values

Seed `1`:
- baseline-off: `R_tail_over_init=0.8240148`, `p2r_tail_over_init=5.7015486`
- `f100_cap0p05_g0p01`: `R_tail=0.9358166`, `p2r_tail=8.5495680`
- `f160_cap0p05_g0p01`: `R_tail=0.9425197`, `p2r_tail=8.5409851`

Seed `42`:
- baseline-off: `R_tail_over_init=0.9146420`, `p2r_tail_over_init=7.4179083`
- `f100_cap0p05_g0p01`: `R_tail=1.0734510`, `p2r_tail=5.7885546`
- `f160_cap0p05_g0p01`: `R_tail=1.0851915`, `p2r_tail=7.4399623`

Claim-candidate status in this mini-pack:
- seed `1`: neither watched row is morph-improved (`claim_candidate=false` for both).
- seed `42`: `f100_cap0p05_g0p01` is the lone survivor (`claim_candidate=true`), while `f160_cap0p05_g0p01` remains `claim_candidate=false`.

### Robustness verdict for `f160_cap0p05_g0p01`

Requested criterion:
- `p2r_tail_over_init` should improve vs baseline in majority/median sense.

Observed:
- `f160` improves `p2r` in `0/2` seeds:
  - seed1: worse by `+2.8394`
  - seed42: slightly worse by `+0.0221`
- median `Delta(p2r)` for `f160` is positive (worse), so median criterion also fails.
- `R_tail_over_init` moves toward 1.0 in both seeds (improves on that proxy), but this does not rescue the `p2r` failure.

Conclusion:
- `f160_cap0p05_g0p01` is **not robust** as a `p2r` improvement candidate under this two-seed mini-pack.
- classification: **improvement with tradeoff / seed-sensitive morphology**, not robust claim-candidate.

---

## Addendum - 5-Seed Tight Robustness (`f100_cap0p05_g0p01`, single-GPU controlled)

Date: 2026-02-24

Goal:
- evaluate whether `f100_cap0p05_g0p01` is a robust claim-candidate under the frozen harness envelope using five seeds.

Reason for single-GPU control:
- an initial multi-GPU batch mixed different GPU models (`RTX 5060 Ti` / `RTX 3060`), which can confound a seed-only robustness interpretation.
- final robustness verdict below is from a single-GPU controlled rerun (`CUDA device 0`) for all seeds.

Scope:
- case under test: `f100_cap0p05_g0p01`
- with per-seed pack-local baseline: `baseline-off`
- seeds: `1,2,3,42,99`
- horizon: `600`
- envelope: same frozen v18 harness envelope as bridge-pack.

Run command pattern (repeated per seed):

```bash
PYTHONUNBUFFERED=1 ./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --out-dir outputs/v18-iter2-f100-robustness-gpu0/seed-<SEED> \
  --seed <SEED> \
  --setpoint-fracs 100 \
  --gains 0.01 \
  --caps 0.05 \
  --cuda-devices 0 \
  --parallel-workers 1 \
  --headless-steps 600 \
  --snapshot-interval 50
```

Artifacts:
- root: `outputs/v18-iter2-f100-robustness-gpu0`
- per-seed reports:
  - `.../seed-1/20260224-192922/sweep_report.json`
  - `.../seed-2/20260224-193033/sweep_report.json`
  - `.../seed-3/20260224-193145/sweep_report.json`
  - `.../seed-42/20260224-193255/sweep_report.json`
  - `.../seed-99/20260224-193404/sweep_report.json`

Per-seed results (baseline-off vs f100):
- seed `1`
  - baseline: `R=0.8240148`, `p2r=5.7015486`
  - f100: `R=0.9358166`, `p2r=8.5495680`
  - `Delta(p2r)=+2.8480` (worse), `morph_improved=false`
- seed `2`
  - baseline: `R=0.9152646`, `p2r=5.6528302`
  - f100: `R=0.9867701`, `p2r=6.1609565`
  - `Delta(p2r)=+0.5081` (worse), `morph_improved=false`
- seed `3`
  - baseline: `R=0.9299651`, `p2r=4.6288203`
  - f100: `R=1.0413564`, `p2r=13.5070690`
  - `Delta(p2r)=+8.8782` (worse), `morph_improved=false`
- seed `42`
  - baseline: `R=0.9146420`, `p2r=7.4179083`
  - f100: `R=1.0734510`, `p2r=5.7885546`
  - `Delta(p2r)=-1.6294` (better), `morph_improved=true`
- seed `99`
  - baseline: `R=0.8924360`, `p2r=5.7554329`
  - f100: `R=1.0423906`, `p2r=5.2484801`
  - `Delta(p2r)=-0.5070` (better), `morph_improved=true`

Aggregate:
- strict-clean / validity gates: `5/5` pass (`valid`, `sat=0.0`, `cap_hit=0.0`)
- `morph_improved_vs_baseline`: `2/5`
- `claim_candidate`: `2/5`
- `R_tail` moved toward `1.0` in `5/5`
- `p2r` improved in `2/5`
- enabled intervention timing identical across all seeds:
  - `[50,100,150,200,250,300,350,400,450,500,550,600]`

Verdict:
- under the 5-seed controlled run, `f100_cap0p05_g0p01` is **not robust** by a majority criterion (e.g., `>=3/5`).
- classification: **seed-sensitive / fragile candidate** (strict-clean and often R-improving, but inconsistent p2r benefit).

---

## Addendum - Init-Probe Degeneracy Root-Cause Confirmation (`seed=502067237`)

Date: 2026-02-24

Goal:
- confirm whether `A_active_init_probe=0.0` came from threshold-scale mismatch vs a mask bug.

Diagnostic replay:
- run the same failing envelope/seed in `v18` with field-dump enabled, unchanged semantics:

```bash
RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=1 RC_READBACK_FIELD_INTERVAL=50 CUDA_VISIBLE_DEVICES=0 \
./venv/bin/python simulations/active/simulation-v18-cuda.py \
  --headless --no-vispy --headless-steps 60 \
  --nx 512 --ny 512 --dx 1.0 --seed 502067237 \
  --snapshot-interval 200 --storage-mode memory \
  --closure-mode soft --nonlocal-mode on \
  --operator-diagnostics --operator-diagnostics-interval 10 \
  --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50 \
  --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 \
  --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 \
  --homeostat-mode domain --homeostat-target A_active --homeostat-setpoint init \
  --homeostat-gain 0.0 --homeostat-cap 0.0 --homeostat-ema-gamma 0.02 \
  --homeostat-source-shape mask_high --homeostat-source-cap 0.0 --homeostat-source-balance global
```

Artifacts:
- telemetry:
  - `outputs/readback-telemetry/simulation-v18-cuda-seed-502067237-1771959414-1209378.jsonl`
- field dump:
  - `outputs/readback-telemetry/simulation-v18-cuda-seed-502067237-1771959414-1209378.fields.npz`

Measured at first enabled probe step (`step=50`, `post_core_pre_closure`, `C_field`):
- `homeostat_enabled=1.0`, `homeostat_measure=0.0`, `homeostat_setpoint=0.0`
- `max(C_pos)=0.4460321367`
- `p99(C_pos)=0.1431681044`
- `p95(C_pos)=0.1340863429`
- threshold (`A_active_threshold`) = `0.5`
- `count(C_pos >= 0.5)=0 / 262144`

Conclusion:
- `A_active_init=0` is mathematically forced by the frozen `A_active` policy (`A0_postRK2_preRemap_thr0p5_nomorph`) for this seed/probe state.
- this is not a mask-computation bug; it is a threshold-scale mismatch for that trajectory.

Code-change note:
- runtime/controller semantics remain unchanged;
- sweep diagnostics were refined for future-proof policy identity:
  - `init_probe_degeneracy_policy_id = init_probe_degeneracy_v1_a_active_init_empty_mask`
  - `init_probe_precedence_policy_id = init_probe_precedence_v1_degenerate_then_anchor`
  - `init_probe_action_policy_id = init_probe_action_v1_fail_fast`
  - degenerate trigger in sweep preflight is now:
    - `A_active_init_probe <= 1e-12` OR (`homeostat_a_active_count_ge_thr == 0` when present).
- existing `degenerate_init_probe.json` now includes trigger flags and the three policy IDs for deterministic audit trails.
- if fallback-on-degeneracy is added later, it should be introduced as a new action-policy ID version in semantics/hash identity.

---

## Addendum - Cell-4 Long-Horizon Drift Case (`seed=42`, `f100`, `steps=2000`)

Date: 2026-02-24

Reason:
- this case showed a visually important pattern: appears acceptable early, then degrades late.
- we captured a full timeline and windowed RHS fingerprint to locate when/where crossover occurs.

Primary run:
- `outputs/v18-iter2-f100-seed42-2000/20260224-200854`
- canonical command family:

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --out-dir outputs/v18-iter2-f100-seed42-2000 \
  --seed 42 \
  --setpoint-fracs 100 \
  --gains 0.01 \
  --caps 0.05 \
  --cuda-devices 0 \
  --parallel-workers 1 \
  --headless-steps 2000 \
  --snapshot-interval 50
```

Key artifacts:
- sweep report:
  - `outputs/v18-iter2-f100-seed42-2000/20260224-200854/sweep_report.json`
- timeline analysis:
  - `outputs/v18-iter2-f100-seed42-2000/20260224-200854/cell4_f100_seed42_steps2000_timeline_analysis.json`
- phase-window analysis:
  - `outputs/v18-iter2-f100-seed42-2000/20260224-200854/cell4_f100_seed42_steps2000_phase_windows.json`
- RHS fingerprint windows:
  - `outputs/v18-iter2-f100-seed42-2000/20260224-200854/cell4_f100_seed42_steps2000_rhs_fingerprint_windows.json`

Run summary (tail metrics):
- baseline-off:
  - `R_tail_over_init=0.7033536`
  - `p2r_tail_over_init=4.0151546`
- `f100_cap0p05_g0p01`:
  - `R_tail_over_init=0.6828960`
  - `p2r_tail_over_init=4.3347934`
- strict/safety:
  - `homeostat_validity=valid`
  - `homeostat_saturation_fraction=0.0`
  - `domain_cap_hit_fraction=0.0`

Controller behavior (long horizon):
- homeostat engagement cadence:
  - enabled every `50` steps (`40/2000`, `homeostat_enabled_fraction=0.02`)
- enabled-step signal:
  - `homeostat_measure` increases (`~0.0009 -> ~0.0350`)
  - error stays contraction-side (`~ -0.99 -> -0.61`)
  - action remains small and unclamped (`~ -0.0099 -> -0.0061`)
- aggregate nuance:
  - run-summary `homeostat_measure_median=0.0` is dominated by non-enabled steps; enabled-step median is nonzero.

### Crossover timing (from timeline analysis)

- rolling-200 median `Delta(p2r_ratio)` sign flip near step `1037`
- first sustained worse-than-baseline `p2r` (200-step criterion, post-800) near step `1218`
- `R` stays slightly better than baseline throughout this period

Interpretation from timeline:
- this is a **transient win -> slow drift -> late crossover** regime, not a sudden controller failure event.

### Phase windows (`pre`, `transition`, `post`)

Window definitions:
- pre: `900-1050`
- transition: `1050-1250`
- post: `1250-1400`

Window means (`f100 - baseline`):
- `Delta(p2r)`:
  - pre: `-3.5843` (better)
  - transition: `+0.5511` (flip begins)
  - post: `+2.6092` (worse sustained)
- `Delta(R)`:
  - pre: `+0.0088`
  - transition: `+0.0066`
  - post: `+0.0029`

Enabled vs non-enabled split (same windows):
- transition `Delta(p2r)`:
  - enabled: `+1.0891`
  - non-enabled: `+0.5374`
- post `Delta(p2r)`:
  - enabled: `+2.1080`
  - non-enabled: `+2.6228`

Implication:
- deterioration is not confined to intervention instants; non-enabled evolution contributes at least as much in post window.

### RHS fingerprint (window means, `f100 - baseline`)

All-step derived ratio deltas:
- `Delta(J/grad)`:
  - pre: `-0.4964`
  - transition: `-0.5432`
  - post: `-0.5720`
- `Delta(div/J)`:
  - pre: `+1.3158`
  - transition: `+1.7237`
  - post: `+2.3364`
- `Delta(phi/grad)`:
  - pre: `-13.0445`
  - transition: `-23.7448`
  - post: `-41.3775`

Read:
- the late `p2r` crossover correlates with a growing divergence-vs-flux imbalance (`div/J` increasing in transition/post), while `R` remains modestly favorable.

Conclusion:
- this cell-4 run is a high-value case of long-horizon structural drift under strict-clean, low-authority H1 control.
- it should be treated as a canonical “late crossover” reference for future tuning/attribution work.

---

## Addendum - Cell-4 Seed-1 Replication (`f100`, `steps=2000`)

Date: 2026-02-24

Goal:
- replicate the seed-42 long-horizon cell-4 analysis on a second seed to check mechanism stability (`div/J`, `J/grad`, crossover timing).

Run command:

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --out-dir outputs/v18-iter2-f100-seed1-2000 \
  --seed 1 \
  --setpoint-fracs 100 \
  --gains 0.01 \
  --caps 0.05 \
  --cuda-devices 0 \
  --parallel-workers 1 \
  --headless-steps 2000 \
  --snapshot-interval 50
```

Artifacts:
- pack root:
  - `outputs/v18-iter2-f100-seed1-2000/20260224-203924`
- sweep report:
  - `outputs/v18-iter2-f100-seed1-2000/20260224-203924/sweep_report.json`
- timeline:
  - `outputs/v18-iter2-f100-seed1-2000/20260224-203924/cell4_f100_seed1_steps2000_timeline_analysis.json`
- phase windows:
  - `outputs/v18-iter2-f100-seed1-2000/20260224-203924/cell4_f100_seed1_steps2000_phase_windows.json`
- RHS fingerprint:
  - `outputs/v18-iter2-f100-seed1-2000/20260224-203924/cell4_f100_seed1_steps2000_rhs_fingerprint_windows.json`

Tail summary:
- baseline-off:
  - `R_tail_over_init=0.7214230`
  - `p2r_tail_over_init=4.0485480`
- `f100_cap0p05_g0p01`:
  - `R_tail_over_init=0.6148412`
  - `p2r_tail_over_init=4.3052777`
- strict/safety:
  - `homeostat_validity=valid`
  - `homeostat_saturation_fraction=0.0`
  - `domain_cap_hit_fraction=0.0`

Crossover timing (seed-1):
- rolling-200 median sign-cross near step `679`
- first sustained worse-than-baseline (200-step criterion, post-800) near step `1119`
- no sustained “better-than-baseline” interval under the 200-step criterion after step 200

Windowed `Delta(p2r)` (`f100 - baseline`, seed-1):
- pre `900-1050`: `+1.2165`
- transition `1050-1250`: `+2.4920`
- post `1250-1400`: `+2.8368`

Enabled vs non-enabled split (seed-1):
- post `Delta(p2r)`:
  - enabled: `+2.2565`
  - non-enabled: `+2.8526`
- post `Delta(div/J)`:
  - enabled: `+2.2122`
  - non-enabled: `+2.0416`

RHS fingerprint trend (seed-1, all-step):
- `Delta(J/grad)`: `-0.2764 -> -0.3845 -> -0.4372` (pre -> transition -> post)
- `Delta(div/J)`: `+0.7882 -> +1.4603 -> +2.0460`

Cross-seed mechanism check (seed-1 vs seed-42):
- shared pattern:
  - `Delta(div/J)` increases monotonically across windows on both seeds,
  - `Delta(J/grad)` remains negative across windows on both seeds,
  - degradation is not confined to enabled steps.
- seed dependence:
  - seed-42 had an early/mid transient p2r advantage before late crossover;
  - seed-1 is p2r-disadvantaged earlier.

Conclusion:
- the proposed drift mechanism (growing divergence-per-flux imbalance with persistent lower `J/grad`) replicates across seeds, even though early morphology trajectory differs.

---

## Addendum - Phase-Core-1 Windowing Policy Freeze (`equal10`)

Date: 2026-02-24

Reason for change:
- hand-picked phase windows (`pre/transition/post`) were useful for initial diagnosis but are not envelope-agnostic.
- Phase-Core analytics are now frozen to equal fixed windows over total horizon to avoid step-location assumptions.

Policy and code:
- policy id: `rhs_windowing_v1_equal10_over_total_steps`
- window count: `10` (default)
- script:
  - `experiments/scripts/run_v18_phase_core1_sweep.py`
  - adds `--window-count` and emits `windows_meta` + per-window/all-enabled-non_enabled aggregates.

Artifact updates (same run root, analytics recomputed from existing telemetry):
- `outputs/v18-phase-core1-seed42/20260224-205004/phase_core1_report_equal10.json`
- `outputs/v18-phase-core1-seed42/20260224-205004/phase_core1_rows_equal10.csv`

Equal10 read (seed-42, `steps=2000`, `cell-4`, `f100` envelope):
- all rows remain strict/safety clean:
  - `homeostat_validity=valid` on `8/8`
  - `homeostat_saturation_fraction=0.0` on `8/8`
  - `domain_cap_hit_fraction=0.0` on `8/8`
- late-window divergence imbalance persists across all knob families:
  - `delta_div_over_J_last_window` range: `[2.0224, 2.7829]`
  - monotone drift signal (`last-first`) remains positive on all rows.
- morphology tail remains disadvantaged vs baseline on all tested rows:
  - best `delta_p2r_tail=+0.3196` (`fluxbeta-1p0`) and all rows have `delta_p2r_tail > 0`.

Implication:
- the late drift finding is not dependent on manually chosen windows; equal10 framing reproduces the same directional conclusion.

---

## Addendum - Phase-Core-1 `kiso` Follow-up (`1.0..1.3`)

Date: 2026-02-24

Goal:
- run a tight `kiso`-only sweep on the same frozen cell-4/f100 envelope.
- select the strongest `div/J` reducer and replay on seed-1.

Implementation note:
- `experiments/scripts/run_v18_phase_core1_sweep.py` now supports family-scoped runs and explicit value lists:
  - `--family {all,kiso,fluxbeta,nonlocal}`
  - `--kiso-scales`, `--kiso-base`
  - `--fluxbeta-values`, `--nonlocal-values`

### Seed-42 `kiso` sweep

Command:

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_phase_core1_sweep.py \
  --out-dir outputs/v18-phase-core1-kiso-followup \
  --seed 42 \
  --steps 2000 \
  --snapshot-interval 50 \
  --cuda-device 0 \
  --family kiso \
  --kiso-scales 1.0,1.1,1.2,1.3
```

Artifacts:
- `outputs/v18-phase-core1-kiso-followup/20260224-211447/phase_core1_report.json`
- `outputs/v18-phase-core1-kiso-followup/20260224-211447/phase_core1_rows.csv`

Baseline (seed-42):
- `R_tail_over_init=0.7033536`
- `p2r_tail_over_init=4.0151546`

Rows (all strict-clean: `valid`, `sat=0`, `cap_hit=0`):

| case | kiso scale | k_iso_eps | delta_div_over_J_last_window | delta_div_over_J_drift_last_minus_first | delta_p2r_tail | delta_p2r_last_window |
|---|---:|---:|---:|---:|---:|---:|
| `kiso-1` | 1.0 | 0.0010 | +2.7829 | +2.5928 | +0.3196 | +1.5147 |
| `kiso-1p1` | 1.1 | 0.0011 | +2.0224 | +1.8384 | +0.6615 | +2.4469 |
| `kiso-1p2` | 1.2 | 0.0012 | +1.6881 | +1.5511 | +1.2199 | +3.5621 |
| `kiso-1p3` | 1.3 | 0.0013 | +1.0993 | +0.9561 | +1.4516 | +4.6461 |

Read:
- increasing `kiso` monotonically reduces late-window `delta_div_over_J` in this sweep.
- but higher `kiso` also worsens tail/mid-late `p2r` deltas on this envelope.
- best `div/J` reducer: `kiso-1p3` (selected for seed-1 replay).

### Seed-1 replay (`kiso-1p3`)

Command:

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_phase_core1_sweep.py \
  --out-dir outputs/v18-phase-core1-kiso-followup-seed1 \
  --seed 1 \
  --steps 2000 \
  --snapshot-interval 50 \
  --cuda-device 0 \
  --family kiso \
  --kiso-scales 1.3
```

Artifacts:
- `outputs/v18-phase-core1-kiso-followup-seed1/20260224-212456/phase_core1_report.json`
- `outputs/v18-phase-core1-kiso-followup-seed1/20260224-212456/phase_core1_rows.csv`

Baseline (seed-1):
- `R_tail_over_init=0.7214230`
- `p2r_tail_over_init=4.0485480`

Replay row (`kiso-1p3`, strict-clean):
- `delta_div_over_J_last_window=+2.1716`
- `delta_div_over_J_drift_last_minus_first=+2.0426`
- `delta_p2r_tail=+0.3759`
- `delta_p2r_last_window=+1.6517`

Conclusion:
- `kiso` scaling is a real lever on `div/J` magnitude, but this tested range did not recover tail `p2r` vs baseline on either seed.
- mechanism-level improvement (`div/J` reduction) and morphology objective (`p2r`) remain misaligned in this local sweep.

---

## Addendum - Compact `fluxbeta x nonlocal` Combo Sweep (9 runs)

Date: 2026-02-24

Goal:
- run a compact joint sweep (not full one-axis enumerations) to test whether combined `fluxbeta` + `nonlocal` adjustment can improve tail `p2r`.

Exact knob mapping:
- `fluxbeta` in this harness is `RC_READBACK_BETA_RB` (env override; no dedicated CLI flag in this script path).
- nonlocal strength is CLI/runtime flag `--nonlocal-strength`.

Code support extension:
- `experiments/scripts/run_v18_phase_core1_sweep.py` adds:
  - `--family flux_nonlocal_combo`
  - combined cases over `--fluxbeta-values x --nonlocal-values`.

### Seed-42 compact combo run

Command:

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_phase_core1_sweep.py \
  --out-dir outputs/v18-phase-core1-flux-nonlocal-combo \
  --seed 42 \
  --steps 2000 \
  --snapshot-interval 50 \
  --cuda-device 0 \
  --family flux_nonlocal_combo \
  --fluxbeta-values 0.85,1.0,1.15 \
  --nonlocal-values 0.04,0.05,0.06
```

Artifacts:
- `outputs/v18-phase-core1-flux-nonlocal-combo/20260224-213648/phase_core1_report.json`
- `outputs/v18-phase-core1-flux-nonlocal-combo/20260224-213648/phase_core1_rows.csv`

Summary:
- rows: `9`
- strict/safety: `valid` on `9/9`, `sat=0` on `9/9`, `cap_hit=0` on `9/9`
- morphology: **no winners** (`delta_p2r_tail > 0` for all rows)

Best rows by objective slices:
- best tail phenotype (least bad): `combo-fb1-nl0p05` with `delta_p2r_tail=+0.3196` (still worse than baseline)
- strongest late `div/J` reduction:
  - `combo-fb1p15-nl0p05` with `delta_div_over_J_last_window=+1.2645` (vs reference `+2.7829`)
  - but `delta_p2r_tail=+1.0061` (worse morphology)

Type-A / Type-B failure classification (seed-42):
- reference row for mechanism deltas: `combo-fb1-nl0p05` (same as baseline f100 config in this matrix)
- criterion:
  - mechanism moved if either
    - `delta_div_over_J_last_window` reduced by `>=0.30`, or
    - `delta_div_over_J_drift_last_minus_first` reduced by `>=0.30`
    relative to reference.
  - Type A: morphology worse + mechanism moved.
  - Type B: morphology worse + mechanism did not move materially.
- outcome:
  - Type A: `7/8` non-reference rows
  - Type B: `1/8` (`combo-fb0p85-nl0p04`)

Read:
- this pack is mostly Type-A negative: mechanism does move, but in the wrong direction for tail `p2r`.

### Seed-1 sanity replay (single row)

Row replayed:
- `combo-fb0p85-nl0p05` (chosen as a balanced trade-off candidate from seed-42 table)

Command:

```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_v18_phase_core1_sweep.py \
  --out-dir outputs/v18-phase-core1-flux-nonlocal-combo-seed1 \
  --seed 1 \
  --steps 2000 \
  --snapshot-interval 50 \
  --cuda-device 0 \
  --family flux_nonlocal_combo \
  --fluxbeta-values 0.85 \
  --nonlocal-values 0.05
```

Artifacts:
- `outputs/v18-phase-core1-flux-nonlocal-combo-seed1/20260224-215518/phase_core1_report.json`

Seed-1 replay metrics:
- `delta_p2r_tail=+0.4858` (still worse)
- `delta_div_over_J_last_window=+1.8717`
- `delta_div_over_J_drift_last_minus_first=+1.7154`
- strict/safety remains clean (`valid`, `sat=0`, `cap_hit=0`)

Crossover timing extraction (from `post_core_pre_closure.p2r_C`, rolling median window=200):
- replay row `combo-fb0p85-nl0p05`:
  - sign-cross step: `2`
  - first sustained-worse step (200-step criterion): `1253`
- baseline f100 config on same seed (`f100_cap0p05_g0p01`, prior pack):
  - sign-cross step: `98`
  - first sustained-worse step (200-step criterion): `1318`

Conclusion:
- compact combo sweep confirms no tail-`p2r` recovery in tested range.
- seed-1 replay also remains morphology-negative and does not delay sustained crossover vs baseline f100 config.

### Phase endpoint marker

This closes the current Phase-Core analysis scope.

Frozen learning at stop point:
- late morphology degradation is dominated by slow PDE drift (not a discrete homeostat/remap-step event),
- drift signature replicates across seeds and aligns with monotone `div/J` rise,
- `kiso` is a strong `div/J` lever but trades off against `p2r`,
- compact `fluxbeta x nonlocal` sweep produced no `p2r` winners (mostly Type-A negatives).

Boundary for next work:
- stop here before any core geometry/coherence parameter changes.
- geometry/coherence tuning is explicitly deferred to the next experiment phase.
