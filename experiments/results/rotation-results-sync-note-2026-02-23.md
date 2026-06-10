# Paper-16 Rotations Essential Results Snapshot

Date: 2026-02-23

This snapshot mirrors essential Paper-16 artifacts from `outputs/` into `experiments/results/` for persistence.

Included content policy:
- matrix manifests/ledgers,
- summary outputs (`summary/`, `summary14/`),
- run-level score/report packets (`scores.json`, `tierC_scores.json`, `scores_B.json`, `report*.md`),
- rotation sidecars (`rotation_config.json`),
- simulation videos (`simulation_output.mp4`) when present.

Excluded by design:
- large raw telemetry/field blobs (`telemetry.jsonl`, `fields.npz`, `series.npz`, etc.).

Copied source roots:
- outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1
- outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1
- outputs/v17-priorimploder-cell4-rotation-r3
- outputs/v17-cell1-rotation-area2-readback14-s200

Referenced in docs but currently missing in outputs at copy time:
- outputs/v17-cell1-rotation-area2-s1000
- outputs/v17-cell1-rotation-area2-strong-s1000
- outputs/v17-cell1-rotation-area2-ring-s1000
- outputs/v17-cell1-rotation-area2-ring-strong-s1000
- outputs/v17-cell1-rotation-area2-compare
- outputs/v17-cell1-rotation-area2-ring-compare
- outputs/v17-priorimploder-pairs-r2

## Second Sync Pass (after outputs refresh)

Additional sync completed on 2026-02-23 after outputs were refreshed. This pass copied essential artifacts from:
- all `outputs/p13b-*` roots,
- all rotation-related `outputs/v17-*` roots used in Paper-16 work (including previously-missing area/ring/pairs runs and matrix smoke/claim runs).

Result:
- `synced_dirs=49` into `experiments/results/<same-dir-name>`.
- `p13b-*` historical persistence runs are now mirrored in `experiments/results/`.
- rotation video/media and summary packets are present for the newly-added v17 roots as well.
