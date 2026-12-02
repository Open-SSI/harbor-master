<script setup lang="ts">
import { ref } from 'vue'
import { roadmap } from '../data/deck'
const i = ref(1)
</script>
<template>
  <div class="rm">
    <div class="track">
      <div class="line"><i :style="{ width: (i / (roadmap.length - 1) * 100) + '%' }" /></div>
      <button v-for="(r, k) in roadmap" :key="r.id" :data-testid="`roadmap-${r.id}`" :aria-pressed="k === i" class="node" :class="{ on: k === i, past: k < i }" @click="i = k">
        <span class="dot">{{ r.id }}</span><b>{{ r.name }}</b><small>{{ r.when }}</small>
      </button>
    </div>
    <div :key="i" class="det fade-in">
      <div><small>Work and artifacts</small><p>{{ roadmap[i].what }}</p></div>
      <div><small>Advance only if</small><p>{{ roadmap[i].gate }}</p></div>
    </div>
  </div>
</template>
<style scoped>
.rm{display:flex;flex-direction:column;gap:18px}
.track{position:relative;display:grid;grid-template-columns:repeat(7,1fr);padding-top:4px}
.line{position:absolute;left:7%;right:7%;top:24px;height:4px;background:var(--tint);border-radius:2px}
.line i{display:block;height:100%;background:var(--heritage);border-radius:2px;transition:width .4s}
.node{position:relative;display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center}
.dot{width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:ui-monospace,Menlo,monospace;font-size:13px;font-weight:700;background:#fff;border:2px solid var(--sky);color:var(--heritage);transition:all .2s}
.node.past .dot{background:var(--tint);border-color:var(--spirit)}
.node.on .dot{background:var(--heritage);border-color:var(--heritage);color:#fff;transform:scale(1.1)}
.node b{font-size:13px;color:var(--heritage);line-height:1.2}
.node small{font-size:11px;color:var(--muted)}
.det{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.det>div{border-radius:2px;padding:12px 16px;background:var(--ice);border:1px solid var(--tint)}
.det>div:last-child{background:var(--ice);border-color:var(--line)}
.det small{font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted)}
.det p{font-size:14.5px;line-height:1.45;margin-top:4px}
</style>
