# CHIPS-FF × MLIP Arena athlete pilot protocol

**Status:** design frozen before the six benchmark-scored athlete runs; runner-only image overlay added after a no-network setup failure.
**Source baseline:** Harbor-Master adaptation commit `f518acc` (`Add JHU Slidev presentation for materials benchmarks`), now represented by Open-SSI PR #2 from `yicao-elina`.
**Run type:** descriptive feasibility pilot; no population inference.

## Question and claim boundary

Can three configured agent systems use the existing Harbor task contracts to
run the source-provided scientific workflow and submit outputs accepted by the
independent verifier for each bounded derived task?

The source benchmarks have zero native agent tasks. These trials measure
workflow execution under the two explicitly derived tasks. A reward of 1 means
that the submitted artifacts reproduced the task's fixed MACE calculation
within its verifier contract. It is not a CHIPS-FF population score, an MLIP
Arena leaderboard score, model-to-DFT accuracy, or scientific validation of a
new potential. MACE remains the fixed calculator inside each task; the athlete
is the model plus its coding agent, prompt, tools, runtime, and limits.

## Frozen task roster

| Task | Solver-visible work | Required submission | Verifier target | Existing task budget |
| --- | --- | --- | --- | --- |
| CHIPS-FF Ge-169 | Run `/app/workflow/run_mlearn.py` on the provided 12-atom record with the pinned MACE-MP-0 medium model. | Two one-row zipped force/stress CSVs plus `mlearn_mace_job_info.json`. | 36 force components in eV/Å and 9 row-major stress components in GPa, compared with the pinned calculation under the task tolerances. | 2 CPUs, 8 GiB memory, 20 GiB storage; 900 s agent timeout; 300 s separate verifier. |
| MLIP Arena Cu₂ | Reproduce the 618-point, 1.188–7.378 Å Cu₂ curve using the pinned MACE-MP(M) CPU/float32 calculation and the source analyzer conventions. | `CuCu.extxyz` and `metrics.json` with 13 numeric source metrics and 3 identity fields. | All 618 geometries, energies, forces and all 16 metric fields against the task's independently recomputed fixed-model reference. | 2 CPUs, 4 GiB memory, 4 GiB storage; 1200 s agent timeout; 300 s separate verifier. |

Task inputs, instructions, verifier, solver template, and scientific runtime
dependencies are frozen by the source commit. Each run uses a generated copy
with the same task contract and a shared runner-only image overlay; only the
environment Dockerfile adds the pinned Node/Qwen/Codex CLIs. The original task
directories remain unchanged. See `RUNNER_OVERLAY.md` and the generated source
and overlay hashes in the versioned runner-overlay manifest.

## Athlete arms and registration

Exact local model tags, Ollama digests, quantization, generations, and agent
runner versions are recorded in `MODEL_REGISTRY.json`.

| Athlete ID | Model | Harbor runner | Endpoint and controls |
| --- | --- | --- | --- |
| `qwen35-4b` | `qwen3.5:4b`, 4.7B, Q4_K_M, local Ollama | `qwen-coder` 0.29.2 | OpenAI-compatible Ollama endpoint at `host.docker.internal:11434/v1`; only the selected local model host is allowed for inference. |
| `qwen3-8b` | `qwen3:8b`, 8.2B, Q4_K_M, local Ollama | `qwen-coder` 0.29.2 | Same endpoint, runner, task, and resource policy as the 4B arm. |
| `gpt6-luna` | `gpt-6-luna` | Harbor `codex` agent, Codex CLI 0.163.0 | Codex account authentication is provided at runtime and excluded from committed artifacts; web search is disabled and reasoning effort is low. |

The available Qwen models are from different generations (`qwen3.5` and
`qwen3`). The pilot compares the three complete model-agent systems and cannot
isolate parameter-count effects. Harbor `qwen-coder` and `codex` also use
different agent CLIs; runner differences remain part of each system.

## Design, run count, and pairing

- Six primary cells: 3 athlete systems × 2 tasks.
- One scored Harbor trial per valid cell (`-k 1`), with one concurrent trial
  at a time (`-n 1`). Setup, provider and authentication failures before a
  valid model response are preserved as infrastructure attempts and excluded
  from the athlete denominator. The work is deterministic at the
  scientific-calculator layer; agent behavior can still vary. One trial per
  cell is enough for a feasibility pilot, but not for reliability estimates
  or inferential comparisons.
- Every cell uses the same committed task folder, instruction, visible inputs,
  container image recipe, verifier, and task-level CPU, memory, storage, timeout,
  and network constraints. Harbor's separate verifier remains unchanged.
- Freeze the actor model digest or hosted model ID, runner version, endpoint,
  reasoning setting, prompt, run command, environment, and job name in each
  receipt. Never put access tokens or auth JSON in the repository.
- Preserve every attempted job. A provider/network/install failure is marked
  as an infrastructure failure and does not become a zero scientific score.
  A verifier rejection after a completed agent submission is an athlete result.
- Record the initial timeout, final status, Harbor reward, exception count,
  verifier failure reason, required-artifact completeness, elapsed wall time,
  and token/cost fields when the runner reports them. Use verifier metrics only
  for within-task diagnostics; do not combine force, stress, energy, and curve
  metrics into one cross-benchmark number.

## Prespecified analysis

The primary outcome is each cell's independent verifier result and Harbor reward
(0 or 1). Report a six-row table with task, athlete configuration, reward,
verifier status, artifact completeness, runtime, exceptions, and failure class.
Report task-specific MAEs/errors only when the verifier supplies them, with
units and task tolerances alongside. If a completed athlete run has reward 0,
classify its failure from the saved verifier output; do not label it a model
quality score. No mean reward, overall ranking, confidence interval, or
parameter-size causal claim will be presented from this pilot.

## Existing oracle and control evidence

`build_oracle_registry.py` builds `oracle-registry.json` from the already
committed run artifacts. Positive known-answer oracle runs and negative no-op /
malformed controls have distinct roles. Oracle results calibrate the fixed
workflow and verifier; controls check rejection behavior. None are athlete
trials. The first MLIP Oracle attempt described in the existing report failed
artifact transfer and is retained as a historical integration issue, not as a
scientific failure or an accepted reference.

Before scored runs, two Qwen runner setup attempts also failed before
verification: the source image blocked package installation under no-network,
and overlay v1 broke an npm entry-point symlink. Both are retained and
classified as infrastructure attempts in `PREFLIGHT_ATTEMPTS.json`; overlay
v2 fixes the entry point without changing task files outside the generated
Dockerfile.

For the athlete report, compare outputs with these stored known-answer
artifacts, while preserving the verifier's independent recomputation:

- CHIPS-FF force/stress archives and job-info output under
  `docs/chipsff/derived_workflow/evidence/harbor_oracle/outputs/`.
- MLIP Arena's complete 618-frame `CuCu.extxyz` and serialized metrics under
  `docs/mlip-arena/derived-cu2/reference-run/`.

## Execution and completion gate

1. Confirm the `automat` Colima profile and Docker/Compose are healthy; keep
   Harbor concurrency at one. Confirm both local Ollama tags and the Codex
   model runner before launching scored work.
2. Build the shared CLI bundle into copies of both source tasks, then verify
   that task instructions, inputs, solver, verifier, requirements, and task
   TOML are byte-identical to the source task. The failed initial Qwen setup
   attempt is recorded separately; it stopped before any model request.
3. Run the six frozen cells from those overlay copies into
   `.work/benchmark-pilot/jobs/<athlete>/`. Use distinct job names and retain
   full Harbor job directories.
4. For each valid athlete cell, confirm one terminal trial and a verifier
   evaluation. Confirm all required files and schemas for reward-1 submissions;
   record verifier reasons for reward-0 submissions. For blocked infrastructure
   cells, retain the terminal attempt receipts, identify whether the verifier
   ran on an empty submission, and exclude that cell from athlete scores.
5. Build a checksummed run manifest with source/overlay task-tree hashes, model/runner identity,
   job/trial IDs, commands, timestamps, rewards, output file hashes, and linked
   Oracle/control entries.
6. Analyze each task separately, update the English Slidev evidence and
   narrative, independently review the report and slide claims, then commit the
   evidence package and open a stacked PR targeting the adaptation branch at `f518acc`.

The pilot closeout accepts either one scored terminal trial or a documented
infrastructure-blocked state for each of the six cells. All receipts and
available artifacts must validate, source-oracle files must remain
hash-identical, and the PR relationship and base must be verified. The
GPT-6 Luna cells ended in an approved-path blocker: API-key mode resolved an
empty key, while the auth.json mode could not load workspace-managed policies.
No policy bypass was attempted and no valid Luna model response exists.

## Post-run outcome

Four Qwen cells reached the verifier: one passed and three were rejected. The
passing Qwen 3.5 4B CHIPS-FF output matched every source Oracle force/stress
component. Qwen 3.5 4B's MLIP Arena output was incomplete and malformed; both
Qwen 3 8B cells timed out with required outputs absent. The Luna failures are
separate from these four scored outcomes. See pilot-results.json and REPORT.md
for the cell-level evidence and interpretation.
