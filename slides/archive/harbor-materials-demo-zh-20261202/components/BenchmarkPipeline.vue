<script setup lang="ts">
import { computed, ref } from 'vue'
const props = withDefaults(defineProps<{ initialBenchmark?: 'chipsff' | 'mlip'; initialActor?: 'agent' | 'human' }>(), { initialBenchmark: 'chipsff', initialActor: 'agent' })
const baseUrl = import.meta.env.BASE_URL
const benchmark = ref(props.initialBenchmark)
const actor = ref(props.initialActor)
const step = ref(0)
const labels = ['选定任务', '冻结环境', '执行计算', '交付产物', '独立验证', '读取结果']
const isChips = computed(() => benchmark.value === 'chipsff')
const path = computed(() => isChips.value ? 'tasks/chipsff/mlearn-ge169-mace' : 'tasks/mlip-arena/homonuclear-cu2-mace-mp')
const frames = computed(() => {
  const manual = actor.value === 'human'
  const shared = isChips.value ? [
    { title: '读取 instruction，确认 Ge-169 的目标', body: '输入固定为 12 个 Ge 原子、MLearn v2 的一个记录。运动员负责完成 workflow，MACE 是任务里的固定计算器。', command: 'cat ' + path.value + '/instruction.md', files: '契约：36 个力分量，9 个应力项；不松弛结构' },
    { title: '依赖、模型和资源一并固定', body: '源 revision、MACE checkpoint SHA256 与依赖版本入包。solver 无网络，2 CPUs、8 GiB RAM，agent 时间上限 900 秒。', command: 'uv run harbor lint ' + path.value, files: 'task.toml · environment/Dockerfile · requirements.lock' },
    { title: manual ? '人通过终端执行同一计算' : 'agent 在容器终端调用计算工具', body: manual ? '拟议手动路径：由人读取输入并运行同一 workflow，保持数据、模型、工具与预算约束。尚无该路径的执行成绩。' : '已存证的正控通过 solve.sh 执行这个命令。真实 agent 需要自行遵循任务指令；当前记录不构成竞争 agent 的成绩。', command: 'python /app/workflow/run_mlearn.py', files: 'source analyzer 保留 MAE 约定；stress 输入形状补丁已记录' },
    { title: '产物通过 task artifacts 跨环境传递', body: '必须声明 artifacts=["/app/artifacts"]。仅在 solver 中写文件还不够，独立 verifier 必须能读取这份交付。', command: '/app/artifacts/\n  AI-MLFF-forces-mlearn_Ge-test-multimae.csv.zip\n  AI-MLFF-stresses-mlearn_Ge-test-multimae.csv.zip\n  mlearn_mace_job_info.json', files: '3 个文件；每个 CSV 恰好一行 Ge-169' },
    { title: 'verifier 检查参考值与提交一致性', body: '独立环境读取固定参考，对目标和预测分量逐一验证，并重算 MAE。格式缺失、非有限数、数值超差都会失败。', command: 'tests/verify_submission.py\n  parse → validate vectors → recompute MAE → reward', files: 'reference 不从 solver 的输出读取；不加载其 pickle' },
    { title: 'reward 与科学值分别报告', body: '存证 Oracle reward=1，no-op 与 malformed reward=0。力 MAE 0.0852831549 eV/Å，应力 MAE 0.5577934199 GPa。', command: '/logs/verifier/reward.txt\n/logs/verifier/evaluation.json', files: '正控跑通证明 verifier 路径；泛化能力还需要独立 agent trials' },
  ] : [
    { title: '读取 Cu₂ 的曲线任务契约', body: '固定 Cu–Cu 距离网格、非周期晶胞、MACE-MP(M) checkpoint。任务目标是复现源 workflow 的单条曲线。', command: 'cat ' + path.value + '/instruction.md', files: '618 个距离采样；1.188–7.378 Å' },
    { title: '冻结 CPU 运行环境与模型权重', body: '源 revision、checkpoint SHA256、ASE/Torch/MACE 版本入包。2 CPUs、4 GiB RAM、无 GPU、无运行时网络。', command: 'uv run harbor lint ' + path.value, files: 'agent 时间上限 1200 秒；verifier 300 秒' },
    { title: manual ? '人实现相同网格与 calculator 调用' : 'agent 读取 spec 并写计算脚本', body: manual ? '拟议手动路径：人读取相同 curve-spec，调用容器内同一模型，再向相同路径交付文件。尚未测量 human 成功率。' : '运动员需要生成 618 个结构、运行固定模型，并按源 analyzer 计算指标。已存证 Oracle 是参考解正控。', command: 'read /app/agent_view/curve-spec.json\nMACECalculator(..., device="cpu",\n  default_dtype="float32")', files: 'MACE 是固定计算工具；agent 才是待评的运动员' },
    { title: '交付完整轨迹和 analyzer 指标', body: '保留每帧 species、positions、cell、PBC、energy 与 forces。声明 /app/output 为 artifacts，交给独立 verifier。', command: '/app/output/\n  CuCu.extxyz   # 618 frames\n  metrics.json  # 13 numeric + 3 identity fields', files: '漏传 artifacts 会导致基础设施失败，不能解释成科学失败' },
    { title: '独立重算固定模型的参考曲线', body: 'verifier 自行构造输入与推理，不把提交值作为参考。逐帧检查几何、能量和力，并从提交轨迹重算所有指标。', command: 'geometry ≤ 2e-6 Å\nenergy   ≤ 1e-4 eV\nforce    ≤ 2e-4 eV/Å', files: '16 个字段匹配；指标数值容差 max(1e-6, 1e-6·|value|)' },
    { title: '完整性、数值复现与科学解释分开', body: 'Oracle reward=1，618/618 帧通过。no-op 因目录缺失失败，malformed 因仅交 1 帧失败。没有 DFT 对照或 agent 能力分布。', command: '/logs/verifier/reward.txt\nverification.json', files: 'Cu₂ 曲线复现；未建立原 MLIP Arena 排名 parity' },
  ]
  return shared
})
const current = computed(() => frames.value[step.value])
</script>

<template>
  <section class="pipeline" data-testid="benchmark-pipeline" @keydown.stop>
    <div class="toolbar">
      <div class="switch"><button v-for="b in (['chipsff','mlip'] as const)" :key="b" :class="{active:benchmark===b}" :aria-pressed="benchmark===b" :data-testid="`pipeline-${b}`" @click="benchmark=b">{{ b==='chipsff'?'CHIPS-FF':'MLIP Arena' }}</button></div>
      <div class="switch actor"><button v-for="a in (['agent','human'] as const)" :key="a" :class="{active:actor===a}" :aria-pressed="actor===a" :data-testid="`pipeline-${a}`" @click="actor=a">{{ a==='agent'?'Agent 路径':'Human 路径（拟议）' }}</button></div>
      <span class="replay">证据回放 / 非实时容器 <a :href="`${baseUrl}evidence/${benchmark}-instruction.md`" target="_blank" rel="noopener" data-testid="pipeline-contract">任务契约 ↗</a></span>
    </div>
    <nav class="steps" aria-label="执行阶段"><button v-for="(label,i) in labels" :key="label" :class="{selected:step===i, complete:step>i}" :aria-current="step===i?'step':undefined" :data-testid="`pipeline-step-${i}`" @click="step=i"><span>{{ String(i+1).padStart(2,'0') }}</span>{{ label }}</button></nav>
    <div class="detail" aria-live="polite">
      <div class="explanation"><div class="phase">STEP {{ step+1 }} / 6</div><h3>{{ current.title }}</h3><p>{{ current.body }}</p><div class="files">{{ current.files }}</div></div>
      <div class="terminal"><div class="terminal-head"><span></span><span></span><span></span><b>{{ step===5?'VERIFIER RESULT':'TASK WORKSPACE' }}</b></div><pre>{{ current.command }}</pre><div class="terminal-foot">{{ actor==='human'?'设计中的同契约手动执行路径':'基于 Oracle 存证的流程说明；真实运动员 trials 待执行' }}</div></div>
    </div>
    <div class="bottom"><span><b>运动员</b> = agent model + harness + prompt/tools + budget</span><div><button data-testid="pipeline-reset" @click="step=0">重置</button><button :disabled="step===0" data-testid="pipeline-prev" @click="step--">上一步</button><button :disabled="step===5" data-testid="pipeline-next" @click="step++">下一步 <span aria-hidden="true">→</span></button></div></div>
  </section>
</template>

<style scoped>
.pipeline{font:17px/1.45 "Helvetica Neue",Arial,sans-serif;color:#182d43;height:420px;width:100%}.toolbar{display:flex;gap:15px;align-items:center;margin-bottom:18px}.switch{display:flex;border:1px solid #cdd9e6;border-radius:3px;overflow:hidden}.switch button{background:white;color:#002d72;border:0;padding:7px 14px;font-size:14px;cursor:pointer}.switch button+button{border-left:1px solid #d6e0eb}.switch button.active{background:#002d72;color:white}.actor button.active{background:#dceaf7;color:#002d72}.replay{margin-left:auto;font-size:12px;color:#667b90;white-space:nowrap}.replay a{color:#315e89;margin-left:8px;text-decoration:underline;text-underline-offset:3px}.steps{display:grid;grid-template-columns:repeat(6,1fr);gap:5px;margin-bottom:22px}.steps button{display:flex;gap:9px;align-items:center;border:0;border-bottom:3px solid #d9e3ec;background:#fff;color:#718297;padding:9px 4px 12px;font-size:16px;cursor:pointer}.steps button span{font-size:13px}.steps button.selected{border-color:#002d72;color:#002d72;font-weight:700}.steps button.complete{border-color:#68ace5;color:#365d86}.detail{display:grid;grid-template-columns:1.03fr 1fr;gap:28px;min-height:227px}.phase{font-size:11px;letter-spacing:1.7px;color:#7190ae;margin-bottom:10px}h3{font-size:24px;color:#002d72;line-height:1.25;margin:0 0 13px}.explanation p{margin:0;font-size:18px;line-height:1.5}.files{border-left:2px solid #68ace5;padding-left:12px;font-size:13px;line-height:1.4;color:#5c7287;margin-top:17px}.terminal{background:#08254c;color:#e5f1fc;border-radius:5px;position:relative;min-height:222px;overflow:hidden}.terminal-head{display:flex;align-items:center;gap:5px;border-bottom:1px solid #2d4566;padding:11px 14px}.terminal-head>span{height:6px;width:6px;border-radius:50%;background:#68ace5;opacity:.6}.terminal-head b{font-size:10px;letter-spacing:1.5px;margin-left:9px;color:#b3cee8;font-weight:500}pre{margin:20px 18px;font:13px/1.7 ui-monospace,Menlo,monospace;white-space:pre-wrap;overflow-wrap:anywhere}.terminal-foot{position:absolute;bottom:10px;left:18px;right:15px;color:#98b8d9;font-size:11px}.bottom{display:flex;align-items:center;justify-content:space-between;border-top:1px solid #dae4ed;margin-top:19px;padding-top:11px;font-size:13px;color:#64788d}.bottom b{color:#002d72}.bottom button{background:#f0f6fc;border:1px solid #d7e4f0;padding:5px 12px;color:#002d72;margin-left:7px;cursor:pointer;font-size:13px}.bottom button:disabled{opacity:.35;cursor:default}button:focus-visible{outline:3px solid #68ace5;outline-offset:2px}
</style>
