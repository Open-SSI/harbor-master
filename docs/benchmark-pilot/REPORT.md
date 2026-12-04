# Materials and chemistry athlete pilot

**Snapshot:** 2026-12-02

**Protocol:** [`PROTOCOL.md`](PROTOCOL.md)

**Result registry:** [`pilot-results.json`](pilot-results.json)

**Runbook:** [`RUNBOOK.md`](RUNBOOK.md)

## Purpose and claim boundary

This is a one-trial-per-cell feasibility pilot for two derived Harbor workflow
tasks: CHIPS-FF Ge-169 and MLIP Arena Cu₂. The source benchmarks provide
scientific workflows and reference outputs, not native agent tasks. Each task
asks an agent to reproduce a fixed MACE calculation and pass an independent
verifier. A reward of 1 therefore means that the declared workflow contract
passed. It does not mean source-benchmark parity, a better interatomic
potential, or physical accuracy.

The positive source-workflow outputs remain the canonical Oracle. No-op and
malformed outputs remain negative controls. Athlete outputs are registered
under `role: athlete_trial`, including the Qwen 4B CHIPS-FF output that passed
and exactly matched the Oracle arrays. This preserves every result without
turning an evaluated athlete into its own reference.

## Frozen design

- Six planned cells: three exact model-agent configurations × two tasks.
- One terminal scored trial per valid cell; concurrency 1; no retries.
- Fixed task instructions, inputs, verifier, checkpoint and resource budget.
- Runner-only v2 image overlay. The non-Docker task files remained
  byte-identical; Harbor skipped install-time changes inside the tasks.
- Local Qwen context observed at 32,768 tokens for both models.
- No human baseline. No cross-task aggregate score. No size-only causal claim.

## Results

| Athlete configuration | CHIPS-FF Ge-169 | MLIP Arena Cu₂ |
|---|---|---|
| Qwen 3.5 4.7B Q4_K_M + qwen-coder 0.29.2 | **1.0 — pass.** 111.1 s; 160,972 input / 1,376 output tokens. Force MAE 0.0852831549 eV/Å; stress MAE 0.5577934199 GPa. All 36 force and 9 stress values equal the source Oracle arrays. | **0.0 — reject.** 860.5 s; 1,394,198 input / 13,981 output tokens. `metrics.json` was absent; the submitted `CuCu.extxyz` did not use a valid extxyz frame header. Verifier reported that the required output set was incomplete. No curve score was produced. |
| Qwen 3 8.2B Q4_K_M + qwen-coder 0.29.2 | **0.0 — reject.** 904.6 s; 361,421 input / 10,551 output tokens. Agent timed out; the required force archive was missing. | **0.0 — reject.** 1,204.6 s; 1,741,125 input / 16,688 output tokens. Agent timed out; the submission directory was missing. |
| GPT-6 Luna + Codex 0.163.0, low reasoning | **No valid score.** Three preserved infrastructure attempts ended before a model response: endpoint connection failure, empty API-key authentication, then a workspace-managed policy configuration error in auth.json mode. | **No valid score.** The single preserved attempt ended with the empty API-key authentication error before a model response. |

Among the four scored Qwen cells, one passed and three were rejected. The Luna
cells are not in that denominator: no valid task response was produced. One
Luna auth.json-mode attempt did reach the separate verifier, which rejected the
empty submission with reward 0; the run remains classified as infrastructure,
not an athlete result, because the workspace-managed policy bundle prevented
the model from acting.

### Later repaired Luna engineering cohorts

After the original six-cell pilot, two checksum-frozen Luna cohorts were run
on separate MLIP Arena task versions. V2 passed 2/3 trials, with one
geometry-grid/cell rejection; v3 passed 3/3 after clarifying per-frame
extended-XYZ serialization and recomputing metrics from the written file.
Both cohorts had zero runner exceptions and retries. Their full task
checksums and sanitized receipt/manifest hashes are in
[`luna-repaired-results.json`](luna-repaired-results.json), with the
interpretation boundary in [`REPAIRED_LUNA_PILOT.md`](REPAIRED_LUNA_PILOT.md).
These later runs do not alter the original pilot registry or its denominator.

Token cost was unavailable for all local runs. Qwen token counts are runner
reports and include cached-input counts. They are operational observations,
not a normalized cost comparison. Model generations differ between the Qwen
checkpoints, and the Luna arm uses a different runner, so this pilot does not
identify parameter-count or model-only effects.

## What this pilot tells us

1. **The workflow can pass end to end.** Qwen 3.5 4B ran the CHIPS-FF task and
   delivered the exact fixed-model values required by the independent verifier.
2. **Task difficulty is not yet qualified.** One run per cell is a
   feasibility check, not a frontier or worker difficulty study. The timeouts
   and incomplete MLIP submission are failure examples, not a stable success
   rate.
3. **Failure classes should stay visible.** Harbor distinguishes an agent
   timeout, malformed/incomplete artifacts, and infrastructure/authentication
   failures. The Luna attempts must not be treated as model failures.
4. **The two benchmark metrics cannot be pooled.** CHIPS reports force and
   stress MAE with different units. MLIP reports frame-level curve agreement
   and analyzer metrics. The common layer is task status, provenance, budget,
   verifier result and artifacts; scientific measurements remain task-native.
5. **No formal admission decision follows.** Rights, source-owner questions,
   independent difficulty qualification, human review, maintainers and
   index-owner acceptance remain open gates.

## Admission scorecard proposal

Use hard gates first. A task that fails provenance, rights/access, scientific
scope, executable contract, or independent-verifier requirements stays on
HOLD regardless of its other scores. For tasks that pass the gates, report a
dimensioned scorecard rather than a single weighted total:

| Dimension | Evidence to collect | Example indicator |
|---|---|---|
| Scientific coverage | Elements, structures, properties, scales and workflow families | Unique source families and predeclared coverage bins |
| Scientific validity | Source provenance, units, estimand, independent check and uncertainty | Recomputed quantities agree under frozen tolerances |
| Agentic depth | Required planning, coding, tool use, debugging and recovery | Human-reviewed task rubric; actions required by the contract |
| Difficulty and discrimination | Multiple frontier/worker athletes, task outcomes, repetitions and budgets | Valid-trial pass rates with denominators and uncertainty, stratified by family |
| Verifier reliability | Positive, no-op, malformed and adversarial controls | False-accept and false-reject counts on a held-out control suite |
| Generalization | Held-out structures, compositions, source/workflow families and calculator families | Held-out performance by predeclared group |
| Reproducibility | Clean reruns, environment/data hashes and output drift | Agreement across repeats and pinned environment rebuilds |
| Operational cost | Agent wall time, tokens, CPU/GPU hours, memory and verifier cost | Cost per valid trial and per accepted task, reported separately |
| Maintenance | Update cadence, source drift, dependency/security review and named owner | Time and intervention count for requalification |

Hard gates cannot be compensated by high scores in other dimensions. Any
overall ranking requires predeclared task-family strata, weights, missing-data
rules, confidence intervals and sensitivity analysis. Preserve native
scientific units and show per-family results next to any authorized summary.

## How to unify tasks without erasing their science

The proposed Harbor-Master contract envelope should standardize task ID and
version, source and data hashes, actor/runner, budget, inputs, outputs,
verification status, failure class, artifact manifest and provenance. Each
task then declares its own metric schema: quantity, unit, aggregation,
reference, tolerance and valid scope. The envelope enables common execution
and review; it must not force force MAE, stress MAE, energy-curve error and
classification F1 into one arbitrary scalar.

For generalization, split by scientific lineage rather than random rows alone:
hold out structures/compositions, chemical systems, source benchmark families,
workflow families and calculator/model families. Check duplicate and near-
duplicate structures, data overlap, model training exposure, benchmark
leaderboard leakage and task-instruction leakage. Use leave-one-source-family
out evaluation to test whether the *adaptation method* transfers to an unseen
benchmark. Preregister the groups, split rules, metrics and exclusions before
looking at final-holdout results.

## Roadmap and next steps

1. **Request formal Luna panel inclusion.** The approved Codex path now
   produced valid, checksum-frozen v2 and v3 MLIP Arena pilots. Ask the target
   index owner to decide whether Luna is a new arm or replaces an existing
   arm, and version the roster, trial budget, and pass threshold before any
   formal panel run. Keep the original infrastructure attempts and the v2/v3
   task checksums separate; do not pool them.
2. **Complete difficulty qualification.** Apply Harbor-Master's worker and
   frontier procedure to eligible tasks with multiple valid trials, frozen
   budgets and explicit infrastructure exclusions. Decide whether each task
   belongs in a diagnostic suite or a frontier challenge.
3. **Add a matched human baseline.** Freeze the information shown, tools,
   compute, wall-time budget, action trace and verifier path before collecting
   a human run.
4. **Expand coverage.** Add held-out compositions, additional structures,
   at least one more calculator family and a second workflow family only after
   scientific review and leakage controls are agreed.
5. **Publish contract v1 and conformance checks.** Standardize result and
   provenance fields while preserving native metrics and task-specific
   verification semantics.
6. **Request admission review.** Complete rights and maintenance review,
   difficulty evidence, human/scientific sign-offs, task-store requirements
   and index-owner acceptance. This pilot does not provide those approvals.

## Reproduction and evidence

The registered model identities and runner settings are in
[`MODEL_REGISTRY.json`](MODEL_REGISTRY.json). The six-cell table, task checksums,
job/trial IDs, tokens, verifier outcomes, artifact hashes and sanitized
infrastructure attempts are in [`pilot-results.json`](pilot-results.json).
Accepted and partial solver outputs are retained under `runs/`; raw Harbor
jobs and unfiltered agent traces remain in ignored `.work/benchmark-pilot/`
directories so credentials or transient runtime logs are not committed.

The six archived result receipts are generated by:

```bash
python3 docs/benchmark-pilot/build_pilot_results.py
```

The Oracle and negative-control registry remains separate at
[`oracle-registry.json`](oracle-registry.json). No source benchmark files or
task contracts were changed to accommodate an athlete.
