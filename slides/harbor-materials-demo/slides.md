---
theme: default
title: Harbor for Materials & Chemistry
author: Yi Cao
info: false
aspectRatio: 16/9
canvasWidth: 1280
colorSchema: light
transition: fade
fonts:
  provider: none
  sans: Helvetica Neue
monaco: false
twoslash: false
record: false
presenter: true
drawings:
  enabled: false
layout: default
section: Vision
---

<HarborCover />

<!--
Opening, 30 seconds: Put an agent in a materials computation environment. What must it do, and who decides whether it did the work correctly? Two delivered adaptations make this concrete, followed by my proposed domain-owner contribution.
This is an interactive explanation of recorded evidence. The browser does not launch scientific computation. The cover artwork is schematic.
Sources: docs/chipsff/REPORT.md; docs/mlip-arena/REPORT.md; README.md.
-->

---
section: Vision
source: Harbor-Master README / adaptation reports
---

<div class="kicker">The owner's question</div>

# What makes a materials task a trustworthy agent eval?

<p class="lede">My goal: define scientific task boundaries so benchmarks can share infrastructure for execution, review, and maintenance.</p>

<div class="owner-equation">
  <div><span>Scientific meaning</span><strong>What to measure</strong><p>Quantities, units, data scope<br>and supported conclusions</p></div>
  <i>+</i>
  <div><span>Executable contract</span><strong>How to deliver</strong><p>Inputs, tools, files, budgets<br>and an independent verifier</p></div>
  <i>+</i>
  <div><span>Evaluation evidence</span><strong>Why to admit it</strong><p>Controls, real agent trials<br>and domain / owner review</p></div>
</div>
<div class="callout">Yi's contribution: domain task contracts, adaptation methods, and evidence standards that carry over to the next benchmark.</div>

<!--
The contribution extends beyond two adapters: the next benchmark should reuse the admission and qualification process. This is my intended domain-owner scope, not a claim of formal index-owner appointment.
Discussion prompt: Are we testing reliable workflow execution or open-ended scientific reasoning? The answer changes difficulty and admission criteria.
Sources: README.md, How curation works; docs/benchmark-adaptation-sop.md.
-->

---
section: Vision
---

<div class="kicker">Vision / Steps / News</div>

# Two cases explain the path from source to evaluation

<div class="agenda-list">
  <router-link to="/4"><b>01</b><div><strong>Vision</strong><span>What should be shared, and what stays scientific?</span></div><small>Tasks and responsibilities</small></router-link>
  <router-link to="/5"><b>02</b><div><strong>Steps</strong><span>How does an athlete enter, submit, and receive a score?</span></div><small>Interactive cases</small></router-link>
  <router-link to="/14"><b>03</b><div><strong>News & roadmap</strong><span>What does the evidence support, and what comes next?</span></div><small>Results and decisions</small></router-link>
</div>
<p class="mini" style="margin-top:24px">20–25 minute demo. Click blue controls, use arrow keys to navigate, and press P for presenter view.</p>

<!--
Establish the contract with small cases before discussing generalization. The audience does not need to know Harbor commands in advance.
Short route: 1, 2, 5, 8, 11, 14, 19, 21, 23. Technical detail is in the appendix.
-->

---
section: Vision
source: Harbor-Master README / docs/benchmark-adaptation-sop.md
---

<div class="kicker">Two connected pipelines</div>

# Harbor runs tasks; Harbor-Master curates the index

<div class="two-col" style="margin-top:22px">
  <div class="panel">
    <div class="section-label">Harbor-Master / curation</div>
    <h2>Qualify a source as agent tasks</h2>
    <div class="stage-stack"><span>Check source fit, rights, and access</span><span>Qualify the adapter, contract, and verifier</span><span>Test agent difficulty and attribute failures</span><span>Record a human verdict in a versioned index</span></div>
  </div>
  <div class="dark-panel">
    <div class="section-label">Harbor / execution</div>
    <h2>Run one athlete on one task</h2>
    <div class="stage-stack"><span>Create a frozen environment and visible inputs</span><span>Let the agent use tools and produce files</span><span>Transfer files to a separate verifier</span><span>Record reward, raw metrics, and run status</span></div>
  </div>
</div>
<p class="mini" style="margin-top:17px">Both adaptations have recorded execution controls. Formal admission still requires scientific, difficulty, and human review.</p>

<!--
A successful harbor run is distinct from a final hm curate acceptance. Scientific tasks also need a defined estimand, access conditions, independent verification, and appropriate difficulty.
Sources: README.md, How curation works and An index; docs/chipsff/REPORT.md, Review boundary; docs/mlip-arena/REPORT.md, Acceptance boundary.
-->

---
section: Steps
source: CHIPS-FF / MLIP Arena adaptation reports
---

<div class="kicker">Before / after / interactive</div>

# Adding an agent contract changes what is measured

<p class="lede">Choose a source to compare its scientific workflow with the delivered derived task.</p>

<ContractCompare />

<!--
Start with CHIPS-FF: the original benchmark evaluates MLIP models. Switch to MLIP Arena. Both pinned sources have zero native agent tasks; each delivered addition is explicitly a derived workflow.
Neither is a native agent benchmark conversion or full leaderboard reproduction. Source workflow callables, paper perspectives, and agent-task counts are different rosters.
Sources: docs/chipsff/REPORT.md; docs/mlip-arena/REPORT.md.
-->

---
section: Steps
source: task.toml / instruction.md / separate verifier implementations
---

<div class="kicker">A reusable task contract</div>

# Every task must answer the same six questions

<div class="contract-grid">
<div><b>01</b><h2>Goal</h2><p>What is the objective?<br>Fixed reproduction or open search</p></div>
<div><b>02</b><h2>Inputs</h2><p>Which structures, data, models?<br>Versions, hashes, visibility</p></div>
<div><b>03</b><h2>Environment</h2><p>Which tools and resources?<br>CPU, memory, network, time</p></div>
<div><b>04</b><h2>Submission</h2><p>Which files must be delivered?<br>Paths, formats, precision</p></div>
<div><b>05</b><h2>Verifier</h2><p>How is correctness checked?<br>Trusted reference, tolerances</p></div>
<div><b>06</b><h2>Claim scope</h2><p>What can the result establish?<br>Records, species, eval level</p></div>
</div>

<!--
A shared interface does not erase scientific definitions. Schemas can match while quantities, units, and independent validation methods remain explicit.
CHIPS uses /app/artifacts; MLIP uses /app/output. Both declare task-level artifact transfer.
Sources: tasks/chipsff/mlearn-ge169-mace/task.toml and instruction.md; corresponding files under tasks/mlip-arena/homonuclear-cu2-mace-mp/.
-->

---
section: Steps
source: Harbor task instructions / local Harbor CLI help
---

<div class="kicker">Who is the athlete?</div>

# The agent is the athlete; MACE is a fixed calculator

<TrackTabs />

<!--
Switch roles to explain the tested agent, reference Oracle, proposed human operator, and trusted evaluator. The reusable role interaction is adapted from the JHU reference deck.
Freeze the scientific calculator, checkpoint, and inputs when changing agents; otherwise scientific model differences and agent execution differences become confounded.
The two derived tasks currently have positive and negative controls, not competitive agent scores. Oracle reward 1 is not a Codex success rate. The human protocol is proposed and has no executed baseline here.
Sources: task instructions and reference solutions; docs/presentations/harbor-materials-demo/EVIDENCE.md, runner review.
-->

---
section: Steps
source: Task instructions / recorded Harbor receipts
---

<div class="kicker">End-to-end case / interactive replay</div>

# Follow one task from inputs to a verified submission

<p class="lede">Switch task and actor, then inspect the contract, actions, artifact handoff, and scoring.</p>

<BenchmarkPipeline />

<!--
Allow about three minutes. Step through CHIPS to artifact handoff and the verifier. DFT targets are visible, so the task measures fixed-workflow reproduction. Switch to MLIP to explain its 618 structures, trajectory, and metrics. Finally show the proposed human path, without implying an existing human trace.
These stages explain existing instructions and receipts. They are not a live container session or a new agent run.
Sources: both task instruction.md files; adaptation reports and recorded verifier receipts.
-->

---
section: Steps
source: JARVIS MLearn v2 (CC BY 4.0) / CHIPS-FF derived Ge-169 Oracle / workflow caption
---

<div class="kicker">CHIPS-FF / observed output</div>

# Ge-169 reproduces one structure's forces and stresses

<div class="evidence-split">
 <img src="/evidence/chipsff-workflow.png" alt="Ge-169 force component parity and six unique stress components from recorded Harbor oracle" />
 <div class="result-rail"><span class="status">Measured / one structure</span><h2>12 atoms</h2><p>Fixed MACE-MP-0 medium<br>36 force and 9 stress entries</p><strong>0.085283</strong><small>Force MAE / eV Å⁻¹</small><strong>0.557793</strong><small>Stress MAE / GPa</small><p class="mini">Plot shows 6 unique stress terms.<br>The source metric scores all 9.</p></div>
</div>
<div class="callout">One recorded Oracle output supports a workflow check, not model rankings, population error, or agent generalization.</div>

<!--
Nonzero MAE and reward 1 can coexist: scientific error is measured against DFT; workflow reproduction is checked against trusted fixed-model predictions. Six stress terms avoid visual duplication, while the metric uses all nine row-major entries.
The existing QA-reviewed scientific figure is reused without modifying data. Actual Oracle force MAE: 0.0852831549; stress MAE: 0.5577934199111112.
Sources: docs/chipsff/derived_workflow/evidence/harbor_oracle/verifier-evaluation.json; docs/chipsff/figures/workflow/caption.md; REPORT.md.
-->

---
section: Steps
source: MLIP Arena derived-cu2 reference run / curve figure caption
---

<div class="kicker">MLIP Arena / observed output</div>

# Cu₂ requires the full curve and source analyzer metrics

<div class="evidence-split">
 <img src="/evidence/mlip-cu2.png" alt="Recorded Cu2 MACE potential energy and radial force versus distance, 618 samples" />
 <div class="result-rail"><span class="status">Measured / one element pair</span><h2>618 frames</h2><p>Cu–Cu distance: 1.188–7.378 Å<br>Fixed MACE-MP(M), CPU float32</p><strong>16 fields</strong><small>13 numeric + 3 identity fields</small><strong>−3.129688</strong><small>Sampled minimum energy / eV</small><p class="mini">Sampled minimum at 2.241404 Å<br>No DFT comparison or uncertainty</p></div>
</div>
<div class="callout">The verifier recomputes the fixed-model output and checks geometry, energy, forces, and analyzer metrics.</div>

<!--
This curve is a recorded calculation, not validation of the physical Cu2 potential. There is no DFT comparison or multi-model ranking.
Radial force is the projection along the direction from atom 1 to atom 2; positive values push atom 2 away. The energy minimum is a sampled minimum, not an optimized equilibrium-bond-length claim.
Sources: docs/mlip-arena/REPORT.md; derived-cu2/reference-run/verification.json; derived-cu2/figure-caption.md.
-->

---
section: Steps
source: Independent verifiers / positive and negative control receipts
---

<div class="kicker">Scoring / interactive</div>

# Reward checks reproduction; metrics describe the output

<p class="lede">Choose a task and recorded control to inspect the score and rejection reason.</p>

<ScoreExplorer />

<!--
Show CHIPS Oracle MAEs alongside reward 1. Switch to nop and malformed: both should be rejected. Switch to MLIP for 618 frames and 16 fields. Any tolerance slider is a teaching simulation, not an additional experiment.
Lower MAE does not earn a higher reward in these tasks: the objective is to reproduce a fixed checkpoint, not select a better MLIP. Allowing model changes would change the task.
Sources: both task verifiers; CHIPS harbor_oracle, harbor_noop, harbor_malformed receipts; MLIP validation-receipt.json.
-->

---
section: Steps
source: Harbor 0.26.0 CLI help / task instructions / recorded run receipts
---

<div class="kicker">From explanation to execution</div>

# Freeze an athlete configuration before a new agent trial

<div class="two-col command-columns">
 <div><h2>Recorded control / equivalent call</h2><pre><code>uv run harbor run \
  -p tasks/mlip-arena/homonuclear-cu2-mace-mp \
  -a oracle -n 1</code></pre><p>The reference solution checks the execution path.<br>Inspect job, trial, and verifier receipts.</p></div>
 <div><h2>Pending / agent pilot template</h2><pre><code>uv run harbor run \
  -p tasks/mlip-arena/homonuclear-cu2-mace-mp \
  -a codex -m MODEL_ID -n 1 -k 1</code></pre><p>Freeze model, harness, prompt, tools, and budget.<br>Retain the complete independent trial trace.</p></div>
</div>
<div class="callout"><code>-n</code> sets concurrency; <code>-k</code> sets attempts. Configure authentication, Docker profile, and provider connectivity first.</div>
<p class="mini" style="margin-top:14px">Scientific runtime is offline; agent-provider connectivity is a separate setting. Browser controls launch no paid or external computation.</p>

<!--
The left command is an equivalent invocation on the tracked task, not the original receipt's complete shell command. The actual MLIP run used a generated directory and explicit DOCKER_HOST / DOCKER_CONFIG; see the runbook.
Neither task has executed the competitive-agent pilot shown here. MODEL_ID is a placeholder. A manual human protocol must also be defined; no verified harbor -a human implementation is claimed.
Sources: docs/mlip-arena/REPORT.md, Reproduction commands; local .venv/bin/harbor run --help; EVIDENCE.md.
-->

---
section: Steps
source: Harbor-Master README / source-fit and adaptation contracts
---

<div class="kicker">Admission remains a separate decision</div>

# A runnable task still needs a reason to enter the index

<div class="admission-track">
 <div class="done"><b>1</b><h2>Contract</h2><p>Scope and outputs defined<br>Environment and verifier frozen</p><small>Two derived tasks delivered</small></div>
 <div class="done"><b>2</b><h2>Controls</h2><p>Oracle passes<br>Empty / bad outputs rejected</p><small>Recorded receipts available</small></div>
 <div><b>3</b><h2>Difficulty</h2><p>Valid competitive agent trials<br>Difficulty and value review</p><small>Pending for both tasks</small></div>
 <div><b>4</b><h2>Acceptance</h2><p>Rights, maintenance, human review<br>Owner verdict and index entry</p><small>No formal admission yet</small></div>
</div>
<div class="callout">The current difficulty workflow uses worker / frontier trials. Basic execution tasks may instead belong in a diagnostic suite.</div>

<!--
The README's worker rule can reject tasks solved twice as too easy. Frontier qualification uses up to six valid opportunities, with at most three passes to retain a task. Oracle controls cannot substitute for these trials. Infrastructure errors must not manufacture scientific difficulty.
Native agent-task counts remain zero. Production and curation flags for the derived tasks have not been cleared.
Sources: README.md, How curation works; docs/chipsff/adaptation_contract.json; docs/mlip-arena/derived-cu2/benchmark-contract.json.
-->

---
section: News
source: PR #1 refreshed 2026-12-02 / retained validation receipts
---

<div class="kicker">News / current evidence</div>

# Two derived workflows now have reviewable evidence

<table class="compact-table result-table">
<thead><tr><th>Evidence</th><th>CHIPS-FF / Ge-169</th><th>MLIP Arena / Cu₂</th></tr></thead>
<tbody><tr><td>Native agent tasks in source</td><td>0</td><td>0</td></tr><tr><td>Derived Harbor tasks delivered</td><td>1</td><td>1</td></tr><tr><td>Recorded control rewards</td><td>Oracle 1 / nop 0 / malformed 0</td><td>Oracle 1 / nop 0 / malformed 0</td></tr><tr><td>Measured scope</td><td>1 structure / 36 force + 9 stress</td><td>1 pair / 618 frames / 16 fields</td></tr><tr><td>Agent success-rate study</td><td>Pending</td><td>Pending</td></tr></tbody>
</table>
<div class="pr-strip"><strong>PR #1 / Open</strong><span>Mergeable, unmerged; 17 focused tests passed; no CI check results.</span><a href="https://github.com/Open-SSI/harbor-master/pull/1" target="_blank">View PR ↗</a></div>
<p class="mini" style="margin-top:16px">Snapshot: 2026-12-02. Tests and receipts qualify integration; they do not supply author, domain-expert, or index-owner sign-off.</p>

<!--
The 17 tests come from the existing PR validation receipt; preparing this deck did not rerun scientific calculations. The PR API was read on 2026-12-02: open, merged false, mergeable true, head 50c955c.
Sources: https://github.com/Open-SSI/harbor-master/pull/1; both reports and control receipts. Remote CI status can change after this snapshot.
-->

---
section: News
source: AutoMat phase2/RESULTS.md / evidence/agent-0009
---

<div class="kicker">AutoMat / a complementary case</div>

# Selected AutoMat tasks have real agent feasibility evidence

<p class="lede">Paper-result reproduction adds a different task family beyond fixed MLIP workflow execution.</p>

<table class="compact-table result-table"><thead><tr><th>Selected task</th><th>Scientific target</th><th>Observed result</th></tr></thead><tbody><tr><td>0009</td><td>Class-1 F1</td><td>0.7167854828, rounded to the target 0.72</td></tr><tr><td>0053</td><td>Gaussian / WERCS R² ordering</td><td>0.987042 / 0.950764, on 48,406 rows</td></tr><tr><td>0069</td><td>Complete phase-set accuracy</td><td>4,468 / 4,933 = 0.905737</td></tr></tbody></table>
<div class="two-col" style="margin-top:25px"><p><b>Recorded:</b> real Codex attempts and isolated replay<br><span class="mini">Replay checks reproducibility; it adds no autonomous attempt.</span></p><p><b>Scope:</b> selected, single-attempt successes<br><span class="mini">No overall AutoMat success rate or cross-domain ranking.</span></p></div>

<!--
Tasks 0009, 0053, and 0069 come from different papers, but shared authors and data lineage limit independence. Original AutoMat is gated and uses an LLM judge. The separately named public-source-preview enables anonymous builds and numeric verification, changing the information setting.
0053 and 0069 each have one successful fixed gpt-6-astra / Codex 0.170.0 attempt. See the phase2 contract for selection and budget. Three selected results are not a representative success-rate study.
Sources: docs/automat/phase2/RESULTS.md; historical selected numerical evidence in docs/automat/CURRENT_STATE.md.
-->

---
section: News
source: AutoMat phase4/README.md / terminal-outcome.json
---

<div class="kicker">AutoMat / latest terminal outcome</div>

# The long run timed out; scientific acceptance stays on HOLD

<div class="two-col" style="margin-top:22px"><div class="panel"><span class="status">Observed / job 2392017</span><h2 style="margin-top:16px">24h TIMEOUT</h2><div class="metric">8,745 <small>/ 15,000 epoch records</small></div><div class="schedule-bar"><span style="width:58.3%"></span></div><p>Five complete folds plus part of fold six.<br>No full ten-fold matrix; 58.3% is the log-record fraction.</p></div><div class="panel"><span class="status">Scientific acceptance</span><h2 style="margin-top:16px">Original RMSE / HOLD</h2><p>The code reports minibatch MSE;<br>the paper claim uses RMSE.</p><p>Partial checkpoint readability is verified.<br>No full trajectory recovery or evaluator parity.</p></div></div>
<div class="callout">Record timeout, resource issues, missing outputs, and scientific failure separately. Freeze resources, I/O, and recovery before a rerun.</div>

<!--
An earlier CURRENT_STATE snapshot says RUNNING; this slide uses the newer phase4 terminal record. Slurm did not record OOM. Near-limit RSS alone does not establish OOM: peak 8,386,412 KiB versus 8,388,608 KiB requested. High I/O and observability gaps are observations, not a proven single cause.
A new complete execution needs its own resource and I/O contract. No automatic retry occurred, and a partial run does not count as a complete reproduction. The code also uses the final train-mode minibatch rather than full-training eval-mode metrics.
Sources: docs/automat/phase4/README.md; terminal-outcome.md; terminal-outcome.json; checkpoint-partial-report.md.
-->

---
section: Roadmap
source: Both friction logs / AutoMat phase4 terminal report
---

<div class="kicker">Friction becomes reusable infrastructure</div>

# Turn each integration failure into the next intake check

<table class="compact-table challenge-table"><thead><tr><th>Challenge</th><th>Observed lesson</th><th>Reusable response</th></tr></thead><tbody><tr><td>Task semantics</td><td>Model benchmarks have no native agent contract.</td><td>Source-fit gate and derived contract</td></tr><tr><td>Artifact handoff</td><td>The separate verifier initially could not see output.</td><td>Task-level transfer check</td></tr><tr><td>Data / dependency drift</td><td>3×3 versus Voigt-6 stress; Torch loading changes</td><td>Version / hash pins and narrow repairs</td></tr><tr><td>Metrics and failures</td><td>MSE / RMSE conflict; timeout is not scientific failure.</td><td>Quantity audit and failure taxonomy</td></tr><tr><td>Access and release</td><td>Download, execution, and redistribution differ.</td><td>Separate rights / release / membership review</td></tr></tbody></table>

<!--
These fixes are reusable adaptation knowledge, not universal scientific results. CHIPS license metadata ambiguity remains unresolved; retaining a notice is not legal clearance. The Torch compatibility shim is limited to trusted official assets and never loads solver-submitted pickle.
Sources: docs/chipsff/FRICTION_LOG.md; docs/mlip-arena/friction-log.md; docs/automat/phase2/RESULTS.md; phase4/README.md.
-->

---
section: Roadmap
---

<div class="kicker">Owner proposal / intake rubric</div>

# Pass the hard gates before comparing evaluation value

<div class="two-col rubric-columns"><div class="panel"><h2>Hard gates / otherwise HOLD</h2><ul><li>Clear sources, rights, access, and maintenance</li><li>Executable agent task with a defined quantity</li><li>Trusted verifier and qualified controls</li><li>Leakage, tamper, resource, reproducibility checks</li><li>Real difficulty trials and required human verdict</li></ul></div><div class="panel"><h2>Quality profile / multiple dimensions</h2><ul><li>Coverage: materials, properties, workflow lineage</li><li>Agentic depth: plan, code, diagnose, recover</li><li>Verification: negative controls, false acceptance</li><li>Reliability: valid trials, variation, uncertainty</li><li>Cost: time, tokens, compute, and maintenance</li></ul></div></div>
<div class="callout">Proposal: a failed critical gate cannot be offset by other strengths. No cross-benchmark composite score is implemented.</div>

<!--
Discuss which judgments require a human. Domain review, source-author clarification, rights decisions, and index approval have different authorities. Agent-assisted checks cannot replace their signatures.
This is an owner proposal, not an implemented policy. The existing adaptation SOP is a starting point.
Sources: docs/benchmark-adaptation-sop.md; EVIDENCE.md, Proposed intake rubric.
-->

---
section: Roadmap
---

<div class="kicker">Owner proposal / shared result envelope</div>

# Share the evidence interface, preserve scientific meaning

<div class="envelope-diagram">
 <div class="envelope-sources"><span>CHIPS-FF<small>eV/Å / GPa</small></span><span>MLIP Arena<small>Curves and source metrics</small></span><span>AutoMat<small>F1 / R² / accuracy</small></span></div>
 <div class="envelope-core"><h2>Common envelope v1</h2><div><span>Task / version / source pins</span><span>Actor / tools / budget</span><span>Input / output schema</span><span>Verifier / success rule</span><span>Status / failure class</span><span>Raw metrics / units / scope</span><span>Provenance / receipts</span><span>Access / release / review</span></div></div>
</div>
<div class="callout">Report success rates, denominators, and cost by task family. Cross-family aggregation needs preregistered weights and missing-data rules.</div>

<!--
The shared layer is the envelope and execution semantics. Do not arbitrarily normalize and add eV/angstrom, GPa, and F1. Even success rates depend on task distribution, difficulty, and budget, so stratify by family.
Proposed failure taxonomy: valid_scientific_pass, valid_scientific_fail, infra_error, censored_timeout, invalid_submission, not_evaluated. Final enums must align with runner semantics; a valid reproduction pass does not imply physical accuracy.
Sources: EVIDENCE.md, Proposed unification; README.md and task.toml. Common envelope v1 is not yet an implemented schema.
-->

---
section: Roadmap
---

<div class="kicker">Owner proposal / generalization</div>

# Generalization needs held-out tasks and new valid trials

<p class="lede">Explore the evaluation axes for expanding two smoke workflows into a qualified suite.</p>

<CoverageExplorer />

<!--
Switch among materials, task transfer, tool failure, and budget. The matrix is a design, not a measured heatmap. Freeze the test set and split by scientific lineage to limit near-duplicate and shared-paper leakage.
Separate an agent's ability to execute unseen workflows from an MLIP's physical extrapolation. The current fixed-MACE cases do not broadly measure either.
Leave-one-source-family-out evaluation can also test the adaptation method: does Harbor-Master adapt unseen benchmarks with less human effort and cost? That needs preregistration, independent acceptance, and intervention controls.
Source: EVIDENCE.md, Generalization plan; owner proposal.
-->

---
section: Roadmap
---

<div class="kicker">Expected contribution / owner perspective</div>

# Three testable deliverables define the contribution

<div class="contribution-rows"><div><b>01</b><h2>Domain contract & adapters</h2><p>Shared contracts and conformance checks<br>Preserve each scientific estimand</p><small>Test: reuse the process on a new benchmark</small></div><div><b>02</b><h2>Evidence & evaluation suite</h2><p>Real athletes and independent verifiers<br>Quantity audits and failure attribution</p><small>Test: replay evidence behind each conclusion</small></div><div><b>03</b><h2>Generalization study</h2><p>Lineage holdouts and agent / budget comparisons<br>Transfer to unseen source families</p><small>Test: preregistered metrics and audited costs</small></div></div>
<p class="mini" style="margin-top:18px">Delivered: two derived workflows, a shared authoring guide, and friction logs. Generalization research and formal admission remain future work.</p>

<!--
Distinguish delivered engineering from proposed research. Yi's scope is domain contracts, adapter qualification, evidence, and study design; other collaborators retain their production, manuscript, and domain-review responsibilities.
A future adaptation-method comparison could measure human time, first-pass qualification, repair rounds, and unseen-benchmark admission. There are no such controlled results yet, so no benefit chart is shown.
Sources: both adaptation reports; src/harbor_master/skills/guides/adapt/derive-scientific-workflow.md; roadmap proposal.
-->

---
section: Roadmap
---

<div class="kicker">Dependency-based roadmap / proposal</div>

# Freeze the contract, then expand athletes and coverage

<RoadmapTrack />

<p class="mini" style="margin-top:15px">M0–M6 are dependency milestones, not calendar commitments. Trials require budget and provider setup; admission also needs rights, membership, and task-store access.</p>

<!--
Click through the seven milestones to discuss each deliverable and exit criterion. This interactive track reuses the source JHU component structure. Later stages are proposed, not executed results.
Freeze the minimum contract before expanding coverage, so semantic errors do not multiply. Any new full AutoMat execution needs a separate resource / I/O contract and must retain the timed-out attempt intact.
Source: docs/presentations/harbor-materials-demo/STORY_AND_ROADMAP.md; proposed plan and milestone data accompanying RoadmapTrack.
-->

---
section: Discussion
---

<div class="kicker">Discussion / decisions needed</div>

# First decide which capabilities belong in this collection

<div class="discussion-grid"><div><b>01 / Purpose</b><h2>Diagnostics or frontier challenges?</h2><p>Fixed workflows test execution reliability.<br>Open-ended tasks need stronger semantic and leakage controls.</p></div><div><b>02 / Evidence</b><h2>What supports a scientific claim?</h2><p>Which properties need independent recalculation?<br>Which need source-author or domain-expert review?</p></div><div><b>03 / Investment</b><h2>What is trustworthy review worth?</h2><p>Budget for verifier compute, long-run recovery,<br>and continuing human review.</p></div><div class="discussion-action"><b>Proposed next action</b><h2>Contract v1 + a small athlete pilot</h2><p>Freeze the shared contract on the two tasks.<br>Then collect the first competitive-agent traces.</p></div></div>

<!--
Close by seeking alignment on domain scope and the first collection's purpose. Implement the shared envelope and pilot protocol before promising a universal leaderboard. A human baseline is possible once information and budget conditions are defined.
This presentation does not start paid agents or new Slurm jobs. It delivers slides and evidence replay.
-->

---
section: Appendix
source: CHIPS-FF verifier / recorded oracle evaluation
---

<div class="kicker">Appendix / CHIPS-FF scoring detail</div>

# CHIPS-FF passes only when fixed predictions are reproduced

<div class="two-col"><div class="panel"><h2>Submission checks</h2><ul><li>Correct ZIP members, one row, Ge-169 ID</li><li>36 force + 9 stress entries, all finite</li><li>DFT targets match the trusted input</li><li>Predictions, recomputed MAEs, and report agree</li></ul></div><div class="panel"><h2>Numerical tolerances</h2><p>Force: <code>|Δ| ≤ 1e−5 + 1e−5|reference|</code> eV/Å</p><p>Stress: absolute error ≤ <code>1e−4</code> GPa</p><p>MAE metric: absolute error ≤ <code>1e−7</code></p><p>DFT stress: kbar × 0.1 gives GPa</p></div></div>
<div class="callout">Force MAE averages 36 absolute errors; stress MAE averages all 9 entries, counting each off-diagonal term twice.</div>
<p class="mini" style="margin-top:17px">Recorded Oracle MAEs: 0.0852831549 eV/Å and 0.5577934199111112 GPa. The verifier uses a trusted reference and loads no solver-provided pickle.</p>

<!--
Optional detail: the disclosed source patch accepts either 3x3 or Voigt-6 stress while preserving source conversion and comparison. Targets are solver-visible; this task cannot establish discovery of an unknown scientific result.
Sources: tasks/chipsff/mlearn-ge169-mace/tests/verify_submission.py; reference_predictions.json; instruction.md; docs/chipsff/derived_workflow/evidence/harbor_oracle/verifier-evaluation.json.
-->

---
section: Appendix
source: MLIP Arena verifier / reference-run/verification.json
---

<div class="kicker">Appendix / MLIP Arena scoring detail</div>

# MLIP Arena checks both the curve and its analysis

<table class="compact-table result-table"><thead><tr><th>Verifier layer</th><th>Contract</th><th>Recorded Oracle</th></tr></thead><tbody><tr><td>Frame / identity</td><td>618 frames; Cu species, PBC, cell</td><td>618 / 618 frames</td></tr><tr><td>Geometry</td><td>2e−6 Å</td><td>Max error 9.98e−9 Å</td></tr><tr><td>Energy</td><td>1e−4 eV</td><td>Max error 0 eV</td></tr><tr><td>Force components</td><td>2e−4 eV/Å</td><td>Max error 5.00e−9 eV/Å</td></tr><tr><td>Source metrics</td><td>13 numeric + 3 identity fields</td><td>16 / 16 accepted</td></tr></tbody></table>
<div class="callout">Numeric metrics match the submitted curve's recomputed values within max(1e−6, 1e−6 × |expected|). Integer and identity fields match exactly.</div>
<p class="mini" style="margin-top:15px">These small differences establish serialization / numerical consistency, not physical accuracy against DFT.</p>

<!--
Sources: tasks/mlip-arena/homonuclear-cu2-mace-mp/tests/verify.py; docs/mlip-arena/derived-cu2/reference-run/verification.json; REPORT.md.
-->

---
section: Appendix
source: task.toml / reproduction commands / proposed human protocol
---

<div class="kicker">Appendix / execution checklist</div>

# Freeze the environment and information before a real run

<div class="two-col"><div class="panel"><h2>Machine execution</h2><ul><li>Working Docker / Compose and the right profile</li><li>Download and hash-check the model at build time</li><li>Offline scientific runtime; separate verifier</li><li>CHIPS: 2 CPU / 8 GiB / 900s agent budget</li><li>MLIP: 2 CPU / 4 GiB / 1200s agent budget</li><li>Record provider authentication and runner version</li></ul></div><div class="panel"><h2>Human protocol / proposed</h2><ul><li>Provide only solver-visible inputs and instructions</li><li>Use the same tools and resource limits</li><li>Retain action logs, elapsed time, and output files</li><li>Submit to the same trusted verifier</li><li>Report human information and time conditions</li><li>No executed human baseline exists here</li></ul></div></div>

<!--
The original MLIP call explicitly selected a local Docker config and the Colima profile socket. These are historical settings. The demo does not start or reconfigure a shared runtime.
Sources: task.toml files and REPORT.md reproduction commands. The human checklist is proposed; no native Harbor human agent is claimed.
-->

---
section: Appendix
---

<div class="kicker">Appendix / evidence and design references</div>

# Trace each result back to its contract and evidence

<div class="two-col source-index"><div><h2>Scientific / integration evidence</h2><a href="https://github.com/Open-SSI/harbor-master/pull/1" target="_blank">PR #1 / adaptations and validation ↗</a><p>CHIPS-FF REPORT / FRICTION_LOG<br>derived_workflow/evidence/harbor_oracle</p><p>MLIP Arena REPORT / friction-log<br>derived-cu2/reference-run / validation-receipt</p><p>AutoMat phase2/RESULTS<br>phase4/README / terminal-outcome</p></div><div><h2>Interaction / visual references</h2><a href="https://github.com/TRI-AMDD/presentation-design" target="_blank">TRI-AMDD presentation-design ↗</a><p>Final presentation: progressive disclosure,<br>case switching, reusable stages and controls</p><a href="https://github.com/yicao-elina/RSI-Diagnosis-Tool" target="_blank">RSI-Diagnosis-Tool / JHU Slidev ↗</a><p>JHU shell and reusable role / roadmap controls<br>Heritage blue #002D72; spirit blue #68ACE5</p></div></div>
<p class="mini" style="margin-top:20px">The runbook provides local paths, commands, citations, and interaction instructions. Presenter notes retain detailed sources and speaking cues.</p>

<!--
Evidence index: docs/presentations/harbor-materials-demo/EVIDENCE.md. See the README and QA report for production and validation details.
Design references: authenticated source access to TRI-AMDD/presentation-design; local RSI-Diagnosis-Tool/slides/mof-pfas-mlip-briefing. The deck reuses the JHU shell and role / roadmap component patterns.
New plans are explicitly proposals. Agent-assisted work does not replace source-author, legal, domain-expert, or formal index-owner acceptance.
-->
