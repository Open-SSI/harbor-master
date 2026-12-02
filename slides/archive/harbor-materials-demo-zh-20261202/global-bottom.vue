<script setup lang="ts">
import { useNav } from '@slidev/client'
const { currentPage, currentFrontmatter } = useNav()
</script>

<template>
  <div v-if="currentPage > 1 && currentFrontmatter.source" class="footer-evidence">Source: {{ currentFrontmatter.source }}</div>
  <footer v-if="currentPage > 1" class="harbor-footer" aria-label="Presentation footer">
    <span><b>HARBOR</b><i />{{ currentFrontmatter.section || 'Computational materials & chemistry' }}</span>
    <span>Yi Cao <i />{{ String(currentPage).padStart(2, '0') }}</span>
  </footer>
</template>

<style scoped>
.footer-evidence{position:absolute;z-index:30;left:58px;right:58px;bottom:53px;color:#64788f;font:11px/14px "Helvetica Neue",Helvetica,Arial,sans-serif;pointer-events:none}
.harbor-footer{position:absolute;z-index:30;left:58px;right:58px;bottom:20px;border-top:1px solid #D5DFEB;padding-top:10px;display:flex;justify-content:space-between;align-items:center;font:12px "Helvetica Neue",Helvetica,Arial,sans-serif;color:#586B7F;pointer-events:none;line-height:16px;letter-spacing:.1px}
.harbor-footer span{display:flex;align-items:center;gap:12px}.harbor-footer b{font-size:11px;letter-spacing:2px;color:#002D72}.harbor-footer i{display:block;width:1px;height:11px;background:#BFCFE0;font-style:normal}
</style>
