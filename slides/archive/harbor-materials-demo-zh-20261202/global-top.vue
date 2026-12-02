<script setup lang="ts">
import { useNav } from '@slidev/client'
const { currentPage, go } = useNav()
const chapters = [
  {name:'Vision',start:2,end:4},
  {name:'Steps',start:5,end:13},
  {name:'News',start:14,end:17},
  {name:'Roadmap',start:18,end:22},
  {name:'Discussion',start:23,end:23},
]
</script>

<template>
  <nav v-if="currentPage > 1" class="chapter-rail" aria-label="Presentation chapters" @keydown.stop>
    <button class="home" @click="go(1)">HARBOR / MATERIALS</button>
    <button v-for="chapter in chapters" :key="chapter.name" :class="{active:currentPage>=chapter.start && currentPage<=chapter.end}" :aria-current="currentPage>=chapter.start && currentPage<=chapter.end?'location':undefined" @click="go(chapter.start)">{{ chapter.name }}</button>
    <button class="appendix" :class="{active:currentPage>=24}" @click="go(24)">Appendix</button>
  </nav>
</template>

<style scoped>
.chapter-rail{position:absolute;z-index:40;left:58px;right:58px;top:13px;height:25px;display:flex;align-items:center;gap:22px;border-bottom:1px solid #e6edf6;color:#71849a;font:11px/1.2 "Helvetica Neue",Helvetica,Arial,sans-serif}
.chapter-rail button{font:inherit;border:0;background:transparent;color:inherit;padding:0 0 7px;cursor:pointer;border-bottom:2px solid transparent}
.chapter-rail .home{font-size:10px;letter-spacing:1.5px;color:#002d72;margin-right:auto;font-weight:650}
.chapter-rail button.active{color:#002d72;border-color:#68ace5;font-weight:650}
.chapter-rail button:focus-visible{outline:2px solid #68ace5;outline-offset:2px}
@media print{.chapter-rail{display:none}}
</style>
