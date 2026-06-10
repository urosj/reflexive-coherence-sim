# Paper-18 Delivery Bundle

This directory packages the user-facing Paper-18 runners, docs, and manifest presets.

## Cross-Family Boundary (v18 vs v19)

- Paper-18 docs in this directory are authoritative for v18 infrastructure behavior.
- For v19 policy/mechanism semantics, use Paper-19 docs; do not infer v19 claim behavior from v18-only examples.
- Nightly golden selection is sim-family aware via policy (`p18_nightly_policy_v1.json`), and cross-family compare is default-deny.

## Layout

- `../scripts/run_p18_claim.sh`: one-command claim pipeline runner.
- `../scripts/run_p18_explore.sh`: one-command exploration pipeline runner.
- `../scripts/_common.sh`: shared path/env/defaults for both wrappers.
- `../manifests/`: nightly policy + golden digests.
- `../manifests/examples/`: example campaign manifests.

## Quick Start

Claim (synthetic demo default):

```bash
bash experiments/p18/scripts/run_p18_claim.sh
```

Explore (SIM demo default):

```bash
bash experiments/p18/scripts/run_p18_explore.sh
```

Both wrappers create a fresh run root under:

- `outputs/p18-delivery/claim/<campaign_id>/<run_id>/`
- `outputs/p18-delivery/explore/<campaign_id>/<run_id>/`

and print authoritative artifact paths at the end.

Explore wrapper now includes taxonomy in explore mode (`--phase taxonomy --mode explore`) and emits separate explore taxonomy artifacts under `campaign/reports/2B.explore_*`.

## Defaults

- `run_p18_claim.sh`
  - default manifest: `../manifests/examples/p18_claim_synthetic_demo.json`
  - default backend: `synthetic`
  - default golden: `../manifests/p18_golden_nightly_digest_v1.json`
- `run_p18_explore.sh`
  - default manifest: `../manifests/examples/p18_sim_explore_demo.json`
  - default backend: `simulator`
  - default golden: `../manifests/p18_golden_nightly_digest_explore_runtime_v1.json`

For full artifact contract, see `ARTIFACTS.md`.
For simulator requirements, see `SIM_ENV.md`.
For nightly golden mapping, see `GOLDENS.md`.
For AC-01..AC-24 closure evidence, see `P18_CAMPAIGN_REPORT_AC01_AC24.md`.
For scientist/engineer loop guidance (explore vs claim), see `experiments/papers/18B-ParameterSweep-UserGuide.md`.
For agentic run/sweep operating instructions, see `experiments/papers/18C-ParameterSweep-AgenticGuide.md`.
For v19 user workflow semantics, see `experiments/papers/19B-ScaleFreeVariables-UserGuide.md`.
For v19 agentic execution rules, see `experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md`.
For current-state handoff summary, see `RELEASE_SNAPSHOT.md`.
