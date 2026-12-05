<script setup lang="ts">
import { computed, ref } from 'vue'
type Axis = 'materials' | 'tasks' | 'failures' | 'budget'
const axis = ref<Axis>('materials')
const axes: {id:Axis;name:string;question:string;holdout:string;design:string;measure:string;confound:string;cells:string[]}[] = [
  {id:'materials',name:'Material split',question:'换一个材料家族，运动员还能完成任务吗？',holdout:'按化学家族 / 原型 / 元素组合分组留出',design:'先固定 source/model/tool 与评分契约，最后揭示未见结构。公开开发集与封存测试集按组分离。',measure:'报告每个 family 的成功率、宏平均与最差组；重复 trials 给出不确定性。',confound:'数据/模型训练污染和近重复结构，不能只用随机结构切分规避。',cells:['开发家族','未见原型','未见元素组合','跨来源数据']},
  {id:'tasks',name:'Task transfer',question:'学会复现一条曲线，能否迁移到另一种工作流？',holdout:'以 workflow family 为单位留出整个任务类型',design:'将性质评估、曲线分析、训练复现与诊断修复分开。测试集保留不同交互模式，避免只换输入文件。',measure:'报告任务族宏平均；保留原生科学量纲与每类 reward，不直接混加 MAE 和 RMSE。',confound:'固定脚本的可调用性会掩盖真正的规划能力，需要控制工具抽象层级。',cells:['性质推理','曲线分析','训练复现','诊断与修复']},
  {id:'failures',name:'Tool failure',question:'当工具和环境不顺利时，agent 能否定位并恢复？',holdout:'预先登记、可重放的故障类型，测试时封存注入位置',design:'分别设置干净环境和受控失败环境。只注入任务允许恢复的问题，完整保留失败归因和修复轨迹。',measure:'恢复率、额外调用/时间与最终科学有效性；基础设施故障单列，不塞进 agent 失败。',confound:'恢复若依赖外网或额外权限，就破坏与离线基线的预算可比性。',cells:['输入形状','依赖版本','artifact 传递','中断恢复']},
  {id:'budget',name:'Budget transfer',question:'相同预算下，哪种运动员更可靠？',holdout:'固定 CPU/GPU、wall time、token/tool budget 后重复试验',design:'先按任务层分桶，再比较同预算 agent。完整记录模型版本、harness、prompt 和计算开销。',measure:'成功率–成本曲线、time-to-valid-result 与最差组；超时作为预先定义的终态报告。',confound:'机器缓存、模型下载、verifier 重算开销需要单独记账。',cells:['小预算','标准预算','加倍预算','超时终态']},
]
const current = computed(() => axes.find(a => a.id === axis.value)!)
</script>

<template>
  <section class="coverage" data-testid="coverage-explorer" @keydown.stop>
    <div class="topline"><span class="proposal">PROPOSED EVALUATION DESIGN</span><span>尚未执行泛化评测；以下均为设计目标</span></div>
    <nav class="axes" aria-label="选择泛化维度"><button v-for="a in axes" :key="a.id" :aria-pressed="axis===a.id" :class="{active:axis===a.id}" :data-testid="`coverage-${a.id}`" @click="axis=a.id">{{ a.name }}</button></nav>
    <div class="content" aria-live="polite">
      <div class="design"><h3>{{ current.question }}</h3><div class="holdout"><span>留出单位</span><b>{{ current.holdout }}</b></div><p>{{ current.design }}</p><div class="caution"><b>需要控制</b>{{ current.confound }}</div></div>
      <div class="matrix-panel"><div class="matrix-title">任务族 × {{ current.name }} <small>评测蓝图</small></div><table><thead><tr><th></th><th v-for="cell in current.cells" :key="cell">{{ cell }}</th></tr></thead><tbody><tr v-for="(name,i) in ['CHIPS-FF 派生','MLIP Arena 派生','AutoMat 训练']" :key="name"><th>{{ name }}</th><td v-for="(cell,j) in current.cells" :key="cell"><span>待设计</span></td></tr></tbody></table><p class="matrix-note">已有 baseline：CHIPS-FF 与 MLIP Arena 各 1 个单例正控；泛化矩阵均待设计</p><div class="measure"><span>应报告</span><p>{{ current.measure }}</p></div></div>
    </div>
    <div class="principle"><b>共用协议</b><span>task / environment / submission / verifier / provenance</span><b>保留科学差异</b><span>单位、estimand、资源与适用边界</span></div>
  </section>
</template>

<style scoped>
.coverage{font:17px/1.45 "Helvetica Neue",Arial,sans-serif;height:390px;width:100%;color:#182d43}.topline{display:flex;justify-content:space-between;align-items:center;color:#6c7d8f;font-size:12px;margin-bottom:14px}.proposal{font-size:10px;letter-spacing:1.8px;color:#002d72;font-weight:600}.axes{display:flex;border-bottom:1px solid #d7e2ed;margin-bottom:22px;gap:20px}.axes button{border:0;border-bottom:3px solid transparent;background:white;color:#6a7e91;font-size:16px;padding:6px 4px 12px;cursor:pointer}.axes button.active{border-color:#002d72;color:#002d72;font-weight:700}.content{display:grid;grid-template-columns:.9fr 1.1fr;gap:35px;min-height:250px}.design h3{margin:0 0 15px;font-size:24px;line-height:1.3;color:#002d72}.holdout{display:flex;gap:11px;margin-bottom:14px;align-items:baseline}.holdout span{flex:none;color:#688096;font-size:13px}.holdout b{font-size:16px;font-weight:600}.design>p{font-size:17px;margin:0;line-height:1.5}.caution{border-left:2px solid #68ace5;padding-left:12px;font-size:13px;color:#667c91;line-height:1.5;margin-top:16px}.caution b{display:block;color:#315a82;margin-bottom:2px}.matrix-title{font-size:16px;color:#002d72;font-weight:600;margin-bottom:13px}.matrix-title small{float:right;font-weight:400;font-size:12px;color:#71869b}table{border-collapse:collapse;width:100%;font-size:12px}th{text-align:left;font-weight:500;white-space:nowrap}thead th{font-size:11px;color:#6b8195;border-bottom:1px solid #9cb8d2;padding:0 5px 10px}tbody th,tbody td{border-bottom:1px solid #dce5ee;padding:12px 5px}tbody th{font-size:12px;color:#315a82}td{text-align:center;color:#8594a3}td span{font-size:11px}.dev{color:#002d72;background:#e5f0fa;padding:4px 5px}.matrix-note{font-size:11px;color:#75899b;margin:8px 0 13px}.measure{background:#f0f6fc;padding:11px 14px}.measure span{font-size:11px;color:#4f769c}.measure p{font-size:14px;line-height:1.45;margin:3px 0 0}.principle{border-top:1px solid #d9e4ee;padding-top:13px;margin-top:16px;display:flex;gap:12px;align-items:center;font-size:12px;color:#6e8294}.principle b{color:#002d72;white-space:nowrap}.principle span:nth-child(2){margin-right:auto}button:focus-visible{outline:3px solid #68ace5;outline-offset:3px}
</style>
