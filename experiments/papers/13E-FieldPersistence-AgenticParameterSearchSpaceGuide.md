# 13E — Field Persistence Agentic Parameter Search Space Guide

Date: 2026-02-18

Companion to:
- `experiments/papers/13A-Activity-FieldPersistence.md`
- `experiments/papers/13B-FieldPersistence-ImplementationChecklist.md`
- `experiments/papers/13C-FieldPersistence-ComparisonNote-Iteration1.md`
- `experiments/papers/13D-FieldPersistence-AgenticGuide.md`

## 0) Purpose

Turn Paper-13 persistence diagnostics into repeatable intervention loops:
- explore broad existing knob space (not a single example axis),
- estimate each knob's influence on outcome metrics,
- identify whether a change moves identity, field, both, or neither,
- prioritize knobs that improve failure phenotype without damaging already-good axes.

## 1) Locked Evaluation Contract

- Keep identity and field as separate axes in reports.
- Keep mode semantics fixed (`domain_contractile`, `internal_implosion`, `mixed`, `undetermined`).
- Do not alter metric definitions during a single search campaign.
- Record scorer/classifier threshold overrides explicitly when used.
- Keep source lanes separated (`C_direct` vs `J_proxy`).
- Use anti-drift run identity for every row:
  - `git_commit`,
  - `config_hash`,
  - `artifact_schema_versions`.

## 1A) Campaign Manifest and Hashing (Required)

Every campaign root must contain `campaign_manifest.json` with:
- `campaign_id`, `start_time`, `host`, `cuda_runtime`,
- `git_commit`,
- script paths used (`run_active.py`, `extract_field_persistence.py`, `classify_field_failure_mode.py`, `score_organism_persistence.py`),
- threshold/calibration overrides (if any),
- schema versions (`13B.x`, `13E.x`),
- default envelope (cell/seed/grid/steps).

Every run row must include:
- `git_commit`,
- `config_hash`,
- `artifact_schema_versions`.

`config_hash` must hash normalized payload of:
- simulator args string,
- extraction knobs,
- classifier/scorer overrides,
- `init_field` path and `init_field_key`.

### 1A.1 Canonical `campaign_manifest.json` Example

```json
{
  "campaign_id": "p13e-loopB-cell4-seed0-v16-2026-02-18",
  "timestamp_utc": "2026-02-18T12:34:56Z",
  "git_commit": {
    "rc_sim": "abcdef1234567890",
    "experiments": "fedcba0987654321"
  },
  "artifact_schema_versions": {
    "field_persistence": "13B.1.1",
    "agentic_search_guide": "13E.1.0"
  },
  "config_hash": "sha256:...",
  "run_template": {
    "steps": 1000,
    "grid": [256, 256],
    "field_dump_interval": 25,
    "tail_frac": 0.25,
    "min_mode_samples": 12,
    "lag_max": 5
  },
  "cell_seed": {
    "cell_id": 4,
    "seed": 0,
    "init_key": "v16-cell4-seed0"
  },
  "sweep": {
    "loop": "B",
    "knobs": [
      {"name": "inhibitor_strength", "values": [0.0, 0.05, 0.1]},
      {"name": "boundary_source", "values": [0.0, 0.01]}
    ],
    "fixed": [
      {"name": "domain_mode", "value": "fixed"},
      {"name": "nonlocal", "value": true}
    ]
  },
  "preflight_gates": {
    "require_frames": true,
    "n_frames_min": 40,
    "tail_samples_min": 12
  },
  "ranking": {
    "objective": "minimize_Hn_drop_full",
    "guardrails": {
      "delta_score_id_min": -0.05,
      "delta_ring_tail_min": -0.05
    },
    "effect_min": {
      "mode_change": true,
      "primary_axis_min": 0.02
    }
  },
  "outputs": {
    "artifact_dir": "outputs/p13e-loopB-cell4-seed0/",
    "summary_tsv": "outputs/p13e-loopB-cell4-seed0/summary.tsv",
    "summary_md": "outputs/p13e-loopB-cell4-seed0/summary.md"
  }
}
```

### 1A.2 Strict Automation Rules

- Rule A:
  - `config_hash` must be computed from canonical JSON serialization of:
    - simulation args,
    - script args,
    - scorer/classifier overrides,
    - dump cadence,
    - init key/path.
- Rule B:
  - automation must refuse to rank any row where:
    - `status != ok`, or
    - `status == insufficient_frames`.

### 1A.3 Minimal Field Dictionary for Agent Loops

Automation should rely on this stable minimum set:
- Identity:
  - `score_id`, `stable_frac`, `turnover_norm`
- Field:
  - `fp_score_field`, `S_morph`, `S_edge`, `Hn_drop_full`, `ring_tail_median`, `Rg_drop_frac_full`
- Mode:
  - `fp_mode_classifier`, `fp_failure_detected`
- Domain routing:
  - `domain_activity_present`, `domain_contractile_present`
- Data validity:
  - `n_frames`, `fp_tail_samples`, `status`

## 2) Existing Knob Inventory (Use What Already Exists)

### 2.1 Simulation knobs (v12-v16 common core)

- Geometry/time:
  - `--nx`, `--ny`, `--dx`, `--headless-steps`, `--seed`
- Initialization:
  - `--init-mode`, `--init-field`, `--init-field-key`, `--init-flux-hints`
- Runtime/storage:
  - `--snapshot-interval`, `--storage-mode`, `--downsample`
- Metric-conditioning:
  - `--metric-blend`
  - `--detk-reg-mode`
  - `--detk-min`
  - `--eig-min`
  - `--eig-shift-max`
  - `--k-iso-eps`

### 2.2 Simulation knobs (version-conditional families)

- Identity/closure family (from v13+ / v14+ / v15+):
  - `--identity-cap-fraction`
  - `--coherence-bg-floor`
  - `--identity-birth-gate-fraction`
  - `--closure-softness`
  - `--spark-softness`
  - `--collapse-softness`
  - `--closure-mode` (v15+)
  - `--events-control-in-core` (v15+)
  - `--activity` (v15+)
- v16 nonlocal/domain family:
  - `--nonlocal-mode`
  - `--nonlocal-strength`
  - `--nonlocal-kernel-passes`
  - `--domain-mode`
  - `--domain-adapt-strength`
  - `--domain-adapt-interval`
  - `--operator-diagnostics`
  - `--operator-diagnostics-interval`

### 2.3 Extraction/scoring/classifier knobs

- Extraction (`extract_field_persistence.py`):
  - `--support-mode`, `--support-q`, `--support-tau`, `--tail-fraction`, `--boundary-radius`
- Classifier (`classify_field_failure_mode.py`):
  - thresholds for `Rg`, `R_M`, `p2r`, `Hn`, corr, contractile evidence, and sample floor (`--min-mode-samples`)
- Composite scoring (`score_organism_persistence.py`):
  - hard gates: `--rg-min`, `--aq-min`, `--score-org-min`
  - morphology penalties: `--k-rg`, `--k-aq`, `--k-h`, `--h-target`
  - edge sigmoid: `--edge-center`, `--edge-scale`

Note:
- Search campaigns should primarily tune simulation dynamics.
- Scorer/classifier knobs are calibration knobs; change them in separate scorer-sensitivity campaigns.

## 2A) Non-Exposed Parameter Policy

Many influential parameters are internal and not exposed as CLI knobs.
When a hypothesis points to a hidden/internal mechanism, use this policy:

1. Validate the hypothesis first without code changes.
- Use existing exposed knobs to create a counterfactual that should move the same mechanism.
- Prefer matched A/B comparisons (single-change runs) over broad edits.
- If possible, use scorer/classifier re-evaluation on existing artifacts before rerunning dynamics.

2. Only propose a new knob after evidence is positive.
- A new knob proposal must include:
  - hypothesis statement,
  - supporting evidence from no-code-change tests,
  - expected axis movement (`Hn_drop`, `ring/S_edge`, `Rg_drop`, identity turnover),
  - likely risks/regressions.

3. Proposal format for new knobs.
- Name + scope:
  - what subsystem it controls and where it acts.
- Default behavior:
  - must preserve current behavior when unset.
- Safe range:
  - initial range and step size for search.
- Success criteria:
  - concrete metric deltas and guardrails.

4. No speculative knob proliferation.
- Do not expose internal constants just because they exist.
- Add a knob only when:
  - existing knobs cannot test the mechanism adequately, and
  - hypothesis evidence indicates meaningful control leverage.
5. Minimum evidence bar for new knob proposal.
- Include at least one A/B test (no code changes before proposal) showing either:
  - mode change, or
  - primary-axis effect above minimum effect size (`|Δ| >= effect_min` agreed for the campaign).

## 3) Outcome Axes (What Influence Means)

Primary phenotype axes:
- Internal concentration/collapse:
  - `Hn_drop_full`, `Hn_tail_median`, `p2r_ratio_full`, `Rg_drop_frac_full`
- Cortex/edge viability:
  - `ring_tail_median`, `S_edge`
- Domain-driver evidence:
  - `fp_mask_update_events`, `mask_churn_max`,
  - `delta_RM_per_update_*`, `contractile_evidence`
  - `domain_activity_present`
  - `domain_contractile_present`
- Identity persistence:
  - `score_id`, `stable_frac`, `turnover_norm`

Decision outputs:
- Composite gate: `decision_org`, `score_org`
- Failure semantics: `fp_failure_detected`, `fp_mode_classifier`

## 4) Search Protocol (Broad, Then Focused)

### Phase 0: Freeze baseline per cell

For each cell of interest, run one locked baseline and store:
- `manifest.json`
- `field_scores.json`
- `classifier.json`
- `organism_scores.json`
- animation (if inspection required)
- row-level anti-drift keys:
  - `git_commit`, `config_hash`, `artifact_schema_versions`

### Phase 0.5: Frame Sufficiency Gate (Hard Precondition)

Before ranking/selection, require:
- `n_frames >= max(min_mode_samples + lag_max + 3, 40)`
- `fp_tail_samples >= min_mode_samples`

If not satisfied:
- mark row `status=insufficient_frames`,
- exclude row from influence ranking and winner selection.

### Phase 1: One-knob influence scan

Goal:
- measure marginal influence for many knobs quickly.

Method:
- keep all knobs at baseline except one,
- test 3 to 5 values per knob,
- compute deltas against baseline on core metrics.

Recommended delta sheet per run:
- `Δscore_id`
- `Δfp_score_field`
- `Δscore_org`
- `ΔHn_drop_full`
- `Δring_tail_median`
- `ΔRg_drop_frac_full`
- `Δturnover_norm`
- mode transition (`fp_mode_classifier` change or not)
- `failure_detected_before -> failure_detected_after`

Influence ranking must be mechanism-aware, not score-only:
- Loop B objective example:
  - maximize `-ΔHn_drop_full`
  - subject to guardrails `Δscore_id >= -0.05` and `Δring_tail_median >= -0.05`
- Loop C objective example:
  - maximize `Δring_tail_median`
  - subject to guardrails `ΔHn_drop_full <= +0.01` and `Δscore_id >= -0.05`

Mode transition matrix is first-class output for each knob:
- per-value transition: `mode_before -> mode_after`
- per-knob tallies:
  - `% remove failure_detected`
  - `% Mode2 -> undetermined`
  - `% regressions` (for example `undetermined -> internal_implosion`)

### Phase 2: Top-knob interaction scan

Select top K knobs (for example 4 to 6) from Phase 1 and run pairwise grids:
- `(k_i, k_j)` with 3x3 values each,
- same seed/envelope initially,
- report interaction signs:
  - synergistic,
  - antagonistic,
  - mostly independent.

### Phase 3: Intervention loops by mechanism

Loop A: Domain-driver control
- prioritize when mode shows domain evidence.
- route by tags:
  - if `domain_activity_present=True` and `domain_contractile_present=False`, deprioritize Loop A and prefer Loop B/C.
- tune `domain-adapt-strength`, `domain-adapt-interval`, optional fixed/adaptive toggle.
- success: lower contractile evidence without worsening internal metrics.

Loop B: Internal anti-collapse
- prioritize when `internal_implosion` persists in fixed-domain.
- tune closure/identity/metric-conditioning knobs.
- success: lower `Hn_drop_full` and `Rg_drop_frac_full`.

Loop C: Cortex maintenance
- prioritize when `S_edge` and ring remain weak.
- tune knobs that improve boundary activity while preserving identity.
- success: increase `ring_tail_median` and `S_edge` with stable `score_id`.

Loop D: Scorer-sensitivity hygiene (separate from dynamics)
- tune `edge_center/edge_scale` and related scoring knobs only in re-score campaigns.
- success: score interpretability improves without changing mode classification.

### Phase 4: Cross-cell robustness

After finding candidate settings:
- replay on at least `cell-1` and `cell-4`,
- keep envelope matched,
- verify improvements are not cell-specific regressions.

## 5) Practical Run Templates

### 5.1 Broad ablation matrix with custom knobs

```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13e-grid \
  --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 \
  --storage-mode memory --snapshot-interval 50 \
  --field-interval 10 --field-downsample 2 \
  --sim-extra-args "--closure-mode soft --activity 0.65 --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3" \
  --domain-modes fixed,adaptive \
  --nonlocal-modes off,on \
  --extra-case "alt-conditioning::--domain-mode adaptive --nonlocal-mode on --detk-reg-mode spd_shift --eig-min 1e-4 --k-iso-eps 1e-3"
```

### 5.2 Scorer-only sensitivity (no rerun)

```bash
./venv/bin/python experiments/scripts/score_organism_persistence.py \
  --artifact-dir outputs/p13b-cell4-single-v16-fon-anim-s2000/fixed-nonlocal-on-baseline \
  --edge-center 0.85 --edge-scale 0.35 --emit-report
```

### 5.3 Minimal Phase-1 Influence Template (Cheap but Valid)

Use this when scanning many knobs quickly:
- single cell, single seed,
- reduced runtime envelope but frame-valid:
  - `steps=1000`, `nx=256`, `ny=256`,
  - choose dump cadence such that `n_frames >= 40`,
- run domain-on and domain-off as separate campaigns.

Example:

```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13e-minscan \
  --steps 1000 --nx 256 --ny 256 --dx 0.1 --seed 1 \
  --storage-mode memory --snapshot-interval 25 \
  --field-interval 10 --field-downsample 2 \
  --sim-extra-args "--closure-mode soft --activity 0.65 --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3" \
  --domain-modes fixed,adaptive \
  --nonlocal-modes off,on
```

## 6) Influence Report Schema (Minimum)

For every row in a search table include:
- envelope:
  - `cell`, `sim_script`, `seed`, `steps`, `nx`, `ny`, `dx`
- anti-drift:
  - `git_commit`, `config_hash`, `artifact_schema_versions`
- run validity:
  - `status`, `n_frames`, `fp_tail_samples`, `min_mode_samples`, `lag_max_supported`
- knob payload:
  - exact changed flags and values
- source/provenance:
  - `source_field`, `fp_mask_evidence_source`, `fp_mode_evidence_missing`
- outputs:
  - `score_id`, `fp_score_field`, `score_org`, `decision_org`
  - `fp_failure_detected`, `fp_mode_classifier`
  - `domain_activity_present`, `domain_contractile_present`
  - `mode_before -> mode_after`, `failure_before -> failure_after`
  - `Hn_drop_full`, `p2r_ratio_full`, `Rg_drop_frac_full`
  - `ring_tail_median`, `S_edge`
  - `fp_mask_update_events`, `mask_churn_max`, `contractile_evidence`

## 7) Stopping Criteria

Stop a loop only when both hold:
- best primary objective has not improved by `eps_obj` for 2 consecutive rounds,
- median guardrail degradation over last `N` runs exceeds campaign threshold.

Use axis-specific stop checks:
- Loop B stop checks emphasize `Hn_drop_full` plus identity/edge guardrails.
- Loop C stop checks emphasize `ring_tail_median` plus entropy/identity guardrails.

Declare candidate winner only if:
- improvement appears in at least one other cell or seed,
- mode semantics remain stable and interpretable.

## 8) Key Principle

Do not optimize only `score_org`.
Always track which axis moved:
- identity turnover,
- internal collapse,
- cortex/edge viability,
- domain-driver contractility.

Interventions are accepted only when movement direction matches intended mechanism.
