<script setup lang="ts">
import { computed } from 'vue'
import { useNav } from '@slidev/client'
import { sections } from '../data/progress'
const nav = useNav()
const baseUrl = import.meta.env.BASE_URL
const page = computed(() => Number(nav.currentPage.value) || 1)
const total = computed(() => nav.total.value || 21)
const last = (s: typeof sections[number]) => s.pages[s.pages.length - 1].page
const isCurrent = (s: typeof sections[number]) => s.pages.some(p => p.page === page.value)
const isDone = (s: typeof sections[number]) => page.value > last(s)
const pct = computed(() => ((page.value - 1) / Math.max(1, total.value - 1)) * 100)
const pad = (n: number) => String(n).padStart(2, '0')
</script>
<template>
  <header class="masthead">
    <img class="logo" :src="`${baseUrl}brand/jhu-logo-horizontal-white.png`" alt="Johns Hopkins University" />
    <nav class="track" aria-label="Presentation progress">
      <div class="overall"><i :style="{ width: pct + '%' }" /></div>
      <ol class="sections">
        <li v-for="(s, k) in sections" :key="s.key" class="sec" :class="{ cur: isCurrent(s), done: isDone(s) }">
          <button class="node" :aria-current="isCurrent(s) ? 'step' : undefined" @click="nav.go(s.pages[0].page)">
            <span class="dot">{{ isDone(s) ? '✓' : k + 1 }}</span><span class="lab">{{ s.label }}</span>
          </button>
          <ol v-if="isCurrent(s)" class="subs">
            <li v-for="p in s.pages" :key="p.page" :class="{ on: p.page === page, past: p.page < page }">
              <button @click="nav.go(p.page)"><span class="mini" /><span>{{ p.label }}</span></button>
            </li>
          </ol>
        </li>
      </ol>
    </nav>
    <div class="pager">
      <button aria-label="Previous slide" @click="nav.prev()">←</button>
      <span>{{ pad(page) }} / {{ pad(total) }}</span>
      <button aria-label="Next slide" @click="nav.next()">→</button>
    </div>
  </header>
</template>
<style scoped>
.masthead{position:absolute;left:0;right:0;top:0;height:58px;background:#002D72;display:flex;align-items:center;padding:0 28px 0 30px;gap:22px;z-index:30;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif}
.logo{height:27px;width:auto;display:block;flex:none}
.track{position:relative;flex:1;min-width:0;height:44px;align-self:center}
.overall{position:absolute;left:0;right:0;top:0;height:2px;background:rgba(255,255,255,.18)}
.overall i{display:block;height:100%;background:#fff;transition:width .35s}
.sections,.subs{list-style:none;margin:0;padding:0;display:flex;align-items:flex-start}
.masthead li{margin:0;padding:0;list-style:none}
.sections{justify-content:space-between;padding-top:7px}
.sec{position:relative;display:flex;align-items:flex-start;flex:none}
.subs button span:last-child{display:block;max-width:64px;overflow:hidden;text-overflow:ellipsis}
.sec:not(:last-child)::after{content:'';position:absolute;left:34px;right:-40px;top:9px;height:1px;background:rgba(255,255,255,.28)}
.node{position:relative;z-index:1;width:54px;display:flex;flex-direction:column;align-items:center;gap:3px;color:rgba(255,255,255,.6);font-size:11px;font-weight:600;line-height:12px}
.dot{width:19px;height:19px;border-radius:50%;display:grid;place-items:center;font-size:10px;border:1px solid rgba(255,255,255,.5);background:#002D72;color:rgba(255,255,255,.8)}
.cur>.node{color:#fff}
.cur .dot{background:#fff;color:#002D72;border-color:#fff;box-shadow:0 0 0 3px rgba(104,172,229,.45)}
.done>.node{color:#A9CEF1}
.done .dot{background:#68ACE5;border-color:#68ACE5;color:#002D72}
.subs{position:relative}
.subs::before{content:'';position:absolute;left:0;right:30px;top:9px;height:1px;background:rgba(255,255,255,.28)}
.subs li{position:relative;z-index:1;width:66px;flex:none}
.subs button{width:100%;display:flex;flex-direction:column;align-items:center;gap:7px;padding-top:6px;color:rgba(255,255,255,.55);font-size:10.5px;line-height:12px;white-space:nowrap}
.mini{width:7px;height:7px;border-radius:50%;border:1px solid rgba(255,255,255,.55);background:#002D72;display:block}
.subs .past button{color:#A9CEF1}
.subs .past .mini{background:#68ACE5;border-color:#68ACE5}
.subs .on button{color:#fff;font-weight:700}
.subs .on .mini{background:#fff;border-color:#fff;box-shadow:0 0 0 3px rgba(104,172,229,.55)}
.pager{flex:none;display:flex;align-items:center;gap:10px;border:1px solid rgba(255,255,255,.35);padding:5px 10px;color:#fff;font-size:12px;font-family:ui-monospace,Menlo,monospace}
.pager button{color:#fff;font-size:13px}
button:focus-visible{outline:2px solid #68ACE5;outline-offset:3px}
</style>
