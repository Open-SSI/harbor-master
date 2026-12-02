# Athlete pilot runbook

This runbook records the repeatable path from a source workflow to a scored
Harbor athlete trial. It covers the two bounded derived tasks at adaptation
commit `f518acc`. The source benchmarks have no native agent tasks, so a Harbor reward measures
whether an athlete completed this task contract. It does not mean leaderboard
parity or physical model accuracy.

## Evidence roles

- **Oracle:** the known-answer run from the fixed scientific workflow. The
  Oracle registry lists its outputs and hashes. Oracle output calibrates the
  task and verifier.
- **Negative control:** no-op and malformed submissions test verifier
  rejection. They are separate from both Oracle and athlete runs.
- **Athlete:** a model plus its coding agent, prompt, tools, runtime and
  budget. Keep its submitted artifacts and verifier receipt in the pilot
  results registry. A passing athlete output does not become the canonical
  Oracle.
- **Human:** the same contract can support a matched human session, but this
  pilot measured no human session.

## Before launching a scored trial

1. Start the existing `automat` Colima profile and verify Docker/Compose.
   Confirm the task's model endpoint is reachable from Docker. Keep Harbor
   concurrency at one.
2. Register model digests and agent-runner versions in
   `MODEL_REGISTRY.json`. Record the effective runtime context reported by
   `ollama ps`; do not substitute the model card's maximum context.
3. Build the v2 runner-only task copies:

   ```bash
   python3 docs/benchmark-pilot/build_runner_overlay.py
   ```

   The builder keeps the task instructions, inputs, solver, verifier,
   requirements and task TOML byte-identical. It changes only the generated
   Dockerfile to install the pinned Qwen and Codex CLIs at build time. The
   runner uses `skip_install=true`, so no package installation occurs inside
   the offline solver.
4. Check `runner-overlay-manifest-v2.json` and the task-tree comparison before
   running a model. Never edit the source task to help one athlete.
5. Freeze one fresh trial for each of the six athlete × task cells. Use `-k 1`,
   `-n 1`, and `--max-retries 0`. Preserve each job under a unique name. Do not
   let another Harbor task use the shared Colima profile at the same time.

## Commands

Run these from the repository root. The config and socket below are the
existing local Docker setup for the `automat` profile.

### Local Qwen models

```bash
DOCKER_CONFIG=/Users/yicao/Documents/JHU/harbor-master/.work/docker-config \
DOCKER_HOST=unix:///Users/yicao/.colima/automat/docker.sock \
/Users/yicao/Documents/JHU/harbor-master/.venv/bin/harbor run \
  -p .work/benchmark-pilot/runner-tasks-v2/chipsff-ge169 \
  -a qwen-coder -m qwen3.5:4b \
  --agent-kwarg base_url=http://host.docker.internal:11434/v1 \
  --agent-kwarg api_key=ollama \
  --agent-kwarg version=0.29.2 \
  --agent-kwarg skip_install=true \
  -o .work/benchmark-pilot/jobs/qwen35-4b \
  --job-name pilot-qwen35-4b-chipsff --yes -n 1 -k 1 --max-retries 0
```

For the other task, replace `chipsff-ge169` with `mlip-arena-cu2`, use a
distinct `--job-name`, and send output to the same athlete's jobs directory.
For the 8B arm, use `qwen3:8b` and the `qwen3-8b` output directory.

### GPT-6 Luna through Codex

```bash
DOCKER_CONFIG=/Users/yicao/Documents/JHU/harbor-master/.work/docker-config \
DOCKER_HOST=unix:///Users/yicao/.colima/automat/docker.sock \
/Users/yicao/Documents/JHU/harbor-master/.venv/bin/harbor run \
  -p .work/benchmark-pilot/runner-tasks-v2/chipsff-ge169 \
  -a codex -m gpt-6-luna \
  --allow-agent-host api.openai.com \
  --allow-agent-host auth.openai.com \
  --agent-env CODEX_FORCE_AUTH_JSON=true \
  --agent-kwarg version=0.163.0 \
  --agent-kwarg reasoning_effort=low \
  --agent-kwarg disable_web_search=true \
  --agent-kwarg skip_install=true \
  -o .work/benchmark-pilot/jobs/gpt6-luna \
  --job-name pilot-gpt6-luna-chipsff --yes -n 1 -k 1 --max-retries 0
```

The MLIP Arena task uses its overlay path and a different job name. This
configuration uses the host's existing Codex auth.json through Harbor's
supported auth-file path; no auth contents are printed or copied into the
repository. The first two Luna attempts used the API-key path and reached HTTP
401 because the resolved key was empty. The auth.json attempt then failed to
load workspace-managed policies before the agent returned a task answer. Stop
at this error. Do not disable, suppress or bypass managed workspace policies.
The Luna cells therefore have no valid athlete score in this pilot.

## Close each cell

For every job, capture the Harbor job and trial IDs, task checksum, athlete
digest, runner version, effective context, exact job name, start and finish
times, token and cost fields when available, exception type, reward, verifier
status, and every solver artifact's name, byte count and SHA256. Preserve raw
Harbor job folders under the ignored `.work/` scratch directory. Copy submitted
artifacts and sanitized receipts into `runs/<athlete>/<task>/` for the review
branch.

Classify terminal outcomes explicitly:

- Setup failure before model inference: infrastructure, excluded from the
  athlete result. Keep it in `PREFLIGHT_ATTEMPTS.json`.
- Agent timeout, API error or incomplete submission after inference: record
  reward, exception and verifier rejection as the configured model-agent
  system's failure for this cell. Do not convert it into a scientific
  prediction score.
- Verifier rejection after a terminal submission: record the verifier's exact
  missing-file, schema or numerical reason.
- Reward 1: all required artifacts passed that task's independent fixed-model
  reproduction checks.

For CHIPS-FF, report force MAE in eV/Å and stress MAE in GPa. For MLIP Arena,
report the accepted frame count and task-specific curve diagnostics. Keep
force, stress, energy and curve metrics separate. Do not calculate a single
cross-benchmark score or infer a parameter-count effect from these Qwen
checkpoints, which come from different generations.

## Study closeout

1. Validate every pilot receipt and artifact hash. Keep source Oracle hashes
   unchanged and confirm the no-op/malformed controls remain distinct.
2. Run `python3 docs/benchmark-pilot/build_pilot_results.py` to copy the
   accepted/partial task outputs and refresh the six cell receipts and
   `pilot-results.json`. Update the report, task-specific diagnostics,
   interactive Slidev explorer, PDF and TODO checkboxes. Keep infrastructure
   attempts, the human baseline and formal admission separate from measured
   athlete outcomes.
3. Review wording for claim limits: two derived tasks, one trial per athlete
   cell, no human baseline, and no source leaderboard parity.
4. Push both branches to the `yicao-elina` fork with `gh-rsi`. Open the
   adaptation PR against Open-SSI `main`, then open the stacked pilot PR with
   `codex/benchmark-adaptations-pr` as its base.

## Pilot closeout snapshot

The four local Qwen cells reached a verifier outcome: one passed and three
were rejected. Qwen 3.5 4B passed CHIPS-FF and its 36 force / 9 stress values
equal the positive source Oracle. Its MLIP submission omitted `metrics.json`
and used a nonstandard curve file; the 8.2B cells timed out with required
artifacts absent. Four preserved Luna infrastructure attempts did not produce
a valid model response. Detailed identifiers, token counts, result classes
and hashes are in `pilot-results.json`; the scientific and admission
interpretation is in `REPORT.md`.
