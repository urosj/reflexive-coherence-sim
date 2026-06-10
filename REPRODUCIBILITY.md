# Reproducibility and Artifacts

This repository is meant to be reconstructable, but it does not include the
full generated artifact store.

The complete historical outputs for all experiments are approximately 2 TB.
Those outputs include run roots, telemetry, snapshots, videos, generated fields,
intermediate reports, and other large artifacts. They are not included in this
public repository.

## What Is Included

The repository includes the materials needed to understand and reconstruct the
work:

- [results/](results/) contains reconstruction plans, milestone notes, and gap
  checklists for the historical experiment path.
- [experiments/README.md](experiments/README.md) gives the paper and evidence
  arc.
- [experiments/papers/](experiments/papers/) contains the paper sets,
  implementation details, checklists, runbooks, handoffs, and detailed
  experimentation logs.
- [experiments/scripts/](experiments/scripts/) contains the runners, analyzers,
  validators, and reconstruction helpers used by the paper sequence.
- [experiments/configs/](experiments/configs/), [experiments/policies/](experiments/policies/),
  and [experiments/schemas/](experiments/schemas/) contain retained configs,
  policy contracts, and schema surfaces used by the experiment stack.

The papers and logs should be treated as the primary historical evidence for
the important results and interpretations. They record what was run, why it was
run, what was observed, how it was interpreted, and where claim boundaries were
kept.

## Public Test Artifact Rehydration

Some tests exercise historical contracts that originally read small files from
`outputs/`. Because `outputs/` is excluded from the public repository, recreate
the lightweight public-test fixtures before running the full test suite:

```bash
./venv/bin/python scripts/rehydrate_public_test_artifacts.py
./venv/bin/python -m pytest -q
```

The rehydration helper writes ignored files under `outputs/`. It restores small
JSON summaries, reference manifests, and deterministic synthetic analyzer
fixtures needed by tests. It does not recreate the historical raw telemetry
store, snapshots, videos, or large generated fields. When a test fixture is
synthetic rather than historical telemetry, the generated artifact is marked as
public-test-only in its provenance fields.

Use full experiment reruns when you need to inspect or audit actual telemetry.
Use the rehydration helper when you need a clean checkout to run repository
contract tests against the retained public evidence surface.

## When To Rerun

Use the included papers, logs, configs, and scripts when you need to reason
about the historical result, interpretation, claim boundary, or next experiment
path.

Rerun experiments when you need to analyze actual telemetry outputs, inspect
snapshots/videos/generated fields, reproduce a numerical artifact, test a new
hardware/runtime environment, or audit whether a historical output can be
regenerated from a clean checkout.

## LLM-Assisted Reconstruction

The easiest reconstruction path is often with help from an LLM or coding agent.
Many paper sets include agentic instructions, implementation checklists,
runbooks, and detailed experiment logs. Those logs are intended to be sufficient
for an agent to pick up the relevant paper family, locate the scripts/configs,
identify the expected output roots, and continue from the documented state.

When using an LLM, give it:

- the paper or step being reconstructed;
- the relevant paper/log files;
- the target script and config paths when known;
- the intended output root;
- the claim ceiling or interpretation boundary you are auditing.

## CUDA and CPU

The simulations are best run on CUDA, and many historical runs were designed for
parallel execution across multiple CUDA devices. Most existing policy and
evidence claims are tied to declared CUDA runs and should be read in that device
context.

The code can fall back to CPU and should still run, but CPU replay is slower and
may not be byte-identical to the original CUDA outputs. CPU reruns are useful
for reconstruction, debugging, method inspection, and regenerating evidence when
CUDA is unavailable. When a claim depends on the historical CUDA evidence lane,
record the CPU runtime context explicitly and treat the result as regenerated
evidence rather than a byte-for-byte replay.

## Reporting Problems

If a documented rerun path is incomplete, stale, or fails under a clean checkout,
please file an issue with:

- the paper/step being reconstructed;
- the command used;
- the expected output or artifact path;
- your hardware/runtime context, including CUDA or CPU mode;
- the error output or first missing dependency/path.

Issues: <https://github.com/urosj/reflexive-coherence-sim/issues>
