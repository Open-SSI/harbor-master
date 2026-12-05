<script setup lang="ts">
import { ref } from 'vue'
import { tracks } from '../data/actors'
const i = ref(0)
</script>
<template>
  <div class="tt">
    <div class="heads">
      <button v-for="(t, k) in tracks" :key="t.key" :data-testid="`actor-${t.key}`" :aria-pressed="k === i" :class="{ on: k === i }" @click="i = k">
        <small>{{ t.who }}</small><b>{{ t.name }}</b><em>{{ t.q }}</em>
      </button>
    </div>
    <div :key="i" class="body fade-in">
      <div class="io">
        <div class="c in"><small>Input</small><p>{{ tracks[i].input }}</p></div>
        <div class="gnn"><span>Task</span></div>
        <div class="c out"><small>Output</small><p>{{ tracks[i].output }}</p></div>
      </div>
      <div class="facts">
        <div><small>Configuration</small><p>{{ tracks[i].data }}</p></div>
        <div><small>Strength</small><p>{{ tracks[i].strength }}</p></div>
        <div><small>Limit</small><p>{{ tracks[i].limit }}</p></div>
        <div class="st"><small>Where it stands</small><p>{{ tracks[i].status }}</p></div>
      </div>
    </div>
  </div>
</template>
<style scoped>
.tt{display:flex;flex-direction:column;gap:14px}
.heads{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.heads button{text-align:left;padding:12px 16px;border-radius:2px;border:1px solid var(--line);background:#fff;transition:all .15s}
.heads small{font-size:11px;letter-spacing:1.4px;text-transform:uppercase;color:var(--blue);font-weight:700}
.heads b{display:block;font-size:16px;color:var(--heritage);margin:3px 0}
.heads em{font-style:normal;font-size:13px;color:var(--muted)}
.heads button.on{background:var(--heritage);border-color:var(--heritage)}
.heads button.on small{color:var(--sky)} .heads button.on b,.heads button.on em{color:#fff}
.io{display:grid;grid-template-columns:1fr 90px 1fr;align-items:center;gap:10px}
.c{border-radius:2px;padding:10px 14px;min-height:70px}
.c.in{background:var(--ice);border:1px solid var(--tint)}
.c.out{background:var(--tint)}
.c small,.facts small{font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted)}
.c p{font-size:14px;line-height:1.45;margin-top:3px}
.gnn{height:70px;border-radius:50%;background:var(--heritage);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;letter-spacing:1px}
.facts{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:12px}
.facts>div{border-top:3px solid var(--sky);padding-top:7px}
.facts>div.st{border-color:var(--heritage)}
.facts p{font-size:13px;line-height:1.45;margin-top:3px}
</style>
