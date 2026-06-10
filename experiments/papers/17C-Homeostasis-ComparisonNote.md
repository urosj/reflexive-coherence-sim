# 17C - Homeostasis Comparison Note

Date: 2026-02-24

Companion to:
- `experiments/papers/17-Homeostasis-GapAndPlan.md`
- `experiments/papers/17A-Homeostasis-ImplementationChecklist.md`
- `experiments/papers/17B-Homeostasis-ExperimentationLog.md`

## Scope

This is a rolling Paper-17 comparison note across iterations; append new iteration sections instead of creating iteration-specific `17C` files.

Compare three regimes on the pinned `cell-4` adaptive/nonlocal envelope:
- baseline (`homeostat=off`)
- aggressive H1 domain row (from imploder harness; saturation-invalid)
- best claim-candidate rows from the Iteration-2 VALUE sweep (`sat<=0.10`, anti-mask filter, morphology-improved filter)

## Inputs and Artifacts

- Sweep report: `outputs/v18-iter2-value-sweep/20260224-102241/sweep_report.json`
- Sweep table: `outputs/v18-iter2-value-sweep/20260224-102241/sweep_rows.csv`
- Sweep policy manifest: `outputs/v18-iter2-value-sweep/20260224-102241/policy_manifest.json`
- Aggressive harness report: `outputs/v18-iter2-imploder-harness/imploder_harness_report.json`

## Baseline vs Aggressive vs Claim-Candidate

Baseline (`off`):
- `R_tail_over_init=0.8240`
- `p2r_tail_over_init=5.7015`
- `validity=valid`

Aggressive H1 harness row:
- `R_tail_over_init=1.5015`
- `p2r_tail_over_init=0.8790`
- `saturation_fraction=1.0`
- `validity=invalid_for_rc_claims` (`reason=saturation`)

Best claim-candidate row from sweep (`f0p90_cap0p080_g0p002`):
- `R_tail_over_init=0.8605`
- `p2r_tail_over_init=4.3922`
- `saturation_fraction=0.0`
- `domain_cap_hit_fraction=0.0`
- `validity=valid`

## What Improved and What Did Not

Improved vs baseline under claim-valid rows:
- `p2r_tail_over_init` decreases materially in top survivors (best: `5.70 -> 4.39`).
- `R_tail_over_init` moves closer to 1 in several survivors (best: `0.824 -> 0.861`).
- saturation and cap-hit remain inside declared validity thresholds.

Not improved to aggressive-harness levels:
- claim-valid rows do not reproduce the large morphology shift seen in the aggressive saturating row.
- saturation gate is decisive: most stronger-action rows are disqualified (`125/175` invalid, all by saturation).

## Filtered Outcome Summary

From sweep summary:
- valid rows: `50/175`
- claim-candidate rows after all filters: `15/175`
- invalid reason breakdown: `saturation=125`, `domain_cap_hit=0`

Interpretation:
- On this envelope, H1 can provide claim-valid proxy improvements in a narrow low-authority regime.
- The largest apparent “rescue” effects are currently saturation-driven and correctly labeled non-claim-grade.

## Policy/Contract Alignment

- Saturation definition, threshold (`0.10`), and precedence policy id (`...sat0p10`) were active for this sweep.
- No H2 insertion occurred.
- Off-parity baseline remains unchanged (`dt_ok=True`, `morph_ok=True` from Iteration-1 parity lock).

---

## Addendum - Secondary Conditions (Small Representative Set)

Source run:
- `outputs/v18-iter2-candidate-generalization-smallset/20260224-105640/generalization_report.json`
- `outputs/v18-iter2-candidate-generalization-smallset/20260224-105640/policy_manifest.json`

Set used:
- deduped top-5 + best-per-setpoint claim-candidate configs from cell-4 sweep (`8` configs total), plus per-condition baseline-off.

Transfer result summary:

| condition | rows | valid | sat_ok (`<=0.10`) | proxy-improved vs baseline |
|---|---:|---:|---:|---:|
| cell-0 | 8 | 8 | 8 | 7 |
| cell-1 | 8 | 8 | 8 | 0 |

Read:
- saturation/validity transfer is stable and non-pathological on both conditions.
- anti-mask sentinels stayed clean (domain scale stayed near 1.0 in both conditions).
- efficacy transfer is not uniform:
  - `cell-0`: mostly positive under the same bounded configs,
  - `cell-1`: no rows pass the strict proxy-improvement criterion used for the sweep ranking.

Frozen transfer metadata ids:
- `candidate_set_policy_id=iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1`
- `setpoint_anchor_policy_id=value_anchor_source_init_v1` (this addendum run)
- `morph_proxy_policy_id=morph_proxy_v1_p2r_down_and_r_toward_1`
- `homeostat_saturation_step_policy_id=clamp_delta_action_eps1e-12_v1`
- `low_bandwidth_policy_id=domain_remap_interval_gate_v1`

Interpretation:
- This supports a bounded-validity claim for H1 settings but does not support a blanket efficacy claim across conditions.
- It also supports the earlier interpretation: `cell-4` is difficult under strict non-saturation constraints; stronger apparent rescue tends to live in saturation-invalid space.

---

## Addendum - Iteration-3 Identity/Strictness Check

Scope:
- compare Iteration-2 claim/effect interpretation with Iteration-3 provenance/identity hardening status.

Evidence run:
- `outputs/v18-iter3-tierb-smoke/simulation-v18-cuda/seed-1/scores.json`
- `outputs/v18-iter3-tierb-smoke/verification.json`

What changed in comparison semantics:
- Iteration-2 established bounded claim-candidate behavior and policy IDs.
- Iteration-3 adds machine-enforced identity checks for homeostasis envelope:
  - `homeostat_mode` equality across baseline/rb/rb2,
  - deep-equal `homeostat_params_resolved`,
  - `homeostat_config_hash` equality,
  - `dt_policy` + `dt_hash` equality,
  - provenance guard (`rc_only` source scope cannot consume post-intervention sources).

Observed strict-envelope witnesses (TierB smoke):
- `rotation_envelope_clean=true`
- `homeostat_envelope_clean=true`
- `frg_envelope_clean=true` (now conjunction of rotation + homeostat strict checks)
- branch-equal `homeostat_config_hash_by_branch`
- branch-equal `homeostat_dt_hash_by_branch`
- `homeostat_envelope_issues=[]`

Verifier outcome:
- `verification.json` reports `passed=1`, `failed=0`.

Interpretation:
- Iteration-2 efficacy claims now sit on a stricter Iteration-3 identity/provenance foundation.
- This closes the Paper-17 strict-comparability gate for v18 before Iteration-4 matrix expansion.

---

## Addendum - Iteration-3 Closeout: Regression Identity Baseline

To keep future comparison claims drift-detectable, the canonical Iteration-2 claim-candidate set is now frozen in-repo and wired into a tiny TierB/TierC nightly smoke:

- manifest: `experiments/scripts/manifests/homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json`
- runner: `experiments/scripts/run_v18_homeostat_nightly_smoke.py` (wrapper: `.sh`)

Comparison implication:
- Future runs can be checked against a stable `candidate_set_policy_id` + pinned semantics policy/threshold IDs before interpreting efficacy deltas.

---

## Addendum - Iteration-4 Matrix Comparison (`v18`, fast horizon)

Source pack:
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/matrix_manifest.json`
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/iteration4_matrix_rows.json`
- `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944/comparison_note.md`

Scope:
- canonical candidate-set matrix (`baseline-off` + 8 frozen claim-candidate configs),
- conditions: `cell-4` (imploder target) and `cell-1` (secondary harm-check),
- TierC strict path with per-row packet verification.

Strictness/safety read:
- rows: `18`
- `frg_envelope_clean=true` on all rows
- `homeostat_envelope_clean=true` on all rows
- `homeostat_validity=valid` on all rows
- `homeostat_saturation_fraction=0.0` and `domain_cap_hit_fraction=0.0` on all rows

Condition-level morphology read (fast horizon):
- `cell-4` baseline: `R_tail_over_init=1.1052`, `p2r_tail_over_init=2.2489`
  - `p2r` improved in `5/8` candidate rows.
  - `R` moved toward `1.0` in `4/8` candidate rows.
- `cell-1` baseline: `R_tail_over_init=1.0606`, `p2r_tail_over_init=3.0717`
  - `p2r` improved in `7/8` candidate rows.
  - `R` did not move toward `1.0` under this horizon/proxy (`0/8`).

Interpretation:
- Iteration-4 matrix confirms the Iteration-2/3 discipline under strict identity checks: bounded valid rows are reproducible and attributable.
- Fast-horizon efficacy remains condition-dependent under the current proxy; the same pattern (good `p2r`, mixed `R toward 1`) persists on `cell-1`.
- The matrix is suitable as a reproducible comparison ledger and regression gate, not a replacement for long-horizon claim-grade envelopes.

Claim-grade scope note (important):
- For this Iteration-4 pack, runtime invalidation is currently authoritative for:
  - `saturation`,
  - `domain_cap_hit`,
  - provenance/identity strictness (via envelope/verifier checks).
- Dominance/leakage/masked-stabilization are not yet fully wired as runtime invalid reasons in `v18` run summary.
- Therefore, this pack should be interpreted as claim-grade only with respect to currently enforced gates; do not over-attribute beyond those gates.

Baseline comparability note (to avoid false drift interpretation):
- The Iteration-4 baseline values in this section (`cell-4 p2r_tail_over_init~2.2489`) are from:
  - `outputs/v18-iter4-homeostat-matrix-fast120-r2/20260224-124944`
  - horizon `steps=120` (fast matrix horizon, TierC/TierB packet path).
- Earlier Iteration-2 baseline references (`cell-4 p2r_tail_over_init~5.7015`) are from:
  - `outputs/v18-iter2-value-sweep/20260224-102241/sweep_report.json`
  - horizon `steps=600` (direct sweep harness path).
- These numbers are not expected to match numerically across packs; compare rows only within the same locked pack/horizon/proxy pipeline.

Parallel-run consistency note:
- During first Iteration-4 execution, a strict mismatch false-positive exposed a shared sidecar filename race under parallel runs.
- After sidecar path fix (`*.homeostat_config.json` primary path + TierB preference), the full matrix rerun completed strict-clean with deterministic per-case hashes.

---

## Addendum - Iteration-5 Comparison (`v17` v2 Rotation x Homeostasis)

Source pack:
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/matrix_manifest.json`
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/iteration5_matrix_rows.json`
- `outputs/v17-v2-iter5-rotation-homeostat-matrix-fast120-r2/20260224-135004/comparison_note.md`

Scope:
- `v17` v2 combined lane (`rotation + H1 domain`) with strict TierC packet path,
- conditions: `cell-4` (imploder) + `cell-1` (secondary),
- matrix families per condition: baseline + rotation-only + homeostat-only + combined.

Observed strictness/safety:
- rows: `14` (`2 x 7`),
- `frg_envelope_clean=true` on all rows,
- `homeostat_envelope_clean=true` on all rows,
- `homeostat_validity=valid` on all rows,
- `homeostat_saturation_fraction=0.0` and `domain_cap_hit_fraction=0.0` on all rows.

Cell-level read (fast horizon):
- `cell-4` baseline: `R_tail_over_init=1.1458`, `p2r_tail_over_init=3.4067`
  - rotation-only: `p2r` improved in `1/2`, `R toward 1` in `2/2`.
  - homeostat-only: `p2r` improved in `2/2`, `R toward 1` in `0/2`.
  - combined: `p2r` improved in `2/2`, `R toward 1` in `0/2`.
- `cell-1` baseline: `R_tail_over_init=1.4150`, `p2r_tail_over_init=3.7933`
  - rotation-only: `p2r` improved in `2/2`, `R toward 1` in `2/2`.
  - homeostat-only: `p2r` improved in `2/2`, `R toward 1` in `2/2`.
  - combined: `p2r` improved in `2/2`, `R toward 1` in `2/2`.

Interpretation:
- Iteration-5 closes the combined-lane strictness gate: all included `v17` v2 rows are strict-clean and claim-auditable under current runtime invalidation gates.
- The combined lane is operational and reproducible with explicit intervention identity (`rotation_config_hash`, `homeostat_config_hash`, `intervention_config_hash`) on every row.

Matrix-design note (`2x7` vs `2x9`):
- A broader candidate family using reflexive/warmup rotation + EMA setpoint produced strict envelope mismatches (`dt_hash`/`homeostat_config_hash`) under default strict policy.
- Final Iteration-5 pack intentionally keeps the strict-clean subset (`seed_only` rotation + `VALUE` setpoint homeostat cases) so comparison claims stay fully attributable.
- Minimal repro evidence for removed families:
  - reflexive case strict error: `dt_hash_mismatch:rb, dt_hash_mismatch:rb2, homeostat_config_hash_mismatch:rb, homeostat_config_hash_mismatch:rb2`
  - combined warmup+EMA strict error: `dt_hash_mismatch:rb2, homeostat_config_hash_mismatch:rb, homeostat_config_hash_mismatch:rb2`
  - probe witness snippets:
    - reflexive `homeostat_dt_hash_by_branch={baseline:88393971..., rb:04a8c73d..., rb2:8de15f54...}`
    - combined warmup+EMA `homeostat_dt_hash_by_branch={baseline:798e691f..., rb:798e691f..., rb2:a40d2f08...}`
- This trim is temporary pending step-alignment root-cause fix for those families; strict-clean matrix/tests remain the regression sentinel.

---

## Addendum - Iteration-5 High-value Checks (Closeout)

Source summary:
- `outputs/v17-v2-iter5-highvalue-checks/20260224-143618/highvalue_checks_summary.json`

Comparison read:
- The key strict-comparability checks now have explicit evidence artifacts and are reproducible.
- Semantic drift risk remains controlled: semantics manifest IDs stay pinned and are present in homeostat/intervention identity payloads.

### Rotation off-parity (`v17`, `homeostat=off`, rotation seed-only control)

Compared against frozen Iteration-5 smoke reference row (`cell-4`, `rotation-seed-only`):
- CUDA probe (outside sandbox) is exact-match on:
  - `rotation_config_hash`,
  - `homeostat_dt_hash_by_branch`,
  - morphology tail summary (abs diff `0.0` at `1e-12` tolerance).
- CPU/sandbox probe shows slight auto-COM drift and hash/morph drift; this is an execution-environment artifact, not a new policy drift in the CUDA claim path.

Implication:
- claim-grade parity for this frozen row is preserved under the canonical CUDA path.

### Combined ordering/additivity and provenance guards

- Additive ordering remains frozen by contract test:
  - `J_RC` computed first,
  - rotation reflexive inputs remain RC-only,
  - homeostat applies at domain remap stage,
  - no pre-composition reordering introduced.
- Provenance negative guard remains authoritative:
  - strict verifier rejects post-intervention-source drift and rejects false-clean attribution.

### Intervention identity + strict equivalence semantics

- `intervention_config.json` remains stable/canonical and includes:
  - `rotation_config_hash`,
  - `homeostat_config_hash`,
  - `homeostat_semantics_manifest` (policy/threshold IDs).
- Tier strict identity continues to be enforced by rotation/homeostat hash + semantics equality, making intervention hash effectively redundant but consistent.

### Step-alignment diagnostics for reintroducing trimmed families

TierB/TierC now emit:
- `dt_sample_count_by_branch`,
- `dt_step_indices_by_branch`,
- `dt_common_sample_count_by_branch`,
- `dt_first_divergence_step_by_branch`,
- `homeostat_enabled_step_indices_by_branch`,
- `homeostat_enabled_step_count_by_branch`.

These witnesses provide a direct first-divergence starting point when reintroducing warmup/reflexive families.

### Concurrency regression smoke (`v17`, 12 parallel CUDA jobs)

Artifact:
- `/tmp/v17_iter5_concurrency_smoke_cuda/summary.json`

Observed:
- all jobs strict-clean on envelope checks (`frg_envelope_clean=true`, `homeostat_envelope_clean=true`),
- per-branch copied sidecar path in TierB payload is consistent (`rb/homeostat_config.json`),
- source per-telemetry sidecars exist for all jobs (no missing-sidecar false positives).

### Cross-lane consistency (`v18` vs `v17` with rotation off)

Shared homeostat case comparison:
- identical `homeostat_config_hash`,
- identical `homeostat_semantics_manifest` and policy IDs,
- expected lane-specific difference preserved:
  - `v17` reports rotation/intervention sidecar pointers,
  - `v18` does not.

---

## Addendum - Cross-paper Comparison (P13 vs P14) on Iteration-5 Pack

Source pack:
- `outputs/v17-v2-iter5-p13-p14-compare/20260224-145737/p13_p14_manifest.json`
- `outputs/v17-v2-iter5-p13-p14-compare/20260224-145737/iteration5_p13_p14_rows.json`
- `outputs/v17-v2-iter5-p13-p14-compare/20260224-145737/comparison_note.md`

Scope:
- same frozen Iteration-5 `v17` v2 matrix rows (`2 x 7`, strict-clean subset),
- Paper-13 composite organism score (`score_org`) computed on each row `rb` branch,
- Paper-14 readback metrics from packet `scores.json`/`tierC_scores.json`.

Observed pattern:
- Homeostat-only and combined rows show higher readback scores than baseline on both cells.
- The same rows show substantially lower Paper-13 composite persistence (`score_org`) than baseline.
- Rotation-only rows keep `score_org` much closer to baseline while preserving strong readback on `cell-1`.

Cell-level medians:
- `cell-1`:
  - baseline: `score_org=0.4833`, `readback_score=0.6561`
  - rotation_only: `score_org=0.4593`, `readback_score=0.9016`
  - homeostat_only: `score_org=0.0532`, `readback_score=0.8020`
  - combined: `score_org=0.0539`, `readback_score=0.8066`
- `cell-4`:
  - baseline: `score_org=0.5280`, `readback_score=0.5583`
  - rotation_only: `score_org=0.4404`, `readback_score=0.5116`
  - homeostat_only: `score_org=0.1036`, `readback_score=0.7725`
  - combined: `score_org=0.0615`, `readback_score=0.8149`

Implication:
- In this fast-horizon strict-clean pack, Paper-14-style readback improvement and Paper-13-style persistence quality are not aligned for homeostat-heavy rows.
- This is an audit-strength comparison result, not a failure of strict identity/validity policy; it informs which candidate families should be promoted for next-stage claims.

Framing for next phase:
- Confirmed now: in this strict-clean Iteration-5 fast120 pack, VALUE-homeostat (alone or combined with seed-only rotation) increases Paper-14 readback on `cell-1` and `cell-4`.
- Learning target next: identify modes that improve or preserve Paper-13 persistence (`score_org`) while keeping strict-clean attribution and retaining readback gains.
- Joint optimization claim is deferred until both axes improve together on a locked pack.

---

## Addendum - Phase-1 Representative Search (P13 up/no-worse with P14 up)

Source pack:
- matrix root: `outputs/v17-v2-iter5-phase1-p13p14-search/20260224-151319`
- compare root: `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317`

Scope:
- strict-clean `2 x 16` matrix on `cell-1` and `cell-4`:
  - baseline-off,
  - rotation-only (`seed_only` strengths `0.75/1.0/1.25`),
  - homeostat-only (8 low-action VALUE candidates),
  - combined (4 cross rows).
- same locked fast-horizon envelope (`steps=120`) for all rows in this pack.

Hard-gate status:
- all `32/32` rows strict-clean (`frg_envelope_clean=true`, `homeostat_envelope_clean=true`),
- all `32/32` rows validity/safety-clean (`homeostat_validity=valid`, `saturation=0.0`, `domain_cap_hit_fraction=0.0`).

Group medians (within this phase-1 pack):
- `cell-1`
  - baseline: `score_org=0.4896`, `readback_score=0.7642`
  - rotation_only: `Delta(score_org)=-0.0349`, `Delta(readback_score)=-0.1166`
  - homeostat_only: `Delta(score_org)=-0.0801`, `Delta(readback_score)=+0.1743`
  - combined: `Delta(score_org)=-0.3023`, `Delta(readback_score)=+0.1265`
- `cell-4`
  - baseline: `score_org=0.5280`, `readback_score=0.5583`
  - rotation_only: `Delta(score_org)=-0.0652`, `Delta(readback_score)=-0.0656`
  - homeostat_only: `Delta(score_org)=-0.1194`, `Delta(readback_score)=+0.3881`
  - combined: `Delta(score_org)=-0.3358`, `Delta(readback_score)=+0.3244`

Threshold shortlist (strict + objective):
- objective tested per cell vs same-pack baseline:
  - Rule A: `Delta(score_org) >= 0` and `Delta(readback_score) > 0.05`
  - Rule B: `Delta(score_org) >= -0.05` and `Delta(readback_score) > 0.05`
- result: both Rule A and Rule B return the same two rows (one per cell):
  - `cell-1__homeostat-v-g0p0005-cap0p02-i3`
  - `cell-4__homeostat-v-g0p0005-cap0p02-i3`
- witness file:
  - `outputs/v17-v2-iter5-phase1-p13p14-compare/20260224-152317/shortlist_thresholds.json`

Interpretation:
- The strict-clean region is not empty for the joint objective; one low-action VALUE-homeostat family satisfies it on both cells in this representative pack.
- Rotation-only remains valuable for low-risk persistence behavior, but in this phase-1 set it did not satisfy the positive-readback threshold concurrently.
- Combined rows in this small set still carry larger median persistence costs than homeostat-only winners.

Comparability note:
- Absolute baseline values can differ across addenda that use different matrix packs. Claim-grade comparisons should remain pack-local (delta vs baseline from the same frozen manifest), not cross-pack by raw baseline magnitude.

---

## Addendum - Phase-2 Step-1 Horizon/Seed Robustness

Source pack:
- `outputs/v17-v2-iter5-phase2-step1/20260224-153627/phase2_step1_report.json`

Pinned rule:
- `promotion_rule_id=phase2_p13p14_joint_v1_ruleA`
- Rule-A: `Delta(score_org) >= 0` and `Delta(readback_score) > 0.05`
- baseline mode: `per_cell_per_seed_pack_local`

Protocol:
- winner from Phase-1 shortlist: `homeostat-v-g0p0005-cap0p02-i3`
- horizon: `600` steps
- cells: `cell-1`, `cell-4`
- seeds: `1,2,3`
- per seed/cell, compare winner against same-pack `baseline-off`.

Outcome:
- strict-clean gate passed on all winner rows (`6/6` strict pass),
- Rule-A passed on `0/6`,
- overall step verdict: `false`.

Per-cell robustness read:
- `cell-1`: `Delta(readback)` remains positive (`+0.0802..+0.3429`), but `Delta(score_org)` is negative for all seeds (`-0.3902..-0.3607`).
- `cell-4`: `Delta(readback)` strongly positive (`+0.5940..+0.6268`), but `Delta(score_org)` is negative for all seeds (`-0.3281..-0.2893`).

Interpretation:
- The Phase-1 winner is not horizon/seed robust for the joint objective, even though strict-clean validity and readback gains remain stable.
- For the next neighborhood search, persistence-safe selection should prioritize improving `score_org` at longer horizon while preserving strict-clean/readback gains, not just fast120 behavior.

---

## Addendum - Phase-2 Neighborhood + Checkpoint Comparison

Source pack:
- `outputs/v17-v2-iter5-phase2-neighborhood/20260224-160607/phase2_neighborhood_report.json`

Neighborhood setup:
- promoted from stage-1 (`steps=120`, Rule-B-all-cells):
  - `homeostat-v-g0p00025-cap0p02-i3`
  - `homeostat-v-g0p001-cap0p02-i3`
- stage-2 test:
  - `steps=600`, `seeds=1,2,3`, strict-clean required.

Stage-2 result (joint criteria at 600):
- strict-clean rows: `12/12` pass,
- Rule A (`Delta(score_org)>=0` and `Delta(readback)>0.05`): `0/12`,
- Rule B (`Delta(score_org)>=-0.05` and `Delta(readback)>0.05`): `0/12`.

Per-case summary at 600:
- `homeostat-v-g0p00025-cap0p02-i3`
  - `cell-1`: `Delta(readback)=+0.0670..+0.2903`, `Delta(score_org)=-0.3961..-0.3663`
  - `cell-4`: `Delta(readback)=+0.5710..+0.6355`, `Delta(score_org)=-0.3157..-0.3023`
- `homeostat-v-g0p001-cap0p02-i3`
  - `cell-1`: `Delta(readback)=+0.0884..+0.3594`, `Delta(score_org)=-0.4241..-0.3715`
  - `cell-4`: `Delta(readback)=+0.5796..+0.6467`, `Delta(score_org)=-0.3222..-0.2583`

Checkpoint curve (`homeostat-v-g0p00025-cap0p02-i3`, seed=1):
- `120`: both cells positive on `Delta(score_org)` and positive on `Delta(readback)`.
- `240`: `Delta(score_org)` flips negative on both cells while `Delta(readback)` remains positive.
- `360/480/600`: `Delta(score_org)` stays negative; `Delta(readback)` stays positive.

Interpretation:
- The fast120 joint-improvement region is transient for this family.
- Long-horizon behavior is consistent with a stable tradeoff regime:
  - readback improvement persists,
  - organism persistence (`score_org`) degrades.
- This is now confirmed by two independent long-horizon checks (Phase-2 Step-1 and neighborhood + checkpoint curve) under strict-clean gating.

Comparability note:
- All deltas above remain pack-local (same-run baseline per compared pack). Cross-pack absolute baseline values are not used for claims.

---

## Addendum - Why Early v18 Looked "Exploding" (Bridge-Pack Resolution)

Source:
- `outputs/v18-iter2-bridge-pack/20260224-185309/sweep_report.json`
- reference harness: `outputs/v18-iter2-imploder-harness/imploder_harness_report.json`

What changed versus the early exploder:
- early extreme used absolute `VALUE=0.15` with high authority (`gain=2.0`, `cap=0.05`) on the hard harness envelope.
- local anchor on that envelope is tiny (`A_active_init≈9.23e-4`), so `VALUE=0.15` is effectively `~160x` local scale.
- bridge pack confirms this point sits in the saturation-invalid expansion regime:
  - `setpoint_frac=160`, `gain=2.0` -> `saturation=1.0`, `validity=invalid_for_rc_claims`, `R_tail_over_init=1.2141`.

Why the boundary was previously unclear:
- multiple axes were changed together after the early harness run (lane/runtime matrix, nonlocal/domain schedule, gain/cap regime), so the imploder/exploder frontier was no longer tracked on a single frozen envelope.

Bridge-pack result (same envelope, only setpoint_frac/gain changed):
- clear gain frontier:
  - low fractions (`0.5`) tolerate only `gain<=0.001` before saturation invalidation.
  - mid fractions (`0.8..1.2`) tolerate `gain<=0.002`.
  - higher fractions (`2..160`) tolerate `gain<=0.01`.
  - `gain>=0.1` is saturation-invalid for all tested fractions.

Takeaway:
- the "exploder" is a reproducible saturated-control regime, not an unexplained simulator drift.
- "ground in between" exists and is narrow; future tuning should remain envelope-locked and vary one axis at a time to keep the boundary identifiable.

---

## Addendum - Comparison Focus (`f100_cap0p05_g0p01` vs `f160_cap0p05_g0p01`)

Source rows (bridge pack):
- `outputs/v18-iter2-bridge-pack/20260224-185309/runs/f100_cap0p05_g0p01/result.json`
- `outputs/v18-iter2-bridge-pack/20260224-185309/runs/f160_cap0p05_g0p01/result.json`
- baseline:
  - `outputs/v18-iter2-bridge-pack/20260224-185309/runs/baseline-off/result.json`
- saturated contrast:
  - `outputs/v18-iter2-bridge-pack/20260224-185309/runs/f160_cap0p05_g2/result.json`

Key comparison:
- both focus rows are strict-clean and non-saturated:
  - `homeostat_validity=valid`, `saturation_fraction=0.0`, `domain_cap_hit_fraction=0.0`.
- both engage only `12/600` steps with nearly identical action amplitude (`~ -0.01` each enabled step).
- tail outcome differs:
  - `f100`: `R_tail=0.9358`, `p2r_tail=8.5496`
  - `f160`: `R_tail=0.9467`, `p2r_tail=5.1483`
  - baseline: `R_tail=0.8240`, `p2r_tail=5.7015`

Interpretation:
- difference between `f100` and `f160` here is not due to saturation or cap-hits (both clean),
  but to trajectory sensitivity inside the same low-authority regime.
- this is a distinct regime from the earlier exploder:
  - `f160_cap0p05_g2` is saturation-invalid (`sat=1.0`) and expansion-side (`R_tail=1.2141`).

Practical comparison note:
- in the original single-seed bridge snapshot, `f160_cap0p05_g0p01` looked stronger than `f100` on morphology.
- that ranking does not hold robustly across seeds; neither row should be promoted without replay.

---

## Addendum - Robustness Reclassification (`f160_cap0p05_g0p01`)

Source:
- `outputs/v18-iter2-robustness-mini/20260224-191342/sweep_report.json` (seed 1)
- `outputs/v18-iter2-robustness-mini/20260224-191522/sweep_report.json` (seed 42)

Design:
- cases: baseline-off, `f100_cap0p05_g0p01`, `f160_cap0p05_g0p01`
- same frozen harness envelope, steps `600`, seeds `1` and `42`.

Robustness checks:
- strict/validity cleanliness held for all watched rows:
  - `validity=valid`, `saturation=0.0`, `domain_cap_hit_fraction=0.0`.
- enabled intervention timing is identical across seeds:
  - steps `[50,100,150,200,250,300,350,400,450,500,550,600]`.
- claim-candidate flags in this mini-pack:
  - seed 1: neither `f100` nor `f160` is morph-improved (`claim_candidate=false` for both).
  - seed 42: `f100` is the only survivor (`claim_candidate=true`), `f160` remains `claim_candidate=false`.

Observed `f160` deltas vs baseline:
- seed 1: `p2r` worsens (`+2.8394`), `R` moves toward 1.
- seed 42: `p2r` slightly worsens (`+0.0221`), `R` moves toward 1.

Reclassification:
- under this mini-pack gate, `f160_cap0p05_g0p01` is **not a robust p2r-improving candidate**.
- it is better described as:
  - **tradeoff row** (R proxy improves while p2r does not),
  - with **seed-sensitive morphology quality**.

Implication:
- do not promote `f160_cap0p05_g0p01` as claim-candidate based on single-seed bridge-pack behavior.
- keep it in exploratory set only, pending broader seed/horizon evidence.

---

## Addendum - `f100_cap0p05_g0p01` 5-Seed Controlled Robustness Outcome

Source:
- `outputs/v18-iter2-f100-robustness-gpu0`
- per-seed reports:
  - `seed-1/20260224-192922/sweep_report.json`
  - `seed-2/20260224-193033/sweep_report.json`
  - `seed-3/20260224-193145/sweep_report.json`
  - `seed-42/20260224-193255/sweep_report.json`
  - `seed-99/20260224-193404/sweep_report.json`

Design:
- case: `f100_cap0p05_g0p01`
- baseline-off per seed (pack-local deltas)
- seeds `1,2,3,42,99`
- same frozen envelope, steps `600`
- all runs pinned to the same GPU (`CUDA device 0`) to avoid cross-GPU confounding.

Result summary:
- strict-clean/validity: `5/5` pass (`valid`, `sat=0`, `cap_hit=0`).
- `morph_improved_vs_baseline`: `2/5` seeds (`42`, `99`) only.
- `claim_candidate`: `2/5`.
- `R_tail_over_init` moves toward `1.0` in `5/5`, but `p2r` improves in only `2/5`.
- enabled-step timing is identical for all seeds:
  - `[50,100,150,200,250,300,350,400,450,500,550,600]`.

Classification:
- `f100_cap0p05_g0p01` is **not robust** under a majority success rule (e.g., `>=3/5`).
- best label: **fragile/seed-sensitive** candidate (clean attribution, inconsistent morphology benefit).

---

## Addendum - Degenerate `A_active_init` Semantics Check (`seed=502067237`)

Evidence source:
- diagnostic replay with field dump:
  - `outputs/readback-telemetry/simulation-v18-cuda-seed-502067237-1771959414-1209378.jsonl`
  - `outputs/readback-telemetry/simulation-v18-cuda-seed-502067237-1771959414-1209378.fields.npz`

Observed at first enabled probe step (`step=50`):
- frozen policy: `A0_postRK2_preRemap_thr0p5_nomorph` (`A_active_threshold=0.5`)
- `max(C_pos)=0.4460321367`
- `p99(C_pos)=0.1431681044`
- `p95(C_pos)=0.1340863429`
- `count(C_pos >= 0.5)=0`

Comparison conclusion:
- `A_active_init=0` is expected under the current policy and probe timing for this seed.
- therefore this failure mode is policy-scale mismatch, not implementation error.

Policy/engineering implication:
- current behavior (fail-fast for local-init VALUE anchor degeneracy) is acceptable and claim-auditable.
- policy identity has been split to avoid drift ambiguity:
  - `init_probe_degeneracy_policy_id = init_probe_degeneracy_v1_a_active_init_empty_mask`
  - `init_probe_precedence_policy_id = init_probe_precedence_v1_degenerate_then_anchor`
  - `init_probe_action_policy_id = init_probe_action_v1_fail_fast`
- degenerate trigger in sweep preflight is epsilon-safe and count-aware:
  - degenerate iff `A_active_init_probe <= 1e-12` OR (`homeostat_a_active_count_ge_thr == 0` when available).
- if fallback behavior is introduced later (`source_init`/`EMA` on degeneracy), it must be versioned as a new action-policy ID and included in semantics/hash identity.

---

## Addendum - Cell-4 2000-Step Late-Crossover Comparison (`seed=42`, `f100`)

Source pack:
- `outputs/v18-iter2-f100-seed42-2000/20260224-200854`

Supporting analyses:
- timeline crossover:
  - `.../cell4_f100_seed42_steps2000_timeline_analysis.json`
- phase-window split:
  - `.../cell4_f100_seed42_steps2000_phase_windows.json`
- RHS fingerprint by phase:
  - `.../cell4_f100_seed42_steps2000_rhs_fingerprint_windows.json`

Comparison summary:
- strict-clean still holds (`valid`, `sat=0`, `cap_hit=0`).
- morphology is non-monotone:
  - `f100` beats baseline on `p2r` in mid-run windows,
  - then crosses to sustained disadvantage late.
- timing markers:
  - rolling-200 sign-cross near `~1037`,
  - sustained worse-than-baseline (200-step criterion) near `~1218`.

Windowed deltas (`f100 - baseline`, all steps):
- `Delta(p2r)`:
  - pre `900-1050`: `-3.5843`
  - transition `1050-1250`: `+0.5511`
  - post `1250-1400`: `+2.6092`
- `Delta(R)`:
  - remains slightly positive through the same windows (`+0.0088`, `+0.0066`, `+0.0029`).

Enabled vs non-enabled split:
- transition `Delta(p2r)`:
  - enabled: `+1.0891`
  - non-enabled: `+0.5374`
- post `Delta(p2r)`:
  - enabled: `+2.1080`
  - non-enabled: `+2.6228`

Attribution read:
- because degradation grows similarly (or more) in non-enabled steps, the flip is not a discrete remap/homeostat event.
- this is consistent with **slow PDE drift** overwhelming an early morphology advantage.

RHS fingerprint (all-step ratio deltas, `f100 - baseline`):
- `Delta(J/grad)`: `-0.4964 -> -0.5432 -> -0.5720` (pre -> transition -> post)
- `Delta(div/J)`: `+1.3158 -> +1.7237 -> +2.3364`
- `Delta(phi/grad)`: `-13.0445 -> -23.7448 -> -41.3775`

Comparison implication:
- this cell-4 case should be used as a canonical long-horizon comparison row:
  - “area/radius can remain visually acceptable while internal peakiness drifts late,”
  - strict-clean attribution preserved,
  - crossover behavior is dominated by background dynamics rather than intervention timing.

---

## Addendum - Cell-4 Cross-Seed Mechanism Check (`f100`, `steps=2000`)

Compared packs:
- seed 42:
  - `outputs/v18-iter2-f100-seed42-2000/20260224-200854`
- seed 1:
  - `outputs/v18-iter2-f100-seed1-2000/20260224-203924`

Both rows are strict-clean:
- `homeostat_validity=valid`, `saturation=0`, `domain_cap_hit=0`.

Seed-42 vs seed-1 trajectory contrast:
- seed-42:
  - transient middle-window p2r advantage, then late crossover to sustained disadvantage.
  - markers: sign-cross `~1037`, sustained-worse `~1218`.
- seed-1:
  - earlier p2r disadvantage with no sustained better interval under the 200-step criterion.
  - markers: sign-cross `~679`, sustained-worse `~1119`.

Mechanism-level consistency (all-step RHS deltas, `f100 - baseline`):
- `Delta(div/J)` is monotone increasing in both seeds:
  - seed-42: `+1.3158 -> +1.7237 -> +2.3364`
  - seed-1: `+0.7882 -> +1.4603 -> +2.0460`
- `Delta(J/grad)` stays negative in both seeds:
  - seed-42: `-0.4964 -> -0.5432 -> -0.5720`
  - seed-1: `-0.2764 -> -0.3845 -> -0.4372`

Enabled vs non-enabled consistency:
- both seeds show comparable deterioration in enabled and non-enabled subsets in transition/post windows.
- implication: the late degradation is not attributable to discrete intervention instants alone.

Comparison conclusion:
- cross-seed behavior supports a stable mechanism:
  - increasing divergence-per-flux imbalance (`div/J`) with reduced flux-per-gradient (`J/grad`) correlates with late p2r deterioration.
- morphology onset timing is seed-dependent, but the drift signature is not.

---

## Addendum - Fixed-Window Comparison Freeze (`equal10`)

Scope:
- replace hand-picked Phase-Core windows with fixed equal windows for cross-run comparability.
- keep earlier phase-window notes as case-local diagnostics only.

Frozen comparison policy:
- `windowing_policy_id = rhs_windowing_v1_equal10_over_total_steps`
- `window_count = 10`
- produced by:
  - `experiments/scripts/run_v18_phase_core1_sweep.py`

Artifacts:
- `outputs/v18-phase-core1-seed42/20260224-205004/phase_core1_report_equal10.json`
- `outputs/v18-phase-core1-seed42/20260224-205004/phase_core1_rows_equal10.csv`

Comparison read (seed-42 Phase-Core pack):
- all 8 rows stay strict-clean (`valid`, `sat=0`, `cap_hit=0`).
- `delta_div_over_J` in the final fixed window stays strongly positive for every tested knob family (`2.02..2.78`).
- `delta_div_over_J` drift (`last-first`) is positive for every row.
- no tested row recovers tail morphology vs baseline under this envelope (`delta_p2r_tail > 0` for all rows).

Interpretation update:
- switching to fixed equal windows does not change the claim: late structural deterioration is a broad drift pattern, not an artifact of where phase windows were hand-placed.

---

## Addendum - `kiso` Lever Check Under Equal10 Windowing

Sources:
- seed-42 kiso sweep:
  - `outputs/v18-phase-core1-kiso-followup/20260224-211447/phase_core1_report.json`
- seed-1 replay (best seed-42 `div/J` reducer):
  - `outputs/v18-phase-core1-kiso-followup-seed1/20260224-212456/phase_core1_report.json`

Comparison findings:
- On seed-42, increasing `kiso` (`1.0 -> 1.3`) lowers:
  - `delta_div_over_J_last_window` (`+2.7829 -> +1.0993`)
  - `delta_div_over_J_drift_last_minus_first` (`+2.5928 -> +0.9561`)
- But in the same sweep, morphology worsens monotonically:
  - `delta_p2r_tail` (`+0.3196 -> +1.4516`)
  - `delta_p2r_last_window` (`+1.5147 -> +4.6461`)

Seed transfer check (`kiso-1p3`):
- seed-1 remains strict-clean and keeps positive readback-side mechanism shift signal,
- but still shows morphology disadvantage vs baseline:
  - `delta_div_over_J_last_window=+2.1716`
  - `delta_p2r_tail=+0.3759`

Comparison implication:
- `kiso` is confirmed as a mechanism lever for reducing the late `div/J` imbalance magnitude.
- within this tested local range, that lever alone does not solve the tail `p2r` objective and can trade against it.
- next tuning should treat this as a multi-objective surface (`div/J` drift + tail `p2r`), not a single-axis monotone improvement.

---

## Addendum - Compact Joint Sweep Comparison (`fluxbeta x nonlocal`)

Sources:
- seed-42 compact combo (9 rows):
  - `outputs/v18-phase-core1-flux-nonlocal-combo/20260224-213648/phase_core1_report.json`
- seed-1 single-row replay:
  - `outputs/v18-phase-core1-flux-nonlocal-combo-seed1/20260224-215518/phase_core1_report.json`

Parameter identity:
- `fluxbeta` knob in this harness maps to env/config `RC_READBACK_BETA_RB`.
- nonlocal strength knob maps to CLI/runtime `--nonlocal-strength`.

Comparison findings (seed-42 combo pack):
- strict-clean remains intact on all rows (`valid`, `sat=0`, `cap_hit=0`).
- no phenotype winners: all rows have `delta_p2r_tail > 0` vs baseline.
- strongest mechanism move (`div/J` reduction) occurs at:
  - `combo-fb1p15-nl0p05`: `delta_div_over_J_last_window=+1.2645` (improved vs reference `+2.7829`)
  - but with worse morphology: `delta_p2r_tail=+1.0061`.
- best phenotype row is the reference config itself (`combo-fb1-nl0p05`, `delta_p2r_tail=+0.3196`) and is still morphology-negative.

Type-A / Type-B read (non-reference rows):
- Type A (mechanism moved, phenotype worse): `7/8`
- Type B (mechanism static, phenotype worse): `1/8`

Seed transfer check:
- replayed `combo-fb0p85-nl0p05` on seed-1 remains morphology-negative:
  - `delta_p2r_tail=+0.4858`
  - `delta_div_over_J_last_window=+1.8717`
- crossover timing (rolling-200, `p2r` delta):
  - replay row sustained-worse step: `1253`
  - seed-1 baseline f100 config sustained-worse step (prior pack): `1318`
  - no delay advantage in this replay.

Comparison implication:
- joint `fluxbeta x nonlocal` changes in this local range mostly produce Type-A negatives:
  - mechanism indicators move, but not toward better tail `p2r`.
- this supports the current interpretation:
  - `div/J` is an informative mechanism witness,
  - but reducing it via these knobs is not sufficient for morphology recovery on this envelope.

### Phase endpoint marker

Comparison closeout for this phase:
- evidence is sufficient to stop before core geometry/coherence tuning.
- current claim-grade conclusion is limited to the frozen scope above.

Next-phase boundary:
- any change to core geometry/coherence parameters is out of scope for this phase and starts a new experiment track.
