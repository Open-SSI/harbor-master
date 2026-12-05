# Harbor materials demo: evidence and story contract

Prepared 2026-12-02, America/Los_Angeles. Read-only review of committed local evidence; no scientific jobs were rerun. All review here is agent-assisted, not human scientific sign-off.

## The owner's story

**Vision:** make computational materials and chemistry tasks runnable, verifiable and comparable under an explicit contract. Harbor-Master curates agent tasks; Harbor executes a packaged task. A scientific model benchmark cannot automatically become an agent benchmark.

**Steps:** source-fit audit → declare task and estimand → freeze inputs/model/environment → expose solver interface → transfer artifacts → independently verify → classify failures → qualify difficulty → obtain human verdict → maintain a versioned index.

**News:** two source-grounded derived workflows now pass positive and negative integration controls. AutoMat adds selected real-agent feasibility and a concrete example of why metrics and long-running lifecycle qualification matter. None establishes broad agent generalization or formal index acceptance.

Yi's contribution can be framed as domain ownership of the task/metric contract, adapter qualification, reproducible evidence and a domain-aware intake rubric. Do not attribute source-author clarification, Paula Clancy's scientific review or index-owner approval to Yi.

## Source truth: before and after

| Source | Before | Delivered Harbor addition | Claim boundary |
|---|---|---|---|
| CHIPS-FF | MLIP material-property workflows; 0 native agent tasks | 1 derived Ge-169 force/stress task, schema 1.4, offline solver, separate verifier | One structure, one fixed model; not 104-material paper parity |
| MLIP Arena | MLIP calculators, Prefect scientific workflows, source analyzer; 0 native agent tasks | 1 derived Cu₂ curve task, schema 1.4, offline solver, separate verifier | One element pair, one fixed model; no DFT comparison or leaderboard reproduction |
| AutoMat | Original gated scientific tasks with holistic LLM judging | Selected numerical reproduction tasks, real single-agent attempts and replay; separately named anonymous public-source preview | Preview changes access/information conditions; original gate and LLM judge not silently removed |

Sources: `docs/chipsff/REPORT.md`, `docs/mlip-arena/REPORT.md`, `docs/automat/CURRENT_STATE.md`, `docs/automat/phase2/RESULTS.md`.

## Define the athlete before displaying a score

For this demo, **athlete = agent model + harness/version + prompt + allowed tools + resource/time budget**. It acts inside a task environment and emits files. MACE is the fixed scientific calculator available within these tasks, not the competing agent. Oracle executes the reference solution and is a positive control; nop and malformed submissions are negative controls. A human can follow the same solver-visible contract in a manual environment, but no native `harbor --agent human` implementation or completed human trial was identified here.

Two separate score layers must remain visible:

1. **Workflow reward:** did the submission reproduce the declared fixed calculation and output schema? Current tasks award binary 0/1.
2. **Scientific measurements:** force/stress MAE or curve metrics. These describe the selected MLIP output. Reward 1 does not mean MAE zero, good physics or general intelligence.

No aggregate CHIPS-FF/MLIP Arena agent pass rate is supported by the retained oracle controls. AutoMat's selected successful Codex attempts are feasibility demonstrations, not a representative success-rate study.

## CHIPS-FF exact scoring and result

Task: `tasks/chipsff/mlearn-ge169-mace/`.

- Input: one 12-atom Ge-169 MLearn v2 record, DFT forces/stress visible to solver, fixed MACE-MP-0 medium checkpoint.
- In-container action provided by instructions: `python /app/workflow/run_mlearn.py`.
- Outputs in `/app/artifacts/`: force CSV ZIP, stress CSV ZIP, `mlearn_mace_job_info.json`.
- Force metric: MAE over **36** Cartesian force components, eV/Å.
- Stress metric: MAE over **9** row-major tensor entries, GPa. Symmetry gives six unique terms but off-diagonals count twice in the source metric. Input kbar is multiplied by 0.1.
- Separate verifier checks exact ZIP members, one-row schema/ID, reference targets, finite vectors, pinned predictions and recomputed MAEs. Solver-provided pickle is not loaded.
- Force prediction tolerance: `abs(got-want) <= 1e-5 + 1e-5*abs(want)` eV/Å. Stress absolute tolerance `1e-4` GPa; metric absolute tolerance `1e-7`.
- Accepted Oracle: reward **1**, force MAE **0.0852831549 eV/Å**, stress MAE **0.5577934199111112 GPa**.
- No-op: reward **0**, missing force archive. Malformed: reward **0**, invalid ZIP, no runner exception.

Do not substitute pinned reference MAEs (0.0852831809 and 0.5577934839333333) for the actual accepted Oracle MAEs; small numerical differences are within contract tolerances.

Resources: 2 CPU, 8192 MB memory, 20480 MB storage, no GPU, no runtime network; agent timeout 900 s, verifier 300 s, build 1800 s. Source shape repair explicitly accepts 3×3 or Voigt-6 stress; this is a disclosed compatibility patch.

Primary sources: `tasks/chipsff/mlearn-ge169-mace/instruction.md`, `task.toml`, `tests/verify_submission.py`, `tests/reference_predictions.json`; `docs/chipsff/derived_workflow/evidence/harbor_oracle/verifier-evaluation.json`; `docs/chipsff/REPORT.md`.

## MLIP Arena exact scoring and result

Task: `tasks/mlip-arena/homonuclear-cu2-mace-mp/`.

- Input: Cu₂, fixed MACE-MP(M), **618** distance points from **1.188 to 7.378 Å**, fixed nonperiodic cell `[36.89,36.891,36.892] Å`, CPU float32.
- Solver reads `/app/agent_view/curve-spec.json`, constructs each structure, evaluates ASE/MACE energies and forces, implements pinned source analyzer conventions.
- Outputs: `/app/output/CuCu.extxyz` and `/app/output/metrics.json`.
- Separate verifier independently recomputes the fixed-model curve. It checks all frames, Cu species, PBC/cell/positions, energy, force and **16 metric fields = 13 numeric + 3 identity fields**.
- Tolerances: geometry **2e-6 Å**, energy **1e-4 eV**, force **2e-4 eV/Å**. Numeric submitted metrics are checked against metrics recomputed from the submitted curve with `max(1e-6, 1e-6*abs(expected))`; identity/integer values match exactly.
- Oracle: reward **1**, zero trial exceptions, **618/618** frames; max geometry error **9.9837933476e-9 Å**, energy error **0 eV**, force error **4.9977111338e-9 eV/Å**.
- No-op: reward **0**, missing submission directory. Malformed: reward **0**, 1 frame instead of 618. Both zero trial exceptions.
- Scientific output: sampled minimum **−3.1296878 eV at 2.24140356 Å**; conservation deviation **0.00357726731** under source formula, no DFT, no uncertainty or replicates.

Resources: 2 CPU, 4096 MB memory/storage, no GPU/network; agent timeout 1200 s, verifier 300 s. Torch compatibility shim is limited to the official pinned model and installed e3nn constants, never solver-created pickle.

Primary sources: task `instruction.md`, `task.toml`, `tests/verify.py`; `docs/mlip-arena/derived-cu2/validation-receipt.json`, `reference-run/verification.json`, `docs/mlip-arena/REPORT.md`.

## Real E2E path and command accuracy

The retained runs used Harbor 0.26.0, Docker/Colima. No Docker/scientific work was executed for this review. Existing receipts are the demo's measured evidence; a browser replay must say **recorded evidence replay** rather than live experiment.

```bash
# Positive integration control, equivalent invocation on the tracked task
uv run harbor run -p tasks/chipsff/mlearn-ge169-mace -a oracle -n 1
uv run harbor run -p tasks/mlip-arena/homonuclear-cu2-mace-mp -a oracle -n 1
# Negative control
uv run harbor run -p tasks/mlip-arena/homonuclear-cu2-mace-mp -a nop -n 1
```

Exact recorded MLIP invocation in `validation-receipt.json` used a generated folder:

```bash
DOCKER_CONFIG=.work/mlip-arena-docker-config \
DOCKER_HOST=unix://<Colima-profile-socket> \
uv run harbor run \
  -p .work/generated-mlip-tasks/mlip-arena-homonuclear-cu2-mace-mp \
  -a oracle -o .work/mlip-arena-harbor-jobs \
  --job-name mlip-arena-cu2-oracle-v3 --yes -n 1
```

Local `.venv/bin/harbor run --help` inspected during this review confirms `-a codex`, `-m MODEL`, `-p TASK`, `-n CONCURRENCY`, `-k N_ATTEMPTS`. **`-n 1` is concurrency, not attempt count.** Proposed real-athlete template (not executed for these two tasks):

```bash
uv run harbor run -p tasks/mlip-arena/homonuclear-cu2-mace-mp \
  -a codex -m MODEL_ID -n 1 -k 1
```

A real Codex run needs configured authentication and a qualified model/harness/network policy. The no-network scientific runtime does not demonstrate external agent-provider connectivity. Do not show the template as an already successful trial.

Interactive case design: choose task → inspect immutable inputs/resources → choose oracle / no-op / malformed recorded case → reveal solver action → show artifact handoff into separate verifier → step through schema/numeric/metric checks → reveal reward plus scientific metrics → inspect evidence link and claim boundary. Optional human/agent switch changes explanatory responsibilities, not the recorded result or an invented trace.

## AutoMat: current terminal truth supersedes an old running snapshot

`docs/automat/CURRENT_STATE.md` retains historical 2026-11-30 RUNNING text. **Use `docs/automat/phase4/README.md` and `phase4/terminal-outcome.json` for the terminal result.**

- Selected 0009 Class-1 F1: **0.7167854828 → 0.72**.
- Selected 0053 Gaussian/WERCS R²: **0.9870420759 / 0.9507638990**, 48,406 rows.
- Selected 0069 complete phase-set accuracy: **4,468/4,933 = 0.9057368741**.
- Each selected family has actual Oracle/no-op, one fixed successful Codex attempt and isolated replay. Replaying the same code is not another autonomous attempt.
- Original 0009 judge panel: **5,5,1,timeout**; hardened panel **5,4,1,5**. These are different judge conditions, not a single pooled accuracy sample.
- 0005 source job **2392017 TIMEOUT at 24h**, 8,745/15,000 visible epoch lines (**58.3% of schedule records**, not scientific completion), five complete folds plus fold 6 epochs 0–1244. Full matrix absent.
- Peak RSS **8,386,412 KiB** vs 8,388,608 KiB request; **no recorded OOM**. High I/O and observability gaps are observed; no single bottleneck is proven.
- Original RMSE claim **HOLD**: code reports MSE and train-mode final minibatch, not full-training eval-mode RMSE.
- Terminal validator completed. Full checkpoint audit unavailable; later partial audit verified first-fold epochs 0 and 1499 readability only. No trajectory recovery or author/independent full parity.
- Curation still blocked by rights/release, signed membership, provider/store access, scientific/difficulty selection and human verdict.

## Proposed intake rubric: gates first, quality profile second

Label the following as **owner proposal**, not implemented scoring policy. Do not average a failed critical gate into a passing quality score.

Hard gates: source/access/rights; valid agentic task; declared physical quantity/units/aggregation; trusted independent verifier; immutable inputs; oracle/control qualification; bounded resources; leakage/tamper review; reviewed release/maintainer; authorized human verdict.

After gates, report a profile: scientific coverage (families/elements/properties), agentic depth (reason/plan/code/execute/recover), verifier sensitivity and false acceptance under known negatives, reliability across seeds/reruns, runtime/cost, task diversity and held-out transfer. Keep binary success separate from scientific error and infrastructure failure. Unknown or censored opportunities are not fabricated scientific failures.

## Proposed unification and generalization plan

Unify the **envelope**, preserve the **estimand**: task ID/version, source pins, actor, input/output schema, resource budget, verifier version, success rule, raw scientific metrics with units, status/failure class, provenance and claim scope. Do not average eV/Å, GPa, R² and F1 into a universal raw score.

Pilot comparison should use valid-run success rates within task families, with denominators, uncertainty, budget and failure categories. A one-run-per-cell feasibility pilot is now available, but it is not a reliability estimate or inferential comparison. Any macro-average needs preregistered family weights and explicit missing-task handling.

Generalization requires frozen held-out material systems, properties/workflows, source benchmark families and model/harness combinations. Split by scientific lineage to reduce near-duplicate leakage. Separate task execution generalization from the underlying MLIP's physical extrapolation. Current two MACE tasks cover neither broadly.

## Roadmap and definition of done (proposal)

| Phase | Deliverable | Exit criterion |
|---|---|---|
| Now: evidence demo | Two source-grounded interactive replay cases, AutoMat lessons and a four-cell Qwen pilot | Claims trace to receipts; live/proposed/measured states visible |
| Next: contract v1 | Shared envelope, failure taxonomy, intake gate checklist, adapter conformance suite | Both derived tasks retain native scientific semantics under one envelope |
| Next: athlete qualification | Complete approved Luna cells; freeze a matched human protocol; run repeated worker/frontier trials | Reproducible traces, qualified opportunities, explicit denominators and no success-rate inference from one trial |
| Then: eval coverage | Additional elements, structures, properties and a second calculator/model family | Predeclared family splits; leakage review; independent scientific review |
| Then: held-out study | Multiple agents/seeds/budgets; source-family holdout | Preregistered analysis, intervals, cost/failure reporting and audited frozen test set |
| Admission and maintenance | Rights/release decisions, membership/store credentials, difficulty curation, human verdict | Owner-signed intake and versioned evidence; drift/requalification plan |

Discussion decisions: workflow reproduction versus open-ended scientific problem solving; acceptable verification cost; treatment of long computations and censored trials; which physical claims require expert review; family weighting; and whether these bounded tasks are introductory diagnostics rather than hard frontier-index candidates.

## Do not claim

- Native CHIPS-FF/MLIP Arena agent benchmark parity or curation eligibility.
- Oracle reward 1 as agent performance, scientific accuracy or broad generalization.
- Source-paper charts as newly executed Harbor results.
- AutoMat long run completed, OOM proven or full author parity failed.
- Human domain/index/legal/source-author sign-off supplied by agent-assisted checks.
- The dated PR snapshot below should not be reused as a live status badge.

## Independent deck claim review, 2026-12-02

Reviewed `slides/harbor-materials-demo/slides.md` and `ContractCompare.vue`, `BenchmarkPipeline.vue`, `ScoreExplorer.vue`, `CoverageExplorer.vue` against the source evidence above. Scientific figures were referenced unchanged; rendering and browser verification are the primary agent's separate responsibility.

- Confirmed actual CHIPS Oracle MAEs, 36/9 component counts, 3×3 stress weighting, force/stress/metric tolerances and binary workflow reward semantics.
- Confirmed MLIP 618-frame result, 16-field composition, sampled minimum and position, geometry/energy/force tolerances, source metric comparison and no-DFT boundary.
- Confirmed AutoMat selected numerical results and phase4 terminal TIMEOUT/HOLD status. No full parity failure or OOM was inferred.
- Confirmed `-n` concurrency and `-k` attempts; `harbor lint TASK_DIR` positional syntax was also checked through local `--help` without running scientific work.
- Confirmed athlete versus fixed calculator distinction, proposed human protocol, proposed common envelope and preservation of native metric units. This review predates the pilot section below.
- Requested refinement: `CoverageExplorer` should keep recorded single-case controls outside axis-specific future cells. Initially placing them in the first column under every axis could imply a measured small-budget/input-shape condition without corresponding evidence.
- Recommended wording refinement: replace “recorded Oracle trajectory” in the pipeline explanatory terminal with “process explanation based on recorded Oracle evidence”; the stage commands and summaries are instructional reconstructions, not a verbatim native trace.

This is agent-assisted claim review, not independent human domain acceptance or formal index approval.

## Qwen feasibility pilot update, 2026-12-02

The primary agent ran four scored cells: Qwen 3.5 4B and Qwen 3 8B on each derived task. One Qwen 3.5 4B CHIPS-FF trial passed and exactly matched the Oracle force/stress arrays. The other three Qwen trials received verifier reward 0 after incomplete output or timeout. GPT-6 Luna produced no valid task response: API-key mode resolved an empty key and auth.json mode could not load workspace-managed policies. The Luna cells are recorded as infrastructure blocks and excluded from the athlete denominator. No human baseline was measured.

Details, task checksums, run receipts, tokens, verifier states, artifact hashes and failed Luna attempts are documented in docs/benchmark-pilot/REPORT.md and docs/benchmark-pilot/pilot-results.json. This remains descriptive feasibility evidence, not a task difficulty qualification or source leaderboard result.

## Pull request migration and snapshots, 2026-12-02

The original [Open-SSI PR #1](https://github.com/Open-SSI/harbor-master/pull/1) from `yicao-tri` was closed after migration. It had no reviews or comments. The replacement [Open-SSI PR #2](https://github.com/Open-SSI/harbor-master/pull/2) is from `yicao-elina`, open and mergeable at the last remote check, with head `codex/benchmark-adaptations-pr` at `f518acc7290c894a4a0be6dddad2562494b4b3d0`; it had no reported checks.

The old [yicao-tri pilot PR #1](https://github.com/yicao-tri/harbor-master/pull/1) was also closed because it had no reviews or comments. The replacement stacked pilot PR is [yicao-elina/harbor-master#1](https://github.com/yicao-elina/harbor-master/pull/1), open and mergeable at the last remote check, with head `codex/benchmark-athlete-pilot` and base `codex/benchmark-adaptations-pr` at `f518acc7290c894a4a0be6dddad2562494b4b3d0`; it had no reported checks. These dated snapshots do not replace the live PR views.
