<script setup lang="ts">
import { computed, ref } from 'vue'
import pilot from '../data/pilot.json'

type Cell = (typeof pilot.cells)[number]
const selectedTask = ref('chipsff-ge169')
const selectedActor = ref('qwen35-4b')
const actors = pilot.actors
const tasks = pilot.tasks
const cellFor = (actorId: string, taskId: string) => pilot.cells.find((cell) => cell.actor_id === actorId && cell.task_id === taskId) as Cell
const selected = computed(() => cellFor(selectedActor.value, selectedTask.value))
const selectedTaskLabel = computed(() => tasks.find((task) => task.id === selectedTask.value)?.label ?? selectedTask.value)
const selectedActorLabel = computed(() => actors.find((actor) => actor.id === selectedActor.value)?.label ?? selectedActor.value)
const stateLabel = (cell: Cell) => cell.state === 'verified_pass' ? 'PASS' : cell.state.startsWith('blocked_') ? 'NO SCORE' : 'REJECTED'
const stateSymbol = (cell: Cell) => cell.state === 'verified_pass' ? '✓' : cell.state.startsWith('blocked_') ? '—' : '×'
const stateClass = (cell: Cell) => cell.state === 'verified_pass' ? 'pass' : cell.state.startsWith('blocked_') ? 'blocked' : 'fail'
const rewardLabel = (cell: Cell) => cell.reward === null ? '—' : cell.reward.toFixed(1)
const token = (value: number | null | undefined) => value == null ? 'not measured' : new Intl.NumberFormat('en-US').format(value)
const seconds = (value: number | null) => value == null ? 'not measured' : `${Math.round(value)} s`
const artifactStatus = (cell: Cell) => cell.state.startsWith('blocked_') ? 'No valid submission' : `${cell.required_artifacts_present} / ${cell.required_artifacts_total} required`
const isChipsPass = computed(() => selected.value.task_id === 'chipsff-ge169' && selected.value.state === 'verified_pass')
const chipsMetrics = computed(() => selected.value.verifier ?? {})
</script>

<template>
  <section class="pilot" data-testid="pilot-explorer" @keydown.stop>
    <div class="summary" aria-live="polite">
      <strong>4 scored Qwen cells</strong><span>1 pass</span><span>3 verifier rejects</span><span>2 Luna cells blocked by infrastructure</span><small>One run per valid cell · concurrency 1 · no retries</small>
    </div>
    <div class="workbench">
      <div class="matrix-wrap">
        <table class="matrix" aria-label="Athlete by task outcome matrix">
          <thead><tr><th>Athlete</th><th v-for="task in tasks" :key="task.id">{{ task.label }}</th></tr></thead>
          <tbody>
            <tr v-for="actor in actors" :key="actor.id">
              <th scope="row">{{ actor.id === 'qwen35-4b' ? 'Qwen 4B' : actor.id === 'qwen3-8b' ? 'Qwen 8B' : 'GPT-6 Luna' }}</th>
              <td v-for="task in tasks" :key="task.id">
                <button
                  :data-testid="`pilot-cell-${actor.id}-${task.id}`"
                  :aria-pressed="selectedActor === actor.id && selectedTask === task.id"
                  :class="['cell', stateClass(cellFor(actor.id, task.id)), { active: selectedActor === actor.id && selectedTask === task.id }]"
                  @click="selectedActor = actor.id; selectedTask = task.id"
                >
                  <b>{{ stateSymbol(cellFor(actor.id, task.id)) }}</b><span>{{ stateLabel(cellFor(actor.id, task.id)) }}</span>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
        <div class="matrix-key"><span><i class="dot pass" /> verified pass</span><span><i class="dot fail" /> verifier reject</span><span><i class="dot blocked" /> no valid trial</span></div>
        <p class="matrix-caption">Click a cell to inspect runtime, token use, required outputs, and the verifier result.</p>
      </div>

      <article :key="`${selectedActor}-${selectedTask}`" class="detail" :class="stateClass(selected)">
        <div class="detail-head">
          <div><span class="eyebrow">{{ selectedTaskLabel }}</span><h2>{{ selectedActorLabel }}</h2></div>
          <div class="score"><small>{{ selected.reward === null ? 'STATUS' : 'REWARD' }}</small><b>{{ selected.reward === null ? '—' : rewardLabel(selected) }}</b><span>{{ stateLabel(selected) }}</span></div>
        </div>
        <p class="note">{{ selected.note }}</p>
        <div class="metrics">
          <div><small>Agent time</small><b>{{ seconds(selected.agent_execution_seconds) }}</b></div>
          <div><small>Required files</small><b>{{ artifactStatus(selected) }}</b></div>
          <div><small>Input tokens</small><b>{{ token(selected.tokens?.input) }}</b></div>
          <div><small>Output tokens</small><b>{{ token(selected.tokens?.output) }}</b></div>
        </div>
        <div v-if="isChipsPass" class="science">
          <b>CHIPS-FF scientific metrics against DFT</b>
          <span>Force MAE <strong>{{ Number(chipsMetrics.force_mae_eV_per_A).toFixed(10) }} eV/Å</strong></span>
          <span>Stress MAE <strong>{{ Number(chipsMetrics.stress_mae_GPa).toFixed(10) }} GPa</strong></span>
          <small>All 36 force and 9 stress values equal the source Oracle. These MAEs measure the fixed MACE workflow, not the athlete's scientific accuracy.</small>
        </div>
        <div v-else class="boundary">
          <b>{{ selected.state.startsWith('blocked_') ? 'Infrastructure is outside the athlete score.' : 'No accepted scientific output was scored.' }}</b>
          <span>{{ selected.state.startsWith('blocked_') ? `${selected.infrastructure_attempts} preserved infrastructure attempt${selected.infrastructure_attempts === 1 ? '' : 's'}; no valid model response.` : 'Reward checks reproduction of the fixed workflow. It does not rank interatomic potentials or establish physical accuracy.' }}</span>
        </div>
      </article>
    </div>
    <footer class="pilot-foot"><span>Local model token cost was unavailable.</span><b>Do not add eV/Å, GPa, curve error, and completion reward into one scalar.</b><span>Snapshot {{ pilot.observed_at }}</span></footer>
  </section>
</template>

<style scoped>
.pilot{height:440px;font:14px/1.38 "Helvetica Neue",Arial,sans-serif;color:#182d43}.summary{height:38px;display:flex;align-items:center;gap:18px;border-top:2px solid #002d72;border-bottom:1px solid #d5e0eb;padding:0 10px;color:#506a84;font-size:12px}.summary strong{color:#002d72;font-size:13px}.summary small{margin-left:auto;color:#74869a;font-size:10px;white-space:nowrap}.workbench{display:grid;grid-template-columns:1.05fr 1.6fr;gap:19px;margin-top:13px}.matrix-wrap{border:1px solid #d5e0eb;padding:12px;background:#fff}.matrix{border-collapse:collapse;width:100%;table-layout:fixed}.matrix th{font-size:11px;color:#526b84;font-weight:600;text-align:left;padding:7px 6px;border-bottom:1px solid #cbd9e6}.matrix thead th:first-child{width:78px}.matrix td{padding:8px 5px;border-bottom:1px solid #e3eaf1}.matrix tbody th{font-size:12px;color:#17395f;padding:9px 6px;border-bottom:1px solid #e3eaf1}.cell{width:100%;height:47px;display:flex;align-items:center;justify-content:center;gap:7px;border:1px solid #d4deea;background:#f8fafc;color:#526b84;cursor:pointer}.cell b{font-size:19px}.cell span{font-size:10px;letter-spacing:.6px}.cell.pass{color:#002d72;background:#edf5fc}.cell.fail{color:#8c4c42;background:#f8f2f0}.cell.blocked{color:#697b8c;background:#f3f5f7}.cell.active{outline:2px solid #68ace5;outline-offset:1px;border-color:#002d72}.matrix-key{display:flex;justify-content:space-between;gap:8px;margin-top:10px;color:#60768b;font-size:9px}.matrix-key span{display:flex;align-items:center;gap:5px;white-space:nowrap}.dot{width:7px;height:7px;border-radius:50%;display:inline-block}.dot.pass{background:#002d72}.dot.fail{background:#a96a5d}.dot.blocked{background:#9ba8b5}.matrix-caption{margin:9px 0 0!important;color:#6c7f92;font-size:10px;line-height:1.35}.detail{min-width:0;border:1px solid #d3deea;border-top:4px solid #002d72;background:#f7fafc;padding:13px 16px;display:flex;flex-direction:column;gap:9px}.detail.fail{border-top-color:#a96a5d}.detail.blocked{border-top-color:#8493a2}.detail-head{display:flex;justify-content:space-between;gap:12px;align-items:center}.eyebrow{font-size:10px;letter-spacing:1.25px;text-transform:uppercase;color:#587693}.detail h2{font-size:20px!important;line-height:1.2!important;color:#002d72;margin:4px 0 0!important}.score{width:92px;text-align:center;border-left:1px solid #d3e0ec;padding-left:13px;flex:none}.score small,.score span{display:block;font-size:9px;letter-spacing:1.15px;color:#6c8194}.score b{display:block;color:#002d72;font-size:38px;line-height:1.05}.detail.fail .score b{color:#97574d}.detail.blocked .score b{color:#8493a2}.note{font-size:13px;line-height:1.42;color:#344e68;margin:0!important;min-height:37px}.metrics{display:grid;grid-template-columns:1fr 1fr;gap:8px 15px;border-top:1px solid #d6e1eb;padding-top:8px}.metrics>div{min-width:0}.metrics small{display:block;font-size:9px;text-transform:uppercase;letter-spacing:1px;color:#70859a}.metrics b{display:block;margin-top:2px;font-size:13px;color:#17395f;overflow-wrap:anywhere}.science,.boundary{padding:8px 10px;background:#e8f2fb;border-left:2px solid #002d72;display:flex;flex-direction:column;gap:4px;font-size:11px;color:#31516f}.science>b,.boundary>b{font-size:11px;color:#002d72}.science span{font-size:11px}.science strong{font-size:12px;color:#002d72}.science small{margin-top:1px;color:#657b90;font-size:9.5px;line-height:1.35}.boundary{background:#f2f5f8;border-color:#8d9baa}.boundary>b{color:#526b84}.boundary span{font-size:10px;line-height:1.4}.pilot-foot{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:10px;border-top:1px solid #d6e1eb;padding-top:7px;color:#6a7d91;font-size:9.5px}.pilot-foot b{color:#002d72;font-weight:600}.pilot button:focus-visible{outline:3px solid #68ace5;outline-offset:2px}
</style>
