<script setup lang="ts">
import { computed, ref } from 'vue'
const props = withDefaults(defineProps<{ initialBenchmark?: 'chipsff' | 'mlip' }>(), { initialBenchmark: 'chipsff' })
const benchmark = ref(props.initialBenchmark)
const data = computed(() => benchmark.value === 'chipsff' ? {
  name: 'CHIPS-FF', subject: 'Ge-169 / 12 atoms',
  before: [ ['Subject', 'Pretrained MLIPs and material properties'], ['Entry point', 'Configuration files + MLearn analyzer'], ['Outputs', 'Force/stress comparisons and scientific figures'], ['Native agent tasks', '0; no agent submission or scoring contract'] ],
  after: [ ['Task unit', 'One derived Ge-169 workflow'], ['Entry point', 'instruction.md + offline container'], ['Submission', 'Two CSV ZIPs + job-info JSON'], ['Verifier', '36 force components; 9 stress entries; MAE'] ],
  boundary: 'One-structure workflow reproduction. Source force/stress conventions are retained; the stress-shape compatibility patch is documented.',
  source: 'docs/chipsff/REPORT.md · tasks/chipsff/mlearn-ge169-mace/'
} : {
  name: 'MLIP Arena', subject: 'Cu₂ / 618 frames',
  before: [ ['Subject', 'MLIP curves and physical behavior'], ['Entry point', 'Prefect flow + model calculator'], ['Outputs', 'Trajectories, curve metrics and model rankings'], ['Native agent tasks', '0; scientific workflows lack an agent task contract'] ],
  after: [ ['Task unit', 'One derived Cu₂ curve workflow'], ['Entry point', 'instruction.md + fixed grid and model'], ['Submission', 'CuCu.extxyz + metrics.json'], ['Verifier', '618 frames: geometry, energy, forces; 16 fields'] ],
  boundary: 'Fixed-model curve reproduction. Source analyzer conventions are retained; no DFT reference or original leaderboard parity is established.',
  source: 'docs/mlip-arena/REPORT.md · tasks/mlip-arena/homonuclear-cu2-mace-mp/'
})
</script>

<template>
  <section class="contract" data-testid="contract-compare" @keydown.stop>
    <nav class="tabs" aria-label="Choose a benchmark">
      <button v-for="b in (['chipsff', 'mlip'] as const)" :key="b" :aria-pressed="benchmark === b" :class="{ active: benchmark === b }" :data-testid="`contract-${b}`" @click="benchmark = b">{{ b === 'chipsff' ? 'CHIPS-FF' : 'MLIP Arena' }}</button>
      <span class="context">{{ data.subject }}</span>
    </nav>
    <div class="comparison">
      <article>
        <header><span class="number">01</span><h3>Before</h3><span class="descriptor">Source scientific evaluation</span></header>
        <dl><div v-for="row in data.before" :key="row[0]"><dt>{{ row[0] }}</dt><dd>{{ row[1] }}</dd></div></dl>
      </article>
      <div class="bridge" aria-hidden="true"><span>Adapt</span><svg viewBox="0 0 60 24"><path d="M2 12H54M45 3L55 12 45 21" fill="none" stroke="currentColor" stroke-width="2"/></svg></div>
      <article class="after">
        <header><span class="number">02</span><h3>After</h3><span class="descriptor">Derived Harbor workflow</span></header>
        <dl><div v-for="row in data.after" :key="row[0]"><dt>{{ row[0] }}</dt><dd>{{ row[1] }}</dd></div></dl>
      </article>
    </div>
    <p class="boundary"><b>Scope</b>{{ data.boundary }}</p>
    <div class="provenance">Source: {{ data.source }}</div>
  </section>
</template>

<style scoped>
.contract{font:18px/1.4 "Helvetica Neue",Arial,sans-serif;color:#142638;width:100%;height:430px}.tabs{display:flex;align-items:center;gap:8px;margin-bottom:20px}.tabs button{padding:7px 17px;border:1px solid #cbd8e6;background:#fff;color:#002d72;border-radius:3px;font-size:15px;font-weight:600;cursor:pointer}.tabs button.active{background:#002d72;color:#fff;border-color:#002d72}.tabs button:focus-visible{outline:3px solid #68ace5;outline-offset:3px}.context{margin-left:auto;color:#667a8e;font-size:15px}.comparison{display:grid;grid-template-columns:1fr 80px 1fr;align-items:center}.comparison article{border-top:2px solid #a7bacd}.comparison article.after{border-color:#002d72}header{display:flex;align-items:center;gap:12px;padding:14px 0}h3{margin:0;color:#002d72;font-size:23px}.number{font-size:14px;color:#6f849a}.descriptor{font-size:14px;margin-left:auto;color:#607386}dl{margin:0}dl>div{display:grid;grid-template-columns:112px 1fr;border-top:1px solid #dbe4ed;padding:11px 0;gap:12px;min-height:49px}dt{color:#6a7d8f;font-size:15px}dd{margin:0;font-size:17px;font-weight:500}.bridge{color:#68ace5;text-align:center;font-size:12px;padding:10px}.bridge svg{width:56px;margin-top:8px}.boundary{margin:18px 0 7px;padding:12px 16px;border-left:3px solid #68ace5;background:#f0f6fc;font-size:16px}.boundary b{color:#002d72;margin-right:14px}.provenance{font-size:12px;color:#6c7b8a}
</style>
