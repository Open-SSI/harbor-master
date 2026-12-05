<script setup lang="ts">
import { computed, ref } from 'vue'
const props = withDefaults(defineProps<{ initialBenchmark?: 'chipsff' | 'mlip' }>(), { initialBenchmark: 'chipsff' })
const benchmark = ref(props.initialBenchmark)
const data = computed(() => benchmark.value === 'chipsff' ? {
  name: 'CHIPS-FF', subject: 'Ge-169 / 12 atoms',
  before: [ ['被评对象', '预训练 MLIP 与材料性质'], ['入口', '配置文件 + MLearn analyzer'], ['产物', '力与应力比较文件、科学图表'], ['原生 agent task', '0；没有 agent 提交与评分契约'] ],
  after: [ ['任务单元', '1 个派生 Ge-169 workflow'], ['入口', 'instruction.md + 离线容器'], ['提交契约', '2 个 CSV ZIP + job-info JSON'], ['独立 verifier', '36 个力分量、9 个应力项与 MAE'] ],
  boundary: '新增的是单结构 workflow 复现任务。保留源力/应力计算约定，显式记录 stress shape 兼容补丁。',
  source: 'docs/chipsff/REPORT.md · tasks/chipsff/mlearn-ge169-mace/'
} : {
  name: 'MLIP Arena', subject: 'Cu₂ / 618 frames',
  before: [ ['被评对象', 'MLIP 的曲线与物理行为'], ['入口', 'Prefect flow + model calculator'], ['产物', '结构轨迹、曲线指标与模型排名'], ['原生 agent task', '0；科学 workflow 不等于 agent task'] ],
  after: [ ['任务单元', '1 个派生 Cu₂ curve workflow'], ['入口', 'instruction.md + 固定网格/模型'], ['提交契约', 'CuCu.extxyz + metrics.json'], ['独立 verifier', '618 帧几何/能量/力 + 16 个字段'] ],
  boundary: '新增的是固定模型曲线复现任务。保留源 analyzer 约定，没有 DFT 参考，未复现原排行榜。',
  source: 'docs/mlip-arena/REPORT.md · tasks/mlip-arena/homonuclear-cu2-mace-mp/'
})
</script>

<template>
  <section class="contract" data-testid="contract-compare" @keydown.stop>
    <nav class="tabs" aria-label="选择 benchmark">
      <button v-for="b in (['chipsff', 'mlip'] as const)" :key="b" :aria-pressed="benchmark === b" :class="{ active: benchmark === b }" :data-testid="`contract-${b}`" @click="benchmark = b">{{ b === 'chipsff' ? 'CHIPS-FF' : 'MLIP Arena' }}</button>
      <span class="context">{{ data.subject }}</span>
    </nav>
    <div class="comparison">
      <article>
        <header><span class="number">01</span><h3>接入前</h3><span class="descriptor">源项目的科学评测</span></header>
        <dl><div v-for="row in data.before" :key="row[0]"><dt>{{ row[0] }}</dt><dd>{{ row[1] }}</dd></div></dl>
      </article>
      <div class="bridge" aria-hidden="true"><span>契约化</span><svg viewBox="0 0 60 24"><path d="M2 12H54M45 3L55 12 45 21" fill="none" stroke="currentColor" stroke-width="2"/></svg></div>
      <article class="after">
        <header><span class="number">02</span><h3>接入后</h3><span class="descriptor">Harbor 派生 workflow</span></header>
        <dl><div v-for="row in data.after" :key="row[0]"><dt>{{ row[0] }}</dt><dd>{{ row[1] }}</dd></div></dl>
      </article>
    </div>
    <p class="boundary"><b>解释边界</b>{{ data.boundary }}</p>
    <div class="provenance">来源：{{ data.source }}</div>
  </section>
</template>

<style scoped>
.contract{font:18px/1.4 "Helvetica Neue",Arial,sans-serif;color:#142638;width:100%;height:390px}.tabs{display:flex;align-items:center;gap:8px;margin-bottom:20px}.tabs button{padding:7px 17px;border:1px solid #cbd8e6;background:#fff;color:#002d72;border-radius:3px;font-size:15px;font-weight:600;cursor:pointer}.tabs button.active{background:#002d72;color:#fff;border-color:#002d72}.tabs button:focus-visible{outline:3px solid #68ace5;outline-offset:3px}.context{margin-left:auto;color:#667a8e;font-size:15px}.comparison{display:grid;grid-template-columns:1fr 80px 1fr;align-items:center}.comparison article{border-top:2px solid #a7bacd}.comparison article.after{border-color:#002d72}header{display:flex;align-items:center;gap:12px;padding:14px 0}h3{margin:0;color:#002d72;font-size:23px}.number{font-size:14px;color:#6f849a}.descriptor{font-size:14px;margin-left:auto;color:#607386}dl{margin:0}dl>div{display:grid;grid-template-columns:112px 1fr;border-top:1px solid #dbe4ed;padding:11px 0;gap:12px;min-height:49px}dt{color:#6a7d8f;font-size:15px}dd{margin:0;font-size:17px;font-weight:500}.bridge{color:#68ace5;text-align:center;font-size:12px;padding:10px}.bridge svg{width:56px;margin-top:8px}.boundary{margin:18px 0 7px;padding:12px 16px;border-left:3px solid #68ace5;background:#f0f6fc;font-size:16px}.boundary b{color:#002d72;margin-right:14px}.provenance{font-size:12px;color:#6c7b8a}
</style>
