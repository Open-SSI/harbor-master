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
开场，30秒：如果把一个agent放进材料计算环境，它究竟需要完成什么，谁来决定完成得对不对？今天用两个真实交付解释这个问题，再讨论我作为领域owner要建设的评测体系。
演示方式：这是可交互的存证案例解释，不在浏览器启动科学计算。封面技术图形是示意。
来源：docs/chipsff/REPORT.md；docs/mlip-arena/REPORT.md；README.md。
-->

---
section: Vision
source: Harbor-Master README / adaptation reports
---

<div class="kicker">The owner’s question</div>

# 怎样让材料计算成为可信的 agent eval？

<p class="lede">我的目标：定义科学任务的边界，让不同来源的 benchmark 能在同一套基础设施中运行、验收和持续维护</p>

<div class="owner-equation">
  <div><span>Scientific meaning</span><strong>测量什么</strong><p>物理量、单位、数据范围<br>以及允许的科学结论</p></div>
  <i>＋</i>
  <div><span>Executable contract</span><strong>怎样完成</strong><p>输入、工具、产物、预算<br>和独立 verifier</p></div>
  <i>＋</i>
  <div><span>Evaluation evidence</span><strong>凭什么收录</strong><p>控制实验、真实 agent 试验<br>和领域 / owner 审核</p></div>
</div>
<div class="callout">Yi 的贡献：材料 / 化学领域的任务规范、适配方法和证据标准，以及对新 benchmark 的可复用接入能力</div>

<!--
讲解：owner的成果不仅是两个adapter，而是下一项benchmark能复用的准入与验证过程。这里是我的目标贡献范围，不代表已经获得正式index-owner任命。
提问：我们要评测科学工作流的可靠执行，还是开放式科学推理？这个选择影响任务难度和收录条件。
来源：README.md 的 How curation works；docs/benchmark-adaptation-sop.md。
-->

---
section: Vision
---

<div class="kicker">Vision / Steps / News</div>

# 用两个案例，把整个过程讲清楚

<div class="agenda-list">
  <router-link to="/4"><b>01</b><div><strong>Vision</strong><span>统一什么，保留哪些科学差异？</span></div><small>任务与责任</small></router-link>
  <router-link to="/5"><b>02</b><div><strong>Steps</strong><span>运动员如何进环境、交产物、获得分数？</span></div><small>交互案例</small></router-link>
  <router-link to="/14"><b>03</b><div><strong>News & roadmap</strong><span>已有证据支持什么，下一步怎样扩展？</span></div><small>结果与决策</small></router-link>
</div>
<p class="mini" style="margin-top:24px">建议演示 20–25 分钟。蓝色控件可点击，方向键翻页，P 打开 presenter view</p>

<!--
讲解：先用最小案例理解契约，再谈泛化评测，不要求听众先理解所有Harbor命令。
短路线：1、2、5、8、11、14、19、21、23。完整技术细节放附录。
-->

---
section: Vision
source: Harbor-Master README / docs/benchmark-adaptation-sop.md
---

<div class="kicker">Two connected pipelines</div>

# Harbor 执行任务，Harbor-Master 决定收录

<div class="two-col" style="margin-top:22px">
  <div class="panel">
    <div class="section-label">Harbor-Master / curation</div>
    <h2>把来源变成合格任务</h2>
    <div class="stage-stack"><span>Source fit 与权利 / 访问检查</span><span>Adapter、任务契约与 verifier 资格检查</span><span>Agent 难度试验与故障归因</span><span>Human verdict 与版本化 index</span></div>
  </div>
  <div class="dark-panel">
    <div class="section-label">Harbor / execution</div>
    <h2>让运动员完成一次任务</h2>
    <div class="stage-stack"><span>创建固定环境，交付 solver-visible 输入</span><span>Agent 使用工具，生成提交产物</span><span>将产物交给 separate verifier</span><span>记录 reward、原始指标与执行状态</span></div>
  </div>
</div>
<p class="mini" style="margin-top:17px">本次两项适配已验证右侧执行路径；正式收录仍须完成左侧的科学、难度与人工验收</p>

<!--
讲解：不要把harbor run成功与hm curate最终accept混为一谈。科学任务还需要明确estimand、访问条件、独立验证和足够难度。
来源：README.md How curation works 与 An index；docs/chipsff/REPORT.md Review boundary；docs/mlip-arena/REPORT.md Acceptance boundary。
-->

---
section: Steps
source: CHIPS-FF / MLIP Arena adaptation reports
---

<div class="kicker">Before / after · interactive</div>

# 接入增加了 agent 契约，也改变了测量对象

<p class="lede">选择来源，比较原始科学 workflow 与当前派生任务</p>

<ContractCompare />

<!--
操作：先选CHIPS-FF解释原始benchmark评测MLIP模型，再切MLIP Arena。两边native agent tasks都是0，新增的各1个任务必须叫derived workflow。
强调：没有把源项目改造成原生agent benchmark，没有复现完整leaderboard。源workflow调用数、paper perspectives和agent任务数不能互相替代。
来源：docs/chipsff/REPORT.md；docs/mlip-arena/REPORT.md。
-->

---
section: Steps
source: task.toml / instruction.md / separate verifier implementations
---

<div class="kicker">A reusable task contract</div>

# 每项任务都要回答同样的六个问题

<div class="contract-grid">
<div><b>01</b><h2>Goal</h2><p>科学目标是什么？<br>固定模型复现或开放式求解</p></div>
<div><b>02</b><h2>Inputs</h2><p>哪些结构、数据与模型？<br>版本、哈希、可见范围</p></div>
<div><b>03</b><h2>Environment</h2><p>允许用什么工具？<br>CPU、内存、网络和时间</p></div>
<div><b>04</b><h2>Submission</h2><p>交什么文件？<br>目录、格式和精度</p></div>
<div><b>05</b><h2>Verifier</h2><p>怎样独立判定？<br>可信 reference 与容差</p></div>
<div><b>06</b><h2>Claim scope</h2><p>结果能说明什么？<br>记录、物种与评测层级</p></div>
</div>

<!--
讲解：统一接口不等于统一科学定义。schema可以相同，单位、物理量和独立验证方法必须保留。
具体：CHIPS用/app/artifacts，MLIP用/app/output；两者都必须声明task-level artifact transfer。
来源：tasks/chipsff/mlearn-ge169-mace/task.toml与instruction.md；tasks/mlip-arena/homonuclear-cu2-mace-mp对应文件。
-->

---
section: Steps
source: Harbor task instructions / local Harbor CLI help
---

<div class="kicker">Who is the athlete?</div>

# 运动员是 agent 配置，MACE 是固定计算器

<div class="athlete-diagram">
  <div class="athlete-box"><small>被测对象</small><h2>Agent athlete</h2><p>Model + harness/version<br>Prompt + tools<br>Time / token / compute budget</p></div>
  <div class="interaction-line"><b>读输入 · 写代码 · 执行</b><span>提交文件</span></div>
  <div class="environment-box"><small>任务内工具与资产</small><h2>Frozen environment</h2><p>ASE / CHIPS-FF / source analyzer<br>固定 MACE checkpoint<br>结构、输出格式与资源上限</p></div>
</div>
<div class="two-col" style="margin-top:24px">
 <p><b>Oracle</b> 执行参考方案，是正控<br><b>No-op / malformed</b> 测试拒收路径</p>
 <p><b>Human</b> 可按同一可见契约手动操作<br><span class="mini">手动协议为拟议设计，尚无本案例 human trial</span></p>
</div>

<!--
讲解：换agent时不随意换checkpoint或数据。否则比较不清楚究竟是agent执行能力、模型物理能力还是不同信息条件造成差异。
当前CHIPS和MLIP只有正负控，没有真实竞技agent成绩。不能把oracle1当作Codex成功率。
来源：tasks下instruction.md、reference solution；docs/presentations/harbor-materials-demo/EVIDENCE.md runner审查。
-->

---
section: Steps
source: Task instructions / recorded Harbor receipts
---

<div class="kicker">End-to-end case · interactive replay</div>

# 跟随一项任务，走完输入到验收

<p class="lede">切换任务与 actor，再逐步查看契约、动作、文件交接和评分</p>

<BenchmarkPipeline />

<!--
演示约3分钟：CHIPS agent路径逐步点到artifact handoff和verifier，强调DFT targets可见，因此此任务衡量固定workflow复现。切MLIP解释618点构型、需要提交曲线及metrics。最后切human，说明这是拟议手动路径，不展示不存在的真实human trace。
浏览器的步骤解释来自现有instructions和receipts，不是实时容器执行或一次新的agent run。
来源：tasks/chipsff/mlearn-ge169-mace/instruction.md；tasks/mlip-arena/homonuclear-cu2-mace-mp/instruction.md；两项REPORT与verification receipts。
-->

---
section: Steps
source: JARVIS MLearn v2 (CC BY 4.0) / CHIPS-FF derived Ge-169 Oracle / workflow caption
---

<div class="kicker">CHIPS-FF / observed output</div>

# Ge-169：复现一个结构的力和应力计算

<div class="evidence-split">
 <img src="/evidence/chipsff-workflow.png" alt="Ge-169 force component parity and six unique stress components from recorded Harbor oracle" />
 <div class="result-rail"><span class="status">Measured · one structure</span><h2>12 atoms</h2><p>固定 MACE-MP-0 medium<br>36 个力分量，9 个应力条目</p><strong>0.085283</strong><small>Force MAE / eV Å⁻¹</small><strong>0.557793</strong><small>Stress MAE / GPa</small><p class="mini">图中展示 6 个对称唯一应力项<br>源指标仍计算全部 9 项</p></div>
</div>
<div class="callout">这是 Oracle 的一次固定 workflow 输出；单结构 MAE 不支持模型排名、总体误差或 agent 泛化结论</div>

<!--
讲解：非零MAE与reward1可以同时成立。科学误差相对于DFT，workflow reward相对于固定模型的可信输出。图示6个stress项仅为了避免重复展示，评分遵循source row-major9项。
图使用现有通过QA的原图，不重新绘制或修改科学数据。实际Oracle force0.0852831549，stress0.5577934199111112。
来源：docs/chipsff/derived_workflow/evidence/harbor_oracle/verifier-evaluation.json；docs/chipsff/figures/workflow/caption.md；REPORT.md。
-->

---
section: Steps
source: MLIP Arena derived-cu2 reference run / curve figure caption
---

<div class="kicker">MLIP Arena / observed output</div>

# Cu₂：交付完整曲线，再验证源分析指标

<div class="evidence-split">
 <img src="/evidence/mlip-cu2.png" alt="Recorded Cu2 MACE potential energy and radial force versus distance, 618 samples" />
 <div class="result-rail"><span class="status">Measured · one element pair</span><h2>618 frames</h2><p>Cu–Cu 距离 1.188–7.378 Å<br>固定 MACE-MP(M)，CPU float32</p><strong>16 fields</strong><small>13 个数值 + 3 个身份字段</small><strong>−3.129688</strong><small>采样最低能量 / eV</small><p class="mini">采样最小值位置 2.241404 Å<br>没有 DFT 对照或不确定性估计</p></div>
</div>
<div class="callout">Verifier 重新计算固定模型的输出；几何、能量、力和 metrics 都必须符合任务契约</div>

<!--
讲解：这条能量曲线是真实存证输出，但不是Cu2真实物理的验证。没有DFT对照，也没有多模型排名。
径向力定义投影到atom1指向atom2的方向，正值表示atom2远离atom1。曲线最小值是采样最小值，不是高精度优化平衡键长声明。
来源：docs/mlip-arena/REPORT.md；derived-cu2/reference-run/verification.json；derived-cu2/figure-caption.md。
-->

---
section: Steps
source: Independent verifiers / positive and negative control receipts
---

<div class="kicker">Scoring / interactive</div>

# Reward 验工作流，科学指标描述计算结果

<p class="lede">选择任务和存证控制实验，查看判分路径与具体拒收原因</p>

<ScoreExplorer />

<!--
操作：CHIPS oracle查看force/stress指标和reward1。切nop、malformed说明负控应被拒绝。切MLIP，说明618帧和16字段。任何what-if调节都属于教学模拟，不增加真实实验数。
为什么不能用MAE越小越高分：当前任务是复现固定checkpoint，不是让agent选最好MLIP。允许改变模型会改变任务与比较对象。
来源：两个tasks/tests下verifier；CHIPS harbor_oracle/harbor_noop/harbor_malformed；MLIP validation-receipt.json。
-->

---
section: Steps
source: Harbor 0.26.0 CLI help / task instructions / recorded run receipts
---

<div class="kicker">From explanation to execution</div>

# 换入真实运动员，需要固定配置后重新运行

<div class="two-col command-columns">
 <div><h2>已执行：正控链路</h2><pre><code>uv run harbor run \
  -p tasks/mlip-arena/homonuclear-cu2-mace-mp \
  -a oracle -n 1</code></pre><p>参考方案验证环境和评分器<br>查看 job / trial / verifier receipt</p></div>
 <div><h2>待执行：Agent pilot</h2><pre><code>uv run harbor run \
  -p tasks/mlip-arena/homonuclear-cu2-mace-mp \
  -a codex -m MODEL_ID -n 1 -k 1</code></pre><p>先冻结 model、harness、prompt / tools 和预算<br>再做独立试验，保留完整 trace</p></div>
</div>
<div class="callout">这里给出等价任务调用与待执行模板。<code>-n</code> 是并发数，<code>-k</code> 是尝试次数；认证、Docker profile 和 provider 连接需先配置</div>
<p class="mini" style="margin-top:14px">科学容器 runtime offline；agent provider 连接是独立配置。浏览器按钮不发起外部计算或付费调用</p>

<!--
讲解：左侧是对tracked task的等价调用，不是原始receipt完整shell命令。原始MLIP run用了generated目录和显式DOCKER_HOST/DOCKER_CONFIG，完整命令见runbook及源report。
真实agent pilot当前尚未在这两个任务执行，MODEL_ID是占位符。human手动终端协议也需另行定义，没有harbor -a human的已验证实现。
来源：docs/mlip-arena/REPORT.md Reproduction commands；本地.venv/bin/harbor run --help；EVIDENCE.md。
-->

---
section: Steps
source: Harbor-Master README / source-fit and adaptation contracts
---

<div class="kicker">Admission remains a separate decision</div>

# 跑通之后，还要证明任务值得被收录

<div class="admission-track">
 <div class="done"><b>1</b><h2>Contract</h2><p>明确范围与产物<br>固定环境和 verifier</p><small>两项派生任务已交付</small></div>
 <div class="done"><b>2</b><h2>Controls</h2><p>Oracle 通过<br>空 / 坏产物被拒收</p><small>已有实测 receipts</small></div>
 <div><b>3</b><h2>Difficulty</h2><p>真实 agent 有效试验<br>任务难度与价值判断</p><small>两项任务待做</small></div>
 <div><b>4</b><h2>Acceptance</h2><p>权利 / 维护与人工审阅<br>owner verdict / index</p><small>尚未正式收录</small></div>
</div>
<div class="callout">Harbor-Master 当前难度流程使用 worker / frontier 有效试验；基础执行任务也可能适合作为诊断集，需由 owner 明确定位</div>

<!--
讲解：README中worker两次都成功可能判太简单，frontier最多六个有效机会、至多三次pass等具体规则属于当前实现，不应拿本次oracle替代。没有有效试验的infra error不应变成科学难度。
源项目native agent任务数0依旧成立。派生任务的production/curation flags仍未放行。
来源：README.md How curation works；docs/chipsff/adaptation_contract.json；docs/mlip-arena/derived-cu2/benchmark-contract.json。
-->

---
section: News
source: PR #1 refreshed 2026-12-02 / retained validation receipts
---

<div class="kicker">News / current evidence</div>

# 已有两项可验收的派生 workflow

<table class="compact-table result-table">
<thead><tr><th>Evidence</th><th>CHIPS-FF / Ge-169</th><th>MLIP Arena / Cu₂</th></tr></thead>
<tbody><tr><td>Native agent tasks in source</td><td>0</td><td>0</td></tr><tr><td>Derived Harbor tasks delivered</td><td>1</td><td>1</td></tr><tr><td>Recorded control rewards</td><td>Oracle 1 / nop 0 / malformed 0</td><td>Oracle 1 / nop 0 / malformed 0</td></tr><tr><td>Measured scope</td><td>1 structure / 36 force + 9 stress</td><td>1 pair / 618 frames / 16 fields</td></tr><tr><td>Agent success-rate study</td><td>待执行</td><td>待执行</td></tr></tbody>
</table>
<div class="pr-strip"><strong>PR #1 · Open</strong><span>可合并，尚未合并；17 项聚焦测试通过，CI checks 暂无结果</span><a href="https://github.com/Open-SSI/harbor-master/pull/1" target="_blank">查看 PR ↗</a></div>
<p class="mini" style="margin-top:16px">快照：2026-12-02。测试与 receipts 证明集成路径；不代表源作者、领域专家或 index owner 的人工签字</p>

<!--
讲解：17 tests是PR既有验证receipt，制作演示不重新做科学计算。PR API在2026-12-02读取state open/merged false/mergeable true，head50c955c。
来源：https://github.com/Open-SSI/harbor-master/pull/1；两个REPORT与控制实验receipts。CI为远端snapshot，后续可能变化。
-->

---
section: News
source: AutoMat phase2/RESULTS.md / evidence/agent-0009
---

<div class="kicker">AutoMat / a complementary case</div>

# AutoMat 已有选定任务的真实 agent 可行性证据

<p class="lede">它测试论文结果复现，补充了两个固定 MLIP workflow 之外的任务类型</p>

<table class="compact-table result-table"><thead><tr><th>Selected task</th><th>Scientific target</th><th>Observed result</th></tr></thead><tbody><tr><td>0009</td><td>Class-1 F1</td><td>0.7167854828，按原目标取两位为 0.72</td></tr><tr><td>0053</td><td>Gaussian / WERCS R² ordering</td><td>0.987042 / 0.950764，48,406 rows</td></tr><tr><td>0069</td><td>Complete phase-set accuracy</td><td>4,468 / 4,933 = 0.905737</td></tr></tbody></table>
<div class="two-col" style="margin-top:25px"><p><b>已有：</b>选定任务真实 Codex attempt 与隔离回放<br><span class="mini">代码回放验证可复现性，不增加自主试验样本数</span></p><p><b>边界：</b>单次、选定成功案例<br><span class="mini">尚不支持 AutoMat 总体成功率或跨领域排名</span></p></div>

<!--
讲解：0009、0053、0069覆盖不同论文任务，但共享作者和数据谱系限制独立性。原始AutoMat是gated + LLM judge。public-source-preview提供匿名build、数值verifier，改变信息设置，必须另命名。
0053与0069均为固定gpt-6-astra/Codex0.170.0的一次成功尝试，选择和预算详见phase2 contract，不把本页三条结果当代表性成功率。
来源：docs/automat/phase2/RESULTS.md；docs/automat/CURRENT_STATE.md的historical selected numerical evidence。
-->

---
section: News
source: AutoMat phase4/README.md / terminal-outcome.json
---

<div class="kicker">AutoMat / latest terminal outcome</div>

# 长任务超时，科学验收继续保持 HOLD

<div class="two-col" style="margin-top:22px"><div class="panel"><span class="status">Observed · job 2392017</span><h2 style="margin-top:16px">24h TIMEOUT</h2><div class="metric">8,745 <small>/ 15,000 epoch records</small></div><div class="schedule-bar"><span style="width:58.3%"></span></div><p>五个完整 fold + 第六 fold 的部分记录<br>完整十折矩阵缺失，58.3% 仅指日志记录比例</p></div><div class="panel"><span class="status">Scientific acceptance</span><h2 style="margin-top:16px">Original RMSE · HOLD</h2><p>源代码的 MSE / minibatch 语义<br>与论文 RMSE 声明存在冲突</p><p>已有部分 checkpoint 可读性证据<br>尚无完整轨迹恢复或全量 evaluator parity</p></div></div>
<div class="callout">Owner 的设计要求：将超时、资源不足、产物缺失与科学失败分开记录；重跑前先冻结资源、I/O 和恢复计划</div>

<!--
讲解：较早CURRENT_STATE仍写RUNNING，本页以phase4最新terminal为准。Slurm没有记录OOM，不能因为RSS接近8GiB就声称OOM。peakRSS8386412KiB，request8388608KiB。高I/O/observability gaps是观察，不是已证实的单一原因。
下一次完整执行需要新的资源与I/O契约。现在没有自动重试，不修改源科学代码，不将部分运行算作完整复现。
来源：docs/automat/phase4/README.md；phase4/terminal-outcome.md、terminal-outcome.json；checkpoint-partial-report.md。
-->

---
section: Roadmap
source: Both friction logs / AutoMat phase4 terminal report
---

<div class="kicker">Friction becomes reusable infrastructure</div>

# 把这次踩到的坑，变成下一次的检查项

<table class="compact-table challenge-table"><thead><tr><th>Challenge</th><th>Observed lesson</th><th>Reusable response</th></tr></thead><tbody><tr><td>任务语义不匹配</td><td>科学模型 benchmark 没有原生 agent task</td><td>Source-fit gate + derived contract</td></tr><tr><td>产物交接失败</td><td>独立 verifier 初次看不到 solver 输出</td><td>Task-level artifact transfer 检查</td></tr><tr><td>数据 / 依赖漂移</td><td>Stress 3×3 / Voigt-6、Torch checkpoint 加载变化</td><td>版本 / 哈希固定与窄范围兼容修复</td></tr><tr><td>指标与失败混淆</td><td>RMSE / MSE 冲突，timeout 不能解释为科学失败</td><td>单位与聚合审计 + failure taxonomy</td></tr><tr><td>访问与发布限制</td><td>可下载、可运行与可再分发是不同条件</td><td>Rights / release / membership 单独验收</td></tr></tbody></table>

<!--
讲解：前面四个修复不是普适科学结论，却是可复用的接入能力。CHIPS license metadata歧义未解决，不把记录notice当作法律许可。Torch shim只针对已知official checkpoint，不加载solver提交pickle。
来源：docs/chipsff/FRICTION_LOG.md；docs/mlip-arena/friction-log.md；docs/automat/phase2/RESULTS.md；phase4/README.md。
-->

---
section: Roadmap
---

<div class="kicker">Owner proposal / intake rubric</div>

# 收录先过硬门槛，再比较评测价值

<div class="two-col rubric-columns"><div class="panel"><h2>Hard gates · 缺一项就 HOLD</h2><ul><li>来源、访问、权利和维护责任清楚</li><li>可执行 agent 任务，物理量与目标明确</li><li>可信独立 verifier，正 / 负控合格</li><li>泄漏、篡改、资源和可复现性检查</li><li>真实难度试验与所需人工 verdict</li></ul></div><div class="panel"><h2>Quality profile · 保留多个维度</h2><ul><li>科学覆盖：材料、性质、workflow 谱系</li><li>Agentic depth：规划、编码、诊断、恢复</li><li>验证能力：负控拒收与误接受风险</li><li>可靠性：有效机会、重跑差异与置信区间</li><li>成本：时间、tokens、CPU / GPU 和维护</li></ul></div></div>
<div class="callout">提议：关键 gate 的失败不能被其他维度的高分抵消。当前尚未实施一套跨 benchmark 的总分制</div>

<!--
讨论：哪些检查必须由人做？owner可以维护rubric，但科学审查、source-author解释、rights release和正式index verdict有不同权威，不能把agent检查当人类签字。
本页为owner proposal，不是假称已实现政策。现有SOP可作为实现起点。
来源：docs/benchmark-adaptation-sop.md；本次EVIDENCE.md proposed intake rubric。
-->

---
section: Roadmap
---

<div class="kicker">Owner proposal / shared result envelope</div>

# 统一运行与证据接口，保留科学指标的原义

<div class="envelope-diagram">
 <div class="envelope-sources"><span>CHIPS-FF<small>eV/Å · GPa</small></span><span>MLIP Arena<small>曲线与源分析指标</small></span><span>AutoMat<small>F1 · R² · accuracy</small></span></div>
 <div class="envelope-core"><h2>Common envelope v1</h2><div><span>Task / version / source pins</span><span>Actor / tools / budget</span><span>Input / output schema</span><span>Verifier / success rule</span><span>Status / failure class</span><span>Raw metrics / units / scope</span><span>Provenance / receipts</span><span>Access / release / review</span></div></div>
</div>
<div class="callout">比较 agent 时报告分任务族的成功率、样本数和成本。跨族汇总需预注册权重与缺失规则；eV/Å、GPa 和 F1 各自保留</div>

<!--
讲解：共通的是envelope和操作语义，不把不同单位数值归一化后随意相加。成功率也依赖任务分布、难度和预算，未来必须按族分层。
failure taxonomy proposal：valid_scientific_pass、valid_scientific_fail、infra_error、censored_timeout、invalid_submission、not_evaluated。最终枚举需和runner语义对齐。
来源：EVIDENCE.md Proposed unification；README和task.toml启发，尚未落地schema v1。
-->

---
section: Roadmap
---

<div class="kicker">Owner proposal / generalization</div>

# 泛化需要留出的任务分布，以及新的有效试验

<p class="lede">选择评测轴，查看如何从两个 smoke workflow 设计下一版 eval suite</p>

<CoverageExplorer />

<!--
操作：逐个切换材料、任务、工具故障、预算或agent等可用轴。强调矩阵为规划，不是已经跑出的热图。冻结测试集、按科学谱系划分，避免近重复材料和共享paper lineage泄漏。
分清两种泛化：agent能否执行未见workflow，与MLIP能否物理外推。当前固定MACE工作流没有广泛测量任何一种。
计划可用leave-one-source-family-out评测适配方法本身，进一步测Harbor-Master能否用更少人工/成本适配新benchmark。需预注册、独立验收与干预对照。
来源：EVIDENCE.md generalization plan，owner proposal。
-->

---
section: Roadmap
---

<div class="kicker">Expected contribution / owner perspective</div>

# 贡献可以落在三个可检验的交付物上

<div class="contribution-rows"><div><b>01</b><h2>Domain contract & adapters</h2><p>统一契约与 conformance 检查<br>保留每项科学任务的测量对象</p><small>验收：新 benchmark 能按同一流程接入</small></div><div><b>02</b><h2>Evidence & evaluation suite</h2><p>真实运动员试验、独立 verifier<br>物理量审计与资源故障分类</p><small>验收：每项结论有可回放证据与边界</small></div><div><b>03</b><h2>Generalization study</h2><p>科学谱系 holdout 与 agent / budget 比较<br>验证接入方法在未见来源上的迁移</p><small>验收：预注册指标、独立验收与成本报告</small></div></div>
<p class="mini" style="margin-top:18px">当前已有两项派生 workflow、共享 authoring guide 与摩擦日志。泛化研究和正式 index 收录是后续工作</p>

<!--
讲解：明确区分已有工程贡献和拟议研究贡献。我的scope是domain contract、adapter qualification、evidence和study设计，不替其他协作者承担生产/论文/领域review职责。
评估适配方法时可以比较人工接入时间、首次通过率、修复轮数、未见benchmark成功接入率，但目前没有这些对照数据，所以不画收益柱状图。
来源：docs/chipsff/REPORT.md；docs/mlip-arena/REPORT.md；src/harbor_master/skills/guides/adapt/derive-scientific-workflow.md；roadmap proposal。
-->

---
section: Roadmap
---

<div class="kicker">Dependency-based roadmap / proposal</div>

# 先冻结契约，再扩大运动员与科学覆盖

<div class="roadmap-rows"><div class="complete"><b>M0</b><h2>Evidence demo</h2><p>两项回放、评分与 AutoMat 教训</p><small>现有证据</small></div><div><b>M1</b><h2>Contract v1</h2><p>Envelope、故障语义、准入表与 conformance</p><small>出口：两个 adapter 共用契约且语义无损</small></div><div><b>M2</b><h2>Athlete pilot</h2><p>冻结 agent / harness / budget，重复正负控</p><small>出口：有效试验 trace 与明确分母</small></div><div><b>M3</b><h2>Coverage & holdout</h2><p>更多结构 / 性质 / calculator，预注册分组</p><small>出口：泄漏审计与未见任务评测</small></div><div><b>M4</b><h2>Admission & upkeep</h2><p>科学、权利、难度审核与版本维护</p><small>出口：所需人工 verdict 与 owner acceptance</small></div></div>
<p class="mini" style="margin-top:15px">按依赖推进，尚未承诺日历排期。真实试验依赖预算和 provider 配置；正式收录还依赖 rights、membership 与 task store</p>

<!--
讲解：M3可拆coverage pilot与held-out study。先完善最小契约，再多样化，否则扩展只会复制不同的错误语义。
AutoMat任何新完整运行单独冻结资源/I/O方案，保留timed-out attempt，不覆盖原证据。
来源：docs/presentations/harbor-materials-demo/STORY_AND_ROADMAP.md，提议计划。
-->

---
section: Discussion
---

<div class="kicker">Discussion / decisions needed</div>

# 下一步，先决定我们要收录哪一类能力

<div class="discussion-grid"><div><b>01 / Purpose</b><h2>诊断集，还是 frontier 难题？</h2><p>固定 workflow 适合验证执行可靠性<br>开放式科学任务需要更强语义与防泄漏设计</p></div><div><b>02 / Evidence</b><h2>什么证据足以支持科学结论？</h2><p>哪些性质要求独立数值重算？<br>哪些需要源作者或领域专家判断？</p></div><div><b>03 / Investment</b><h2>愿意为可信验收付出多少成本？</h2><p>Verifier 资源、长任务恢复和人工审阅<br>都要计入每项 benchmark 的维护预算</p></div><div class="discussion-action"><b>Proposed next action</b><h2>先做 M1 + 小规模 M2</h2><p>用两个现有任务冻结 contract v1<br>再获得真实运动员的第一批可审计轨迹</p></div></div>

<!--
收束：我希望确认领域scope和第一批任务定位，然后实现shared envelope与pilot protocol，而不是先承诺宏大的总榜单。可以讨论人类baseline，但须定义同信息与预算条件。
明确没有请求现场自动启动付费agent或新Slurm运行，本次交付只是slides和可回放demo。
-->

---
section: Appendix
source: CHIPS-FF verifier / recorded oracle evaluation
---

<div class="kicker">Appendix / CHIPS-FF scoring detail</div>

# CHIPS-FF 的通过规则是复现固定预测

<div class="two-col"><div class="panel"><h2>Submission checks</h2><ul><li>正确 ZIP 成员、单行记录与 Ge-169 ID</li><li>36 force + 9 stress 均为有限数</li><li>DFT targets 与固定 reference 一致</li><li>预测、重算 MAE、报告 MAE 均匹配</li></ul></div><div class="panel"><h2>Numerical tolerances</h2><p>Force：<code>|Δ| ≤ 1e−5 + 1e−5|reference|</code> eV/Å</p><p>Stress：绝对误差 ≤ <code>1e−4</code> GPa</p><p>MAE metric：绝对误差 ≤ <code>1e−7</code></p><p>DFT stress：kbar × 0.1 转为 GPa</p></div></div>
<div class="callout">Force MAE = 36 个绝对误差的均值；stress MAE = 9 个张量条目的绝对误差均值，非对角项在源定义中出现两次</div>
<p class="mini" style="margin-top:17px">Oracle 实测 MAE：0.0852831549 eV/Å，0.5577934199111112 GPa。Verifier 使用独立可信 reference，且不加载 solver-provided pickle</p>

<!--
备用：细讲source shape patch接受3x3或Voigt6，沿用源换算与比较路径。targets对solver可见，不能用此任务证明agent发现了未知科学结果。
来源：tasks/chipsff/mlearn-ge169-mace/tests/verify_submission.py、reference_predictions.json；instruction.md；docs/chipsff/derived_workflow/evidence/harbor_oracle/verifier-evaluation.json。
-->

---
section: Appendix
source: MLIP Arena verifier / reference-run/verification.json
---

<div class="kicker">Appendix / MLIP Arena scoring detail</div>

# MLIP Arena 同时检查曲线与分析结果

<table class="compact-table result-table"><thead><tr><th>Verifier layer</th><th>Contract</th><th>Recorded oracle</th></tr></thead><tbody><tr><td>Frame / identity</td><td>618 frames；Cu species、PBC、cell</td><td>618 / 618 frames</td></tr><tr><td>Geometry</td><td>2e−6 Å</td><td>Max error 9.98e−9 Å</td></tr><tr><td>Energy</td><td>1e−4 eV</td><td>Max error 0 eV</td></tr><tr><td>Force components</td><td>2e−4 eV/Å</td><td>Max error 5.00e−9 eV/Å</td></tr><tr><td>Source metrics</td><td>13 numeric + 3 identity fields</td><td>16 / 16 accepted</td></tr></tbody></table>
<div class="callout">数值 metrics 与提交曲线重算值比较，容差为 max(1e−6, 1e−6 × |expected|)；整数与身份字段要求精确匹配</div>
<p class="mini" style="margin-top:15px">这些微小误差是序列化 / 数值一致性证据，不是模型对 DFT 的物理误差</p>

<!--
来源：tasks/mlip-arena/homonuclear-cu2-mace-mp/tests/verify.py；docs/mlip-arena/derived-cu2/reference-run/verification.json；REPORT.md。
-->

---
section: Appendix
source: task.toml / reproduction commands / proposed human protocol
---

<div class="kicker">Appendix / execution checklist</div>

# 真实 E2E 运行前，冻结环境与信息条件

<div class="two-col"><div class="panel"><h2>Machine execution</h2><ul><li>Docker / Compose 可用，选择正确 profile</li><li>构建时下载并核对 checkpoint 哈希</li><li>Runtime 无网络，verifier 单独运行</li><li>CHIPS：2 CPU / 8 GiB / 900s agent budget</li><li>MLIP：2 CPU / 4 GiB / 1200s agent budget</li><li>Provider 认证与 runner 版本单独记录</li></ul></div><div class="panel"><h2>Human protocol · proposed</h2><ul><li>只给 solver 可见 inputs 与 instruction</li><li>人工终端使用相同工具与资源预算</li><li>保留操作日志、时长和提交产物</li><li>交给相同可信 verifier 判分</li><li>单独报告 human 信息与时间条件</li><li>当前没有已执行的 human baseline</li></ul></div></div>

<!--
原始MLIP调用显式DOCKER_CONFIG=.work/mlip-arena-docker-config及DOCKER_HOST=unix:///Users/yicao/.colima/automat/docker.sock。这些是历史profile，演示不自动启动或重配共享runtime。
来源：task.toml与源REPORT Reproduction commands。human checklist是设计提议，没有声称原生harbor human agent。
-->

---
section: Appendix
---

<div class="kicker">Appendix / evidence and design references</div>

# 每项结果都能回到原始契约与证据

<div class="two-col source-index"><div><h2>Scientific / integration evidence</h2><a href="https://github.com/Open-SSI/harbor-master/pull/1" target="_blank">PR #1 · adaptations and validation ↗</a><p>CHIPS-FF REPORT / FRICTION_LOG<br>derived_workflow/evidence/harbor_oracle</p><p>MLIP Arena REPORT / friction-log<br>derived-cu2/reference-run / validation-receipt</p><p>AutoMat phase2/RESULTS<br>phase4/README / terminal-outcome</p></div><div><h2>Interaction / visual references</h2><a href="https://github.com/TRI-AMDD/presentation-design" target="_blank">TRI-AMDD presentation-design ↗</a><p>Final presentation 的逐步揭露、案例切换<br>与可复用 stage / control 组件思路</p><a href="https://github.com/yicao-elina/RSI-Diagnosis-Tool" target="_blank">RSI-Diagnosis-Tool · JHU Slidev ↗</a><p>Heritage blue #002D72<br>Spirit blue #68ACE5，白底与克制排版</p></div></div>
<p class="mini" style="margin-top:20px">完整本地路径、命令、源引用与交互说明见随附 runbook。各页 presenter notes 保留详细来源和讲解提示</p>

<!--
材料证据：docs/presentations/harbor-materials-demo/EVIDENCE.md统一索引；制作与QA见README及qa报告。
设计参考：TRI-AMDD/presentation-design最终示例（通过已认证CLI读取）；JHU本地RSI-Diagnosis-Tool/slides/mof-pfas-mlip-briefing。
所有新计划明确为proposal；源作者、法律、领域专家与正式index owner审批没有由agent替代。
-->
