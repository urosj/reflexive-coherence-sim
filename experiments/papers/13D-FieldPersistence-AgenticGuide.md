# 13D — Field Persistence Agentic Guide

Date: 2026-02-18

Companion to:
- `experiments/papers/13-ActivitySlider-PersistenceSearch.md`
- `experiments/papers/13A-Activity-FieldPersistence.md`
- `experiments/papers/13B-FieldPersistence-ImplementationChecklist.md`
- `experiments/papers/13C-FieldPersistence-ComparisonNote-Iteration1.md`
- `experiments/papers/13E-FieldPersistence-AgenticParameterSearchSpaceGuide.md`

## 0) Purpose

This guide is the execution protocol for agents running Paper-13 identity + field persistence analysis.

Goals:
- run reproducible persistence evaluations with preserved artifacts,
- keep identity and field axes separated,
- classify failure mode with auditable evidence,
- report what changed and why after each intervention.

## 1) Agent Rules

- Run from repo root.
- Use canonical paths only (`simulations/active/...`, `experiments/scripts/...`).
- Do not invent flags; use `--help` or parser-defined CLI only.
- Do not mix source lanes in one table (`C_direct` vs `J_proxy`).
- Treat mask evidence as admissible only when `fp_mask_evidence_source=telemetry`.
- Report both:
  - `decision_org` (composite gate),
  - `fp_failure_detected` + `fp_mode_classifier` (failure semantics).
- Always derive and report `decision_health`:
  - `Pass` only when `decision_org=Pass` and `fp_failure_detected=False`,
  - otherwise `Fail`.

## 2) Canonical Toolchain

- Run and preserve artifacts:
  - `experiments/scripts/run_active.py`
- Field extraction:
  - `experiments/scripts/extract_field_persistence.py`
- Failure mode classification:
  - `experiments/scripts/classify_field_failure_mode.py`
- Composite identity+field score:
  - `experiments/scripts/score_organism_persistence.py`
- Matrix runner:
  - `experiments/scripts/run_field_persistence_ablation.py`
- Smoke wrapper:
  - `experiments/scripts/run_field_persistence_smoke.sh`

## 3) Preflight

```bash
pwd
test -x ./venv/bin/python
./venv/bin/python -c "import torch; print('cuda_available=', torch.cuda.is_available())"
./venv/bin/python -m py_compile experiments/scripts/run_active.py
./venv/bin/python -m py_compile experiments/scripts/extract_field_persistence.py
./venv/bin/python -m py_compile experiments/scripts/classify_field_failure_mode.py
./venv/bin/python -m py_compile experiments/scripts/score_organism_persistence.py
./venv/bin/python -m py_compile experiments/scripts/run_field_persistence_ablation.py
```

## 4) Standard Lanes

### Lane A: Fast smoke

```bash
OUT_DIR=outputs/p13b-smoke \
  ./experiments/scripts/run_field_persistence_smoke.sh
```

Optional adaptive stress observability:

```bash
OUT_DIR=outputs/p13b-smoke-stress \
INCLUDE_ADAPTIVE_STRESS=1 \
EXPECTED_MIN_MASK_UPDATE_EVENTS=1 \
EXPECTED_MIN_MASK_CHURN_MAX=0.01 \
  ./experiments/scripts/run_field_persistence_smoke.sh
```

### Lane B: Single claim-grade run (with animation)

```bash
out=outputs/p13b-single-cellX
./venv/bin/python experiments/scripts/run_active.py \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir "$out" \
  --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 \
  --storage-mode memory --snapshot-interval 50 \
  --field-interval 10 --field-downsample 2 \
  --collect-animation --animation-name cellX-v16-s2000.mp4 \
  --sim-extra-args "--closure-mode soft --nonlocal-mode on --domain-mode adaptive --init-mode field --init-field outputs/landscapes/cell-X-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --domain-adapt-strength 0.3 --domain-adapt-interval 50 --activity 0.65" \
  --score-persistence

./venv/bin/python experiments/scripts/extract_field_persistence.py --artifact-dir "$out"
./venv/bin/python experiments/scripts/classify_field_failure_mode.py --artifact-dir "$out" --update-field-scores --emit-report
./venv/bin/python experiments/scripts/score_organism_persistence.py --artifact-dir "$out" --emit-report

# Recommended evidence guardrails before interpretation:
./venv/bin/python - <<'PY'
import json, pathlib
p = pathlib.Path("outputs/p13b-single-cellX")
fs = json.loads((p / "field_scores.json").read_text())
cl = json.loads((p / "classifier.json").read_text())
print("source_field=", fs.get("source_field"))
print("fp_mask_evidence_source=", cl.get("fp_mask_evidence_source"))
print("fp_tail_samples=", cl.get("fp_tail_samples"), "min_mode_samples=", cl.get("thresholds", {}).get("min_mode_samples"))
PY

# For Lane C (matrix), repeat the same checks per case directory.
```

### Lane C: Matched ablation matrix

```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13b-matrix \
  --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 \
  --storage-mode memory --snapshot-interval 50 \
  --field-interval 10 --field-downsample 2 \
  --sim-extra-args "--closure-mode soft --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --activity 0.65" \
  --domain-modes fixed,adaptive \
  --nonlocal-modes off,on \
  --collect-animation
```

## 5) What To Look For

### 5.1 Axis separation

- Identity axis: `score_id`, `stable_frac`, `turnover_norm`.
- Field axis: `fp_score_field`, `S_morph`, `S_edge`.
- Composite: `score_org`, `decision_org`.
- Health decision (derived): `decision_health`.

Interpretation rule:
- `decision_org=Pass` does not imply no failure mode.
- `fp_failure_detected=True` + `fp_mode_classifier!=undetermined` is the failure-mode decision.
- `decision_health=Pass` requires both:
  - `decision_org=Pass`,
  - `fp_failure_detected=False`.

### 5.2 Provenance/evidence validity

- `fp_mask_evidence_source`:
  - `telemetry` -> admissible for Mode-1 evidence.
  - `derived`/`none` -> mask claims are non-authoritative.
- `fp_mode_evidence_missing` and `undetermined_reason` must explain uncertainty.
- Check sample support:
  - `fp_mask_frames_seen`,
  - `fp_tail_samples`,
  - lag pair counts/cap in classifier payload.
- Correlation diagnostics should include explicit support counts:
  - `n_pairs_corr_RM_Rg_full`,
  - `n_pairs_corr_RM_lag1_Rg_full`,
  - `n_pairs_corr_RM_lag2_Rg_full`,
  - `n_pairs_corr_RM_lag5_Rg_full`.
  - Current classifier aliases may appear as:
    - `corr_RM_lag1_pairs`, `corr_RM_lag2_pairs`, `corr_RM_lag5_pairs`, `corr_lag_max_supported`.

### 5.3 Mode semantics

- `domain_contractile`:
  - net negative RM-at-update evidence and coupled Rg response.
- `internal_implosion`:
  - size-collapse signal plus implosion-shape signal(s), excluding domain-driven explanation.
  - report `internal_size_reason` in `{drop_frac, abs_delta, both, none}`.
  - report `implosion_subtype` in `{entropy, peak, size, mixed, none}`.
- `mixed`:
  - strict `domain_cond AND internal_signal`.
- `undetermined`:
  - no admissible strong evidence for a failure class.

### 5.4 Event audit sanity

When updates exist, verify agreement across:
- `fp_mask_update_events`,
- `mask_update_event_count_from_churn`,
- `mask_update_steps_str`,
- `delta_RM_per_update_str`,
- `delta_Rg_per_update_str`,
- `delta_RM_update_mean_signed`,
- `delta_RM_update_mean_abs`,
- `contractile_evidence`.

## 6) Reasoning Beyond Numbers

Use this order when interpreting results:

1. Validate evidence before interpretation.
- Confirm source/provenance first:
  - `source_field`, `fp_mask_evidence_source`, `fp_mode_evidence_missing`.
- If mask evidence is `derived`/`none`, do not make strong Mode-1 claims.
- Check sample adequacy:
  - `fp_mask_frames_seen`, `fp_tail_samples`, lag-pair support.

2. Separate measurement effects from dynamics.
- Distinguish scorer changes from classifier/physics changes.
- Example: changing `edge_center`/`edge_scale` should change `score_field` but should not by itself change `fp_mode_classifier`.

3. Require cross-witness consistency for mechanism claims.
- Domain-driven claim needs aligned evidence:
  - mask updates/churn +
  - contractile update deltas (`delta_RM_*`) +
  - coupled body response (`delta_Rg_*` / correlation).
- Internal-implosion claim needs aligned implosion witnesses:
  - size-collapse evidence +
  - entropy/peakiness evidence.

4. Resolve apparent contradictions explicitly.
- `decision_org=Pass` and `fp_failure_detected=True` is valid:
  - gates/composite pass, but failure-mode classifier still detects implosion mechanism.
- In this case, require explicit `decision_health=Fail` in summaries to avoid misread.
- `undetermined` is not a failure by default; use `undetermined_reason` to explain whether this is missing evidence or true stability.

5. Use counterfactual comparison to infer cause vs amplifier.
- Compare matched adaptive vs fixed-domain runs.
- If failure mode persists in fixed-domain, domain adaptivity is likely an amplifier, not sole cause.
- If failure appears only in adaptive-domain with strong contractile evidence, domain loop is likely causal.
- Use a standard mini-diff block per cell:
  - `Hn_drop_full (adaptive - fixed)`
  - `Rg_drop_frac_full (adaptive - fixed)`
  - `ring_tail_median (adaptive - fixed)`
  - `S_edge (adaptive - fixed)`
  - `score_id (adaptive - fixed)`

6. Prefer event-conditioned reasoning over aggregate-only reasoning.
- For adaptive cases, prioritize per-update diagnostics:
  - `mask_update_steps_str`
  - `delta_RM_per_update_str`
  - `delta_Rg_per_update_str`
- Interpret symmetric shrink/expand update patterns as oscillatory adaptation, not net contractile collapse.

7. Report direction of change, not just final values.
- For ablations/sweeps, summarize deltas against baseline on each axis:
  - identity (`score_id`, turnover),
  - internal collapse (`Hn_drop_full`, `Rg_drop_frac_full`, `p2r_ratio_full`),
  - cortex (`ring_tail_median`, `S_edge`),
  - domain driver (`contractile_evidence`, churn/update counts).

8. Use a narrative template in final conclusions.
- State outcome first:
  - mode, failure_detected, and whether result is claim-safe.
- Then mechanism:
  - domain-driven vs internal vs mixed, with 2-3 supporting witnesses.
- Then caveat:
  - provenance/sample limitations.
- Then next step:
  - one intervention loop likely to move the weakest axis.

## 7) Report Contract

Every agent summary should include:
- run envelope (`sim_script`, `nx`, `ny`, `dx`, `steps`, `seed`),
- exact solver flags used (`sim-extra-args`),
- source lane (`source_field`),
- provenance keys (`fp_mask_*`, `fp_mode_evidence_missing`),
- core metrics:
  - `score_id`, `fp_score_field`, `score_org`, `decision_org`,
  - `decision_health`,
  - `fp_failure_detected`, `fp_mode_classifier`,
  - `Rg_drop_frac_full`, `Hn_drop_full`, `p2r_ratio_full`,
  - `internal_size_reason`, `implosion_subtype`,
  - `ring_tail_median`, `S_edge`,
  - correlation support counts (`n_pairs_*` preferred, or emitted aliases such as `corr_RM_lag{1,2,5}_pairs`),
- artifact root path.

## 8) Failure-To-Action Map

- If `domain_contractile`:
  - tune domain policy first (`domain-adapt-strength`, `domain-adapt-interval`, domain constraints).
- If `internal_implosion`:
  - target internal anti-collapse/cortex knobs before domain policy.
- If `mixed`:
  - split into two-stage intervention (domain first vs internal first), guided by `mixed_driver_hint`.
- If `undetermined`:
  - improve evidence quality (longer runs, denser field frames, telemetry-backed mask).
