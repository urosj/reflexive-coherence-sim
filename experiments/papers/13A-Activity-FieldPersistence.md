# **Paper 13A — Activity Field Persistence (Non-Imploding Organism Criteria)**

Companion to:
- `experiments/papers/13-ActivitySlider-PersistenceSearch.md`
- `experiments/papers/13D-FieldPersistence-AgenticGuide.md`
- `experiments/papers/13E-FieldPersistence-AgenticParameterSearchSpaceGuide.md`

---

## **0) Purpose**

Paper 13 scores persistence mainly through identity dynamics (`n_active` stability/churn).  
This paper adds a second axis: **field persistence** (shape/extent/cortex behavior over time), so a run can no longer pass by becoming a tiny stable knot.

Design rule:
- Keep **Identity Persistence** and **Field Persistence** as separate report sections.
- Optionally combine them into a composite score only after both are shown independently.

---

## **1) Two-Axis Contract**

Axis A (existing):
- `S_id`: current identity persistence score from Paper 13.

Axis B (new):
- `S_field`: morphology + cortex + domain-stability score from field telemetry.

Combined (optional):
- `S_org = S_id * sqrt(S_morph * S_edge)` with hard fail gates on collapse.

Hard gate examples:
- `Rg_tail_median >= Rg_min`
- `Aq_tail_median >= A_min`

If hard gate fails, `S_org = 0` even when `S_id` is high.

---

## **2) Field Metrics (Per Step, Then Summarized)**

Use both:
- **Full run** summary
- **Tail window** summary (default last 20-30%)
- Classifier evidence should include both full-run and tail-window trends; tail is the primary mode gate.

### **2.1 Extent / Size**

1. Second-moment radius (`Rg`)
- weights `w = max(C - tau, 0)` (or top-q support).
- center `mu = sum(w*x)/sum(w)`.
- `Rg^2 = sum(w*|x-mu|^2)/sum(w)`.

2. Support area fraction
- threshold support: `A_tau = #(C > tau)/N`.
- preferred robust support: `A_q = #(C > quantile(C,1-q))/N`.

3. Boundary length proxy (`P`)
- finite-difference perimeter on binary support.

### **2.2 Peakiness / Collapse**

4. Peak-to-RMS (`p2r`)
- `p2r = max(C) / sqrt(E[C^2])`.

5. Normalized entropy (`Hn`)
- `p_i = C_i / sum(C)`, `H = -sum(p_i log p_i)`, `Hn = H/log(N)`.
- implosion signature: `Hn` decreases.

6. Gini coefficient (optional)
- concentration-sensitive collapse indicator.

### **2.3 Cortex / Boundary Activity**

Define support `S = 1[C > tau]`; boundary ring `B = dilate(S,r) \ erode(S,r)`.

7. Ringness of gradient
- `ring = E(|grad C| | B) / E(|grad C| | S)`.

8. Boundary-localized transport (if `J_mag` exists)
- `cortexJ = E(|J| | B) / E(|J| | S)`.

### **2.4 Adaptive-Domain Witnesses (Mandatory when domain is adaptive)**

9. Mask area and equivalent radius
- `A_M = #(M=1)/N`
- `R_M = sqrt(A_M/pi)`.

10. Mask churn
- `DeltaM = #(M_t xor M_{t-1}) / #(M_t or M_{t-1})`.
- Update counters (diagnostic):
  - `fp_mask_frames_seen`
  - `fp_mask_update_events`
  - `fp_mask_update_event_frac`

### **2.5 Provenance + Scale Contract (Mandatory)**

Mask provenance fields:
- `fp_mask_available` (bool)
- `fp_mask_is_synthetic` (bool)
- `fp_mask_evidence_source` in `{telemetry, derived, none}`

Classifier evidence-availability field:
- `fp_mode_evidence_missing` (e.g. `["mask"]` when mask evidence is non-telemetry)
- `undetermined_reason` (required when classifier mode is `undetermined`; list of explicit evidence-based blockers)
- `fp_tail_samples` (tail-frame count actually used for tail diagnostics)
- `fp_failure_detected` (boolean; true only for `domain_contractile` / `internal_implosion` / `mixed`)
- `mode_evidence.domain` (domain-driver strength; currently `contractile_evidence`)
- `mode_evidence.internal` (internal-collapse strength; normalized signal count)
- `mixed_driver_hint` in `{domain_first, internal_first, unclear}`

Scale metadata for `Rg` comparability:
- `rg_coordinate_space` (currently `pixel_index`)
- `rg_grid_shape` (effective field grid used for Rg computation)
- `rg_base_grid_shape` (base simulation grid, if known)
- `rg_field_downsample` (effective field downsample factor)

Enforcement rules:
- If `fp_mask_available == false`, then `R_M` and `mask_churn` metrics must be `NaN` (not zero-filled).
- If `fp_mask_evidence_source == derived`, keep computed values but treat mask evidence as derived/proxy, not telemetry-backed.
- If lag-correlation support is too sparse (`corr_lag_max_supported` below requested lag, or pair counts < admissible minimum), classifier must include `corr_insufficient_samples` and treat lag-corr evidence as non-admissible.

---

## **3) Failure Mode Classifier**

Tail-window signatures:

### **Mode 1: Domain Contractile Loop**
- `R_M` trending down
- `R_g` trending down with `R_M`
- mask churn spikes near update times
- peakiness rises

Primary signature:
- strong positive `corr(R_M, R_g)` + both downward trends.

### **Mode 2: Internal Implosion in Stable Domain**
- `R_M` flat
- `R_g` down
- `p2r` up
- `Hn` down

Operational tightening (current implementation):
- Evaluate Mode-2 only after domain-driven contraction is excluded.
- Require strong implosion evidence:
  - size collapse signal (`Rg` slope/drop),
  - plus at least one of `{peakiness rise, entropy drop}` for `C_direct`.
- For non-`C_direct` sources (proxy lanes), require stricter evidence (all implosion components).
- If domain-driver evidence is present (`contractile_evidence` + negative `delta_Rg` on RM-shrink updates), do not label Mode-2 alone; route to Mode-1 or Mixed.

### **Mode 3: Mixed**
- strict AND semantics:
  - Mode-1 evidence is real (`domain_cond` / `domain_driver_contractile`)
  - and Mode-2 evidence is real (`internal_signal`, which requires size-collapse plus implosion-shape evidence).
- mixed must not trigger from peak/entropy signals alone without size collapse.
- mixed interpretability should expose:
  - `mode_evidence.domain`
  - `mode_evidence.internal`
  - `mixed_driver_hint`

Companion full-run evidence (for “early implosion then quiet tail” cases):
- `mask_churn_fullrun_mean`
- `mask_churn_max`
- `corr_RM_Rg_full`
- lag-coupling witnesses:
  - `corr_RM_lag1_Rg_full`, `corr_RM_lag2_Rg_full`, `corr_RM_lag5_Rg_full`
  - companion diagnostics: `corr_RM_lag{1,2,5}_pairs`, `corr_lag_max_supported`
- event-conditioned witnesses:
  - `delta_Rg_after_update_mean`
  - `delta_RM_at_update_mean`
  - `mask_update_event_count_from_churn`
  - domain-driver helpers: `delta_RM_update_min`, `delta_RM_update_frac_negative`,
    `delta_Rg_update_mean_given_RM_shrink`, `contractile_evidence`
- full-run slope/delta companions for `R_M`, `R_g`, `p2r`, `Hn`
- explicit implosion companions:
  - `Rg_drop_frac_full`
  - `p2r_ratio_full`
  - `Hn_drop_full`
- event-audit payload (for update-index traceability):
  - `mask_update_frame_idxs`, `mask_update_steps`,
  - `RM_before_update`, `RM_after_update`, `delta_RM_per_update`,
  - `Rg_before_update`, `Rg_after_update`, `delta_Rg_per_update`
- if classifier mode is `undetermined`, require `undetermined_reason` to distinguish missing-evidence vs weak-signal cases.
- if `fp_tail_samples < 3`, classifier must include `tail_window_too_short` and tail-only diagnostics are non-admissible.

---

## **4) Why Identity-Only Scoring Misses This**

Identity stability can remain high while field morphology collapses into a compact attractor.

Therefore:
- `S_id` alone is insufficient.
- add `S_field` gate to avoid false positives on “non-imploding organism” claims.

---

## **5) Composite Scoring (Recommended Minimal Form)**

`S_id`: from Paper 13.  
`S_morph`:
- `exp(-kR * CV(Rg_tail)) * exp(-kA * CV(Aq_tail)) * exp(-kH * max(0, H_target - median(Hn_tail)))`

`S_edge`:
- monotone normalization of median `ring` (or `cortexJ` when available).

Final:
- if hard collapse gate fails -> `S_org = 0`
- else `S_org = S_id * sqrt(S_morph * S_edge)`.

Composite diagnostics that must be exposed for interpretability:
- `S_morph`, `S_edge`, `S_field`
- `Rg_tail_cv`, `Aq_tail_cv`, `Hn_shortfall`
- `edge_source`, `edge_metric_value`
- edge calibration anchors:
  - `edge_map_ring_0p5`
  - `edge_map_ring_1p0`
  - `edge_map_ring_1p5`

### **5A) Current Scorer Knobs (Defaults)**

Current defaults in `experiments/scripts/score_organism_persistence.py`:
- Entropy term:
  - `h_target=0.8`
  - `k_h=4.0`
  - `S_morph` entropy factor: `exp(-k_h * max(0, h_target - Hn_tail_median))`
- Edge term:
  - `edge_center=1.0`
  - `edge_scale=0.25`
  - `S_edge = sigmoid((edge_metric - edge_center)/edge_scale)`

Operational implication:
- For recent v16 `cell-1` / `cell-4` long-horizon runs, `Hn_shortfall=0` (entropy penalty inactive).
- In that envelope, `S_edge` is the dominant scorer sensitivity lever.

### **5B) Fixed-vs-Adaptive Findings Snapshot (v16, 2000 steps)**

From matched `cell-1` and `cell-4` runs:
- `cell-1` adaptive: `outputs/p13b-cell1-single-v16-aon-anim-s2000/`
- `cell-1` fixed: `outputs/p13b-cell1-single-v16-fon-anim-s2000/`
- `cell-4` adaptive: `outputs/p13b-cell4-single-v16-aon-anim-s2000/`
- `cell-4` fixed: `outputs/p13b-cell4-single-v16-fon-anim-s2000/`

Observed pattern:
- Both cells remain `internal_implosion` in fixed-domain runs (`fp_failure_detected=True`), so adaptive mask motion is not the sole cause.
- Adaptive domain strongly amplifies geometric shrink (`Rg_drop_frac_full`) but does not remove intrinsic internal-collapse signatures.
- Field-score suppression in this envelope is driven primarily by weak edge/cortex (`S_edge`), not entropy shortfall.

---

## **6) Artifact/Data Contract**

### **6.1 Immediate (`fields.npz`-first)**

If only these are available:
- `post_J_postclamp__J_mag_field`
- `post_K_raw__T_rb_trace_field`
- `post_K_raw__T_grad_trace_field`

compute a weaker proxy:
- `Rg(J)`, `Aq(J)`, `p2r(J)`, entropy(J), ringness on J-support.

### **6.2 Preferred Additions**

Dump (sparse cadence is acceptable):
- `C` field
- domain mask `M`
- optional metric scalar fields (`det(g)`, `log_det_g`, trace-like proxies).

At minimum add step scalars:
- `C_mass`, `Rg(C)`, `Aq(C)`, `p2r(C)`, `Hn(C)`
- `A_M`, `R_M`, `mask_churn`
- `ring`, optional `cortexJ`.

---

## **7) Intervention Mapping**

### **If Mode 1 (Domain contractile)**
- minimum mask radius/area clamp
- mask hysteresis + inertia
- post-update dilation margin
- churn budget per update

### **If Mode 2 (Geometry contractile)**
- area/radius homeostasis target
- curvature/regularity penalty on metric scalars
- anisotropy cap (eigenvalue ratio clamp)

### **If Mode 3 (Metabolism deficit / mixed)**
- boundary source + interior sink
- activator-inhibitor extension
- divergence-free swirl advection assist

---

## **8) Fast Disambiguation Ablation Grid**

Run order:
1. fixed domain vs adaptive domain
2. adaptive + {baseline, min-radius, inertia}
3. fixed + {baseline, size-homeostasis, curvature/aniso clamp}
4. cross with nonlocal {off,on}
5. evaluate at `delta=0.01` and `delta=0.02` where relevant
6. when testing Mode-1 detectability, include at least one adaptive-stress case and require nonzero mask updates (`fp_mask_update_events > 0`) before interpreting domain-contractile evidence.
7. for stress smoke, record expected minimum dynamics and warn when unmet:
   - `expected_min_mask_update_events`
   - `expected_min_mask_churn_max`

Interpretation rule:
- if fixed domain still implodes, mask feedback is not primary.

---

## **9) Reporting Contract**

Every field-persistence report must contain:

1. **Identity Persistence** section
- existing Paper-13 metrics (`S_id`, stable/alive/turnover/birth proxies).

2. **Field Persistence** section
- `Rg`, `Aq`, `p2r`, `Hn`, ring/cortex metrics, and domain witnesses (`R_M`, churn).

3. **Classifier** section
- Mode 1 / 2 / 3 decision with supporting trend/correlation evidence.
- Must include mask-provenance context: `fp_mask_evidence_source`, `fp_mode_evidence_missing`.

4. **Composite (optional)** section
- hard-gate status and `S_org`.
- include component diagnostics (`S_morph`, `S_edge`, `Rg_tail_cv`, `Aq_tail_cv`, `Hn_shortfall`) so low `S_field` can be attributed to specific terms.
- include edge calibration anchors for interpretability:
  - `ring 0.5 -> S_edge`, `ring 1.0 -> S_edge`, `ring 1.5 -> S_edge`
  - with active scorer parameters (`edge_center`, `edge_scale`).

Default aggregate outputs:
- compact report: `summary.md`
- detailed report: `summary_detailed.md`
- source-separated tables: `summary_C_direct.tsv`, `summary_J_proxy.tsv`
- optional stress dynamics check (smoke wrapper): warning or strict failure when adaptive stress does not satisfy expected minimum mask dynamics.
