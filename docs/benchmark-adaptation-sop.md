# Benchmark adaptation SOP

**Purpose.** A repeatable path from an existing scientific benchmark to Harbor tasks and reviewable evidence. Faithful source adaptation is the default. A separately named, user-authorized derived workflow task is a second path with a different estimand and no source-agent-parity claim. Adaptation, evaluator parity, scientific reproduction, and index admission are separate decisions. This SOP is a contributor checklist; it does not replace Harbor's versioned runtime skills, a source license, or domain-expert review.

Harbor already has versioned runtime prompts for [writing an adapter](../src/harbor_master/skills/adapt/write-adapter.md) and [checking fidelity](../src/harbor_master/skills/adapt/check-fidelity.md). Their source-fit gate matches this SOP: identify the scored system before generating tasks, and stop when the source has no native agent-task contract. The rest of this SOP adds the source, science, resource, and review workflow around those prompts.

## Choose the adaptation mode

- **Faithful source adaptation (default):** Harbor tasks preserve the source's agent-facing instructions, inputs, evaluator, and reference work. If the source scores scientific models or workflows and defines no agent task contract, record zero native Harbor tasks and stop task generation. This result is a valid source-fit finding, not an incomplete adapter.
- **Derived scientific-workflow task (explicit request only):** a user may ask to turn a source scientific workflow into a new agent-solving task. Use the opt-in [derived workflow guide](../src/harbor_master/skills/guides/adapt/derive-scientific-workflow.md). Keep the native source-fit result at zero, give the derived task a distinct name and estimand, and state that its agent score is not the source benchmark's model score. This path creates a new agent-workflow evaluation; it does not make the source a native agent benchmark.

Do not switch modes based on convenience, availability of a calculator, or a successful software test. Preserve both conclusions in the evidence package: what the source itself scores and what the new Harbor task will score.

## 1. Pin and inventory the source

- **Fit gate:** identify what the benchmark actually scores and who or what submits the scored result. Harbor-Master curates tasks for agents. A benchmark that scores ML interatomic potentials, simulators, or other scientific models is not thereby an agent benchmark because its workflows can be launched from code. In faithful source-adaptation mode, if the source does not define an agent-facing task and score, stop before task generation and report the mismatch; do not invent source tasks or claim a faithful adaptation. If the user explicitly requested a derived workflow task, record the same source-fit mismatch and then follow the separately named derived path above.
- Record the benchmark paper/version, repository commit or release, dataset revision, relevant file hashes, and the authors' primary agent-evaluation setting.
- Inventory the task families and the four task parts: solver instruction, solver-visible inputs/tools, evaluator, and reference solution. Mark missing or inaccessible parts explicitly.
- Check code, data, model/checkpoint, and paper rights/access separately. A code license does not automatically cover those other assets.

**Output:** a short source card that names the scored system and submission interface, plus a task map with one row per adaptable task/family, its source paths, and unresolved gaps. When the fit gate fails, record the source's native work units and missing agent-task parts as evidence, but do not call them adapted tasks.

## 2. Freeze the scientific contract before porting claims

For each task, write down the scientific question or paper claim, inputs and split, preprocessing, method/settings, output, exact evaluator implementation, selection rule, tolerance, and resource envelope. Distinguish what the paper says from what the released code actually computes. If they conflict, hold the paper-level claim; any code-defined variant must have a separate name and result.

For materials and computational chemistry, capture the fields that define the calculation: composition/structure, units and target properties, charge and spin where relevant, boundary conditions, reference code and method, basis/pseudopotential, cutoffs or k-points, convergence criteria, and solver/thermostat settings. Use only the fields applicable to that task; do not silently fill scientific gaps with defaults.

**Gate:** do not assign a scientific success criterion while the target, evaluator, or acceptable tolerance is ambiguous.

## 3. Map the benchmark faithfully into Harbor

For every faithful task, map the original instruction, files/tools available to the solver, evaluator, reference solution, and output location to the Harbor package. Preserve the benchmark's primary evaluated setting and the information available to its agents. Do not substitute a simpler side task, reveal grader/reference material, invent tasks, or change difficulty to make packaging easier.

For every explicitly authorized derived workflow task, define the new agent activity and success criterion before packaging. Pin the source workflow, scientific inputs, calculator/model and version, units, outputs, evaluator, tolerances, and resource envelope. Run the unmodified source workflow on the same frozen inputs where possible; any compatibility repair must be minimal, versioned, and covered by a regression or equivalence check. Identify each changed or added component and its effect on the estimand. Do not pass precomputed target outputs to the solver or use a fixed-answer task that can be solved without doing the declared work. Mark the package and every figure/report as **derived agent-workflow evidence**; never call it native source parity or source leaderboard performance.

The word “task” in a scientific workflow or MLIP benchmark may mean a simulation, property, model, or evaluation run. In faithful mode, do not convert those work units into agent tasks unless the source itself scores an agent solving them under a defined interface. If this semantic fit is absent, the faithful outcome is an explicit hold/rejection with its evidence. A derived task is allowed only under the explicit user request and separate contract described above.

Make unavoidable glue repairs explicit, minimal, and versioned. Record what could not be carried over and whether the change affects information, method, metric, or execution. Keep adapter code deterministic and offline; pin its source inputs. Task images may fetch external assets only through declared, pinned sources and authorized access, with runtime network behavior matching the benchmark setting.

## 4. Validate the adapter and evaluator

- Check package structure, task counts/IDs, required files, paths, schemas, and that generated tasks are stable across two runs from the same pinned inputs.
- Build the task environment and run the reference/oracle plus appropriate negative, empty, malformed, and boundary controls. Confirm tests and reference solutions are not visible to the solver.
- For faithful tasks, compare the original and Harbor evaluators on the same frozen submissions, including valid, invalid, and edge cases. State numerical tolerances and aggregation rules before comparing results.
- For derived workflow tasks, compare Harbor's scientific-output evaluator to the source workflow's outputs on shared frozen inputs and declare any changed metric or scope. This tests the scientific workflow port; it does not establish parity with the source benchmark's model ranking or agent score.

An adapter that builds is only an engineering pass. It does not establish evaluator parity or scientific reproduction.

## 5. Freeze and run the experiment

Before definitive trials, freeze the task roster, agent-visible context, model/agent versions, arms, seeds, repetitions, metrics, selection rules, and stop/retry policy. Include wall time, CPU/GPU, memory, disk/I/O, and monetary or token budgets. For long simulations, run a representative smoke test, estimate scale-up from measured throughput, and define what a checkpoint is expected to restore. A readable checkpoint alone does not prove resumable state or trajectory equivalence.

Keep terminal state, artifact completeness, evaluator parity, and scientific acceptance as separate fields. Classify evidence-backed failures as task/harness defect, infrastructure, agent decision/resource use, scientific negative, or unresolved. Preserve timeouts and missing outputs; never convert an incomplete run into a scientific failure or pass. Attribute failures only from logs and artifacts, and retain unresolved cases as unresolved.

## 6. Report and submit for curation

Report every scheduled run and denominator, including failures, resource use, exclusions, source/adapter/image hashes, evaluator version, and the evidence supporting each claim. Keep sensitive or rights-restricted raw assets outside Git; publish compact manifests, receipts, and rerun instructions. Submit through the target index's authorized review process. Only its owner/maintainer and the appropriate human domain reviewers can supply admission and scientific sign-off.

### AutoMat lessons carried into this SOP

- The 0005 code/paper MSE–RMSE conflict was kept on hold instead of silently converted into a different metric.
- The 24-hour run ended by wall-time timeout with near-limit memory and substantial I/O; it was retained as incomplete, not labeled OOM or scientific failure.
- First-fold checkpoint readability did not establish a full training-state restore, complete matrix, or evaluator parity.
- A public-source preview did not grant rights to gated data or other authors' papers.

These are case lessons, not universal thresholds or required experimental settings.
