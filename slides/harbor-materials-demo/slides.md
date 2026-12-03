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

<p class="lede">My role: preserve scientific meaning while making tasks executable and reviewable.</p>

<div class="owner-equation">
  <div><span>Scientific scope</span><strong>What to measure</strong><p>Quantities, units<br>and claims</p></div>
  <i>+</i>
  <div><span>Task contract</span><strong>How to run it</strong><p>Inputs, tools, outputs<br>and an independent verifier</p></div>
  <i>+</i>
  <div><span>Admission evidence</span><strong>Why to include it</strong><p>Controls, athlete trials<br>and human review</p></div>
</div>
<div class="callout">Yi's scope: domain contracts, adapters and evidence standards.</div>

<!--
The contribution extends beyond two adapters: the next benchmark should reuse the admission and qualification process. This is my intended domain-owner scope, not a claim of formal index-owner appointment.
Discussion prompt: Are we testing reliable workflow execution or open-ended scientific reasoning? The answer changes difficulty and admission criteria.
Sources: README.md, How curation works; docs/benchmark-adaptation-sop.md.
-->


---
section: Vision
source: Harbor-Master README / docs/benchmark-adaptation-sop.md
---

<div class="kicker">Two connected pipelines</div>

# Harbor runs tasks. Harbor-Master curates the index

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

<p class="lede">Select a source to see what the derived task measures.</p>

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
<div><b>01</b><h2>Goal</h2><p>Fixed workflow<br>or open search</p></div>
<div><b>02</b><h2>Inputs</h2><p>Data and models<br>versions, visibility</p></div>
<div><b>03</b><h2>Runtime</h2><p>Tools and resources<br>CPU, network, time</p></div>
<div><b>04</b><h2>Artifacts</h2><p>Paths and formats<br>required precision</p></div>
<div><b>05</b><h2>Verifier</h2><p>Reference and metrics<br>acceptance tolerances</p></div>
<div><b>06</b><h2>Claim</h2><p>Data coverage<br>evaluation level</p></div>
</div>

<!--
A shared interface does not erase scientific definitions. Schemas can match while quantities, units, and independent validation methods remain explicit.
CHIPS uses /app/artifacts; MLIP uses /app/output. Both declare task-level artifact transfer.
Sources: tasks/chipsff/mlearn-ge169-mace/task.toml and instruction.md; corresponding files under tasks/mlip-arena/homonuclear-cu2-mace-mp/.
-->


---
section: Steps
source: Task instructions / recorded Harbor receipts
---

<div class="kicker">End-to-end / recorded replay</div>

# Hold the task fixed as the athlete changes

<p class="lede">Switch task or actor, then trace inputs, artifacts and independent verification.</p>

<BenchmarkPipeline />

<!--
Allow about three minutes. Step through CHIPS to artifact handoff and the verifier. DFT targets are visible, so the task measures fixed-workflow reproduction. Switch to MLIP to explain its 618 structures, trajectory, and metrics. Finally show the proposed human path, without implying an existing human trace.
These stages explain existing instructions and receipts. They are not a live container session or a new agent run.
Sources: both task instruction.md files; adaptation reports and recorded verifier receipts.
-->

---
section: Steps
source: CHIPS-FF Ge-169 and MLIP Arena Cu2 recorded outputs / figure captions
---

<div class="kicker">Two derived workflows / recorded outputs</div>

# Each adapter preserves its scientific measure

<div class="two-col science-cases" style="margin-top:22px">
 <div class="panel">
  <div class="section-label">CHIPS-FF / Ge-169</div>
  <img src="/evidence/chipsff-workflow.png" alt="Ge-169 force parity and stress components from one recorded Harbor Oracle" />
  <p><b>12 atoms</b> / fixed MACE-MP-0 medium<br>36 forces + 9 stress entries</p>
  <div class="case-metrics"><span><strong>0.0853</strong><small>Force MAE / eV Å⁻¹</small></span><span><strong>0.5578</strong><small>Stress MAE / GPa</small></span></div>
 </div>
 <div class="panel">
  <div class="section-label">MLIP Arena / Cu₂</div>
  <img src="/evidence/mlip-cu2.png" alt="Cu2 energy and radial force over 618 distance samples from the recorded reference run" />
  <p><b>618 distances</b> / 1.188–7.378 Å<br>Fixed MACE-MP(M), CPU float32</p>
  <div class="case-metrics"><span><strong>16 fields</strong><small>13 numeric + 3 identity</small></span><span><strong>−3.1297 eV</strong><small>Sampled minimum / 2.2414 Å</small></span></div>
 </div>
</div>
<div class="callout">CHIPS-FF compares predictions with DFT. MLIP Arena checks a fixed-model curve and has no DFT comparison.</div>

<!--
CHIPS Oracle result: 12 Ge atoms, 36 force and 9 row-major stress entries, force MAE 0.0852831549 eV/Å and stress MAE 0.5577934199111112 GPa. The plot shows six unique stress terms; the metric counts all nine, including duplicated off-diagonals.
MLIP Arena result: 618 Cu-Cu distances, fixed MACE-MP(M), CPU float32. The source reports 16 analyzer fields, 13 numeric and 3 identity. Sampled energy minimum is -3.1296878 eV at 2.24140356 Å. It is not an optimized bond length or a DFT comparison.
The evidence figures are source-grounded recorded outputs, not broad material-level evaluations or model rankings. The two tasks use different scientific estimands and units.
Sources: docs/chipsff/derived_workflow/evidence/harbor_oracle/verifier-evaluation.json; docs/chipsff/figures/workflow/caption.md; docs/mlip-arena/derived-cu2/reference-run/verification.json; docs/mlip-arena/derived-cu2/figure-caption.md.
-->

---
section: Steps
source: Independent verifiers / positive and negative control receipts
---

<div class="kicker">Scoring / interactive</div>

# Workflow reward and scientific error have separate measures

<p class="lede">Select a task and control to inspect the score and failure reason.</p>

<ScoreExplorer />

<!--
Show CHIPS Oracle MAEs alongside reward 1. Switch to nop and malformed: both should be rejected. Switch to MLIP for 618 frames and 16 fields. Oracle, no-op and malformed are integration controls, not athlete trials. The tolerance slider is a teaching simulation, not an additional experiment.
Lower MAE does not earn a higher reward in these tasks: the objective is to reproduce a fixed checkpoint, not select a better MLIP. Allowing model changes would change the task.
Sources: both task verifiers; CHIPS harbor_oracle, harbor_noop, harbor_malformed receipts; MLIP validation-receipt.json.
-->

---
section: Steps
source: Harbor 0.26.0 CLI help / task instructions / recorded run receipts
---

<div class="kicker">From explanation to execution</div>

# Run one athlete on the fixed scientific contract

<div class="two-col command-columns">
 <div><h2>Scored pilot / Qwen 3.5 4B</h2><pre><code>harbor run \
  -p .work/benchmark-pilot/runner-tasks-v2/chipsff-ge169 \
  -a qwen-coder -m qwen3.5:4b \
  -n 1 -k 1 --max-retries 0</code></pre><p>One task and one trial per cell.<br>Keep the verifier receipt with the run.</p></div>
 <div><h2>Frozen study controls</h2><pre><code>Fixed task, input, MACE and verifier
CHIPS-FF: 900 s agent limit
MLIP Arena: 1200 s agent limit
One concurrent trial, zero retries
Qwen runtime context: 32,768 tokens</code></pre><p>Retain model, runner, tools, budget and task checksum.</p></div>
</div>
<div class="callout">Reward 1 means workflow completion, not physical accuracy.</div>

<!--
The command is a shortened reproduction of the completed Qwen 3.5 4B CHIPS-FF run. The actual call supplied the existing Docker profile and local Ollama endpoint; see docs/benchmark-pilot/RUNBOOK.md. The four Qwen outcomes are frozen at one run per cell. No Luna score or human baseline is available.
Sources: docs/benchmark-pilot/RUNBOOK.md, MODEL_REGISTRY.json and pilot-results.json; both task instructions.
-->


---
section: News
source: docs/benchmark-pilot/pilot-results.json / REPORT.md
---

<div class="kicker">News / athlete pilot / 2026-12-02</div>

# Qwen passed 1 of 4 valid trials. Luna has no score

<PilotExplorer />

<!--
This six-cell view uses one run per exact actor/task configuration. The four valid Qwen trials produced one reward-1 pass and three verifier rejections. GPT-6 Luna infrastructure attempts are excluded from the denominator because no valid task response was produced. Cost is unavailable; tokens and runtime are runner-reported.
Qwen 3.5 4B's CHIPS-FF force/stress arrays equal the source Oracle. Keep that output in the athlete registry. The source Oracle and no-op/malformed controls remain separate.
No aggregate combines force, stress, curve metrics and reward. The PDF uses this same interactive component's default selection; select other cells during the live demo.
Sources: docs/benchmark-pilot/pilot-results.json; docs/benchmark-pilot/REPORT.md; docs/benchmark-pilot/runs/.
-->

---
section: News
source: AutoMat selected-run evidence / phase4 terminal record
---

<div class="kicker">AutoMat / selected results and current blocker</div>

# AutoMat has selected passes and an incomplete run

<div class="two-col" style="margin-top:22px">
 <div class="panel">
  <span class="status">Selected single-attempt results</span>
  <table class="compact-table result-table"><thead><tr><th>Task</th><th>Measure</th><th>Result</th></tr></thead><tbody><tr><td>0009</td><td>Class-1 F1</td><td>0.7168 (~0.72)</td></tr><tr><td>0053</td><td>Gaussian / WERCS R²</td><td>0.9870 / 0.9508</td></tr><tr><td>0069</td><td>Phase-set accuracy</td><td>4,468 / 4,933 = 0.9057</td></tr></tbody></table>
  <p class="mini">Selected Codex attempts. No overall success rate.</p>
 </div>
 <div class="panel">
  <span class="status">Job 2392017</span>
  <h2 style="margin-top:16px">24-hour TIMEOUT</h2>
  <div class="metric">8,745 <small>/ 15,000 epoch records</small></div>
  <p>No complete ten-fold matrix. The code reports minibatch MSE. The paper claim uses RMSE.</p>
  <strong>Scientific acceptance: HOLD</strong>
 </div>
</div>
<div class="callout">Separate incomplete runs from scientific failures. Resolve resource, I/O and metric contracts before rerunning.</div>

<!--
The selected tasks are from different papers but share authors and data lineage; they are not independent samples. Original AutoMat is gated and uses an LLM judge. The separately named public-source-preview changes the information setting. Replay checks reproducibility and does not add an autonomous attempt.
The long run's 8,745/15,000 is the logged schedule-record fraction, not scientific completion. Five folds completed and fold six was partial. Slurm did not record OOM; near-limit RSS, high I/O and observability gaps do not prove one cause. The full-training RMSE claim remains on HOLD because code reports train-mode final-minibatch MSE. No full trajectory recovery or evaluator parity was established.
Sources: docs/automat/phase2/RESULTS.md; docs/automat/CURRENT_STATE.md; docs/automat/phase4/README.md; phase4/terminal-outcome.json; checkpoint-partial-report.md.
-->

---
section: Roadmap
source: Both friction logs / AutoMat phase4 terminal report
---

<div class="kicker">Friction becomes reusable infrastructure</div>

# Four integration problems now have reusable checks

<table class="compact-table challenge-table"><thead><tr><th>Observed friction</th><th>Reusable intake check</th></tr></thead><tbody><tr><td>No agent contract. Verifier missed transferred files.</td><td>Check source fit, output paths and artifact transfer</td></tr><tr><td>Stress shapes and dependencies changed across sources</td><td>Pin versions, hashes, units and accepted schemas</td></tr><tr><td>MSE / RMSE mismatch. Timeout is a separate failure class.</td><td>Audit metrics and classify each terminal outcome</td></tr><tr><td>Access, execution and redistribution have different rights</td><td>Review permission and release gates separately</td></tr></tbody></table>

<!--
These fixes are reusable adaptation knowledge, not universal scientific results. CHIPS license metadata ambiguity remains unresolved; retaining a notice is not legal clearance. The Torch compatibility shim is limited to trusted official assets and never loads solver-submitted pickle.
Sources: docs/chipsff/FRICTION_LOG.md; docs/mlip-arena/friction-log.md; docs/automat/phase2/RESULTS.md; phase4/README.md.
-->

---
section: Roadmap
---

<div class="kicker">Owner proposal / intake rubric</div>

# Clear admission gates before scoring benchmark value

<p class="lede">Contracts and controls are complete. Difficulty, rights and human review remain open.</p>
<div class="two-col rubric-columns"><div class="panel"><h2>Hard gates / otherwise HOLD</h2><ul><li>Clear source, rights, access and named maintenance</li><li>Executable task with units and a bounded estimand</li><li>Independent verifier and qualified controls</li><li>Leakage, tamper, resource and reproducibility checks</li><li>Scientific, human and index-owner verdicts</li></ul></div><div class="panel"><h2>Quality profile / keep dimensions visible</h2><ul><li>Coverage: materials, properties and workflow lineage</li><li>Agentic depth: plan, code, diagnose and recover</li><li>Difficulty: pass rate, valid denominator and uncertainty</li><li>Verifier quality: false acceptance and rejection</li><li>Generalization: held-out compositions and source families</li><li>Reproducibility, cost and maintenance burden</li></ul></div></div>
<div class="callout">Proposal only. A failed critical gate sets HOLD. No composite score is implemented.</div>

<!--
Discuss which judgments require a human. Domain review, source-author clarification, rights decisions, and index approval have different authorities. Agent-assisted checks cannot replace their signatures.
This is an owner proposal, not an implemented policy. The existing adaptation SOP is a starting point.
The Qwen pilot is feasibility evidence only. Neither task is difficulty-qualified or formally admitted.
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
<div class="callout">Stratify success rates, denominators and cost by task family; keep unlike scientific metrics separate.</div>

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

<p class="lede">Proposed test axes, not measured coverage.</p>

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

<p class="mini" style="margin-top:15px">Milestone dates remain open until evidence and access gates clear.</p>

<!--
Click through the seven milestones to discuss each deliverable and exit criterion. This interactive track reuses the source JHU component structure. Later stages are proposed, not executed results.
Freeze the minimum contract before expanding coverage, so semantic errors do not multiply. Any new full AutoMat execution needs a separate resource / I/O contract and must retain the timed-out attempt intact.
Source: docs/presentations/harbor-materials-demo/STORY_AND_ROADMAP.md; proposed plan and milestone data accompanying RoadmapTrack.
-->

---
section: Discussion
---

<div class="kicker">Discussion / decisions needed</div>

# Set the collection's purpose and acceptance criteria

<div class="discussion-grid"><div><b>01 / Purpose</b><h2>Diagnostics or frontier tasks?</h2><p>Choose whether this collection measures workflow reliability or open-ended science.</p></div><div><b>02 / Evidence</b><h2>What earns scientific acceptance?</h2><p>Set the requirements for independent checks and human review.</p></div><div class="discussion-action"><b>Next action</b><h2>Approve athlete and human qualification</h2><p>Resolve Luna access, then run matched trials against the task difficulty protocol.</p></div></div>

<!--
Close by aligning on diagnostic versus frontier use, on approved Luna access, and on the matched human protocol. Complete the contract and difficulty criteria before proposing an index admission or general leaderboard.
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

<div class="two-col source-index"><div><h2>Scientific / integration evidence</h2><a href="https://github.com/Open-SSI/harbor-master/pull/2" target="_blank">Open-SSI adaptations PR #2 ↗</a><p>CHIPS-FF REPORT / FRICTION_LOG<br>derived_workflow/evidence/harbor_oracle</p><p>MLIP Arena REPORT / friction-log<br>derived-cu2/reference-run / validation-receipt</p><p>AutoMat phase2/RESULTS<br>phase4/README / terminal-outcome</p><a href="https://github.com/yicao-elina/harbor-master/pull/1" target="_blank">yicao-elina stacked pilot PR #1 ↗</a></div><div><h2>Interaction / visual references</h2><a href="https://github.com/TRI-AMDD/presentation-design" target="_blank">TRI-AMDD presentation-design ↗</a><p>Final presentation: progressive disclosure,<br>case switching, reusable stages and controls</p><a href="https://github.com/yicao-elina/RSI-Diagnosis-Tool" target="_blank">RSI-Diagnosis-Tool / JHU Slidev ↗</a><p>JHU shell with E2E stages and roadmap<br>Heritage blue #002D72; spirit blue #68ACE5</p></div></div>
<p class="mini" style="margin-top:20px">The runbook provides local paths, commands, citations, and interaction instructions. Presenter notes retain detailed sources and speaking cues.</p>

<!--
Evidence index: docs/presentations/harbor-materials-demo/EVIDENCE.md. See the README and QA report for production and validation details.
Design references: authenticated source access to TRI-AMDD/presentation-design; local RSI-Diagnosis-Tool/slides/mof-pfas-mlip-briefing. The deck reuses the JHU shell and role / roadmap component patterns.
New plans are explicitly proposals. Agent-assisted work does not replace source-author, legal, domain-expert, or formal index-owner acceptance.
-->
