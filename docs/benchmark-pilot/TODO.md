# Athlete-pilot checklist and continuation plan

This checklist separates **completed evidence**, **blocked work**, and
**post-pilot research**. A blocked infrastructure cell is not an athlete score.

## A. Freeze sources, contracts and reference evidence

- [x] Preserve both derived Harbor task contracts and independent verifiers.
- [x] Confirm both source benchmarks have zero native agent tasks; keep the
  derived-task claim boundary visible in reports and slides.
- [x] Index the positive source Oracle, no-op control and malformed-output
  control for each task, including file hashes and byte counts.
- [x] Retain CHIPS-FF's 36-force / 9-stress reference output and the MLIP
  Arena 618-frame reference curve plus source analyzer metrics.
- [x] Confirm positive and negative controls are distinct from athlete trials.
- [x] Record earlier artifact-transfer, runner-install and CLI-overlay failures
  as infrastructure history, outside the athlete denominator.
- [x] Build and hash runner-only overlay v2. All non-Docker task files remain
  byte-identical to the two source task trees.
- [x] Verify the Qwen and Codex CLIs are present in the runner image and Harbor
  skips runtime install for task containers.

## B. Register and freeze exact athlete configurations

- [x] Register local `qwen3.5:4b` by digest, Q4_K_M quantization, generation,
  model size, host runtime and Harbor runner.
- [x] Register local `qwen3:8b` by digest, Q4_K_M quantization, generation,
  model size, host runtime and Harbor runner.
- [x] Record 32,768-token effective Ollama context for each model, separately
  from the model-card context maximum.
- [x] Register the intended GPT-6 Luna + Codex 0.163.0 configuration, low
  reasoning, web search disabled and private-auth handling.
- [x] Freeze the six-cell descriptive design: one scored attempt per valid
  actor/task cell, concurrency 1 and no retries.
- [x] Preserve task contracts, data, fixed MACE checkpoints, verifiers,
  resource limits and agent timeouts across scored cells.
- [x] Start the existing `automat` Colima profile and confirm Docker/Compose,
  model endpoint reachability and Qwen's offline-task network policy.

## C. Execute the six actor × task cells

### Qwen 3.5 4.7B + qwen-coder 0.29.2

- [x] CHIPS-FF Ge-169: reward 1.0, verifier pass, three required files.
- [x] MLIP Arena Cu₂: reward 0.0, incomplete/invalid submission; one malformed
  `CuCu.extxyz`, no `metrics.json`.

### Qwen 3 8.2B + qwen-coder 0.29.2

- [x] CHIPS-FF Ge-169: reward 0.0, agent timeout, required force archive absent.
- [x] MLIP Arena Cu₂: reward 0.0, agent timeout, submission directory absent.

### GPT-6 Luna + Codex 0.163.0

- [blocked] CHIPS-FF Ge-169: endpoint connection and empty-key attempts were
  followed by an auth.json attempt that failed to load workspace-managed
  policies. No policy bypass was attempted; no valid task response exists.
- [blocked] MLIP Arena Cu₂: the only attempt failed authentication before a
  model response. No valid task response exists.
- [x] Preserve all four Luna infrastructure attempts, their job/trial IDs,
  sanitized failure classes and SHA256 evidence. Exclude them from athlete
  denominators even when the empty submission reached a verifier.

## D. Analyze and package the pilot

- [x] Create a six-cell result registry with actor/task IDs, runner and model
  digests, task/overlay checksums, Harbor job/trial IDs, run times, tokens,
  rewards, verifier outcomes, exception types and artifact hashes.
- [x] Retain all submitted and partial solver artifacts under `runs/` and
  generate sanitized per-cell receipts. Raw jobs stay in ignored `.work/`.
- [x] Compare Qwen 3.5 4B's accepted CHIPS force/stress arrays with the source
  Oracle: 36/36 and 9/9 values equal; both MAEs match.
- [x] Classify the three Qwen reward-0 outcomes: incomplete/API execution,
  CHIPS timeout and MLIP timeout. No scientific score is reported for missing
  or malformed output.
- [x] Separate force MAE, stress MAE and curve verifier outcomes. Do not
  compute one cross-benchmark scalar.
- [x] Report one pass among four valid Qwen cells as descriptive feasibility
  evidence only. Do not infer a size effect: the Qwen models are different
  generations, and the pilot has one run per cell.
- [x] Keep Luna infrastructure outcomes and the absence of a human baseline
  explicit.
- [x] Propose hard admission gates and a dimensioned coverage / validity /
  difficulty / verifier / generalization / reproducibility / cost / maintenance
  scorecard in `REPORT.md`.
- [x] Define task-family holdouts and leakage checks for future generalization
  evaluation.

## E. Update the English Slidev deck and stack the PR

- [x] Update the JHU-style interactive deck with measured outcomes, per-cell
  runtime/token/output completeness, claim boundaries and Luna's infrastructure
  block; do not edit the archived Chinese version.
- [x] Rebuild the English PDF and web bundle; visually inspect the result at
  presentation size and check the JHU masthead/components remain consistent.
- [x] Confirm the Oracle registry still hashes cleanly and the athlete receipts
  remain separate.
- [x] Commit the report, registries, artifacts and slide changes on
  `codex/benchmark-athlete-pilot` based on adaptation commit `f518acc`.
- [x] Use `gh-rsi` and verify GitHub identity as `yicao-elina`; push both
  adaptation and pilot branches, open replacement and stacked PRs, and close
  the superseded yicao-tri PRs with no reviews or comments.

## F. Follow-up after the pilot

- [ ] Ask the authorized Codex/workspace administrator for a supported managed
  policy bundle and athlete authentication path; do not suppress or bypass the
  workspace policy error.
- [ ] Once approved, run one GPT-6 Luna task cell per benchmark with the frozen
  contract and record any setup failures separately.
- [ ] Run Harbor-Master worker/frontier difficulty qualification with multiple
  valid trials and predeclared denominators and budgets.
- [ ] Define and execute a matched human baseline under the same visible
  information, allowed tools, time/compute budget and verifier.
- [ ] Extend coverage to new structures/compositions, another calculator and
  another workflow family, using predeclared scientific-lineage holdouts.
- [ ] Publish contract v1 and task-specific conformance checks for provenance,
  units, output schema, verifier semantics, failure classes and receipts.
- [ ] Request source-rights, scientific, difficulty, maintenance and
  index-owner review before proposing formal admission.
