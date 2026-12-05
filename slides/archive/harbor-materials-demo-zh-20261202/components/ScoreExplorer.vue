<script setup lang="ts">
import { computed, ref } from 'vue'
const props = withDefaults(defineProps<{ initialBenchmark?: 'chipsff' | 'mlip'; initialControl?: 'oracle' | 'nop' | 'malformed' }>(), { initialBenchmark: 'chipsff', initialControl: 'oracle' })
const baseUrl = import.meta.env.BASE_URL
const benchmark = ref(props.initialBenchmark)
const control = ref(props.initialControl)
const toleranceRatio = ref(0.8)
const chips = computed(() => benchmark.value === 'chipsff')
const pass = computed(() => control.value === 'oracle')
const gates = computed(() => chips.value ? [
  {name:'提交格式', rule:'2 个有效 CSV ZIP + job-info；单行 Ge-169', result: control.value==='nop'?'缺失 force archive':control.value==='malformed'?'文件不是 ZIP':'完整，格式通过'},
  {name:'分量核验', rule:'36 force + 9 stress；target 容差 1e−12', result: pass.value?'目标与 pinned 预测通过':'未进入此阶段'},
  {name:'数值与 MAE', rule:'force: 1e−5 + 1e−5·|ref|；stress: 1e−4 GPa', result: pass.value?'MAE 重算与 JSON 一致，容差 1e−7':'未进入此阶段'},
] : [
  {name:'提交格式', rule:'CuCu.extxyz + metrics.json；恰好 618 帧', result: control.value==='nop'?'提交目录缺失':control.value==='malformed'?'只提交 1 帧，要求 618 帧':'618/618 帧通过'},
  {name:'逐帧参考', rule:'geometry 2e−6 Å；energy 1e−4 eV；force 2e−4 eV/Å', result: pass.value?'几何、能量、力均通过':'未进入此阶段'},
  {name:'指标一致性', rule:'13 个数值 + name / method / npoints', result: pass.value?'16 个字段全部通过':'未进入此阶段'},
])
const stats = computed(() => chips.value ? [
  {value:'0.0852831549',unit:'eV/Å',name:'Force MAE vs DFT'},
  {value:'0.5577934199',unit:'GPa',name:'Stress MAE vs DFT'},
] : [
  {value:'0',unit:'eV',name:'最大能量差 vs 固定模型'},
  {value:'4.9977 × 10⁻⁹',unit:'eV/Å',name:'最大力分量差 vs 固定模型'},
])
const hypotheticalError = computed(() => (toleranceRatio.value * (chips.value ? 1e-4 : 1e-4)).toExponential(2))
</script>

<template>
  <section class="score" data-testid="score-explorer" @keydown.stop>
    <div class="toolbar">
      <div class="switch"><button v-for="b in (['chipsff','mlip'] as const)" :key="b" :aria-pressed="benchmark===b" :class="{active:benchmark===b}" :data-testid="`score-${b}`" @click="benchmark=b">{{ b==='chipsff'?'CHIPS-FF':'MLIP Arena' }}</button></div>
      <div class="switch"><button v-for="c in (['oracle','nop','malformed'] as const)" :key="c" :aria-pressed="control===c" :class="{active:control===c}" :data-testid="`score-${c}`" @click="control=c">{{ c==='oracle'?'Oracle 正控':c==='nop'?'No-op 负控':'Malformed 负控' }}</button></div>
      <span class="recorded">已存证运行 <a :href="`${baseUrl}evidence/${benchmark}-${control}.json`" target="_blank" rel="noopener" data-testid="score-receipt">查看 receipt ↗</a></span>
    </div>
    <div class="main">
      <div class="gates" aria-live="polite"><div v-for="(gate,i) in gates" :key="gate.name" class="gate" :class="{failed:!pass&&i===0,skipped:!pass&&i>0}"><div class="gate-no">{{ pass?'✓':i===0?'×':'—' }}</div><div><h4>{{ gate.name }}</h4><div class="gate-rule">{{ gate.rule }}</div><div class="outcome">{{ gate.result }}</div></div></div></div>
      <aside class="result" :class="{failed:!pass}"><div class="result-label">WORKFLOW REPRODUCTION</div><div class="reward">{{ pass?'1':'0' }}<small>reward</small></div><p>{{ pass?'全部检查通过才给 1':'任一必要检查失败即给 0' }}</p><div class="stats" v-if="pass"><div v-for="stat in stats" :key="stat.name"><b>{{ stat.value }} <small>{{ stat.unit }}</small></b><span>{{ stat.name }}</span></div></div><div v-else class="failure-note">失败类型：提交不完整 / 无效<br>未产生可解释的科学得分</div></aside>
    </div>
    <div class="what-if">
      <div><b>容差演示</b><span>仅模拟 {{ chips?'stress':'energy' }} 单项门槛，其他检查假设通过</span></div>
      <input aria-label="模拟数值误差相对容差的倍数" data-testid="score-tolerance" type="range" min="0" max="2" step="0.05" v-model.number="toleranceRatio" />
      <div class="simulation-value">|Δ| = {{ hypotheticalError }} {{ chips?'GPa':'eV' }}<strong :class="{outside:toleranceRatio>1}">{{ toleranceRatio<=1?'≤ 1e−4，单项通过':'> 1e−4，单项失败' }}</strong></div>
    </div>
    <p class="boundary">{{ chips?'科学 MAE 量化模型与 DFT 的误差；Harbor reward 检查是否复现固定 workflow。':'此处误差相对于固定 MACE 参考；没有 DFT 对照，reward 不衡量真实物理准确度。' }} 正控成绩不能充当 agent 成功率。</p>
  </section>
</template>

<style scoped>
.score{height:390px;width:100%;font:16px/1.4 "Helvetica Neue",Arial,sans-serif;color:#182d43}.toolbar{display:flex;gap:15px;align-items:center;margin-bottom:17px}.switch{display:flex;border:1px solid #ccd9e6;border-radius:3px;overflow:hidden}.switch button{border:0;background:white;color:#002d72;font-size:14px;padding:7px 13px;cursor:pointer}.switch button+button{border-left:1px solid #d8e3ed}.switch button.active{background:#002d72;color:#fff}.recorded{margin-left:auto;color:#667c90;font-size:12px;white-space:nowrap}.recorded a{color:#315e89;margin-left:8px;text-decoration:underline;text-underline-offset:3px}.main{display:grid;grid-template-columns:1.65fr 1fr;gap:27px}.gate{display:flex;gap:14px;border-top:1px solid #d6e1eb;padding:11px 0;min-height:77px}.gate-no{font-size:20px;color:#002d72;flex:0 0 22px;padding-top:2px}.gate h4{font-size:17px;margin:0 0 2px;color:#002d72}.gate .gate-rule{font-size:13px;color:#6b7d8d}.outcome{font-size:14px;margin-top:3px;color:#315e89}.gate.failed .gate-no,.gate.failed .outcome{color:#9b3d32}.gate.skipped{opacity:.45}.result{padding:16px 22px;background:#edf5fc;border-top:3px solid #002d72;min-height:230px}.result.failed{background:#f7f3f1;border-color:#a56a5b}.result-label{font-size:10px;letter-spacing:1.6px;color:#577591}.reward{display:flex;align-items:baseline;gap:17px;font-size:70px;line-height:1.1;font-weight:700;color:#002d72;margin:5px 0}.result.failed .reward{color:#954d3e}.reward small{font-size:15px;font-weight:400;color:#5f7589}.result>p{font-size:15px;margin:2px 0 12px}.stats{display:grid;grid-template-columns:1fr 1fr;gap:14px;border-top:1px solid #c9dceb;padding-top:11px}.stats b{display:block;font-size:16px;color:#002d72;white-space:nowrap}.stats b small{font-size:10px;font-weight:500}.stats span{font-size:11px;color:#58728d}.failure-note{font-size:14px;line-height:1.7;color:#795d55;margin-top:17px}.what-if{display:flex;align-items:center;gap:22px;background:#f7f9fb;margin-top:15px;padding:10px 13px}.what-if b{display:block;font-size:13px;color:#002d72}.what-if span{display:block;font-size:11px;color:#708398;margin-top:3px}.what-if input{accent-color:#002d72;flex:1;min-width:110px}.simulation-value{font-size:12px;min-width:215px}.simulation-value strong{display:block;color:#002d72;font-weight:500;margin-top:2px}.simulation-value strong.outside{color:#9b3d32}.boundary{font-size:12px;line-height:1.4;color:#63778a;margin:9px 0 0}button:focus-visible,input:focus-visible{outline:3px solid #68ace5;outline-offset:3px}
</style>
