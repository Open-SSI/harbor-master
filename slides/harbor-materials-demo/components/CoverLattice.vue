<script setup lang="ts">
// Decorative MOF-like lattice: Zr6-style nodes joined by linkers, with a few guest molecules.
const nodes: [number, number][] = []
for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) nodes.push([80 + c * 160 + (r % 2) * 80, 80 + r * 150])
const links: [number, number, number, number][] = []
nodes.forEach(([x, y], i) => nodes.forEach(([u, v], j) => { if (j > i && Math.hypot(x - u, y - v) < 180) links.push([x, y, u, v]) }))
const guests: [number, number][] = [[240, 150], [400, 300], [320, 455], [480, 150], [160, 380]]
</script>
<template>
  <svg class="lattice" viewBox="0 0 680 640">
    <line v-for="(l, k) in links" :key="'l' + k" :x1="l[0]" :y1="l[1]" :x2="l[2]" :y2="l[3]" stroke="#A9CEF1" stroke-width="2.5" />
    <g v-for="(n, k) in nodes" :key="'n' + k">
      <polygon :points="[0, 1, 2, 3, 4, 5].map(a => `${n[0] + 18 * Math.cos(a * Math.PI / 3)},${n[1] + 18 * Math.sin(a * Math.PI / 3)}`).join(' ')" fill="#DCEAF7" stroke="#68ACE5" stroke-width="1.5" />
      <circle :cx="n[0]" :cy="n[1]" r="5" fill="#68ACE5" />
    </g>
    <g v-for="(g, k) in guests" :key="'g' + k" class="guest" :style="{ animationDelay: k * 0.7 + 's' }">
      <line :x1="g[0] - 22" :y1="g[1]" :x2="g[0] + 22" :y2="g[1]" stroke="#002D72" stroke-width="3" />
      <circle v-for="d in [-22, -11, 0, 11, 22]" :key="d" :cx="g[0] + d" :cy="g[1]" r="4" fill="#002D72" />
      <circle :cx="g[0] + 30" :cy="g[1]" r="6" fill="#1F4E96" />
    </g>
  </svg>
</template>
<style scoped>
.guest{animation:drift 6s ease-in-out infinite}
@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(6px,-8px)}}
</style>
