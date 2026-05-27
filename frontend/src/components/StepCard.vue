<template>
  <div class="step-card" :class="step.status">
    <div class="step-header">
      <div class="status-icon">
        <span v-if="step.status === 'running'" class="spinner" />
        <span v-else-if="step.status === 'done'" class="checkmark">✓</span>
        <span v-else class="cross">✗</span>
      </div>
      <div class="step-meta">
        <span class="step-display">{{ step.display }}</span>
        <span class="step-description">{{ step.description }}</span>
      </div>
    </div>

    <div v-if="step.streamText" class="stream-text">{{ step.streamText }}</div>

    <div v-if="step.status === 'done' && step.result" class="result">
      <template v-for="(value, key) in flatResult" :key="key">
        <div class="result-row">
          <span class="result-key">{{ formatKey(String(key)) }}</span>
          <span class="result-value">{{ value }}</span>
        </div>
      </template>
    </div>

    <div v-if="step.status === 'error'" class="error-msg">
      {{ step.errorMessage }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Step } from '../composables/useValidator'

const props = defineProps<{ step: Step }>()

const flatResult = computed(() => {
  const r = props.step.result
  if (!r) return {}
  const out: Record<string, string> = {}
  for (const [k, v] of Object.entries(r)) {
    if (Array.isArray(v)) {
      out[k] = v
        .map((item) =>
          typeof item === 'object' ? Object.values(item as object).join(' — ') : String(item)
        )
        .join('\n')
    } else if (typeof v === 'object' && v !== null) {
      out[k] = JSON.stringify(v)
    } else {
      out[k] = String(v)
    }
  }
  return out
})

function formatKey(key: string): string {
  return key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
}
</script>

<style scoped>
.step-card {
  border: 1.5px solid #e5e5e5;
  border-radius: 10px;
  padding: 1rem 1.25rem;
  background: #fff;
  transition: border-color 0.2s;
}

.step-card.running {
  border-color: #aaa;
}

.step-card.done {
  border-color: #22c55e;
}

.step-card.error {
  border-color: #ef4444;
}

.step-header {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
}

.status-icon {
  width: 1.5rem;
  height: 1.5rem;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 2px;
}

.spinner {
  display: inline-block;
  width: 1rem;
  height: 1rem;
  border: 2px solid #ccc;
  border-top-color: #111;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.checkmark {
  color: #22c55e;
  font-size: 1rem;
  font-weight: 700;
}

.cross {
  color: #ef4444;
  font-size: 1rem;
  font-weight: 700;
}

.step-meta {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
}

.step-display {
  font-weight: 600;
  font-size: 0.95rem;
  color: #111;
}

.step-description {
  font-size: 0.8rem;
  color: #888;
}

.stream-text {
  margin-top: 0.75rem;
  font-size: 0.88rem;
  color: #444;
  line-height: 1.6;
  white-space: pre-wrap;
  border-left: 3px solid #e5e5e5;
  padding-left: 0.75rem;
}

.result {
  margin-top: 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.result-row {
  display: grid;
  grid-template-columns: 10rem 1fr;
  gap: 0.5rem;
  font-size: 0.85rem;
}

.result-key {
  color: #888;
  font-weight: 500;
  text-transform: capitalize;
  white-space: nowrap;
}

.result-value {
  color: #222;
  white-space: pre-wrap;
  word-break: break-word;
}

.error-msg {
  margin-top: 0.75rem;
  font-size: 0.85rem;
  color: #ef4444;
}
</style>
