<script setup lang="ts">
/**
 * Adapted from the user's JHU StepExplorer.vue, not recreated from a screenshot.
 * Source: RSI-Diagnosis-Tool/slides/mof-pfas-mlip-briefing/components/StepExplorer.vue
 * Retains: vertical state rail, computed active step, Input/Process/Output flow,
 * parameter table, and paired Result/Boundary panels. Data and state are now props.
 */
import { computed } from 'vue'
export interface JhuStep {
  id: string; label: string; title: string; why: string
  inputs: string[]; process: string[]; outputs: string[]
  params: [string, string][]; result: string; caveat: string
}
const props = defineProps<{ steps: JhuStep[]; modelValue: number }>()
const emit = defineEmits<{ 'update:modelValue': [value: number] }>()
const s = computed(() => props.steps[props.modelValue])
</script>

<template>
  <div class="sx">
    <nav class="rail" aria-label="Workflow stages">
      <button v-for="(st,k) in steps" :key="st.id" :class="{on:k===modelValue,done:k<modelValue}" :aria-current="k===modelValue?'step':undefined" :data-testid="`pipeline-step-${k}`" @click="emit('update:modelValue',k)">
        <b>{{ st.id }}</b><span>{{ st.label }}</span>
      </button>
    </nav>
    <section :key="s.id" class="jhu-step-panel" aria-live="polite">
      <h2>{{ s.title }}</h2>
      <p class="why">{{ s.why }}</p>
      <div class="flow">
        <div class="col in"><div class="h">Input</div><ul><li v-for="x in s.inputs" :key="x">{{ x }}</li></ul></div>
        <div class="arrow" aria-hidden="true">→</div>
        <div class="col pr"><div class="h">Process</div><ul><li v-for="x in s.process" :key="x" :class="{mono:x.includes('=')||x.startsWith('python ')}">{{ x }}</li></ul></div>
        <div class="arrow" aria-hidden="true">→</div>
        <div class="col out"><div class="h">Output</div><ul><li v-for="x in s.outputs" :key="x">{{ x }}</li></ul></div>
      </div>
      <div class="lower">
        <table class="params"><thead><tr><th>Parameter</th><th>Setting</th></tr></thead><tbody><tr v-for="p in s.params" :key="p[0]"><td>{{ p[0] }}</td><td>{{ p[1] }}</td></tr></tbody></table>
        <div class="verdict">
          <div class="res"><span class="jhu-tag solid">Result</span><p>{{ s.result }}</p></div>
          <div class="cav"><span class="jhu-tag line">Boundary</span><p>{{ s.caveat }}</p></div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.sx{display:grid;grid-template-columns:145px minmax(0,1fr);gap:16px;height:100%;font-family:"Helvetica Neue",Arial,sans-serif}.rail{display:flex;flex-direction:column;gap:7px}.rail button{display:flex;flex-direction:column;align-items:flex-start;text-align:left;padding:8px 12px;border:1px solid #d5dfeb;border-radius:2px;background:#fff;transition:all .15s;position:relative;min-height:50px;cursor:pointer}.rail button b{font-family:ui-monospace,Menlo,monospace;color:#1f4e96;font-size:11px;line-height:1.25}.rail button span{font-size:14px;color:#17283c;margin-top:2px;line-height:1.3}.rail button.done{background:#f3f8fc}.rail button.on{background:#002d72;border-color:#002d72}.rail button.on b,.rail button.on span{color:#fff}.jhu-step-panel{border:1px solid #d5dfeb;border-radius:2px;padding:10px 14px;background:#fff;display:flex;flex-direction:column;gap:8px;min-width:0}.jhu-step-panel h2{font-size:22px!important;line-height:1.2!important;color:#002d72;margin:0!important;font-weight:650}.jhu-step-panel .why{font-size:13px;line-height:1.4;color:#586b7f;margin:0!important}.flow{display:grid;grid-template-columns:minmax(0,1fr) 20px minmax(0,1fr) 20px minmax(0,1fr);align-items:stretch;min-height:115px}.arrow{display:flex;align-items:center;justify-content:center;color:#68ace5;font-size:22px}.col{border-radius:2px;padding:9px 11px;min-width:0}.col.in{background:#f3f8fc;border:1px solid #dceaf7}.col.pr{background:#dceaf7}.col.out{background:#002d72;color:#fff}.col .h{font-size:10px;letter-spacing:1.6px;text-transform:uppercase;font-weight:700;color:#1f4e96;margin-bottom:5px}.col.out .h{color:#a9cef1}.col ul{margin:0!important;padding-left:14px!important}.col li{font-size:13px;line-height:1.4!important;margin:3px 0!important;padding:0!important;overflow-wrap:anywhere}.col li.mono{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;list-style:none;margin-left:-14px!important}.lower{display:grid;grid-template-columns:1fr 1fr;gap:14px;min-height:117px}.params{border-collapse:collapse;width:100%;align-self:start;table-layout:fixed}.params th{text-align:left;font-size:10px;color:#607b96;border-bottom:1px solid #a9cef1;padding:3px 7px}.params th:first-child{width:29%}.params td{font-size:12px;line-height:1.4;padding:6px 7px;vertical-align:top;border-bottom:1px solid #d5dfeb;overflow-wrap:anywhere}.params td:first-child{color:#586b7f}.params td:last-child{color:#17395f}.verdict{display:flex;flex-direction:column;gap:7px}.verdict p{font-size:12px;line-height:1.4;margin:4px 0 0!important}.res{background:#dceaf7;border-radius:2px;padding:6px 10px}.cav{background:#f3f8fc;border-radius:2px;padding:6px 10px}.jhu-tag{font-size:9px;letter-spacing:1px;text-transform:uppercase;font-weight:700;padding:2px 5px;display:inline-block}.jhu-tag.solid{background:#002d72;color:white}.jhu-tag.line{border:1px solid #002d72;color:#002d72;background:white}button:focus-visible{outline:3px solid #68ace5;outline-offset:2px}
</style>
