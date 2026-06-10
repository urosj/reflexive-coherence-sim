# Paper 19C - Scale-Free Variables Agentic Guide

Date: 2026-03-02

Companion to:
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19B-ScaleFreeVariables-UserGuide.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `experiments/papers/19E-ScaleFreeVariables-KnownCornerMemo.md`
- `experiments/papers/19F-ScaleFreeVariables-EvolutionStub.md`
- `experiments/papers/18C-ParameterSweep-AgenticGuide.md`

## Purpose

Execution guide for agent tasks on the `v19` simulator family:
- claim-chain execution,
- calibration sweeps and bundle builds,
- validation-matrix runs,
- nightly/golden integrity checks.

## Non-Negotiable Rules

1. Keep simulator family identity explicit (`sim_family=v19`).
2. Use CUDA for v19 claim/calibration runs; do not silently fall back to CPU.
3. Keep claim-fail inputs native telemetry only (allowlist enforced).
4. Use single-source validity mapping helper (`1C`, `2A`, `2D`).
5. Keep bucket valve semantics exact:
   - `invalid` stop,
   - `warning` continue with `claim_eligible=false`,
   - `valid` allow claim eligibility.
6. Keep cross-family compare default-deny unless explicit opt-in.
7. Do not overwrite frozen golden/calibration bundles without explicit override intent.
8. Update `19D` trace for every significant change (including failed attempts/reversals).

## Agent Input Contract

Collect/infer before execution:
- mode: `claim`, `explore`, `calibration`, `matrix`, `nightly`, or `inspect`,
- manifest or manifest lock path,
- output root and run id policy,
- device plan (`cuda` ids, parallelism),
- whether policy/bundle rewiring is in scope or forbidden.

## Mode A - Claim Run

Use canonical wrapper:

```bash
bash experiments/p18/scripts/run_p18_claim.sh \
  --execution-backend simulator \
  --manifest <V19_MANIFEST_JSON> \
  --policy experiments/p18/manifests/p18_nightly_policy_v1.json
```

Post-run checks:
1. resolved policy/bundle ids match v19 defaults (`v3` -> `v5`),
2. `sim_device=cuda`,
3. phase completion status (`2D.done` expected for passing cells),
4. nightly golden selected by family.

## Mode B - Calibration Sweep / Bundle Build

Sweep:

```bash
./venv/bin/python experiments/scripts/run_v19_calibration_sweep.py \
  --execute \
  --calib-id <CALIB_ID> \
  --cuda-devices 0,1,2,3
```

Bundle build:

```bash
./venv/bin/python experiments/scripts/build_v19_calibration_bundle.py \
  --run-root <CALIB_RUN_ROOT> \
  --policy-id <P19_POLICY_ID> \
  --recipe-id v1_percentile95
```

Required checks:
- `n_runs_total == n_runs_used_for_thresholds`,
- `n_runs_ignored == 0` for claim-grade freeze,
- `device_class == cuda`,
- semantic pin parity enforced.

## Mode C - Validation Matrix

Matrix execution rule:
- classify cells explicitly as expected-pass or expected-fail corners.

For known fail corners, require stable signature checks via:
- `experiments/scripts/validate_v19_known_fail_signature.py`

Do not treat expected `2A` stop on known corner as pipeline break if signature is stable.

## Mode D - Nightly / Golden Integrity

Nightly contract:
- identity drift remains strict,
- golden chosen by `sim_family`,
- CLI `--golden` override has highest priority and must be intentional.

If mismatch occurs:
1. separate identity drift from behavior drift,
2. only mint/update family-specific golden from canonical witness roots,
3. do not relax identity checks to force pass.

Known-corner handling:
- treat `(nx=512, dx=0.025)` refinement cell as expected 2A robustness-fail under current defaults unless a scoped recovery program is explicitly opened.
- use `experiments/scripts/validate_v19_known_fail_signature.py` to verify signature stability.

## Hard Stop Conditions

Stop and resolve before continuing if any are true:
1. missing required native telemetry keys for v19 claim surfaces,
2. policy/bundle semantic mismatch (`failed_v19_calibration_semantic_mismatch`),
3. mixed device class in calibration set,
4. cross-family compare attempted without explicit allow flag,
5. unresolved lineage freeze contract drift.

## Agent Response Template

Return in this order:
1. run identity (mode, root, manifest/policy ids, device),
2. completion status by phase,
3. key validity/claim outcomes (`validity_level`, `claim_eligible`),
4. evidence artifact paths,
5. reversals/failed attempts,
6. next minimal step (if any).

## Prompt Template

```text
Use experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md.
Mode: <claim|calibration|matrix|nightly|inspect>.
Keep v19 family identity strict, CUDA execution only for claim/calibration, and native-only claim-fail gates.
Return policy/bundle resolution, phase outcomes, and concrete artifact evidence paths.
Update 19A checklist and 19D trace for any substantive run/change.
```
