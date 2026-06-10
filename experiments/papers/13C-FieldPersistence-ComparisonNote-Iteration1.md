# **Paper 13C — Field Persistence Comparison Note (Iteration 1)**

Companion to:
- `experiments/papers/13A-Activity-FieldPersistence.md`
- `experiments/papers/13B-FieldPersistence-ImplementationChecklist.md`
- `experiments/papers/13D-FieldPersistence-AgenticGuide.md`
- `experiments/papers/13E-FieldPersistence-AgenticParameterSearchSpaceGuide.md`

Artifact packs:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun4/`
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/`
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/`
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7/`
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/`
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun9/`
- `outputs/p13b-adapt-churn-probe4/`
- `outputs/p13b-adapt-churn-probe5/`
- `outputs/p13b-cell1-single-v16-aon/`
- `outputs/p13b-cell1-single-v16-aon-anim-s2000/`
- `outputs/p13b-cell1-single-v16-fon-anim-s2000/`
- `outputs/p13b-cell4-single-v16-aon-anim-s2000/`
- `outputs/p13b-cell4-single-v16-fon-anim-s2000/`
- `outputs/p13b-edge-sensitivity-s2000/`
- `outputs/p13b-cell1-single-v15-soft-anim-s2000/`
- `outputs/p13b-cell4-single-v15-soft-anim-s2000/`
- `outputs/p13b-cell1-single-v15-bestfull-anim-s2000/`
- `outputs/p13b-cell4-single-v15-bestfull-anim-s2000/`

---

## **0) Run Envelopes**

- Harness: `experiments/scripts/run_field_persistence_ablation.py`
- Simulation: `simulations/active/simulation-v16-cuda.py`
- Baseline matrix cases: `domain-mode ∈ {fixed, adaptive}` x `nonlocal-mode ∈ {off, on}`
- Stress matrix: baseline matrix + `adaptive-stress` case via `--extra-case`
- Baseline smoke grid: `128x128`, `dx=0.1`, `steps=80`, `seed=1`
- Adaptive probes grid: `256x256`, `dx=0.1`, `steps=200`, `seed=1`
- Storage: `memory`
- Field source: `C_direct`
- Composite gates: `Rg_min=8.0`, `Aq_min=0.03`

---

## **1) Baseline Matrix (rerun9)**

| case | mode_classifier | fp_score_field | fp_score_org | decision_org | fp_mask_evidence_source | fp_tail_samples | fp_mask_frames_seen | fp_mask_update_events | undetermined_reason |
|---|---|---:|---:|---|---|---:|---:|---:|---|
| fixed-nonlocal-off-baseline | undetermined | 0.733933 | 0.599750 | Pass | derived | 3 | 8 | 0 | `mask_evidence_missing`, `no_strong_Rg_slope`, `no_peakiness_rise`, `no_entropy_drop` |
| fixed-nonlocal-on-baseline | undetermined | 0.731697 | 0.597922 | Pass | derived | 3 | 8 | 0 | `mask_evidence_missing`, `no_strong_Rg_slope`, `no_peakiness_rise`, `no_entropy_drop` |
| adaptive-nonlocal-off-baseline | undetermined | 0.733933 | 0.599750 | Pass | telemetry | 3 | 8 | 0 | `mask_static`, `no_strong_Rg_slope`, `no_peakiness_rise`, `no_entropy_drop` |
| adaptive-nonlocal-on-baseline | undetermined | 0.731697 | 0.597922 | Pass | telemetry | 3 | 8 | 0 | `mask_static`, `no_strong_Rg_slope`, `no_peakiness_rise`, `no_entropy_drop` |

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun9/summary_detailed.md`

---

## **2) Stress Matrix Progression (rerun5 -> rerun9)**

- Added `adaptive-stress` case through smoke wrapper env toggle.
- Result: still `fp_mask_update_events=0` for `adaptive-stress` in this short smoke envelope.
- This confirms that, for small/short smoke settings, adaptive mask dynamics can remain effectively static.

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5/summary_detailed.md`

Additional validation run (rerun6, CUDA outside sandbox):
- Same stress-case inclusion with expected-dynamics checks enabled.
- Observed warning:
  - `fp_mask_update_events=0 < expected 1`
  - `mask_churn_max=0 < expected 0.01`
- Confirms smoke check path is active and warning semantics are working.

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6/summary.md`

Latest regeneration (rerun7, CUDA outside sandbox):
- Same stress-check envelope, now with lag/event Mode-1 witness columns present in `summary_detailed.md`:
  - `corr_RM_lag{1,2,5}_Rg_full`
  - `delta_Rg_after_update_mean`, `delta_RM_at_update_mean`
  - `mask_update_event_count_from_churn`

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7/summary_detailed.md`

Tail-sample policy validation (rerun8, CUDA outside sandbox):
- Tail diagnostics now carry explicit frame count via `fp_tail_samples`.
- Smoke rows show `fp_tail_samples=3` (instead of implicit 1-frame tails), with finite tail CV diagnostics.
- Stress dynamics warning behavior is unchanged and remains active.

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8/summary_detailed.md`

Latest regeneration with stress dynamics passing (rerun9, CUDA outside sandbox):
- Smoke wrapper now defaults to denser field snapshots (`FIELD_INTERVAL=10`), yielding `fp_mask_frames_seen=8` in this envelope.
- `adaptive-stress` satisfies expected minima:
  - `fp_mask_update_events=2` (expected >= 1)
  - `mask_churn_max=0.09155` (expected >= 0.01)
- Classifier remains `undetermined` with explicit reason:
  - `mask_updates_without_net_contraction` plus non-implosion indicators.

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun9/summary_detailed.md`

Contractile-preset probe (rerun10, CUDA outside sandbox):
- Added `ADAPTIVE_STRESS_PRESET=force-contractile` to smoke wrapper.
- In this short smoke envelope (`128x128`, `80` steps), adaptive stress still remained static:
  - `fp_mask_update_events=0`
  - `mask_churn_max=0`
  - adaptive-stress check warns as expected.
- This confirms preset wiring is correct, but stronger envelope/runtime is still required to reliably trigger contractile dynamics.

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun10-contractile/summary_detailed.md`

Audit validation run (rerun11, CUDA outside sandbox):
- Re-ran default stress envelope with new event-audit payload enabled.
- `adaptive-stress` pass:
  - `fp_mask_update_events=2`
  - `mask_churn_max=0.0915527`
- Event-audit confirms index alignment and explains `delta_RM_at_update_mean=0`:
  - `delta_RM_per_update=[-0.026446, +0.026446]` (symmetric shrink/expand pair),
  - update steps `[50, 60]` with explicit before/after `(RM, Rg)` pairs.

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun11-default-audit/adaptive-stress/classifier.json`

Compact event-audit table columns validation (rerun12, CUDA outside sandbox):
- `summary.tsv` / `summary_detailed.md` now include compact event-audit fields:
  - `mask_update_steps_str`, `delta_RM_per_update_str`, `delta_Rg_per_update_str`
  - `delta_RM_update_min/max/mean`, `delta_RM_update_frac_negative/positive`
  - `delta_Rg_update_mean`, `delta_Rg_update_mean_given_RM_shrink`
  - `fp_mask_update_attempts_observed`
- For `adaptive-stress`, the new scalars match the full event payload:
  - `delta_RM_per_update_str=[-0.0264464,0.0264464]`
  - `delta_RM_update_frac_negative=0.5`, `delta_RM_update_frac_positive=0.5`
  - `delta_Rg_update_mean_given_RM_shrink=-0.433642`

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun12-auditcols/summary_detailed.md`

Contractile-evidence scalar extension (rerun13, CUDA outside sandbox):
- Added compact provenance + strength helpers to summary tables:
  - `fp_mask_attempts_are_real`
  - `delta_RM_update_mean_signed`, `delta_RM_update_mean_abs`
  - `contractile_evidence`
- `adaptive-stress` remains non-contractile under this lens:
  - `delta_RM_update_mean_signed=0`
  - `delta_RM_update_frac_negative=0.5`, `delta_RM_update_frac_positive=0.5`
  - `contractile_evidence=0`

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun13-contractile-metric/summary_detailed.md`

Mean-abs audit fix (rerun14, CUDA outside sandbox):
- Corrected `delta_RM_update_mean_abs` definition from `abs(mean(ΔRM))` to `mean(abs(ΔRM))`.
- `adaptive-stress` now reports:
  - `delta_RM_update_mean=0`
  - `delta_RM_update_mean_abs=0.026446...`
  - preserving the expected symmetric-update interpretation.

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun14-meanabsfix/summary.tsv`

Mode-2 tightening + report-format fix (rerun16, CUDA outside sandbox):
- Tightened `internal_implosion` semantics:
  - size-collapse + implosion-shape evidence,
  - domain-driver exclusion via event-conditioned contractile diagnostics,
  - stricter proxy-lane requirements.
- Intermediate rerun15 exposed a classifier report formatting bug (string feature formatting), fixed before rerun16.
- Post-fix rerun16 confirms stable outcome for `adaptive-stress`:
  - `fp_mode_classifier=undetermined`
  - `fp_failure_detected=False`
  - `undetermined_reason` includes `mask_updates_without_net_contraction` and `no_size_collapse_signal`.

Source:
- `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun16-mode2tight-fixed/summary.tsv`

---

## **3) Adaptive-Mask Activation Probes (Reclassified under Tightened Mode-2)**

To force an envelope where adaptive mask witnesses are nonzero, dedicated probes were run:

| artifact | envelope | fp_mask_update_events | mask_churn_max | mode_classifier |
|---|---|---:|---:|---|
| `outputs/p13b-adapt-churn-probe4/` | `256x256`, `200 steps`, `domain-adapt-interval=5`, `domain-adapt-strength=0.3`, `activity=0.65` | 2 | 0.0161 | `internal_implosion` |
| `outputs/p13b-adapt-churn-probe5/` | `256x256`, `200 steps`, `domain-adapt-interval=50`, `domain-adapt-strength=0.3`, `activity=0.65` | 7 | 0.0615 | `domain_contractile` |

Interpretation:
- Mode-1 (domain-contractile) is now testable in principle because mask updates are nonzero in these probes.
- Under tightened Mode-2 logic, probe outcomes separate cleanly:
  - probe4 remains `internal_implosion` with strong internal-collapse signals and no domain-driver contractile evidence.
  - probe5 now classifies as `domain_contractile` due to event-conditioned domain-driver evidence.

---

## **4) Interpretation**

- The field/composite pipeline is now diagnostic-complete:
  - provenance (`fp_mask_evidence_source`),
  - tail sample count (`fp_tail_samples`),
  - missing evidence (`fp_mode_evidence_missing`),
  - undetermined explanations (`undetermined_reason`),
  - mask dynamics counters (`fp_mask_update_events`, `fp_mask_update_event_frac`),
  - Mode-1 coupling witnesses (`corr_RM_lag1_Rg_full`, `corr_RM_lag2_Rg_full`, `corr_RM_lag5_Rg_full`,
    `delta_Rg_after_update_mean`, `delta_RM_at_update_mean`, `mask_update_event_count_from_churn`),
  - event-index audit payload (`mask_update_frame_idxs`, `mask_update_steps`,
    `RM_before_update`, `RM_after_update`, `delta_RM_per_update`),
  - tightened implosion/domain-separation witnesses (`Rg_drop_frac_full`, `p2r_ratio_full`, `Hn_drop_full`,
    `internal_size_signal`, `domain_driver_contractile`),
  - component diagnostics (`S_morph`, `S_edge`, `Rg_tail_cv`, `Aq_tail_cv`, `Hn_shortfall`).
- Score calibration is now sane:
  - `fp_score_field` is in a usable range (`~0.70-0.73` in rerun9 baseline rows), and
  - `fp_score_org ~= id_score * fp_score_field` numerically matches expected composition.
- Short smoke envelopes remain mostly stability checks; they can pass composite and still be `undetermined` for failure mode.
- Dedicated adaptive probes are required when validating Mode-1 detectability.
- Lag-correlation NaNs are now mostly evidence-limited, not silent failures:
  - sparse/constant mask series produce undefined lag-corr terms, while support counters (`corr_RM_lag*_pairs`, `corr_lag_max_supported`) and `undetermined_reason` indicate admissibility limits.
- Updated Mode-2 behavior now avoids over-calling `internal_implosion` in non-contractile adaptive oscillation cases; this is visible in rerun16 where `adaptive-stress` remains `undetermined` with auditable numeric evidence.

### **4A) Cell1 Long-Horizon Validation (v16, 2000 steps, animation)**

Validation artifact:
- `outputs/p13b-cell1-single-v16-aon-anim-s2000/summary_detailed.md`
- `outputs/p13b-cell1-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/classifier.json`
- `outputs/p13b-cell1-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/cell1-v16-s2000.mp4`

Key readout (`adaptive-nonlocal-on-baseline`):
- `fp_mode_classifier=internal_implosion`
- `fp_failure_detected=True`
- `decision_org=Pass`
- `id_score=0.7344`
- `fp_score_field=0.2141`
- `fp_score_org=0.1572`
- `fp_mask_update_events=79`, `fp_mask_update_event_frac=0.3970`
- `mask_churn_max=0.0463`
- `contractile_evidence=8.48e-05` (below contractile threshold)
- `Rg_drop_frac_full=0.1902`
- `Hn_drop_full=0.0620`
- `p2r_ratio_full=0.8075` (no peakiness-rise trigger)

Interpretation:
- This is clean Mode-2 evidence (`internal_implosion`) with sufficient sample support (`fp_mask_frames_seen=200`, `fp_tail_samples=50`).
- Domain adaptivity is active but not net-contractile driver (`domain_driver_contractile=false`, low `contractile_evidence`).
- Implosion trigger is size+entropy degradation (not peakiness spike), consistent with the long-horizon animation.

### **4B) Cell1 vs Cell4 (Matched 2000-step Envelope)**

Matched run artifacts:
- `outputs/p13b-cell1-single-v16-aon-anim-s2000/summary.tsv`
- `outputs/p13b-cell4-single-v16-aon-anim-s2000/summary.tsv`

| metric | cell1 (2000) | cell4 (2000) | note |
|---|---:|---:|---|
| `fp_mode_classifier` | `internal_implosion` | `internal_implosion` | both Mode-2 |
| `fp_failure_detected` | `True` | `True` | both fail field axis despite `decision_org=Pass` |
| `id_score` | `0.7344` | `0.4546` | cell4 identity persistence is materially worse |
| `stable_frac` | `0.9995` | `0.6405` | cell4 has much higher identity turnover pressure |
| `turnover_mean_abs` | `0.00850` | `0.01001` | turnover higher in cell4 |
| `fp_score_field` | `0.2141` | `0.3193` | cell4 is higher on field score in this matched run |
| `S_morph` | `0.9625` | `0.9743` | both morph terms are high |
| `S_edge` | `0.0476` | `0.1046` | edge term is weak in both, but weaker in cell1 |
| `fp_score_org` | `0.1572` | `0.1452` | cell4 composite lower due weaker identity axis |
| `Hn_tail` | `0.8306` | `0.8104` | cell4 more concentrated internally |
| `ring_tail` | `0.2510` | `0.4633` | boundary/ringness higher in cell4 (still low regime) |
| `Rg_tail` | `19.06` | `20.96` | both pass size gates |
| `fp_mask_update_events` | `79` | `79` | mask dynamics equally frequent |
| `mask_churn_max` | `0.0463` | `0.0615` | cell4 has stronger mask perturbations |
| `contractile_evidence` | `8.48e-05` | `1.13e-04` | both below contractile threshold |
| `domain_driver_contractile` | `False` | `False` | not Mode-1 in either run |
| `delta_Rg_update_mean` | `-0.2547` | `-0.4955` | per-update body shock is harsher in cell4 |
| `delta_Rg_update_mean_given_RM_shrink` | `-0.5600` | `-1.2614` | shrink-conditioned collapse is much stronger in cell4 |

Interpretation:
- Cell4 is clearly worse on identity persistence and on event-conditioned body-collapse severity.
- Both runs remain Mode-2 (`internal_implosion`) with active but non-contractile masks.
- Field-axis differences are mixed: cell4 shows lower tail entropy (more concentrated), but not lower `fp_score_field` in this matched run; both remain in a weak-edge regime.

### **4C) Fixed-Domain Ablation (Cell1 + Cell4, 2000 Steps)**

Validation artifacts:
- `outputs/p13b-cell1-single-v16-fon-anim-s2000/summary.tsv`
- `outputs/p13b-cell4-single-v16-fon-anim-s2000/summary.tsv`

| cell | adaptive mode | fixed mode | adaptive `fp_score_org` | fixed `fp_score_org` | adaptive `Rg_drop_frac_full` | fixed `Rg_drop_frac_full` | adaptive `fp_mask_update_events` | fixed `fp_mask_update_events` |
|---|---|---|---:|---:|---:|---:|---:|---:|
| cell1 | `internal_implosion` | `internal_implosion` | `0.1572` | `0.2757` | `0.1902` | `0.0233` | `79` | `0` |
| cell4 | `internal_implosion` | `internal_implosion` | `0.1452` | `0.4282` | `0.1598` | `0.00846` | `79` | `0` |

Key interpretation:
- Fixed-domain runs remove mask dynamics by construction (`fp_mask_update_events=0`) and classifier treats mask evidence as non-telemetry (`fp_mask_evidence_source=derived`, `fp_mode_evidence_missing=['mask']`).
- Despite this, both cells remain Mode-2 (`internal_implosion`) with `fp_failure_detected=True`.
- Therefore adaptive-domain coupling is an amplifier of geometric shrink (`Rg_drop_frac_full`), not the sole cause of collapse for these cells.

### **4D) Scorer Sensitivity (No-Rerun Re-Score Sweep)**

Artifact:
- `outputs/p13b-edge-sensitivity-s2000/summary.md`

Sweep configs:
- baseline: `edge_center=1.0`, `edge_scale=0.25`
- `center085`
- `scale035`
- `center085_scale035`

Observed `score_org` deltas vs baseline:
- cell1/adaptive: `+0.051` (`center085`), `+0.077` (`scale035`), `+0.125` (`both`)
- cell1/fixed: `+0.080`, `+0.076`, `+0.139`
- cell4/adaptive: `+0.043`, `+0.044`, `+0.079`
- cell4/fixed: `+0.093`, `+0.043`, `+0.109`

Interpretation:
- In these artifacts, `Hn_shortfall=0`, so entropy penalty is inactive.
- Score sensitivity is dominated by the edge sigmoid (`S_edge`) parameters.
- Classifier labels are unchanged by this sweep (scoring-only re-evaluation).

### **4E) v15 Cell1 vs Cell4 (Best-Full Knobs, 2000 Steps, CUDA)**

Artifacts:
- `outputs/p13b-cell1-single-v15-soft-anim-s2000/` (earlier v15 run with `--activity 0.65`)
- `outputs/p13b-cell4-single-v15-soft-anim-s2000/` (earlier v15 run with `--activity 0.65`)
- `outputs/p13b-cell1-single-v15-bestfull-anim-s2000/` (top-of-file v15 best-full knobs, no `--activity`)
- `outputs/p13b-cell4-single-v15-bestfull-anim-s2000/` (top-of-file v15 best-full knobs, no `--activity`)

Best-full snapshot (`--closure-softness 0.8 --spark-softness 0.08 --collapse-softness 0.5 --identity-cap-fraction 0.25 --coherence-bg-floor 0.02 --identity-birth-gate-fraction 0.9`):

| metric | cell1 v15 best-full | cell4 v15 best-full | note |
|---|---:|---:|---|
| `mode` | `internal_implosion` | `undetermined` | key divergence under v15 |
| `fp_failure_detected` | `True` | `False` | cell1 fails; cell4 not flagged |
| `confidence` | `1.0` | `0.333` | cell4 low-confidence undetermined |
| `score_id` | `0.8149` | `0.7945` | both identity-stable (`stable_frac=0.9995`) |
| `score_field` | `0.3448` | `0.5674` | cell4 materially stronger field axis |
| `score_org` | `0.2810` | `0.4508` | composite advantage for cell4 |
| `Rg_tail` | `27.84` | `32.60` | both pass geometry gates |
| `Aq_tail` | `0.0500` | `0.0500` | both pass area gate |
| `Hn_tail` | `0.8030` | `0.8016` | both near entropy floor target |
| `ring_tail` | `0.5005` | `0.8143` | cortex/edge is much stronger in cell4 |
| `S_edge` | `0.1194` | `0.3224` | edge term drives much of field-score gap |
| `Hn_drop_full` | `0.0840` | `0.0744` | entropy-drop witness exists in both |
| `Rg_drop_frac_full` | `0.0234` | `-0.0030` | size-collapse witness only in cell1 |
| `p2r_ratio_full` | `0.588` | `0.456` | no peakiness-rise witness in either |

Interpretation:
- Under v15, cell1 remains a clear Mode-2 (`internal_implosion`) case: internal signal fires via size+entropy (`internal_size_signal=True`, `internal_entropy_signal=True`, `internal_peak_signal=False`).
- Under v15, cell4 remains `undetermined`: entropy signal exists, but no size-collapse witness and no peakiness rise, so tightened internal-signal logic does not fire.
- This is consistent with current semantics: Mode-2 requires a size-collapse witness plus one implosion-shape witness (`peak` or `entropy`), not entropy-drop alone.
- Compared with v16 observations, v15 cell4 is materially healthier on the edge/cortex axis and does not satisfy full Mode-2 criteria in this envelope.

Delta vs earlier v15 `--activity 0.65` runs:
- cell1: `undetermined -> internal_implosion`, with `Rg_drop_frac_full` moving from `-0.0083` to `+0.0234` and `ring_tail` dropping from `0.5324` to `0.5005`.
- cell4: remains `undetermined`, with modest score shifts (`score_org 0.4685 -> 0.4508`) and still no size-collapse signal.

### **4F) Cell4 Cross-Version Snapshot (v15 vs v16)**

Artifacts:
- `outputs/p13b-cell4-single-v15-bestfull-anim-s2000/`
- `outputs/p13b-cell4-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/`
- `outputs/p13b-cell4-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline/`

| run | mode | `fp_failure_detected` | `score_id` | `score_field` | `score_org` | `Hn_drop_full` | `Rg_drop_frac_full` | `ring_tail` | `S_edge` | note |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| v15 best-full | `undetermined` | `False` | `0.7945` | `0.5674` | `0.4508` | `0.0744` | `-0.0030` | `0.8143` | `0.3224` | entropy-drop present but no size-collapse witness |
| v16 adaptive (aon) | `internal_implosion` | `True` | `0.4546` | `0.3193` | `0.1452` | `0.0744` | `0.1598` | `0.4633` | `0.1046` | clear Mode-2 with size-collapse + weak cortex |
| v16 fixed (fon) | `internal_implosion` | `True` | `0.8142` | `0.5259` | `0.4282` | `0.0793` | `0.00846` | `0.7608` | `0.2775` | still Mode-2 with reduced geometric shrink |

Interpretation:
- The same cell4 trajectory is version-sensitive in this envelope: v15 stays below Mode-2 trigger, while v16 crosses it.
- Entropy-drop magnitude is similar across all three rows (`~0.074-0.079`), so entropy alone does not separate the labels.
- The decisive separation is the size-collapse witness: v15 has none (`Rg_drop_frac_full < 0`), while v16 adaptive is strongly positive and v16 fixed remains weakly positive.
- This is consistent with tightened semantics: `internal_implosion` is not assigned on entropy-drop alone; it requires size-collapse plus shape evidence.

---

## **5) Commands (Runs + Tests)**

Smoke baseline (rerun4):
```bash
OUT_DIR=outputs/p13b-field-persistence-smoke-iter4-sec6-rerun4 \
  ./experiments/scripts/run_field_persistence_smoke.sh
```

Smoke with stress case (rerun5):
```bash
OUT_DIR=outputs/p13b-field-persistence-smoke-iter4-sec6-rerun5 \
INCLUDE_ADAPTIVE_STRESS=1 \
  ./experiments/scripts/run_field_persistence_smoke.sh
```

Smoke with stress + expected minimum dynamics check (rerun6):
```bash
OUT_DIR=outputs/p13b-field-persistence-smoke-iter4-sec6-rerun6 \
INCLUDE_ADAPTIVE_STRESS=1 \
EXPECTED_MIN_MASK_UPDATE_EVENTS=1 \
EXPECTED_MIN_MASK_CHURN_MAX=0.01 \
  ./experiments/scripts/run_field_persistence_smoke.sh
```

Latest smoke regeneration with lag/event witness columns (rerun7):
```bash
OUT_DIR=outputs/p13b-field-persistence-smoke-iter4-sec6-rerun7 \
INCLUDE_ADAPTIVE_STRESS=1 \
EXPECTED_MIN_MASK_UPDATE_EVENTS=1 \
EXPECTED_MIN_MASK_CHURN_MAX=0.01 \
  ./experiments/scripts/run_field_persistence_smoke.sh
```

Latest smoke regeneration with explicit tail-sample policy (rerun8):
```bash
OUT_DIR=outputs/p13b-field-persistence-smoke-iter4-sec6-rerun8 \
INCLUDE_ADAPTIVE_STRESS=1 \
EXPECTED_MIN_MASK_UPDATE_EVENTS=1 \
EXPECTED_MIN_MASK_CHURN_MAX=0.01 \
  ./experiments/scripts/run_field_persistence_smoke.sh
```

Latest smoke regeneration with stress-dynamics pass (rerun9):
```bash
OUT_DIR=outputs/p13b-field-persistence-smoke-iter4-sec6-rerun9 \
INCLUDE_ADAPTIVE_STRESS=1 \
EXPECTED_MIN_MASK_UPDATE_EVENTS=1 \
EXPECTED_MIN_MASK_CHURN_MAX=0.01 \
  ./experiments/scripts/run_field_persistence_smoke.sh
```

Optional stress preset (contractile forcing attempt):
```bash
OUT_DIR=outputs/p13b-field-persistence-smoke-contractile-probe \
INCLUDE_ADAPTIVE_STRESS=1 \
ADAPTIVE_STRESS_PRESET=force-contractile \
EXPECTED_MIN_MASK_UPDATE_EVENTS=1 \
EXPECTED_MIN_MASK_CHURN_MAX=0.01 \
  ./experiments/scripts/run_field_persistence_smoke.sh
```

Adaptive probe 4:
```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13b-adapt-churn-probe4 \
  --steps 200 --nx 256 --ny 256 --dx 0.1 --seed 1 \
  --snapshot-interval 5 --storage-mode memory \
  --field-interval 5 --field-downsample 1 \
  --sim-extra-args "--closure-mode soft --domain-mode adaptive --nonlocal-mode on --domain-adapt-interval 5 --domain-adapt-strength 0.3 --activity 0.65" \
  --domain-modes adaptive --nonlocal-modes on --continue-on-error
```

Adaptive probe 5:
```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13b-adapt-churn-probe5 \
  --steps 200 --nx 256 --ny 256 --dx 0.1 --seed 1 \
  --snapshot-interval 5 --storage-mode memory \
  --field-interval 5 --field-downsample 1 \
  --sim-extra-args "--closure-mode soft --domain-mode adaptive --nonlocal-mode on --domain-adapt-interval 50 --domain-adapt-strength 0.3 --activity 0.65" \
  --domain-modes adaptive --nonlocal-modes on --continue-on-error
```

Reclassify probe artifacts with tightened classifier:
```bash
./venv/bin/python experiments/scripts/classify_field_failure_mode.py \
  --artifact-dir outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline \
  --update-field-scores --emit-report

./venv/bin/python experiments/scripts/classify_field_failure_mode.py \
  --artifact-dir outputs/p13b-adapt-churn-probe5/adaptive-nonlocal-on-baseline \
  --update-field-scores --emit-report
```

Single-case cell1 validation (2000 steps, keep animation):
```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13b-cell1-single-v16-aon-anim-s2000 \
  --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 \
  --snapshot-interval 50 --storage-mode memory \
  --field-interval 10 --field-downsample 2 \
  --sim-extra-args "--closure-mode soft --init-mode field --init-field outputs/landscapes/cell-1-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --domain-adapt-strength 0.3 --domain-adapt-interval 50 --activity 0.65" \
  --domain-modes adaptive --nonlocal-modes on \
  --collect-animation --animation-name cell1-v16-s2000.mp4 \
  --continue-on-error
```

Single-case cell4 validation (2000 steps, keep animation):
```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13b-cell4-single-v16-aon-anim-s2000 \
  --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 \
  --snapshot-interval 50 --storage-mode memory \
  --field-interval 10 --field-downsample 2 \
  --sim-extra-args "--closure-mode soft --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --domain-adapt-strength 0.3 --domain-adapt-interval 50 --activity 0.65" \
  --domain-modes adaptive --nonlocal-modes on \
  --collect-animation --animation-name cell4-v16-s2000.mp4 \
  --continue-on-error
```

Single-case cell1 fixed-domain validation (2000 steps, keep animation):
```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13b-cell1-single-v16-fon-anim-s2000 \
  --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 \
  --snapshot-interval 50 --storage-mode memory \
  --field-interval 10 --field-downsample 2 \
  --sim-extra-args "--closure-mode soft --init-mode field --init-field outputs/landscapes/cell-1-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --domain-adapt-strength 0.3 --domain-adapt-interval 50 --activity 0.65" \
  --domain-modes fixed --nonlocal-modes on \
  --collect-animation --animation-name cell1-v16-fixed-s2000.mp4 \
  --continue-on-error
```

Single-case cell4 fixed-domain validation (2000 steps, keep animation):
```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13b-cell4-single-v16-fon-anim-s2000 \
  --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 \
  --snapshot-interval 50 --storage-mode memory \
  --field-interval 10 --field-downsample 2 \
  --sim-extra-args "--closure-mode soft --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --domain-adapt-strength 0.3 --domain-adapt-interval 50 --activity 0.65" \
  --domain-modes fixed --nonlocal-modes on \
  --collect-animation --animation-name cell4-v16-fixed-s2000.mp4 \
  --continue-on-error
```

v15 best-full knob validation (cell1 + cell4, 2000 steps, CUDA, keep animation):
```bash
CUDA_VISIBLE_DEVICES=0 ./venv/bin/python experiments/scripts/run_active.py \
  --sim-script simulations/active/simulation-v15-cuda.py \
  --out-dir outputs/p13b-cell1-single-v15-bestfull-anim-s2000 \
  --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 \
  --storage-mode memory --snapshot-interval 50 \
  --field-interval 10 --field-downsample 2 \
  --collect-animation --animation-name cell1-v15-bestfull-s2000.mp4 \
  --sim-extra-args "--closure-mode soft --closure-softness 0.8 --spark-softness 0.08 --collapse-softness 0.5 --identity-cap-fraction 0.25 --coherence-bg-floor 0.02 --identity-birth-gate-fraction 0.9 --init-mode field --init-field outputs/landscapes/cell-1-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3" \
  --score-persistence

CUDA_VISIBLE_DEVICES=1 ./venv/bin/python experiments/scripts/run_active.py \
  --sim-script simulations/active/simulation-v15-cuda.py \
  --out-dir outputs/p13b-cell4-single-v15-bestfull-anim-s2000 \
  --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 \
  --storage-mode memory --snapshot-interval 50 \
  --field-interval 10 --field-downsample 2 \
  --collect-animation --animation-name cell4-v15-bestfull-s2000.mp4 \
  --sim-extra-args "--closure-mode soft --closure-softness 0.8 --spark-softness 0.08 --collapse-softness 0.5 --identity-cap-fraction 0.25 --coherence-bg-floor 0.02 --identity-birth-gate-fraction 0.9 --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3" \
  --score-persistence
```

v15 post-run persistence extraction/classification/composite scoring:
```bash
./venv/bin/python experiments/scripts/extract_field_persistence.py \
  --artifact-dir outputs/p13b-cell1-single-v15-bestfull-anim-s2000
./venv/bin/python experiments/scripts/classify_field_failure_mode.py \
  --artifact-dir outputs/p13b-cell1-single-v15-bestfull-anim-s2000 \
  --update-field-scores --emit-report
./venv/bin/python experiments/scripts/score_organism_persistence.py \
  --artifact-dir outputs/p13b-cell1-single-v15-bestfull-anim-s2000 \
  --emit-report

./venv/bin/python experiments/scripts/extract_field_persistence.py \
  --artifact-dir outputs/p13b-cell4-single-v15-bestfull-anim-s2000
./venv/bin/python experiments/scripts/classify_field_failure_mode.py \
  --artifact-dir outputs/p13b-cell4-single-v15-bestfull-anim-s2000 \
  --update-field-scores --emit-report
./venv/bin/python experiments/scripts/score_organism_persistence.py \
  --artifact-dir outputs/p13b-cell4-single-v15-bestfull-anim-s2000 \
  --emit-report
```

Scorer-only edge sensitivity sweep (no reruns):
```bash
./venv/bin/python experiments/scripts/score_organism_persistence.py \
  --artifact-dir outputs/p13b-cell1-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline \
  --edge-center 0.85 --edge-scale 0.35 \
  --out-json outputs/p13b-edge-sensitivity-s2000/cell1-adaptive-center085-scale035.organism_scores.json

./venv/bin/python experiments/scripts/score_organism_persistence.py \
  --artifact-dir outputs/p13b-cell4-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline \
  --edge-center 0.85 --edge-scale 0.35 \
  --out-json outputs/p13b-edge-sensitivity-s2000/cell4-fixed-center085-scale035.organism_scores.json
```

Tests run for changed contracts:
```bash
PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q \
  tests/test_field_failure_classifier_regression.py \
  tests/test_field_persistence_ablation_contract.py \
  tests/test_field_persistence_schema_contract.py
```

---

## **6) Current Classifier Thresholds (Snapshot)**

Source of truth:
- `experiments/scripts/classify_field_failure_mode.py` defaults (tightened Mode-2 version used for rerun16).

Core deltas/correlation:
- `delta_rg_thr = 1e-2`
- `delta_rm_thr = 1e-3`
- `delta_p2r_thr = 1e-1`
- `delta_hn_thr = 1e-3`
- `corr_min = 0.6`

Mode-2 (internal implosion) tightening:
- `rg_drop_frac_min = 0.05`
- `rg_slope_min = 1e-2`
- `p2r_slope_min = 1e-2`
- `p2r_ratio_min = 1.1`
- `hn_drop_min = 0.01`
- `hn_slope_min = 1e-4`

Domain-driver exclusion / event-conditioned evidence:
- `contractile_evidence_min = 1e-3`
- `rm_negative_frac_min = 0.6`

Sample-adequacy guard:
- `min_mode_samples = 8`
- Tail window remains `tail_fraction`-driven (default `0.25` unless overridden by packet/CLI).

Mode-3 (mixed) semantics update:
- `mixed` now uses strict AND logic: `domain_cond && internal_signal`.
- `internal_signal` remains `size-collapse && (peakiness || entropy)` for `C_direct` lanes.
- Classifier now emits mixed interpretability helpers:
  - `mode_evidence.domain`, `mode_evidence.internal`
  - `mixed_driver_hint` (`domain_first` / `internal_first` / `unclear`)

Interpretation note:
- Threshold snapshots are versioned by rerun artifact; if defaults change, record a new snapshot block with the corresponding rerun IDs.

---

## **7) Next Iteration Target**

- Keep smoke as contract regression, and keep at least one larger adaptive probe in CI/nightly to verify nonzero mask-update observability.
- For scientific ablations, treat Mode-1 conclusions as admissible only when `fp_mask_update_events > 0` and `fp_mask_evidence_source=telemetry`.
