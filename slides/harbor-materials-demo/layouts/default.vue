<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import ProgressTrack from '../components/ProgressTrack.vue'
import '../styles/jhu-reference.css'
import '../style.css'
import '../styles/content.css'
const { $frontmatter } = useSlideContext()
const foot = computed(() => ($frontmatter as any)?.source as string | undefined)
</script>
<template>
  <main class="slidev-layout jhu harbor-deck">
    <ProgressTrack />
    <div class="frame-body">
      <slot />
      <div v-if="foot" class="foot">Source: {{ foot }}</div>
    </div>
  </main>
</template>
