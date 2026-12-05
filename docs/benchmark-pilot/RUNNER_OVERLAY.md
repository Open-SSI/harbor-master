# Runner-only offline installation overlay

## Why this exists

The first Qwen 4B Harbor attempt stopped during agent setup, before the model
was called. Harbor tried to install `curl` inside the solver container; the
task's `network_mode = "no-network"` blocked Debian package access. The run is
preserved under `.work/benchmark-pilot/jobs/qwen35-4b/` as an infrastructure
failure, with no athlete reward.

The pilot therefore preinstalls both agent CLIs in the image build stage and
passes `skip_install=true` to Harbor. At solver runtime the agent keeps the
original no-network policy, with access limited to its selected model
endpoint. The same two CLI packages are present in every athlete's task image.

Overlay v1 copied npm-generated executable shims as files, which broke their
relative module paths. The first v1 Qwen attempt exited before a model request.
Overlay v2 copies the pinned Node runtime and global modules, then recreates
the Qwen/Codex symlinks in the target image. Both failed attempts remain
separate infrastructure records.

## Overlay contents

- Node 22 arm64 build stage pinned to
  `node:22-slim@sha256:dbfc182a6fa77abdfded8170166d26879e4ed30401683c2e46f1acd5ba55805d`.
- `@qwen-code/qwen-code@0.29.2`.
- `@openai/codex@0.163.0`.
- The original task-specific Python base, scientific dependencies, workflow,
  input data, solver template, task TOML, and verifier are retained.
- Only the generated copy's `environment/Dockerfile` changes. The overlay
  builder verifies all other files byte-for-byte and records source/overlay
  tree hashes in the versioned runner-overlay manifest.

The Node stage runs at image-build time. Runtime calls remain subject to the
task's network policy. The model/API and runner version are still frozen and
recorded separately for each athlete cell.

## Generate the isolated task copies

From the repository root:

```bash
python3 docs/benchmark-pilot/build_runner_overlay.py
```

The script writes generated task copies under
`.work/benchmark-pilot/runner-tasks-v2/`. It refuses to overwrite an existing
directory. It does not edit the committed task folders or the task contracts.
Run Harbor against the generated v2 copies and pass
`--agent-kwarg skip_install=true` plus each registered agent version.
