# Derived workflow task recipe: MLIP Arena diatomic curve

This benchmark-specific recipe applies when adapting a scientific MLIP suite
whose scored entity is a model, while Harbor-Master needs an agent-authored
submission.

1. **Keep the source and derived targets distinct.** The pinned MLIP Arena
   revision contains no native agent task setting. Record `native_agent_task_count
   = 0` and never describe an added Harbor task as upstream parity.
2. **Choose a released operation with a source evaluator.** Here the operation
   is `homonuclear_diatomic`; its paired source analyzer computes per-curve
   diagnostics. Pin both code revision and the exact calculator checkpoint.
3. **Name the estimand change in the task contract.** This variant grades one
   reproducible Cu₂ curve from one MACE-MP(M) checkpoint. It does not rank model
   families or measure error against DFT.
4. **Translate only the bounded workflow unit.** Freeze the source distance
   range, grid construction, atom order, cell, PBC, dtype, calculator settings,
   output filenames and units, and all 16 source metric fields (13 numeric
   plus `name`, `method`, and `npoints`). Preserve the checkpoint
   license and checksum separately from the code license.
5. **Keep the reference independent of the submission.** The solver gets the
   pinned calculation environment and task inputs; a separate Harbor verifier
   recomputes all 618 frames from the pinned model, compares geometry, energy,
   forces, and recomputes source metrics from the submitted trajectory.
6. **Run both positive and negative controls.** A source-reference solver must
   receive reward 1; no-op and malformed-output submissions must receive 0 with
   explicit verifier reasons. Treat an artifact-transfer or schema failure as
   integration friction, not a scientific result.
7. **Report the supported boundary.** An oracle pass proves this task package's
   schema and grader path. It does not establish original MLIP Arena parity,
   full leaderboard reproduction, physical validity, production readiness, or
   Harbor curation acceptance.

For the concrete, versioned instance, see `benchmark-contract.json`,
`validation-receipt.json`, `reference-run/`, and `REPORT.md`.
