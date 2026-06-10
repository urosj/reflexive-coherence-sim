# 15F — Coherence Landscape Agentic Parameter Exploration Protocol

Date: 2026-02-16

Companion to:
- `experiments/papers/15C-CoherenceLandscape-Runbook.md`
- `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
- `experiments/papers/15E-CoherenceLandscape-ExperimentationLog-Iteration5.md`
- `experiments/papers/15G-CoherenceLandscape-UsersGuide.md`
- `experiments/papers/15H-CoherenceLandscape-AgenticGuide.md`

## Purpose

Define a strict, agent-executable protocol to search simulation operating parameters for `cell-1..cell-4`, identify:
- a transferable default profile (single parameter set for all 4 cells),
- and per-cell tuned profiles (best strict robustness per cell).

This is an operations protocol (what to run next), not a historical log.

## Locked Contract (Do Not Change During Search)

1. Use strict Paper-15 evaluation for claim-grade decisions (Suite A):
- thresholds: `experiments/scripts/landscape_readback_thresholds.json`
- decision field for claims: `decision_strict` / `paper15_effective`
- Suite A defaults: `beta_rb_baseline=0.0`, `beta_rb=1.0`, `frg_beta2=2.0`

2. Keep metric definitions fixed:
- do not modify OCR mask logic, FRG definitions, LCE, or RLI formulas.
- do not edit threshold values inside a search campaign.

3. Keep solver family fixed unless explicitly stated:
- `simulation-v16-cuda.py`
- `--closure-mode soft --nonlocal-mode off --domain-mode fixed`

4. Keep seed set fixed for robustness stage:
- `{1,2,3}`

5. Suite safety is mandatory:
- every summary row must include `frg_suite`.
- never merge Suite A and Suite B rows in one table; publish suite-stratified outputs.
- claim-grade labels must come from Suite A only.

## Search Scope

Cells in scope:
- `cell-1`
- `cell-2`
- `cell-3`
- `cell-4`

Primary search parameters:
- `blend` (metric blend in v16 update path)
- `kappa_grad` scale factor

Secondary parameters (only after primary search converges):
- `steps` (time horizon)
- optional stress check: resolution (`nx, ny`)

Suite lane policy:
- Suite A (`frg_suite=A`) is the optimization/claim lane.
- Suite B (`frg_suite=B`) is a local gain-stability diagnostic lane run on finalists.

## Objective Function

Rank candidates in this order:

1. Maximize strict pass count across 4 cells.
2. Maximize strict pass rate across seeds (`1..3`) for each cell.
3. Maximize worst-case strict margin:
- `min(strict_margin_OCR, strict_margin_FRG_ratio, strict_margin_LCE, strict_margin_abs_DeltaRLI, strict_margin_FRG1, strict_margin_FRG2)`
4. Minimize instability indicators:
- high `op_condK_max_median`
- persistent degeneracy fractions when accompanied by strict failures.
5. For finalists only, prefer candidates with acceptable Suite-B gain stability:
- `FRG_ratio_B` inside configured band around `1` (default `0.8..1.25`).

The protocol should output:
- one global default profile,
- one per-cell tuned profile table,
- and a justification based on strict margins/fail counts.

## Phase Plan

### Phase 0 — Baseline Freeze

Run fixed-profile baseline once to pin references and artifacts.

```bash
bash experiments/scripts/run_landscape_iteration5_efficacy_pack.sh
```

Archive:
- `outputs/p15-iter5-efficacy/run_manifest.json`
- `outputs/p15-iter5-efficacy/summary/*`

### Phase 1 — Coarse Operating Regime Scan

Goal: find viable `kappa_grad` band and blend window.

Recommended grid:
- `kappa factor`: `3, 5, 7, 10, 12`
- `blend`: `0.0125, 0.015, 0.0175, 0.02, 0.0225, 0.025, 0.03`
- seed: `1`
- steps: `200`

Execution pattern:
1. For each cell, compile/load init field from `outputs/p15-iter5-efficacy/compiled-fields`.
2. For each `(kappa, blend)` pair, run Tier-B Suite A (`beta_rb_baseline=0.0`, `beta_rb=1.0`, `frg_beta2=2.0`) and collect `scores.json`.
3. Build Suite-A summary tables with strict fields and strict margins.

Minimum required row fields:
- `frg_suite`
- `beta_triplet`
- `ocr_mask_source`, `ocr_mask_q`
- `decision_loose`
- `decision_strict`
- `paper15_effective`
- `strict_failed_thresholds`
- `strict_margin_OCR`
- `strict_margin_FRG_ratio`
- `strict_margin_LCE`
- `strict_margin_abs_DeltaRLI`
- `thresholds_source`

### Phase 2 — Local Refinement Around Winners

For each cell, select top coarse candidates (strict-effective first).  
Refine with:
- blend micro-window: `best +/- 0.0025` (step `0.00125` where practical)
- kappa micro-window: nearest neighbors around best coarse factor

Stop refinement for a cell when both hold:
- no strict-pass-count improvement for 2 consecutive refinement rounds,
- best candidate strict margins improve by < `0.001` for 2 rounds.

### Phase 3 — Seed Robustness Gate

For each finalist profile (global candidate + per-cell tuned candidates):
- run seeds `1,2,3`
- aggregate with `experiments/scripts/summarize_seed_robustness.py`

Accept profile as claim-grade only if:
- strict pass rate >= `2/3` per cell, and
- no systematic single-gate failure pattern unresolved by nearest-pass suggestion.

Required report fields:
- `frg_suite` (`A`)
- per-cell pass rate
- `strict_failed_counts`
- mean and sd of OCR, FRG_ratio, LCE
- explicit failing gates if pass rate < `2/3`

### Phase 3B — Suite B Gain-Stability Check on Finalists

For each finalist profile from Suite A:
- run Tier-C with operating-point defaults (`beta_star=1.0`, `beta_delta=0.1`), or a documented alternative.
- collect `tierC_scores.json` / `scores_B.json`.

Required Suite-B report fields:
- `frg_suite` (`B`)
- `beta_star`, `beta_delta`, `beta_triplet`
- `FRG1_B`, `FRG2_B`, `FRG_ratio_B`
- `decision_gain_stability`
- `margin_ratio_min_B`, `margin_ratio_max_B`
- `ocr_mask_source`, `ocr_mask_q` (OCR informational only)

Interpretation rule:
- local linear-ish response target is `FRG_ratio_B ~= 1` under normalized FRG definition.

### Phase 4 — Confirmation Stress Check

Run winning profiles at one harder condition:
- either longer horizon (`steps=400`)
- or higher resolution (`nx=256, ny=256`) if compute budget allows

A winner is stable if strict classification does not collapse across most cells in stress check.

## Decision Policy

Use two labels but do not mix semantics:
- exploration label: `decision_loose`
- claim label: `decision_strict`
- gain-stability label (diagnostic): `decision_gain_stability` (Suite B)

If they disagree:
- treat strict result as authoritative for Paper-15 claims,
- record disagreement explicitly in the summary table.

## Failure-to-Action Map

If strict fails on `OCR_active` only:
- move toward `nearest_pass_blend` first,
- if still short, test nearby higher `kappa`.

If strict (Suite A) fails on `FRG_ratio`:
- treat as saturation/conditioning issue,
- adjust blend away from local failure edge and re-check `op_condK_max_median`.

If Suite B fails on `FRG_ratio_B`:
- treat as local gain instability near the operating point.
- ratio below band: concavity/saturation; ratio above band: superlinear/kink-like regime.
- do not reinterpret this as a direct Paper-15 strict fail by itself.

If strict fails on `|DeltaRLI_auc|` only:
- keep same regime and extend horizon (`steps`) before changing geometry or thresholds.

If strict fails on multiple gates:
- return to coarse regime scan for that cell; do not force local tuning.

## Output Artifacts (Per Campaign)

Store under one root, e.g.:
- `outputs/p15-iter6-agentic-search/`

Required structure:
- `manifest.json` (search space, fixed constants, thresholds file path)
- `rows_suiteA.tsv` / `rows_suiteA.json` (all Suite-A runs)
- `rows_suiteB.tsv` / `rows_suiteB.json` (finalist gain-stability diagnostics)
- `aggregate_suiteA.tsv` / `aggregate_suiteA.json` (claim-grade summaries)
- `aggregate_suiteB.tsv` / `aggregate_suiteB.json` (gain-stability summaries)
- `recommendation.md` (global default + per-cell tuned + reasons)

`manifest.json` must include:
- exact thresholds path and hash,
- script paths/commits used,
- CUDA device/runtime notes,
- date/time range of campaign.

## Recommended Starting Point (Based on Iteration-5)

Start from:
- default transferable blend candidate: `0.0225`
- per-cell initial blends:
  - `cell-1: 0.0175`
  - `cell-2: 0.03`
  - `cell-3: 0.025`
  - `cell-4: 0.0225`
- high-sensitivity operator regime candidate: `kappa_grad x10`

Use these as seed points for Phase-1/2 search; do not assume they are final winners.

## Agent Execution Checklist

1. Confirm locked contract and thresholds file.
2. Run coarse scan and generate Suite-A strict-margin table.
3. Run local refinement from strict-effective coarse points.
4. Run 3-seed robustness on finalists.
5. Run Suite-B gain-stability checks on finalists and publish separate Suite-B tables.
6. Run one stress confirmation.
7. Publish recommendation with:
- global default profile,
- per-cell tuned profiles,
- strict pass rates and failure counts,
- explicit tradeoff note (transferability vs robustness),
- suite-stratified evidence (`frg_suite=A` vs `frg_suite=B`) without mixing rows.
