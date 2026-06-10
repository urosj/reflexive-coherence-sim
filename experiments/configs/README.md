# Experiment Configs

This directory contains retained experiment configs, summary artifacts, and
historical command provenance used by the paper/evidence stack.

Path policy:

- runnable paths should be repository-relative where possible;
- historical output paths may refer to generated artifacts that are not part of
  the minimal install surface;
- absolute local user-home paths should not be added to new artifacts;
- when reproducing an older run, treat a missing output path as a reproduction
  target rather than as a source-code dependency.
