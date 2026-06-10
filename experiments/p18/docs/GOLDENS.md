# P18 Golden Digest Catalog

Nightly wrappers compare against these goldens.

| Mode/Profile | Golden File | Typical Use |
|---|---|---|
| claim (`full`/`core`) | `experiments/p18/manifests/p18_golden_nightly_digest_v1.json` | Synthetic claim baseline regression |
| claim (`full`/`core`, `sim_family=v19`) | `experiments/p18/manifests/p18_golden_nightly_digest_v2_v19.json` | v19 claim nightly regression (family-specific identity surface) |
| claim (SIM micro) | `experiments/p18/manifests/p18_golden_nightly_digest_sim_micro_v1.json` | Simulator contract micro validation |
| explore runtime (`full`) | `experiments/p18/manifests/p18_golden_nightly_digest_explore_runtime_v1.json` | Non-claim exploration nightly with mapping-only crosspaper |

## Selection

- `run_p18_claim.sh` defaults to policy-based golden selection by `sim_family` (`p18_nightly_policy_v1.json`):
  - default family -> `p18_golden_nightly_digest_v1.json`,
  - `v19` family -> `p18_golden_nightly_digest_v2_v19.json`.
- `run_p18_explore.sh` defaults to `p18_golden_nightly_digest_explore_runtime_v1.json`.
- Override with `--golden <path>` when running a different campaign identity.

## Comparability Boundary

- Golden matching is an identity regression check, not a cross-family performance comparison.
- Cross-family compare is default-deny (`allow_cross_sim_family_compare=false` in nightly policy).
- If a run belongs to `v19`, using the legacy v18 golden is expected to fail with identity drift.
