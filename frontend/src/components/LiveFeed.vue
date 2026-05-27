<template>
  <div class="live-feed" ref="feedEl">
    <StepCard v-for="(step, i) in steps" :key="i" :step="step" />
    <div v-if="running && steps.length === 0" class="waiting">
      Starting analysis…
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import StepCard from './StepCard.vue'
import type { Step } from '../composables/useValidator'

const props = defineProps<{
  steps: Step[]
  running: boolean
}>()

const feedEl = ref<HTMLElement | null>(null)

watch(
  () => props.steps.map(s => s.streamText + s.status),
  async () => {
    await nextTick()
    if (feedEl.value) {
      feedEl.value.scrollTop = feedEl.value.scrollHeight
    }
  }
)
</script>

<style scoped>
.live-feed {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  overflow-y: auto;
  max-height: calc(100vh - 12rem);
  padding-right: 0.25rem;
}

.waiting {
  color: #aaa;
  font-size: 0.9rem;
  text-align: center;
  padding: 2rem 0;
}
</style>
