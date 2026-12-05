# Turning the CHIPS-FF MLearn pipeline into a verifiable agent benchmark

**Status:** design proposal. It does not claim native CHIPS-FF agent tasks or
authorize curation. The existing Ge-169 task is a one-record execution and
verifier smoke test.

## Start from the workflow contract

CHIPS-FF supplies scientific data, model workflows, and reference metrics; it
does not supply agent prompts, agent submissions, or an agent-scored evaluator.
Its MLearn pipeline can serve as an expert-derived workflow specification and
reference implementation. Unless an expert-run action trace is captured and
reviewed, describe it as a workflow specification/reference run rather than a
human expert trajectory.

The derived benchmark should measure whether an agent can execute the declared
force/stress workflow and produce auditable outputs. With a fixed checkpoint,
that is workflow execution and output correctness; it is not a comparison of
MLIP quality, model discovery, or the full CHIPS-FF benchmark.

## Proposed task and evidence design

1. **Freeze provenance.** Pin the CHIPS-FF source commit, MLearn v2 archive and
   hash, exact row IDs, model/checkpoint and license notices, runtime, hardware,
   units, and any compatibility patch. Keep data, source-code, and checkpoint
   rights as separate review items.
2. **Capture the reference workflow.** Record the pipeline stages, commands,
   configuration, inputs, outputs, and timing from a clean reference run. Keep
   the trace as provenance and a debugging aid; do not expose hidden labels or
   expected predictions to the agent.
3. **Define the agent contract.** Give the agent the frozen input structures
   and a documented execution interface. Require a versioned result manifest
   plus force/stress prediction artifacts keyed by stable sample ID. Specify
   shapes, ordering, units, finite-value rules, and failure behavior.
4. **Verify independently.** Use a separate verifier environment with the
   frozen reference data. Check exact roster coverage, duplicate/missing IDs,
   tensor shape, ordering, units, and finite values. Recompute per-record and
   aggregate force/stress errors from submitted arrays; never trust an agent's
   reported metrics. Keep the reference and labels out of the solver image and
   disable solver network access.
5. **Preserve source metrics.** Report force and stress metrics separately in
   their native units, with the exact source aggregation, element grouping,
   repeated-ID treatment, and tolerances frozen before scoring. Add a common
   Harbor reward only for the declared artifact contract; do not collapse
   unlike scientific metrics into an undocumented scalar.
6. **Make timing reproducible.** Measure end-to-end agent wall time with the
   Harbor runner's clock. Separately record setup, inference, serialization,
   and verifier time when available. Freeze hardware, concurrency, warm/cold
   cache policy, and whether data/model preparation is inside the budget.
7. **Exercise verifier controls.** Retain a known-answer Oracle and add no-op,
   malformed archive, missing/duplicate sample, wrong-unit, non-finite, and
   perturbed-output controls. Report false accepts/rejections separately from
   agent outcomes.

## Recommended rollout

- Keep the existing one-record Ge-169 task as a contract and end-to-end smoke
  test only.
- For development, use a preregistered, element/structure-stratified subset
  with immutable row IDs and a held-out portion for final scoring. The subset
  must be labeled as a subset, not as the CHIPS-FF MLearn benchmark.
- Prefer the complete 1,730-record MLearn v2 roster for a formal derived track
  if rights, runtime, and independent review permit it. Freeze the complete
  roster and source metric aggregation before the formal run. If the full
  roster is not feasible, publish the exact subset rule and limit claims to
  that subset.
- Keep `curation_eligible=false` until the domain reviewer accepts the changed
  workflow estimand, the rights reviewer approves the exact code/data/model
  use, and a task version with matching verifier evidence is frozen.

## Decisions still needed

1. Full 1,730-record formal roster, or a specified and explicitly labeled
   subset if full execution is not feasible.
2. Exact force/stress aggregation, element grouping, repeated-ID handling,
   tolerance, and timing boundary from the pinned CHIPS-FF/Mlearn workflow.
3. Dated domain and rights decisions for the derived task and target-index use.
4. License for newly authored adapter, task, solver, and verifier code.

Automated validation of the current single-record task is agent-assisted
evidence only; it is not scientific, legal, or human expert sign-off.
