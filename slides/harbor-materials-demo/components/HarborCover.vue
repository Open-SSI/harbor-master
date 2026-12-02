<script setup lang="ts">
import CoverLattice from './CoverLattice.vue'
</script>
<template>
  <section class="cover">
    <CoverLattice />
    <div class="copy">
      <div class="eyebrow">Harbor-Master / Materials &amp; chemistry</div>
      <h1>Making materials<br>benchmarks runnable<br><span>for agents</span></h1>
      <div class="rule" />
      <p class="sub">CHIPS-FF, MLIP Arena and AutoMat:<br>task contracts, evidence and a path to generalizable evaluations.</p>
    </div>
    <div class="meta"><b>Yi Cao</b><br>Domain-owner perspective<br><em>December 2, 2026</em></div>
    <div class="art-note">Conceptual lattice artwork from the JHU briefing</div>
  </section>
</template>
<style scoped>
.cover{position:absolute;inset:-26px -48px -26px;background:#fff;overflow:hidden}
.cover :deep(.lattice){position:absolute;right:-20px;top:20px;width:580px;height:580px}
.copy{position:absolute;left:72px;top:92px;width:740px}
.eyebrow{font-size:13px;letter-spacing:2.5px;text-transform:uppercase;color:#1F4E96;font-weight:700}
.cover h1{font-size:50px!important;line-height:1.1!important;font-weight:700;letter-spacing:-1.2px!important;margin:18px 0!important;color:#002D72}
.cover h1 span{color:#1F4E96}.cover .rule{width:80px;height:4px;background:#002D72;margin:26px 0}
.sub{font-size:20px!important;line-height:1.5!important;color:#111;max-width:690px}
.meta{position:absolute;left:72px;bottom:46px;font-size:14px;color:#5A5A5A;line-height:1.7}.meta b{color:#002D72}.meta em{font-style:normal;font-size:12px}
.art-note{position:absolute;right:28px;bottom:22px;color:#6d7d8f;font-size:10px}
</style>
